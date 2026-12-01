# Stage 18: multi-type real weapon test

Diagnostic package: mask-driven procedural fire on eight real weapon atlas cells. No runtime integration or native-fire texture replacement.

Contents: v3 generator, extracted test frames, generated masks/animations/contact sheets, comparison montage, and report.

Run:
```bash
python fire_generator_stage18_v3.py sprite_frame.png --out output --height 24 --spread 6
```

Largest alpha-connected component is used by default. `--keep-components` preserves all alpha-connected regions, which may include unrelated fragments and requires review.
