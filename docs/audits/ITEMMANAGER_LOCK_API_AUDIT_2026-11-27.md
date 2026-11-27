# ItemManager Java migration: exact Smali lock/API audit — 2026-11-27

## Source archive

- User upload: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP CRC: passed
- Entries: 5,004
- Smali files: 4,781
- Roots: `smali/`, `smali_classes2/`
- This archive matches the source hash already documented in the Java migration audit; the filename is a later upload name.

## Exact production API and state

Verified in the archive:

- `ItemStatusManager.owners`: existing `WeakHashMap` keyed by canonical Owner objects.
- `ItemStatusManager$ItemRecord`: existing nested Record descriptor.
- `ItemOwnerRegistry.owners`: canonical OwnerToken map.
- `ItemOwnerRegistry.itemsOwners`: weak physical-object-to-Owner binding map.
- `OwnerToken` descriptor: `Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;`
- Existing adapters in `smali_classes2`: `ItemManagerMoveSlotAdapter`, `ItemManagerClearSlotAdapter`, `ItemManagerSwapSlotAdapter`.

The Java Core must continue to operate on the existing `ItemStatusManager.owners` and existing `ItemRecord` references. No second registry, Record type, counter, or copied state is acceptable.

## Confirmed synchronized method contracts

`ItemStatusManager` uses static synchronized methods (class monitor), including:

- `getInstanceIdIfExists(Ljava/lang/Object;II)J`
- `getRecordIfExists(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- `getRecordAtSlot(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- `getInstanceId(Ljava/lang/Object;II)J`
- `setStatus(Ljava/lang/Object;IILjava/lang/String;JJ)V`
- `clearSlot(Ljava/lang/Object;I)V`
- `clearOwner(Ljava/lang/Object;)V`
- `swapSlots(Ljava/lang/Object;II)V`
- `moveSlot(Ljava/lang/Object;II)V`
- cross-owner swap/transfer and validated transfer methods.

`ItemOwnerRegistry` also uses static synchronized methods, including:

- `getOwner(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`
- `bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`
- `resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;`
- `findBoundObject(Ljava/lang/Object;I)Ljava/lang/Object;`
- `clearOwner(Ljava/lang/String;Ljava/lang/String;)V`
- `unbindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- `clearOwnerType(Ljava/lang/String;)V`

## Finding: structural lock-order inversion

### Order A — ItemStatusManager → ItemOwnerRegistry

Multiple `ItemStatusManager` methods are synchronized and call synchronized `ItemOwnerRegistry.resolveOwner`. Exact examples:

- `clearSlot`: manager monitor is held, then `resolveOwner` is called.
- `clearOwner`: manager monitor is held, then `resolveOwner` is called.
- `moveSlot`, `swapSlots`, `transferSlot`, `swapSlotsAcrossOwners`, `swapSlotsAcrossOwnersValidated`, and `transferSlotIfMatches`: resolve canonical Owners through Registry while the manager class monitor is held.

This creates the lock order **M → R** (`ItemStatusManager.class` → `ItemOwnerRegistry.class`).

### Order B — ItemOwnerRegistry → ItemStatusManager

Registry methods are synchronized and call synchronized ItemStatusManager methods:

- `clearOwner(ownerType, ownerId)` calls `ItemStatusManager.clearOwner(token)`.
- `unbindItems` calls `ItemStatusManager.clearOwner(token)` when the last physical binding for the token is removed.
- `clearOwnerType` calls `ItemStatusManager.clearOwner(token)` while iterating canonical Owners.

This creates **R → M** (`ItemOwnerRegistry.class` → `ItemStatusManager.class`).

### Assessment

This is a **confirmed structural lock-order inversion**, not a confirmed runtime deadlock. If two threads concurrently enter opposite paths, the classic deadlock is possible. The inspected bridge callsites include GroundLoot reset/destruction and LostInventory identity cleanup. Whether these calls are all confined to the main game thread is not established by this archive pass.

Do not dismiss this merely because current gameplay is usually main-threaded; verify thread/call context or eliminate the inversion before integrating a Java transaction layer that adds more synchronized work.

## Safe remediation options to investigate (not implemented)

1. **Split Registry cleanup into two phases.** Under Registry monitor, identify/copy canonical OwnerTokens and mutate Registry maps; release the monitor; then call ItemStatusManager cleanup. Must preserve binding-count and map-removal semantics, and handle races between phases.
2. **Define one global lock order.** Requires changing all relevant paths so no method enters Registry while holding ItemStatusManager monitor and no Registry path calls ItemStatusManager while holding Registry monitor. This is broader and more invasive.
3. **Use a shared explicit lock.** Potentially cleaner, but requires a carefully designed migration of both maps and all callsites. Do not introduce an additional lock without proving it covers all access and does not leave existing synchronized methods as a competing lock regime.

Option 1 is likely the narrowest candidate, but it needs race analysis and tests before Smali changes.

## Transaction adapters

The existing adapters mutate the live owner map directly and are called from synchronized ItemStatusManager transaction methods:

- `ItemManagerMoveSlotAdapter.moveSlotRecord` removes source key and inserts the same reference at destination.
- `ItemManagerSwapSlotAdapter.swapSlotRecords` exchanges references, including empty-slot cases.
- `ItemManagerClearSlotAdapter.removeSlotRecord` removes the exact key.

They are not standalone synchronization boundaries. Their correctness currently relies on callers holding the ItemStatusManager monitor.

## Java prototype validation correction

The original v2 swap-safety ZIP did not include its compile-only `ItemStatusManager` stub despite README instructions. This was caught during independent reproduction.

- Compiling v2 with the stub from the baseline prototype: PASS.
- Running `ItemManagerTransactionCoreTest`: **307 checks PASS**.
- Corrected verified ZIP now includes the compile-only stub and README accurately reports 307 checks.
- Corrected ZIP SHA-256: `b9088ba31dec1b8bbffc1706ac96e48d174177ad35c469a054748ff5655079fa`.

The stub must not be included in APK/DEX output.

## Integration status

- Exact Smali API: verified statically.
- Lock inversion: confirmed structurally; runtime deadlock not reproduced.
- Java v2 test suite: 307 PASS, reproduced independently.
- DEX conversion: not verified.
- APK build/install/runtime: not performed.
- No production Smali files modified.

## Next

1. Inspect threading context for `GroundLootBridge.resetAll`, `onLootDestroyed`, LostInventory clear/unbind and Player cleanup.
2. Design and test a two-phase Registry cleanup that removes R→M nesting while preserving canonical token and weak-binding semantics.
3. Add deterministic concurrency tests for owner cleanup versus resolve/transaction paths.
4. Re-run exact production descriptors/register constraints after the design is settled.
5. Only then prepare a narrow Smali patch and test with the user's Apktool M toolchain.


## Caller-path follow-up

Callers found in the exact archive:

- `Player.F0()` calls `LostInventoryIdentityBridge.onLoseBegin(Player)`.
- `GameLevelData.y()` and `LostInventoryIdentityBridge.recoverOverflow(...)` call `GroundLootBridge.onLootDestroyed(Loot)`.
- `GameLevelData.C()` and `GameLevelData.k()` call `GroundLootBridge.resetAll()`.
- `ScriptedAction.a()` and `GameData.d()` call `Player.y0()`, which binds Hero owners and calls `ItemStatusManager.clearOwner`.

The inspected caller method declarations are not marked `synchronized`. This does **not** establish their thread: game-loop, load, scripted-action, and lifecycle scheduling still need tracing. Therefore deadlock exposure remains unconfirmed. The inversion is nevertheless real at the monitor-contract level and should be resolved or explicitly justified before introducing additional locking.


## Candidate two-phase cleanup design (review only)

The least invasive candidate is to preserve existing public descriptors but remove monitor nesting from the cleanup wrappers:

1. A Registry-only synchronized helper performs the map/binding mutation and returns detached canonical OwnerToken(s). It never calls ItemStatusManager.
2. The public cleanup wrapper is not synchronized. It calls the helper, allowing the Registry monitor to be released.
3. The wrapper then calls `ItemStatusManager.clearOwner(token)` for each detached token. That call may acquire M then R through `resolveOwner`, but R is no longer held by the wrapper, so the order is consistent with existing M→R paths.

Operation-specific behavior to preserve:

- `clearOwner(type,id)`: remove only the canonical key; return the exact token removed; no token means no ItemStatusManager cleanup.
- `unbindItems(object,type,id)`: remove only the exact physical-object binding if it still maps to the expected token. If no other physical object maps to that token, remove the canonical owner key only when it still maps to the same token, and return that detached token for post-lock cleanup. Do not clear shared owner records while another object remains bound.
- `clearOwnerType(type)`: collect/remove canonical tokens for the type and remove all matching physical bindings in the same Registry-only phase; then clear records for the collected token identities outside Registry monitor.

Race questions for tests: rebind of the same logical owner between phases; same token shared by multiple Items objects; stale unbind request; concurrent resolve/getOwner; cleanup versus validated transfer; owner-token replacement after detachment. Because OwnerToken has no equals/hashCode override, current canonical-token comparisons are identity-based.

This is a design candidate, not a patch. It must be tested against a model of the exact weak maps and existing behavior before implementation.


## Two-phase cleanup model validation — 2026-11-27

A standalone research model was created and compiled with `javac -Xlint:all`. Test result: **22 checks PASS**. Coverage includes shared-owner retention, last-unbind cleanup, delayed cleanup after same-key rebind (old-token cleanup cannot remove new-token records), stale unbind after rebind, simultaneous unbind race, clearOwnerType and concurrent bind/resolve/unbind/clear stress.

This validates the candidate semantics in a model only. It does not prove exact WeakHashMap semantics, game threading, or runtime deadlock absence. See [two-phase cleanup model audit](ITEMMANAGER_TWO_PHASE_CLEANUP_MODEL_2026-11-27.md) and ZIP `ItemOwnerRegistry_TwoPhaseCleanup_Model_2026-11-27.zip` (SHA-256 `d5d857e5b78f7011c196b787da0b6d02175a9ba212e011c2aca4f9c8f74d840d`).


## Additional shared-state synchronization audit — 2026-11-27

Direct accesses to `ItemStatusManager.owners` were enumerated across the archive. The core public transaction methods are synchronized on `ItemStatusManager.class`; the Move/Swap adapters are non-synchronized but their only production callsites are inside those synchronized methods, so they currently rely on that caller contract.

Additional direct accesses:

- `ItemOwnerMigration.migrate`: synchronized on its own class, directly mutates the shared `owners` map. Called by `ItemOwnerRegistry.bindItems`, which holds Registry monitor. This is a confirmed different-lock mutation of shared state; thread race exposure is not reproduced.
- `ItemManagerPersistence.capture/restore`: synchronized on Persistence class, directly reads/clears/rebuilds `owners` and reads/writes `nextInstanceId`. Restore also calls Registry `getOwner`. This is another lock domain for canonical state, not the ItemStatusManager monitor.
- `ItemManagerLifecycleDiagnostic.dump` and `ItemOwnerMigrationDiagnostic.dump`: direct reads of registry/status maps and record maps without a consistent shared-state lock. Diagnostic-only, but concurrent iteration can theoretically race or fail.

The two-phase cleanup model was updated so bind follows the candidate global order **M→R** (Manager lock then Registry lock), while cleanup detaches under R and releases R before touching M. Model compilation and **22 checks PASS**. ZIP SHA-256: `d5d857e5b78f7011c196b787da0b6d02175a9ba212e011c2aca4f9c8f74d840d`.

### Candidate global synchronization contract (not implemented)

- All canonical `ItemStatusManager.owners` and `nextInstanceId` mutation/read operations use M (`ItemStatusManager.class`) as the state lock.
- Any operation that also needs Registry must enter in order **M→R**, never R→M.
- Registry-only cleanup performs detach/map changes under R, returns exact detached tokens, then clears records under M after releasing R.
- Persistence capture/restore and migration must use M; they must not keep a separate class monitor as the protection for shared ItemStatusManager state.
- Diagnostics should take safe snapshots under the corresponding locks, sequentially, without holding R while acquiring M.

This remains a design proposal. A complete lock graph/callsite review and deterministic race tests are required before patching.


## Callsite/lifecycle review — shared map accesses

- `ItemManagerSaveBridge.beforeSave` binds Hero/Companion owners and then calls Persistence capture. `afterLoad` restores Persistence data first, then binds party, syncs Hero, and binds current level Ground Loot.
- Serializer load/save hooks are in `Helpers/Serializer.smali`; the load method `Serializer.a(II)V` is not declared synchronized. Its scheduling/thread context is not established here.
- New Game path `GameData.a(PlayerCreation,int)` calls `ItemStatusManager.resetForNewGame()` then `ItemOwnerRegistry.resetForNewGame()`, sequentially; neither call holds the other class monitor across the call. This is not itself a nested M/R lock inversion, but concurrency with restore/cleanup remains untested.
- Ground Loot reset `GroundLootBridge.resetAll` calls Registry `clearOwnerType("GROUND_LOOT")`. Loot destruction uses `unbindItems`. Both are direct cleanup paths to convert to detach-under-R, clear-under-M.

### Migration/bind candidate

To preserve bind atomicity while standardizing the map lock, the candidate is **M→R**: the non-synchronized public `bindItems` wrapper acquires ItemStatusManager.class first; under that lock it performs legacy-record migration and enters a small synchronized Registry helper to canonicalize the token and bind the physical object. It must not begin by holding R and then acquire M. This is a design only; exact method signatures, register budgets and weak-map behavior need a separate implementation review.

Persistence capture/restore should protect canonical state with M rather than its own class monitor. Restore must enter M then Registry getOwner (M→R). Diagnostics should snapshot the manager state under M and Registry maps under R separately, avoiding simultaneous locks. No changes made.


## Expanded lock graph: Trace monitor creates a third-lock cycle

Exact source review confirmed an additional edge:

- M→T: synchronized ItemStatusManager `moveSlot` and `transferSlotIfMatches` call synchronized `ItemManagerTraceDiagnostic.logSlot`.
- T→R: synchronized `logSlot` calls `ItemOwnerRegistry.resolveOwner` while holding the Trace monitor.
- R→M: Registry cleanup calls synchronized `ItemStatusManager.clearOwner`.

Therefore the source supports a second monitor cycle **M→T→R→M**, in addition to direct M↔R. This is a potential deadlock graph, not a reproduced runtime deadlock. The trace method also directly reads `ItemStatusManager.owners` under T rather than M.

Additional exact findings: synchronized Persistence capture/restore use P rather than M to access owners/nextInstanceId; restore calls Registry getOwner while P is held (P→R). Synchronized ItemOwnerMigration uses its own monitor and directly mutates owners; bindItems invokes migration while Registry is held. These are shared-state synchronization violations, though not individually proven runtime races.

Detailed expanded graph: [ItemManager expanded lock graph](ITEMMANAGER_EXPANDED_LOCK_GRAPH_2026-11-27.md).

The candidate global contract must be revised to include T: logging must snapshot under canonical locks and release them before formatting/I/O; logSlot must not hold T while resolving Owner or reading the canonical map. Persistence and migration must use M for canonical state. No production change.


## Restore and migration interleaving follow-up

See [migration/persistence interleavings audit](ITEMMANAGER_MIGRATION_PERSISTENCE_INTERLEAVINGS_2026-11-27.md). Confirmed restore monitor is P rather than M while it clears/rebuilds canonical owners and nextInstanceId. Restore's P→R edge exists through getOwner; no M held. A deterministic model reproduces a lost transaction write when restore clears, a transaction writes, then restore inserts its owner map. This validates a race window in the abstract sequence, not device/runtime occurrence.

Migration conflict resolution remains canonical-wins by slot key only; no physical itemId/InstanceId validation at this migration layer.


## Direct bind owner mismatch behavior

Unlike ContainerOwnerBindingBridge.bindIfNeeded (which refuses a mismatch), direct ItemOwnerRegistry.bindItems overwrites an existing physical-object binding after migrating only the physical object-keyed legacy map. If the object was previously bound to OwnerToken T_old, records under T_old are not considered legacy and are not migrated to T_new. Potential orphan state if callers ever change stable owner IDs; current caller contracts appear stable but are not all lifecycle-verified.


## Container seed monitor: lifecycle-reset lock contract refinement — 2026-11-27

Exact source: `ContainerIdentitySeed.seed` is static synchronized on S and, while holding S, calls `ItemOwnerRegistry.resolveOwner` (R) and then `ItemStatusManager.getInstanceId` (M). The calls are sequential, so this method does not itself nest R→M, but **S is held across both state locks**. `clearSeeded` also holds S while clearing the cache.

This adds a reset-order constraint: a proposed combined lifecycle reset that acquires M→R→S would create S→M versus M→S inversion while the current seed method still holds S and enters M. The previous candidate global contract therefore needs this refinement:

- Canonical state/lifecycle gate is M.
- Registry operations that mutate canonical owner state follow M→R. Registry cleanup must not enter M while holding R.
- Seed passes must not hold S while acquiring M or R. Candidate order: M first; validate/bind through R; seed slot records while M is held; then briefly acquire S for cache check/mark. Cache-only clear is M→S at a lifecycle boundary.
- Trace logging must not hold T while resolving Registry or reading canonical owners; diagnostics use snapshots.
- Persistence and migration must use M, not independent P/Mi monitors, for canonical state.

A pure Python lock graph model was created: `ItemManager_LifecycleLockContract_Model_2026-11-27.zip`, SHA-256 `82e758692d0f205d45f7ddf428d911746851ff7c9d4a35c3d31346bfc5732d46`; ZIP integrity PASS; **12 graph checks PASS**. It confirms the source graph contains cycles and the proposed M-first graph is acyclic. Graph-only model, not a Java monitor/runtime proof.

No production changes. Before implementation, re-review seed cache semantics and seed-once behavior under concurrency, then model exact M/R/S operations and the two-phase cleanup semantics together.
