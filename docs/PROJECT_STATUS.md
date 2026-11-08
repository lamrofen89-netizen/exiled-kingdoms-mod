# Project status and handoff

Last consolidated: 2026-11-08. This is a handoff snapshot, not a claim that every listed item is complete.

## Android modding baseline

Current Smali archive supplied for the ItemManager audit:

- File: `smali.zip`
- Size: 5,566,318 bytes
- SHA-256: `a5254b6e57e6d17835d97257415938d803ebb28c37f6abd8227dbc339d6328b6`
- 4,681 Smali files; 4,898 ZIP entries.

Do not assume a patch applies to a different archive. Recheck the exact base before modifying.

## Confirmed / previously tested

The Companion → Hero bridge class used by the v2 patch is published at [verified-smali/CompanionBagTransferBridge.smali](../verified-smali/CompanionBagTransferBridge.smali). The class is a source reference, not a standalone patch; see [cold-start handoff](COLD_START.md) for exact limitations.

- `ItemManager_Companion_Sale_SlotMove_patch_v2` was installed by the user.
- Companion → Hero non-stackable transfer preserved InstanceId in two observed runtime cases under patch v2:
  - itemId 2502, Companion slot 6 → Hero slot 10, InstanceId 329 → 329.
  - itemId 181, Companion slot 8 → Hero slot 15, InstanceId 35 → 35.
- Drop of non-stackable items from hero and companion backpacks preserved distinct InstanceIds in the observed test.
- Ground Loot TAKE ALL did **not** preserve InstanceIds in the observed log; it bypassed the single-item pickup bridge.
- Hero → Companion v1: itemId 2502 transferred successfully, Companion slot 6, InstanceId 329 → 329.
- Hero → Companion v1: itemId 151 physically moved but had InstanceId 0. The log had no `HTC_BEGIN_ACCEPTED`; source Hero slot 0 had no ItemManager record, so v1's existing-record-only guard rejected the transaction.
- Hero → Companion v2 is a static correction that creates a source record on demand after validating the exact physical item and owners. **APK build and runtime test are pending; do not treat it as confirmed.**
- Sale and internal slot-move paths were not proven by the cited runtime log.
- Companion equipment equip/unequip behavior is not runtime-confirmed.

## Static finding: companion equipment ownership

The exchange window's selected Character changes when the companion equipment toggle is used. `CharacterInventory` equip/unequip methods invoke `HeroEquipmentItemBridge`, but that bridge binds `GameData.backpack` as `HERO:PLAYER`.

Static inspection therefore indicates companion equipment operations can be recorded under the hero owner instead of a distinct companion owner. This is a static code finding, not a runtime-confirmed failure. Do not patch until the companion inventory owner anchor and exact transfer semantics are verified.

## Next work

1. Validate Hero → Companion v2 by build and runtime test, including item with no prior record and failed destination add.
2. Continue static audit of `GrimoireGearV5`, `GrimoireCompanionGearV5`, `CharacterSheet`, `CharacterInventory`, and `NPCBagLootable`.
3. Determine a safe companion equipment bridge with explicit companion owner context.
4. Separately implement/audit Ground Loot TAKE ALL batch transfer.
5. Audit sale and internal drag/swap paths with explicit runtime markers.
6. Audit persistence and owner rebind separately from per-level save files.
7. Audit MapContainer and WorldContainer binding.
8. Do not implement broad cleanup/reset behavior without evidence.

## Historical notes

Older Ground Loot audit documents refer to earlier Smali hashes and older runtime logs. They remain historical references and must not override the current archive or newer runtime evidence.
