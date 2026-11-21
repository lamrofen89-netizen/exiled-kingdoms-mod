# Companion Grimoire regression review — 2026-11-21

## Tested candidate and user feedback

Candidate: `Companion_Grimoire_Drag_Feedback_patch_v1.zip`.

User reports:
- Working: drag from backpack toward equipment (target feedback appears), equipment long-press Ghost appears, Ghost follows pointer, drag cancellation clears feedback.
- Regression: releasing an equipped item over backpack does not unequip it.
- UX: accepted-target highlight is too faint compared with the hero Grimoire; user supplied video `734282.mp4` as visual reference, with hero Grimoire shown near the end.
- Regression/missing behavior: moving items within companion backpack by drag or tap does not work.

## Source baseline actually inspected

- Current upload: `smali.zip`, materialized as `smali(20261120-214248).zip`.
- Size: 5,638,229 bytes.
- ZIP entries: 4,940; CRC passed.
- SHA-256: `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`.
- Important correction: previous audit's SHA `ad57...` was not the hash of this exact current upload. Use the hash above for this regression review.

## Confirmed source findings

### A. Drop/unequip release ordering

In `GrimoireCompanionGearV5$BagDrag.touchUp()` the current order is:

1. Clear `dragging` and Ghost.
2. Call `endDragFeedback()`.
3. `endDragFeedback()` calls `render()`, which calls `clearChildren()` on the left/right tables and recreates the slot actors.
4. Only after rebuilding does `touchUp()` call `Stage.hit(stageX, stageY, true)` and `findSlot()`.
5. Only if a target index is found does it call `dragUnequipToBag()`.

This makes target picking depend on newly rebuilt Table actors before their layout has necessarily been validated. This is the leading source-level explanation for the confirmed no-op release. Fix by resolving the target index against the pre-render actor tree before clearing/rebuilding feedback, then clear feedback and dispatch the saved integer target. Do not modify `dragUnequipToBag()` or ItemManager transaction logic.

### B. Tap-to-move is absent

- `BagTap.tap()` only calls `showBagTooltip(slot)`.
- `showBagTooltip()` selects the item and calls `render()`.
- It never checks an existing selection and never calls `moveBagSlot()`.
- `moveBagSlot(source,target)` exists and uses `Items.swapSlots()`, `ItemStatusManager.swapSlots()`, and Quickbar retargeting.
- Hero Grimoire's `GrimoireGearV5.tap(GearSlot)` explicitly handles a selected backpack item followed by tapping another backpack cell and calls `moveInPack(source,target)`. Companion Grimoire lacks equivalent stateful tap handling.
- Add companion tap-selection/target logic, preserving explicit card action behavior and avoiding accidental equip/use on a second tap to a different cell.

### C. Drag-to-move path exists, but needs release fix

- `BagDrag.touchDragged()` activates after movement threshold and calls `beginDragFeedback()`.
- `touchUp()` has a backpack-to-backpack branch that calls `moveBagSlot(source,target)`.
- That branch is downstream of the same `endDragFeedback()->render()->Stage.hit()` ordering defect.
- Thus both drag-to-move and equipment→backpack release can be affected by target resolution after rebuild.

### D. Highlight visual parity

- Companion `makeSlot()` and `buildBag()` currently use the `slot_lit` atlas region for selection/compatibility.
- Hero Grimoire uses a richer per-slot `hover` / `accept` state during drag and updates the target actor visuals as the pointer moves.
- User video shows the expected stronger hero-style gold/bright target treatment.
- The companion highlight should be upgraded to visibly match the hero's accepted-target state, not merely switch to the faint static `slot_lit` region. Keep compatibility rules already implemented.

## Patch plan

1. In `BagDrag.touchUp()`, compute `targetSlot = findSlot(Stage.hit(...))` before calling `endDragFeedback()`. Ensure cleanup runs on every exit path. Dispatch using the saved integer after cleanup. Avoid rebuilding before target resolution.
2. Restore tap-to-move parity with hero Grimoire using selected bag slot state and `moveBagSlot()`; occupied targets should follow existing swap semantics.
3. Make accepted equipment target highlight visually match hero Grimoire. Compare exact hero slot rendering/hover/accept logic in the same Smali archive.
4. Keep Ghost lifecycle fix.
5. Keep `dragUnequipToBag()`, `unequipSlot()`, `moveBagSlot()` transfer and ItemManager identity mechanics intact except the intended UI invocation.
6. Build a ZIP containing only modified Smali files; run static checks. Do not claim Apktool build or runtime success without doing them.

## Runtime acceptance after next patch

- Backpack → compatible equipment: highlight is clearly visible.
- Equipment → empty backpack: unequip occurs on release; InstanceId preserved.
- Backpack → backpack drag: item moves/swaps.
- Backpack → backpack tap: select source, tap destination, item moves/swaps.
- Cancel drag: no mutation; Ghost/highlight clear.
- Quickbar and ordinary tap/card actions remain intact.

No code patch was created in this regression review.


 
## Follow-up implementation checkpoint — 2026-11-21

The review above records the state before the follow-up candidate was prepared. Subsequent exact-source work confirms:

- The active archive is `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`.
- Both v1 payload files are already byte-identical to the active source.
- Candidate `Companion_Grimoire_DragTap_Regression_patch_v2.zip` was prepared (SHA-256 `593cf13d09344c381a82db03821c60a0959439178c3a3d1f6815ad85685da309`). It contains only BagDrag and BagTap.
- v2 resolves the target actor before `endDragFeedback()` rebuilds the UI, and adds bag tap-to-move through the existing `moveBagSlot()`.
- Static label/register/ZIP checks passed. No Apktool build or runtime test.
- Hero-style halo rendering remains open and is not included in v2.
- Patch registry and project handoff were updated; see [v2 patch notes](../../../patches/Companion_Grimoire_DragTap_Regression_patch_v2.md).
