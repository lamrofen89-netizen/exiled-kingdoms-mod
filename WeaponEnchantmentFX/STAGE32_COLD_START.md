# WeaponEnchantmentFX — Stage 32: Real Atlas Audit

Date: 2026-12-02  
Branch: `weapon-enchantment-fx`

## Input inspected

User-uploaded archive: `sprites(1).zip`.

Target atlas:
`sprites/composite/female_mainhand_longswordfr.png`

Verified dimensions: **1260×1540 RGBA**. The image divides exactly into a **9×11 grid of 140×140 cells** (99 frame slots).

## Findings

- The atlas cells contain weapon pixels and, in many populated frames, a second dark component consistent with the weapon's cast shadow. They are not full character sprites.
- The atlas is sparse: 69 of 99 cells contain alpha pixels above threshold 16 in this atlas. Empty cells must remain empty.
- Frame 0 at alpha >16 contains 138 pixels and 3 connected components with area >=3:
  - largest component: 75 px, bbox [81,100,28,8], visually the weapon;
  - second component: 54 px, bbox [81,114,34,5], visually consistent with its shadow;
  - third small component: 9 px.
- 66 of 99 frames have at least two connected components >=3 pixels.
- The weapon-vs-shadow assignment is currently a frame-0 visual hypothesis, not a fully validated global classifier. Do not treat “largest component = weapon” as universally proven.

## Important correction to earlier assumptions

The 1260×1540 image is an animation atlas, not one mask. Each 140×140 cell must be processed independently. The earlier impression that these atlases contained full character sprites was incorrect for the inspected weapon atlas.

## Artifacts

The Stage32 audit archive contains:
- `longsw_fr_99frames_contact.png` — all 99 cells in frame order;
- `longsw_fr_frame_components.csv` — per-frame alpha/component statistics;
- `longsw_fr_frame0_components.png` — connected-component bounding-box diagnostic;
- `inspect_weapon_atlas.py` — reproducible 9×11 frame extraction and component report;
- this audit note.

## Runtime status

No runtime Smali or Java changes were made in this stage. No APK was assembled, built, installed, or tested. This is an offline source-atlas audit.

## Next steps

1. Validate weapon/shadow separation across populated frames and across male/female sword atlases.
2. Compare candidate sword variants and identify whether any source asset visually matches a flamberge. No filename containing `flamberge` was found in the initial weapon-filename scan; visual identification is still pending.
3. Build masks from weapon components only, retaining disconnected guard/hilt pixels where appropriate.
4. Generate separate transparent FX overlays for base, +1, and +6. Never modify source sprites.
5. Only after mask quality is validated, export compact runtime mask data and integrate the renderer behind a master switch that defaults OFF.
