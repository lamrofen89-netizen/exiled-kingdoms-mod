# WeaponFX Spirit Light Field — source audit and implementation architecture

Date: 2026-12-11

## Scope and inspected baseline

This note records the next Spirit direction after the user's v0.5.2 diagnostic build. It is an architecture/source audit, not a runtime patch.

- Exact uploaded archive: `EK ENB 3.0_src.zip`
- SHA-256: `9f37a7c543ab348ee67a41e2a24ecca8e542128edc2ffe7ecf6e9e752f5ed69c`
- ZIP entries: 5,097
- ZIP CRC: PASS (`ZipFile.testzip()` returned no failing entry).
- Inspected classes: `WeaponFXSpiritRuntime`, `WeaponFXSpiritGlow`, `WeaponFXSpiritLightRuntime`, `WeaponFXDynamicLight`, `WeaponFXGenericLayerRenderer`, `WeaponFXMaskTransform`, `WeaponFXTemplateResolver`, `WeaponFXMotionProfile`.

The source's `WeaponFXSpiritRuntime.draw()` contains the v0.5.2 isolation behavior: it does not call `drawCore()`; it calls `drawParticles()` and restores Batch packed color. The attack latch and four-spark spawn loop are present in this uploaded source. The Generic renderer still dispatches Spirit to this runtime and independently updates `WeaponFXSpiritLightRuntime`.

## Confirmed source facts

### 1. Three systems exist, but only two are currently active

- `WeaponFXSpiritRuntime`: owns the 108-slot particle arrays and particle drawing. In the uploaded source its public draw path is particle-only.
- `WeaponFXSpiritLightRuntime`: computes the transformed WFXM point centroid and updates a separate RayHandler PointLight. The Generic renderer calls `updateFromMask(FFFF[I)V` when Spirit is requested, including mixed-element profiles.
- `WeaponFXSpiritGlow`: contains a radial texture loader and `drawFromMask()`, but the active Spirit draw path does not call it.

### 2. Critical asset blocker

`WeaponFXSpiritGlow.getRegion()` attempts to load:

`weaponfx/weapon_glow_radial_spirit_128.png`

That asset is **absent** from the uploaded `EK ENB 3.0_src.zip`. Therefore simply re-enabling `WeaponFXSpiritGlow.drawFromMask()` would not produce the glow in this source; loading would fail-soft, set `failed`, and return null. The previous documentation describes the asset as part of an earlier candidate, but it is not present in this exact current archive. The next patch must include the verified PNG or a newly generated replacement at the exact expected APK asset path, and must verify packaging.

### 3. Existing glow is a single centered radial stamp

`WeaponFXSpiritGlow.drawFromMask()` computes the min/max bounds of transformed WFXM points, derives one local center, scales one radial region from the larger of mask extent and rendered dimensions, applies `WeaponFXLightingProfile.worldLightScale()`, draws one centered radial image, and restores Batch color.

This is a useful base primitive but not yet a spatial light field. It does not place multiple lobes along the weapon geometry, does not have independent field motion, and does not distinguish head/tip/shaft distributions.

### 4. WFXM point data and family identity

- `WeaponFXMaskTransform.getPoints()` returns transformed opaque points packed as 16-bit X/Y values. It caches arrays by resource path, frame, grid and flip flags.
- The generic renderer resolves a concrete frame key through `WeaponFXTemplateResolver.resolve()` and passes the resolved `weaponfx/<canonical-basename>.wfxm` key to SpiritRuntime.
- The point array is not a contour-ordered polyline. Do not connect consecutive array entries as a path.
- The resolver contains canonical families including `dagger`, `mace`, `maul`, `rod`, `wand`, `staff`, `greatstaff`, `shortsword`, `longsword`, `greatsword`, `zweihander`, `axe`, `battleaxe`, `hammer`, `warhammer`, `shortbow`, `longbow` and `greatbow`, with male/female variants and aliases. The exact canonical WFXM basename is a safer profile key than item display names.
- The user explicitly requires dagger, mace and magic wand support in addition to swords, axes, bows and staffs.

### 5. Light lifecycle

- `WeaponFXDynamicLight.tick()` calls `WeaponFXSpiritLightRuntime.tick()`.
- `WeaponFXDynamicLight.reset()` calls `WeaponFXSpiritLightRuntime.reset()` before dropping the shared RayHandler reference.
- Spirit PointLight has its own update/clear/reset path and an inactivity timeout.
- Preserve this lifecycle. Do not create a second PointLight manager or move ownership out of DynamicLight without a proven reason.

## Design decision: Light Field, not a recolored surface particle effect

Spirit should read as a weapon carrying a small, living source of sacred light. The sprite's own tint is not evidence of the effect: the visual layer must also work on untinted weapons such as bows.

Separate the responsibilities:

1. **Anchor / world light** — existing Spirit PointLight remains attached to the WFXM centroid and illuminates the world.
2. **Spatial glow field** — new visual layer made from several overlapping radial lobes distributed over the weapon's opaque geometry. It has a slowly changing envelope and independent local pulses. It must not be a single giant disc or a pixel-by-pixel surface fill.
3. **Ambient motes** — small luminous objects born on WFXM points, then detached into independent world-space motion. They may drift, arc, slow, fade, and occasionally curve back, but must not all orbit or all rise vertically.
4. **Attack burst** — separate event-driven pool for brief, bright, directional sparks. Keep the visual language of the user's preferred reference video: compact bright cores, short tapered pixel trails, particles visibly separating from the weapon, rapid fade.

The world PointLight and visual glow field are related by position and lighting profile, but they must not be the same object or share a single rigid transform. The PointLight should remain stably anchored; the visual envelope may lag and deform slightly. This avoids making the actual world illumination look detached or broken during fast movement.

## Geometry profiles

Profiles are selected from the resolved canonical WFXM resource key, not guessed from item names. The first implementation should support these families:

| Canonical family | Spatial glow distribution | Motion / burst character |
|---|---|---|
| `dagger` | compact, narrow, biased along short blade | quick, short-lived motes and compact sparks |
| `shortsword` / `longsword` | elongated blade lobes | edge-biased motes and moderate spark fan |
| `greatsword` / `zweihander` | long, slightly broader field | wider but still sparse burst |
| `axe` / `battleaxe` | weighted toward blade/head region | lateral flashes around head |
| `mace` / `maul` / `hammer` / `warhammer` | compact, dense field around striking head | heavier, short-range burst |
| `wand` / `rod` | compact bright tip lobe plus faint shaft field | fine motes and tiny tip sparks |
| `staff` / `greatstaff` / `spiritstaff` | tip-weighted field with weak shaft continuity | slow streams from the head |
| `shortbow` / `longbow` / `greatbow` | curved distribution sampled from actual mask geometry | fine drifting motes; do not draw a straight centerline |

These are initial geometry hypotheses. Verify the actual WFXM previews and rendered orientation before fixing per-family coefficients. Offhand families must not accidentally inherit mainhand profiles unless their canonical keys are explicitly mapped.

## Proposed runtime split

Prefer new helper classes and narrow hooks over rewriting existing elemental runtimes:

- `WeaponFXSpiritLightFieldRuntime`: derives spatial lobes from transformed points, updates field envelope/pulse state, draws radial lobes, saves/restores Batch color.
- `WeaponFXSpiritMoteRuntime`: owns ambient mote state and independent motion.
- `WeaponFXSpiritBurstRuntime`: owns a small attack-only pool and one-shot event scheduling.
- Existing `WeaponFXSpiritRuntime`: remains the entry point / compatibility dispatcher, forwarding mask, bounds, family key and attack state.
- Existing `WeaponFXSpiritLightRuntime`: remains the RayHandler PointLight owner.

Avoid a global single previous-centroid state as a proxy for weapon velocity: multiple weapons, frame variants, or simultaneous draw paths could contaminate it. If visual field inertia is implemented, key state by canonical mask family plus a stable renderer identity if one is available. If no stable identity exists, use a bounded family state with explicit reset/timeout and do not infer precise swing direction. The current Spirit draw signature does not provide an explicit weapon velocity vector.

## Implementation order and gates

1. **Asset gate:** restore/create `weapon_glow_radial_spirit_128.png`, verify 128x128 RGBA, alpha falloff, expected internal asset path, archive placement and loader behavior. No glow integration before this gate.
2. **Static glow gate:** add a small number of radial lobes using transformed WFXM points and family-specific weighting. First test dagger, mace, wand, sword and bow. No particle changes in this patch.
3. **Dynamic field gate:** add slow envelope/pulse state and bounded motion. Preserve PointLight lifecycle. No attack burst changes.
4. **Mote gate:** add independent detached motion with delta-time integration and a bounded pool.
5. **Burst gate:** add the separate short-lived attack spark pool. Do not derive exact swing direction from the current API; first verify whether an existing caller can provide it without broad hooks.
6. **Regression gate:** compare normal camera zoom and dark/bright scenes; test male/female WFXM variants, dagger, mace, wand, sword, axe, staff and bows. Confirm no long dotted train, no square fallback, no light leak after unequip/location change, and no effect changes to Fire/Cold/Poison/Shock.

## Non-goals / safeguards

- Do not copy Poison's vertical vapor/droplet physics.
- Do not revive Sacred Flow's orbiting star train as the main effect.
- Do not use the row-major WFXM point array as an ordered contour.
- Do not treat the sprite's native yellow tint as Spirit rendering.
- Do not modify Fire, Cold, Poison or Shock during Spirit work.
- Do not change damage ordinals, resolver classification, mask generation or existing PointLight ownership.
- Do not claim assembly or device validation unless actually performed.

## Current status

- Uploaded v0.5.2 source inspected and ZIP CRC passed.
- v0.5.2 active Spirit path confirmed particle-only; legacy `drawCore()` is not dispatched.
- Existing radial glow helper and PointLight helper confirmed.
- Required radial PNG is missing from the exact uploaded source archive.
- No new Smali patch has been created in this audit.
- No Smali assembly, Apktool build, APK build or device test was performed.


---

## Implementation update: v0.6.0 Light Field prototype (2026-12-11)

The first implementation slice is prepared against the exact uploaded source archive.

### Changes
- Added `WeaponFXSpiritGlow.drawLightField(Batch,FFFF,[I,String)`.
- The helper samples eight indices distributed across transformed WFXM opaque points and draws overlapping radial stamps. It does not connect samples or assume contour ordering.
- Added a procedural 128x128 RGBA radial texture at `assets/weaponfx/weapon_glow_radial_spirit_128.png`, with ivory center, warm-gold falloff and transparent edges.
- Hooked the field into `WeaponFXSpiritRuntime.draw()` before the existing detached-particle renderer.
- Kept the ambient mote and attack-spark pool unchanged.
- Kept `WeaponFXSpiritLightRuntime` and its RayHandler/PointLight lifecycle unchanged.
- Kept the dotted surface core disabled.

### Patch
- `WeaponFX_Spirit_LightField_v0.6.0_patch.zip`
- SHA-256: `7cc6fa578ddb7a375db7d549582e235d34f454d8f25e373c40ae1a1e6a02cf95`
- Contains two changed Smali files, the new PNG asset and a patch README.

### Static validation
- ZIP integrity: PASS.
- Smali method/end-method counts: PASS.
- Duplicate labels: none.
- Branch targets: all resolved.
- Local register references stay within declared `.locals`.
- Texture dimensions/format: 128x128 RGBA.
- Apktool/smali assembler unavailable; assembly, APK build and device validation are NOT claimed.

### Known limitation / next gate
This is a geometry-following multi-stamp prototype, not yet the final family-tuned field. The family string is passed through the API but current stamp count/size are still shared. Next, tune profiles for dagger, mace/maul/hammer, wand/rod, staff, swords, axes and bows, then test in-game before adding further motion layers.


### v0.6.1 register correction (2026-12-11)
Apktool M 2.4.0-261209 reported `Invalid register: v25` in `WeaponFXSpiritRuntime.smali`. Root cause: the new Batch parameter copy used the compact `move-object v10, p0` form, while `.locals 25` maps `p0` to physical register v25. The compact move format cannot encode that source register. Corrected to `move-object/from16 v10, p0`. No runtime behavior changed.

Corrected patch: `WeaponFX_Spirit_LightField_v0.6.1_register_fix_patch.zip`  
SHA-256: `98bb4f1e66df3e42c3975ddd207e9d868331e729ee7c1ba4b4f98134a42b1298`.

Static follow-up: checked all direct `move`, `move-object` and `move-wide` parameter copies in the two patched classes for compact-format sources above v15; no remaining cases found. Apktool assembly has not yet been rerun.


---

## v0.7.0 — depth lighting and soft mask sheath (2026-12-11)

The user review of gameplay capture requested more environmental depth from Spirit PointLight, a larger radius, and a subtle gold underlay following weapon shape without hiding other effects.

### v0.7.0 implementation
- Existing Spirit core PointLight remains centroid-anchored. Baseline radius increased from 56 to 78 world units; radius breathing is now 78 ± 4, still multiplied by `WeaponFXLightingProfile.worldLightScale()`.
- Core light alpha increased from 0.30 to 0.38, also ambient-scaled.
- Added a second broad, low-intensity gold PointLight at the same centroid: radius 112, alpha 0.12, both ambient-scaled. It is independently stored and explicitly removed by `clear()`; `reset()` clears its color state too.
- Updated the visual sheath in `WeaponFXSpiritGlow.drawLightField()`: 16 radial stamps sampled from the transformed opaque WFXM point array, stamp diameter 20% of the larger weapon dimension (clamped 8%-24%), alpha 0.09. This is a soft mask-following underlay, not an opaque silhouette fill.
- Detached motes/attack sparks, PointLight centroid calculation, and other elemental runtimes are unchanged.

### Patch
- `WeaponFX_Spirit_LightField_v0.7.0_depth_and_sheath_patch.zip`
- SHA-256: `6f67d45ce2d023a071c212865d45db70b3d61adbff49a48a77cc177d6dc37912`
- Includes the v0.6.1 SpiritRuntime register fix, updated SpiritGlow, updated SpiritLightRuntime, radial PNG and patch README.

### Static validation
- ZIP CRC: PASS.
- Smali methods/end-methods balanced.
- Duplicate labels: none.
- Branch targets: all resolved.
- Register references within declared method register windows: PASS.
- Non-range invoke register limit checks: PASS.
- PNG: 128x128 RGBA.
- Apktool/smali assembler is not available here. No Smali assembly, APK build or device test is claimed.

### Caution / test request
This patch introduces a second RayHandler PointLight. Validate light overlap, frame performance, scene brightness, unequip/location cleanup, and mixed Spirit+Poison rendering on-device. If the wide light is too strong, reduce its alpha before increasing the core again. The 16-stamp sheath is intentionally faint; verify it does not wash out the weapon sprite or other effects. It follows sampled opaque mask geometry and is not a mathematically extracted contour path yet.


---

## v0.8.0 — Fire-style direct weapon illumination (2026-12-11)

The user-provided gameplay captures showed that Spirit detached sparks are visible, but staves and maces remain visually weak. Source inspection of the current Smali baseline identified the relevant Fire implementation: `WeaponFXFireParticlePoolRuntime.drawSurface()`. This is a separate sprite-level pass from `WeaponFXFireLightRuntime`'s RayHandler PointLight. It draws two radial layers directly from WFXM samples.

### Spirit implementation
- Reworked `WeaponFXSpiritGlow.drawLightField(Batch,FFFF,[I,String)`.
- Uses up to 24 distributed transformed WFXM samples.
- Draws a translucent amber outer radial halo (alpha 0.16) and a smaller ivory-gold inner core (alpha 0.22) per sample.
- Uses the dedicated Spirit radial texture; does not borrow Fire's texture or alter Fire classes.
- Stamp diameter is derived from the transformed mask extent and weapon draw dimensions.
- Restores incoming Batch packed color.
- Keeps v0.7.0 Spirit PointLights and detached sparks unchanged.

### Patch
- `WeaponFX_Spirit_SurfaceIllumination_v0.8.0_patch.zip`
- SHA-256: `d2b9bad3e19a8a40baef49b73e06d4c12809bd3e865bf035c4f3a61f9a85ea7c`
- Includes the two existing Spirit Smali files, Spirit radial PNG, README, and updated SpiritLightRuntime from v0.7.0.

### Static validation
- ZIP CRC: PASS.
- Smali method/end-method counts: PASS.
- Duplicate labels and unresolved branch labels: none.
- Register bounds and non-range invoke register checks: PASS.
- Both Batch.draw calls use the six-word receiver + argument range window matching `draw(TextureRegion;FFFF)V`.
- Apktool/smali assembler is unavailable in this environment. No assembly, APK build, or in-game test is claimed.

### Test focus
First test staff/greatstaff/spiritstaff and mace/hammer/warhammer. Confirm the shaft and striking head receive visible gold illumination while Spirit sparks remain crisp and other elemental layers are not obscured. Tune alpha/diameter only from device captures.


---

## v0.8.1 — Surface illumination geometry fix (2026-12-11)

The latest uploaded decoded source archive was re-inspected after the v0.8.0 gameplay result showed no visible difference. The root cause was found in `WeaponFXSpiritGlow.drawLightField()`: the WFXM array length register was overwritten by a float stamp-size value before sample-count/stride calculation. This corrupted the intended multi-sample pass and could leave the sheath effectively reduced to a single stamp.

### Fix
- Replaced `drawLightField()` with a register-safe implementation that preserves the WFXM array length throughout the draw pass.
- Selects up to 24 samples evenly over the complete array using `sampleIndex = i * length / count`.
- Uses Fire's verified `surfaceDimension()` sizing principle: 65% of the smaller WFXM extent, clamped to 42% of the larger draw dimension.
- Adds family-aware size multipliers based on the actual resolved WFXM template key:
  - staff / greatstaff: x1.5
  - mace / hammer / warhammer / maul: x1.7
  - wand / rod: x1.2
- Keeps the two radial passes and restores Batch packed color.
- No Fire, Poison, Cold, Shock, SpiritRuntime particle pool, or Spirit PointLight files changed.

### Patch
- `WeaponFX_Spirit_SurfaceIllumination_v0.8.1_geometry_fix_patch.zip`
- SHA-256: `d0e2da1719df043a79f3b1601ab9c7fcd3deb2af8c0f286c0e5660098408d39e`
- Contains only `WeaponFXSpiritGlow.smali` and a patch README. The v0.8.0 PNG remains present in the current decoded source archive.

### Static validation
- ZIP CRC: PASS.
- Smali methods/end-method counts: PASS.
- Duplicate labels / unresolved branches: none.
- Register bounds: PASS (locals=22, parameters=7, highest used local v21).
- Narrow invoke register limits: PASS; high-register calls use `/range`.
- Batch.setColor and Batch.draw argument windows match their descriptors.
- Apktool/smali assembler, APK build and device validation were not run.

### Device test focus
Test staff/greatstaff first, then mace/hammer/warhammer/maul, then wand/rod. Confirm the whole shaft receives a visible soft sheath, heavy heads receive broader illumination, and the sheath does not hide detached sparks or other effects.


---

## v0.8.2 — Apktool register encoding fix (2026-12-11)

The v0.8.1 build failed in Apktool M with `Invalid register: v16` in `WeaponFXSpiritGlow.smali`. The offending method used high registers in Dalvik instructions whose formats encode only four-bit register indices (notably float arithmetic/comparisons and the 22t conditional branch form).

v0.8.2 changes only register allocation/encoding inside `drawLightField()`:
- Reuses low locals v7/v8 for sample counter/index.
- Keeps float arithmetic and comparison operands in v0-v15.
- Keeps x/y world coordinates in v10/v11.
- Uses `move/from16` when copying the saved packed Batch color from v18.
- High registers v19/v20 remain only in instructions that support 8-bit registers or invoke-range.

Patch: `WeaponFX_Spirit_SurfaceIllumination_v0.8.2_register_fix_patch.zip`  
SHA-256: `494bea0107481389e38e8ed398ef512a08d92701b5f94a1d5b8204ec71a1c1ca`.

Static checks: ZIP CRC PASS; no high-register operands remain in 4-bit arithmetic/conditional formats in `drawLightField()`; method labels and branch targets resolve. Apktool assembly has not yet been run.


---

## v0.8.2 device-test investigation (2026-12-11)

The newly uploaded `EK ENB 3.0_src.zip` was inspected after the user reported no visible Spirit surface illumination.

Finding: the uploaded decoded source does NOT contain the v0.8.2 patched `WeaponFXSpiritGlow.smali`. Its `drawLightField()` still has `.locals 16` and the older v0.8.0-style implementation. The v0.8.2 patch method has `.locals 22` and the corrected family-aware geometry implementation. The files are not identical.

The Spirit call chain IS present:
- `WeaponFXGenericLayerRenderer.draw()` dispatches to `WeaponFXSpiritRuntime.draw()` under `spiritRequested`.
- `WeaponFXSpiritRuntime.draw()` calls `WeaponFXSpiritGlow.drawLightField()`.
- Spirit radial PNG exists at `assets/weaponfx/weapon_glow_radial_spirit_128.png`.

Therefore the immediate reason the v0.8.2 visual changes are absent is that the uploaded decoded source still contains the older Glow implementation. This investigation does not establish whether the user installed an APK built from that source or whether the current gameplay weapon is recognized as Spirit. Do not claim the device APK's provenance without its build/install evidence.

### Required next test
Apply the v0.8.2 ZIP to the decoded source, confirm the `drawLightField()` method has `.locals 22` and the staff/heavy-head profile constants, rebuild, and test again. If the visual remains absent, inspect runtime logs for the Spirit dispatch and texture loader failure before changing alpha or geometry again.


---

## v0.8.3 — World-coordinate preservation fix (2026-12-11)

The user supplied a newer decoded source archive with v0.8.2 correctly installed (`WeaponFXSpiritGlow.drawLightField()` has `.locals 22`, family coefficients and the corrected 24-sample selection). The visual still did not appear.

A second concrete draw bug was found: the method computed each sample's world-space center in v10/v11, then overwrote those registers with RGBA arguments for `Batch.setColor(FFFF)` before using them as the draw position. Both radial layers therefore received color components instead of weapon coordinates.

v0.8.3 saves the computed world center in v5/v6 (the previous bounds registers are dead after extent calculation) and positions both outer and inner radial stamps from those preserved coordinates. No other visual tuning or runtime/effect logic is changed.

Patch: `WeaponFX_Spirit_SurfaceIllumination_v0.8.3_coordinate_fix_patch.zip`  
SHA-256: `a09ecfee8936ad9957f6af01dff74be2d04fbeffbf068a36417c16ad8e645553`.

Contents: only `WeaponFXSpiritGlow.smali` and a README. ZIP CRC PASS; method has `.locals 22`; register bounds, non-range invoke limits, duplicate labels, branch targets and both saved-center draw positions PASS. Apktool/smali assembler, APK build and device validation were not performed.
