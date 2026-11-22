# Forge equipped-stat refresh patch v1

## Base archive
- `smali.zip` SHA-256: `f0ac104013881fba2e639316c7181da305d83e7e47b614a1ab45683c70b94270`
- 4,962 ZIP entries; 4,745 Smali files; CRC passed.

## Patch archive
- `Forge_Stat_Refresh_patch_v1.zip`
- SHA-256: `4a42b9608c1801ce21f9cd65db635ba52cfbf1f2f1fad003707128d2e83282af`

## Files
- New: `smali/net/fdgames/mod/ForgeStatRefreshBridge.smali`
- Modified: `smali/net/fdgames/mod/ForgeSelectionBridge.smali`
- `README.md`

## Behavior
After `ForgeSelectionBridge.upgrade(I)Z` has validated the selected physical item and InstanceId, written `FORGE_UPGRADE_LEVEL`, and read the status back, it calls `ForgeStatRefreshBridge.refreshHeroEquipment(owner, slot, itemId)`.

The new helper:
- accepts canonical equipment slots 100..111 and positive itemId;
- resolves `GameData.O().player.sheet`;
- verifies exact object identity `sheet.inventory == selectedOwner`;
- invokes `CharacterSheet.a0()V` only for the live hero inventory;
- does not refresh backpack slots 0..19 or non-hero owners.

## Design boundary
This patch only refreshes already-supported Armor/Damage calculations. It does not add HP, Mana, resistance or trait bonuses. The current `ForgeParameterBridge.describe()` only advertises Armor and Damage upgrades.

## Static validation
- All referenced class, field and method signatures were checked in the base archive.
- Local register bounds and branch-label structure were checked for both changed Smali files.
- Patch ZIP contains exactly two Smali files and README; ZIP CRC passed.
- SHA-256 recorded above.

## Not performed
- Smali assembly / Apktool build.
- APK installation or runtime testing.

## Runtime test matrix
1. Upgrade equipped armor and verify defense updates immediately.
2. Upgrade equipped main-hand weapon and verify min/max damage updates immediately.
3. Upgrade equipped off-hand item and verify off-hand damageBonus updates immediately.
4. Upgrade a backpack item and verify no character-stat refresh is triggered.
5. Verify no crash if player/sheet is unavailable or the owner is not the live hero inventory.

## Implementation caveat
`GameData.O()` is a lazy singleton accessor. Forge is entered from the live-world RestPoint `H10_forge`, so GameData is expected to be initialized in this flow. The helper also checks player, sheet and inventory identity. A future strict no-create design can add a non-creating peek accessor to GameData.
