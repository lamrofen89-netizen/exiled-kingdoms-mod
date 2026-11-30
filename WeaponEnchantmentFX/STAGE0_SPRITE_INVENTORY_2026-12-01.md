# Procedural Weapon FX — Stage 0 Sprite Inventory
Date: 2026-12-01
Branch: weapon-enchantment-fx

## Input
User-provided `sprites.zip`, 831 PNG files.

## Inventory
- 193 composite weapon atlases: mainhand/offhand.
- 162 × 1260x1540 RGBA
- 29 × 560x700 RGBA
- 2 × 1260x1540 LA
- Atlas images are sparse, with weapon and character composite-animation pixels across transparent canvas; not isolated weapon masks.

## Python work performed
- Extracted the 193 relevant composite atlases locally.
- Created 9 contact-sheet pages.
- Ran alpha mask and connected-component analysis across all 193 assets.
- Generated per-image JSON and aggregate JSON/CSV outputs.
- Analyzer reports alpha pixel bounds/count/fraction, row/column occupancy runs, and connected-component bounds/area/centroids.

## Interpretation / caveats
The overall image alpha bounding box is not a weapon silhouette. Frame boundaries and weapon/body separation must be inferred first. Color alone is not semantic truth. No blade/head/shaft classification, weapon anchor accuracy, runtime FX geometry, or game behavior is claimed yet.

## Next tranche
1. Atlas/frame grid inference from occupancy and contact sheets.
2. Frame crops + contour/mask preview.
3. Representative sword/dagger/axe/mace/bow/color variants.
4. Separate weapon pixels from hands/body by animation/frame comparison and atlas naming.
5. Derive local weapon axis/anchor candidates only after masks pass visual review.

Confirmed v1.6.2 remains unchanged. This is offline analysis only; no Smali/Java/runtime patch.
