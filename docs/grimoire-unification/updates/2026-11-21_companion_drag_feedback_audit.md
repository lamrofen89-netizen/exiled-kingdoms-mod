# Companion Grimoire drag feedback audit — 2026-11-21

## Current source baseline

- User-uploaded archive: `smali.zip`.
- Size: 5,637,752 bytes.
- ZIP entries: 4,940.
- Smali files: 4,723.
- ZIP integrity: passed (`ZipFile.testzip() == None`).
- SHA-256: `ad57b3770d7b3c7839e0bfa9f47e1e4dc77fbae949832e5f2effed24c6426145`.
- This supersedes the prior 2026-11-20 baseline `ddc7e6a0e28ac76e0d50319cce9e8a3e20305bf8ae8c6a3f045fc787e30b8a9a` for current Companion Grimoire work.

## User runtime report

- Dragging an equipped companion item to remove it works.
- Available equipment slots are not highlighted during drag.
- Drag ghost icon is not visible.
- This report confirms the equipment→backpack drag transaction works at runtime, but does not independently verify all drag directions or InstanceId cases.

## Confirmed source findings

### Ghost failure on equipment long press

`BagDrag.touchDown(InputEvent,FFII)Z` stores the callback's InputEvent object in `lastEvent`. `EquipmentLongPress.longPress(Actor,FF)Z` later calls `BagDrag.startLongDrag()V`, which passes that saved event to `beginGhost(InputEvent)V`.

This is not safe in the bundled Scene2D implementation:

- `Stage.touchDown(IIII)Z` obtains an InputEvent from the pool via `b0.b(InputEvent.class)`.
- It dispatches the event to the hit actor.
- It returns the event to the pool via `b0.a(event)` before returning from `Stage.touchDown`.
- Therefore the reference saved by BagDrag is a pooled event object after the original callback ends. Later long-press code may see a reset/reused event; in particular `getStage()` can be null, causing `beginGhost()` to exit before `Stage.addActor()`.

This is a confirmed lifecycle defect in the long-press ghost path. Fix by storing stable scalar data and the Stage reference at touchDown, not the InputEvent instance. Use the current InputEvent only during synchronous `touchDragged` callbacks.

### Drag target highlighting

`GrimoireCompanionGearV5.makeSlot(...)` chooses `slot_lit` from `selectedFromSlot`, `selectedSlot`, and `selectedItemId`. It checks `Rules.a(itemId, companion.sheet)`, two-handed main-hand restrictions, and ring slots 10/11.

The active `BagDrag.dragging` state is private to an individual BagDrag listener and is not propagated to the parent Grimoire. The target-frame selection in `makeSlot()` does not consult a drag item/source state. Thus current code has no drag-driven target-highlight path. This is the direct source explanation for the missing accepted-target highlighting.

### Existing working transaction

User explicitly confirmed equipment→backpack drag-to-unequip works. Do not change `dragUnequipToBag()`, `unequipSlot()`, `moveBagSlot()`, or ItemManager transfer semantics while implementing visual feedback.

## Current archive file hashes

- `GrimoireCompanionGearV5$BagDrag.smali`: `75f8994b4316dad6ec4189eab13ea1576473b0c1edaf910ba314bc3b507d7f28`
- `GrimoireCompanionGearV5$EquipmentLongPress.smali`: `36e2bff18402a6c69b65eea6aee17b2c455b7d77aaa3863a3f0ad870973d67a8`
- `GrimoireCompanionGearV5.smali`: `716246d9704a1f9ed309f068c67f20b3b5c1de08d86f0fe029a2c3907a233ecc`

## Implementation plan

1. Replace the saved InputEvent reference with stable Stage + Stage-coordinate fields.
2. Add parent-owned drag state (item ID and source code), separate from ordinary selection state.
3. Update existing equipment slot backgrounds while drag is active, using the same compatibility restrictions as current selection highlighting.
4. Clear drag state and restore normal backgrounds on release and touch-focus cancellation.
5. Preserve the current drag movement/unequip/equip transactions and ItemManager identity paths.

## Test status

- User runtime confirmation: equipment→backpack removal works.
- Source inspection: pooled InputEvent lifecycle and missing drag-to-highlight state confirmed.
- Candidate patch prepared locally: `Companion_Grimoire_Drag_Feedback_patch_v1.zip`, SHA-256 `7cc0f2d78152ccd1a665a8f5568704bf16981133e1404e34f5208b358169d05a`; patch notes: [patch record](../../../patches/Companion_Grimoire_Drag_Feedback_patch_v1.md).
- Patch contains only `GrimoireCompanionGearV5.smali` and `GrimoireCompanionGearV5$BagDrag.smali`.
- Static validation passed: ZIP CRC, exactly two files, balanced methods, resolved branch labels, local-register bounds, and checked method signatures.
- No Apktool assembly, APK build, install, launch or runtime validation of the visual fix performed.
- Log `item_manager_debug_10.txt` contains only a session-start/UI-lifecycle line; it does not contain drag diagnostic evidence and was not published.

## Immediate next step

Implement the visual-only changes against the exact source SHA above. Then run static Smali validation and prepare a patch containing only changed files. Keep InstanceId and movement transactions untouched.
