# ItemManager Lifecycle State Matrix — 2026-11-27

## Exact source baseline

- Archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Python extraction/review; no production edits.

## Lifecycle matrix

| Event | ItemStatusManager owners / counter | Registry token cache / object bindings | Seed cache | Ground Loot |
|---|---|---|---|---|
| Save | capture snapshots owners/counter | unchanged | unchanged | current level bound during capture preparation |
| Valid v1 Load | owners cleared/rebuilt; counter restored to max(saved counter, highest ID + 1) | not cleared; canonical tokens reused via getOwner; old weak object bindings remain until GC or explicit unbind | cleared before restore | post-load level bind runs after restore |
| Legacy/null ItemManagerData Load | **not cleared; counter not reset** | not cleared; later stable bindings can resolve old records | cleared | post-load level bind runs |
| Unknown version | **not cleared; counter not reset** | not cleared | cleared | post-load level bind runs |
| New Game | reset owners and counter to 1 | Registry owners + object bindings cleared in separate call | cleared in separate call | GameLevelData.k() calls GroundLootBridge.resetAll() |
| GroundLoot resetAll | no direct reset | clearOwnerType("GROUND_LOOT") may clear canonical owners and bindings for that type | unchanged | owner-type cleanup |
| ContainerSeed clear | no direct reset | unchanged | ContainerSeedRegistry cleared | unchanged |

## Exact Save/Load order

### Save

1. Serializer constructs SaveGameData and assigns GameData, GameLevelData, queue and game version.
2. ItemManagerSaveBridge.beforeSave:
   - sync current Hero;
   - bind Party companions;
   - ItemManagerPersistence.capture();
   - assign itemManagerData.
3. Serializer immediately calls Json.prettyPrint(SaveGameData).
4. Capture's RecordData stores the statuses HashMap reference, not a deep copy. The inspected Serializer path prettyPrint follows synchronously and no intervening ItemManager mutation call was found. Concurrent mutation remains unverified.

### Load

1. Serializer parses SaveGameData, including up to three attempts if saved level data is empty.
2. Installs loaded GameData into the global GameData reference.
3. Loads/restores the level and completes level post-load work.
4. ItemManagerSaveBridge.afterLoad:
   - ItemManagerPersistence.restore(itemManagerData);
   - bind Party companions;
   - sync current Hero;
   - bind current Ground Loot level.
5. Load completion diagnostics.

### restore branches

- `restore(null)`: clears ContainerIdentitySeed cache, logs RESTORE_NULL, returns. Canonical owners and nextInstanceId remain unchanged.
- Unknown version: clears seed cache, logs unknown version, returns. Canonical owners and counter remain unchanged.
- Valid v1: clears canonical ItemStatusManager owners; rebuilds owner maps via Registry.getOwner; creates validated non-stackable ItemRecords; imports statuses; restores counter to max(saved counter, highest restored InstanceId + 1).
- Registry canonical token cache and object binding WeakHashMap are not cleared on valid restore.

## New Game exact sequence

`GameData.a(PlayerCreation,int)` is not synchronized and performs:

1. `ItemStatusManager.resetForNewGame()` (M): clear owners; nextInstanceId=1.
2. `ItemOwnerRegistry.resetForNewGame()` (R): clear canonical token map and physical object bindings.
3. `ContainerIdentitySeed.clearSeeded()` (S): clear seed cache.
4. Construct new Party, backpack and Player; Hero bridge syncs new objects.
5. `GameLevelData.k()`: invokes GroundLootBridge.resetAll(), which calls Registry.clearOwnerType("GROUND_LOOT"), then clears level lists.

The first three resets are separate synchronized calls (M, R and S), not one atomic lifecycle operation. A concurrent bind/record operation between status reset and registry reset can statically leave a canonical record whose binding is then cleared by Registry reset. The deterministic Python model demonstrates this interleaving. No concurrent runtime reproduction exists; if gameplay/lifecycle is effectively main-thread-only, practical exposure may be low.

## Additional valid-load stale-object binding risk

Valid restore clears the canonical owners map but does not clear Registry's object binding WeakHashMap or token cache. Stable token objects are reused by `getOwner(type,id)`. Therefore, an old live physical object that remains weakly bound to a stable owner can resolve into the newly restored owner map after load. This is a source-supported possibility if old objects remain reachable; no stale callback/UI/runtime scenario was reproduced.

## Python model

ZIP: `ItemManager_Lifecycle_Model_2026-11-27.zip`  
SHA-256: `8cd83b5af32aafdd373923e2bf182634e1e95f1141cc1d1c244e386682cefad`  
ZIP integrity: PASS  
Tests: **12 PASS**

Covered:
- Null/legacy and unknown-version restore preserve old canonical records and counter.
- Valid restore clears prior owner state and reconstructs IDs/counter.
- Old stable token cache is reused across valid restore.
- Old object binding can resolve newly restored records.
- New Game's sequential reset domains.
- Deterministic interleaving between status reset and Registry reset can leave a record after binding is cleared.
- Candidate lifecycle reset behavior.

Model only; no Android/game runtime test.

## Candidate lifecycle API (not implemented)

A safe lifecycle boundary should be designed with the existing lock graph in mind:

1. Load: detach/invalidate old object bindings and token lifecycle before restoring snapshot; then restore records/counter; bind only current loaded objects.
2. Legacy/null/unknown: choose explicit reset/migration policy. Never silently retain a prior save's static owner map.
3. New Game: reset canonical Manager state, Registry bindings/token cache and seed cache as one coordinated lifecycle boundary.
4. Do **not** simply add a synchronized M→R helper while existing Registry cleanup paths still nest R→M. The lock graph audit already proves that direction conflict. Cleanup must first be normalized to detach-under-R, release R, then clear exact owner under M, or another lock-safe contract.
5. Preserve GroundLoot reset semantics and verify its cleanup is not duplicated or broadened.
6. Add lifecycle tests for save-slot switching, legacy save after current save, unknown version, New Game, retained old object references, and interleaving reset/bind.

No production Smali/Java changes, DEX conversion, APK build/install or runtime tests.


## Same-process Load entrypoints follow-up

The load method `Serializer.a(int slot, int mode)` has multiple source callsites:

- Main load menu callback `e/a/b/e.a(F)`: dispatches `MENU_LOAD_DISPATCH`, then calls Serializer load.
- Save/load confirmation callback `e/a/d/h$d.result(Object)`: on affirmative response, calls Serializer load.
- Save/load UI `e/a/d/h.a(I)`: direct load branches call Serializer load.

The inspected caller branches do not invoke ItemStatusManager/Registry reset before Serializer load. This makes switching to another save through the in-game load UI a source-supported same-process path, not merely a hypothetical external caller. The legacy/null-data stale-state risk is therefore reachable by UI flow if a legacy save is loaded after ItemManager state was populated in the current process. Actual stale InstanceId/status reuse remains conditional on same owner/slot/itemId and is not runtime-reproduced.
