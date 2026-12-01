# Stage 5 — exploratory pair geometry diagnostics
Date: 2026-12-01

## Scope
The immediate target is the complete weapon silhouette separated from its shadow, not blade/handle semantics. This exploratory analyzer scores pairs of connected alpha components using luminance contrast, candidate darkness, spatial proximity and area balance. It records centroid offsets and bounding boxes. It does not label weapon or shadow, and the same approach may later be adapted to armor.

## Sample run
Six representative male mainhand atlases:

| Atlas | Occupied frames | Candidate pairs retained | Mean top-pair score |
|---|---:|---:|---:|
| dagger | 68 | 127 | 85.9 |
| crossbow ranged | 20 | 46 | 71.6 |
| axe | 69 | 137 | 78.7 |
| hammer | 68 | 154 | 79.3 |
| greatstaff | 69 | 158 | 71.5 |
| wand | 68 | 86 | 59.6 |

Scores are heuristics, not probabilities or confidence. Candidate pairs can be tiny specks, black weapon materials, or unrelated components. Component IDs cannot be tracked across frames because connected regions may merge/split. Current temporal consistency is not included in the score; cross-frame continuity needs spatial/shape matching rather than ID matching.

## Next
Improve manual review: zoomed per-frame crops, neutral background with alpha-mask views, alternatives for top candidate pairs, and spatial/shape continuity across neighboring occupied cells. No accepted classifier yet.

## Status
No Java/Smali/runtime changes. Confirmed v1.6.2 untouched. Original sprites are not included in the GitHub/package artifacts.
