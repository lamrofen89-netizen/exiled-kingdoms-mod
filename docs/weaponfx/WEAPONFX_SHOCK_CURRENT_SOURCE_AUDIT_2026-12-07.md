# WeaponFX current Smali source audit — 2026-12-07

## Exact uploaded source

- User-provided archive: `EK ENB 3.0_src.zip`
- SHA-256: `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`
- ZIP entries: 5,076
- ZIP CRC: PASS (`ZipFile.testzip() == None`)
- Smali roots: `smali/` and `smali_classes2/`
- This is the newest inspected source for the WeaponFX Shock continuation. It supersedes the older Shock baseline hash `d4419d89...` for all future edits. Do not mix files from the older archive into a patch against this source without a deliberate diff.

## Verified current Shock implementation

### ShockRuntime

Path: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockRuntime.smali`

- SHA-256: `28d9663407dde3d1f90fc40a5df212871c0d5863894e82014e7e0e67eddd8b11`
- Public entry remains `draw(Batch,[I,FFFF,Z)V`.
- It calls `WeaponFXShockBranchRenderer.getBoundaryPoints([I)[I` and uses the returned boundary subset as its point source.
- It still uses a shared periodic visibility gate: idle period 760 ms, attack period 360 ms, visible window 145 ms.
- It samples the filtered point array with a stride and draws region 3 (`px_arc_segment`) at each selected point; alternating samples also draw region 4 (`px_arc_node`).
- It does not construct ordered polylines, connect segment endpoints, or animate a growing/branching lightning network.
- The method declares `.locals 10`; the source preserves incoming arguments into locals before repurposing parameter aliases. Any edit must recalculate physical register aliases and validate the actual invoke word window rather than relying on the old warning alone.

### Boundary helper already present

Path: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockBranchRenderer.smali`

- SHA-256: `875fb314111fcb9e26b0c8de5fc1616d12254fbe2e3685004fe81088c770c4b6`
- It currently contains only `getBoundaryPoints([I)[I`; it is not yet a branch geometry renderer.
- It assumes sorted row-major packed points `(y << 16) | x`, allocates a separate output array, and tests four-neighbour membership with `java.util.Arrays.binarySearch([II)I`.
- It does not mutate the source point array.
- Grid edge test uses coordinate 0 and 139 (`0x8b`).
- Important edge case to review before extending: arithmetic neighbour probes on packed coordinates should be guarded against row wrap/coordinate overflow; current code relies on binary-search absence and checks the outer grid edge first.

### Attack burst runtime

Path: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockArcBurstRuntime.smali`

- SHA-256: `65b3b10aa740ef9b1cb4c178424258fefd93ae6fcfbf6c5b14c6fb070028c174`
- Generic renderer already calls this runtime after `WeaponFXShockRuntime.draw`.
- It schedules bursts with independent next-event timing, samples a contour via `WeaponFXColdContour.sample([I)[F` (fallback: an opaque point), and emits 3–8 short-lived particles using atlas region 2.
- It uses `System.nanoTime()`, random scheduling/velocity, and a short burst lifetime. It is an attack/burst particle path, not a connected idle lightning network.
- The current implementation is a useful reference for the attack pixel-particle layer, but inspect atlas region 2 appearance and current call conditions before changing it.

### Motion helper

Path: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockMotion.smali`

- SHA-256: `2d04326175890f0d8448b14b6b0731e3ee992bb7b5d16be2f4b00c3f7ecd38af`
- Provides per-point sinusoidal offset with phase separation and `WeaponFXMotionProfile.scale("shock_core", index)`.
- It is currently used by the burst particle runtime for lateral wobble; it does not create branch topology or progressive node activation.

### Dispatch

Path: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`

- SHA-256: `1953b30a3d1d30d582db440571d84fb83108123bc3759048ab3ac8dfdc7799d1`
- Contains both calls: `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V` and `WeaponFXShockArcBurstRuntime.draw(Batch,[I,FFFF,Z)V`.
- No direct call to `WeaponFXShockBranchRenderer`; it is reached from ShockRuntime.
- Keep this dispatch intact unless a specific integration change is proven necessary.

## Fire and Cold references in this exact archive

### Fire

Path: `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali`

- SHA-256: `05e29d3b9419b43d3ceb14e92af9ec2235b1ee839b41c71c30d5887c5f395115`
- The class is in `smali_classes2`, not `smali`. Preserve the correct dex root if it is ever referenced or modified.
- Existing procedural Fire implementation is the visual/architectural reference for a dense pixel-cloud effect. Do not change Fire as part of Shock work.

### Cold

Path: `smali/net/fdgames/mod/weaponfx/particles/WeaponFXColdParticleRuntime.smali`

- SHA-256: `dde35383227e8286b42e79169280865aeae59abc0ac320c7f2780253534726ba`
- Uses static per-particle arrays for active state, x/y, vx/vy, age, lifetime and size.
- Capacity is 108 particles (`0x6c`).
- Updates active particle positions using elapsed time, expires particles individually, and spawns one new particle per frame from the opaque weapon mask.
- Draw loop computes per-particle alpha from age/lifetime and selects a small atlas region. It saves and restores Batch packed color.
- This is a useful model for independently timed Shock pixels, while Shock needs its own palette, lifecycle and branching topology. Do not modify Cold.

## User-reported visual behavior (2026-12-07)

- User supplied four gameplay screenshots showing visible cyan/blue electric fragments along the weapon.
- User reports that the lightning appears all at once across all weapon points and disappears synchronously.
- The screenshots support that the current effect is visible and weapon-associated; they do not prove frame-by-frame timing or exact point transforms.
- Do not diagnose this as a missing effect. The immediate issue is synchronized activation/deactivation and lack of visible progressive propagation.

## Agreed design direction for the next Shock iteration

Preserve the established visual language of the existing elements:

1. **Idle: progressive pixel network.** Use small cyan/blue and white pixels. Seed a few roots on the weapon boundary, activate nodes sequentially with per-node delays, and let child branches start only after their parent node is active. Each node/branch has an independent lifetime/fade. Keep roots anchored to the weapon mask.
2. **Attack: short pixel burst.** Use small blue/cyan/white particles with independent trajectories and lifetimes. Attack duration is very short, so do not require a long branch-growth animation to complete during the hit. Reuse/adjust the existing ShockArcBurst path only after verifying its atlas region and runtime call conditions.
3. **No global synchronized gate for every pixel.** Replace the single shared on/off pulse for the idle network with per-branch/per-node timing. Avoid randomizing topology or positions every frame; use stable state and bounded changes.
4. **No full branch sprites required initially.** Try alternating illuminated pixels/nodes to form short connected chains and secondary branches. This is closer to the proven Fire pixel cloud and Cold tiny-particle style than introducing a large smooth lightning texture.
5. Keep Fire, Cold, masks, and generic dispatch unchanged unless the implementation proves a minimal hook is needed.

## Validation and status

- Python archive inspection: PASS (5,076 entries, ZIP CRC pass, source SHA recorded).
- Exact source paths, file hashes, public Shock signature and GenericLayerRenderer callsites verified.
- No Smali files were modified in this audit.
- No patch ZIP was created in this audit.
- No Smali assembly, Apktool build, APK installation, or device test was performed by the assistant.
- Next: implement the idle network state in a new helper or extend the existing ShockBranchRenderer with a narrow state API; use Python for Smali edits, register/invoke/label audit and patch ZIP validation. Keep the attack particle path separately tunable.


## Shock idle pixel stagger v1 candidate — 2026-12-07

Candidate ZIP: `WeaponFX_Shock_IdlePixelStagger_v1_candidate.zip`  
SHA-256: `120332069b9e0425e0fd076c2ab4512f0f75541dc022c8bda107216a272c0384`

- Replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockRuntime.smali`.
- Idle path samples up to 72 points from the existing 4-neighbour boundary and uses atlas region 2 (`px_frost_pixel`, 24×24), tinted cyan/blue with occasional white glints.
- Pixel activation is staggered by a deterministic phase derived from each mask coordinate and a 48 ms advancing clock. This removes the old single global idle visibility gate from this renderer.
- Each active pixel fades over its own phase window. Batch packed color is saved/restored.
- Attack flag causes this idle renderer to return immediately; the already-existing `WeaponFXShockArcBurstRuntime` call remains immediately after it in `WeaponFXGenericLayerRenderer`, preserving the separate short attack-particle path.
- This is a timing/appearance experiment, **not** the completed branch-growth implementation. It does not yet create explicit parent-child branches or a connected electrical propagation front.
- Python static checks: base SHA rechecked; ZIP CRC PASS; exact helper/atlas/Batch method signatures verified; local-register bounds PASS (`.locals 21`, highest local v20); branch-label audit PASS; draw invoke uses contiguous six-word window `v10..v15`; patch ZIP contains only the replacement Smali and README.
- No Smali assembler, Apktool build, APK install, or device test was performed. Candidate requires user-side assembly and visual review.
- Fire, Cold, GenericLayerRenderer, masks, and ShockArcBurstRuntime are unchanged.


## Shock v3.10 legacy synchronous layer disable — 2026-12-07

Candidate ZIP: `WeaponFX_Shock_v3_10_DisableLegacySynchronousLayer_candidate.zip`  
SHA-256: `925e9e4e0d27e9ef81d8b4a0974f240ab856a31184a686c805a8263e1db5e207`

- Exact source rechecked: `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`.
- Root cause: `WeaponFXGenericLayerRenderer.smali` dispatches both `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V` and `WeaponFXShockArcBurstRuntime.draw(Batch,[I,FFFF,Z)V` consecutively. The first is the legacy synchronized contour flash (shared 760/360 ms gate); the second is the independent short-burst micro-arc path.
- A repository-wide Python scan found exactly these two call sites and no other direct calls to either draw method.
- v3.9 candidate only narrowed the legacy runtime's input to boundary points; it retained the global visibility gate and therefore did not remove the synchronous flash.
- v3.10 replaces only `WeaponFXShockRuntime.smali`; its public draw method is now a no-op. GenericLayerRenderer and ShockArcBurstRuntime remain unchanged, so the small independent micro-arcs should remain active.
- Patch ZIP contains only the replacement ShockRuntime and README. ZIP CRC PASS; exact source method signature and dispatch verified.
- Expected user-side result: old full-contour synchronous flashes disappear while independent small Shock bursts remain.
- No Smali assembler, DEX/Apktool build, APK installation, or device test was performed. Candidate requires user-side build and visual confirmation.


## Shock v3.11 denser and longer micro-arcs — 2026-12-07

Candidate ZIP: `WeaponFX_Shock_v3_11_DenseLongerMicroArcs_candidate.zip`  
SHA-256: `26578f3c21bca61e90faf8f9e62d48f204273d7ca60413418c73e1369109e3aa`

- Based on exact source archive SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`.
- Dependency: apply v3.10 first. v3.10 disables the legacy synchronized `WeaponFXShockRuntime`; v3.11 modifies only `WeaponFXShockArcBurstRuntime.smali` and does not re-enable the old layer.
- Tuning: particle arrays 8 -> 12; idle interval 0.42–0.68 s -> 0.22–0.38 s; burst count 3–5 -> 7–11; lifetime 0.24 s -> 0.32 s; outward speed multiplier 22 -> 26; sprite size approx. 1.8% -> 2.75% of weapon frame.
- Existing contour anchor sampling, independent particle trajectories, wobble, color save/restore, and attack scheduling are retained. Fire, Cold, masks and GenericLayerRenderer are unchanged.
- Python checks: all six targeted substitutions matched once; array capacity 12 >= max burst count 11; method local register bounds PASS (`.locals 16`, highest local v15); branch-label audit PASS; ZIP CRC PASS; patch contains only the changed runtime and README.
- No Smali assembler, DEX/Apktool build, APK installation, or device test was performed. Candidate requires visual confirmation; density/size may need tuning after normal-scale review.


## Shock persistent weapon-core and gradient underlay design — 2026-12-07

### User visual requirement (video 787468.mp4)

- The user accepts the detached micro-arcs from v3.11 and wants a persistent electrical foundation directly on the weapon.
- Main weapon layer: saturated cyan/blue lightning, visibly branching and running along the weapon silhouette rather than isolated short marks. It must remain visible between detached particle bursts.
- Underlay: a soft blue/cyan gradient glow beneath the branches, following the weapon's long axis and fading toward its edges. It must not wash out the weapon sprite or become a single central blob.
- Detached micro-arcs from `WeaponFXShockArcBurstRuntime` remain a separate preserved layer.

### Exact source findings

- `WeaponFXGenericLayerRenderer.smali` already dispatches `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V` immediately before `WeaponFXShockArcBurstRuntime.draw(Batch,[I,FFFF,Z)V`. This is the preferred integration seam; no GenericLayerRenderer hook is needed for the core renderer.
- `WeaponFXShockRuntime.smali` in the uploaded baseline is the old synchronized five-sample implementation. v3.10 replaces this file with a no-op, so the new core renderer must replace that no-op rather than re-enable the old code.
- `WeaponFXPixelParticleAssets` provides region 3 `px_arc_segment` (72x36) and region 4 `px_arc_node` (24x24). These are the existing Shock-specific geometry primitives; region 2 is the 24x24 frost pixel used by the detached micro-arcs.
- `WeaponFXIceGlow.smali` loads `weaponfx/weapon_glow_radial_ice_128.png` with Linear filtering and currently draws one additive radial sprite at the centroid of the mask. Its current `drawFromMask(Batch,FFFF,[I)V` is insufficient for an elongated weapon-following underlay because it produces only one central glow.
- The radial PNG is not present inside the inspected Smali source ZIP; it is an external game/mod asset expected at the path above. Do not claim the glow can render in a package unless that asset is confirmed present in the installed asset set.
- `Batch.smali` confirms the rotated/scaled TextureRegion overload `draw(TextureRegion;FFFFFFFFF)V` is available. It can be used for oriented arc-segment geometry after verifying the exact nine-float argument order against the Batch/SpriteBatch implementation.
- `WeaponFXShockBranchRenderer.getBoundaryPoints([I)[I` only extracts 4-neighbour boundary points in row-major order. It does not provide ordered contour traversal or branch topology. Its returned order must not be mistaken for a connected path.

### Implementation direction

1. Replace the v3.10 no-op `WeaponFXShockRuntime.draw` with a persistent core renderer. Keep its public signature and existing GenericLayerRenderer callsite.
2. Build stable branch paths from weapon-mask geometry. Use deterministic anchors and fixed topology across frames; animate per-branch/node activation and fade independently. Do not connect adjacent row-major mask entries as if they were contour neighbours.
3. Draw saturated cyan/blue main branches and shorter secondary forks using the Shock atlas regions. Add sparse white-hot nodes/glints for contrast. The core must remain visible when no burst particles are active.
4. Extend or add a dedicated glow renderer to draw several overlapping radial-gradient stamps along the weapon's major axis, using the existing IceGlow asset only after confirming that the external PNG is installed. Preserve Batch blend/color state around additive draws.
5. Keep `WeaponFXShockArcBurstRuntime` from v3.11 unchanged. Preserve Fire, Cold, masks and unrelated render paths.

### Current status / do not overstate

- Source and dispatch were inspected; the design and integration seam are confirmed.
- No new branching-core or elongated-underlay Smali patch has been created in this checkpoint.
- No confirmation yet that `weapon_glow_radial_ice_128.png` is present in the user's installed asset package.
- No Smali assembly, Apktool/DEX build, APK installation, or device test was performed.
- Next: verify the radial PNG's exact package location and inspect the rotated Batch draw argument order; then implement the branch core and elongated glow as isolated helper/runtime changes with Python register/label/invoke audits. Preserve the v3.11 burst runtime.


### Follow-up verification: gradient asset and rotated SpriteBatch draw (2026-12-07)

- Re-opened the exact uploaded source archive; SHA-256 remains `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`.
- Confirmed `Batch.draw(TextureRegion;FFFFFFFFF)V` is implemented by `SpriteBatch.draw` with parameters in this order: `x, y, originX, originY, width, height, scaleX, scaleY, rotationDegrees`. The implementation rotates the quad around the supplied origin. This is now a source-verified option for drawing branch segments as rotated quads.
- Confirmed the source archive contains no PNG/JPG/atlas assets at all, including no `weaponfx/weapon_glow_radial_ice_128.png`. Therefore the old IceGlow texture path is not evidence that the texture is actually packaged in the user's APK.
- Created a standalone 128x128 RGBA cyan radial-gradient prototype asset: `weaponfx_shock_glow_radial_128.png`, SHA-256 `79a12b2e24f376823b0ded3a1d4b4a1631725f9f731b2dd71239689fa8452463`. This is a new candidate asset only; it is not yet wired to a runtime renderer and must be packaged under the game's internal asset root as `weaponfx/shock_glow_radial_128.png`.
- Runtime implementation is still pending. Do not treat this image alone as an integrated underlay. Next code step is a separate Shock core renderer that derives stable weapon-axis branches from mask points and draws rotated atlas segments, plus a glow helper that stamps the new radial texture along the weapon's major axis. Preserve v3.11 burst runtime.
- No Smali assembly, Apktool/DEX build, APK installation, or device test was performed.


## Follow-up source inspection: contour sampler is random single-point probe — 2026-12-07

- Reopened the exact baseline archive `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b` (5,076 entries; CRC PASS).
- Inspected `WeaponFXColdContour.sample([I)[F` because ShockArcBurstRuntime uses it. It builds a 140×140 occupancy bitmap, then starts at a random point index and scans until it finds one boundary point. It returns exactly four floats: normalized x, normalized y, and an axis-aligned boundary normal. It does **not** return an ordered contour, a contour list, or stable branch paths. It is suitable for choosing one burst origin, not for constructing persistent branching lightning.
- Confirmed `WeaponFXIceGlow.drawFromMask(Batch,FFFF,[I)V` loads `weaponfx/weapon_glow_radial_ice_128.png` lazily via `new Texture(String)`, applies Linear filtering, and draws one 32×32-unit radial stamp at the opaque-point centroid. It snapshots/restores Batch color and separate blend functions. The referenced PNG is not included in this Smali source archive; user has confirmed it does not yet exist and expects it to be shipped with the patch.
- Confirmed there are no call sites to `WeaponFXIceGlow.dispose()V` in the inspected archive. Any new texture-owning helper must either add a verified disposal hook or reuse a lifecycle-managed texture owner; do not introduce a permanent unmanaged GL texture.
- Corrected implementation constraint: do not use `WeaponFXColdContour.sample` as a branch-path generator. Build a deterministic ordered path from the occupancy mask (or a stable skeleton/medial-axis representation) in a separate helper. Use the same path for gradient placement and core branches so both layers align.
- No Smali or asset patch was created in this inspection. No assembly, APK build/install or device test was performed.


## Geometry implementation prerequisites — 2026-12-07 follow-up

- Re-inspected the exact uploaded `EK ENB 3.0_src.zip`: it contains zero `.wfxm` entries. WFXM masks are runtime external resources loaded by `WeaponFXGenericMaskCache` through `Gdx.files.internal(path)`; the Smali archive alone cannot provide representative weapon silhouettes for validating branch placement or glow coverage.
- Confirmed the exact `SpriteBatch.draw(TextureRegion;FFFFFFFFF)V` argument order from the implementation: `x, y, originX, originY, width, height, scaleX, scaleY, rotation`. The draw implementation uses origin-relative corners and applies rotation in degrees through LibGDX math helpers.
- The overload has 9 float arguments after the TextureRegion (10 total method parameters including receiver); Smali invoke must provide the correct contiguous register window and must not confuse it with the 10-float-plus-flip overload.
- Implementation implication: core branches can be drawn as rotated segment sprites with explicit segment length and thickness. However, the path generator must be validated against actual WFXM masks, especially longbows/staves/daggers and ranged frames. The source ZIP contains no WFXM examples, so do not claim representative mask validation until the user supplies the current composite/mask archive or selected WFXM samples.
- No code patch or assembly was produced in this follow-up. Existing v3.11 burst runtime remains the accepted detached-particle reference; Fire and Cold remain out of scope.


## External WeaponFX asset archive received — 2026-12-07

- User supplied `weaponfx.zip`; SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e`; 60 ZIP entries; CRC PASS.
- Contents: 57 `.wfxm` masks plus two 128×128 RGBA PNG textures:
  - `weaponfx/weapon_glow_radial_128.png` (3,505 bytes; orange/warm radial glow; center pixel RGBA 255,105,28,150).
  - `weaponfx/weapon_glow_radial_ice_128.png` (8,858 bytes; cyan/ice radial glow; center pixel RGBA 148,234,255,150).
- This resolves the prior missing-mask prerequisite: representative WFXM masks are now available outside the Smali archive. The supplied archive also contains the existing ice radial glow asset, correcting the earlier assumption that no glow PNG was available in the user's separate asset package. The new custom gradient PNG is therefore not necessarily needed; first reuse/test the supplied ice texture.
- Representative files include male/female dagger, staff, wand, longbow + ranged, greatbow + ranged, zweihander, shortsword, and many other mainhand/offhand families. Longbow/ranged masks use distinct WFXM dimensions in the header (normal 9×11; ranged 4×5).
- Next: parse and validate the WFXM payloads with the known generator format, derive stable weapon-local skeleton paths for dagger/staff/longbow/ranged examples, and test elongated multi-stamp use of the supplied ice glow texture. Keep v3.11 burst runtime unchanged.


## WFXM archive binary inspection — 2026-12-07

- Reopened the user-supplied `weaponfx.zip` in Python; SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e`; 60 entries; ZIP CRC PASS.
- Parsed WFXM header structure from exact lengths: magic `WFXM`, version byte, frame-row byte, frame-column byte, 16-bit little-endian frame width (140), one-byte frame height (140), and a 16-bit big-endian frame payload length (2450 bytes). Header size is 12 bytes. Each frame payload is exactly 140×140/8 = 2,450 bytes; total file size validates as 12 + rows×columns×2450. Standard sheets are 9×11 (99 frames, 242,562 bytes); ranged sheets are 4×5 (20 frames, 49,012 bytes).
- Bitplane is one bit per 140×140 cell. Initial Python preview with both bit orders produced extremely sparse points rather than a filled opaque silhouette. This is consistent with a point/emission mask rather than a full sprite silhouette, but bit-order/coordinate orientation and semantics must still be cross-checked against the WFXM reader implementation before using it as a connected skeleton source.
- Sampled dagger/staff/longbow/ranged sheets and generated montage previews for inspection. Do not treat WFXM as a solid silhouette or infer connectivity solely from these sparse points until the reader's bit extraction and coordinate mapping are verified.
- Important next step: inspect `WeaponFXGenericMaskCache` WFXM decoder and the generator's encoder to confirm bit order, row orientation, frame indexing, and whether points represent emission locations or opaque coverage. Then build paths from the verified point semantics.


## WFXM decoder semantics confirmed from Smali — 2026-12-07

- Exact decoder inspected: `WeaponFXGenericMaskCache.getOpaquePoints(String, frame, rows, columns)[I`.
- It reads the 2,450-byte frame payload MSB-first: for linear pixel index `i=y*140+x`, bit index is `7-(i&7)` in byte `i>>3`. X advances fastest; rows advance from y=0 to 139. Set bits are packed as `(y << 16) | x`.
- This confirms the Python decoder's correct bit order and coordinate orientation. The previous uncertainty about MSB/LSB ordering is resolved.
- The Smali comments call the returned points “opaque pixels”; do not relabel them as emission points without generator evidence. The archive's sample masks are sparse point sets, but this alone does not establish their intended semantic beyond the decoder's opaque-point contract.
- Eight-neighbour connectivity measurements on representative frame 0 samples: male dagger 6 points / 1 component; male staff 15 / 1 component; male longbow 33 / 3 components (18,14,1); male ranged longbow 53 / 2 components (29,24). This confirms that some weapon masks contain multiple disconnected clusters. A branch renderer must preserve disconnected components and must not blindly bridge distant clusters.
- Geometry recommendation: build a per-frame graph over decoded points using local neighbour links (8-neighbour or tightly bounded radius), retain separate components, then derive deterministic branch paths within each component. For visual continuity across frames, anchor branch ordering to stable weapon-local coordinates rather than random point indices. Any deliberate bridge between components must be an explicit visual rule, not an accidental nearest-neighbour connection.
- The mask transform applies optional horizontal and vertical flips by `x=139-x` and `y=139-y`; this happens before the renderer receives points. Branch geometry should consume the already-transformed point array and must not apply flips again.
