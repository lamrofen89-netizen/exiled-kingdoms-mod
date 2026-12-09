# WeaponFX Fire v3.4 — Soft Radial Particle Fix (2026-12-09)

## Trigger
The user installed Fire v3.3 and supplied `790885.mp4`. The video shows conspicuous hard-edged square/rectangular particles around the weapon/character. Inspection of the v0.3.3 runtime confirms that the pool stretches a 1x1 white pixel texture to each particle's full width and height. The observed squares are therefore the expected texture shape, not evidence of a broken mask or atlas.

## Implementation
Patch: `WeaponFX_Fire_v3_Soft_Radial_Particles_v0.3.4.zip`  
SHA-256: `976f222ef71a038da8c1a6b10020b5da2b4df136944d774316accecf9123c1e2`

- Replace the pool's `weaponfx/shock_pixel_1x1.png` texture with a new `weaponfx/fire_particle_radial_48.png` sprite.
- New sprite: 48x48 RGBA, white RGB with a soft radial alpha falloff and fully transparent edges; alpha max 235/255.
- Use Linear texture filtering instead of Nearest.
- Reduce particle size classes and overall scale; retain independent lifetime, movement, pool slot ownership, mask-derived spawn positions, and per-kind tint/fade.
- Include the v0.3.3 Smali file set unchanged except for `WeaponFXFireParticlePoolRuntime.smali`, so the archive is a self-contained replacement patch. Add the PNG asset as a new file under `weaponfx/`.

## Preserved boundaries
- `WeaponFXFireLightRuntime.smali` and Fire v2 Light dispatch are untouched.
- Cold, Shock and Poison code paths are untouched.
- Fire remains fully rendered by the persistent particle pool; the old mask-bound fire sprite loop is not restored.

## Static validation
- ZIP CRC: PASS.
- Smali label audit: no duplicate labels and no unresolved branch targets in included Smali files.
- PNG dimensions/mode: 48x48 RGBA; transparent edge pixels.
- No Apktool/smali assembler is available in the maintainer environment. No DEX/APK build, install or device runtime validation is claimed.

## Installation
1. Replace the four Smali files from the archive.
2. Copy `weaponfx/fire_particle_radial_48.png` into the game's existing asset root alongside `weaponfx/weapon_glow_radial_128.png` and the WFXM files. The asset must be present at exactly this internal path; otherwise the runtime cannot load the radial sprite.
3. Build and test in Apktool M.
4. Check for disappearance of hard square edges, particle scale, brightness, and regressions in Fire v2 Light, Cold, Shock and Poison.

## Status
**v0.3.4 is a static-validated visual-fix candidate, not runtime accepted.** User-side build and device testing remain required.
