# WeaponFX Spirit v0.1 — procedural orbital runtime

**Date:** 2026-12-10  
**Status:** static-validated implementation candidate; not yet assembled or accepted in-game.  
**Exact source archive:** `EK ENB 3.0_src.zip`  
**SHA-256:** `9edd07541aae8fbf2a7086733ed52fb77c53c42930db38824e3e36813c75777e`  
**Archive:** 5,085 ZIP entries; 4,857 Smali files; ZIP CRC PASS.

## 1. Scope and design basis

This is the first implementation pass for the Spirit/Holy weapon effect. It follows the elemental motion specification in `WEAPONFX_ELEMENTAL_MOTION_ARCHITECTURE_AUDIT_2026-12-05.md`:

- smooth orbital / elliptical arcs;
- phase offsets between particles;
- gentle luminous pulses.

The earlier Stage 4/5 prototype audit identified `fire_medium_purple` as a promising Spirit visual reference. The runtime does **not** draw that animation strip. It uses the existing 1x1 white pixel primitive and applies a violet / ivory / pale-lilac palette, keeping the effect procedural and mask-bound.

## 2. Source facts verified against this archive

- `Damage$DamageType` ordinals: Normal=0, Fire=1, Cold=2, Shock=3, Death=4, Toxic=5, Spirit=6.
- `Damage.a(String)` already maps Spirit compact tokens `sp` and `p`; no enum or parser change is required.
- `WeaponStats` exposes primary `damageType` and secondary `has_secondary_damage`, `secondary_Damage`, `secondary_damageType`.
- `WeaponFXElementProfile.hasType(Character, int)` already checks both primary and positive secondary damage, with null guards. Spirit classification is a one-line specialization: `isSpirit(character)` calls `hasType(character, 6)`.
- The active rendering route is `Character` → `WeaponFXLayerProbe.inspect()` → `WeaponFXAssetResolver.resolve()` → `WeaponFXGenericLayerRenderer.draw()`.
- `WeaponFXGenericLayerRenderer` already receives transformed WFXM points from `WeaponFXMaskTransform.getPoints()`. Spirit consumes that returned array directly. It does not remap atlas frames, UV flips, or mask coordinates.
- The active source does not establish callsites for the legacy `ShortbowFireRenderer.draw()` or `WeaponFXLayerRenderer.draw()` methods. This patch does not touch either class.

## 3. Implementation

### New helper

`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritRuntime.smali`

- Own 108-slot static particle pool.
- Uses the already-present `weaponfx/shock_pixel_1x1.png` asset as a white pixel primitive with Nearest filtering. No new game asset is required.
- Samples spawn anchors from the transformed WFXM point array.
- Uses `WeaponFXMotionProfile.scale(String, int)` for deterministic per-weapon variation.
- Uses independent phase offsets and smooth elliptical motion, with a small drift component.
- Applies a restrained violet / ivory / pale-lilac palette and lifetime-based alpha pulses.
- Emits one base mote per renderer pass; during an attack, emits an additional mote every third base emission.
- Uses frame-rate-independent age updates, clamped to 100 ms.
- Saves and restores the Batch packed color on both normal and caught-Throwable exits.
- Does not allocate a particle object or a new array per render pass.
- Owns its own Texture/TextureRegion lifecycle and disposes through the existing `WeaponFXPixelParticleAssets.dispose()` path.

### Narrow integration

1. `WeaponFXElementProfile.smali` — add `isSpirit(Character)Z` using the existing `hasType(character, 6)`.
2. `WeaponFXLayerProbe.smali` — add `spiritRequested` and `spiritAttackRequested`; clear them at probe entry and after the generic renderer returns.
3. `WeaponFXGenericLayerRenderer.smali` — add independent Spirit-only dispatch and a final Spirit overlay dispatch. Poison-only plus Spirit explicitly invokes both runtimes. Fire, Cold and Shock retain their existing paths.
4. `WeaponFXPixelParticleAssets.smali` — add Spirit runtime disposal to the existing common particle asset disposal sequence.

No changes are made to `Character.smali`, Damage enum/parser, WFXM masks, FrameMapper, MaskTransform, Fire, Cold, Shock, Poison, DynamicLight, or legacy unused renderers.

## 4. Mixed-element behavior

The dispatch preserves the existing independent-layer model:

- Spirit only → Spirit runtime.
- Poison + Spirit → Poison runtime, then Spirit runtime.
- Fire + Spirit → existing Fire runtime, then Spirit overlay.
- Cold + Spirit → existing Cold path and burst, then Spirit overlay.
- Shock + Spirit → existing Shock core/arcs, then Spirit overlay.
- Existing mixed profiles without Spirit retain their current dispatch.

Spirit has no PointLight in v0.1. The existing generic light-selection logic clears stale Fire light for a Spirit-only profile. A dedicated Spirit light is intentionally deferred until particle rendering is built and visually accepted.

## 5. Patch contents

- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXElementProfile.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritRuntime.smali` (new)
- `smali/net/fdgames/mod/weaponfx/particles/WeaponFXPixelParticleAssets.smali`

Only these changed/new Smali files are included in the patch ZIP, plus its README.

## 6. Static validation

Python checks performed against the exact source archive and patch contents:

- source ZIP CRC: PASS;
- exact source SHA-256 recorded above;
- method signatures and field references checked against the archive;
- local/parameter register bounds: PASS for all changed/new Smali files;
- 4-bit operand and invoke argument-width audit: PASS;
- method-local branch labels and targets: PASS;
- Spirit classifier → Probe flags → Generic dispatch → runtime call chain: PASS;
- Spirit disposal hook: PASS;
- no new DamageType enum value or parser token introduced.

## 7. Not performed / acceptance gate

- No Smali assembler was available in this environment.
- No Apktool M assembly, DEX verification, APK build, install, or device test was performed.
- This is **not** a runtime-accepted effect.

First user-side checks:

1. Build with Apktool M and send the complete build log if it fails.
2. Equip a Spirit primary-damage weapon and confirm the `WeaponFX SPIRIT v0.1.0 orbital pixel runtime reached` log.
3. Confirm motes remain attached to the weapon silhouette and follow weapon movement / animation.
4. Check idle and attack cadence, then test sword, axe, staff/wand, bow and zweihander.
5. Test a mixed-damage weapon with Spirit as secondary damage.
6. Regression-check Fire, Cold, Shock and Poison, including location transitions and equip/unequip.

Do not tune brightness, add a PointLight, or modify accepted effects until the first build and visual result are available.
