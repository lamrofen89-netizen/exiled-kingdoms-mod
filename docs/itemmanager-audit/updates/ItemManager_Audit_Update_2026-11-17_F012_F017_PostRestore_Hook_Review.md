# ItemManager post-restore hook review — F-012 / F-017

**Date:** 2026-11-17  
**Exact source:** current user-supplied `smali.zip`  
**SHA-256:** `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`  
**Method:** Python inspection of the exact archive; no source edits or APK build in this review.

## 1. Current load order in Serializer

In `smali/net/fdgames/Helpers/Serializer.smali`, the successful load path performs the following sequence:

1. `GameLevelData.s()` → `GameLevelData.c()`.
2. `GameLevelData.s()` → `GameLevelData.l()`.
3. Marks `Serializer.e = true`.
4. Calls `GameLevelData.s()` → `GameLevelData.b()`.
5. Logs the successful load message.
6. Calls `GameLevelData.s()` → `GameLevelData.b()` (the current source call at lines 656–660 is the level post-load method; this is separate from the item identity helper).
7. Reads `SaveGameData.itemManagerData`.
8. Calls `ItemManagerPersistence.restore(Data)` at line 664.
9. Logs `LOAD_SUCCESS` and dumps `LOAD_SUCCESS_POST_SNAPSHOT`.
10. Returns.

The current `Serializer.LoadGame` path contains no call to `HeroItemManagerBridge.syncCurrentHero(GameData)` and no post-restore call to `GroundLootBridge.bindLevel(GameLevelData)`.

## 2. F-012 — Hero owner binding after load

The existing helper is present:

`HeroItemManagerBridge.syncCurrentHero(GameData)`

It reads the current GameData backpack, player sheet and inventory, then delegates to the existing `sync(Items, CharacterInventory, CharacterSheet)` method.

That sync method:
- binds the backpack and equipment inventory to canonical owner `HERO:PLAYER`;
- performs read-only physical audits;
- iterates 20 backpack slots and obtains InstanceIds for eligible occupied items;
- iterates 12 equipment positions and obtains InstanceIds for eligible occupied equipment.

This is the existing canonical synchronization mechanism; a new per-item bridge is not needed.

**Static conclusion:** the helper is available but has no callsite in the current supplied source. Immediately after valid persistence restore, the Hero backpack/equipment may therefore remain unbound until another UI or gameplay path triggers Hero synchronization. This is consistent with the earlier F-012 lifecycle finding.

## 3. F-017 — Ground Loot records seeded before restore

In `GameLevelData.smali`, the current level-install path calls:

`GroundLootBridge.bindLevel(GameLevelData)`

That helper iterates the level's `loots` list and, for every Loot:
1. calls `GroundLootBridge.bindLoot(Loot)`, which obtains its Items object and binds owner type `GROUND_LOOT`;
2. calls `GroundLootIdentitySeed.onLootBound(Loot)`, which scans 20 slots and obtains an InstanceId for each occupied eligible item.

Later, `ItemManagerPersistence.restore(Data)`:
- clears `ContainerIdentitySeed`'s seeded-object cache;
- for a valid version-1 snapshot, clears `ItemStatusManager.owners` and rebuilds owner maps from the snapshot;
- does not call `GroundLootBridge.bindLevel` or `GroundLootIdentitySeed.onLootBound` afterward.

The owner-token registry is distinct from the `ItemStatusManager.owners` record map. The pre-restore Ground Loot owner tokens are therefore still available to the post-restore pass, while the corresponding ItemRecords may have been replaced by the imported snapshot.

**Static conclusion:** a Ground Loot record created by the pre-restore seed but absent from a valid version-1 snapshot is erased by restore and is not recreated before the current load method returns. If the snapshot contains all Ground Loot records, this ordering does not itself lose them.

## 4. Smallest common post-restore candidate

The existing helpers suggest a narrow post-restore sequence in `Serializer.LoadGame`, after `ItemManagerPersistence.restore(Data)` and before `LOAD_SUCCESS_POST_SNAPSHOT`:

1. `HeroItemManagerBridge.syncCurrentHero(GameData.O())`
2. `GroundLootBridge.bindLevel(GameLevelData.s())`

Rationale:
- Step 1 binds the currently loaded Hero backpack/equipment and ensures eligible occupied slots have records.
- Step 2 rebinds the loaded level's Ground Loot owners and seeds any eligible occupied Ground Loot slot whose record is missing after persistence restore.
- Existing ItemRecords should be returned unchanged by `getInstanceId`; the seed helper does not intentionally replace a matching record.
- Both helpers already exist, so this can be a two-call hook rather than a broad rewrite of Serializer, Items, or the transfer bridges.

### Important limitation: F-005 is not fixed by this sequence

For null or unknown ItemManager data, current `restore()` logs the condition and returns without clearing `ItemStatusManager.owners`. A subsequent Hero sync can therefore still see and reuse an old same-slot/same-itemId record. The proposed post-restore calls do not correct that separate F-005 stale-state issue. Keep F-005 separately scoped and do not claim this hook resolves it.

## 5. Required validation before implementation is accepted

The source inspection supports a patch candidate, not a claim of runtime correctness. Before marking F-012/F-017 closed, validate:

- Valid version-1 save with Hero equipment and backpack items: after load, canonical `HERO:PLAYER` records are present before opening Grimoire.
- Valid version-1 save with eligible Ground Loot: all saved IDs remain unchanged after the post-restore seed.
- A deliberately incomplete valid snapshot with one eligible Ground Loot record omitted: post-restore seed recreates a record for that physical item.
- No duplicate owner tokens or duplicate InstanceIds are introduced.
- Null/unknown persistence behavior is tested separately under F-005; do not conflate it with valid-snapshot repair.

## 6. Evidence boundary

- Exact Smali archive inspected with Python.
- No code was changed in this review.
- No patch ZIP was produced.
- No APK was built or runtime-tested.
- The Log 12/13 Companion → Ground Loot → Hero roundtrip remains valid evidence for its recorded test build, but the logs do not independently identify that build as the current SHA above.
