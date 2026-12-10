# WeaponFX Spirit Scaled Readability v0.3 — 2026-12-11

## Purpose

Increase Spirit visibility without returning to the old square-particle look. Particle density, contour accents and attack bursts now scale from the rendered weapon dimensions passed through the existing generic renderer.

## Patch

- Archive: `WeaponFX_Spirit_Scaled_Readability_v0_3_2026-12-11.zip`
- SHA-256: `6078c3361a6fe986ec9497a0dd34e9df4cf8665811e4dd4d5fe99f717bf66085`
- Type: incremental patch. Apply over `WeaponFX_Spirit_Sacred_Atlas_Cleanup_v0_2_register_fix_2026-12-10.zip`.
- Included: SpiritRuntime, SacredCoreRuntime, SacredBurstRuntime, SacredPrimitiveAssets, new SpiritScale helper, required atlas PNG and README.
- Only Spirit files/assets are included. Fire, Cold, Poison and Shock are untouched.

## Changes

### Size-aware particle density

The public internal `spawn([IFFFFLjava/lang/String;Z)V` method is now a wrapper around the original one-particle implementation, renamed `spawnOne`.

Emission count is derived from the larger rendered dimension:

`count = clamp(floor(max(width,height) * 0.06) + 1, 1, 3)`

Thus small weapons retain one emission per renderer pass, medium weapons receive two, and large weapons receive three. The original motion profile, WFXM point sampling and attack behavior remain in `spawnOne`.

Particle sprite size is multiplied by 1.25 after the existing motion-profile scale.

### Sacred contour accents

- Target accent count: `clamp(floor(max(width,height) * 0.45), 6, 18)`.
- The helper converts this target into a stride over the transformed WFXM point array.
- Star size is `clamp(((width + height) / 2) * 0.024, 0.22, 0.90)`.

This makes long weapons carry more contour accents while preventing oversized stars.

### Sacred Burst

- Burst spread multiplier grows with weapon dimensions, capped at 6.
- Burst particle count becomes 4–9 rays, within the existing 12-slot direction arrays.
- Burst atlas primitive size increased from 1.20x to 1.45x.
- Existing contour sampling, attack scheduling, pooled lights and fade lifecycle are retained.

## Static validation

- Method / end-method balance checked.
- Branch labels checked for unresolved targets.
- 4-bit register operand scan: no v16+ operands in narrow-format instructions.
- Invoke 35c scan: no explicit call exceeds five register words.
- `const/high16` literals checked for zero low 16 bits.
- New spawn wrapper argument mapping reviewed: seven contiguous words passed to `spawnOne`.
- New helper methods and descriptors checked against call sites.
- ZIP contains only the Spirit patch files, atlas resource and README.

## Not verified

- No Smali assembler or Apktool is available in this environment, so no DEX/APK assembly is claimed.
- No installation or device-side gameplay test has been performed.
- The user must build and visually test small, medium and large weapon families.

## Test checklist

1. Dagger / short sword: effect should remain restrained, without overcrowding.
2. One-handed sword / axe / hammer: clearly visible motes and contour glints.
3. Zweihander: visibly denser contour and more active particles, without a solid gold halo.
4. Attack: 4–9 distinct Sacred Burst rays, with no square fallback.
5. Confirm Spirit atlas is loaded and no atlas-load failure appears in the log.
