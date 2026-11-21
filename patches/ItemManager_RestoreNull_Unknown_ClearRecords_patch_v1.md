# ItemManager RestoreNull / Unknown-Version Record Cleanup — v1

**Date:** 2026-11-21  
**Status:** Static candidate prepared; not yet integrated into current source, assembled or runtime-tested.  
**Base archive:** `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.  
**Patch ZIP:** `ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip`  
**Patch SHA-256:** `5302159f96edcd1b785e3a0aa1a7be4ea2d152b8a4660762a4e7656b745660e6`  
**Payload:** `smali/net/fdgames/mod/ItemManagerPersistence.smali`  
**Payload SHA-256:** `59400ea63bb8995f6b987b9e5aabeb94a283fc8784845f018a43a0ed650e6b35`  
**Base payload SHA-256:** `849471d0aba10c12b9a48c4394022d7676c5eeb06a2cdb5d94312525f2aa119d`

## Finding

The current `ItemManagerPersistence.restore(Data)` clears `ItemStatusManager.owners` for supported version-1 data, but its `RESTORE_NULL` and `RESTORE_UNKNOWN_VERSION` branches return without clearing that map.

The Serializer load path calls `restore(data)` after the normal game state has been loaded. It then calls `HeroItemManagerBridge.syncCurrentHero(GameData)` and `GroundLootBridge.bindLevel(GameLevelData)`. Therefore, if a legacy/unsupported save is loaded in the same process after another save, old ItemRecords can remain under canonical owner tokens and be observed by the new physical inventory objects.

## Existing runtime evidence

User-provided Library log: `item_manager_debug_1(5).txt`, created 2026-11-17 14:52 UTC, 128,122 bytes, 1,147 lines.

The log records repeated same-process legacy loads with `RESTORE_NULL` (save slots 6, 4, 2, 6, 4, 6). Hero records persisted across those loads:

- slot 103, itemId 100, InstanceId 2;
- slot 105, itemId 101, InstanceId 3.

The slot-100 record changed with the physical itemId: itemId 503 / InstanceId 4, then itemId 505 / InstanceId 5, later itemId 503 / InstanceId 6, then itemId 505 / InstanceId 7. The unchanged slot/itemId pairs retained their previous IDs across the legacy loads.

This confirms runtime retention of ItemRecords across repeated legacy-save loads. It does **not** prove from the log alone that the same itemId/slot represented a different physical item instance in every save. The audit therefore does not label this as a reproduced player-visible identity theft. The user's earlier three-save test is recognized as completed; the patch test below is a verification of the new cleanup behavior, not a request to repeat the old scenario.

## Change

Only `ItemManagerPersistence.smali` is modified.

For both `RESTORE_NULL` and `RESTORE_UNKNOWN_VERSION`:

1. Dump a pre-restore lifecycle snapshot.
2. Emit the existing restore boundary marker.
3. Clear only `ItemStatusManager.owners`.
4. Continue to the existing common post-restore snapshot.

The patch deliberately does **not** clear:

- `ItemOwnerRegistry.owners` or canonical OwnerTokens;
- `ItemOwnerRegistry.itemsOwners` physical-object bindings;
- `ItemStatusManager.nextInstanceId`.

Keeping the monotonic InstanceId high-water mark avoids reusing IDs already issued in this process. Existing owner tokens remain available for the post-restore Hero sync and Ground Loot bind, which rebuild records from the newly loaded physical inventories.

The supported version-1 restore path is unchanged.

## Static validation

- Patch ZIP CRC: passed.
- ZIP contains exactly one replacement file.
- Existing method signature is unchanged.
- Existing `.locals 14` is unchanged; the patch uses only v0-v2 already within the declared register range.
- Branch labels remain unique and all branch targets resolve.
- Calls use existing methods: `ItemManagerLifecycleDiagnostic.dump(String)` and `WeakHashMap.clear()`.
- No new class, method or field signature is introduced.

## Acceptance checks for the new patch

After building and installing the patch:

1. Load a legacy save without `itemManagerData` after another save has already populated ItemRecords in the same process.
2. Confirm the pre-restore snapshot contains the old records.
3. Confirm the `RESTORE_NULL` post-restore snapshot has no old ItemStatusManager records.
4. Confirm the normal post-load Hero sync recreates records for eligible physical equipment, with fresh InstanceIds greater than the retained high-water mark.
5. Confirm Ground Loot records are rebound/reseeded after restore.
6. Repeat for an unsupported snapshot version if that state can be generated safely.
7. Load a valid version-1 save and confirm its import behavior remains unchanged.

**No APK build or runtime result is claimed.** This is a one-file patch candidate for the user to assemble and test.
