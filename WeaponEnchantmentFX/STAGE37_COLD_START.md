# Stage37 Cold Start — First real weapon mask test: male Zweihander RD1
Date: 2026-12-02
Branch: weapon-enchantment-fx

## User-selected first test asset
The user explicitly selected `male_mainhand_zweihanderrd1.png` because this is the weapon currently equipped in their game. This is now the first real-asset test target, ahead of the generic longsword sample.

- Source file: `male_mainhand_zweihanderrd1.png`
- Dimensions: 1260 × 1540 px
- SHA-256: `b809de0108c108078cf28440deebb5b13f915dffd0e14fc77cf3a6f0aa32e81d`
- Alpha channel is present; 23,560 pixels have alpha > 8.
- Atlas grid: 9 columns × 11 rows, 140 × 140 px cells (consistent with the AnimationSet cell size verified in Stage35).

## First mask extraction
The asset has a distinctive palette:
- Main weapon pixels are saturated orange/red.
- A separate dark/neutral component is visible beneath the weapon in many frames and is treated as shadow, not as the weapon silhouette.
- A conservative color mask was generated using alpha > 8, HSV saturation > 95, and hue in the red/orange range (H <= 25 or H >= 175).
- Total extracted weapon-colored pixels across the full atlas: 20,832.
- 69 of the 99 atlas cells contain weapon-colored pixels; the other 30 are empty in this file.
- Per-frame extraction is retained. No single static mask is reused across animation poses.
- The extracted mask contact sheet is generated as `Stage37_ZweihanderRD1_MaskFrames.png`, with frame index and pixel count printed for each 140×140 cell.

## Important scope limitation
This segmentation is intentionally specific to this Zweihander RD1 sprite palette. It is not yet a universal mask extractor for all weapons. It should not be generalized to gray, silver, green, blue, or differently shaded weapons without a separate segmentation strategy.
The neutral/dark shadow pixels are excluded from this weapon mask. This is a first test hypothesis backed by the visible sprite palette; inspect edge cases and anti-aliased pixels before calling the mask production-ready.

## Animation mapping
- Use the existing AnimationSet state/facing frame map documented in Stage35.
- The atlas cells remain individually masked; do not assume all 99 cells are populated or all cells are used by every animation.
- Before runtime integration, confirm the exact frame-cell mapping for this asset through the corresponding AnimationSet data and inspect the occupied/empty cell pattern against the animation selection logic.

## Deliverable
- Visual mask contact sheet: `Stage37_ZweihanderRD1_MaskFrames.png`
- The sheet is a diagnostic image, not a game patch.
- No Smali files were changed and no APK was assembled, installed, or tested.

## Next steps
1. Inspect mask boundaries on all 69 populated frames, especially small frames and cells with fewer than 150 pixels.
2. Compare the mask against the original sprite with a transparent overlay to verify that the dark shadow is excluded without clipping red/dark-red weapon details.
3. Build five restrained elemental overlays on this same mask sequence: Fire, Lightning, Poison, Ice, Shadow.
4. Evaluate base, +1, +6 on several distinct poses and directions.
5. Only after visual approval, design a cached per-frame mask representation and add a minimal runtime helper. Keep master toggle OFF by default and use bounded logging.

## First five-element visual prototype on the equipped weapon

- Test frame: atlas cell index 10 (row 2, column 2, zero-based indexing), a broad horizontal zweihander pose.
- Weapon mask pixels in this frame: 359.
- One-pixel dilated contour outside the weapon mask: 137 pixels.
- Generated visual comparison: `Stage37_ZweihanderRD1_ElementalPrototype.png`.
- The comparison includes Fire, Lightning, Poison, Ice, Shadow across base, +1, +6 tiers.
- The prototype keeps the original sprite underneath and adds sparse color pixels clipped to the actual weapon mask, with a thin one-pixel outer contour for +1/+6.
- These are visual design probes, not runtime effects. Pixel patterns are deterministic test patterns, not time-based animations.
- The five elements currently share the same mask geometry; only palette and sparse accent treatment differ. Element-specific motion/noise behavior remains future work.

### Visual review caveat
This frame is small within its 140×140 cell and the weapon mask has only 359 pixels. The prototype is useful for judging palette, density and readability, but it does not yet prove the effect quality at the final in-game display scale. Need inspect more poses and render at actual game scale before tuning density.
