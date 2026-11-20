# Companion Grimoire equipment tap/drag arbitration patch — 2026-11-20

## Source baseline

- User-uploaded archive: `smali.zip`.
- Size: 5,631,101 bytes.
- ZIP entries: 4,937.
- Smali files: 4,720.
- ZIP CRC: passed.
- SHA-256: `593a6bd44d472214b820ccfc2bcee827e85e19c2a46080824206ed0101d7543f`.
- This supersedes the previous Grimoire source checkpoint `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd` for new work. No patch should be applied to the older baseline without rechecking.

## Exact Scene2D event-order evidence

Files inspected in this exact archive:

- `GrimoireCompanionGearV5.smali`
- `GrimoireCompanionGearV5$BagDrag.smali`
- `GrimoireCompanionGearV5$SlotTap.smali`
- `Stage.smali`
- `Actor.smali`
- `ActorGestureListener.smali`

Confirmed facts:

1. `makeSlot(...)` originally registered `SlotTap` first and `BagDrag` second on the same equipment Table.
2. `Actor.notify(Event, boolean)` iterates the listener array from index 0 upward.
3. `Stage.addTouchFocus(...)` appends each accepted listener's focus to the touch-focus array.
4. `Stage.touchUp(...)` snapshots the touch-focus array and its size, then processes matching focus entries in array order. It removes each focus before invoking that listener.
5. `BagDrag.touchUp(...)` runs before `SlotTap` only if registration order is changed to BagDrag → SlotTap.
6. `ActorGestureListener.handle(Event)` calls `GestureDetector.touchUp(...)` before invoking its virtual `touchUp(InputEvent,FFII)` callback. The callback is invoked for normal touchUp, while touch-focus-cancel events are rejected by the gesture listener before that callback.
7. Therefore an equipment-origin drag can set the shared suppression flag in BagDrag.touchUp before SlotTap's detector decides whether to emit tap. However, a drag outside tap-square may not emit tap at all, so the suppression flag must also be cleared after normal SlotTap touchUp; a new equipment touchDown clears any stale flag from an earlier unrelated drag. Do not set the flag for synthetic touch-focus cancellation.

## Patch created

File: `Companion_Equipment_DragTap_Order_patch_v1.zip`

- SHA-256: `057f84f3d4c5a6da727d0bc37e6f30f3d7adae6797493301855cb71edf704b0a`
- ZIP size: 24,966 bytes.
- ZIP CRC: passed.
- Contains exactly three changed files:
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$BagDrag.smali`
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$SlotTap.smali`

### Changes

1. Equipment Table listener order is now `BagDrag` → `SlotTap`. Other Backpack and Quickbar listener registration paths are unchanged.
2. For an active drag originating from equipment target codes 200..211, `BagDrag.touchUp` sets `dragJustEnded` before resolving the drop target and before invoking any transfer method. It does not set this flag for a synthetic touch-focus cancellation.
3. `SlotTap.touchDown` clears stale `dragJustEnded` before a new equipment gesture.
4. `SlotTap.touchUp` calls the inherited `ActorGestureListener.touchUp` callback and then clears `dragJustEnded`. This handles both cases: GestureDetector emitted a tap (which consumes the flag in `tap`) or movement cancelled tap recognition (no tap callback to consume it).
5. Existing `BagDrag` transfer methods, ItemManager, InstanceId, and unequip transaction methods are unchanged.
6. DoubleTap timestamp state remains per-`SlotTap` and still does not survive `render()`. This patch does not fix DoubleTap and does not address empty-slot selection or the unexplained Log 19 occupied-slot switching symptom.

## Static validation

- Patch ZIP re-opened; `ZipFile.testzip()` returned `None`.
- Changed method labels checked for duplicates and unresolved branch labels.
- Local register references checked against method `.locals` declarations:
  - `makeSlot`: `.locals 12`, maximum referenced local v11.
  - `BagDrag.touchUp`: `.locals 6`, maximum referenced local v4.
  - new `SlotTap.touchDown`: `.locals 2`, maximum referenced local v1.
  - new `SlotTap.touchUp`: `.locals 2`, maximum referenced local v1.
- Inherited callback signatures were verified against the exact `ActorGestureListener.smali` in the source archive.
- No Apktool/Smali assembler was available in this environment. Assembly/build is therefore NOT verified.
- APK installation, launch, and runtime scenarios are NOT tested.

## Runtime test matrix required

1. Equipment occupied slot: short tap selects.
2. Switch to another occupied equipment slot.
3. Equipment → backpack drag with small movement inside GestureDetector tap-square.
4. Equipment → backpack drag with movement outside tap-square.
5. Equipment drag released on invalid target.
6. Equipment drag cancelled / touch focus cancelled.
7. After each drag outcome, next ordinary tap selects normally (no stale suppression).
8. Bag → compatible equipment still works.
9. Backpack → Quickbar potion binding remains unchanged.
10. Quickbar → equipment behavior remains unchanged.
11. Equipment → bag preserves the same InstanceId.
12. DoubleTap remains a known separate unresolved issue; do not treat it as fixed by this patch.

## Status

- Patch prepared and statically checked only.
- Not built, installed, or runtime-tested.
- Do not mark Companion selection or DoubleTap as resolved until the user reports the runtime matrix.


## Build feedback correction — 2026-11-20

User attempted Apktool M 2.4.0-261111 build and received:

`Invalid register count: 6. Must be between 0 and 5, inclusive.`

Exact cause in v1: the two newly added `invoke-super` instructions in `GrimoireCompanionGearV5$SlotTap.smali` used six explicit registers in the non-range invoke format:
- `ActorGestureListener.touchDown(InputEvent,FFII)V`
- `ActorGestureListener.touchUp(InputEvent,FFII)V`

The parent method signatures are present in the exact source archive. The call sites must use the range form:
`invoke-super/range {p0 .. p5}, ...`

Corrected replacement archive:
- `Companion_Equipment_DragTap_Order_patch_v1_1.zip`
- SHA-256: `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`
- Contains the same three Smali files as v1; only the two invalid invoke forms were corrected.
- ZIP CRC passed.
- This is a source-level correction only. Apktool build and runtime remain unverified until the user retries.

The v1 archive is superseded and must not be used. Replace all three files with v1.1 rather than applying a partial edit to the failed build tree.

## User runtime results — v1.1 (2026-11-20)

The user reports that runtime test cases 1–6 passed. Case 7 (preservation of InstanceId when unequipping) was checked in `item_manager_debug_20.txt`.

### Exact tested source archive

- User-uploaded archive: `smali(20261120-042606).zip`.
- Size: 5,631,491 bytes; 4,937 ZIP entries; 4,720 Smali files.
- ZIP CRC: passed.
- SHA-256: `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`.
- The three files from v1.1 were compared against this archive and match byte-for-byte:
  - `GrimoireCompanionGearV5.smali`
  - `GrimoireCompanionGearV5$BagDrag.smali`
  - `GrimoireCompanionGearV5$SlotTap.smali`
- v1.1 patch ZIP SHA-256 remains `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`.

### Test results

- Cases 1–6: user-reported working.
- Case 7: confirmed by Log 20. In `GrimoireCompanionGearV5.unequipSlot()/dragUnequipToBag()`, companion Adaon equipment record `itemId=101`, `instanceId=85`, moved from equipment slot 105 to backpack slot 5 with the same `instanceId=85`. Equipment slot 105 was cleared. The operation ended with `COMPANION_UNEQUIP_COMMITTED`.
- This confirms the tested item retained its identity through this unequip transaction; it is not a universal test of every equipment type.

### Scope boundary — important

v1.1 is a narrow Drag/Tap ordering fix. It does **not** resolve the main Companion Grimoire interaction problems. In particular, the following remain separate open work:

1. DoubleTap behavior and durable timing state across render/recreation.
2. Selecting/highlighting empty equipment slots.
3. The previously reported failure to switch selection between different occupied equipment slots, unless covered by the user's six passed cases with a clarified interpretation.
4. Broader interaction consistency/parity with Hero Grimoire.

Do not describe v1.1 as a general Companion Grimoire fix or as completing Grimoire unification.

### Current status

- Drag/Tap patch v1.1: user runtime-confirmed for cases 1–6; InstanceId preservation in case 7 confirmed from Log 20.
- Main Companion Grimoire issues: still open; continue with a separate source audit and targeted fixes.
- ItemManager transfer/identity transaction logic remains out of scope for the next UI investigation.
- No independent APK build claim is made here.

## Follow-up source audit — DoubleTap lifetime and empty-slot behavior (2026-11-20)

Inspected the exact current archive `smali(20261120-042606).zip`, SHA-256 `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`. ZIP CRC passed (4,937 entries; 4,720 Smali files). No source edits or APK build were performed in this audit stage.

### Finding A — DoubleTap logic exists, but its state owner is wrong

Current `GrimoireCompanionGearV5$SlotTap.smali` already contains:
- `lastTapTime:J`
- `hasLastTap:Z`
- `SystemClock.uptimeMillis()`
- 450 ms threshold (`0x1c2`)
- dispatch to `handleEquipmentSlotDoubleTap(I)V`

The current parent `GrimoireCompanionGearV5.showSlotTooltip(I)V` selects the occupied slot and calls `render()`. Parent `render()` clears both page tables and calls `buildSlots()`; `makeSlot()` creates a new `SlotTap` for each equipment Table. Therefore the listener-local `hasLastTap/lastTapTime` state is discarded by the render triggered by the first tap. The next tap reaches a new listener with `hasLastTap=false`. This is a source-confirmed lifetime defect, not a missing timer implementation.

Hero comparison: `GrimoireGearV5.tap(GearSlot)` stores `lastTap` and `lastTapTime` on the persistent GrimoireGearV5 controller, not on a disposable per-slot listener. It uses the controller's clock and the same 450 ms interval. Companion should use persistent parent-owned tap state (or an equivalent stable helper), while retaining the existing companion-specific slot/item revalidation in `handleEquipmentSlotDoubleTap`.

Long-press must cancel the pending parent-level double-tap state. A tap on a different equipment slot must replace the pending slot/time rather than accidentally combining two different slots.

### Finding B — empty-slot click behavior differs from Hero

Companion `makeSlot()` already implements accepted-target highlighting for a selected backpack item. It checks class eligibility, item-to-slot mapping, ring alternatives, and the two-handed main-hand/offhand restriction. Preserve this behavior.

However, Companion `showSlotTooltip(I)V` returns immediately when the physical equipment slot is empty. Thus a tap on an empty slot with no valid bag→slot equip operation produces no Hero-equivalent feedback and does not clear stale selection.

Hero `GrimoireGearV5.tap(GearSlot)` handles an empty equipment slot explicitly: if a compatible selected backpack item exists, it equips; otherwise it clears selection and displays the localized empty-slot message. Hero's `select()` also clears selection if the resulting slot has no item. Hero does not persistently highlight an empty slot as selected. Therefore the parity target is empty-slot click handling and feedback, not permanent generic empty-slot highlighting. Keep Companion's valid-target highlight.

### Finding C — occupied-slot switching

Companion `showSlotTooltip()` normal branch updates `selectedItemId`, `selectedSlot`, and `selectedFromSlot` for a different occupied slot and calls `render()`. The user's latest DragTap matrix cases 1–6 are reported passed, which includes the tested occupied-slot switching case. Treat that tested path as runtime-confirmed; do not reopen it as an active defect absent a new contrary report.

### Implementation direction (not yet patched)

1. Move Companion double-tap timing/slot identity from `SlotTap` instances into persistent state owned by `GrimoireCompanionGearV5` (or a stable helper).
2. Route equipment taps through one parent method so all recreated listeners consult/update the same state.
3. Clear pending state on long press, drag suppression, invalid/stale slot state, and after a successful double-tap unequip.
4. Revalidate selected slot and physical item ID immediately before calling the existing `unequipSlot(I)V`; do not alter the transaction itself.
5. Implement Hero-equivalent empty-slot click feedback/selection clearing while preserving valid-target highlighting and companion eligibility checks.
6. Leave ItemManager, InstanceId, bag/equipment transactions, Hero Grimoire, and Quickbar behavior unchanged.

No patch is claimed in this section. This is source analysis and an implementation plan only.



## New dialogue handoff — 2026-11-20 current archive and register failure

### Current source archive

- User-uploaded `smali.zip`: 5,632,848 bytes; 4,938 ZIP entries; 4,721 Smali files; ZIP CRC passed.
- SHA-256: `647aeaec9eef2320a6ab81f28b0a63a1de89131b090536177987dee2c515a86b`.
- Supersedes the previously documented `smali(20261120-042606).zip` SHA `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`.

### Crash diagnosis boundary

The active issue is a crash when opening Companion Grimoire. The cause had already been established in the preceding dialogue: **Smali register handling/count/indexing**. Do not confuse this with the separate lack of Grimoire-specific diagnostic logging, nor restart the investigation around listener arbitration, DoubleTap timing, or empty equipment slots.

The exact offending method/register is not restated here because it must be recovered from the prior build/crash evidence and checked against this newer archive before editing. No code has been changed and no APK build/runtime test is claimed for this archive.

### Next step

Recover the precise register failure from the previous dialogue, inspect the corresponding method in this exact archive using Python, recalculate `.locals` and parameter register mapping, then make the smallest correction. Preserve the confirmed DragTap v1.1 behavior and keep ItemManager/InstanceId transactions, Hero Grimoire and Quickbar untouched.
