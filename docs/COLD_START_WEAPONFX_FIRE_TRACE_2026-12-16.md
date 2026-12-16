# Cold start — WeaponFX Fire Runtime Trace (2026-12-16)

Read this file first when resuming the Fire cloud investigation. It supplements the main project cold start and is authoritative for the current Fire diagnostic branch.

## Current exact source

User supplied `EK ENB 3.0_src.zip` in the 2026-12-16 session.

- SHA-256: `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`
- 5,105 ZIP entries; 4,877 Smali files; ZIP CRC passed.
- The archive contains both Legacy Runtime Removal and Light Diagnostic Collector v0.1.
- Full archive scan: zero active calls to `ProceduralFireRuntime.draw(Batch,FFF)V`.
- Compatibility stub remains in `smali_classes2`; do not reconnect it.

## Latest finding

`WeaponFXFireLightRuntime.update()` previously fell through from successful `setDistance()` into `:handler_missing`. Therefore the old `RayHandler is NULL` log line could be emitted after a successful update. It was not reliable proof of a null handler. Runtime Trace v0.2 fixes the branch with an explicit goto to `:update_done`.

## Patch prepared

`WeaponFX_Fire_Runtime_Trace_v0.2.zip`

- SHA-256: `1c89706182b70cc4edd21500f2071e2d1f57abbbedf9b962a0fffff071f69a93`
- 5 Smali files (4 modified + 1 new helper) and README.
- Extends the existing Light Diagnostic Session.
- Captures Fire template/mask geometry, pool frame/active count/delta/spawn attempts/successes/reset reason, Surface sample count/local dimension, actual Batch packed color before/after, Fire PointLight/RayHandler identities, centroid, applied adaptive scale, radius/alpha, and lifecycle counters.
- All trace-recording hooks are gated by `ItemStatusDebugLog.diagnosticEnabled`; they return immediately outside the active collector session.
- Existing one-second state-change snapshots, five-second heartbeat, map-transition continuity and main-menu stop remain unchanged.
- Python static validation PASS: ZIP CRC, method boundaries, duplicate/unresolved labels, branch/catch targets, register bounds, compact invokes, invoke ranges, helper signatures and diagnostic gates.
- Not assembled with Smali/Apktool. No APK build/install/device test was performed by the assistant.

Detailed report: [WeaponFX Fire Runtime Trace v0.2](weaponfx/WEAPONFX_FIRE_RUNTIME_TRACE_V0_2_2026-12-16.md).

## User test steps

1. Keep a backup of the current decoded source and APK.
2. Apply the patch only to the exact SHA above.
3. Build with Apktool M.
4. Equip a weapon whose Fire profile is confirmed.
5. Play normally, then return to the main menu so the collector writes its final snapshot and stop marker.
6. Send both the resulting `item_manager_debug_N.txt` and matching `WeaponEnchantmentFX_log.txt`.

Do not change Fire visuals, masks, Spirit, or other effects in the same test. The next analysis must identify whether the orange visual comes from detached particles, WFXM Surface Sheath, Batch color state, PointLight, or an interaction.

## Fire source facts to preserve

- Detached ParticlePool capacity: 72.
- One detached birth attempted every second renderer pass, only when a free slot exists.
- WFXM Surface Sheath draws every pass with up to 16 evenly distributed mask samples and two layers per sample.
- Surface diameter uses 65% of the smaller local WFXM bounding-box extent, floor 4 mask units, then clamps to the larger draw dimension.
- Fire PointLight: 8 rays, base radius 48, warm RGB approximately (1.0, 0.56, 0.2), base alpha 0.16, radius breathing amplitude 1.5, adaptive scale from `WeaponFXLightingProfile.worldLightScale(x,y)`.
- The old creation log string says radius 72 but the actual constructor constant is 48.
- The legacy procedural Fire cloud is retired. Do not apply the superseded cloud lifecycle candidate.

## Status

Trace patch is ready for user-side build and capture. Runtime root cause remains open. Do not claim a visual fix until the trace and device run support it.
