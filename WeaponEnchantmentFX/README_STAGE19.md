# Stage 19 diagnostic package

Component-mask selection and PCA axis audit across 759 occupied atlas cells from 12 weapon atlases. Includes v4 generator and representative samples/comparisons.

Run:
```bash
python weapon_fire_mask_generator_stage19_v4.py weapon_frame.png --out output --min-component 3 --axis-spread
```

`--largest-only` is a comparison mode. The minimum-component threshold is a heuristic, not a semantic classifier. The axis currently spreads attachment anchors only; tongues remain screen-up.

No runtime integration or native-fire texture replacement.
