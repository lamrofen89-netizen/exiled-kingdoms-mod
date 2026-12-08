# WeaponFX Shock — closed checkpoint (2026-12-08)

## Acceptance

The project owner explicitly confirmed the Shock effect is working and declared the Shock workstream closed after applying the RayHandler Micro-Arc light lifecycle fix. This is a user-reported in-game success, not an assistant-side APK build or device test.

## Accepted source snapshot

- User-provided archive: `EK ENB 3.0_src(1).zip`
- SHA-256: `21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0`
- ZIP entries: 5,080; Smali files: 4,852; ZIP CRC: PASS.
- This is the exact archive inspected for this checkpoint. It supersedes earlier cold-start source references for new work; do not describe it as byte-identical to earlier archives.

## Full Shock light-chain audit

The following chain is present in the accepted source:

1. `GameLevelRenderer` creates/sets the active RayHandler through `WeaponFXDynamicLight.setRayHandler(Lc/f;)V`.
2. `WeaponFXDynamicLight.getRayHandler()Lc/f;` exposes the current handler to the dedicated Shock arc-light controller.
3. `WeaponFXGenericLayerRenderer.draw()` dispatches `WeaponFXShockArcBurstRuntime.draw(...)` after mask/frame resolution.
4. `WeaponFXShockArcBurstRuntime` updates the three Micro-Arc light slots through `WeaponFXShockArcLightRuntime.update(IFFF)V` and advances the light controller with `tick()V`.
5. `WeaponFXDynamicLight.tick()V` independently calls `WeaponFXShockArcLightRuntime.tick()V`, so light expiry is not dependent on the weapon renderer being drawn that frame.
6. `WeaponFXDynamicLight.reset()V` calls `WeaponFXShockArcLightRuntime.reset()V` before clearing the old RayHandler reference. This removes the three pooled PointLights while their owning RayHandler is still alive.
7. `WeaponFXDynamicLight.setRayHandler()` calls `reset()` before storing a replacement handler, preventing stale pooled lights from surviving a RayHandler replacement.

The accepted Shock arc-light controller owns three PointLight slots and their per-slot colors/timestamps. The cleanup path is part of the accepted lifecycle fix.

## Preserved boundaries

- ShockArcBurst geometry/runtime v3.11 remains the accepted detached Micro-Arc layer.
- Fire and Cold paths are not to be redesigned as part of the next elemental-effect work.
- Bow OneLight remains a separate working path; do not merge it into or replace the three-slot Micro-Arc pool.
- The reduced axe/sword underlay and the existing dagger/bow appearance are accepted visual settings unless a new regression is reported.
- Do not reopen Shock absent a reproducible regression.

## Next elemental work: Toxic, Spirit, Death

The exact current source enum `Damage$DamageType` defines:
- `Toxic` ordinal 5
- `Spirit` ordinal 6
- `Death` ordinal 4

The next requested visual effects are Poison, Spirit and Decay. For source terminology, map Poison to `Toxic`, Spirit to `Spirit`, and Decay/Tlen to `Death` only after confirming the user's intended in-game naming. Do not invent additional DamageType enum values.

Before implementation:
1. Audit the current Fire/Cold/Shock profile and renderer dispatch contracts.
2. Trace how primary and secondary weapon damage types are read from `WeaponStats`.
3. Check whether Toxic/Spirit/Death are already handled by damage, resistance, item data or any visual hooks.
4. Design each visual as an isolated helper/runtime with narrow dispatch hooks; preserve Fire, Cold and closed Shock behavior.
5. Build and validate one effect at a time, beginning with source-level enum/profile mapping.

## Validation boundary

Python inspection and ZIP CRC validation were performed on the archive above. The user confirmed the Shock result in game. No assistant-side Apktool assembly, APK build, install or device test is claimed.
