# Ground Loot ItemManager Level Persistence — Candidate v1 (2026-11-28)

## Scope

Investigated user-reported regression: an upgraded item is dropped into Ground Loot, the player travels to another location and returns, and the upgrade/status appears lost. This audit is limited to per-location Ground Loot persistence; Forge mechanics and Hero/Companion persistence are not redesigned.

## Exact source

User-provided archive: `EK ENB 3.0_src.zip`

- SHA-256: `6c867ae6d95747346aa01798785e96d91b4603cfb6eed4decef8a340395ad237`
- 5,010 ZIP entries; CRC test passed.
- Bundle A v12 and the `CaptureWork.traceActive` field hotfix are present in the inspected source.

## Source findings

- `GroundLootBridge.ownerId(Loot)` forms owner IDs as `CurrentLevel + ":" + Loot.m()`.
- `GroundLootBridge.bindLevel(GameLevelData)` binds each Loot and runs `GroundLootIdentitySeed`.
- `GameLevelData.k()` calls `GroundLootBridge.resetAll()` during location cleanup.
- Level JSON is saved by `Serializer.f()V` after `GameLevelData.j()`; the level object is serialized to its per-location `.sav`.
- Level JSON is loaded by `Serializer.f(String)`, then `GameLevelData.a(loaded)`, `GameConsole.c()`, and `GameLevelData.b()`.
- Global SaveGame creates `SaveGameData`, assigns its `leveldata`, then calls `ItemManagerSaveBridge.beforeSave()` before JSON serialization.
- Global LoadGame calls `ItemManagerSaveBridge.afterLoad()` after loading/binding level data. That bridge restores global ItemManager data, binds Ground Loot, then is a safe later point for a level-scoped restore.
- Existing `ItemManagerPersistence.Data / OwnerData / RecordData` DTOs already hold owner identity, slot, itemId, InstanceId, statuses and nextInstanceId.

## Candidate design

Use an additional serializable `GameLevelData.groundLootItemManagerData` field rather than a separate sidecar file. Capture/filter the detached global persistence data to only `GROUND_LOOT` owner IDs prefixed by the current location.

Restore is scoped and physical-validation-first:
- only current-location `GROUND_LOOT` owners;
- owner must match a physical Loot object in the loaded GameLevelData;
- slot must be in 0..19 and physical itemId must equal the saved itemId;
- only identity-eligible items and positive saved InstanceIds are accepted;
- restore saved InstanceId and deep-copied statuses;
- preserve Hero, Companion, other locations and other owner types;
- keep `nextInstanceId` monotonic (never lower the live counter).

When the new field is null (older save), the scoped restore is skipped for compatibility. When the field exists, including an empty snapshot, it is authoritative for Ground Loot of the current location: clear only matching current-location Ground Loot record maps, then merge the physically validated local records. This prevents stale global Ground Loot records from overriding an empty/local snapshot or resurrecting picked-up items.

Hooks in candidate:
- `Serializer.f()V`: capture local data before level JSON serialization.
- `Serializer.f(String)`: scoped restore after loaded level binding/initialization.
- `ItemManagerSaveBridge.beforeSave()`: reuse the already captured global snapshot to populate the current GameLevelData field before SaveGame JSON serialization.
- `ItemManagerSaveBridge.afterLoad()`: scoped restore after global restore and Ground Loot rebinding.
- New helper `GroundLootPersistence.smali`; new field on GameLevelData; synchronized scoped merge method in ItemStatusManager.

## Candidate artifact

`GroundLoot_LevelPersistence_PATCH_candidate_v1.zip`

SHA-256: `a17fbef89261e73ee970744b672781bdfdb2627e9af2263759c77a7c1b204776`

Contents: README + 5 Smali files (4 modified, 1 new helper):
- `smali/net/fdgames/mod/GroundLootPersistence.smali` (new)
- `smali/net/fdgames/GameLevel/GameLevelData.smali`
- `smali/net/fdgames/mod/ItemStatusManager.smali`
- `smali/net/fdgames/mod/ItemManagerSaveBridge.smali`
- `smali/net/fdgames/Helpers/Serializer.smali`

## Static validation performed

- ZIP CRC: PASS.
- Changed/new classes and method references checked against the exact source overlay: 0 unresolved net/fdgames method/field references.
- Local register bounds: PASS.
- Duplicate labels: 0.
- Missing branch targets: 0.
- No APK assembly/build/install/runtime testing performed. No Smali assembler/Apktool was available in the analysis environment.
- This is a patch candidate only. User build and focused runtime tests are required before acceptance.

## Runtime test matrix

1. Drop upgraded non-stackable equipment on ground; transition away and return; verify Forge level/name/status and InstanceId.
2. Multiple upgraded items in different Loot containers in the same location.
3. Save Game, restart app, load save; verify current-location Ground Loot.
4. Pick up/drop/transfer an item, save, return; verify no picked-up item/status is resurrected from local snapshot.
5. Verify Hero and Companion items/statuses/InstanceIds remain unchanged.
6. Verify non-upgraded equipment and stackable items do not gain individual identities.
7. Old save without the new GameLevelData field loads with existing global persistence behavior.
8. Empty local snapshot clears stale current-location Ground Loot records without touching other locations.

## Status

**Superseded by candidate v2.** Focused review found candidate v1 lacked the per-location restore hook in `Serializer.f(String)`. It must not be used for the reported leave/return location test. See [candidate v2 transition fix](GROUND_LOOT_LEVEL_PERSISTENCE_CANDIDATE_V2_TRANSITION_FIX_2026-11-28.md).
