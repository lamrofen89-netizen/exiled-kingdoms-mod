# Stage 7 — alpha distribution diagnostics (2026-12-01)

## Full weapon-atlas batch
- 193 mainhand/offhand atlases
- 11,873 occupied 140x140 cells
- 1,774,439 nonzero-alpha pixels counted across occupied cells

| Alpha range | Pixels | Share |
|---|---:|---:|
| 1–63 | 706,956 | 39.84% |
| 64–127 | 344,965 | 19.44% |
| 128–191 | 283,841 | 16.00% |
| 192–255 | 438,677 | 24.72% |

Per-frame distribution:
- Median share alpha 1–63: 40.60%
- Median share alpha >=128: 37.96%
- 90th percentile low-alpha share: 61.82%

## Interpretation
Alpha is distributed across all four ranges. Low alpha could represent shadow, anti-aliasing, or translucent weapon pixels; high alpha may be weapon pixels but can also include other composite elements. These aggregate metrics do not identify semantic layers and do not validate alpha-threshold silhouette extraction. Do not remove low-alpha pixels as shadow without visual validation.

## Tool and package
Tool: `WeaponEnchantmentFX/python/analyze_weapon_alpha_distribution.py`.
ZIP: `ProceduralWeaponFX_Stage7_AlphaDistribution.zip`, 4 entries, CRC PASS, ~186 KB. Includes analyzer, full frame-level CSV, summary JSON, README; original sprites excluded.

## Next
Compare alpha-layer candidates visually on tightly cropped representative frames; evaluate threshold-based silhouette stability and whether low-alpha regions form a coherent spatially offset component across cells. No accepted classifier.

## Status
No runtime, Java, or Smali changes. v1.6.2 untouched.
