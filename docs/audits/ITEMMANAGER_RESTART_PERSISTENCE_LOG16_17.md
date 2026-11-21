# ItemManager independent restart validation — logs 16 and 17

**Date:** 2026-11-21  
**Companion:** Amarisa  
**Test sequence:** log 16 = first load, companion item operations, save, full game stop; log 17 = fresh process load and further companion item operations.  
**Source archive inspected:** user-uploaded `smali.zip`, SHA-256 `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`.

## Result

The save/restart/load pipeline completed in both directions:

- Log 16: `LOAD_SUCCESS` at line 297. Two `SAVE_WRITTEN` events at lines 3155 and 3195. The log then records `GAME_LEVEL_RESET` and `GAME_DATA_RESET`; the user confirms a full game stop after saving.
- Log 17: `LOAD_SUCCESS` at line 316, followed by a further `SAVE_WRITTEN` at line 2785.
- Neither log contains `ERROR`, `EXCEPTION`, `CRASH`, `FAIL`, or `DUPLICATE` markers.

This is independent evidence that the persistence pipeline survives a full process stop and a fresh load on a different character/save context. It does **not** establish that every ItemRecord in the restored registry corresponds to a physical item.

## Important distinction: stale empty-slot records

Log 16 contains six `SLOT_ITEM_MISMATCH_OLD` events in total:

- Four relate to the Hero equipment audit.
- Two relate to Amarisa's companion bag:
  - line 1257: bag slot 1 had stale record item 311 / InstanceId 5 while the physical slot was empty and an item 314 was being added.
  - line 1450: bag slot 2 had stale record item 391 / InstanceId 3 while the physical slot was empty and item 120 was being added.

Those two stale records were cleared/replaced during the corresponding unequip transactions. That is recovery by later slot mutation, not proof that the initial restore was clean.

Log 17 contains no `SLOT_ITEM_MISMATCH` event, but its physical audit still shows records attached to empty companion bag slots:

- At lines 435–436: slots 3 and 4 have physical itemId 0 but retain records 314 / InstanceId 7 and 391 / InstanceId 8.
- At lines 446 and 448–451: slots 14 and 16–19 are physically empty but still have records for item 120.
- The final pre-save audit at lines 2643, 2645, 2655, 2657, 2659 and 2660 again shows empty physical slots with records:
  - slot 2 → item 120 / InstanceId 12
  - slot 4 → item 391 / InstanceId 8
  - slot 14 → item 120 / InstanceId 15
  - slot 16 → item 120 / InstanceId 11
  - slot 18 → item 120 / InstanceId 13
  - slot 19 → item 120 / InstanceId 14
- The same records are included in the save capture at lines 2767–2771 and 2776.

Therefore, the absence of a mismatch marker in log 17 must not be read as a clean registry. Empty physical slots with stale ItemRecords are still persisted. This is a separate cleanup gap from successful persistence serialization/restoration.

## Current conclusion

1. **Persistence lifecycle:** independently confirmed across a full stop/restart.
2. **Companion item operations:** continued after reload without a logged fatal error.
3. **Empty-slot cleanup:** still open. Physical itemId 0 with a non-null ItemRecord is not consistently removed by the audit path; touching a stale slot can clear/replace it, but untouched stale records survive and are saved again.
4. No ItemManager patch was created from these logs. Do not clear records globally until the exact empty-slot cleanup rules and legitimate equipment/bag slot aliases are verified.

## Next research

- Trace the physical-audit branch for bag slots where `physicalItemId == 0` and a record exists.
- Verify whether any empty bag slot may legitimately retain an ItemRecord due to the original game's item-container model. Current evidence points to stale records, but the cleanup must be checked against the source's supported owner/slot mappings.
- Compare the stale slot records before/after the first operation that touches each slot.
- Keep this investigation separate from the Grimoire label/halo UI patch.


## Source-level explanation of stale empty-slot records (2026-11-21)

The current Smali explains why these records are not detected or removed automatically:

- `ItemManagerPhysicalAudit.auditBag()` loops bag slots 0..19 but calls `auditSlot()` only when the physical itemId is positive (current `ItemManagerPhysicalAudit.smali`, lines 18–29). Empty physical slots are logged, then skipped. The class explicitly documents that it does not create or repair records; `auditSlot()` only reads `getRecordIfExists()` (lines 68–69 and 149–197).
- `ItemStatusManager.getRecord()` returns null immediately when itemId <= 0 (lines 32–43); that path does not clear the existing slot record.
- `ItemManagerPersistence.capture()` serializes eligible records already present in the owner map (lines 54–97), without checking the physical inventory.
- `ItemManagerPersistence.restore()` recreates every valid persisted record by owner and slot (lines 182–216), also without checking physical inventory.
- Generic `Items.j(I)` physically empties a slot but does not clear ItemStatusManager itself (current `Items.smali`, lines 1102–1165). Some transaction callers explicitly clear the record; equipment-transfer callers instead move it with `swapSlots()`. Adding a global clear inside `Items.j()` would therefore be unsafe without transaction-aware handling.

This is a registry-vs-physical reconciliation gap, not a failed save/load. The physical audit is intentionally read-only. A future fix should be a separate owner-aware reconciliation pass after Hero/Companion inventories and equipment are bound, and must first account for valid bag/equipment slot aliases and InstanceId transfers. No cleanup patch is authorized by the present evidence.

Relevant current file hashes:
- `ItemManagerPhysicalAudit.smali`: `9e64e835b0386e0f8787955936be3e7d68e5ccfb62ed5e9ede400f3ff55f5f24`
- `ItemStatusManager.smali`: `5285ca0a59ee2deea6fd259cfe6bd503a6c21c712fd171569e849653df3b5f5b`
- `ItemManagerPersistence.smali`: `d4b7bdfd2dfcd1f041a7bf1904bd24bda3f987587af9b0a6e7fb4c89bad2a988`
- `Items.smali`: `2a297e8bf6a91fb203bd0a90c8f6852de306895c898862e8d33b39db4fb7fea9`
