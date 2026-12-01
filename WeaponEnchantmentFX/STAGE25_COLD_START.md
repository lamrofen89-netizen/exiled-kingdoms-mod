# Stage25 Cold Start — Anchor Strategy Comparison

Date: 2026-12-01
Branch: weapon-enchantment-fx

## Setup
Stage25 compared uniform mask sampling, broad-zone weighted sampling, and endpoint sampling on 224 analyzable cells from dagger, greatstaff, crossbow, and battleaxe atlases. Alpha threshold >8; components <3 pixels excluded. Anchor count is 12% of mask pixels clamped to 3–55. Broad zones use Stage24 width profile; endpoints are outer 20% at both ends of PCA projection. Samples are deterministic.

## Candidate-region fractions (median)
- Broad-zone: 56.15% overall (dagger 50.55, greatstaff 50.60, crossbow 56.30, battleaxe 63.30).
- Endpoints: 40.60% overall (dagger 42.10, greatstaff 40.30, crossbow 40.30, battleaxe 40.70).
- Uniform: 100% of retained mask.

These are eligible-area fractions, not flame coverage or quality. No strategy accepted. Uniform remains baseline. Next: render fire overlays with all three strategies, compare actual mask coverage/overlap/density and full-slot visuals. No runtime, Java/Smali, APK/game changes or tests.
