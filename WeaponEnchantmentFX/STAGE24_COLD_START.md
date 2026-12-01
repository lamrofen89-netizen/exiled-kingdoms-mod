# Stage24 Cold Start — Semantic-Zone Heuristics

Date: 2026-12-01
Branch: weapon-enchantment-fx

## What was done
Stage24 tests alpha-mask geometric width profiles as a possible fire-placement heuristic. Four weapon composite atlases were analyzed: dagger, greatstaff, crossbow, battleaxe.

- Alpha only: threshold >8; connected components smaller than 3 px excluded.
- PCA major axis normalizes geometry; 10 projection bins measure transverse width.
- Candidate broad zones: bin width >=70% of local maximum, with occupancy threshold.
- 224 cells were analyzable (Stage22's 227 count differs because Stage24 filter rejects a few cells).

## Metrics
- Dagger: 62 cells; retained pixel min/median/max 5/36/74; median broad bins 2/10.
- Greatstaff: 73; 6/238/506; median 3/10.
- Crossbow: 19; 60/170/268; median 2/10.
- Battleaxe: 70; 9/149/296; median 2/10.

## Interpretation
This is a geometry-only heuristic, not semantic recognition. Width can flag broad regions but cannot reliably identify blade/head/guard/grip/pommel/limbs. Sparse dagger masks are unstable. Broad-zone pixels are not automatically correct fire locations. PCA orientation is not a semantic axis, and animation chronology/current runtime frame/draw transform remain unverified.

No runtime generator, Java/Smali integration, native texture replacement, APK build/install, or game test.

## Next
Compare uniform mask anchors, broad-zone weighting, endpoint weighting, and mixed weighting with full-slot visual composites and quantitative coverage before accepting placement heuristics.

Files: STAGE24_SEMANTIC_ZONE_DIAGNOSTICS_2026-12-01.md and stage24_semantic_zone_diagnostics.py
