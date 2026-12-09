# WeaponFX Fire v3 Visual Replacement v0.3 — 2026-12-09

## Decision and scope

Fire v3 is a full visual replacement, not an optional spark overlay. The WFXM mask remains the source of particle birth coordinates. All visible Fire particles are owned by one persistent particle pool. Fire v2 lighting is preserved as an independent, accepted subsystem.

## Exact source inspected

- `EK ENB 3.0_src.zip`
- SHA-256: `4263c051bf5bbe1e53edb84967c9f1ee32a1b154536d48ede3eeb80ba349cbf5`
- 5,085 ZIP entries; 4,857 Smali files; ZIP CRC PASS.
- `weaponfx.zip` SHA-256: `920c67f51a9bb00366630e2bff547095caa55eec025ad9731c2dd0221696b226`; CRC PASS.
- `EK_Visual_Engine_Skill_Unrestricted.zip` SHA-256: `e6eb58c9a2552a4ce66dd21304375407d1d04b3a0f7d6037d1220998a066cc3b`; CRC PASS.

The source already contained `WeaponFXFireParticlePoolRuntime.smali`, but `WeaponFXFireParticleRuntime.draw()` rendered its old stable mask-bound particle loop first and only then reached the pool dispatch. Therefore the pool was not a full visual replacement. The supplied `weaponfx.zip` contains `weaponfx/shock_pixel_1x1.png` (1x1 RGBA), already used by the existing ShockCore and Poison runtimes.

## v0.3 implementation

Patch: `WeaponFX_Fire_v3_Visual_Replacement_v0.3.zip`

SHA-256: `9e0ec28d7fd23c7ebffb3a124b30e51f035d9bc1a6dfae0f8d9a0b83464a5962`

Contains only four Smali files and README:

1. `WeaponFXGenericLayerRenderer.smali`
   - Fire dispatch now goes directly to the dedicated Fire runtime.
   - Removed the Fire-specific `GameAssets.s[12]` / `fire_small` particle setup.
   - Existing Cold shared particle loop is byte-for-byte unchanged from `:legacy_motion_setup` through `:particle_done`.
   - Existing Fire light, Cold light, Poison, Shock and Shock burst dispatches remain outside the visual rewrite.

2. `WeaponFXFireParticleRuntime.smali`
   - Reduced to a thin dispatcher. The old mask-bound per-slot sprite loop and `WeaponFXParticleMotion` calls are removed.

3. `WeaponFXFireParticlePoolRuntime.smali`
   - Becomes the sole Fire particle renderer.
   - Preallocates 72 slots with independent position, velocity, age, lifetime, size, phase and kind state.
   - Emits from WFXM opaque points; updates use elapsed time.
   - Separates embers, hot motes and short white-gold sparks with different lifetimes, sizes, colors and alpha curves.
   - Uses the existing 1x1 white pixel primitive instead of the old `fire_small` sprite.
   - Resets stale particles after a render gap and clears the pool when the canonical mask template changes.
   - Saves/restores packed Batch color on normal and exception exits.
   - Owns and disposes its pixel Texture/TextureRegion.

4. `WeaponFXPixelParticleAssets.smali`
   - Adds Fire pool disposal to the existing VFX texture cleanup lifecycle.

## Preserved boundaries

- `WeaponFXFireLightRuntime.smali` is unchanged and is not included in the patch.
- Fire v2 PointLight position, radius, pulse, tick and reset behavior are not modified.
- Cold shared loop is byte-for-byte unchanged.
- Shock and Poison implementations, WFXM masks, WFXP paths, atlas definitions and gameplay damage logic are unchanged.

## Static validation

- All edits were made with Python against the exact source archive above.
- ZIP CRC: PASS.
- Branch-label audit: PASS; no duplicate labels or unresolved branch targets in the four changed files.
- Register audit: PASS; no out-of-range registers and no high registers in 4-bit move/invoke operands.
- Verified relevant descriptors against the supplied Smali: Batch draw/setColor/getPackedColor, Texture(String), TextureRegion(Texture), GLTexture.setFilter and Texture.dispose.
- Fire light helper SHA-256 remains `bdae156c600eedf27c726592266424a2f6984388c2c2c317c4bde7bf5f5b6067`.
- Cold loop byte-for-byte comparison: PASS.

## Not performed / acceptance status

No Smali assembler was available in this environment. No Apktool/DEX build, APK installation or device test was performed. v0.3 is a static-validated patch candidate, not a runtime-accepted release.

## User-side verification sequence

1. Build with Apktool M.
2. Test Fire on zweihander/greatsword, ordinary sword, axe, staff/wand and bow.
3. Confirm no old `fire_small` particle cloud or old mask-bound particle motion remains.
4. Confirm independently rising embers, brighter short sparks and staggered fade.
5. Switch weapon templates and confirm particles from the previous template are cleared.
6. Unequip Fire and verify particles expire.
7. Recheck accepted Fire v2 light, then regression-check Cold, Shock and Poison.
