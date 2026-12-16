# WeaponFX Fire cloud render and lifecycle fix v1

Date: 2026-12-16

## Source baseline

- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `ccd72aa8e3b0faaf9856eb0458a250253be444317d12301a4e846692725d07b8`
- ZIP entries: 5102; CRC passed.

## Findings

In `WeaponFXFireParticlePoolRuntime.draw()`, the procedural cloud tint setup reused register `v13` after it had held the `template` String parameter. The register was then passed as a float RGB component to `Batch.setColor(FFFF)`. This was a real register type/liveness defect in the cloud draw path.

The procedural cloud runtime also owned a Pixmap and Texture but had no disposal method, while the parent pool disposal only released the particle texture.

## Patch

Patch archive: `WeaponFX_FireCloud_RenderLifecycle_Fix_v1.zip`

Changed files:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFireParticlePoolRuntime.smali`
- `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali`

Changes:
1. Set cloud Batch tint RGB to neutral white (1.0, 1.0, 1.0); keep `worldLightScale()` as the cloud alpha input.
2. Preserve and restore the packed Batch color around cloud drawing.
3. Add idempotent `ProceduralFireRuntime.dispose()` to dispose Texture and Pixmap and reset initialization/frame state.
4. Call procedural cloud cleanup from `WeaponFXFireParticlePoolRuntime.dispose()`.

## Static validation

- Source ZIP CRC passed.
- Register bounds against each method's `.locals`: passed.
- Compact invoke register/window audit: passed.
- `const/4` and `const/16` literal ranges: passed.
- Branch-label references: passed.
- Duplicate method signatures: none.
- Smali assembler, Apktool build, APK install and in-game test: not performed.

## Scope and next step

This is a render correctness and resource-lifecycle patch only. It does not tune cloud geometry, density, glow volume, particle cadence, Surface Sheath, Fire PointLight, or other elemental effects.

After applying and testing this patch, tune the existing procedural cloud's shape/volume and light intensity independently, then verify its interaction with the shared adaptive-lighting profile. Do not revive the rejected legacy green fire implementation.
