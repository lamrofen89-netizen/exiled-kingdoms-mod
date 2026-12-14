# WeaponFX Spirit v0.5.9 — Environment Light Control

**Date:** 2026-12-15  
**Status:** Candidate patch; user Smaling/build/runtime validation pending.

## Exact source baseline

- User-supplied archive: `EK ENB 3.0_src.zip`
- SHA-256: `dffba838d561e435fbb401ff74b7aad51b4ad2987d136d90481a8a7d9b08605c`
- ZIP entries: 5,100
- ZIP CRC: PASS

The archive already contains the v0.5.8 EnvironmentLight implementation and its integration points. No new hooks are needed.

## Source audit

- `WeaponFXSpiritRuntime.smali` invokes `WeaponFXSpiritEnvironmentLightRuntime.updateFromMask(FFFF[I)V`.
- `WeaponFXDynamicLight.smali` invokes the environment light's `tick()` and `reset()` lifecycle methods.
- Fire's `WeaponFXFireLightRuntime` uses `WeaponFXLightingProfile.worldLightScale(x,y)` to reduce world-light radius and alpha based on scene ambient brightness and nearby local light brightness.
- The Spirit environment light did not use this profile. It also used a broad radius formula, explaining why the environment spill could compete with the gold weapon/spark lights.

## v0.5.9 isolated change

Patch: `WeaponFX_Spirit_v0.5.9_Environment_Control.zip`  
SHA-256: `1751e5d7cd18441630385115557a63f119d0439b211bb1f8ce7b915e04dcb69b`

Only the following Smali file is changed:

`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritEnvironmentLightRuntime.smali`

Changes:

| Parameter | v0.5.8 | v0.5.9 candidate |
|---|---:|---:|
| Radius formula | 72 + 0.55 × max dimension | 54 + 0.35 × max dimension |
| Radius clamp | 88–144 | 64–104 |
| Rays | 16 | 16 |
| Base alpha | 0.14 | 0.14 |
| RGB | Champagne gold | Unchanged |
| Scene response | Fixed | Existing `worldLightScale(x,y)` |

The environment radius and alpha now follow the same location-aware brightness response already used by Fire. The six golden Spirit spark PointLights are not modified.

## Preserved

- Six golden spark PointLights and their colors/intensity.
- Spirit particle pool, emission cadence, motion and animation.
- WFXM centroid coordinate conversion.
- SpiritRuntime integration hook.
- DynamicLight `tick()` / `reset()` lifecycle hooks.
- Fire, Cold and Shock implementations.

## Validation and limitations

Python static validation passed:
- method boundary balance;
- duplicate label check;
- branch target resolution;
- physical register range check;
- compact invoke register check (no v16+ in compact invokes);
- ZIP CRC.

The environment did not contain Apktool or a Smali assembler. Therefore Smali assembly, APK build, installation and runtime behavior have **not** been verified by the assistant.

## Safe test procedure

1. Keep a copy of the current `WeaponFXSpiritEnvironmentLightRuntime.smali`.
2. Apply only the one-file replacement from the v0.5.9 patch.
3. Run Apktool M Smaling.
4. If Smaling fails, restore the backed-up single file. Do not modify SpiritRuntime, DynamicLight, spark lights or Fire to work around an assembler error.
5. If Smaling succeeds, test a dagger and a two-handed staff near a wall and on a dark road. Compare weapon/spark prominence and environmental spill.
6. Treat v0.5.9 as a candidate until user-side runtime confirmation.

