# Companion Grimoire BagTap access fix patch v3

## Base
- Source archive: `smali(20261120-214248).zip`
- SHA-256: `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`

## Artifact
- ZIP: `Companion_Grimoire_DragTap_AccessFix_patch_v3.zip`
- SHA-256: `efd127d1806526e12ea1f6cbb9a66881903348d1710c774f64b722dbd01e8b7d`
- Exactly two files:
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$BagTap.smali`

## Fix
The v2 BagTap listener directly read private parent fields `selectedFromSlot`, `selectedItemId`, and `selectedSlot`, causing Android runtime `IllegalAccessError`.
v3 moves this state inspection into a new public owner method `handleBagTapTarget(I)V` in `GrimoireCompanionGearV5`. BagTap calls that method and no longer directly references those private fields. Selection/move/swap behavior is unchanged.

## Static checks
- ZIP CRC passed; exactly two entries.
- BagTap has no direct references to the three private selection fields.
- New helper uses one local register (v0) and only existing public methods `moveBagSlot(II)V` and `showBagTooltip(I)V`.
- No Apktool build or runtime test performed.

## Separate known crash
An older crash report `crash_1795202745052.txt` shows NPE in `cancelEquipmentSlotTap()` because its receiver is null, called by `SlotTap.tap()`. This is a separate path and is not changed by v3 pending exact source/path verification.
