# ItemManager lock graph: expanded monitor cycle — 2026-11-27

## Source verified

`EK ENB 3.0_src(5).zip`

- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP integrity: PASS
- 5,004 entries; 4,781 Smali files.

## Confirmed monitor edges

### M → R: ItemStatusManager → ItemOwnerRegistry

Synchronized ItemStatusManager transaction/status methods call synchronized Registry resolution. Examples include `getRecord`, `getRecordAtSlot`, `clearSlot`, `clearOwner`, `swapSlots`, `moveSlot`, cross-owner operations and transfer.

### R → M: ItemOwnerRegistry → ItemStatusManager

Synchronized Registry cleanup calls synchronized `ItemStatusManager.clearOwner`:

- `clearOwner`: line 199
- `unbindItems`: line 265
- `clearOwnerType`: line 316

This is the already-confirmed two-monitor inversion. It is a potential deadlock if two threads hold opposite monitors concurrently.

### M → T: ItemStatusManager → ItemManagerTraceDiagnostic

Synchronized Manager transaction methods call synchronized Trace methods:

- `moveSlot` at ItemStatusManager lines 411 and 413 calls `logSlot`.
- `transferSlotIfMatches` at lines 660/662, 743/745, and 779/781 calls `logSlot`.

### T → R: ItemManagerTraceDiagnostic → ItemOwnerRegistry

Synchronized `ItemManagerTraceDiagnostic.logSlot` at line 179 calls `ItemOwnerRegistry.resolveOwner` at line 199 while holding the Trace class monitor.

It then directly reads `ItemStatusManager.owners` at line 269 without acquiring M.

## Expanded monitor graph

```mermaid
graph TD
  M[ItemStatusManager monitor M] --> R[ItemOwnerRegistry monitor R]
  R --> M
  M --> T[ItemManagerTraceDiagnostic monitor T]
  T --> R
```

Two cycles are supported by exact source:

1. **M ↔ R**, a direct two-lock inversion.
2. **M → T → R → M**, a three-lock cycle.

The second cycle is not merely theoretical in the monitor graph: each edge is a synchronized caller/target relationship. Runtime occurrence still requires concurrent thread schedules; no deadlock was reproduced.

## Why diagnostics are part of the lock graph

The trace helper is not a lock-free logging sink. `logSlot` is synchronized, resolves Owner through Registry, and reads the canonical status map. Therefore transaction logging can participate in blocking and deadlock.

Potential cycle scenario (illustrative only, not a claim of observed runtime):

- Thread A holds M inside a transaction and waits for T.
- Thread B holds T inside `logSlot` and waits for R.
- Thread C holds R inside Registry cleanup and waits for M.

This is a valid three-monitor wait cycle.

## Additional state-synchronization findings

### ItemOwnerMigration

`ItemOwnerMigration.migrate` is synchronized on its own class monitor and directly mutates the shared `ItemStatusManager.owners` WeakHashMap. Registry `bindItems` invokes it while R is held. This means migration's state protection is not M, and the shared canonical map has a second write-lock domain.

### ItemManagerPersistence

Synchronized `capture` and `restore` hold Persistence monitor P, not M, while directly reading/writing `owners` and `nextInstanceId`.

- `capture`: reads canonical maps and counter under P.
- `restore`: clears/rebuilds maps and writes counter under P; calls Registry `getOwner` under P (P→R).

These methods do not establish atomicity with ItemStatusManager transactions. This is a state race/consistency concern, not a proven deadlock by itself.

### Diagnostics

- Lifecycle and migration diagnostic dumps directly read shared maps/records without a common manager lock.
- `ItemManagerTraceDiagnostic.logSlot` is synchronized on T, but T is not the canonical M state lock; its direct map read is unsynchronized with M writes.
- `ItemManagerPhysicalAudit` uses synchronized ItemStatusManager accessors and is not a direct shared-map mutator.

## Candidate contract, still not implemented

1. Canonical ItemStatusManager state (owners, nextInstanceId, and nested record/status maps) is protected by M.
2. Any dual-lock operation uses **M→R**, never R→M.
3. Cleanup performs Registry mutation/detach under R, releases R, then clears exact detached OwnerToken under M.
4. Bind/migration enters under M before R. Migration must not use its own monitor as the shared-map protection.
5. Persistence capture/restore enters M and, if needed, R in M→R order; it must not use P as the canonical map lock.
6. Trace logging must not hold T while resolving Owner or reading canonical state. Prefer capture a safe snapshot under M (and Registry separately where needed), then format/write logs after releasing locks. Avoid holding M while doing slow log I/O.
7. Diagnostics capture snapshots under the canonical locks and iterate the detached snapshots, not live maps.
8. Move/Swap adapters retain their caller-lock contract only if all production callsites remain verified under M.

## Next verification before production patch

- Re-audit all callsites for lock acquisition and any explicit `monitor-enter` blocks.
- Inspect whether any path holds R while calling `ItemManagerTraceDiagnostic.logSlot`, which would add R→T.
- Analyze P→R restore against reset/cleanup paths.
- Build a deterministic lock-order test model with M/R/T/P, including the trace diagnostic lock.
- Then implement narrow helper hooks, verify Smali register budgets and Apktool M assembly.

No production Smali was changed. No DEX conversion, APK build, installation, or runtime deadlock test was performed.
