# ItemManager audit journal — Deepfrost Cognac Ground Loot (2026-11-17)

**Status: fixed and runtime-confirmed by the project owner.**

## Source baseline

- User-supplied archive: `smali.zip`
- Size: 5,626,181 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC: passed (`testzip() == None`)
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`
- `GroundLootBridge.smali` SHA-256: `857e79cbd7caa5d6766fd7c71a314566c52100c673b35bb34daf544d97c207c2`
- `ItemStatusManager.smali` SHA-256: `5285ca0a59ee2deea6fd259cfe6bd503a6c21c712fd171569e849653df3b5f5b`
- `GroundLootPickupBridge.smali` SHA-256: `6440decf212f13d5841503ac33091431dafbcf831038625380cf571b56e640cf`

This archive supersedes the 2026-11-13 baseline for subsequent work. It is a supplied Smali source archive, not an APK build.

## 1. Reproduction

Deepfrost Cognac (itemId 5037) appeared in Ground Loot as an unusable empty bag. Other potions and equipment in the same observed drop worked correctly. The Cognac is a potion by category, but it is non-stackable.

## 2. Root cause

The failure came from treating two different properties as if they were interchangeable:

- Physical stackability determines whether items can merge in an inventory slot.
- ItemManager InstanceId eligibility determines whether an individual item receives a personal identity record.

The ground-loot merge path used the physical non-stackable check as a proxy for InstanceId eligibility. It therefore attempted to transfer an InstanceId for Cognac even though Cognac is not eligible for one. The identity transfer failed and the merge path rolled back, leaving an empty/unusable ground-loot bag.

The current baseline contains the central method:

`ItemStatusManager.shouldSkipInstanceId(I)Z`

Its implementation delegates to `isEquipmentItem(I)Z` and `isStackableItem(I)Z`; it is not a generic synonym for physical non-stackability. The exact current method signature and body were checked in the supplied archive.

## 3. Patch record

Patch: `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip`

- Patch SHA-256: `15a6e7d923ba593f26e3a9479fc87bdd3ae2f5973e088650221ff35c8dac84e9`
- Seven modified Smali files:
  1. `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali`
  2. `smali/net/fdgames/mod/DropIdentityDiagnostic.smali`
  3. `smali/net/fdgames/mod/GroundLootIdentitySeed.smali`
  4. `smali/net/fdgames/mod/GroundLootBridge.smali`
  5. `smali/net/fdgames/mod/GroundLootPickupBridge.smali`
  6. `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali`
  7. `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali`

The patch keeps the physical stackability decision for physical merging and uses the separate InstanceId eligibility guard before attempting identity operations. The physical drop-quantity logic in `GrimoireGearV5.dropAmount()` was intentionally not changed.

## 4. Runtime confirmation

The project owner installed the patch and supplied a follow-up test result (Log 10):

- A save was loaded in the same ground-loot bags that had previously appeared empty.
- Deepfrost Cognac appeared in those bags after loading.
- The item could be handled through the tested operations correctly.
- The owner explicitly reported that the problem was resolved and all operations passed.

This is a user-reported in-game confirmation. The raw log is not committed; raw debug logs remain excluded by repository policy.

## 5. Audit conclusion

**Resolved.** The issue was not a general potion-drop failure and did not justify changing physical stacking rules. The defect was the incorrect coupling of physical non-stackability and InstanceId eligibility.

The audit was useful because it isolated the two independent rules and exposed adjacent call sites that needed the same eligibility distinction. The fix was narrow rather than a broad rewrite of ground-loot handling.

## 6. Validation boundaries

- Source archive ZIP integrity: checked.
- Current source method signature/body for `shouldSkipInstanceId(I)Z`: checked.
- Patch ZIP integrity and its seven-file scope: checked when prepared.
- Runtime: confirmed by the project owner in game, including previously empty bags after save reload.
- APK assembly/build: not performed or claimed in this audit.
