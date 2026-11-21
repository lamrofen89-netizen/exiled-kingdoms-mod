# ItemManager F-005 — RestoreNull / Unknown-Version lifecycle audit

**Date:** 2026-11-21  
**Current source:** `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.  
**Finding status:** Runtime retention confirmed; stale identity reuse remains conditional on whether the same itemId/slot refers to a different physical item.  
**Patch candidate:** [RestoreNull / Unknown-Version Record Cleanup v1](../../patches/ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.md).

## Current source inspection

Python inspection of the current archive confirms:

- `ItemManagerPersistence.restore(Data)` checks null and version before its supported-data import.
- The version-1 branch clears `ItemStatusManager.owners` before importing records.
- `RESTORE_NULL` and `RESTORE_UNKNOWN_VERSION` previously logged and returned without clearing that map.
- `Serializer.smali` invokes `restore(itemManagerData)` after normal game-state loading, then calls Hero sync and Ground Loot bind.
- New-game initialization separately calls `ItemStatusManager.resetForNewGame()` and `ItemOwnerRegistry.resetForNewGame()`; this is not a substitute for cleanup on an ordinary legacy-save load.

## Prior user test recovered from project history

The user had already performed the multi-save test across three save files. The exact log is Library file `item_manager_debug_1(5).txt` (2026-11-17 14:52 UTC, 1,147 lines).

It contains six legacy-load events for slots 6, 4, 2, 6, 4 and 6, each with `RESTORE_NULL`. Hero records for slot 103 / itemId 100 / InstanceId 2 and slot 105 / itemId 101 / InstanceId 3 remain present across the loads. The slot-100 item changes from itemId 503 / ID 4 to itemId 505 / ID 5, then to itemId 503 / ID 6 and itemId 505 / ID 7.

This is runtime evidence that the ItemManager record map survives repeated legacy loads in one process. It is not sufficient to prove that the retained records were assigned to different physical items rather than the same continuing items represented in different save snapshots. Do not request the old three-save test again.

## Narrow correction

Clear only `ItemStatusManager.owners` in the null and unknown-version branches. Preserve canonical OwnerTokens, physical-object bindings and the monotonic `nextInstanceId` counter. Then let the already-present post-restore Hero sync and Ground Loot bind rebuild valid records for the newly loaded physical state.

This avoids importing metadata that does not exist in a legacy save while preserving collision safety for IDs already issued in the process.

## Patch candidate

- ZIP: `ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip`
- SHA-256: `5302159f96edcd1b785e3a0aa1a7be4ea2d152b8a4660762a4e7656b745660e6`
- Changed file: `smali/net/fdgames/mod/ItemManagerPersistence.smali`
- Payload SHA-256: `59400ea63bb8995f6b987b9e5aabeb94a283fc8784845f018a43a0ed650e6b35`
- ZIP integrity and static register/branch/reference checks passed.
- Not yet built or runtime-tested.

The new acceptance run should verify the cleanup and reseeding behavior after this patch. It is not a repeat of the user's prior test.
