# WeaponFX Poison (Toxic) — design and implementation plan (2026-12-08)

## Status

- Workstream opened: Poison first, then Spirit, then Decay.
- Current phase: design/source handoff and implementation preparation. No Poison Smali has been written or patched yet.
- Do not reopen or modify accepted Fire, Cold, or closed Shock.
- Current working session has the external `weaponfx.zip` asset archive and the new `EK_Visual_Engine_Skill_Unrestricted.zip` technical reference archive.
- The latest Smali baseline named in the previous cold start (`EK ENB 3.0_src(1).zip`, SHA-256 `21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0`) is not present in the current runtime filesystem. Re-upload it before source edits. Do not silently substitute an older baseline.

## Artistic contract

Poison is a living toxic medium, not recolored Fire and not a stock gas sprite.

- Build the effect from individual pixel primitives.
- Game sprites such as `gas`, `gas_weak`, `gas_2`, `gas_death`, `effect1`–`effect4` are visual references only; never draw them as the weapon-mounted effect.
- Main visual: restrained acid-green beads and tiny pixels attached to the weapon mask.
- Secondary motion: slow buoyant curl/spiral, with semi-transparent pixel clusters that expand and disperse.
- Rare droplets detach from the weapon, travel on independent trajectories, then fade. Vapour and liquid droplets should not share identical physics.
- Keep the weapon readable. Poison must not become a solid green blade or an opaque rectangular cloud.
- Use pixel-art edges and discrete clusters. No smooth blurred gas texture as the primary effect.

Suggested palette roles (tune in-game, not fixed final values):
- deep toxic green for low-energy body pixels;
- acid/lime green for active droplets and moving edges;
- yellow-green for rare hot highlights;
- muted olive/teal for fading vapour.
Avoid large white cores; Poison is chemical/organic, not electric.

## Technology to combine

### Proven WeaponFX foundations

1. **WFXM mask anchoring.** Consume the already transformed mask points supplied by the existing renderer path. Do not repeat frame mapping or X/Y flips in the Poison runtime.
2. **Cold-style independent particle lifecycle.** Reuse the architectural pattern of static per-particle state (active, position, velocity, age, lifetime, size/alpha) and mask-based spawning. Cold has a documented 108-slot pool; Poison gets its own arrays and tuning. Do not modify Cold.
3. **Deterministic variation.** Reuse `WeaponFXMotionProfile.scale(String,int)` as a stable per-weapon/per-particle variation source. It is not the Poison physics itself.
4. **Fire/Cold/ Shock separation.** Poison must have its own runtime, state, palette, motion law and reset/cleanup. Do not use the Fire particle loop as a fallback.
5. **Current pixel primitive.** The current external `weaponfx.zip` includes `weaponfx/shock_pixel_1x1.png` (1×1 RGBA). Verify its use/filtering and texture ownership in the current source before reuse. It is a white pixel primitive to tint, not a Poison sprite.

### New archive techniques worth adopting

- **Zero-GC static pools:** preallocate fixed particle slots and reuse them. Avoid arrays/objects allocated in the frame loop.
- **Two visual passes:** translucent body pixels first, then a very sparse additive highlight pass. Restore Batch packed color and blend factors on every exit path.
- **Curved motion:** use bounded phase-shifted sinusoidal/curl trajectories or a small Bezier-like path segment for selected droplets. Do not turn the entire effect into a continuous smooth ribbon.
- **Low-end throttling:** cap update dt and reduce optional vapour/secondary-pixel density when frame time is high; preserve core attached pixels.
- **Lifecycle discipline:** idempotent reset/dispose; no stale texture, RayHandler, or owner references after weapon/level changes.

### Deliberately deferred

- No global WorldPostFx/FBO rewrite.
- No mandatory custom shader or GLES 3 feature.
- No new dynamic PointLight in the first Poison pass.
- No persistent ground poison decal in this weapon-mounted effect task.
- Bloom/FBO and battlefield residue can be a later independent world-VFX workstream.

## Proposed runtime model (initial target, subject to source audit)

Use a new isolated helper, tentatively `WeaponFXPoisonRuntime`, with a narrow call from the existing elemental dispatch seam. Exact package, descriptors and hook are not fixed until the current Smali archive is re-uploaded and audited.

Conceptual layers:

1. **Attached toxic beads:** sample a bounded subset of transformed WFXM points. Keep a stable mask-local anchor and animate only small local offsets/alpha. This layer guarantees the effect remains attached to the weapon.
2. **Buoyant vapour motes:** a preallocated pool of small pixel particles. Slow upward drift, gentle lateral curl, gradual expansion and dispersion. Each mote has an independent phase and lifetime.
3. **Liquid micro-droplets:** fewer, brighter pixels. Short outward detach, slightly heavier/downward arc, independent lifetime. They must not drift far enough to look detached from the weapon's coordinate space.
4. **Attack release:** when the verified attack flag is active, briefly increase droplet emission and outward velocity. Do not wait for a long idle spiral to complete during a short attack window.
5. **Quiet gaps:** vary emission intervals deterministically. Continuous full-density noise would read as a green outline rather than toxic material.

Initial capacity is a profiling target, not a locked value: approximately 64–80 pooled particles total, with attached pixels derived from the mask and a smaller optional vapour/droplet split. Final count must be tuned against normal-scale captures and low-end frame time.

## Damage classification and dispatch constraints

- Existing documented enum: Normal=0, Fire=1, Cold=2, Shock=3, Death=4, Toxic=5, Spirit=6.
- Existing documented `Damage.a(String)` mapping: `t` → Toxic. This is the runtime classification contract; use DamageType rather than inferring from sprite names or colors.
- The UI icon region named `poison` is not proof of a suitable WeaponFX sprite or texture.
- Historical rules audits mention both `poison` and `toxic` identifiers in weapon data. Recheck the exact current active rules/parser before interpreting those strings as aliases.
- Primary and secondary weapon damage are stored separately. A valid secondary requires the source-verified `has_secondary_damage` and positive secondary damage conditions. Do not discard secondary classification or invent a priority for mixed-element weapons.
- Keep `proc_type` (stun/slow/EMP/paralysis) separate from elemental DamageType.
- Confirm current source signatures and actual call chain before implementing dispatch.

## Source-audit checklist after baseline re-upload

1. Verify archive SHA-256 and ZIP CRC.
2. Inspect exact current:
   - `WeaponFXLayerProbe`
   - `WeaponFXGenericLayerRenderer`
   - `WeaponFXGenericMaskCache` and `WeaponFXMaskTransform`
   - `WeaponFXColdParticleRuntime`
   - `WeaponFXMotionProfile` and `WeaponFXParticleMotion`
   - `WeaponFXPixelParticleAssets` / pixel texture owner
   - `WeaponFXDynamicLight` lifecycle only if the effect later needs light
   - `Damage$DamageType`, `Damage.a(String)`, `WeaponStats` primary/secondary fields
3. Verify current asset path and 1×1 pixel texture initialization/filtering/disposal.
4. Trace all GenericLayerRenderer callsites and current element dispatch without modifying Fire/Cold/Shock.
5. Verify the attack flag's semantics at the actual callsite.
6. Confirm the current WFXM transform is applied exactly once and that valid empty masks have a safe fade/update path.

## Implementation and validation sequence

1. Implement Poison motion prototype in Python using representative current WFXM frames and the 1×1 pixel primitive concept. Check attachment, density, pixel size, and trajectory separation.
2. Implement a new isolated Poison runtime; do not edit Fire, Cold or Shock runtime classes.
3. Add the smallest compatible hook/overload after verifying exact Smali signatures.
4. Use Python for Smali edits and static checks: register bounds/operand format, invoke word counts, labels/branches, method descriptors, resource paths, ZIP CRC and changed-file inventory.
5. Patch archive contains only new/modified files plus README.
6. User performs Apktool M build and device test. Record those as user-side results; do not claim assistant-side build or test.
7. Only after Poison is accepted, begin Spirit.

## Current asset archive record

- `weaponfx.zip` SHA-256: `920c67f51a9bb00366630e2bff547095caa55eec025ad9731c2dd0221696b226`
- 119 ZIP entries; CRC PASS.
- 57 WFXM masks, 57 WFXP Shock path files, 3 PNG files.
- Current WFXM sample `male_mainhand_longsword.wfxm` is 242,562 bytes; previous format audit documents 9×11 standard sheets and 4×5 ranged sheets with 140×140 frames. Reconfirm format against the current decoder after baseline upload.
- The current asset ZIP differs from the older 60-entry archive documented in the historical Shock audit. Do not treat them as byte-identical.

## New visual-engine reference archive

- `EK_Visual_Engine_Skill_Unrestricted.zip` SHA-256: `e6eb58c9a2552a4ce66dd21304375407d1d04b3a0f7d6037d1220998a066cc3b`
- 16 entries; ZIP CRC PASS.
- Relevant references inspected: `SKILL.md`, `shaders-and-additive-vfx.md`, `engine-hooks-and-lighting-v3.md`, `kinetics-depth-and-art-direction.md`, `combat-vfx-and-impact.md`, `postfx-bloom-and-world-v3.md`.
- Adopt zero-GC pools, two-pass additive highlights, safe Batch state restoration, and lifecycle discipline. Treat code examples as reference designs, not verified drop-in implementations.

## Explicit non-claims

- No Poison Smali runtime has been created.
- No current-baseline source audit has been completed in this session because the exact Smali ZIP is unavailable in the runtime filesystem.
- No Smali assembly, Apktool/DEX build, APK installation or device test has been performed.
