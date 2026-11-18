# Companion equipment drag/drop v1 — 2026-11-18

## Source baseline

- User-supplied archive: `smali(20261117-201522).zip`
- SHA-256: `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`
- The archive was checked directly before editing.

## Source findings

- Hero `GrimoireGearV5$GearSlot` is an Actor with a dedicated `GearSlot$1` InputListener. It routes drag gestures to `dragStart()`, `dragMove()`, and `dragEnd()`; the Hero page resolves hit targets across pack, equipment, and quickbar slots.
- Companion does have `GrimoireCompanionGearV5$BagDrag`. It already supports backpack↔backpack and backpack↔quickbar drag/drop, using `userObject` integer target codes and `Stage.hit()`.
- The existing Companion `BagDrag` does not support equipment targets. Companion equipment cells are Tables with `SlotTap`, not drag targets.
- Companion bag cells carry user-object codes 0..19; quickbar cells carry 100..104. This patch extends the same target-code scheme with 200..211 for equipment slots.
- Companion's existing `equipItem()` auto-selects the equipment slot (including ring selection). A new explicit-target variant is used only for drag/drop, validating the item's natural slot and allowing either ring slot.
- Equipment→backpack drag currently accepts only an empty destination cell. It uses the existing unequip operation into the first free slot, then moves that item to the requested empty cell. Occupied-cell equipment swaps are deferred.
- The companion's ItemManager owner remains `COMPANION:<spawn_id>`; no Hero inventory object is used.

## Patch

`Grimoire_Companion_Equipment_Drag_patch_v1.zip`

Contains only:
- `GrimoireCompanionGearV5.smali`
- `GrimoireCompanionGearV5$BagDrag.smali`

Behavior added:
1. Equipment cells become valid drag sources and targets.
2. Backpack→equipment drops call the explicit target-slot adapter.
3. Equipment→empty backpack-cell drops use the existing unequip and bag-move operations.
4. Existing backpack↔backpack and backpack↔quickbar drag paths remain in the same listener.
5. Empty physical equipment/bag destinations have stale ItemManager records cleared before record swaps in the updated companion equip/unequip paths.

## Static validation

- ZIP CRC passed.
- Method / `.end method` counts match.
- No duplicate or unresolved branch labels found.
- All invoked methods whose owner exists in the source archive resolve to declared methods.
- Register scan found no newly introduced out-of-range `vN` register usage.
- No APK assembly or runtime test has been performed.

## Known limits / risks

- Equipment→occupied backpack cell is not implemented yet.
- The patch adds drag gestures but does not yet reproduce Hero's full accepted-target highlighting or all visual feedback.
- Scene2D listener arbitration between `BagDrag` and the existing `BagTap`/`SlotTap` must be verified in game.
- Runtime must test bag→each equipment family, both rings, equipment→empty chosen cell, two-handed/offhand restrictions, ItemRecord/InstanceId preservation, and existing quickbar behavior.
- Treat the earlier `Grimoire_Unified_Bag_Movement_patch_v1.zip` as superseded/abandoned; do not combine or install it with this patch.

## Next stage

Implement common target highlighting and shared drag-state handling, then add equipment→occupied backpack swaps with ItemManager-safe transactional semantics. Only after Companion behavior is stable should Hero's `GearSlot$1` listener be migrated to a shared controller.


## Build failure correction — v2

The user's Apktool M 2.4.0-261111 build reported:

`Invalid register count: 6. Must be between 0 and 5, inclusive.`

Root cause: the new `dragEquipFromBag(II)V` called the six-word instance method `equipItemAtSlot(...)` using ordinary `invoke-direct {p0, v1, v2, p1, v4, p2}`. A non-range invoke register list is limited to five words.

Correction:
- Increase `dragEquipFromBag` locals from 5 to 6.
- Stage the receiver and five arguments into consecutive `v0..v5`.
- Call with `invoke-direct/range {v0 .. v5}`.
- No gameplay logic or method signature changed.

Corrected patch:
- `Grimoire_Companion_Equipment_Drag_patch_v2.zip`
- SHA-256: `8f9e742a1c386b7d5f1c1399cd4979f83071e66f0554ac3ac50433af4945d540`
- Same two files as v1.
- ZIP CRC passed.
- Scan of both patch files found no ordinary invoke with more than five explicit register words.
- Register-range scan found no out-of-range local register references in the changed method.
- No local Apktool/smali assembler executable was available; therefore v2 has not been independently assembled here. User should retry Apktool M build.
