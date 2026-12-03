# WeaponFX Universal Pipeline — Stage 4: elemental overlay prototypes
Date: 2026-12-03

## Inputs
- `effects.zip` (48 RGBA strips, 12 frames each, 140×140 per frame).
- `composite.zip` (representative male mainhand composite sheets).
- Stage 2 raw-alpha masks and Stage 3 rule/runtime audit.

## Processing
- Python/Pillow extracted all 576 effect frames.
- Per-frame metrics include nontransparent pixel count, summed alpha, alpha-weighted centroid, alpha bounding box, and alpha-weighted RGB mean.
- For a reproducible representative pose, selected the frame with the greatest alpha-pixel count from each weapon sheet: straight longsword, zweihander, axe, staff, hammer, dagger.
- Static prototypes place the source effect frame behind the weapon. The effect is cropped to visible alpha, scaled relative to the weapon silhouette's principal-axis length, and rotated to the weapon's PCA axis. This is a placement experiment, not a final runtime shader or mask-constrained flame model.
- Six 12-frame GIF previews were rendered over the zweihander pose.

## Tested visual candidates
| Damage profile | Source effect | Result | Assessment |
|---|---|---|---|
| Fire | `fire_medium` | Orange flame plume | Strong candidate for weapon-local effect; source palette and silhouette read clearly |
| Cold | `blizzard` | White/grey snow cloud | Poor weapon-local candidate: very broad alpha coverage, reads as an area/weather effect |
| Shock | `1shock` | Cyan branching electrical arc | Strong candidate for a short-lived electrical accent; avoid permanent full-size starburst |
| Toxic | `gas_weak` | Green gas plume | Recognizable but reads as a cloud; use restrained, low-opacity wisps rather than filling the weapon |
| Death | `gas_death` | Very dark grey smoke | Weak contrast on dark backgrounds; likely needs a distinct treatment or another verified death source |
| Spirit | `fire_medium_purple` | Purple flame | Promising candidate; directly associated with Spirit-tagged map effect rows in `map_effects.txt` |

## Quantitative observations
Mean per-frame alpha pixel counts (threshold alpha > 8):
- Fire / `fire_medium`: 2,682
- Cold / `blizzard`: 13,813
- Shock / `1shock`: 2,261
- Toxic / `gas_weak`: 3,572
- Death / `gas_death`: 5,387
- Spirit / `fire_medium_purple`: 2,056

The cold strip occupies almost the entire 140×140 frame on average (mean alpha bbox about 135×140). This quantitatively supports rejecting it as a direct blade overlay without substantial redesign. Death's mean alpha-weighted RGB is approximately 45,45,45, explaining its poor visibility against dark scenes.

## Important limitations
- Composite weapon frames include a detached dark shadow. It remains visible in these raw source composites; the prototype does not silently delete it.
- The chosen weapon pose is selected by maximum alpha occupancy, not by a verified game animation-state label.
- The overlay layer is positioned by PCA and scaled heuristically. It is not yet aligned to actual blade segments or runtime world transforms.
- GIFs are offline visual diagnostics only. No APK changes, build, or device tests were performed.
- Do not use the generated prototype PNG/GIFs as production assets without visual review.

## Generated artifacts
- `effect_frame_geometry.csv` — all 576 frames, alpha bounds/centroids/color metrics.
- `elemental_profile_frame_summary.csv` — six candidate profiles and summary metrics.
- `elemental_aura_overlay_prototypes.png` — six weapon forms × base plus six candidate effects.
- `elemental_weapon_overlay_prototypes.png` — initial silhouette-clipped experiment, retained for comparison.
- Six 12-frame GIFs: Fire, Cold, Shock, Toxic, Death, Spirit over zweihander.

## Next step
Keep Fire, Shock and Spirit as leading candidates. Investigate smaller/less diffuse cold source imagery and a higher-contrast death-specific treatment from verified game assets. Then test alpha-modulated particles clipped to raw weapon masks and compare against the PCA aura method. Toxic should remain a sparse edge/wisp treatment rather than a solid cloud. Runtime integration remains blocked until these previews are accepted.
