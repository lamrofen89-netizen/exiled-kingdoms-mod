# WeaponFX Poison v0.3.0 — Green Dynamic PointLight

Date: 2026-12-08

## Goal

Add one soft acid-green environmental light to a Poison-enchanted weapon. Droplets, bubbles and gas remain visual particles and do not own individual lights.

## Implementation

- New `WeaponFXPoisonLightRuntime` owns one shared `Lc/d` PointLight for the active Poison render path.
- `WeaponFXGenericLayerRenderer` Poison-only light branch still clears the warm Fire PointLight, then calls `updateFromMask(FFFF[I)V`.
- The light position is derived from the opaque WFXM point centroid and the current weapon transform.
- Light color is muted acid green; 8 rays; base radius 22 world units with a subtle radius pulse of about +/-0.5.
- `WeaponFXDynamicLight.tick()` calls Poison light expiry.
- `WeaponFXDynamicLight.reset()` clears Poison light before clearing/replacing the old RayHandler.
- Light is removed after 150 ms without a matching weapon render.
- No changes to Fire, Cold, Shock particle behavior or Poison particle motion.

## Patch

Archive: `WeaponFX_Poison_v0.3.0_green_pointlight_2026-12-08.zip`

SHA-256: `4beef606349b73fb7a0c334dde667e28ca9a04529935de673d57587d328065ba`

Contains only:
- `WeaponFXDynamicLight.smali` (modified)
- `WeaponFXGenericLayerRenderer.smali` (modified)
- `WeaponFXPoisonLightRuntime.smali` (new)
- this README

## Dependencies

Incremental patch. Requires the previously installed Poison v0.1.2 register-fix patch and v0.2.0 gravity/droplet patch. Apply v0.3.0 after both. Do not replace the newer Poison particle runtime with the v0.1.1 copy.

## Validation

- Baseline: `EK ENB 3.0_src(1).zip`
- Baseline SHA-256: `21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0`
- Verified existing PointLight constructor, move, radius, remove and RayHandler lifecycle APIs against the baseline.
- Python structural checks passed: method boundaries, branch labels, register bounds, required lifecycle hooks and ZIP CRC.
- Apktool assembly, DEX verification and in-game testing have **not** been performed.

## Test checklist

1. One soft green light appears on a Poison-only weapon.
2. Light follows the weapon during movement and attacks.
3. Light disappears after unequipping/hiding the weapon.
4. Level transitions / RayHandler replacement do not crash or leave stale light.
5. Fire, Cold and Shock retain existing lighting.
6. No per-particle PointLights are created.
