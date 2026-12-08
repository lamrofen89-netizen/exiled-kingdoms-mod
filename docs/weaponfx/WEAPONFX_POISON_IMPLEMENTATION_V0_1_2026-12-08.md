# WeaponFX Poison v0.1 implementation record

**Date:** 2026-12-08  
**Status:** Patch prepared; static validation passed; assembly and device test pending.

## Source baseline

- Archive: EK ENB 3.0_src(1).zip
- SHA-256: 21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0
- ZIP integrity: CRC PASS
- The archive was recovered from its original first upload and used as the exact source for this implementation. It was not replaced with an older source snapshot.

## Patch artifact

- File: WeaponFX_Poison_v0.1_patch_2026-12-08.zip
- SHA-256: b24683943b57ef43e47aec123b64e69faca5ab5f1db2ef2896f47f6b98ad573c
- Contents: seven Smali files and README_POISON_v0.1.md
- No new image asset is included. The runtime reuses weaponfx/shock_pixel_1x1.png from the separate weaponfx.zip asset package (SHA-256 920c67f51a9bb00366630e2bff547095caa55eec025ad9731c2dd0221696b226; 1×1 RGBA white). The Smali baseline contains no PNG assets, so keep the existing WeaponFX asset package integrated.

## Runtime design

The effect is procedural and pixel-only. No premade gas, poison, fire or other effect sprite is drawn.

- **Attached core:** up to 36 low-alpha pixels sampled from the already transformed WFXM points.
- **Particle pool:** 108 preallocated slots with independent active state, position, velocity, age, lifetime, size, phase and type.
- **Emission cadence:** one-particle-per-renderer-pass cadence matching the existing ColdParticleRuntime; particle aging remains delta-time based.
- **Motion:** upward buoyant drift plus phase-shifted sinusoidal lateral curl; per-weapon/per-particle deterministic scale from WeaponFXMotionProfile.scale(String,int).
- **Particle types:** muted green vapour motes, brighter acid droplets with a short secondary pixel, and pale green bubbles with an offset highlight pixel.
- **Attack response:** one extra emission every third base emission while the existing attack-state flag is active.
- **Timing:** delta-time particle aging with a 100 ms frame-stall cap; individual lifetimes are independent.
- **Rendering:** white 1×1 texture region, nearest filtering, per-pixel tint/alpha, and restoration of the Batch packed color on normal and exception exits.
- **Lighting:** no new PointLight, shader or FBO. Poison-only suppresses and clears the warm Fire point light rather than inheriting an orange glow.
- **Lifecycle:** texture disposal is connected to the existing WeaponFXPixelParticleAssets.dispose() path; The pool is shared like the existing ColdParticleRuntime; particles expire naturally and are cleared on lifecycle disposal. v0.1 does not add per-character owner isolation.



**Shared-pool limitation:** like the existing ColdParticleRuntime, Poison v0.1 uses one static pool and does not isolate particles by Character owner. If simultaneous Toxic weapons on multiple actors produce cross-actor artifacts, add owner-specific pool partitioning in a later revision rather than changing the confirmed Cold runtime.

The new visual-engine archive contributed the zero-GC pool pattern, curved particle motion, and strict render-state/lifecycle discipline. The first implementation deliberately does not include the suggested additive-highlight pass, global Bloom, FBO residue or custom shader; those remain deferred until the pixel effect is visually accepted.

## Damage routing verified in source

- Damage$DamageType.Toxic has ordinal **5**.
- Damage.a(String) maps literal token t to Toxic.
- WeaponFXElementProfile.isToxic() checks primary WeaponStats.damageType, and checks secondary secondary_damageType only when has_secondary_damage == true and secondary_Damage > 0.
- Fire is checked separately so a Fire + Toxic weapon can retain Fire and add Poison.
- The literal weapon-data word poison is **not** proven to map to Toxic by the inspected parser. Historical data references to poison and toxic remain distinct until the active weapon-data parser is verified. Do not mass-rewrite those values based on this patch.

## Hook coverage

- Generic WFXM route: WeaponFXGenericLayerRenderer.
- Shortbow special route: ShortbowFireRenderer, preserving the existing shortbow geometry correction.
- Zweihander special route: WeaponFXLayerRenderer, preserving its existing geometry/light anchoring.
- Poison-only bypasses the Fire particle loop. Fire + Poison retains both visual layers. The generic route can also add Poison after existing Cold or Shock dispatch.
- The attack state is read through the same MapActor.L() signal used by existing renderer attack flags. Its exact timing still needs runtime confirmation.

## Changed files

1. smali/net/fdgames/mod/weaponfx/runtime/WeaponFXPoisonRuntime.smali — new isolated pixel runtime.
2. smali/net/fdgames/mod/weaponfx/runtime/WeaponFXElementProfile.smali — shared primary/secondary type matcher plus Fire/Toxic accessors.
3. smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali — Toxic routing, Poison-only branch, overlay dispatch and warm-light suppression.
4. smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali — profile/attack flags and special-path setup/reset.
5. smali/net/fdgames/mod/weaponfx/runtime/ShortbowFireRenderer.smali — narrow Poison-only and overlay hooks.
6. smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali — narrow zweihander Poison hooks and warm-light suppression.
7. smali/net/fdgames/mod/weaponfx/particles/WeaponFXPixelParticleAssets.smali — Poison texture lifecycle disposal hook.

No Fire, Cold or Shock runtime implementation was rewritten.

## Static validation performed with Python

- All seven Smali files parsed by the local structural checker.
- Register bounds checked against .locals and parameter word counts.
- 4-bit register constraints checked for move, array-length and non-range invoke forms.
- const/4 and const/16 literal bounds checked.
- Duplicate labels and unresolved branch labels checked.
- New Poison runtime and ElementProfile helper references checked against declarations.
- Patch ZIP contents and CRC checked.

**Result:** all custom static checks passed.

## Not performed

- No Smali assembler run.
- No Apktool M build.
- No DEX verification.
- No APK installation.
- No in-game visual, crash, performance or device test.

## First test sequence

1. Use a weapon whose active WeaponStats.damageType is confirmed to be Toxic (the inspected parser token is t).
2. Equip it with a valid WFXM mask and confirm log line: WeaponFX POISON v0.1 procedural pixel runtime reached.
3. Confirm Poison-only has no Fire particle loop or warm orange point light.
4. Check that the attached core follows the weapon mask and the motes/droplets drift only a short distance from it.
5. Compare idle and attack emission.
6. Test one ordinary sword/axe, shortbow and zweihander.
7. Test Fire + Toxic and, on the generic route, Cold + Toxic and Shock + Toxic.
8. Send the Apktool log and in-game screenshots before any Spirit work begins.

Poison remains the active workstream until the user confirms the visual result. Spirit and Decay must not start yet.
