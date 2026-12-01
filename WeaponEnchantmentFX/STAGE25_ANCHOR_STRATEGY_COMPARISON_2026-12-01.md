# Stage25 — Anchor Strategy Comparison (2026-12-01)

## Objective
Compare three candidate anchor-sampling strategies on the same alpha-only weapon masks: uniform mask sampling, broad-zone sampling, and endpoint sampling.

## Setup
- Four Stage22 atlases; Stage24 filters retained (224 analyzable cells).
- Alpha threshold >8; connected components under 3 pixels removed.
- Per-cell anchor count: 12% of retained mask pixels, clamped to 3–55.
- Broad zones use the Stage24 PCA-width heuristic; endpoints use the outer 20% of major-axis projection at each end.
- Randomized samples are deterministic per cell for reproducibility.

## Coverage proxy results
Median percentage of retained mask pixels eligible for sampling:
- Broad zones: 56.15% overall (dagger 50.55%, greatstaff 50.60%, crossbow 56.30%, battleaxe 63.30%).
- Endpoints: 40.60% overall (dagger 42.10%, greatstaff 40.30%, crossbow 40.30%, battleaxe 40.70%).
- Uniform sampling uses the entire retained mask by definition.

These are candidate-region fractions, not measured flame coverage, visual quality, or semantic correctness. Broad-zone method tends to exclude roughly half the mask; endpoint strategy excludes more than half. It may concentrate fire on extremities but risks missing the center and can be unstable for tiny/sparse dagger masks.

## Verdict
No strategy is promoted. Uniform remains the neutral baseline; broad-zone and endpoint strategies are experimental biases. Next render actual fire overlays using each strategy and compare mask coverage, overlap, density, and visual attachment on full-slot contact sheets. Runtime frame/chronology/draw transform remain unverified. No Java/Smali, native fire texture, APK, or in-game changes.
