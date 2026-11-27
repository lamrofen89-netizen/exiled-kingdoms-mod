# ItemManager Lifecycle Lock Contract — exact-source review and candidate — 2026-11-27

## Source baseline
- `EK ENB 3.0_src(5).zip`
- SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Static source analysis only; no production edits/runtime reproduction.

## Current monitor domains

| Monitor | Class/method family | State | Current risk |
|---|---|---|---|
| **M** | ItemStatusManager static synchronized methods | canonical owners, ItemRecord/status maps, nextInstanceId | Calls Registry resolveOwner (R); transaction diagnostics call Trace (T). |
| **R** | ItemOwnerRegistry static synchronized methods | OwnerToken map + weak object bindings | clearOwner/unbind/clearType call Manager cleanup while R held (R→M); bind calls migration (Mi). |
| **T** | ItemManagerTraceDiagnostic.logSlot synchronized | trace/file diagnostic | Resolves Registry while T held (T→R); called from M transactions (M→T). |
| **Mi** | ItemOwnerMigration.migrate synchronized | directly migrates canonical Manager owners map | Independent monitor over canonical state; invoked from Registry bind (R→Mi). |
| **P** | ItemManagerPersistence.capture/restore synchronized | directly reads/writes canonical Manager map/counter | Independent P; restore calls seed clear (S) and Registry getOwner (R). |
| **S** | ContainerIdentitySeed.seed/clearSeeded synchronized | seed-once cache | Holds S while resolving Registry (R) then Manager (M), sequentially but with S retained. |

## Source-supported lock edges/cycles

- **M→R:** synchronized Manager methods call Registry resolveOwner.
- **R→M:** Registry clearOwner, unbindItems and clearOwnerType call Manager clearOwner while R is held.
- **M→T→R:** Manager transfer/validated methods call synchronized Trace logSlot; logSlot resolves Registry while T is held.
- **R→Mi:** bindItems calls synchronized migration; migration directly accesses canonical Manager owners without M.
- **P→R/S:** Persistence restore gets Registry tokens and clears Seed cache; P also mutates Manager state without M.
- **S→R and S→M:** seed is synchronized on S and calls Registry then Manager, sequentially while S spans both.

M↔R and M→T→R→M are source-supported potential lock inversions. Runtime deadlock was not reproduced.

## Candidate lock contract

### 1. Canonical gate
M (ItemStatusManager.class monitor) is the canonical state/lifecycle gate. Every read/write of canonical owners, ItemRecord/status maps and InstanceId counter must occur under M. Java helpers may acquire the same monitor explicitly; static synchronized Manager methods are reentrant on it.

### 2. Registry
R protects only token map and object bindings.
- Binding/migration: **M→R**. Migration runs under M, without a separate Mi monitor.
- Cleanup: detach exact token/bindings under R, release R, then clear that exact token under M. Never call Manager cleanup while R is held.
- clearOwnerType: detach matching tokens/bindings under R, then clear detached tokens under M.
- Atomic canonical+Registry operations use M→R.

### 3. Seed
Never retain S while acquiring M/R. Preferred simple candidate: put seed cache under M and remove independent S synchronization. If S remains, order is **M→S** only. Owner resolution/validation and record creation happen under M; cache bookkeeping is subordinate.

### 4. Trace/diagnostics
Trace must not resolve Registry or read canonical maps while holding T. Create immutable diagnostic snapshot first, then acquire T only for serialization/write. No T→M/R. Prefer file I/O after transaction lock release where caller structure permits. Diagnostics must not decide transaction correctness.

### 5. Persistence
Capture/restore use M rather than independent P.
- Capture makes a detached copy of records/status maps and counter under M; serialize after release.
- Restore/reset/rebuild is a lifecycle transaction under M; token creation is M→R.
- Clean reset occurs before version branching; valid data rebuilds, legacy/null/unknown remain clean.
- Diagnostics occur after canonical snapshot/lock release.

### 6. Lifecycle reset
Candidate New Game/Load coordinator:
1. acquire M;
2. acquire R and clear/detach Registry tokens + physical bindings;
3. clear canonical records and reset InstanceId counter;
4. clear seed cache under M (or M→S if retained);
5. advance lifecycle generation;
6. Load: branch on version and rebuild valid snapshot while still under M; null/legacy/unknown remain clean baseline;
7. release locks; bind loaded live objects through owner-specific membership validators.

Main-menu transition may remain non-resetting. Reset boundary is Load entry and New Game because normal UI Load is same-process.

## Owner-boundary checks
- Hero: supplied GameData must be current global GameData where current-state binding is intended.
- Companion: compare NPC identity with current Party lookup by spawn_id; allow only explicit just-added/current roster object.
- MapContainer: identity membership in current GameLevelData.r() list.
- Ground Loot: identity membership in current GameLevelData.t() list for ordinary bind; creation/load/transfer explicitly establish membership.
- WorldContainer: current lookup-or-create API is not a read-only validator. Add read-only membership helper.
- Lost Inventory: validate current GameData fields but allow explicitly captured recovery objects in active transaction.

Stable owner IDs alone do not validate physical-object lifecycle. Generation tokens are supplemental; bridge membership evidence is required because a retained object could be rebound after reset.

## Deterministic model validation
Model ZIP: `ItemManager_LifecycleConcurrency_Model_2026-11-27.zip`
- SHA-256 `9d12b109b0fe99ed4973cc0407202f703ce52f9e6c0643ad3b75fdcb84d8e1ed`
- ZIP integrity PASS; `javac -Xlint:all` PASS.
- Deterministic assertions: **28 PASS**.
- Concurrent stress: 6 workers × 500 = **3,000 operations** plus final invariant PASS.
- Delayed-cleanup race: old token detached, new token created/repopulated for same key, then old cleanup; new record survives.
- Repeated five additional runs, all PASS.

Model only: not patched production source; does not prove Android scheduling, WeakHashMap GC semantics, DEX/Smali, APK build or runtime.

## Acceptance tests before implementation
1. M/R stress without deadlock.
2. M/R/S seed/reset race without stale seed or duplicate identity.
3. Bind + RAW migration serialized with canonical transaction.
4. Last-unbind clears exact token; shared binding preserves records.
5. Delayed old-token cleanup cannot clear new same-key token.
6. clearOwnerType clears only selected type and its bindings.
7. Valid Load rebuilds saved IDs/statuses/counter after clean reset.
8. Legacy/null/unknown Load yields empty baseline and counter 1.
9. New Game clears canonical/Registry state and advances generation.
10. Current Hero/Companion/MapContainer/GroundLoot binds pass; stale objects reject.
11. WorldContainer validation is read-only.
12. Lost Inventory captured objects valid only under transaction contract.
13. Capture snapshot is detached from later mutations.
14. Seed cache clear is idempotent; matching records preserve identity; mismatch policy explicit.
15. Stackable/excluded items never receive InstanceIds.
16. Diagnostics do not hold canonical locks across I/O and have no T→M/R.
17. No independent monitor protects canonical state after migration.
18. Production swap mismatch semantics reconciled with IMJ8.

## Status
Candidate contract is concrete enough for implementation planning, but production edits remain deferred until caller matrix is mapped to the new APIs and Java→DEX inspection toolchain is available. No production patch/build/runtime test.
