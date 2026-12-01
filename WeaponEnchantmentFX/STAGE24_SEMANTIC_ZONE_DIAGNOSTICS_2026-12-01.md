# Stage24 — Semantic-Zone Heuristics (2026-12-01)

## Goal
Evaluate whether alpha-mask geometry alone can suggest broad weapon regions versus narrow shaft/handle areas to improve procedural fire placement beyond mask-area scaling.

## Method
- Extracted composite weapon sprite atlases.
- Alpha-only masks, threshold alpha > 8; connected components smaller than 3 pixels removed.
- PCA major axis used only to normalize mask geometry.
- Major-axis projection split into 10 bins; per-bin transverse width measured from 5th–95th percentiles.
- Candidate “broad zones” are bins with width >= 70% of per-cell maximum and sufficient occupancy. This is a geometric heuristic, not verified semantic labeling.

## Results
224 analyzable cells across four atlas files:
- dagger: 62 cells; retained area min/median/max 5/36/74 px; median broad-bin count 2/10.
- greatstaff: 73 cells; 6/238/506 px; median broad-bin count 3/10.
- crossbow: 19 cells; 60/170/268 px; median broad-bin count 2/10.
- battleaxe: 70 cells; 9/149/296 px; median broad-bin count 2/10.

The count differs from Stage22's 227 because Stage24 applies a stricter component-analysis filter and excludes cells that do not yield a usable mask.

## Conclusions and limitations
- Geometry can detect local width maxima and candidate broad zones, but cannot reliably distinguish blade, guard, grip, pommel, bow limb, or decorative protrusions.
- Dagger masks are very sparse; width profiles are unstable at low pixel counts.
- Broad regions are not necessarily appropriate locations for enchantment fire.
- PCA axis sign/orientation is not semantic. Animation chronology, current runtime frame, and draw transform remain unverified.
- Stage24 is diagnostics only: no runtime generator, Java/Smali integration, native texture replacement, APK build/install, or in-game test.

## Next
Compare candidate anchor strategies (uniform mask, broad-zone weighted, endpoint weighted, mixed) using full-slot visual composites and quantitative coverage before accepting any placement heuristic.
