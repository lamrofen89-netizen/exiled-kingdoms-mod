# WeaponFX adaptive lighting and Fire direction — 2026-12-15

## Owner decisions and current direction

The user clarified that the current WeaponFX set is already visually strong and that the next major task is the lighting/depth layer, not a wholesale rewrite of individual effects.

### Effect status (owner-confirmed)

- **Shock — closed and accepted.**
- **Cold — closed and accepted.**
- **Poison — closed and accepted.** Important correction: Poison, Shock and Cold were developed before the adaptive-lighting system existed. They must not be described as already integrated with `WeaponFXLightingProfile`.
- **Spirit — existing implementation is promising; adaptive/environment-light behavior remains under refinement.** Preserve its established golden weapon-light identity and six golden spark lights unless a specific regression proves a change necessary.
- **Fire — visual/light-depth work remains open.** Existing Fire particle pool, WFXM Surface Sheath and PointLight are separate layers. The user tested diagnostic isolation A (ParticlePool), B (Surface Sheath), and C (PointLight). None of the isolated layers reproduced the previously observed large orange cloud. The weapon's native orange sprite coloration must not be mistaken for generated Fire light.
- **Decay — not yet implemented/closed.**

## Architectural decision: Adaptive Lighting & Depth

The next shared subsystem should connect existing effect renderers to the world, adding depth without replacing their accepted visual systems.

Separate responsibilities:

1. **Effect/self-rendering:** particles, arcs, wisps, sheath, contour and effect palette. Preserve each effect's identity and brightness floor.
2. **Weapon/environment PointLight:** dedicated RayHandler light attached to the weapon, sized from weapon bounds and effect profile; correct create/update/dispose lifecycle.
3. **Adaptive response:** use ambient and nearby RayHandler lights as inputs to environment-light response. Do not let the weapon's own light feed back into its own brightness calculation.
4. **Depth/diffusion layer:** soft spatial falloff and local surface illumination, distinct from both the effect's own particles and the actual PointLight. Avoid broad uniform color blobs.

`WeaponFXLightingProfile` already contains ambient and nearby positional-light sampling. Existing documentation records `ambientScale()` and `worldLightScale(x,y)`; these mechanisms must be audited against the current source and runtime before being treated as universally correct.

### Integration strategy

- Do not rewrite Poison, Shock or Cold to retrofit the new lighting architecture.
- First audit their current render and light routes. If useful, add narrow adapters or an optional environment-light channel while preserving their accepted visual output.
- Spirit and Fire are the current reference implementations for adaptive-light research, but neither should be assumed fully finished.
- Use one shared adaptive-lighting core with per-effect profiles/adapters rather than duplicating ambient/nearby-light calculations in every runtime.
- The adaptive environment channel must remain separable/disableable without disabling the effect itself.
- Preserve lifecycle correctness across equip/unequip, weapon changes, location transitions and renderer resets.

## Fire investigation checkpoint

Three isolated diagnostic patches were used:

- A: ParticlePool only.
- B: Surface Sheath only.
- C: PointLight only.

Owner's visual feedback: none of the isolated layers independently reproduced the large orange cloud seen in the original full effect. This suggests an interaction or an additional rendering route may be involved; it does not prove which component caused the original cloud.

The subsequent combined patch attempt incorrectly reused the legacy `ProceduralFireRuntime`. The user identified its output as an obsolete first-alpha visual (hard stepped green polygon/placeholder-like silhouette). **That implementation is rejected and must not be used as the new Fire cloud.** Do not reuse it as a base for production visuals.

New Fire direction:
- Restore the existing A+B+C layers as a unified stack.
- Design any new cloud renderer from current accepted WeaponFX techniques: Poison's soft procedural masses, Shock's transient bright micro-elements, Spirit's layered glow and adaptive lighting, and Fire's own warm temperature palette.
- Do not copy the old green legacy geometry.
- New cloud should use a soft, layered, animated silhouette with distinct hot core and warm outer falloff; adapt its bounds/orientation to WFXM/weapon family.
- Keep environment PointLight separate from the decorative cloud layer.
- No new implementation should be called runtime-tested until the owner builds and tests it in game.

## Cleanup milestone after effect completion

After Fire and Decay are complete and all effect profiles pass regression testing, run a dedicated WeaponFX cleanup/consolidation audit:

- identify dead/obsolete Runtime classes and dispatch branches by call-site/reference analysis;
- identify duplicate particle, glow and lighting mechanisms;
- inventory unused textures, atlases and masks;
- inspect RayHandler light ownership and lifecycle leaks;
- remove diagnostic switches/hooks and temporary test routes;
- profile draw calls, allocations and repeated calculations;
- update architecture docs and cold-start references.

Deletion rule: never remove a class, method or asset merely because it looks old. Prove it has no active callers/references, verify compatibility, and preserve a rollback checkpoint first.

## Current working rules

- Use the newest user-supplied Smali archive as the authoritative source; verify its SHA-256 before every patch.
- Use Python for Smali extraction, edits, diffs, register and invoke validation, labels, ZIP CRC and patch packaging.
- Prefer new helper classes and narrow hooks; do not rewrite accepted effect runtimes without a concrete reason.
- Patch archives contain only changed/new files plus a README.
- Check narrow registers (v0-v15), invoke operand limits/range windows, method boundaries, labels, branch targets and exact signatures.
- Clearly separate static validation, Smali assembly, APK build, install and owner-confirmed runtime results.
- Never claim an APK build or runtime test that did not happen.

## Immediate next work

1. Obtain/inspect the exact current Smali source archive and record its SHA-256.
2. Audit the full adaptive-lighting call chain: `WeaponFXLightingProfile`, `WeaponFXDynamicLight`, Fire and Spirit environment-light runtimes, RayHandler hooks, and each accepted effect's current light route.
3. Produce a call graph and responsibility matrix before changing code.
4. Design the shared adapter/profile contract.
5. Implement and test one effect at a time, beginning with the current adaptive-light reference path, without changing accepted Poison/Shock/Cold visuals.
6. Resume Fire cloud design only on the accepted current renderer technologies; legacy `ProceduralFireRuntime` remains rejected.


## Follow-up architecture audit — existing light ownership (2026-12-15)

This is a documentation-backed architecture map, not a fresh Smali source audit. The exact current Smali archive was not available for extraction in this session; reconfirm signatures and implementation details against the next supplied archive before editing.

### Existing ownership patterns

| Effect/path | Documented light ownership | Adaptive status |
|---|---|---|
| Fire | `WeaponFXFireLightRuntime` owns the warm weapon/world PointLight | Uses `WeaponFXLightingProfile.worldLightScale(x,y)` |
| Spirit | Core weapon light, six golden spark lights, and separate `WeaponFXSpiritEnvironmentLightRuntime` | Environment-light v0.5.9 candidate uses `worldLightScale(x,y)`; runtime acceptance must be confirmed |
| Shock | `WeaponFXShockArcLightRuntime` owns three pooled short-lived Micro-Arc PointLight slots | Dedicated arc lifecycle; reviewed docs do not establish use of the shared adaptive profile |
| Poison | `WeaponFXPoisonLightRuntime` owns one shared centroid-anchored PointLight with 150 ms expiry | Separate lifecycle; reviewed docs do not establish use of the shared adaptive profile |
| Cold | Shared RayHandler usage is documented; no dedicated Cold light Runtime was found in repository search | Exact contribution remains to be established from source; absence of a named class is not proof of no lighting |

### Lifecycle contracts to preserve

- `WeaponFXDynamicLight` is a shared RayHandler coordinator/lifecycle hub, not a replacement owner for every effect's lights.
- Shock's pooled lights tick independently of renderer draw and reset before the old RayHandler reference is cleared or replaced.
- Poison owns its PointLight, timeout, reset and clear path.
- The accepted RayHandler removal path unlinks a PointLight from RayHandler through the documented box2dlights removal method before disposal. Do not replace this with direct disposal.
- Spirit environment light has its own update hook from `WeaponFXSpiritRuntime` and tick/reset integration through `WeaponFXDynamicLight`. Do not duplicate those hooks.

### Updated architectural conclusion

Do **not** create one universal PointLight manager that takes ownership away from Fire, Spirit, Shock or Poison. Split the shared subsystem into:

1. **Shared scene-light sampler/profile:** reads ambient and nearby local-light information, performs distance attenuation, excludes the effect's own source to avoid feedback, and exposes a stable response value.
2. **Per-effect light adapters:** each effect retains ownership of its PointLight objects, colors, radii, pool sizes, expiry and lifecycle.
3. **Depth/diffusion renderer:** a separate visual channel for soft local surface glow/falloff, distinct from RayHandler PointLight and effect particles.

This permits optional environment adaptation for Poison, Shock and potentially Cold later without rewriting accepted particle systems or changing light ownership.

### Evidence and uncertainties

- `WEAPONFX_FIRE_SPIRIT_ADAPTIVE_REWORK_V2_2026-12-10.md` documents ambient sampling, strongest distance-attenuated nearby-light sampling, and minimum world-light scale 0.65. It explicitly describes local-source sampling as a static hypothesis pending runtime verification of RayHandler arrays and coordinate relationship.
- Spirit environment-light control v0.5.9 documents the mismatch between Fire and Spirit environment-light sizing and a candidate change to use the Fire-compatible profile. It is not owner-confirmed runtime acceptance unless subsequently confirmed.
- Shock closure documentation describes three pooled Micro-Arc light slots and independent tick/reset behavior.
- Poison light documentation describes one centroid-anchored green PointLight, 8 rays, base radius 22, subtle pulse and 150 ms expiry.
- Cold's exact lighting behavior remains an open source-inspection item.

### Next audit order

1. Inspect exact current `WeaponFXLightingProfile` source: RayHandler collection traversal, coordinate space, attenuation and self-light exclusion.
2. Inspect `WeaponFXDynamicLight`: owner-specific tick/reset/unlink paths.
3. Inspect Fire and Spirit environment-light implementations and identify which candidate versions are actually present.
4. Inspect Shock and Poison adapters only to define optional inputs; do not change accepted behavior yet.
5. Inspect Cold renderer path for direct or indirect light contribution.
6. Only then define a shared immutable light-response contract and per-effect adapter interface. No code change is authorized by this documentation-only audit.


## Static source audit checkpoint — 2026-12-15

### Exact source inspected
- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c`
- ZIP entries: 5,101; Smali files: 4,873; ZIP CRC: passed.
- This is a static Smali inspection only. No assembly, APK build, install or runtime test was performed.

### Verified live rendering route
`Character.smali` calls `WeaponFXLayerProbe.inspect()` from two weapon-render loop sites. The probe resolves the player's mainhand sprite, sets the elemental profile flags, and calls `WeaponFXGenericLayerRenderer.draw()`. This is the live generic rendering route found in the inspected source.

No direct call to `WeaponFXLayerRenderer.draw()` exists in the archive. It appears to be a legacy renderer rather than the current entry point; do not delete it yet because `WeaponFXDynamicLight` still calls its `elapsedSeconds()` method.

### Actual adaptive-lighting call sites
- Fire: `WeaponFXGenericLayerRenderer` calls `WeaponFXFireLightRuntime.updateFromMask()`. That runtime calls `WeaponFXLightingProfile.worldLightScale(x,y)` and scales both PointLight radius and alpha.
- Spirit environment spill: `WeaponFXSpiritRuntime.draw()` calls `WeaponFXSpiritEnvironmentLightRuntime.updateFromMask()`. Its radius is derived from max(abs(drawWidth), abs(drawHeight)), clamped to 64..104 world units by the current v0.5.9 implementation; it then applies `worldLightScale(x,y)` to radius and alpha.
- Spirit burst lights: `WeaponFXSpiritSacredBurstLightRuntime` also calls `worldLightScale()`.
- Spirit spark lights: `WeaponFXSpiritSparkLightRuntime` uses its own six pooled lights; no `worldLightScale()` call was found in that runtime.
- Poison, Shock Micro-Arc and Cold dynamic lights do not call `WeaponFXLightingProfile` in this source. Preserve their accepted behavior; any later integration must be a separate, tested change.

### Spirit chain correction
`WeaponFXSpiritLightRuntime.updateFromMask()` has no caller anywhere in the inspected archive. Its only external references are lifecycle reset/clear calls. The generic renderer's Spirit light branch calls `WeaponFXSpiritLightRuntime.clear()` in both the `spiritRequested` and non-Spirit branches. Therefore its core and wide PointLights are not part of the active Spirit render chain in this source.

The active Spirit environment light is `WeaponFXSpiritEnvironmentLightRuntime`, invoked directly from `WeaponFXSpiritRuntime.draw()`. Six spark lights are dispatched from active Spirit particles of kind 3. Three additional burst-light slots are dispatched by `WeaponFXSpiritSacredBurstRuntime`. Do not describe the unused `WeaponFXSpiritLightRuntime` core/wide lights as currently active.

`WeaponFXSpiritGlow` contains adaptive-light calls but no caller was found in the inspected archive. Treat it as unconfirmed/possibly legacy until the call graph proves otherwise.

### RayHandler sampler findings
The RayHandler bridge is implemented directly in `c/f.smali`:
- `getWeaponFXAmbientColor()` returns the handler ambient Color.
- `getWeaponFXLocalLightBrightness(x,y)` samples both internal light arrays (`f` and `g`) and returns the greater of the two array scores.
- Each array sampler computes luminance × alpha × linear radial falloff using the light origin, radius and Color.
- It skips a light only when squared distance from the query point is <= 0.04 (a 0.2-unit radius), intended to suppress the light at the exact weapon origin.

Two architectural cautions follow from the implementation:
1. The method comment says “nearest local light”, but the code returns the maximum brightness score, not the nearest light.
2. The self-light exclusion only catches lights very close to the exact weapon centroid. Spirit spark lights are positioned at particle coordinates, so offset sparks from the same weapon can still enter the sample. This creates a plausible self-feedback path for the next frame's adaptive Spirit environment light. It is a static code-level risk, not yet a runtime-proven visual defect.

Do not rewrite the sampler until its coordinate units, light-array semantics, and same-weapon ownership can be verified. A safer future design is to exclude WeaponFX-owned light instances by identity/owner metadata rather than by a small distance threshold.

### RayHandler lifecycle verified
- The game creates a new `Lc/f;` RayHandler and immediately passes it to `WeaponFXDynamicLight.setRayHandler()`.
- Before the game disposes the RayHandler, its teardown path calls `WeaponFXDynamicLight.reset()`.
- `WeaponFXDynamicLight.reset()` resets the Fire, Poison, Spirit environment, Spirit spark/burst and Shock Arc light runtimes, clears the legacy Fire/Cold/Shock-bow lights, and only then nulls its handler reference.
- `WeaponFXDynamicLight.tick()` is called from the game render loop and ticks the pooled/timeout light runtimes.

This supports the intended reset-before-dispose ordering in the inspected code. It does not by itself prove every location-transition path uses this teardown method.

### Immediate next audit tasks
1. Inspect both RayHandler light arrays' add/remove/disabled semantics and confirm coordinate units against the weapon mask transform.
2. Trace the six Spirit spark light slots and three burst slots through expiry, renderer reset, and location transitions; determine whether their offset lights contaminate the adaptive sample.
3. Audit whether `WeaponFXSpiritLightRuntime`, `WeaponFXSpiritGlow`, `WeaponFXLayerRenderer` and `ProceduralFireRuntime` are dead, legacy, or still indirectly used before proposing cleanup.
4. Continue Fire analysis from the live `WeaponFXGenericLayerRenderer` route; do not reconnect the rejected legacy green `ProceduralFireRuntime`.


## RayHandler list audit — 2026-12-16

Source archive verified on 2026-12-16: `EK ENB 3.0_src.zip`, SHA-256 `7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c`; 5,101 ZIP entries, 4,873 Smali files, ZIP CRC passed.

Verified findings from the complete Smali scan:

- `Lc/b;->c:Z` is assigned only once, in the `Lc/b` constructor, to `true`. No other Smali write to this field exists in this archive.
- The `Lc/b` constructor adds the light to `Lc/f;->f`. No Smali instruction adding an object to `Lc/f;->g` was found.
- `Lc/b;->b()` removes from `f` when `c == true`, otherwise from `g`. With the observed writes, the `g` removal branch is not reachable through ordinary Smali execution for these lights.
- `getWeaponFXLocalLightBrightness()` samples both `f` and `g`, then returns the maximum contribution, not a sum. The second list is initialized and disposed, but no population site was found in the inspected Smali.
- The earlier hypothesis that WeaponFX lights migrate between `f` and `g` is not supported by this archive and is withdrawn. The purpose/population of `g` remains unknown; do not infer native or runtime behavior beyond the inspected Smali.
- The sampler excludes only lights whose squared distance from the query point is at most `0.04` (radius 0.2). This is a positional heuristic, not owner-aware filtering. Spirit spark lights can therefore still be sampled when they are farther from the weapon centroid.

No game code was changed. Do not remove the `g` scan or modify RayHandler until its external/native usage is ruled out. Next: inspect actual RayHandler creation/update/dispose call sites and establish whether `g` can be populated outside the Smali code; then map each WeaponFX light's create/update/expire/reset lifecycle.


## Development direction reset — 2026-12-16

This section supersedes earlier “Immediate next work” and open-ended audit checklists in this document and in older Spirit/RayHandler notes. Historical findings remain useful; do not repeat their audits unless new source/runtime evidence contradicts them.

### Owner-confirmed direction

- **Adaptive Lighting & Depth is the primary shared workstream.** Build the shared scene-response and depth layer once, then connect effect-specific adapters to it.
- **Spirit is visually good overall and is no longer a standalone redesign workstream.** Finish its remaining environment interaction as part of the shared lighting/depth implementation. Preserve the established golden weapon glow, six golden spark PointLights, particle pool, emission cadence, motion and animation. Do not reopen Spirit particles or geometry absent a concrete regression.
- **Fire remains a separate visual refinement task after/alongside the shared lighting foundation.** Preserve the accepted ParticlePool, WFXM Surface Sheath and Fire PointLight as distinct layers. New cloud/depth visuals must use current WeaponFX techniques; the rejected legacy green first-alpha `ProceduralFireRuntime` must not be reconnected.
- **Decay remains pending implementation.**
- **Poison, Shock and Cold remain closed/accepted.** Do not retrofit or rewrite them merely to make the architecture look uniform. Any optional adapter is a separate change requiring a concrete benefit and regression test.

### Shared subsystem contract

1. A shared scene-light response service reads ambient and nearby world-light information and returns a stable response for effect adapters.
2. The sampler must avoid feeding WeaponFX-owned light back into the same effect's adaptive response. The current 0.2-unit positional exclusion is only a heuristic; do not call owner-aware exclusion implemented until it actually exists and is verified.
3. Per-effect runtimes retain ownership of their PointLights, colors, radii, pools, expiry and reset/dispose behavior. Do not centralize ownership in one universal PointLight manager.
4. A separate depth/diffusion renderer provides spatially local soft surface/environment illumination. It is not the decorative particle/cloud renderer and is not a substitute for RayHandler PointLight.
5. Keep effect identity and brightness floors. In particular, preserve Spirit's gold temperature and visible spark lights while improving only its interaction with the shared environment layer.
6. Preserve reset/unlink-before-dispose ordering and existing effect-specific lifecycle hooks.

### Implementation sequence

1. Consolidate existing repository findings into one current call/ownership map; do not repeat already documented RayHandler/Spirit/Shock audits.
2. Define the shared sampler/profile and depth-renderer contracts, including source exclusion, coordinate space, brightness floor, falloff, update cadence and lifecycle.
3. Implement the shared layer with narrow helper classes/hooks. Validate register bounds (v0-v15 where required), invoke formats, literals, labels/branches, signatures, ZIP CRC and patch contents with Python.
4. Integrate Spirit through the shared contract only; preserve its accepted visuals and test dark/bright scenes, nearby torches, weapon families, equip/unequip and location transitions.
5. Refine Fire on the accepted three-layer base; do not revive the rejected legacy renderer. Diagnose layer interactions only if new reproducible evidence requires it.
6. Implement Decay as an isolated effect after the shared contract is stable.
7. Run the final dead-code/duplicate-path/performance cleanup only after effect completion and regression tests.

### Stop conditions and evidence discipline

- Do not reopen a documented audit just to restate its findings. Start from the existing report and identify only the unresolved decision or new evidence.
- Do not treat static source risks as runtime-proven defects.
- Do not change accepted Poison/Shock/Cold behavior or Spirit particle visuals without a reproducible regression and explicit scope.
- Do not claim assembly, APK build, install or runtime validation unless performed.
- Latest inspected Smali baseline remains the archive recorded in the 2026-12-16 RayHandler audit. Before any code patch, require the newest user-supplied source archive and verify its SHA-256; do not assume the previous archive is still current.


## Shared scene-light ownership patch v0.1 — 2026-12-16

Candidate patch: WeaponFX_Scene_Light_Ownership_v0.1.zip.

Baseline: EK ENB 3.0_src.zip, SHA-256 7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c (5,101 entries; CRC passed).

### Problem addressed
The shared RayHandler sampler previously rejected a candidate light only when it was within 0.2 world units of the weapon query point. That positional heuristic did not identify ownership and could allow displaced WeaponFX spark/arc lights to feed back into the shared scene-light response.

### Patch design
- Add a boolean weaponFXOwned marker to the common light base class Lc/b;.
- Add helper WeaponFXLightOwnership.mark(Lc/b;).
- Mark all 20 WeaponFX PointLight constructor sites found in the current archive, across DynamicLight, ShockArc, Poison, Fire and Spirit runtimes.
- Make Lc/f;->sampleWeaponFXLightArray(...) skip explicitly marked lights before positional/radius/color sampling.
- Leave ordinary game lights and their existing attenuation calculation unchanged. Keep the 0.2 positional guard as an additional fallback.

This changes only adaptive scene sampling; it does not alter effect particle drawing, colors, radii, cadence, pools, or per-effect PointLight ownership/lifecycle. Poison/Shock/Cold visuals are not being redesigned; their owned lights are simply excluded from the shared environment sample.

### Validation status
- Python-generated patch contains 11 Smali files plus README (12 ZIP entries); only changed/new files are included.
- Baseline ZIP CRC and patch ZIP CRC passed.
- Static checks: method boundaries, duplicate/unresolved labels, .locals placement, and inserted marker invoke registers passed; 20 constructor sites marked.
- Smali assembler/Apktool unavailable in this environment. No assembly, APK build, install or device runtime test has been performed. Treat v0.1 as a static-validated candidate pending user-side build/runtime acceptance.

Next: assemble/build and inspect runtime logs in dark/bright scenes with nearby world lights and Spirit spark activity. If accepted, continue with the separate depth/diffusion layer contract; do not combine that visual renderer into the RayHandler sampler patch.
