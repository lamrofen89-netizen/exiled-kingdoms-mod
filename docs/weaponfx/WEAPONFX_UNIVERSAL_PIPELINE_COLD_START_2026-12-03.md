# WeaponFX Universal Pipeline — sprite-derived masks and elemental effects

## Goal
Replace the current one-off, manually authored weapon-mask workflow with a repeatable Python pipeline that derives weapon geometry and visual metadata from the game's actual sprite assets. Extend the effect system to cover the remaining elemental damage/enchantment types after auditing the exact current source and assets.

## Accepted starting point
- Current accepted WeaponFX source archive: `EK ENB 3.0_src.zip`
- SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`
- 5,046 ZIP entries; source archive CRC was verified.
- Runtime-confirmed dynamic-light removal fix: `WeaponFXDynamicLight.clearPointLight()` must call `Lc/b;->b()V` (unlink from RayHandler, then dispose), not direct `dispose()`.
- Current accepted visual baseline: spiral particles; Stage 1 glow alpha 0.04, 12x12; Stage 2 broad dual halo rejected; PointLight 8 rays, nominal radius 80 with breathing.
- Current implementation is deliberately narrow: male player, `mainhand_zweihander`; current WFXM is a single manually prepared mask. Do not describe it as universal.
- Release bundle: `WeaponFX_WeaponMountedLight_Release_v1.zip`; README: `README_WeaponFX_WeaponMountedLight_v1.md`.

## Workstream A — representative weapon geometry (first)
Use Python to inspect the actual sprite atlas/assets in the accepted source archive and select representative silhouettes:
1. Straight long sword.
2. Flamberge / wavy blade.
3. Axe.
4. Staff.
5. At least one additional distinct silhouette if the asset set supports it.

For each, identify the exact source asset, atlas region/frame layout, transparency/alpha behavior, scale, and animation frames. Do not infer asset paths or names; verify them from the archive. Produce contact sheets and intermediate previews for review.

## Workstream B — automatic mask generator
Build a Python tool that:
- extracts sprite regions/frames from verified source assets;
- derives alpha/opacity masks without hand-tracing;
- preserves per-frame geometry and alignment;
- computes silhouette centroid and useful geometry metadata;
- exports the existing WFXM-compatible format only after its binary format is verified, or defines a versioned new format with an explicit compatibility plan;
- validates dimensions, frame count, empty frames, point counts, bounds, and deterministic output;
- emits diagnostic PNG previews and a machine-readable report.

Compare generated masks against the existing zweihander mask and the actual rendered weapon. Manual correction may exist as an optional per-asset override, not as the default workflow.

## Workstream C — elemental effect families
Audit the current source, item data, damage-type enums, enchantment identifiers, and existing WeaponFX hooks to establish the exact supported elemental types. Do not invent a list from generic RPG conventions.

For every confirmed type, design a distinct but restrained effect language, including:
- particle shape and motion;
- glow/light color and intensity;
- animation cadence;
- weapon-mask adherence;
- performance limits and cleanup behavior.

At minimum, investigate the game's fire, cold/ice, electrical, poison/acid, and any additional types actually present in source/data. These are investigation targets, not a claim that every type exists.

Create preview renders for all confirmed elements, preferably using the same representative weapon silhouettes so geometry and elemental appearance can be evaluated separately. Avoid simply recoloring identical sparks: each element should have a recognizable motion/shape signature.

## Workstream D — color extraction and profile overrides
For newly added weapons and recolored sprites:
- support AUTO mode deriving a base palette from opaque sprite pixels;
- support explicit per-weapon/per-enchantment OVERRIDE colors;
- do not assume sprite material color equals enchantment color;
- keep geometry mask generation independent from color/profile selection;
- ensure a new sprite can be processed without writing a new Smali class.

Suggested data layout (to be finalized against runtime asset-loading constraints):
```
weaponfx/
  masks/
  profiles/
  previews/
  reports/
  textures/
```
Do not assume JSON or arbitrary external-file loading is already supported by the game. Verify asset access and choose a format compatible with the existing Android runtime.

## Work sequence and acceptance gates
1. Inspect the exact archive and extract a verified weapon/element asset inventory.
2. Generate contact sheets and select the representative silhouettes.
3. Prototype Python alpha-mask extraction and compare output to the current WFXM.
4. Verify WFXM binary format and runtime loading contract.
5. Produce and review masks for the selected weapons.
6. Audit actual elemental IDs and map each to a distinct visual design.
7. Render static/animated previews for all confirmed elements and representative weapons.
8. Implement profile lookup and runtime integration only after the offline pipeline is accepted.
9. Preserve the accepted dynamic-light lifecycle cleanup fix.
10. Package only changed/new files plus README; document hashes, validation, and unperformed tests.

## Required tests
- Straight blade, flamberge, axe, staff.
- Original and newly added weapon sprite.
- Same geometry with a different sprite color.
- AUTO palette vs explicit OVERRIDE palette.
- Every confirmed elemental profile.
- Equip, attack/idle animation, movement, unequip, re-equip, map transition, RayHandler replacement/disposal.
- No orphaned PointLights, disposed meshes retained in RayHandler, stale particles, or regressions to current zweihander effect.

## Constraints
- Python for image/sprite/mask analysis and generation.
- Prefer helper classes and narrow Smali hooks; avoid broad original-code rewrites.
- Verify every Smali descriptor and asset path against the exact current archive.
- Do not claim APK build/device tests unless actually performed.
- Patch archives contain only changed/new files.
- Keep the cold-start document updated with accepted decisions, artifact hashes, and the next concrete action.

## Stage 2 inventory update — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE2_COMPOSITE_INVENTORY_2026-12-03.md`.
- Inspected uploaded `composite.zip` with Python: SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`; 406 ZIP entries; CRC PASS; 402 PNGs.
- Cross-checked Library `items.txt`: 1,179 WEAPON rows and 62 unique weapon sprite IDs. All 62 have male mainhand composite PNGs; 60 have female equivalents. Female composite exceptions: `dualas`, `zweihanderdual`.
- Mainhand composite layout verified as 9x11 frames of 140x140 (1260x1540); runtime diagnostic UVs independently support 1/9 x 1/11 regions. Ranged sheets include 4x5 frames of 140x140.
- Python generated six representative 99-frame alpha-mask atlases: straight longsword, zweihander, axe, staff, hammer and dagger. Raw masks preserve source alpha (threshold >=16); experimental core masks apply provisional detached-dark-shadow rejection. No WFXM export yet.
- Flamberge not found: no literal `flamberge` in item table; `longswordfr` is used by ice weapons and visually has straight geometry. Do not treat it as a wavy blade. No verified wavy-blade asset exists in the current 62 sprite IDs.
- Confirmed DamageType enum remains: Normal, Fire, Cold, Shock, Death, Toxic, Spirit. Item data weaponstats token counts: fire 78, ice 120, shock 102, death 96, toxic 42, spirit 36, poison 24, tesla 12. Tesla is not a separate DamageType enum value. Holy traits must not be equated to Spirit without tracing damage semantics. Poison and toxic weaponstats identifiers remain separate until their parser/assignment path is verified.
- Library search found `items.txt` and FX diagnostic logs but no additional WeaponFX design doc or separate mask collection.
- Local generated review bundle: `WEAPONFX_Stage2_Composite_Inventory.zip` (includes raw/core masks, frame CSVs, contact sheet and report). No APK/device tests performed.

## Stage 3 effects/projectile audit — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE3_EFFECTS_PROJECTILE_AUDIT_2026-12-03.md`.
- Inspected `effects.zip`: SHA-256 `67b681a134abf35a6bb44158bece4617111ce906c700936371b69867a5721df9`; 58 entries; CRC PASS.
- Found 48 RGBA effect strips, each 1680×140, 12 frames of 140×140: 576 indexed frames total. No `.atlas` files in this archive.
- Parsed `rules/map_effects.txt`: 65 rows directly associate named sprites with world/map effects and damage-type abbreviations. Confirmed direct links include fire families, toxic gas, death gas, blizzard, beam/beam_blue, Spirit-tagged `fire_medium_purple`, smoke, gate, glowing_ashes, resist and shield.
- 15 effect strips have no direct sprite-name match in `map_effects.txt`; this does not prove they are unused.
- Five projectile PNG files exist (each 1024×128). `projectiles.pack` has 73 region entries. Its fifth section repeats `projectiles.png` and contains only `arrow5`; direct cropping at the declared coordinates on the base page shows an arrow-like sprite, so the repeated page name is not proven to be an error. `projectiles4.png` is not declared in the pack, and inspected Smali has no direct reference to that filename. Treat it as possibly legacy/unreferenced pending further tracing.
- `weapons.txt` contains 1,217 rows; `offhand_weapons.txt` 136; projectile IDs include `b_magic`, `arrow1`–`arrow5`, `fire1`, `death1`, `w_magic`, `ice1`, `ion`, `ion_single`, `lightning`, `acid1`, `black_magic`, `g_magic`, `r_magic`, `dagger1`.
- `proc_type` values (stun, emp, paralysis, slow) are gameplay proc categories, not element IDs. Weapon rules separately store `damage_type`, `secondary type`, and `proc_type`; do not conflate them.
- Runtime mapping verified in `Damage.smali`: `f` Fire, `s` Shock, `c` Cold, `d` Death, `t` Toxic, `sp`/`p` Spirit; empty/unknown maps to Normal. Enum order is Normal, Fire, Cold, Shock, Death, Toxic, Spirit.
- Runtime proc parser in `WeaponStats.smali` is separate: `stun` → STUN, `slow` → SLOW, `emp` → EMP, strings containing `paralysis` → PARALYZE. The enum has CRUSADER, but this parser does not assign it. Damage UI regions map enum types to `fire`, `cold`, `shock`, `death`, `poison`, `holy`; these UI icons are not necessarily WeaponFX animation assets.
- Projectile path is verified: `Projectile` copies `WeaponStats.sprite`, then calls `Assets.i(String)`; `Assets.i` resolves that name with `projectiles.findRegion(name)`. Projectile sprite IDs in `weapons.txt` are actual runtime atlas region names.
- Stage 3 local bundle: `WEAPONFX_Stage3_Effects_Projectiles_Audit.zip`. Includes frame index, pack region audit, visual-link CSVs, contact sheets and report. No APK build or device test performed.

## Next concrete action
Damage abbreviations and proc parsing are now verified. Next, trace the projectile sprite IDs to their firing/rendering call sites; determine whether `projectiles4.png` is intentionally unused or loaded through an unobserved path; then build per-frame alpha bounds/centroids and test small fire, cold, shock, toxic and Spirit overlays on the six representative weapon masks. Do not infer Death or Spirit mappings from colors or filenames.

## Stage 4 elemental overlay prototypes — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE4_ELEMENTAL_PROTOTYPES_2026-12-03.md`.
- Python/Pillow indexed geometry for all 576 frames: alpha pixel count/sum, alpha-weighted centroid, bbox, and alpha-weighted mean RGB. Local CSV: `effect_frame_geometry.csv`.
- Generated static PCA-aligned aura prototypes for six representative weapon forms (straight longsword, zweihander, axe, staff, hammer, dagger) and six candidates: Fire `fire_medium`, Cold `blizzard`, Shock `1shock`, Toxic `gas_weak`, Death `gas_death`, Spirit `fire_medium_purple`.
- Generated six 12-frame GIF diagnostics over the zweihander pose. These are offline previews only, not production assets or runtime behavior.
- Assessment: Fire, Shock and Spirit are the strongest current weapon-local candidates. Toxic is recognizable but should be sparse wisps, not a filled gas cloud. Cold `blizzard` is too diffuse/large (mean alpha bbox ~135×140; mean 13,813 alpha pixels/frame) and reads as an area effect. Death `gas_death` is very dark (mean alpha-weighted RGB ~45,45,45) and has poor contrast on dark backgrounds.
- PCA placement is heuristic; selected poses use maximum alpha occupancy, not a verified game animation-state label. Source composite shadows remain present. No APK modifications/build/device tests.
- Local review bundle: `WEAPONFX_Stage4_Elemental_Prototypes.zip`, SHA-256 `f517ea184592d51f774ae0c030ec931e4e9ee833cb65d19f02358e604771ab76`.

## Next concrete action
Find a more weapon-local cold candidate and a higher-contrast Death treatment among verified game textures; keep Fire, Shock and Spirit as leading candidates. Then compare PCA aura placement against alpha-modulated particles constrained by the raw weapon masks. Do not start runtime integration until visual candidates are reviewed.


## Stage 5 mask-constrained overlays — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE5_MASK_CONSTRAINED_OVERLAYS_2026-12-03.md`.
- Python extracted six representative weapon frames (longsword, zweihander, axe, staff, hammer, dagger), selecting max alpha occupancy. A provisional filter removes detached near-black pixels (mean RGB <=8) from the mask; do not treat this heuristic as production-ready.
- Tested separate layers: element-color core glaze modulated by source effect alpha and a soft external ring derived from dilated/blurred weapon silhouette.
- Candidate strips retained: Fire `fire_medium`, Cold `blizzard`, Shock `1shock`, Toxic `gas_weak`, Death `gas_death`, Spirit `fire_medium_purple`.
- Finding: core/edge separation better follows weapon geometry than PCA-sized clouds. Fire, Shock and Spirit remain the clearest. Toxic should be sparse. Cold remains unsuitable as a direct source (blizzard is area-scale). Death's grey-violet override is a design experiment, not an existing game particle.
- Staff and axe need component/segment anchors; one bounding box is insufficient. Pose selection remains max alpha occupancy, not a verified idle/equip state.
- Local review bundle: `WEAPONFX_Stage5_MaskConstrained_Overlays.zip`, SHA-256 `06e66ace69fd56cc5a26dea13747887eadbdb2ce55cb8b441a4e9db0678cf9ca`.
- No Smali/APK changes, build or device tests.

## Next concrete action
Build per-component/per-segment geometry profiles for sword, axe, staff and hammer. Search verified assets for smaller Cold and brighter Death primitives; then prototype particles distributed along the weapon centerline, clipped to the silhouette, with an independent edge aura. Do not integrate the current color glazes into runtime.


## Stage 6 geometric segment profiles — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE6_GEOMETRIC_SEGMENT_PROFILES_2026-12-03.md`.
- Python reused the Stage 2 140×140 core masks and defined provisional grip-to-tip axes plus normalized segment masks for six forms: longsword, zweihander, axe, staff, hammer and dagger.
- Segment definitions: longsword grip/blade (0.00–0.20 / 0.20–1.00); zweihander grip/blade (0.00–0.16 / 0.16–1.00); axe shaft/head (0.00–0.78 / 0.78–1.00); staff shaft/head (0.00–0.72 / 0.72–1.00); hammer shaft/head (0.00–0.78 / 0.78–1.00); dagger grip/blade (0.00–0.22 / 0.22–1.00).
- Segment pixels are intersected with the source core mask; no geometry is invented in empty pixels. Profiles include endpoints, axis length, selected frame index and pixel counts.
- Endpoints are manually oriented using visual geometry and PCA-informed axes. Intervals are provisional. One pose per weapon is not enough to claim animation-stable geometry; dagger's core mask is only 24 pixels.
- Local bundle: `WEAPONFX_Stage6_Geometric_Segment_Profiles.zip`; SHA-256 `87785f2536ed31bb729fce2b34dd608ce897c0d54ecd328ca45d1715b0370a04`.
- No Smali/Java changes, APK build or device tests.

## Next concrete action
Trace composite weapon frame selection and draw transforms through the actual game runtime. Verify whether the renderer exposes a stable sprite transform or weapon draw origin. Validate grip/tip and segment masks over multiple animation frames before defining runtime profile serialization or adding hooks.


## Stage 7 runtime draw contract audit — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE7_RUNTIME_DRAW_CONTRACT_2026-12-03.md`.
- Static source trace confirms Player builds `Character.spriteIndex` from the equipment sprite key `composite/{gender}_mainhand_{spriteId}` via `GameAssets.b(String)`.
- `Character.a(Batch)` iterates the GameAssets TextureRegion collection, computes the actual draw rectangle, calls `Batch.draw(region,x,y,w,h)`, then invokes the existing `WeaponFXLayerProbe.inspect(..., spriteIndex, x,y,w,h)` hook.
- The current probe gates on Player/male/`mainhand_zweihander`, verifies the sprite index against the resolved composite asset, and passes the actual per-frame TextureRegion plus exact draw rectangle to the renderer.
- This is a much stronger anchor than character-center estimates: the existing post-draw hook already receives placement, scale and current atlas UV-bearing TextureRegion. A universal solution should generalize this helper, not add a hook per weapon.
- Remaining unknowns: exact UV-to-9×11-frame mapping, flip/mirroring behavior, coordinate orientation/origin, GameAssets index contract, and multi-frame mask-cache format. Current mask cache remains hard-coded to male zweihander.
- Static source audit only; no Smali/DEX/APK changes or device tests.

## Next concrete action
Inspect `GameAssets.b(String)`, atlas/TextureRegion creation and existing `FXGEOM` diagnostics. Prove UV-to-frame mapping and flip behavior, then extend the mask format to store per-frame masks and segment profiles. Keep runtime changes out until this contract is verified.


### Stage 7 addendum — flip behavior verified
- `AnimationSet` passes a signed source width to the TextureRegion constructor when `frameInfo.flipped=true`.
- Bundled LibGDX `TextureRegion.setRegion(IIII)` stores absolute region dimensions but preserves signed U endpoint ordering. Thus horizontal mirroring is represented in UV orientation (`u2 < u`), not destination rectangle width.
- The runtime renderer already supplies the exact TextureRegion; mask mapping must use its U/V endpoints, including reversed U. Exact directional source-cell selection and vertical origin convention still need tracing.


## Stage 8 exact UV-to-mask mapping — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE8_UV_MASK_MAPPING_2026-12-03.md`.
- Reopened the accepted source archive (SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`) and traced `AnimationSet.<init>`, `Assets.j(String)`, `TextureRegion.setRegion(IIII)`, and region getters.
- Confirmed mainhand sheets are 1260×1540 with 140×140 cells (9×11). `TextureRegion.setRegion` encodes source coordinates directly as U/V endpoints divided by texture dimensions.
- Critical correction for flipped regions: `getRegionX()` returns `u*textureWidth`, which is the right edge when source width is negative. Runtime mapper must use `min(u,u2)` for left and preserve flipX from endpoint ordering.
- AnimationSet has multiple frame-building paths. Private `b()` uses a fixed physical source column (x=280..420) with optional negative-width horizontal flip and varying rows; public static `a()` builds horizontal frame sequences from caller-supplied frame dimensions. There is no single hard-coded sequence valid for every actor state.
- Live TextureRegion UVs are the authoritative frame selector. Proposed mapper: recover physical rectangle from min/max UV × texture dimensions, validate 140×140/grid alignment, derive row/column, preserve flip flags, then map local mask to the existing hook's destination rectangle.
- Generated `composite_uv_cell_map.csv` (99 cells) and `animationset_b_path_frame_map.csv` (40 entries for the five SpriteFacing variants of the private b path). Axe grid diagnostic: `weaponfx_stage7_axe_grid.png`.
- No live UV logs or runtime code changes in Stage 8; no DEX/APK build or device tests.

## Next concrete action
Use a temporary low-volume diagnostic in the existing WeaponFX probe to record asset ID, texture dimensions, U/V/U2/V2, recovered pixel rectangle, flip flags and destination rectangle for a few idle/walk/attack frames. Compare to the offline grid, then implement multi-cell mask lookup. Keep logging gated and avoid per-frame log flooding.


## Stage 9 bounded UV diagnostic candidate — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE9_BOUNDED_UV_DIAGNOSTIC_2026-12-03.md`.
- Python modified only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali` in candidate archive `WEAPONFX_Stage8_UV_Diagnostic_Patch_candidate.zip`.
- Existing male-player/zweihander gate remains unchanged. Existing one-time `FXGEOM` line remains. New `FXUV` diagnostics log only when the live U/V/U2/V2 tuple changes, with a hard cap of 12 samples per process.
- Each sample includes spriteIndex, texture dimensions, region dimensions, UV endpoints and destination rectangle. No new class/hook and no rendering/gameplay behavior changes.
- SHA-256: `58a092bf8bac1ddcba5e7b150fdc310bd8fd0f5736229fde44cebf058acb3c55`.
- Static checks: getter descriptors verified against baseline; branch labels checked; ZIP CRC passed.
- IMPORTANT: no Smali assembler/Apktool available in this environment. This candidate has NOT been assembled, built, installed or device-tested. Treat as unverified diagnostic candidate only.
- Test procedure: apply to accepted baseline, build with Apktool M; if build succeeds, capture male zweihander idle/walk/attack until 12 unique samples; send `WeaponEnchantmentFX_log.txt`. If assembly fails, send exact error and line; do not install.

## Next concrete action
Obtain a successful Apktool M assembly of the bounded diagnostic candidate and a short runtime log. Use Python to reconstruct each live source cell/flip from UVs and compare to the 9×11 composite atlas. Only after that data matches should the multi-cell mask cache be implemented.


## Stage 10 live UV reconstruction — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE10_LIVE_UV_RECONSTRUCTION_2026-12-03.md`.
- Parsed user-provided `WeaponEnchantmentFX_log.txt` with Python: 40 lines, 12 FXUV samples.
- All 12 samples: spriteIndex 2, texture 1260×1540, region 140×140. Reconstructed source cells are grid-aligned: sample 1 = row 3/column 0; samples 2–9 = row 4/columns 1–8; samples 10–12 repeat row 4/columns 1–3. Each decoded source rectangle is exactly 140×140.
- No UV flip appears in the 12 FXUV samples; their U/V endpoints ascend and destination rectangles are positive.
- Critical additional evidence in earlier FXGEOM lines: a draw has destination width -140 while U endpoints still ascend. Therefore mirror state cannot be inferred only from UV order. Runtime mapping must preserve both UV orientation and destination rectangle signs. A negative-width sample was not captured by the FXUV logger itself yet.
- Log also reports 108 animated mask-bound particles drawn. It does not label samples as idle/walk/attack, and does not prove full direction/row coverage.
- Python artifact: `weaponfx_stage9_uv_reconstruction.csv` with decoded sample-to-cell mapping.
- No new Smali changes or APK build by assistant. User's candidate is confirmed to have produced live UV samples.
  
## Next concrete action
Extend UV diagnostic dedup key to include destination width/height signs, then capture a negative-width draw and any descending-U sample. Add action/facing state labels if available. Only after both mirror mechanisms are observed should the multi-cell cache and mask mirroring logic be implemented.


### Stage 10 diagnostic follow-up candidate
- Prepared replacement archive `WEAPONFX_Stage10_UV_Diagnostic_DstSign_candidate.zip` (one file: `WeaponFXLayerProbe.smali`), SHA-256 `af09d593a85e8ee73266d33196a966c25821bcf2236e345078756f10739df2de`.
- Retains the 12-sample cap and UV logging, but extends the deduplication key with destination width/height signs. A positive-to-negative draw size transition will now be logged even if UV endpoints remain identical.
- Static checks: baseline archive hash matches this Cold Start; one-file ZIP CRC passes; branch labels resolve; local register range is unchanged.
- Not assembled or device-tested. Apply as a replacement for the previous diagnostic probe file, not as an additional overlay.


## Stage 11 per-cell raw alpha mask atlases — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE11_PER_CELL_ALPHA_MASK_ATLASES_2026-12-03.md`.
- Reopened verified `composite.zip` (SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`).
- Python/Pillow extracted six male mainhand composite alpha atlases: longsword, zweihander, axe, staff, hammer and dagger.
- Each mask atlas is 1260×1540, preserving the source alpha exactly across 99 cells (9×11, 140×140); CSV has 594 cell records. No thresholding or shadow-removal heuristic is applied.
- Lookup key is (asset ID, row, column). Runtime UV orientation and destination rectangle signs remain independent transform properties; do not duplicate masks for mirror variants.
- Local bundle: `WEAPONFX_Stage11_PerCell_Alpha_Mask_Atlases.zip`, SHA-256 `d55d32073e9de0a0dfcd138f47f27560c68d61581f34300195cd6b2014ebbdfc`; ZIP CRC PASS.
- PNG/CSV/JSON research artifacts only; not WFXM or runtime-loadable data. No Smali/Java changes, APK build or device tests.

## Next concrete action
Capture a negative destination-width FXUV sample with Stage 10 candidate. Build an offline Python validator to decode UV row/column and both mirror states, extract the corresponding mask cell, and compare it pixel-for-pixel against the source atlas cell. Only then specify the runtime cache/serialization.


## Stage 12 live UV + raw-mask validation — 2026-12-03
- User confirmed Stage 10 test and supplied a 61-line `WeaponEnchantmentFX_log.txt`.
- Python parsed 24 FXUV records in two groups of 12. All records use spriteIndex 2, texture 1260×1540 and region 140×140. All 24 UV rectangles map to exact 140×140 cells on the 9×11 grid; 19 unique cells sampled.
- A negative destination width was captured directly in FXUV: line 43, second group sample 1, `dst=1083,-150,-140,140`, source cell row 3/column 0. UV endpoints still ascend. No descending U/V was captured.
- Reopened verified source `composite/male_mainhand_zweihander.png` and compared the full alpha channel against Stage 11 `zweihander_alpha_9x11.png`: exact pixel-for-pixel equality. All 24 sampled cell comparisons also pass.
- Mirror contract: keep UV endpoint orientation and destination signs separate. If overlay uses normalized positive destination bounds, apply horizontal mask mirror when destination width is negative. If overlay uses the same signed width as the base draw, do not mirror a second time.
- `FXDIAG STAGE61` reports 108 animated mask-bound particles. Log does not label idle/walk/attack, so no state classification claimed. `Settings.load() returned false` appears despite earlier settings=true gates and successful draw path; recorded but not diagnosed as a fault.
- Added reusable `validate_fxuv_masks.py` and a self-contained validation bundle with CSV, contact sheets, source/mask pair and report.
- Bundle `WEAPONFX_Stage12_Live_UV_Mask_Validation.zip`, SHA-256 `232b316a9db95f6a4bbb6fefd798dc952d0e052b53af6f57b804bbfd37b12ceb`; ZIP CRC PASS.
- No Smali/Java or runtime changes, APK build, or device test by assistant.

## Next concrete action
Implement a small Java/Python-independent runtime data contract for mask lookup only after checking how the existing WeaponFX renderer samples mask pixels. Prefer loading one 1260×1540 alpha atlas per weapon or a packed equivalent, then selecting a 140×140 cell by UV-derived row/column. Keep destination sign handling in the draw transform, not duplicated in mask data. Before writing Smali, inspect the current renderer and mask cache in the accepted source archive and confirm texture/mesh lifecycle and GL upload constraints.


## Stage 13 WFXM semantics and runtime mirror audit — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE13_MASK_SEMANTICS_MIRROR_AUDIT_2026-12-03.md`.
- Audited current `WeaponFXMaskCache`, `WeaponFXLayerRenderer`, `WeaponFXDynamicLight`, and `WeaponFXLayerProbe` in the accepted Smali archive.
- Compared authoritative WFXM (`weaponfx/male_mainhand_zweihander.wfxm`, SHA-256 `abecf39ba89574baca83c50748ab9c2ebbb9b398f7095a763cf501d8e1555ff9`) to Stage 11 raw source alpha. WFXM has 5,979 selected points; source alpha has 9,730 nonzero pixels; every WFXM point lies inside source alpha, selecting 61.45% of it. WFXM is a curated sparse particle/emission mask, not a full silhouette. Do not generate future WFXM by copying all raw alpha pixels.
- Runtime WFXM contract: 12-byte v1 header, 9×11 frames, 140×140 pixels, 2,450 bytes/frame, MSB-first; total 242,562 bytes. Loader path is hard-coded to `weaponfx/male_mainhand_zweihander.wfxm`.
- Current frameIndex derives row/column from min(U,U2), min(V,V2) but discards UV endpoint order. Renderer maps local mask X using signed destination width, so the Stage 12 negative-destination-width sample is compatible when U ascends. A descending-U region with positive destination width would not mirror particle X correctly; DynamicLight centroid mapping has the same missing UV-flip input.
- Stage 7 source audit confirmed AnimationSet can create a horizontally flipped region by negative source width. Stage 12 did not capture descending U/V, so this runtime path remains untested on device.
- Generalized architecture must keep raw alpha, curated emission mask, and runtime UV/destination transform as separate layers. Asset identity and texture dimensions must be part of profile validation.
- Stage 13 bundle: `WEAPONFX_Stage13_Mask_Semantics_Mirror_Audit.zip`, SHA-256 `c9aaca758f6ff20483ce0a01fbfaed8c47f28a391a372bdaa40d8ff9c3c1a610`; CRC PASS.
- No Smali/Java changes, APK build, or device tests.

## Next concrete action
Design the emission-mask generator separately from raw alpha extraction: start with Stage 6 segment profiles, define per-segment selection rules (blade/shaft/head/grip), and compare generated candidate masks to the existing curated zweihander WFXM. Before runtime changes, implement UV flip-aware point mapping in a helper-level prototype and validate all four combinations of UV flip and signed destination width mathematically/offline.


## Stage 14 UV + signed-destination transform validation — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE14_UV_DESTINATION_TRANSFORM_VALIDATION_2026-12-03.md`.
- Reopened the accepted source archive and confirmed the exact renderer equations: `x = dstX + (localX/140)*dstWidth`; `y = dstY + (1-localY/140)*dstHeight`. The renderer preserves signed destination dimensions and inverts local Y.
- Added offline Python validator `validate_uv_destination_transforms.py`. It compares UV flip applied to source-local mask coordinates plus the original signed rectangle against a normalized positive rectangle with the combined orientation applied once.
- Exhaustively tested 16 combinations (flipU, flipV, negative width, negative height) using 7 points each: 112/112 point checks pass; maximum coordinate error is ~`7.1e-15` from floating-point round-off.
- For normalized positive bounds, combined reverse flags are X = `negativeDstWidth XOR flipU`; Y = `negativeDstHeight XOR NOT flipV` (existing renderer inverts local Y).
- Bundle: `WEAPONFX_Stage14_UV_Destination_Transform_Validation.zip`, SHA-256 `68ced23bb3545aabcb215d98de3e11eda0de2d7406f9619e4beea06a5dec36ca`; ZIP CRC PASS.
- Static/offline validation only. No Smali/Java changes, APK build, or device test. Descending-U/V still needs a live capture.

## Next concrete action
Implement a helper-level transform prototype and unit tests for pixel-center handling. Capture a live descending-U sample, then compare helper output with the actual renderer before adding any narrow runtime hook.


## Stage 15 descending-U capture plan — 2026-12-03
- Reopened Stage 8's verified `animationset_b_path_frame_map.csv`. The private `AnimationSet.b()` path creates horizontal flips using negative source width. Nine `flip_x=true` slots are mapped across five `SpriteFacing` values: U frame 4; RU frames 3/7; R frames 2/6; RD frames 1/5; D frames 0/4.
- These are source-map frame indices, not facing labels observed in the live log. They provide deterministic capture targets if the tested male zweihander follows this path.
- Added `docs/weaponfx/WEAPONFX_STAGE15_DESCENDING_U_CAPTURE_PLAN_2026-12-03.md` with a device capture procedure and acceptance criteria.
- Local bundle: `WEAPONFX_Stage15_Descending_U_Capture_Plan.zip`, SHA-256 `f4a8fe5a5c1c421a285b47433fc91d6096de90470074a7ec137b0db63e026903`.
- No Smali changes, APK build, or device tests.

## Next concrete action
Run the Stage 15 capture on device using the already-tested Stage 10 diagnostic candidate. Obtain at least one FXUV record with descending U, preserving destination width sign separately. Then compare actual live particle placement against the validated transform before preparing a minimal runtime helper/hook.


## Stage 16 ranged longbow animation audit — 2026-12-03
- Analyzed the latest user log (SHA-256 `dc7a5ec003b8a2d77fac5fb5b2dc6ecd801dad71e21bd42f9ba25222624e840f`): 24 FXUV records, all still `spriteIndex=2`, texture 1260×1540, region 140×140; all U/V endpoints ascend. Negative destination width occurs, but no descending UV. The diagnostic remains limited to the male zweihander gate and has no facing/action labels.
- Reopened verified `composite.zip` (SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`). Verified `male_naked_ranged.png` and `male_mainhand_longbow_ranged.png` are separate 560×700 RGBA sheets, each 4×5 cells of 140×140, all 20 cells non-empty. This is the ranged actor/body plus bow overlay test pair.
- `male_mainhand_longbow.png` is a distinct 1260×1540 9×11/99-cell sheet; do not mix it with the dedicated ranged 4×5 sheet. Shortbow, greatbow and crossbow ranged overlays also use 560×700 4×5 layouts.
- Projectile is separate: Stage 3 traced `Projectile` sprite resolution through `WeaponStats.sprite` and `projectiles.findRegion(name)`. Bow overlay follows the actor's ranged animation; arrow travels as a separate projectile.
- Existing `Character.a(Batch)` has two probe call sites (normal destination and negative-width draw), but current probe output does not identify the ranged bow overlay. Next diagnostic must resolve its asset identity and dimensions, decode 4×5 cells, record state/facing, and trace projectile draw separately.
- Added `docs/weaponfx/WEAPONFX_STAGE16_RANGED_LONGBOW_AUDIT_2026-12-03.md` and local bundle `WEAPONFX_Stage16_Ranged_Longbow_Audit.zip`, SHA-256 `da666a3ce0f92cecc28860b1bd9b30d11a0259d8f3b4b5661aa663257ae545da`, ZIP CRC PASS.
- Static/Python asset audit only. No Smali/Java changes, APK build, or device test.

## Next concrete action
Prepare a separate bounded diagnostic for `male_mainhand_longbow_ranged` (560×700, 4×5) plus actor body and projectile tracing. Do not reuse the melee 9×11 frame decoder or ask for another zweihander directional run.


## Stage 17 joint melee/ranged/projectile diagnostic — 2026-12-03
- Added `docs/weaponfx/WEAPONFX_STAGE17_JOINT_MELEE_RANGED_DIAGNOSTIC_2026-12-03.md`.
- Reopened the accepted source archive (`EK ENB 3.0_src(20261203-153045).zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`), Stage 10 candidate (SHA-256 `af09d593a85e8ee73266d33196a966c25821bcf2236e345078756f10739df2de`) and Stage 16 longbow audit (SHA-256 `da666a3ce0f92cecc28860b1bd9b30d11a0259d8f3b4b5661aa663257ae545da`).
- Prepared `WeaponFX_Stage17_Joint_Melee_Ranged_Diagnostic_Patch.zip`, SHA-256 `456d827d55d33d9a1ef2328df45e10c96acdd2ce133f47b7e57c066bf0fc05ad`, 10,678 bytes, ZIP CRC PASS.
- Patch replaces Stage 10's `WeaponFXLayerProbe.smali` with its existing destination-sign diagnostic plus a call to a new helper; replaces `Projectile.smali` with one observer call after the native draw; adds `WeaponFXJointDiagnostic.smali`.
- `FXACTOR` records resolve the actual AnimationSet key from Character.spriteIndex and log asset/index, ActorState, Facing, actual texture dimensions, decoded cell, UV flip flags, destination signs, UV and destination rectangle. Covers 1260x1540 / 9x11 melee sheets and 560x700 / 4x5 ranged mainhand/body textures. Cap 128 unique records.
- Verified in `AnimationSet.<init>`: base AnimationSet keys may load a separate `name+"_ranged"` texture. The live texture dimensions are therefore essential; the base key alone does not identify whether the ranged variant is active.
- `FXPROJECTILE` logs actual projectile sprite ID, object identity, position, angle, velocity, texture/region dimensions, UV and projectile type. It samples first draw and subsequent positions after >=8 world units, cap 48 records.
- Static register/label/signature checks passed. No Smali assembler or Apktool is available here, so no assembly, APK build, install or device test is claimed.
- Important: apply Stage 17 as a replacement for the Stage 10 Probe, not as an additional overlay. Apply all three Smali files together to the exact accepted baseline.
 
## Next concrete action
Build with Apktool M, then run one male zweihander direction/attack sweep and one male longbow ranged attack sweep. Confirm `FXACTOR` shows 560x700 / 4x5 for the bow and ranged body, and `FXPROJECTILE` shows the arrow sprite moving. Send the full `WeaponEnchantmentFX_log.txt`; inspect any `flipUV=1` or negative `dstSign` records to close the Stage 10 mirror gap.


## Stage 17.2 shortbow-specific ranged diagnostic — 2026-12-03
- User clarified the ranged test weapon is a shortbow, not a longbow.
- Stage 16 verified `male_mainhand_shortbow_ranged.png` and `male_naked_ranged.png` as separate 560x700 RGBA sheets, each 4x5 cells of 140x140.
- Prepared `WeaponFX_Stage17_2_Shortbow_Diagnostic_Patch.zip`, SHA-256 `3d3e169afe86eb9213f43d12e29a9190401008f5a75d1435ee0a7a1be6629234`, ZIP CRC PASS.
- Patch replaces only `WeaponFXJointDiagnostic.smali`. Keep Stage17.1 `WeaponFXLayerProbe.smali` and `Projectile.smali` hooks. Actor filter targets AnimationSet keys containing `shortbow`; the separate `naked` body is accepted only when the live texture is exactly 560x700. Actor cap is 256. Projectile observer remains unchanged.
- Static register-window check passed (`.locals 8`, scratch v0-v7, parameters p0..p7). No Smali assembler/Apktool was available here; no APK build or device test is claimed.
- Full report: `docs/weaponfx/WEAPONFX_STAGE17_2_SHORTBOW_DIAGNOSTIC_2026-12-03.md`.

## Next concrete action
Apply Stage17.2 over the working Stage17.1 installation by replacing only `WeaponFXJointDiagnostic.smali`. Build with Apktool M, equip the shortbow on the male player, capture idle/ready and attacks in all eight directions through release, then send the full `WeaponEnchantmentFX_log.txt`. Confirm both shortbow overlay and body produce 560x700 actor records before changing the runtime renderer.


## Stage 17.3 joint zweihander + shortbow diagnostic — 2026-12-03
- User explicitly clarified that the zweihander and shortbow must coexist. Do not switch/replace the sword branch with the bow branch. Continue the remaining sword elemental/effect investigation while adding shortbow support.
- Scope correction: only the weapon sprite layer is relevant. Body, clothes, and head are not targets; those sprites are already positioned by the game and must not consume diagnostic samples.
- Prepared `WeaponFX_Stage17_3_Joint_Sword_Shortbow_Diagnostic_Patch.zip`, SHA-256 `00c567ea26d9f469f7c795fbfac0d662a40aa769846b9f95b2d48fa34d1d4265`, ZIP CRC PASS.
- Patch replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXJointDiagnostic.smali`. It observes AnimationSet keys containing `zweihander` and `shortbow`, with independent 256-record counters. Log prefix distinguishes `FXACTOR weapon=zweihander` and `FXACTOR weapon=shortbow`. The previous body-sheet branch is removed. Projectile observer is unchanged.
- Keep Stage17.1 `WeaponFXLayerProbe.smali` and `Projectile.smali` hooks. The probe's legacy zweihander-only render gate remains unchanged; it is not replaced by the shortbow filter. Stage17.3 expands diagnostic observation, not runtime renderer behavior.
- Static Python structural/register-window checks and ZIP CRC passed. No Smali assembler/Apktool available here; no APK build, install, or device test is claimed.
- Full report: `docs/weaponfx/WEAPONFX_STAGE17_3_JOINT_SWORD_SHORTBOW_2026-12-03.md`.

## Next concrete action
Install the Stage17.3 helper over the Stage17.1/17.2 diagnostic installation while retaining the existing probe and projectile hooks. Capture male zweihander for the remaining elemental/effect scenarios, then male shortbow ranged animation, covering all eight directions and representative idle/ready/attack/release states. Send the complete log. Do not alter `WeaponFXLayerRenderer` until both weapon streams have been reviewed.


## Stage 17.4 joint capture budget increased — 2026-12-03
- User confirmed the directional sweep was already performed; the prior 256-record per-weapon cap truncated the capture. Do not ask for another full directional sweep solely to compensate for the old cap.
- Accepted baseline remains `EK ENB 3.0_src(20261203-153045).zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`.
- Prepared `WeaponFX_Stage17_4_Joint_Capture_800_Per_Weapon.zip`, SHA-256 `5d1590fe3476958a3bd977ed9bfa2b816892cb1832156f91a4f00e7eb3b05511`. Replaces only `WeaponFXJointDiagnostic.smali`.
- Independent caps are now 800 records for zweihander and 800 for shortbow (`0x320` each). The projectile observer remains unchanged at 48 records. Body/clothes/head remain excluded.
- Explicitly preserve the working zweihander fire-effect foundation: no changes to `WeaponFXLayerProbe`, `WeaponFXLayerRenderer`, `WeaponFXMaskCache`, `WeaponFXDynamicLight`, `WeaponFXGlow`, `WeaponEnchantmentFXSmaliRuntime`, Character hooks, or projectile hooks. The legacy zweihander render gate remains as-is; shortbow is diagnostic-only at this stage.
- Python diff confirms exactly two limit changes (256 -> 800); helper retains `.locals 8`; ZIP CRC PASS. No Smali assembly, Apktool build, APK launch, install, or device test performed here.

## Next concrete action
Install only the Stage17.4 helper replacement over the existing Stage17.1/17.3 diagnostic setup. Repeat a shorter controlled capture only if needed to ensure both weapons are exercised, then send the full log. Analyze coverage by weapon, UV cell, destination sign, and animation/facing state; keep the proven zweihander fire renderer unchanged while deciding how to generalize the same mask-bound pipeline to shortbow.


## Stage18A shortbow mask candidates — 2026-12-03
- Reopened the accepted baseline and exact runtime classes. `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, spriteIndex, x, y, width, height)` is called from two `Character.smali` draw paths; the existing probe remains male zweihander-only. `WeaponFXMaskCache` is hard-coded to the 9×11 zweihander mask and asset path. The current sword implementation is left untouched.
- Confirmed the projectile draw path separately in `Projectile.a(Batch)`: native projectile draw uses its live TextureRegion and `angle`. The arrow effect must be a separate helper and must be gated by the exact projectile sprite identity.
- Generated `WeaponFX_Stage18A_Shortbow_Mask_Candidates.zip`, SHA-256 `b6dea53c2f40264a6067cc18408421eeff59b9bec63e309fe6999aaa9d105365`.
- Main shortbow atlas: 1260×1540, 9×11, 99 frames; mask `male_mainhand_shortbow.wfxm`, 69 non-empty frames, 3,578 points, SHA-256 `9b7c5f4aa955eca0d2ce0571553c19ddaad6a4c31992baea271b9953a205fd3d`.
- Ranged shortbow atlas: 560×700, 4×5, 20 frames; mask `male_mainhand_shortbow_ranged.wfxm`, 20 non-empty frames, 1,254 points, SHA-256 `b854a8b5aec3e6150078cdc2067c761f23b808f1d7903b81c5b37f2f55c7fda5`.
- Both use 140×140 cells and alpha threshold >=32. WFXM byte layout matches the existing 12-byte v1 header and 2,450-byte frames. ZIP CRC PASS.
- These are raw alpha-derived candidate masks, not tuned emission masks. The current sword mask is curated/sparse; do not assume the same particle density. Stage18A is asset preparation only; it is not wired into runtime and does not make the bow burn.
- Next: add isolated `ShortbowMaskCache` that handles both live texture dimensions and atlas grids, then `ShortbowFireRenderer` and an exact-key probe branch. Preserve all sword classes and behavior. After that, add a separate projectile-fire helper after verifying sprite identity.
- Static Python validation only. No Smali assembly, APK build, install, launch, or device test.
- Full report: `docs/weaponfx/WEAPONFX_STAGE18A_SHORTBOW_MASK_CANDIDATES_2026-12-03.md`.


## Stage18B shortbow fire renderer integration candidate — 2026-12-03
- Reopened the exact accepted baseline (`EK ENB 3.0_src(20261203-153045).zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`).
- Confirmed two existing `Character.smali` call sites invoke `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, index, x, y, width, height)` after both weapon draw variants. No Character hook modification is needed.
- Existing probe matches only the male zweihander asset key and exact GameAssets composite index. Existing mask cache is hard-coded to 9×11/1260×1540.
- Prepared `WeaponFX_Stage18B_Shortbow_Fire_Renderer_Patch.zip`, SHA-256 `9a2590c4e1a64905f7d0f49124b763e5135e9ef760f995cb43f99afe2fc9a3`. Seven files: modified `WeaponFXLayerProbe.smali`; new `ShortbowFireRenderer.smali`, `ShortbowMaskCache.smali`, independent 9×11 main and 4×5 ranged cache classes; and the two WFXM assets.
- Probe adds an exact male `mainhand_shortbow` / `composite/male_mainhand_shortbow` asset-index branch, then dispatches to `ShortbowFireRenderer`. Original zweihander branch remains in place.
- Renderer is an isolated adaptation of the existing mask-bound particle renderer. It reuses `fire_small` animation and existing subtle `WeaponFXGlow`; it deliberately omits the sword's shared `WeaponFXDynamicLight.updateFromMask` call to avoid both renderers competing for the same static PointLight.
- Main WFXM: 1260×1540, 9×11, 99 cells, 3,578 alpha-derived points, 242,562 bytes. Ranged WFXM: 560×700, 4×5, 20 cells, 1,254 points, 49,012 bytes. Both v1 WFXM headers and frame packing verified.
- Python static scan: all branch targets resolve; cache counts and byte sizes match; renderer has no reference to sword cache or DynamicLight update; ZIP CRC PASS.
- This is an integration candidate only. No Smali assembly, Apktool build, install, launch, or device test. Bow fire is not yet confirmed in-game.
- Projectile rendering is separate. `Projectile.smali` exposes the projectile sprite field and angle and draws via the rotated Batch overload. Next Stage18C: exact arrow-sprite gate and separate angle-aligned flame trail. Never apply the trail to arbitrary projectile types.
- Full report: `docs/weaponfx/WEAPONFX_STAGE18B_SHORTBOW_FIRE_RENDERER_2026-12-03.md`.


## Stage18C-Diag — shortbow mask/runtime diagnostics (2026-12-03)

Prepared logging-only patch: `WeaponFX_Stage18C_Shortbow_Mask_Diagnostics_Patch.zip`.

Baseline: `EK ENB 3.0_src.zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`.
Stage18B source patch SHA-256: `9a259362c4e1a64905f7d0f49124b763e5135e9ef760f995cb43f99afe2fc9a3`.
Stage18C-Diag patch SHA-256: `57d8e6f5be33dbeda6b9a3dad7b91c6e5a985696750015b5494551dee64a6e44`.

Replaces only `ShortbowFireRenderer.smali` and adds `ShortbowMaskDiagnostics.smali`. Rendering behavior, masks, sword path, and attack-time fire are unchanged.

New `FXBOW_FRAME` records are emitted only when the observed signature changes, with an 80-transition cap. Each record includes frame index, opaque point count (0 means null/empty result in this call path), live texture dimensions, TextureRegion dimensions, and all four UV endpoints. Destination coordinates are intentionally omitted from the deduplication signature so walking does not consume the log budget with per-tick position changes.

Test sequence: idle, walk in four directions, aim/draw, release shot, repeat facing the opposite direction. Inspect transitions around draw/release and verify both texture sizes (1260x1540 and 560x700) where the game uses them.

Static checks: labels resolve, invoke 35c registers stay within v0-v15, ZIP CRC passes. No Smali assembler/Apktool build, APK install, launch, or device test performed. Stage18C-Diag is a diagnostic patch only, not a rendering fix.


## Atlas/sprite reference consolidated — 2026-12-04
- Added `docs/weaponfx/WEAPONFX_ATLAS_AND_SPRITE_REFERENCE.md` as the single catalog for composite weapon sheets, Eww zweihander geometry, WFXM masks, effect strips, projectile atlas/regions, UV mapping, damage/effect naming, and known gaps.
- The reference distinguishes source-verified facts from generated candidates and runtime-unverified behavior. It records the 62 weapon sprite IDs inventory, 9×11/140px mainhand grid, 4×5 ranged grid, 48 effect strips / 576 frames, 73 projectile pack regions, and the 2026-12-04 GEO-054 Zweihander Eww result.
- Update the atlas/sprite reference whenever new source archives, sprite IDs, frame mappings, masks, or runtime observations are accepted. Keep this Cold Start focused on workflow and current next action.
