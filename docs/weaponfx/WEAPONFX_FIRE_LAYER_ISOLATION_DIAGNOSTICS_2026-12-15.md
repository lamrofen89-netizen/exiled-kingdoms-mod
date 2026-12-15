# WeaponFX Fire Layer-Isolation Diagnostics (2026-12-15)

## Exact user-supplied baselines

- Smali archive: `EK ENB 3.0_src.zip`
- SHA-256: `7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c`
- ZIP entries: 5,101
- Assets archive: `assets.zip`
- SHA-256: `1d398cddcadac9d139d2032107dee002b0c52eb5083d888d31b720b505aff5aa`
- ZIP entries: 123
- Assets include WFXM weapon masks, `fire_particle_radial_48.png`, `weapon_glow_radial_128.png`, and other WeaponFX assets.

## Baseline state found in the uploaded Smali

The uploaded source already contains the Fire v3.6 and v3.7 trial changes:

- `WeaponFXFireParticlePoolRuntime.spawn()` gates detached-particle births to every second renderer pass.
- `drawSurface()` uses 16 evenly distributed WFXM samples and the existing local `surfaceDimension([IFF)F` clamp.
- `WeaponFXFireLightRuntime` uses base radius 48, breathing amplitude 1.5, base alpha 0.16, and `WeaponFXLightingProfile.worldLightScale(x,y)`.
- The particle pool remains 72 slots.
- Local Surface Scale and WFXM assets are unchanged.

Important: the every-second-render-pass spawn gate is FPS-dependent even though the particle position/age update uses elapsed time. At 120 FPS it can attempt twice as many births per second as at 60 FPS. This is a separate issue from the large orange glow and is not changed by the isolation patches.

## Diagnostic hypothesis

Fire rendering consists of three independent contributions:

1. Detached ParticlePool particles.
2. WFXM Surface Sheath (two radial draws per selected point).
3. RayHandler Fire PointLight.

A large orange circular wash may come from any one layer or from their overlap. Reducing PointLight alone cannot prove that Surface Sheath is not producing the wash.

## Diagnostic patches

Each archive is a mutually exclusive test variant built against the exact Smali baseline above. Install only one variant at a time, restart the game, and restore the baseline files before switching to another test.

### A — Particles only

Archive: `WeaponFX_Fire_Diagnostic_A_Particles_Only.zip`

- Replaces `WeaponFXFireParticlePoolRuntime.smali`: skips the Surface Sheath draw call.
- Replaces `WeaponFXFireLightRuntime.smali`: `updateFromMask()` returns immediately.
- Detached ParticlePool particles remain visible.
- Tests whether the orange wash exists without Surface Sheath and PointLight.

### B — Surface Sheath only

Archive: `WeaponFX_Fire_Diagnostic_B_Surface_Only.zip`

- Replaces `WeaponFXFireParticlePoolRuntime.smali`: disables detached-particle spawning and skips the detached-particle draw loop after Surface Sheath rendering.
- Replaces `WeaponFXFireLightRuntime.smali`: `updateFromMask()` returns immediately.
- Surface Sheath remains visible and restores the Batch color before returning.
- Tests whether the Surface Sheath itself creates the orange wash.

### C — PointLight only

Archive: `WeaponFX_Fire_Diagnostic_C_PointLight_Only.zip`

- Replaces `WeaponFXFireParticleRuntime.smali`: dispatcher returns immediately, disabling ParticlePool and Surface Sheath.
- Fire PointLight hooks remain active.
- Tests whether the RayHandler world light alone creates the orange wash.

## Static validation

Python checks passed for all three archives:

- ZIP CRC.
- Smali method / `.end method` balance.
- Method-local duplicate label checks.
- Branch-target resolution.
- Compact invoke operand register limits (v0-v15).

No Apktool M Smaling, DEX/APK build, installation, or device test was performed.

## Test procedure and interpretation

1. Install A, restart, capture the same weapon and location.
2. Restore the original two files from the exact baseline.
3. Install B, restart, capture the same weapon and location.
4. Restore the original two files.
5. Install C, restart, capture the same weapon and location.
6. Restore the original dispatcher.

Interpretation:
- Wash in A: particle sprite size/color/density is responsible.
- Wash in B: Surface Sheath overlap/size/color is responsible.
- Wash in C: PointLight/ambient response is responsible.
- No single test reproduces it, but full Fire does: overlap between layers is responsible.

Do not change WFXM, MaskTransform, FrameMapper, local surface geometry, or other elemental effects during this diagnostic cycle.

## Patch SHA-256

- A: `67706488008d4c7e50985cc21626b5536dd80cf8178649e3441f367eee9247c4`
- B: `d790320ba0bdc37728277a78ef598831f1adcb6b4d5c7ddedc0244d1f6feb142`
- C: `55c10568e310aa99d0eefc428d8e458b18f686ce09dcee2aba6ab998f064027b`

Status: diagnostic-only candidates, not a Fire release.
