# Companion Grimoire labels and Hero-style halo — 2026-11-21

## Exact source baseline

User-uploaded `smali.zip` (2026-11-21):

- Size: 5,638,497 bytes
- ZIP entries: 4,940
- Smali files: 4,723
- ZIP CRC: passed
- SHA-256: `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`

Relevant baseline hashes:

- `GrimoireCompanionGearV5.smali`: `9c3f205b82bf83ecbb702e45c343d17012e777dd6040a837020fdbb3697dd0ee`
- `GrimoireCompanionGearV5$BagDrag.smali`: `2da3506721eb11b2770313f446f78f9735108ec580aa12bc82d339ad7dfabaf8`
- Hero reference `GrimoireGearV5$GearSlot.smali`: `9ef02f37b965843acc4f53307416347735de3f390f687b71f3fc5ef0687152d1`

## Labels

The Companion source already had a `slotLabel(I)` method and `makeSlot()` already placed a label below the equipment icon. The remaining mismatch was terminology. The v1 candidate aligns the names with the Hero Grimoire's `SLOT_NAMES` vocabulary:

| Companion slot | Label |
|---:|---|
| 0 | Weapon |
| 1 | Left hand |
| 2 | Head |
| 3 | Armor |
| 4 | Hands |
| 5 | Legs |
| 6 | Feet |
| 7 | Cloak |
| 8 | Belt |
| 9 | Neck |
| 10 | Ring |
| 11 | Ring |

Russian labels are localized in the same method. Both ring slots use the same label, matching the Hero terminology.

## Halo source comparison

- Hero `GrimoireGearV5$GearSlot.draw()` draws the shared `halo` region before the slot frame, using `sin(clock * 6)` to pulse accepted-target alpha between 0.25 and 0.35 and alpha 0.85 for hover.
- The Hero halo uses a warm gold tint, expands approximately 28% beyond the slot bounds, and distinguishes accepted targets from the currently hovered target.
- Companion previously changed only the `slot` / `slot_lit` frame background and did not draw the `halo` region.

## Candidate v1 changes

- Adds `GrimoireCompanionGearV5$GearSlotHaloDrawable`, a `TextureRegionDrawable` wrapper that draws the same `halo` region before the slot frame.
- Accepted compatible empty equipment targets pulse with the Hero's `GrimoireV5.clock` at alpha 0.25–0.35; the hovered compatible target uses alpha 0.85.
- `BagDrag.touchDragged()` resolves the current Stage hit target and updates `dragHoverSlot`; the hovered compatible equipment slot receives the stronger halo.
- The hover state is read during drawing. No `render()` call is added to pointer movement, avoiding a mid-drag table rebuild.
- `beginDragFeedback()` and `endDragFeedback()` reset the hover slot.

## Artifact and validation

- Candidate ZIP: `Companion_Grimoire_Labels_Halo_patch_v1.zip`
- SHA-256: `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`
- Exactly three replacement/new files:
  - `GrimoireCompanionGearV5.smali`
  - `GrimoireCompanionGearV5$BagDrag.smali`
  - `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`
- ZIP CRC passed; custom register-bound and branch-label scans passed; referenced Drawable, Batch, Art and Stage signatures were checked in the exact source archive.
- **No Smali assembler/Apktool build and no in-game runtime test have been performed.** This is a static candidate, not a runtime-confirmed patch.
- The patch ZIP is delivered to the project owner in the conversation; the binary is not hosted in this repository.

## Acceptance test still required

1. Drag a compatible backpack item over equipment: all accepted slots show the clock-driven soft pulse; the slot under the pointer becomes brighter.
2. Move the pointer between targets and away from equipment: hover emphasis follows and clears without rebuilding the Grimoire.
3. Release over a valid slot: existing equipment transfer and InstanceId behavior remain unchanged.
4. Cancel the drag: all halo states clear.
5. Confirm the 12 localized slot labels and that two ring slots both read “Ring”.
6. Recheck tap-to-select / empty-slot move, offhand/two-handed behavior, quickbar, and equipment-to-backpack drag.

