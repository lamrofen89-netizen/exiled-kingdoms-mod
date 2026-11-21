# Companion Grimoire drag/drop regression patch v2

## Base source

- Archive: `smali(20261120-214248).zip` (user upload `smali.zip`).
- SHA-256: `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`.
- Size: 5,638,229 bytes; 4,940 ZIP entries; ZIP CRC passed.

## Artifact

- Local ZIP: `Companion_Grimoire_DragTap_Regression_patch_v2.zip`.
- SHA-256: `593cf13d09344c381a82db03821c60a0959439178c3a3d1f6815ad85685da309`.
- Contains exactly:
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$BagDrag.smali`
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$BagTap.smali`

## Changes

1. In `BagDrag.touchUp()`, resolve `Stage.hit()` / `findSlot()` before `endDragFeedback()`. The latter calls `render()` and rebuilds the slot actor tree. The saved integer target is dispatched after Ghost/feedback cleanup.
2. In `BagTap.tap()`, when a bag item is already selected, tapping a different bag cell calls the existing `moveBagSlot(source,target)`. Occupied destinations use existing `Items.swapSlots()` behavior; ItemStatusManager and Companion Quickbar synchronization remain in the existing method.
3. Explicit card actions remain separate; the second tap does not call equip/use.

## Static validation

- ZIP CRC passed; exactly two files.
- Branch labels: no duplicate labels or unresolved branch targets in changed listener files.
- Local register scan passed after increasing BagTap.tap() locals from 2 to 3.
- Existing method references used by the patch were checked in the exact base archive.
- No Apktool build, APK build, install, launch or runtime test was performed.

## Not included / still open

- Strong Hero-style `halo` / `hover` / `accept` rendering is not implemented in v2. Hero uses a custom GearSlot draw path that paints the `halo` region; Companion still uses `slot_lit` backgrounds. A separate visual implementation is required.
- Runtime acceptance is pending for equipment→bag release, bag→bag drag, bag→bag tap/swap, cancellation and preservation of Quickbar/card actions.
