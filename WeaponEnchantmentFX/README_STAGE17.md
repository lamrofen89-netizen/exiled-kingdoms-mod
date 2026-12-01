# Stage 17 — Mask-Driven Weapon Fire Prototype

Status: diagnostic prototype. Fire is generated from a weapon mask as a separate RGBA overlay. Native game fire sprites are not replaced.

Included: generator, synthetic mask sample, generated overlay strip/GIF/mask/contact sheet.

Usage:
```bash
python weapon_fire_mask_generator_stage17.py weapon.png --out output/fire --height 24 --spread 7
```

Input can be RGBA weapon sprite (alpha defines mask) or mask image. Default selects largest connected component; `--keep-components` preserves all.

Limitations: sample is synthetic, not an EK weapon. Alpha masks may contain ambiguous extra components. Fire rises screen-up, does not orient along weapon axes or classify blade/handle. No runtime, Smali/Java, APK build, or game test.

Next: use real extracted frame, verify weapon-only mask, review overlay on original, tune appearance, then design runtime overlay hook. Keep native fire assets unchanged.
