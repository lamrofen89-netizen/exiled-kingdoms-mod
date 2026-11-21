# Companion Grimoire tap selection / empty-slot move patch v1 — 2026-11-21

## Source
- User-uploaded archive: `smali(20261121-094209).zip`
- Size: 5,638,458 bytes
- SHA-256: `2cb1dd8857aa91bc80ba36c729aea4ec0e8c895f86e263617d7c9d94c0860a53`
- ZIP CRC passed.

## Log evidence
- Reviewed `item_manager_debug_13.txt` (1,844,832 bytes).
- No `FATAL EXCEPTION`, `AndroidRuntime`, Java exception, or Error marker found.
- Repeated call stacks show `BagTap.tap → handleBagTapTarget → moveBagSlot → Items.swapSlots`, confirming that tapping another occupied slot triggers a real slot swap.

## Root cause
The existing `handleBagTapTarget(I)V` treated every different slot as a move target whenever a bag item was selected. It did not check whether the tapped destination slot was occupied.

## Change
- Modified only `GrimoireCompanionGearV5.smali`.
- `handleBagTapTarget(I)V` now reads the tapped slot through the verified existing `NPC.bag()` and `Items.d(I)I` methods.
- If the tapped slot contains an item, call existing `showBagTooltip(I)V`: selection switches to the newly tapped item, with no inventory mutation.
- If the tapped slot is empty and a valid source item is selected, call existing `moveBagSlot(II)V`.
- Existing movement transaction remains unchanged: `Items.swapSlots`, ItemStatusManager synchronization, CompanionQuickbarHooks synchronization, selection update, and render.
- BagTap remains routed through the public owner helper, preserving the v3 fix for private-field access.

## Artifact
- `Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.zip`
- SHA-256: `e427b3c2d0882b070b6ea7ed84d6c097c78670ca28b6822efec0aa324f3acd76`
- Contains exactly one replacement file: `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`.

## Validation and status
- ZIP CRC passed; one-file payload verified.
- Smali method/field descriptors checked against the active archive.
- Helper uses `.locals 3`; highest local register is `v2`, within range.
- No Apktool build or in-game runtime test has been performed for this patch.
- Install on the exact source baseline above, retaining the already-tested v3 BagTap access-fix code. Do not combine with v2.
- Expected test: tap occupied B while A is selected → B becomes selected, neither item moves; tap empty C while A is selected → A moves to C.
