# Stage29 — Small-Weapon Fire Model Sweep (2026-12-01)

## Objective
Test whether sparse dagger masks benefit from higher anchor floors, longer tongues, and a stronger glow underlay. Offline-only; uses the real female dagger composite atlas.

## Test scope
- Atlas 1260x1540; verified 140px slicing (9x11).
- 69 occupied cells. Alpha threshold >8, components <3 pixels excluded.
- 25 variants total: baseline (min3, height x1.0, glow x1.0) plus min anchors 5/8/12/16 x height multiplier 1.25/1.50/1.75 x glow multiplier 1.0/1.5.
- 1,725 renders. Seeded anchor sampling for reproducible comparisons.
- Base adaptive height/spread/intensity formulas from Stage23 retained.

## Aggregate mean per occupied cell
| Variant | Alpha sum | Pixels alpha>8 |
|---|---:|---:|
| Baseline min3/h1/glow1 | 5,712 | 113 |
| min5/h1.25/glow1 | 8,099 | 152 |
| min5/h1.50/glow1 | 9,408 | 175 |
| min5/h1.75/glow1 | 10,639 | 197 |
| min8/h1.50/glow1 | 12,003 | 214 |
| min8/h1.75/glow1 | 13,605 | 242 |
| min12/h1.50/glow1 | 14,442 | 254 |
| min12/h1.75/glow1.5 | 16,616 | 296 |
| min16/h1.50/glow1 | 16,179 | 277 |
| min16/h1.75/glow1.5 | 18,562 | 321 |

All 24 small-model combinations produce substantially more overlay than baseline. Highest output is min16/h1.75/glow1.5 (alpha +225%, visible-pixel count +183% vs baseline). This is a density proxy, not a quality score.

## Visual review
Selected comparisons across smallest, lower-quartile, median, upper-quartile, and largest masks show increased tongues/coverage. However the output remains largely narrow glow/vertical strokes rather than a convincing flame silhouette. Stronger settings add visibility but risk clutter and disconnected-looking small fragments. No candidate accepted as a final small-weapon model.

## Decision
- Confirmed: small dagger masks need a weapon-specific treatment; the global baseline is too weak.
- Candidate range for next visual/geometry study: min8–12, height 1.5–1.75, glow 1.0–1.5.
- Do not automatically choose min16/highest output; aggregate brightness is not perceived flame quality.
- Stage30 should change flame geometry (more tapered, irregular tongue shapes and/or curved forms) rather than simply scaling the current polygons. Keep runtime integration deferred.

## Status
Research only. No native fire textures, Java/Smali/runtime hooks, APK, installation, or in-game testing changed/performed.
