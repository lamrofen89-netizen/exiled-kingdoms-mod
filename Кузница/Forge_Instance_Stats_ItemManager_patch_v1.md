# Forge per-instance stat application patch v1

## Base

- Base archive: `smali.zip` (2026-11-22 current upload)
- Base SHA-256: `ed6e20a1ca6768cb1a9fed723e62e3f591811f4714f238fb7d1caa7d601349`
- Patch ZIP SHA-256: `3f67cadbffdf44b14b6d0b3b0fb4ad2e3941a7920bf90009f2f4adb039a8f8b1`

## Files

- `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali`
- `smali/net/fdgames/mod/ForgeSelectionBridge.smali`

## Behavior

The current Forge UI already displays the selected item's `armorBonus + level` and `damageBonus + level`. The upgrade level is stored in the ItemManager `ItemRecord` under `FORGE_UPGRADE_LEVEL`.

This patch connects that stored per-instance level to the existing gameplay calculations:

- `CharacterInventory.u()V`: adds the level to `armorBonus` for each of the 12 canonical equipment slots (slot keys 100–111, with HeroItemManagerBridge's slot-code mapping).
- `CharacterInventory.m()I`: adds the level to the off-hand `damageBonus` calculation (canonical slot 101).
- `ForgeSelectionBridge.upgrade(I)Z`: after a successful upgrade, refreshes `CharacterInventory.u()` if the selected item was equipped, so cached defense is recalculated immediately.

## Identity guarantees

- Reads use `ForgeUpgradeData.getLevel(owner, canonicalSlot, itemId)`.
- That helper performs a read-only lookup and returns zero if no existing ItemManager InstanceId/record exists.
- The status belongs to the ItemRecord, not to the shared `Rules.Item` definition.
- The existing owner aliasing and slot movement logic in ItemManager remain responsible for keeping the record with the physical item.
- No new persistence format is introduced.

## Scope

This is the first gameplay connection for the stat fields already exposed by the Forge panel. It does not add new upgradeable stat types, gold/material costs, reputation thresholds, or price formulas. Main-hand weapon min/max damage in `WeaponStats` is not modified; the current patch covers the existing `damageBonus` path, which the current source reads for off-hand damage.

## Verification status

- Static source checks and slot mapping review: passed.
- ZIP CRC: passed.
- Apktool/Smali assembly: not performed (assembler unavailable in this environment).
- APK build and in-game runtime test: pending.
- Status: candidate patch, not yet verified-smali.

Recommended runtime matrix:
1. Upgrade two identical armor items to different levels; verify only the selected instance changes.
2. Move an upgraded item between backpack slots and verify its level follows the item.
3. Equip and unequip upgraded armor; compare defense before/after.
4. Upgrade an equipped armor item and confirm defense refreshes immediately.
5. Test off-hand damage with an upgraded off-hand item.
