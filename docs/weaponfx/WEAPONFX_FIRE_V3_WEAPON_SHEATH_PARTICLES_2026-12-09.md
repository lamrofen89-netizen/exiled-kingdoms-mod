# WeaponFX Fire v3.5 — Weapon Sheath and Visible Particles (2026-12-09)

## User-side visual result from v0.3.4
The user supplied a screenshot and gameplay video after installing v0.3.4. The weapon still read as a thin red/yellow energy line rather than burning steel. The few free particles were tiny and sparse. The issue was not the radial texture's square edge; v0.3.4 had removed that artifact, but its pool still rendered only isolated particles and had no mask-following surface pass.

## Patch
`WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.zip`  
SHA-256: `65cd6e74d836f8ea9bb443f65aeb0c03dd73de03f83b75fad3e070c57e6ad74c`

### Changes
- Adds `drawSurface(Batch, TextureRegion, int[], x, y, width, height)` to `WeaponFXFireParticlePoolRuntime`.
- Samples up to 24 positions from the WFXM point array every frame.
- Draws two soft radial layers anchored to each sampled mask coordinate: broad amber halo and smaller hot yellow core. This creates a continuous-looking warm sheath on the weapon rather than relying only on particles drifting nearby.
- Increases free-particle draw scale from 4% to 12% of the weapon's larger dimension.
- Retains persistent particle slots, independent particle lifetimes, WFXM spawn positions and the v0.3.4 radial PNG.

## Preserved boundaries
- Fire v2 Light runtime and dispatch are untouched.
- Cold, Shock and Poison code paths are untouched.
- Old mask-bound `fire_small` loop is not restored.
- Four Smali replacements and the radial PNG are included for a complete patch install.

## Static validation
- ZIP CRC: PASS.
- No duplicate labels or unresolved branch targets.
- New helper's 4-bit register operands remain within v0-v15; high parameter registers are accessed through `move/from16` or 23x arithmetic.
- No Apktool/smali assembler is available in the maintainer environment. No DEX build, APK install or device runtime test is claimed.

## Installation and test
1. Replace the four Smali files.
2. Keep `weaponfx/fire_particle_radial_48.png` at the exact internal asset path.
3. Build with Apktool M.
4. Test sword and zweihander in motion and idle. Look for a warm sheath attached to the blade, visible particles rising from its edges, no square artifacts, and no regression in Fire v2 Light / Cold / Shock / Poison.

## Status
**Static-validated candidate; not runtime accepted.** The new sheath is a first pass at making the weapon itself appear hot/burning. User-side build and visual feedback will determine whether a separate animated flame-tongue layer is needed.
