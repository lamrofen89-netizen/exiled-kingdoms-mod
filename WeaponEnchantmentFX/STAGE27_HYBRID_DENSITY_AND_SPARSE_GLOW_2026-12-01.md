# Stage27 — Hybrid Ratio, Anchor Density, Sparse Glow (2026-12-01)

## Objective
Test reduced anchor density, hybrid broad-zone ratios, and glow-only fallback for sparse masks.

## Batch
224 cells across dagger, greatstaff, crossbow, battleaxe. Alpha threshold >8; components <3 px removed; Stage23 adaptive parameters retained.

Variants: Uniform 8%, Uniform 12%, Hybrid 50%, Hybrid 65%, Hybrid 80%, Sparse glow-only.

## Mean per-cell output metrics
| Variant | Overlay alpha sum | Pixels alpha >8 |
|---|---:|---:|
| Uniform 8% | 31,354 | 520 |
| Uniform 12% | 37,268 | 592 |
| Hybrid 50% | 36,696 | 586 |
| Hybrid 65% | 36,941 | 589 |
| Hybrid 80% | 35,926 | 574 |
| Sparse glow-only | 10,071 | 302 |

## Interpretation
- Uniform 8% reduces output density by roughly 16% from 12%, without a decisive qualitative change.
- Hybrid 50/65/80 are close. 50% and 65% nearly match; 80% broad-zone bias lowers output modestly.
- Sparse glow-only is much weaker at current settings and not a convincing standalone replacement for tongues on tiny masks. It may be a low-cost underlay, not an accepted fallback.
- No clear winner. Keep 12% uniform baseline and Hybrid 50/65 candidates for further visual review.

## Decision
No runtime/Java/Smali changes. Native fire textures unchanged. No APK build/install/in-game test. Next: test amplitude and minimum anchor count on sparse masks; inspect enlarged per-weapon comparisons.
