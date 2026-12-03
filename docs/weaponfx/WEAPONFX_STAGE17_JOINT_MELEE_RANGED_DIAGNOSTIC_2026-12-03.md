# WeaponFX Stage 17 — joint melee/ranged/projectile diagnostic

Date: 2026-12-03

## Inputs revalidated
- Accepted Smali source: `EK ENB 3.0_src(20261203-153045).zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`, 5,046 entries.
- Stage 10 diagnostic candidate: `WEAPONFX_Stage10_UV_Diagnostic_DstSign_candidate.zip`, SHA-256 `af09d593a85e8ee73266d33196a966c25821bcf2236e345078756f10739df2de`.
- Stage 16 longbow audit: `WEAPONFX_Stage16_Ranged_Longbow_Audit.zip`, SHA-256 `da666a3ce0f92cecc28860b1bd9b30d11a0259d8f3b4b5661aa663257ae545da`.

## Stage 10 gap addressed
The previous `WeaponFXLayerProbe.inspect` had a strict male `mainhand_zweihander` gate. The Stage 10 logger also capped itself at 12 unique UV samples and did not label actor state/facing. The latest user log still showed only ascending UV endpoints, while negative destination width was recorded. That log cannot prove the facing/action coverage because it has no state/facing labels.

Stage 17 keeps the Stage 10 probe and calls a new observer before its legacy zweihander gate. The observer resolves each live animation asset name using `Character.spriteIndex` → `AnimationLoader.a` → `AnimationSet.name`, then filters relevant mainhand and naked body layers. This avoids assuming that an equipped weapon name is the same as the live texture variant.

## Ranged discovery verified in source
`AnimationSet.<init>(String)` checks for `name + "_ranged.png"`. If present, it loads a separate `texture_ranged` under the base AnimationSet. Thus the AnimationSet key remains the base key while the live TextureRegion may use the ranged texture. This is the reason the observer records both AnimationSet name and actual texture dimensions.

The Stage 16 asset audit verified:
- `male_naked_ranged.png`: 560x700, 4x5, 20 nonempty 140x140 cells.
- `male_mainhand_longbow_ranged.png`: 560x700, 4x5, 20 nonempty cells.
- `male_mainhand_longbow.png`: 1260x1540, 9x11, 99 cells.
- The projectile is a separate `Projectile` object, loaded from its sprite identifier and drawn in `Projectile.a(Batch)` using the rotated Batch.draw overload.

## Patch design
Files:
1. Replace `WeaponFXLayerProbe.smali` with the Stage 10 destination-sign candidate plus a call to `WeaponFXJointDiagnostic.inspectActor`.
2. Replace `Projectile.smali` with one observer call after the original projectile draw.
3. Add `WeaponFXJointDiagnostic.smali`.

Actor records (`FXACTOR`) include asset key/index, state, facing, texture dimensions, grid and cell, UV endpoint order, destination signs, raw UV and destination rectangle. It covers:
- 1260x1540 / 9x11 mainhand assets;
- 560x700 / 4x5 ranged mainhand and naked body assets.
The actor record cap is 128 unique keys per process.

Projectile records (`FXPROJECTILE`) include sprite ID, object identity, position, angle, velocity, texture/region dimensions, UV and projectile type. After the first sample, a new position is logged when the same object moves >=8 world units in either axis. Global cap is 48 records.

Both observer methods catch Throwable. The hook is after the native projectile draw; it does not change the draw arguments or projectile simulation.

## Static validation
- Confirmed project field/method descriptors against the accepted baseline:
  `AnimationLoader.a`, `AnimationSet.name`, `TextureRegion.getTexture/getRegionWidth/getRegionHeight/getU/getV/getU2/getV2`, `Texture.getWidth/getHeight`, `MapActor.J`, `MapActor.facing`, `MapSprite.v/w`, and projectile sprite/angle/speed/type fields.
- Verified helper/probe/projectile method descriptors and register windows.
- Checked all branch labels for duplicates and unresolved targets.
- Verified the Probe modification is one observer call on top of the Stage 10 candidate.
- Verified the Projectile modification is one observer call after the original draw.
- No edits to `Character.smali`, `AnimationSet.smali`, `WeaponFXLayerRenderer.smali`, or WFXM assets.

## Important limits
- No `smali` assembler or Apktool executable is available in this environment.
- No DEX/APK build, install or device test was performed.
- Runtime confirmation that the selected longbow uses the 560x700 `texture_ranged` during its attack still requires the user's device log.
- The projectile hook logs observed movement, not an explicit impact event.

## Patch artifact
- `WeaponFX_Stage17_Joint_Melee_Ranged_Diagnostic_Patch.zip`
- SHA-256: `456d827d55d33d9a1ef2328df45e10c96acdd2ce133f47b7e57c066bf0fc05ad`
- Size: 10678 bytes; ZIP CRC PASS.
- Contains exactly three Smali files (two replacements, one new helper) plus README. No full project or assets.
