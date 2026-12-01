# Stage28 — Flame Amplitude and Minimum Anchors (2026-12-01)

## Objective
Measure overlay alpha changes with three flame-amplitude multipliers and minimum anchor counts, using Stage27 renderer/adaptive scaling. Source atlases were sliced with verified 140px cells: 9 columns x 11 rows for dagger/greatstaff/battleaxe and 4 x 5 for crossbow. This corrects the reversed grid dimensions declared in the Stage27 script.

## Batch
- 227 occupied cells, 2,043 renders (3 amplitude x 3 minimum-anchor values per cell)
- Alpha mask threshold >8; components under 3 pixels removed
- Amplitude multipliers: 0.75 / 1.00 / 1.25
- Minimum anchor count: 3 / 5 / 8, retaining the 12% area rule and 55-anchor cap
- Stage27 adaptive height/spread/intensity formulas retained

## Mean per-cell metrics

| Amplitude | Overlay alpha sum | Pixels alpha >8 |
|---|---:|---:|
| 0.75 | 28,989 | 596 |
| 1.00 | 38,805 | 612 |
| 1.25 | 48,600 | 644 |

| Minimum anchors | Overlay alpha sum | Pixels alpha >8 |
|---|---:|---:|
| 3 | 38,347 | 611 |
| 5 | 38,730 | 616 |
| 8 | 39,316 | 625 |

## Interpretation
- Amplitude changes output alpha strongly and predictably: 0.75 is about 25% below 1.00; 1.25 is about 25% above.
- Raising minimum anchors 3→8 produces only a modest aggregate increase (~2.5% alpha sum). High anchor floor is not justified by aggregate metrics alone.
- Sparse masks require per-weapon visual review; global averages conceal tiny-mask behavior. Contact sheets are included.
- No variant accepted. Recommended visual review: amplitude 0.75/1.00/1.25 at minimum 3 and 5, prioritizing dagger and crossbow.

## Data-quality caveat
Stage28 uses atlas dimensions and verified 140px cell size. Stage27 script had row/column values reversed relative to these source dimensions, so Stage28 is a corrected-grid experiment; aggregate metrics are not a strict numerical continuation of Stage27. Comparisons among Stage28 variants are internally consistent.

## Status
Research only. No runtime, Java, Smali, native fire texture, APK, installation, or in-game changes/tests.

## Per-weapon detail (amplitude 1.00; varying minimum anchors)
| Weapon | Min 3 alpha/pixels>8 | Min 5 | Min 8 |
|---|---:|---:|---:|
| Battleaxe | 35,096 / 561 | 35,095 / 561 | 35,157 / 562 |
| Crossbow | 37,058 / 598 | 37,058 / 598 | 37,058 / 598 |
| Dagger | 5,712 / 113 | 6,974 / 131 | 8,840 / 158 |
| Greatstaff | 74,628 / 1,146 | 74,628 / 1,146 | 74,628 / 1,146 |

Minimum-anchor floor primarily affects dagger masks. At floor 8 its visible-pixel count is about 40% higher than floor 3, while battleaxe/crossbow/staff are effectively unchanged. Dagger still looks sparse in the contact sheets, so simply increasing anchor floor is not enough to accept a small-weapon model.
