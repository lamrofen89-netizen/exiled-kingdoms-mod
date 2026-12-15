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
