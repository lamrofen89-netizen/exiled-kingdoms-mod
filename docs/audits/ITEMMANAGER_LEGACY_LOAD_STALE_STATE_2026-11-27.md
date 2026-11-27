# ItemManager Legacy Save Load — Stale Static State Audit — 2026-11-27

## Exact source baseline

- `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Static source trace and Python model; no game runtime reproduction.

## Load sequence verified

1. `Serializer.a(slot, ...)` parses `SaveGameData` through Json.
2. The loaded `GameData` object is installed globally by `GameData.a(loadedGameData)` (the static global pointer is replaced).
3. Normal game and level load completes; `GameLevelData.b()` is called.
4. `ItemManagerSaveBridge.afterLoad(save)` runs.
5. It invokes `ItemManagerPersistence.restore(save.itemManagerData)`.
6. It then binds live Party companions, synchronizes current Hero, and binds current Ground Loot level.

## Exact restore branch behavior

- Null `itemManagerData`: `restore` logs RESTORE_NULL and jumps to done. It does **not** clear `ItemStatusManager.owners` or reset `nextInstanceId`.
- Unknown version: logs RESTORE_UNKNOWN_VERSION and also exits without clearing canonical owners/counter.
- Valid version 1: clears `ItemStatusManager.owners`, reconstructs canonical owner maps, and resets `nextInstanceId` to the maximum of saved counter and highest restored InstanceId + 1.
- Registry owner-token cache and object bindings are not cleared by restore. Valid restore uses `ItemOwnerRegistry.getOwner(type,id)`, so existing stable tokens are reused; live objects are rebound afterward through normal bridges.

## Failure shape for a legacy save

When a modded save with ItemManager records has been loaded in the same process and a legacy save (null ItemManagerData) is loaded afterward:

- Static canonical OwnerToken records from the prior save survive the legacy restore.
- Previous owner records for companions absent in the newly loaded save also survive.
- `nextInstanceId` remains the previous process value.
- New Hero/Companion objects are bound to stable owner tokens. If a new physical slot has the same owner, slot and itemId as a previous save's record, `ItemStatusManager.getRecord` returns the existing record unchanged and can reuse previous InstanceId/statuses.
- Different itemId at that slot is replaced by the normal mismatch path, so this risk is conditional on a matching itemId/slot.

This is a source-supported cross-save contamination risk. Runtime behavior has not been reproduced. It is not proof that the game normally permits switching saves without process restart, but the static load path does not reset the ItemManager state for a null/unknown-version payload.

## Python model

Archive: `ItemManager_LegacyLoad_Model_2026-11-27.zip`  
SHA-256: `2a6e6a8cb6cae5025bb46ec9bf2ea5f9f661894c539bb857fd6af4c8560ae8f3`  
ZIP integrity: PASS  
Tests: **10 PASS**

Model tests cover:
- Null restore retains canonical owners and nextInstanceId.
- New Hero binding can resolve a previous save's same-slot/same-item record.
- Existing statuses/InstanceId can be reused by the modeled get-or-create behavior.
- Different itemId replaces stale record.
- Valid restore clears prior owner state.
- Previous companion owner remains after legacy null restore.
- Candidate null-reset behavior clears state.

The candidate reset is modeled only; no production change has been made.

## Candidate policy

On every post-load, establish a clean ItemManager state before restoring the save-specific data:
- Valid current-version data: reset canonical state, restore snapshot and counter.
- Null/legacy data: reset canonical state and counter to the defined legacy baseline (or explicitly preserve only a safely proven migration state).
- Unknown version: do not retain previous-save static records; choose a safe reset/diagnostic policy rather than stale continuation.

This should be coordinated with registry token/binding lifecycle. Resetting only `ItemStatusManager.owners` is insufficient if old live object bindings can still resolve stale OwnerTokens; post-load bridges should bind the newly loaded objects and stale weak bindings should be detached or safely invalidated as part of the same lifecycle boundary.

No production Smali edits, DEX conversion, APK build/install or runtime tests.


## Save snapshot timing follow-up

- Serializer save constructs `SaveGameData`, assigns current GameData/LevelData/queue/version, then calls `ItemManagerSaveBridge.beforeSave` before `Json.prettyPrint(saveData)`.
- `beforeSave` synchronizes Hero, binds current Party companions, captures ItemManager Data, and stores it in the public `SaveGameData.itemManagerData` field.
- Capture holds its own Persistence monitor, but stores each RecordData.statuses as the live ItemRecord.statuses HashMap reference rather than deep-copying it. In the inspected Serializer path, prettyPrint follows capture synchronously and no intervening ItemManager mutation call was found. Concurrent mutation from another thread remains unverified; this is not presently a demonstrated save-snapshot defect.
- After load, `restore` runs before Party/Hero binding and current Ground Loot level binding. The sequencing is deliberate so stable owner records are restored before live objects are rebound.


## Main Menu reachability and candidate reset model — 2026-11-27

MainMenuScreen show clears the static GameData and GameLevelData references but does not reset ItemManager state. The Load UI then invokes Serializer in the same process. This makes the legacy/null restore stale-state path source-supported through normal UI flow.

Candidate load-boundary model: `ItemManager_LoadResetPolicy_Model_2026-11-27.zip`, SHA `22a902d723284c83da94f9df566091857cf7d75bae880713b01c08e16681846d`; ZIP PASS; **17 checks PASS**. Candidate reset clears canonical records/counter, Registry tokens/bindings and seed cache before version branch; valid data rebuilds saved state, legacy/null and unknown leave baseline.

Residual: direct bind of a retained old physical object after reset can rebind it to the same stable owner key and access newly restored records because the current API has no object-generation rejection. This is modeled/identified, not runtime reproduced. Reset-only policy is not a complete stale-object barrier.

No production changes or runtime tests.
