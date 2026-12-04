# WeaponFX semantic geometry review
**Date:** 2026-12-04  
**Inputs:** `WeaponFX_full_results.zip`, `composite.zip`, `WeaponFX_Mask_Generator_Termux.zip`  
**Scope:** targeted overlay review of four representative families; not a sign-off of all 161 sheets.

## Method
- Read generated TXT frame records and corresponding packed RGBA mask atlas.
- Reconstructed each frame's source crop using `(c,r,x0,y0,cw,ch)`.
- Overlaid mask coverage in red and emission sample points in cyan on the original composite sprite.
- Inspected all active frames in four targeted sheets:
  - `composite_male_mainhand_shortbow` (65)
  - `composite_male_mainhand_dagger` (48)
  - `composite_male_offhand_shortsword` (50)
  - `composite_female_mainhand_battleaxerd` (57)
- Reviewed `masks_fast.py` and `masks_family.py` to understand semantic classification and family sharing.

## Confirmed implementation behavior
1. Blade masks derive business-end weighting from saturation/desaturation along the principal axis.
2. Axe/blunt masks use the same saturation-derived direction estimate, then emphasize the desaturated/headward end.
3. Bow masks are intentionally symmetric: `t` is distance from the bow's principal-axis midpoint. Both limbs can receive coverage.
4. Emission points are sampled from coverage above `0.22`, with weighted farthest-point spread capped at 32 points.
5. Family variants share geometry from an exact-alpha representative; per-variant brightness is recalculated from that variant's RGB.

## Findings
- **Shortbow:** all 65 active frames were overlaid. Coverage frequently consists of two separated components. This is compatible with a bow's two limbs, but the symmetric model can also include a string/secondary component if it is included in the source weapon layer. A dedicated decision is needed on whether the string should emit.
- **Dagger:** 48 active frames were overlaid. Coverage is sparse and generally follows the narrow weapon silhouette. No systematic off-sprite placement was seen. A few frames contain tiny secondary coverage components; check the source crop before treating them as defects.
- **Offhand shortsword:** 50 active frames were overlaid. Coverage is usually narrow and follows the weapon silhouette. Some frames have multiple small components. These are review candidates, not confirmed errors.
- **Female battleaxerd:** 57 active frames were overlaid. Coverage density is low in some poses and varies as the weapon rotates. Adjacent-cell tip coordinates show large jumps in several rows (maximum observed neighboring active-cell jump: 49.2 px). This may reflect genuine animation pose changes, but warrants manual review before WFXM approval.

## Adjacent active-cell tip movement
Only neighboring columns with both cells present are compared. These are triage signals, not proof of bad geometry.

| Sheet | Maximum adjacent tip movement |
|---|---:|
| Shortbow | 32.2 px |
| Dagger | 31.9 px |
| Offhand shortsword | 26.0 px |
| Female battleaxerd | 49.2 px |

## Limitations
- Overlay validates spatial correspondence to the source weapon layer, not semantic correctness of every pixel as blade/head/limb.
- The four sheets above are a targeted sample, not all 161 sheets.
- No masks were modified.
- No WFXM conversion, runtime integration, APK build, or device test was performed.

## Recommended next action
Manually approve/reject the flagged shortbow string/secondary components and battleaxerd high-jump transitions using the source animation frames. Then apply the same overlay and tip-continuity triage across remaining families, prioritizing axe/blunt, staff/rod, and ranged sheets.
