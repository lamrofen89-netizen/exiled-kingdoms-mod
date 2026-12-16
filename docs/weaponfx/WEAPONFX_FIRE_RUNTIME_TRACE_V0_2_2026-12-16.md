# WeaponFX Fire current-source audit and Runtime Trace v0.2 — 2026-12-16

## Exact source

- `EK ENB 3.0_src.zip`
- SHA-256: `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`
- 5,105 ZIP entries; 4,877 Smali files; source ZIP CRC PASS.
- Static Python inspection only. No Smali assembly, Apktool/DEX/APK build, installation or device test was performed.

This source is not byte-identical to earlier 2026-12-16 baselines. Patches for older SHAs must not be applied blindly.

## Confirmed patch presence

The supplied source contains both the Legacy Runtime Removal and Light Diagnostic Collector v0.1 changes used in the latest APK:

- No active `ProceduralFireRuntime.draw(Batch,FFF)V` invoke exists anywhere in the archive.
- `WeaponFXFireParticlePoolRuntime.draw()` retains the modern pool and WFXM Surface Sheath; the legacy cloud call is absent.
- `WeaponEnchantmentFXSmaliRuntime.draw()` routes the retired direct Fire path to an early return. The old code block remains physically present but is unreachable after that unconditional goto.
- The compatibility stub is under `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali`, retaining no-op `draw(Batch,FFF)V` and `dispose()V`.
- Collector session/helper classes and RayHandler/MapLight bridges are present.
- `GameScreen.a(F)V` calls `WeaponFXLightDiagnosticSession.tick()`; `MainMenuScreen.a()V` calls `stop()`.
- The collector still writes through the existing ItemStatusDebugLog diagnostic gate and stops at the main menu.

## Current Fire route

1. `WeaponFXGenericLayerRenderer.draw()` resolves the current atlas frame/template and obtains transformed WFXM points.
2. On the Fire profile, it calls `WeaponFXFireLightRuntime.updateFromMask()` before visual rendering.
3. It dispatches the visual layer to `WeaponFXFireParticleRuntime.draw()`, a narrow wrapper around `WeaponFXFireParticlePoolRuntime.draw()`.
4. The pool updates elapsed-time particle state, attempts one detached birth every second renderer pass, draws the WFXM Surface Sheath every pass, then draws active radial particles.
5. The Fire PointLight is a separate centroid-anchored RayHandler light, with adaptive radius/alpha scaling through `WeaponFXLightingProfile.worldLightScale(x,y)`.

Current measured-from-source parameters:
- Detached pool capacity: 72.
- Spawn attempt: every second renderer pass, with a free-slot requirement.
- Surface Sheath: `min(maskPointCount,16)` evenly distributed WFXM samples, two draw layers per sample.
- Surface diameter: 65% of the smaller local WFXM bounding-box extent, floor 4 mask units, then clamp to the larger draw dimension.
- Fire PointLight: 8 rays, base radius 48, warm RGB approximately (1.0, 0.56, 0.2), base alpha 0.16; radius breathing amplitude 1.5; radius and alpha scaled by `worldLightScale`.
- The source's old creation log string says radius 72, but the actual constructor constant is 48. Treat the log text as stale.

## Confirmed false-null diagnostic defect

In `WeaponFXFireLightRuntime.update()`, the successful `setDistance()` path previously fell through into `:handler_missing` because there was no jump around that label. A successful light update could therefore emit `RayHandler is NULL` even with a valid handler.

Runtime Trace v0.2 adds a jump to `:update_done` after the successful update path. The null-handler trace now runs only when the handler reference is actually null. This corrects the diagnostic control flow; it does not change PointLight creation, color, radius, position or lifecycle.

## Runtime Trace v0.2 patch

- File: `WeaponFX_Fire_Runtime_Trace_v0.2.zip`
- SHA-256: `1c89706182b70cc4edd21500f2071e2d1f57abbbedf9b962a0fffff071f69a93`
- Payload: 5 Smali files (4 modified + 1 new helper) and README.
- New helper: `WeaponFXFireRuntimeTrace.smali`.
- Extends the existing Light Diagnostic Session; no second logger/session is created.
- Snapshot fields include resolved template, WFXM point count and draw geometry; pool frame, active slots, update delta, spawn attempts/successes and reset reason; Surface sample count/local dimension; actual Batch packed color before/after pool and sheath; Fire PointLight and RayHandler identity, centroid, applied worldLightScale, radius and alpha; light create/update/remove/reset/null-handler counters.
- Reset reason codes: 1=template change, 2=long render gap, 3=dispose.
- All trace-recording hooks are gated by `ItemStatusDebugLog.diagnosticEnabled`. Outside an active collector session, the hooks return immediately and the active-pool scan is skipped.
- Existing one-second state snapshots and five-second heartbeat remain; no per-particle/per-sample log spam.
- The false `RayHandler is NULL` fallthrough is corrected in the same patch.

### Static validation

Python checks on the final ZIP:
- ZIP CRC: PASS.
- Method delimiter balance: PASS.
- Duplicate labels and unresolved branch/catch labels: PASS.
- Local/parameter register bounds: PASS.
- Compact invoke register limit v0-v15 and maximum five words: PASS.
- Invoke/range register bounds: PASS.
- All 20 FireRuntimeTrace call sites resolve to exact helper method descriptors: PASS.
- Diagnostic gate present in all 15 trace-recording methods: PASS.

Not performed: Smali assembler, Apktool M Smaling, DEX/APK build, installation, or device runtime test. This is a diagnostic candidate, not a visually accepted Fire fix.

## User-side test protocol

1. Preserve the current APK/source backup.
2. Apply this patch only to the exact source SHA above.
3. Build with the user's Apktool M environment.
4. Run a Fire-profile weapon with a confirmed Fire damage profile.
5. Capture the normal diagnostic log. Let the run include at least one weapon draw interval and, if practical, a weapon unequip or weapon swap; return to the main menu to close the session.
6. Send the resulting `item_manager_debug_N.txt` and the matching `WeaponEnchantmentFX_log.txt`.
7. Do not combine this run with changes to masks, Fire palette, PointLight tuning, Spirit, or other effects.

The trace is intended to decide whether the orange visual is coming from detached particles, Surface Sheath, Batch state leakage, PointLight intensity/position, or an interaction between layers. Do not tune visuals before reading the trace.

## Status

**Exact source verified; trace patch statically validated; runtime root cause unresolved.** The retired legacy renderer is excluded from the current APK. The old null-handler message is not reliable evidence because of the source fallthrough defect now fixed by v0.2.
