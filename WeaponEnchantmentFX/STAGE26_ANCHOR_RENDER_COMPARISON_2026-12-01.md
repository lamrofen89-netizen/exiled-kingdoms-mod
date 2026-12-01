# Stage26 — Real Fire Overlay Anchor Comparison (2026-12-01)

## Objective
Render procedural fire on real weapon composite atlas cells using four anchor-selection strategies and compare actual overlays, not just candidate-region statistics.

## Setup
- Four atlases: female dagger, female greatstaff, female crossbow, male battleaxe.
- 224 analyzable occupied cells.
- Alpha-only mask: threshold >8; components smaller than 3 pixels removed.
- Stage23 adaptive flame parameters retained.
- Anchor count = 12% of mask pixels, clamped to 3–55.
- Deterministic per-cell sampling, same render generator and parameters.
- Strategies: Uniform, Broad-zone (Stage24 width heuristic), Endpoint (outer 20% of PCA projection at both ends), Hybrid (65% anchors from broad zones and remaining anchors from the rest of the mask).

## Batch metrics (mean per cell)
| Strategy | Overlay alpha sum | Overlay pixels alpha >8 | Eligible region mean |
|---|---:|---:|---:|
| Uniform | 37,268 | 592 | 100% |
| Broad-zone | 31,552 | 521 | 55.9% |
| Endpoint | 32,103 | 528 | 65.9% |
| Hybrid | 36,941 | 589 | 100% |

These are density proxies, not perceived quality. Broad-zone and endpoint sampling reduce flame pixels by about 11–12% versus uniform. Hybrid stays close to uniform.

## Visual review
- Dagger: extremely sparse masks; differences modest and sampling noise visible. Broad-zone may miss tiny components; endpoint has no consistent advantage.
- Greatstaff: broad-zone concentrates fire on wider mask portions, which can look focused but may ignore narrow portions. Hybrid restores distributed fire.
- Crossbow and battleaxe: results vary by pose/cell. PCA geometry is not semantic; broad weapon shapes are not automatically suitable enchantment locations.
- No strategy demonstrates universal superiority. Uniform is neutral; Hybrid is promising for further review, not accepted.

## Decision
No strategy accepted. Next: test lower-density hybrid ratios and a mask-local glow-only fallback for sparse weapons. Native fire textures unchanged. No Java/Smali/runtime integration, APK build/install, or in-game testing.

## Artifacts
- `stage26_anchor_render_comparison.py`
- `stage26_metrics.csv`
- Strategy contact sheets and zoom comparison sheets.
