# Stage 15 — Object-Relative Offset Validation (2026-12-01)

## Method
Stage 14 nearest-dark centroid offsets normalized by manually selected anchor bbox width, height, and diagonal. Exploratory only; no shadow semantic assumption.

## Results
| Atlas | Paired frames | Median dx/anchor width | Median dy/anchor height | Median distance/anchor diagonal | p90 normalized distance | Offset IQR x | Offset IQR y |
|---|---:|---:|---:|---:|---:|---:|---:|
| Female axe | 46 | 0.3519 | 1.0680 | 0.7579 | 1.4380 | 0.6214 | 0.7183 |
| Female crossbow | 5 | 0.2293 | 0.1083 | 0.4097 | 0.9742 | 0.6452 | 0.3133 |
| Female dagger | 45 | 0.9199 | 2.4990 | 1.5019 | 2.4686 | 0.7191 | 1.8847 |
| Female buckler | 66 | 0.5091 | 1.0941 | 1.0120 | 1.3903 | 0.9592 | 1.2572 |
| Male hammer | 29 | 0.4451 | 1.5639 | 1.0923 | 1.6916 | 0.6190 | 0.3534 |
| Male buckler | 60 | 0.7292 | 1.0225 | 0.9995 | 1.1871 | 1.0248 | 0.2805 |

## Interpretation
- No stable universal object-relative offset. Median normalized distance ranges ~0.41–1.50; IQR is variable.
- Dagger's anchor is very small, producing large normalized offsets; anchor quality is critical.
- Crossbow has only five matched frames; not meaningful for generalization.
- Sheets show green anchor, dark candidate box, centroid vector. Nearest-dark matching may select unrelated components; tracks drift/split; atlas order is not validated chronology.

## Conclusion
Stage 15 does not support a universal weapon-relative shadow offset. Diagnostic only; no classifier/subtraction/FX accepted. Next: improve manual anchors using a larger weapon-object mask or silhouette-based anchors and validate against visible geometry. No runtime/Java/Smali changes; v1.6.2 untouched.
