# WeaponFX ShockCore contour glow correction — 2026-12-07

## User-requested visual correction

The v0.2.0 build drew a cyan radial glow stamp at every WFXP skeleton node. This made the glow follow the lightning path itself, producing a segmented bright trail. The requested target is different: a faint blue underlay covering the weapon silhouette as a whole, similar in softness to Cold.

## Implementation in v0.2.1

- Removed the per-WFXP-node radial underlay from `WeaponFXShockCoreRuntime`.
- Added `WeaponFXIceGlow.drawContourFromMask(Batch,FFFF,[I)` to the existing Cold glow helper.
- The helper samples the complete transformed WFXM opaque-point array, not the WFXP lightning paths.
- Samples are distributed with a stride targeting approximately 32 glow stamps per frame.
- Each stamp is 28% of the current weapon draw width and height.
- Tint: muted cyan-blue; alpha: 0.07; additive blend.
- Batch color and all four blend factors are saved and restored, following the established Cold glow pattern.
- The contour glow is invoked once before the ShockCore pixel path rendering.
- Existing Cold `drawFromMask` behavior is unchanged.
- `WeaponFXIceGlow.dispose()` is added to the existing `WeaponFXPixelParticleAssets.dispose()` lifecycle hook.
- Fire, Cold particles, WFXP geometry, Shock v3.11 detached micro-arcs and the ShockCore pixel path are otherwise unchanged.

## Patch

- `WeaponFX_ShockCore_ContourGlow_v0_2_1_patch.zip`
- SHA-256: `03d199d3468fa2da6eecd83a382b92f5f8ecd5645132cb0b1e92644ad5a7c262`
- Patch contains only four changed Smali files and this README.
- Apply over v0.2.0.

## Static validation

- ZIP CRC: PASS.
- Four changed Smali files: method register directives present.
- Branch/catch labels: no unresolved targets.
- 35c invoke register bounds: PASS.
- 12x move-object register bounds: PASS.
- lit8 literal bounds: PASS.
- Helper declaration and GenericLayerRenderer call descriptor match.

No Smali assembler, Apktool M build, APK installation or device test was run. This patch is a candidate pending the user's Apktool M build and in-game visual review.
