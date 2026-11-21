# Companion Grimoire labels and Hero-style halo patch v1 — 2026-11-21

## Source baseline

- User-uploaded archive: `smali.zip` (2026-11-21)
- Size: 5,638,497 bytes; 4,940 ZIP entries; 4,723 Smali files
- ZIP CRC: passed
- SHA-256: `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`

Baseline file hashes:

- `GrimoireCompanionGearV5.smali`: `9c3f205b82bf83ecbb702e45c343d17012e777dd6040a837020fdbb3697dd0ee`
- `GrimoireCompanionGearV5$BagDrag.smali`: `2da3506721eb11b2770313f446f78f9735108ec580aa12bc82d339ad7dfabaf8`

## Changes

### 1. Slot labels

The existing Companion `slotLabel(I)` / `makeSlot()` rendering path is retained. Localized names are aligned with Hero `SLOT_NAMES` terminology:

- Off-hand → Left hand
- Body → Armor
- Feet uses the Hero wording
- Necklace → Neck
- Ring 2 → Ring

Both ring slots use the same visible label, matching the Hero Grimoire.

### 2. Halo rendering

- Adds `GrimoireCompanionGearV5$GearSlotHaloDrawable`, extending the exact in-archive `TextureRegionDrawable`.
- Draws the existing `halo` region before the slot frame, using the Hero gold tint, 28% expansion and the same clock-driven pulse formula.
- Accepted compatible empty equipment targets pulse with the Hero's `GrimoireV5.clock` at alpha 0.25–0.35; the live hovered target uses alpha 0.85.
- `BagDrag.touchDragged()` uses the existing Stage hit-test / `findSlot()` route to update the hovered equipment slot.
- Hover updates do not call `render()`, so the active drag listener is not destroyed by rebuilding the tables mid-drag.
- Drag begin/end reset the hover state.

## Artifact

- `Companion_Grimoire_Labels_Halo_patch_v1.zip`
- SHA-256: `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`
- Contains exactly three files:
  1. `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`
  2. `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$BagDrag.smali`
  3. `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`

## Validation status

- ZIP CRC and exact three-file payload verified.
- Register bounds and branch-label scan passed.
- Exact source declarations checked for `TextureRegionDrawable`, `Batch`, `GrimoireArtV5.region(String)`, `GrimoirePageV5.art`, and `Stage.hit(FFZ)`.
- No Apktool/Smali assembler build.
- No runtime test.
- **Status: static candidate only.** Do not describe it as built or tested.

Install only on the exact source baseline above. Keep the existing Companion tap-selection and BagTap access-fix logic already present in that source; do not combine with superseded DragTap v2.
