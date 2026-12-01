# Stage 6 — temporal component review (2026-12-01)

## Purpose
Improve manual review of possible weapon-vs-shadow components by tightly cropping occupied atlas cells, magnifying the tiny pixel regions, and associating components across neighboring occupied cells using geometry similarity. This is exploratory; no component is accepted as weapon or shadow.

## Tool
Added Python analyzer: python/stage6_temporal_review.py (package copy).
Features:
- connected components with alpha threshold;
- descriptors: area, bbox, centroid, width/height, aspect ratio, mean luminance;
- frame-to-frame matching using centroid distance, area ratio, aspect ratio and luminance, with Hungarian assignment;
- pair hypotheses ranked by contrast, darkness and bbox proximity;
- tightly cropped review sheets: neutral composite, alpha mask, enhanced RGB composite, pair overlay;
- JSON descriptors and heuristic track lists.

## Six-atlas sample
| Atlas | Occupied cells | Heuristic tracks | Review sheets |
|---|---:|---:|---:|
| dagger | 68 | 14 | 34 |
| crossbow ranged | 20 | 17 | 10 |
| axe | 69 | 20 | 35 |
| hammer | 68 | 16 | 34 |
| greatstaff | 69 | 35 | 35 |
| wand | 68 | 12 | 34 |

Tracks are not semantic IDs. Cell order is treated as row-major only for this diagnostic; animation continuity and atlas cell semantics remain unverified. Hungarian assignment is a matching aid, not a classifier. Pair scores are heuristic, not confidence.

## Review observation
The sprite pixels in these atlases are extremely sparse inside 140x140 cells, so tight cropping and nearest-neighbor magnification materially improve inspection. Current candidate pairs still sometimes consist of tiny disconnected specks. This stage does not establish a reliable weapon/shadow separation method.

## Package
Local ZIP: ProceduralWeaponFX_Stage6_TemporalReview.zip (190 entries, CRC PASS, ~5.7 MB). Includes analyzer, six sample atlases' descriptor JSON and review sheets. Original sprites are not included.

## Next
Manual review of zoom sheets and a better geometric/alpha model, including investigation of why composite cells contain such sparse pixels. Consider robust track summaries (persistence, bbox evolution, mask similarity) before expanding to all 193 atlases.

## Status
No runtime, Java, or Smali changes. Confirmed WeaponEnchantmentFX v1.6.2 untouched.
