# Companion Grimoire EquipmentLongPress source recovery — 2026-11-20

## Current source baseline

- User-uploaded archive: `smali.zip`.
- Size: 5,637,419 bytes.
- ZIP entries: 4,940.
- Smali files: 4,723.
- ZIP integrity: passed (`ZipFile.testzip() == None`).
- SHA-256: `ddc7e6a0e28ac76e0d50319cce9e8a3e20305bf8ae8c6a3f045fc787e30b8a9a`.
- This is the active source baseline for this continuation. It supersedes older November 20 snapshots for new Companion Grimoire work.

## User correction

The user explicitly confirmed that `Companion_Grimoire_NoClassDefFound_hotfix_v6.zip` was **not applied**. No rollback or cleanup for v6 is required. Do not instruct the user to install v6.

## EquipmentLongPress class and method signature

Exact files inspected in the current archive:

- `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$EquipmentLongPress.smali`
- `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$BagDrag.smali`
- `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`
- `smali/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.smali`
- `smali/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener$1.smali`
- `smali/com/badlogic/gdx/r/a.smali`
- `smali/com/badlogic/gdx/r/a$a.smali`
- `smali/com/badlogic/gdx/scenes/scene2d/Actor.smali`
- `smali/com/badlogic/gdx/scenes/scene2d/Group.smali`
- `smali/com/badlogic/gdx/scenes/scene2d/Stage.smali`

Confirmed:

1. `EquipmentLongPress` exists in the current archive and extends `ActorGestureListener`.
2. Its override is `longPress(Actor, FF)Z`, exactly matching the parent method descriptor. The previous v6 `V` descriptor would be wrong; it is not present in the current baseline.
3. Its constructor accepts the exact `GrimoireCompanionGearV5$BagDrag` instance and calls the no-argument parent constructor.
4. `BagDrag.startLongDrag()V` exists. It only proceeds for equipment origin codes 200..211, re-reads the physical equipment item ID, and declines an empty slot.
5. The equipment Table listener order in `makeSlot(...)` is BagDrag → EquipmentLongPress → SlotTap. The long-press listener receives the same BagDrag object created for that slot.
6. `BagDrag.touchDown(...)` stores `lastEvent` for primary button 0 before validating the item source; the normal Android touch path therefore supplies the event used by `startLongDrag()`.
7. The default ActorGestureListener constructor creates a GestureDetector with a 1.1-second long-press duration. The detector invokes the virtual `longPress(Actor, FF)Z`; a true result marks that detector's long press as fired and prevents its own tap callback on release.

## Two independent long-press listeners

The equipment Table also has `SlotTap`, which independently extends `ActorGestureListener` and has its own GestureDetector.

- `EquipmentLongPress.longPress()` starts the BagDrag ghost and returns true.
- `SlotTap.longPress()` sets its `longPressed` flag, resets the parent double-tap candidate through `cancelEquipmentSlotTap()`, calls `showSlotTooltip()`, and returns true.
- Both callbacks therefore run as separate long-press handlers for the same touch. The SlotTap handler intentionally suppresses its own later tap through `longPressed`.

## Render/drag lifecycle check

A possible concern was that `SlotTap.longPress()` calls `showSlotTooltip()`, which calls parent `render()` and rebuilds the tables while EquipmentLongPress has just started a drag.

The current Scene2D implementation was inspected:

- `render()` calls `Table.clearChildren()`.
- `Group.clearChildren()` detaches each child by setting its Stage and parent to null, then clears the children array.
- This `clearChildren()` implementation does **not** call `Stage.unfocus()` or `Stage.cancelTouchFocus()`.
- `Stage.touchUp()` later processes the already registered touch-focus records, which hold the listener and listener actor references.

Therefore source inspection does not support the claim that this render necessarily cancels the active BagDrag touch focus. The apparent render-during-drag sequence is real, but a drag cancellation bug is **not confirmed** by the inspected code. Do not patch it based on that assumption.

## Current conclusion

- The original v4/v5 NoClassDefFoundError explanation (missing nested class in those patch trees) must be kept distinct from the current archive: the class and method now exist in the uploaded baseline.
- The current `longPress(Actor, FF)Z` override is correct.
- `startLongDrag()V` exists and is registered through the expected BagDrag instance.
- No code change or replacement patch is justified by this source audit alone.
- No Apktool build, APK installation, game launch, or runtime test was performed in this stage.

## Next runtime check

After building from the current source tree, test:

1. Long-press an occupied equipment slot for at least 1.1 seconds.
2. Confirm the drag ghost appears and follows subsequent pointer movement.
3. Drop into an empty backpack cell.
4. Confirm a long press followed by release does not also trigger a normal SlotTap/double-tap action.
5. Long-press an empty equipment slot; no ghost should start and no stale drag state should remain.
6. After a cancelled long press, perform a normal short tap and a new drag.

Record the actual result before changing this implementation.


## Exact source-file hashes in the current archive

| Source path | SHA-256 |
|---|---|
| `GrimoireCompanionGearV5$EquipmentLongPress.smali` | `36e2bff18402a6c69b65eea6aee17b2c455b7d77aaa3863a3f0ad870973d67a8` |
| `GrimoireCompanionGearV5$BagDrag.smali` | `75f8994b4316dad6ec4189eab13ea1576473b0c1edaf910ba314bc3b507d7f28` |
| `GrimoireCompanionGearV5$SlotTap.smali` | `bcf3100716f4d01df6ff9b6ad538cb500b24656326f7f12f9eec0b2ca1f168f0` |
| `GrimoireCompanionGearV5.smali` | `57a844b46f9e93d45a9cba17aaad3fb4a524cd4132800645e4f384e71f356e76` |
| `ActorGestureListener.smali` | `f5760c6a4dcb664fdbb9c6452c33800d8d3628f8583086fdb5a93bec3bc92a4d` |
