# Stage29 Cold Start — Small-Weapon Fire Model
Date: 2026-12-01
Branch: weapon-enchantment-fx

Real dagger atlas test: 69 occupied cells, 25 variants, 1,725 renders. Atlas 1260x1540 sliced into verified 140px cells (9x11). Alpha threshold >8, component minimum 3.

Sweep: baseline min3/height1/glow1; small-model anchor floor 5/8/12/16; height multiplier 1.25/1.50/1.75; glow multiplier 1.0/1.5. Stage23 adaptive scale retained.

Mean per-cell baseline: alpha sum 5,712, pixels alpha>8 113. Strongest tested min16/h1.75/glow1.5: 18,562/321 (+225% alpha, +183% visible pixels). This is a density proxy only.

Visual review: small-mask coverage is improved, but the result remains narrow vertical strokes/glow, not a convincing flame silhouette. No variant accepted. Candidate range for geometry work: min8–12, height 1.5–1.75, glow 1.0–1.5. Stage30 should improve tongue shape/curvature and taper rather than merely increase density.

Research-only. Native fire textures, runtime, Java/Smali, APK and game untouched/not tested.
ZIP CRC PASS, 29 entries; SHA-256 9ddc41fc03536bf4148de98dbdc9fa0ef789d49455d80aeb8edb21fe305b266.
