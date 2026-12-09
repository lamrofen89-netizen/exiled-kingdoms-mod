# WeaponFX Fire v3.5.1 — Invoke-Range Build Fix (2026-12-09)

## Build error
User's Apktool M 2.4.0-261120 build of v0.3.5 failed in `WeaponFXFireParticlePoolRuntime.smali` with:
`Invalid register count: 6. Must be between 0 and 5, inclusive.`

## Root cause
The two `Batch.draw(TextureRegion, float, float, float, float)` calls in `drawSurface()` used `invoke-interface` with six argument words: receiver + TextureRegion + four float arguments. The DEX 35c invoke format supports at most five argument words.

## Fix
Patch: `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.1.zip`  
SHA-256: `d32c023124df7dd48531876ce7b0737d01f8528ac38a25c7d41b33da23416e70`

- Both six-word calls now use contiguous registers `v10..v15` and `invoke-interface/range`.
- Locals expanded to v0..v18 to stage arguments and preserve the mask sample loop counter and blade anchor across calls.
- Other four-file Fire v3 replacement set and radial PNG are carried forward unchanged from v0.3.5.

## Static validation
- ZIP CRC: PASS.
- No non-range invoke exceeds five argument words.
- Duplicate labels: none; unresolved branch labels: none.
- Included files: four Smali replacements, `weaponfx/fire_particle_radial_48.png`, README.
- No Apktool/smali assembler available in maintainer environment; no DEX/APK build or device test is claimed.

## Installation
Replace all files from v0.3.5.1, including the radial PNG. Do not mix individual Smali files from v0.3.5 and v0.3.5.1.

## Status
**Static-validated build-fix candidate; awaiting user-side Apktool build and runtime test.**
