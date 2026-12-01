# Stage 8 — Alpha Threshold Comparison (2026-12-01)

## Scope
Batch comparison of alpha masks at thresholds **1, 32, 64, 96, 128, 192** for all **193 mainhand/offhand composite weapon atlases** and **11,873 occupied animation-grid cells**. Image diagnostics only; no runtime, Java, or Smali integration.

## Median metrics per occupied frame

| Threshold | Mask pixels | BBox width | BBox height | Components |
|---:|---:|---:|---:|---:|
| >=1 | 136 | 25 | 31 | 3 |
| >=32 | 96 | 23 | 29 | 3 |
| >=64 | 77 | 22 | 29 | 4 |
| >=96 | 62 | 20 | 28 | 5 |
| >=128 | 49 | 19 | 26 | 5 |
| >=192 | 28 | 13 | 14 | 4 |

Median IoU between adjacent masks: 1↔32 **0.722**; 32↔64 **0.823**; 64↔96 **0.813**; 96↔128 **0.804**; 128↔192 **0.574**.

## Interpretation
- Thresholding steadily reduces mask area and bbox. The largest median geometric change is from 128 to 192, so the high-alpha mask is not a stable inner silhouette.
- Component count is non-monotonic. Thresholding breaks faint bridges and can split shapes; at the highest threshold tiny fragments disappear. Component count is not a shadow/weapon discriminator.
- The comparatively higher overlap across 32–128 only indicates mask stability, not semantic correctness.
- Alpha alone remains unaccepted as a shadow separator. Low alpha can be shadow, anti-aliasing or translucent weapon pixels; high alpha is not guaranteed shadow-free.

## Visual review
`threshold_visual_comparison.jpg` compares masks for dagger, crossbow, axe, hammer, greatstaff and wand. Each sample uses the first occupied frame only; not claimed representative.

## Included data/tools
- `stage8_alpha_thresholds.py`: batch analyzer.
- `threshold_frame_metrics.csv`: frame metrics and adjacent-threshold IoU rows.
- `summary.json`: atlas inventory and aggregate statistics.
- `threshold_visual_comparison.jpg`: visual panel.

## Conclusion / next
No alpha threshold selected as a classifier. Stage 9 should test temporal persistence, directional offset from candidate weapon geometry and mask consistency across animation frames. v1.6.2/runtime remains untouched.
