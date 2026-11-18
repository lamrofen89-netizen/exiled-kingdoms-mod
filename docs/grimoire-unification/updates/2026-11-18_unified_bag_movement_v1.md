# Grimoire interaction unification — first implementation slice

Date: 2026-11-18

## Scope and prior audit check

The existing repository contains related Grimoire/UI research, but no completed audit dedicated to unifying Hero and Companion item interaction.

Relevant prior work:
- `docs/research/HYBRID_RESEARCH.md`, section **Active windows and item-detail composition comparison (2026-11-17)**: records the active `GrimoireGearV5` coupling, item-detail implementation, `CompanionItemDialog`, dialog bases, and the need to avoid rewriting the large Hero page.
- The same research journal records Grimoire page-curl, page gesture, swipe exclusion, and input-processing findings.
- `docs/itemmanager-audit/archive/source-baseline-2026-11-14-15/ItemManager_Audit_v1_5_3_CORE.md`, section 38.2: examines companion slot creation, bag binding, and equip/unequip ItemRecord swaps.
- These are useful partial audits, not a complete interaction-parity design.

## Exact source baseline

User-supplied archive: `smali(20261117-201522).zip`

- Size: 5,626,348 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- SHA-256: `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`
- ZIP CRC: passed

All changes in this update are tied to this exact baseline.

## Confirmed interaction differences

### Hero Grimoire

`GrimoireGearV5` has a richer slot interaction architecture:
- `GearSlot` extends Scene2D Actor and implements `GrimoireV5$Grabbable`.
- Its input listener tracks press/drag state and routes to `dragStart`, `dragMove`, and `dragEnd`.
- The page owns `select(area,index)`, `selectedItem()`, `itemAt(area,index)`, `moveInPack`, `equipFromPack`, and `unequip`.
- Drag targets include backpack, equipment, quickbar and portrait/equip behavior.

### Companion Grimoire

`GrimoireCompanionGearV5` uses separate listeners:
- `BagDrag` handles backpack-to-backpack movement and backpack/quickbar binding.
- `BagTap` selects the backpack item and opens its card.
- `SlotTap` selects equipment for the card or unequips when the same slot is tapped again.
- `CardAction` dispatches explicit equip/use/drop/quickbar actions.
- Equipment slot actors created by `makeSlot` have `SlotTap`, but no equivalent of Hero `GearSlot` drag listener.
- Companion selection state exists (`selectedItemId`, `selectedSlot`, `selectedFromSlot`), but it is not the same interaction state machine as Hero.

Therefore the divergence is architectural, not merely visual.

## First shared component implemented

New helper:
- `smali/net/fdgames/mod/GrimoireBagMoveOps.smali`
- Public API: `moveOrSwap(Items, fromSlot, toSlot)Z`

Both Hero `moveInPack` and Companion `moveBagSlot` now delegate their physical backpack move/swap to this shared helper.

Behavior:
1. Validate object, indices, source occupancy and distinct source/destination.
2. If destination is physically empty, move the complete physical slot (item and stack quantity) using `Items.moveSlot`.
3. If destination is occupied, obtain one physically free temporary slot through the verified `Adapt.getFreeSlot(Items)` API and perform a three-step swap.
4. Keep ItemManager records synchronized with each physical step.
5. Before moving a record, inspect it with `ItemStatusManager.getRecordAtSlot`. If no source record exists, clear a stale destination record. If the record's `itemId` does not match the physical item being moved, clear the mismatched source record and destination record rather than propagating the mismatch.
6. Preserve existing UI-specific quickbar updates in the callers:
   - Hero uses `retargetQuick` for move-to-empty and `swapQuick` for a swap.
   - Companion calls `CompanionQuickbarHooks.onBagSlotsSwapped`.

This replaces Companion's previous direct `Items.swapSlots` + `ItemStatusManager.swapSlots` behavior with the same move/swap semantics used by Hero, while centralizing the physical/identity operation.

## Patch

`Grimoire_Unified_Bag_Movement_patch_v1.zip`

Contains exactly three files:
1. New `GrimoireBagMoveOps.smali`
2. Modified `GrimoireGearV5.smali`
3. Modified `GrimoireCompanionGearV5.smali`

Patch SHA-256: `c94b866e364af99be7dfa5cf2ed22c1bb383d2fcbb5c9807cb99decca7319051`

ZIP integrity: passed. Per-file signatures and method/field references were checked against the exact baseline.

## Static verification performed

- Verified the exact declarations for `Items.moveSlot(II)V`, `Adapt.getFreeSlot(Items)I`, `ItemStatusManager.getRecordAtSlot(Object,I)`, `moveSlot(Object,II)`, `clearSlot(Object,I)`, and companion quickbar remapping.
- Verified `ItemRecord.itemId:I`.
- Helper uses `.locals 4` in its main method and `.locals 2` in its record helper; no register above the declared local range is used.
- Python state-model checks passed for:
  - move into empty slot preserving InstanceId;
  - overwrite/clear of stale record in empty destination;
  - swap of two tracked items preserving both IDs;
  - refusing occupied-slot swap when no temporary free slot exists, without mutating state.
- ZIP CRC passed.

## Not done / limitations

- No Apktool executable is available in the current working environment; this patch has **not** been assembled into an APK.
- No device/runtime test has been performed.
- This is the first shared data-operation component, not the completed unified input controller.
- Dragging between backpack and equipment, equipment-to-backpack drag with a chosen destination, unified selection/target highlighting, and shared drag ghost/input listener remain the next implementation stage.
- Do not describe the two Grimoire interfaces as fully unified yet.

## Next implementation stage

1. Add a shared interaction controller/listener for bag and equipment slot actors, initially adapting Companion to Hero's drag semantics.
2. Support bag → compatible equipment slot and equipment → selected bag slot, preserving companion-specific equipment rules (ring choice, offhand/two-handed behavior, class restrictions).
3. Keep owner binding and ItemManager operations in the adapters, not in presentation code.
4. Once Companion behavior matches Hero, refactor Hero's existing GearSlot listener onto the same controller in a separate, narrowly scoped change.
5. Runtime-test both grimoire paths before extending the shared controller further.
