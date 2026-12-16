# WeaponFX Fire current-source audit — 2026-12-16

## Exact source supplied in this session

- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`
- ZIP entries: 5,105
- Smali files: 4,877
- ZIP CRC: PASS
- Method: Python archive inspection and static Smali call-site/source audit only.
- No Smali assembly, Apktool build, APK installation, or device test was performed here.

This is a new baseline. It is not byte-identical to the previous 2026-12-16 baselines `908727...`, `ccd72...`, or `7d881...`. All future patches must target this exact SHA or a newly supplied later archive.

## Patch presence verification

The archive contains both changes the user confirmed in the APK used for the latest Fire video/log:

1. **Legacy Fire runtime removal**
   - `WeaponFXFireParticlePoolRuntime.smali` contains the explicit comment that the legacy cloud renderer was removed; its modern pool loop continues.
   - `WeaponEnchantmentFXSmaliRuntime.draw()` routes the legacy hook to an early `:return`; the former animation drawing block remains physically present but is unreachable after that unconditional goto.
   - `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali` is a no-op compatibility stub. It retains `draw(Batch,FFF)V` and `dispose()V`, with no Pixmap/Texture work.
   - A full archive scan found **zero** active `ProceduralFireRuntime.draw(Batch,FFF)V` invoke sites.
   - The stub is in `smali_classes2`, not the primary `smali` tree.

2. **Light Diagnostic Collector v0.1**
   - Diagnostic session and both bridges are present.
   - `GameScreen.a(F)V` calls `WeaponFXLightDiagnosticSession.tick()` at method entry.
   - `MainMenuScreen.a()V` calls `WeaponFXLightDiagnosticSession.stop()` at method entry.
   - Session writes `SESSION_START`, state changes, 5-second heartbeat, final snapshot and `SESSION_STOP reason=MAIN_MENU`.
   - `ItemStatusDebugLog.diagnosticEnabled` exists and is used by the dedicated diagnostic writer.
   - These are source-presence checks; runtime execution is supported separately by the user's supplied log review.

## Current Fire call graph

### Generic dispatch and weapon mask

- `WeaponFXGenericLayerRenderer.draw(Batch,TextureRegion,FFFF,String)V` maps the live atlas frame, resolves the canonical WFXM template and obtains transformed mask points via `WeaponFXMaskTransform.getPoints(...)`.
- When the Fire profile is active, the generic renderer calls `WeaponFXFireLightRuntime.updateFromMask(FFFF[I)V` before visual dispatch.
- The Fire visual branch calls `WeaponFXFireParticleRuntime.draw(Batch,[I,FFFF,String)V`, which is a narrow dispatcher to `WeaponFXFireParticlePoolRuntime.draw(...)`.
- The Fire visual branch then exits the shared particle dispatcher path; it does not fall through into the legacy shared Cold particle loop.

### Detached ParticlePool

- Pool capacity: 72 slots.
- Particle kinds: ember, hot mote, white-gold spark.
- `spawn()` increments the render-pass counter and attempts one birth every second renderer pass. It finds a free slot and samples the WFXM point array using a prime-step index.
- Update uses elapsed nanoseconds. A long render gap greater than 0.15 s resets the pool; update delta is capped at 0.1 s, with a small first-frame fallback.
- The draw method renders the current active slots using the shared radial pixel texture, then restores the packed Batch color.
- Emission remains render-pass based, not elapsed-time based. Its births/second therefore depend on renderer FPS. This is a separate measurable property, not proof of the large-cloud symptom.

### WFXM Surface Sheath

- Drawn every Fire pool render pass, independently of the detached-particle every-second-pass gate.
- Samples `min(maskPointCount, 16)` points, evenly distributed across the full point array using `sampleIndex * pointCount / sampleCount`.
- Local surface diameter is computed from the smaller local WFXM bounding-box extent, floored to 4 mask units, multiplied by 0.65, and clamped to the larger draw dimension.
- Each sample draws an outer amber glow and an inner hot core. The Batch packed color is restored after the loop.
- The current implementation therefore produces up to 32 sheath draw calls per renderer pass (two layers per sample), in addition to active detached particles.

### Fire PointLight

- One centroid-anchored `WeaponFXFireLightRuntime` PointLight is created through `WeaponFXDynamicLight.getRayHandler()`.
- Current source constructor: 8 rays, base radius 48 world units, warm RGB approximately (1.0, 0.56, 0.2), base alpha 0.16.
- Each update applies gentle radius breathing (amplitude 1.5) and scales both radius and alpha with `WeaponFXLightingProfile.worldLightScale(x,y)`.
- Light is marked through `WeaponFXLightOwnership.mark()`, repositioned at the transformed WFXM centroid, and removed after the 150 ms no-render timeout.
- `WeaponFXDynamicLight.reset()` resets FireLight before clearing the RayHandler reference.
- The FireLight logger's creation message still says `radius=72`, while the constructor constant in the current method is 48. Treat that message as stale diagnostic text; the source constant is authoritative.
- The FireLight runtime logs a null-handler path when `getRayHandler()` returns null. A null message in a log must be correlated with the exact render/lifecycle moment; it does not alone prove that an existing light was lost.

## Important boundaries

- The latest APK's large orange cloud cannot be attributed to the retired `ProceduralFireRuntime`: this archive has no active call site, and the user confirmed the legacy-removal patch was installed in that APK.
- The prior A/B/C layer-isolation tests did not reproduce the cloud in any isolated layer. Do not repeat them without a specific reason.
- Do not install the older Fire cloud render/lifecycle fix; it is superseded by legacy removal in the current APK.
- Do not change WFXM masks, FrameMapper, MaskTransform, Fire palette, or the accepted PointLight parameters during the next diagnostic pass.
- Do not infer the Fire symptom from Spirit or from a PointLight's color alone.

## Next implementation: Fire Runtime Trace v0.2

Extend the existing diagnostic session rather than creating a second logger/session. Add a narrow helper that records the most recent Fire renderer state and appends it to the existing one-second diagnostic snapshot.

Required fields:
- Fire dispatch marker, resolved template, transformed WFXM point count and draw dimensions.
- Pool render-pass counter, active slot count, spawn attempts/successes, update delta, pool reset reason.
- Surface sample count, computed local surface dimension, Batch packed color before/after, number of outer/core draws.
- Fire PointLight identity/ownership marker, handler identity, centroid, worldLightScale, computed radius/alpha, and create/update/remove/reset/null-handler events.
- Keep writes state-change driven with the existing 5-second heartbeat; no per-particle/per-sample log spam.
- Session must still span map transitions and stop only at the main menu.

Before packaging, Python validation must cover method boundaries, duplicate/unresolved labels, branch targets, exception labels, .locals/register bounds, v0-v15 compact invoke windows, invoke word counts, literal ranges, custom signatures/fields and ZIP CRC. Patch ZIP must contain only changed/new files plus README.

## Status

**Source baseline verified; runtime root cause still unresolved.** The next valid action is to implement Fire Runtime Trace v0.2 against this exact SHA, then let the user build and capture one controlled run. No visual or lighting tuning is justified until that trace distinguishes the remaining layers and their interactions.
