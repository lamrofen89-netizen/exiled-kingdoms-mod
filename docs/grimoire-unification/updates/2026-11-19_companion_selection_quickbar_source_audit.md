# Companion Grimoire selection and Quickbar source audit — 2026-11-19

## Scope and recovery

This note continues the earlier conversation “Аудит холодного старта”. It does not repeat the Hero Grimoire audit or the Hybrid GameHud audit. Findings below are source-level observations from the newest user-uploaded archive available in the current conversation.

## Exact source baseline inspected

- Archive: `smali(20261119-083834).zip` (user-uploaded `smali.zip`).
- Size: 5,630,815 bytes.
- ZIP entries: 4,937.
- Smali files: 4,720.
- ZIP CRC: passed (`ZipFile.testzip() == None`).
- SHA-256: `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- This is newer than the previous main-project checkpoint `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d` and contains one additional archive entry/Smali file plus changed Grimoire files, as also noted in the Hybrid research cold-start. Treat `48c0...` as the previous baseline, not the source for any new Grimoire edit.
- No source was modified in this audit. No APK build, install or runtime test was performed.

## Prior user/runtime evidence recovered

- Log 19: user reported tests 3–6 failed. Tapping an equipment item only selected it; double tap did not move it to the bag; tapping another equipment slot did not change the visible selection; empty equipment slots did not highlight.
- Terminology: “снять предмет” means moving the item into the companion backpack. Do not describe it as a different operation from “снять предмет в сумку”.
- The earlier `Companion_Grimoire_DoubleTap_Unequip_patch_v1.zip` changed `GrimoireCompanionGearV5.smali` and `GrimoireCompanionGearV5$SlotTap.smali`. Its intended behavior was single tap = select, same-slot second tap within 450 ms = unequip to bag, later tap = select; long press resets the pending tap. Static checks passed, but no Apktool build or install was done. Its application after Log 19 is not confirmed. The current archive still has no `lastTap`/`lastTapTime` logic in Companion `showSlotTooltip`, so this timing patch is not integrated in this source snapshot.
- Companion selected-item accessor fix is user-confirmed to have removed the `IllegalAccessError`. Log 16 supports correct unequip commit and InstanceId preservation; Log 19 supports physical slot/ItemManager record alignment. These do not prove selection UI behavior.

## Exact Companion selection event path in current source

Files:
- `GrimoireCompanionGearV5$SlotTap.smali`
- `GrimoireCompanionGearV5.smali`

`SlotTap.tap(InputEvent,FFII)V` currently:
1. Suppresses a tap after `dragJustEnded`.
2. Suppresses the tap if its own `longPressed` flag is set, then clears that flag.
3. Reads `getSelectedItemId()`.
4. Calls `tapEquipmentSlot(code)`.
5. If an item was selected before the call and the selected item is now zero, returns without calling `showSlotTooltip` (the bag→equipment success path).
6. Otherwise calls `showSlotTooltip(code)`.

The callback ignores the tap-count/button parameters and contains no double-tap timing of its own.

`tapEquipmentSlot(I)V` only handles a selected backpack item being equipped into an empty compatible equipment slot. It returns immediately if the selection originated from equipment. It is not the equipment-slot selection/switch handler.

`showSlotTooltip(I)V` currently:
- Reads the physical item from the requested equipment slot.
- Immediately returns when the slot is empty (`if-eqz v0, :sst_done`). Therefore an empty equipment slot cannot become selected through this method.
- If the same equipment slot and same item are already selected, it clears `selectedItemId` and calls `unequipSlot(I)V` immediately. There is no 450 ms threshold.
- Otherwise it sets `selectedItemId`, `selectedSlot`, `selectedFromSlot=true`, and renders. Thus source logic does attempt to switch selection when another occupied equipment slot is tapped.

Important interpretation:
- The empty-slot failure is directly explained by the early return in `showSlotTooltip`.
- The lack of a 450 ms check is directly confirmed.
- The reported failure to select another occupied slot is not fully explained by the method body alone: the normal branch should update selection. Check Scene2D listener delivery/arbitration and the actual tap event path before changing this branch. Do not assume ItemManager corruption.

## Current Companion equipment-slot rendering

`makeSlot(CharacterInventory, slotCode, size)` attaches a `SlotTap` listener to the equipment Table regardless of whether the slot is occupied. It chooses the frame as follows:
- Selected equipment slot: `slot_lit` only when `selectedFromSlot=true`, `selectedSlot == slotCode`, and `selectedItemId == physical slot itemId`.
- Accepted empty target: `slot_lit` only when a backpack item is selected (`selectedFromSlot=false`), the target slot is physically empty, class eligibility passes, offhand is not blocked by a two-handed main-hand weapon, and `slotCodeForItem` matches (with both ring slots accepted for ring items).

Thus empty-slot highlight is currently an *accepted equip target* highlight for a selected backpack item, not a generic empty-slot selection state. If the requested UX is to select empty slots without a bag item, that is a separate behavior decision; current code does not implement it.

## Companion Quickbar: exact semantics and “Привязать”

Current source confirms:
- `CompanionQuickbarHooks` stores five Quickbar assignments as backpack indices, not stable item identities.
- `getItemId`, `setSlotIndex`, and `canSelectedBind` only accept an item with ItemType `j` and non-null `OnEquip` (the existing consumable/potion eligibility rule).
- `setSlotIndex(quickbarCell, bagIndex)` validates ranges and eligibility, then clears any other Quickbar cell already pointing to that same bag index before assigning the requested cell. This enforces one bag slot → at most one Quickbar cell.
- `onBagSlotsSwapped` updates bindings for both swapped bag indices.
- `onBagChangedFor(NPC)` validates current bindings and clears invalid ones; it does not make bindings follow an item when the bag changes without a paired index-swap notification.
- Quickbar UI click listener `QuickbarTap.clicked` calls `selectQuickbarSlot(I)`, which sets `targetQuickbarSlot`.
- The selected-item card contains a “Привязать” action (action code 3), but it is shown only if `canSelectedBind()` is true and `targetQuickbarSlot >= 0`. Therefore the command is not globally absent from source; it is conditional on selecting an eligible bag consumable and then selecting a Quickbar cell.
- The “Отвязать” action is shown when the selected eligible bag slot is already bound.
- The drag route Bag→Quickbar calls `setSlotIndex`; this is a separate route from card-based binding.
- Companion Quickbar is not a general weapon/equipment bar. Attempting to bind a weapon or armor item is rejected by the source eligibility predicate. Do not treat weapon/equipment→Quickbar rejection as a defect unless the project owner explicitly changes the Quickbar design.
- Hero equipment→Quickbar is confirmed working by the user and remains strictly out of scope.

## Earlier Companion drag/Quickbar audit retained

See [COMPANION_GRIMOIRE_DRAG_QUICKBAR_AUDIT_2026-11-18](../../COMPANION_GRIMOIRE_DRAG_QUICKBAR_AUDIT_2026-11-18.md) in the conversation attachment and the repository's 2026-11-18 drag implementation note. The earlier audit describes target codes bag 0..19, Quickbar 100..104, equipment 200..211; bag/equipment/Quickbar routing; and the open Quickbar notification gaps across equip, unequip, Exchange, drops and other bag mutations. Runtime validation remains distinct from static structure.

## Next investigation step

1. Preserve the current baseline SHA above and compare the exact Companion UI files against the previous `48c0...` baseline and the generated double-tap patch payload, establishing whether that patch's changes were incorporated or not.
2. Inspect Scene2D listener registration and event arbitration for the equipment Tables: `SlotTap`, any parent listeners, and drag listeners. The source says occupied-slot switching should happen, but Log 19 says it did not; resolve that contradiction before editing.
3. Decide/confirm from the existing UI contract whether empty equipment slots should be selectable as slots, or only highlighted as accepted targets for a selected bag item. Do not silently change the interaction model.
4. Only after steps 1–3, prepare a narrow patch: add the 450 ms same-slot double-tap rule and empty-slot selection only if required by the agreed UX; keep unequip transaction and ItemManager code unchanged.
5. Keep the Quickbar eligibility rule (ItemType `j` + OnEquip), independent cell binding, and all five cell indices intact. Audit actual potion bind tests separately from invalid weapon/equipment assignment attempts.
6. User runtime tests must separately report: occupied slot single tap, different occupied slot switch, same-slot double tap under 450 ms, same-slot tap after 450 ms, empty-slot behavior, bag→compatible equipment, bag→Quickbar potion bind, duplicate binding prevention, and Quickbar persistence after bag swap/equip/unequip/exchange.

## Evidence classification

- SOURCE-CONFIRMED: current method bodies, guards, target codes, Quickbar eligibility, unique binding enforcement, and conditional card action.
- USER-RUNTIME-REPORTED: Log 19 symptoms; accessor crash resolution; Log 16/19 ItemManager integrity evidence.
- STATIC-ONLY: historical DoubleTap patch generation/checks and 2026-11-18 drag audit.
- NOT VERIFIED: whether DoubleTap patch was installed; why tapping a different occupied equipment slot did not change selection in the user's runtime; exact runtime listener arbitration; full Quickbar binding notification coverage.


## Additional recovery: exact DoubleTap patch payload and listener overlap

The generated `Companion_Grimoire_DoubleTap_Unequip_patch_v1.zip` was materialized and compared byte-for-byte at file level with the current `f3bb...` archive.

- Patch ZIP SHA-256: `9b7d018d7d39dfb79865a83330546ed752bbb48a8826872ca253726756545604`.
- ZIP contains exactly two files: `GrimoireCompanionGearV5.smali` and `GrimoireCompanionGearV5$SlotTap.smali`.
- ZIP CRC passed.
- Diff against current `f3bb...` source confirms the patch is **not integrated** in the current archive.
- Patch changes `showSlotTooltip(I)V` so it selects an occupied slot without toggling/unequipping. It adds `handleEquipmentSlotDoubleTap(I)V`, which only unequips if the same equipment slot is still selected and its physical item ID still matches.
- `SlotTap` tracks per-listener `SystemClock.uptimeMillis()`; a repeat at or below 450 ms calls `handleEquipmentSlotDoubleTap`, while the first/late tap performs selection. Long press resets the pending double tap.
- This is static patch content only. No independent Apktool build, install or user runtime result is recorded.

Newly confirmed listener topology in current source:
- `makeSlot(...)` attaches `SlotTap` first to each equipment Table.
- It then assigns the equipment target code (200..211) as the Table user object and attaches a `BagDrag` listener to that same Table.
- `BagDrag.touchDown` returns true for an occupied equipment slot and accepts it as a drag source.
- `BagDrag.touchDragged` begins dragging when squared pointer displacement exceeds 50.0 (approximately 7.1 stage units).
- Therefore occupied equipment cells have two gesture/input listeners attached to the same actor: selection/double-tap handling and drag handling. This is a concrete listener overlap. It is a plausible contributor to the reported selection inconsistency, but the source alone does not prove that it suppresses the tap callback. Verify actual Scene2D event delivery before changing listener behavior.
- Empty equipment cells still receive `SlotTap`, but `BagDrag.touchDown` declines them because no equipment item exists; `showSlotTooltip` then returns early for the empty slot.

This narrows the next investigation: trace/diagnose both listeners on one occupied equipment Table and establish whether the tap callback is delivered after the drag listener's touchDown/touchDragged/touchUp sequence. Do not simply remove BagDrag from equipment; it is required for equipment→bag drag.
