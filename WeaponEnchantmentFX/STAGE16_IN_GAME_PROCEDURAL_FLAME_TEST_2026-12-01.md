# Stage 16 — In-Game Procedural Flame Test (2026-12-01)

## Decision / scope
The user approved testing procedural generation in-game while postponing shadow separation. For this stage, whatever texture/mask the generator produces is acceptable as a visual experiment; the goal is to observe animation, flicker, color, glow, and rendering behavior in the existing WeaponEnchantmentFX v1.6.2 actor-relative overlay.

## Verified game asset pipeline
From existing project cold-start Smali audit:
- `GameAssets.s` contains 27 named effect animations.
- Index 12 = `fire_small`; index 14 = `fire_medium`.
- `EffectAnimation(String)` loads `data/sprites/effects/<name>.png`, splits into 12 frames, loops at 0.1 s/frame.
- Existing v1.6.2 runtime uses index 12 for core and index 14 for glow. Replacing these source strips can test procedural texture output without new Java/Smali code.

## Generator v3
Python generator `procedural_flame_generator_v3.py` creates two 12-frame RGBA strips (each 1680×140; frames 140×140):
- `fire_small_procedural_v3.png`: multiscale noise, animated center drift, edge turbulence, rising flame tongues, hot lower/mid core, orange/red outer regions.
- `fire_medium_procedural_v3.png`: lower-alpha blurred outer glow.

Visual iteration: v1 was too broad/geometric; v2 coordinate direction was corrected but still looked like a vertical column; v3 improved the shape with tapered body, moving tongues, and multiscale turbulent edges. No segmentation or shadow classification is used.

## Experimental patch
`ProceduralWeaponFX_Stage16_InGameFlameTest_v3.zip` contains only:
- replacement PNGs at `assets/data/sprites/effects/fire_small.png` and `assets/data/sprites/effects/fire_medium.png`;
- generator source;
- contact sheets, GIF previews, and README.

CRC verification: PASS. Texture dimensions/frame count verified. Patch SHA-256: `786c3fdcc33d5a5e735afd98ad98afb6fb3d8310b4fa2c25019d0491017627a1`.

## Important test caveat
This is a global texture replacement for the two native effects. Other game uses of `fire_small`/`fire_medium` may also change. Combine with existing v1.6.2 Smali patch; no runtime/Java/Smali files are included or changed in this Stage 16 asset patch.

## Not done
- APK build, install, or in-game visual confirmation not performed here.
- No weapon/shadow separation, weapon-specific mask, geometry alignment, or silhouette classifier accepted.
- v1.6.2 Smali patch remains unchanged and is the rollback baseline.

## Next
User installs the texture patch alongside v1.6.2 and reports in-game appearance. Tune procedural flame shape, movement speed, alpha, color/core, and glow independently. Only after the visual model is satisfactory return to weapon-pixel mask extraction and shadow separation.

## Iteration v4 (current test candidate)
Visual review found v3 had excessive background alpha. v4 gates texture noise to the flame shape, compacts the flame body, and slightly strengthens the soft glow. Contact-sheet review shows a more defined flame with transparent background and clearer tongues.

Current package: `ProceduralWeaponFX_Stage16_InGameFlameTest_v4.zip`. ZIP CRC PASS; both strips verified 1680×140 RGBA with 12 140×140 frames. SHA-256: `da29e82deeaead2731de70b55e3242a66b8e3051b4afbce9bcaa5f950a21790e`. v3 remains preserved as an earlier iteration. The user should test v4 first.
