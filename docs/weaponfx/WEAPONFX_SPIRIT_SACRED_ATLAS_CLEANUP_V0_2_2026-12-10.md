# WeaponFX Spirit Sacred Atlas Cleanup v0.2

**Date:** 2026-12-10  
**Inspected source:** `EK ENB 3.0_src.zip`  
**Source SHA-256:** `7f86415fe0264f8ba556e43014bbbe381a90925750cfb69e6c6eba53da64ecf0`  
**Source ZIP entries:** 5,095  
**Patch:** `WeaponFX_Spirit_Sacred_Atlas_Cleanup_v0_2_2026-12-10.zip`  
**Patch SHA-256:** `1e192c7b06479f126dd7c23be498e86b14ca5205bc38c05d6184562001d783fb`

## Confirmed causes of the square artifacts

The uploaded source contained several independent square-rendering paths:

1. `WeaponFXSpiritRuntime.draw()` still invoked the legacy `drawCore()`, which sampled up to 36 transformed WFXM points and drew the same 1x1 pixel TextureRegion at every point.
2. `drawParticles()` dispatched particle kinds to `WeaponFXSpiritSacredPrimitiveAssets.draw()`, but that helper silently substituted its fallback pixel TextureRegion whenever the Sacred Atlas failed to load.
3. The expected asset `assets/weaponfx/spirit_sacred_primitives_64x64.png` was absent from the uploaded source archive. The runtime expected the internal libGDX path `weaponfx/spirit_sacred_primitives_64x64.png`.
4. `WeaponFXSpiritSacredCoreRuntime` drew glints by stretching the legacy pixel region.
5. `WeaponFXSpiritSacredBurstRuntime.drawSacredPoint()` also drew two layers of the legacy pixel region.

Therefore, merely changing the particle atlas or increasing particle size could not remove all square stamps.

## Changes in v0.2

- Removed the legacy `drawCore()` invocation from the active Spirit draw path. The unused method remains in the class, but is no longer dispatched.
- Made Sacred Atlas loading fail closed: if a region is unavailable, the helper skips the draw instead of falling back to the old 1x1 pixel.
- Added an explicit diagnostic log when the atlas fails to load.
- Routed Sacred Core contour glints through the Star region.
- Routed Sacred Burst flashes through the dedicated Burst region (kind 3).
- Added the missing PNG under the APK assets root at `assets/weaponfx/spirit_sacred_primitives_64x64.png`.
- Kept the existing transformed WFXM coordinates and Spirit pool/motion/light systems. Fire, Cold, Poison and Shock files were not changed.

## Atlas layout

The selected PNG is 256×64 RGBA and is divided into four horizontal 64×64 TextureRegions:

| Kind | Region | X | Width |
|---:|---|---:|---:|
| 0 | Sacred Mote | 0 | 64 |
| 1 | Sacred Wisp | 64 | 64 |
| 2 | Sacred Star | 128 | 64 |
| 3 | Sacred Burst | 192 | 64 |

Texture filtering remains Nearest to preserve the pixel-art edges.

## Validation

- Python ZIP creation and CRC validation: PASS.
- PNG dimensions/mode: PASS (256×64 RGBA).
- Runtime path and archive asset path: MATCH.
- Legacy active `drawCore()` call: ABSENT.
- Sacred Core and Sacred Burst atlas dispatch references: PRESENT.
- Atlas helper fallback to legacy pixel: REMOVED.
- Local-register bounds and edited method register ranges: static scan PASS.
- Patch archive contains only four changed Smali files, the required PNG and README.

## Not performed

- Smali assembly / DEX verification.
- Apktool M build.
- APK installation or in-game testing.

The authoring environment did not have Apktool or a Smali assembler available. This is a static-validated candidate, not a runtime-confirmed fix.

## Test gate

1. Build with Apktool M.
2. Confirm the log does not report Sacred Atlas load failure.
3. Inspect Spirit idle and attack on sword, hammer/axe, zweihander and staff/wand.
4. Confirm no square chips are emitted from the weapon.
5. Verify atlas Mote/Wisp/Star/Burst silhouettes are visible at normal gameplay scale.
6. Regression-check Fire, Cold, Poison and Shock; none of their source files were changed.
