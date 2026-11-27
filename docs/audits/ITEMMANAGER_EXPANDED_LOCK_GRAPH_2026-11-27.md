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


## Broader synchronized-class scan and diagnostic redesign candidate

The scan found synchronized classes in the mod package: ItemStatusManager, ItemOwnerRegistry, ItemManagerPersistence, ItemOwnerMigration, ItemManagerVerifyDiagnostic, ContainerIdentitySeed, ItemManagerTraceDiagnostic, ForgeDebugLog, ForgeTooltipDiagnostic, plus ModRuntime/ModuleRegistry. The current source graph confirms the cycle above; no additional reverse edge involving ContainerIdentitySeed or VerifyDiagnostic was found in the scanned ItemManager paths.

### Candidate Trace split

Current `logSlot` is synchronized as one method, so it holds T while calling Registry resolveOwner and reading owners. Proposed split:

1. Public `logSlot` becomes a non-synchronized wrapper.
2. It obtains canonical Owner and a record snapshot under the canonical M→R discipline, without holding T.
3. It gathers physical slot details outside shared-map locks.
4. It calls a small synchronized Trace append helper that only formats/appends trace state and performs no Owner resolution, Manager-map access, or Registry calls.
5. File/log I/O remains outside M/R locks where possible.

This removes T→R and the unsynchronized T→owners read. Transaction callers still hold M when invoking the wrapper; therefore the wrapper must be designed to avoid reacquiring M incorrectly (Java monitors are reentrant, but snapshot code must retain M→R order), and expensive physical/log work must not occur while M is held. A future implementation may instead capture diagnostic data at callsite under M and call an unlocked emitter after the transaction lock is released; this is cleaner but requires changing callsites/transaction boundaries.

### Candidate synchronization order

- Canonical state: M.
- Registry maps: R, entered only after M for operations touching both.
- Cleanup: R-only detach phase, then M-only state cleanup after R release.
- Trace state: T only for short trace-state updates; never T→M/R.
- Persistence: M, then R only when needed; P must not be the state lock.
- Migration: no independent monitor for shared-map mutations; execute under M, then R as required.
- Verify diagnostic and other non-state diagnostic locks are not held while acquiring M/R.

This remains a design proposal, not a patch. Reentrancy and callsite-held M must be explicitly accounted for before implementation.


## Static lock graph model validation

A Python graph check was added as research artifact `ItemManager_LockGraph_Model_2026-11-27.zip`. Result: **12 checks PASS**. It verifies the source-supported current edges (M↔R, M→T, T→R), confirms the current monitor graph is cyclic, and verifies the candidate graph (canonical M state, M→R, no R→M, no T→R, Persistence M-first, Migration under M) is acyclic.

ZIP SHA-256: `a236c5be9c5af12a47bd25e22a7e84ae6d4acfe2fbfd9d898448e8d7dc361dbb`.

This is a static graph assertion only; it does not simulate Java/Android monitors or prove runtime deadlock absence.


## Correction: logging remains under caller locks unless callsites are split

The proposed non-synchronized Trace wrapper can remove T→R and the unsynchronized shared-map read, but current callers in synchronized ItemStatusManager methods hold M for the entire method. Therefore simply making logSlot non-synchronized does **not** release M during trace formatting or ItemStatusDebugLog file writes. The narrow safe first step is: snapshot canonical owner/record using M→R, then use T only for trace-state formatting without resolving Owner or touching shared maps. File I/O may still happen while caller M is held, preserving existing behavior but retaining a latency/performance concern.

To move file I/O outside M, transaction methods must be split into a locked mutation phase and post-lock diagnostic emission (or equivalent wrapper/core structure). This is broader and should be considered separately from deadlock prevention. Do not claim the narrow Trace change removes all I/O from the Manager lock.


## Lifecycle interleaving: New Game reset is not atomic across M and R

Exact GameData New Game method calls, in order:

1. `ItemStatusManager.resetForNewGame()` (synchronized M; clears owners and resets nextInstanceId).
2. `ItemOwnerRegistry.resetForNewGame()` (synchronized R; clears canonical owner and physical binding maps).
3. `ContainerIdentitySeed.clearSeeded()` (synchronized S).

The caller itself is not synchronized. The calls are sequential but not one atomic M+R reset. A concurrent bind/transaction can interleave between status reset and Registry reset. This is a potential lifecycle race, not confirmed runtime exposure.

Candidate: replace the sequence with one reset hook that acquires M then R and clears canonical ItemManager state and Registry maps as one operation; clear seed state afterward or include it with a carefully defined order. Do not simply make Registry reset acquire M while keeping the existing call sequence without analyzing the gap and repeated clearing.

## ContainerIdentitySeed order

Synchronized `ContainerIdentitySeed.seed` currently calls Registry `resolveOwner` and later Manager `getInstanceId`, sequentially while S is held, but does not hold R across M. It therefore creates S→R and S→M edges, not a nested R→M edge. Under the proposed discipline, it should acquire M first and then R for owner verification/seeding if atomic validation is required; otherwise snapshot/verify and seed phases need a race policy. The container physical slot loop and diagnostic output should not unnecessarily hold R.
