# WeaponFX Fire v3.5.2 — Mask Coordinate Normalization Fix (2026-12-09)

## User-side visual evidence
After installing v0.3.5.1, the user supplied screenshot `790900.jpg` and gameplay video `790898.mp4`. A detached orange circular glow appears in the upper part of the room, while the weapon itself only shows a weak localized effect.

## Root cause
Inspected the exact v0.3.5.1 archive. In `WeaponFXFireParticlePoolRuntime.drawSurface()`, both packed mask coordinates were normalized with IEEE-754 constant `0x37800080` (1/65535). Existing WeaponFX mask consumers decode the same 0..140 mask coordinate range using `0x3bea0ea1` (1/140), including:
- `WeaponFXGenericLayerRenderer.smali`
- `WeaponFXLayerRenderer.smali`
- `WeaponFXFireLightRuntime.smali`

This mismatch collapsed the sheath sample coordinates near the weapon rectangle origin instead of distributing them along the blade, producing the detached orange spot.

## Fix
Patch: `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.2.zip`  
SHA-256: `22a76b2d2ab5c0b987985ef0071be1497569a8b5234ccead2c01845c13d0cb5f`

- Replaced both incorrect `0x37800080` constants in `drawSurface()` with `0x3bea0ea1`.
- This makes the sheath coordinate decoder match the established mask coordinate convention used by the rest of WeaponFX.
- All other v0.3.5.1 Smali files and the radial PNG are carried forward unchanged.

## Static validation
- ZIP CRC: PASS.
- Exactly two incorrect normalization constants removed from the pool file.
- Pool file contains the four expected 1/140 constants (two in particle spawn, two in surface sampling).
- No duplicate or unresolved labels in the modified pool file.
- No Apktool/smali assembler available; no DEX/APK build or device test is claimed.

## Installation
Replace the complete six-file set from v0.3.5.2. Keep `weaponfx/fire_particle_radial_48.png` at the exact internal asset path. Do not mix with older v0.3.5.x files.

## Status
**Static-validated coordinate-fix candidate; awaiting user-side build and gameplay confirmation.**
