# ItemManager F-016 Consistency Diagnostics patch v1.1

**Date:** 2026-11-21  
**Status:** diagnostic candidate; not yet integrated, APK-built, installed or runtime-tested.

## Artifact identity

- ZIP: `ItemManager_F016_Consistency_Diagnostics_patch_v1_1.zip`
- ZIP SHA-256: `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`
- Payload: `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali`
- Payload SHA-256: `3d93bf3f99f9fbc763774059cabcba09c0f7c0dbe4e17995255f3226c12a194f`
- Exactly one replacement file; ZIP CRC passed.
- Preparation base: `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9` (5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files).

## Purpose

This is a read-only diagnostic overlay for F-016. It does not attempt to clean, repair, create or move ItemRecords.

The current source already contains `auditBag()`, `auditEquipment()`, and calls from the existing Hero and Companion bridges. The diagnostic class is disabled by default. This patch enables it and adds an explicit positive-`InstanceId` check.

For every scanned slot it logs the physical itemId and the ItemRecord found by owner + slot, including InstanceId. Expected/diagnostic statuses include:

- `RECORD_MATCH`: physical itemId matches the record and InstanceId is positive.
- `INVALID_INSTANCE_ID`: itemId matches but InstanceId is zero or negative.
- `RECORD_ITEM_MISMATCH`: physical and record itemIds differ.
- `ORPHAN_RECORD_EMPTY_SLOT`: an ItemRecord exists while the physical slot is empty.
- `MISSING_IDENTITY_RECORD`: an eligible equipment item has no ItemRecord.
- `STACKABLE_NO_RECORD`: stackable item without an individual identity record; expected.
- `NON_EQUIPMENT_NO_RECORD`, `UNKNOWN_ITEM_NO_RECORD`, `EMPTY_NO_RECORD`: other diagnostic states.

The bag scan checks slots 0..19. The equipment scan checks 12 mapped equipment keys. Existing `IM_SLOT` trace rows provide owner token, object class, object identity and slot context adjacent to the physical audit output.

## Static verification

Checked against the exact base archive:

- Required method signatures exist: `Items.d(I)I`, `CharacterSheet.e(I)I`, `ItemStatusManager.getRecordAtSlot(Object,int)`, `isKnownItem`, `isStackableItem`, `isEquipmentItem`, `ItemManagerTraceDiagnostic.logSlot`, and `ItemStatusDebugLog.logText`.
- `ItemRecord.itemId` and `ItemRecord.instanceId` fields exist.
- Existing audit callsites are present in `HeroItemManagerBridge` and `GrimoireCompanionGearV5`; no new hooks were added.
- Method-scoped branch labels and local-register bounds passed the Python structural scan.
- The InstanceId branch was explicitly checked: positive → `RECORD_MATCH`; zero/negative → `INVALID_INSTANCE_ID`.
- ZIP CRC passed.

No Apktool/Smali assembly or APK build was performed. Runtime compatibility is not yet established.

## Version correction

The initially uploaded `ItemManager_F016_Consistency_Diagnostics_patch_v1.zip` (ZIP SHA-256 `0d6a5b99c5d70deffff9af1daf19f02d78de51363a28b31fb690cc6b537207ec`) is withdrawn and must not be installed. Its InstanceId status branch was inverted. v1.1 corrects that branch and contains only the one replacement Smali file.

## Test protocol

1. Apply v1.1 only over the stated base, then build with the user's Apktool environment.
2. Load the test save and open Hero Grimoire/gear.
3. Open each companion's Grimoire/gear in turn (Amarisa, Grissenda, Hirge, Adaon) so the existing hooks scan each bound object.
4. Perform representative bag moves and equip/unequip operations, save, fully stop the app, reload, and scan again.
5. Preserve the complete `item_manager_debug.txt`.

Review `ORPHAN_RECORD_EMPTY_SLOT`, `RECORD_ITEM_MISMATCH`, `INVALID_INSTANCE_ID`, and `MISSING_IDENTITY_RECORD`. Treat `STACKABLE_NO_RECORD` as expected. When comparing IDs across the whole log, distinguish physical object identity and role: multiple `Items` objects can share an OwnerToken.

## Limits

This patch does not enumerate every ItemRecord in every registry owner independently of the physical objects reached by the existing UI hooks. It does not automatically calculate cross-container duplicate InstanceIds. Those checks require a complete log reconciliation and careful handling of legitimate aliases. F-016 remains open until the runtime evidence is reconciled and unexplained mismatches are resolved.
