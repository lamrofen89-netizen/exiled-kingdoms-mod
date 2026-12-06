# WeaponFX Shock branch geometry — cold start (2026-12-06)

## Purpose

Resume the Shock FX work from verified source and observed device behavior. The immediate goal is to replace isolated, mostly static arc sprites with visibly animated, connected lightning branches. Do not restart the broad WeaponFX audit.

## Exact source inspected in this session

- User-supplied archive: `EK ENB 3.0_src.zip`
- SHA-256: `d4419d89df0c371a91384050506a084fce20ecc337c9cd53042475869a60dcfb`
- ZIP entries: 5,073
- `ZipFile.testzip()`: PASS
- Relevant source files present:
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockRuntime.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericMaskCache.smali`
  - `smali/net/fdgames/mod/weaponfx/particles/WeaponFXPixelParticleAssets.smali`
  - `smali/com/badlogic/gdx/graphics/g2d/Batch.smali`
- `WeaponFXShockMotion.smali` is **not** present in this base archive; it is introduced by the v3.7 candidate patch.

This hash is the exact archive inspected for this handoff. Do not substitute older hashes in previous audit documents or claim that this archive is byte-identical to them.

## Verified current source behavior

### ShockRuntime

The base archive's `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V`:

- Receives packed opaque WFXM points and the weapon-frame rectangle.
- Uses a periodic visibility gate (idle period 760 ms, attack period 360 ms, visible window 145 ms).
- Chooses five samples by stepping through the packed point array.
- Draws region index 3 (`px_arc_segment`) at sampled positions using only `Batch.draw(TextureRegion;FFFF)V`.
- Draws region index 4 (`px_arc_node`) at alternating sampled positions.
- Does not connect consecutive samples into a polyline.
- Does not rotate a segment along a branch tangent.
- Does not animate branch vertices as a connected geometry.

The source method declares `.locals 10` with seven incoming parameter words, but accesses v14/v15. In this method those physical registers alias incoming parameter registers p4/p5 (frame width/height). The method also uses a range draw window involving v10..v15. This is a source-level register-layout hazard and must be fixed in any replacement. Do not copy this method as-is.

### Generic mask point order

`WeaponFXGenericMaskCache.getOpaquePoints(String,III)[I` scans:

- Y from 0 through 139;
- for each Y, X from 0 through 139;
- stores each opaque point as `(y << 16) | x`.

Therefore the returned array is row-major pixel order, **not contour order and not a connected path**. Connecting adjacent array elements directly would create arbitrary jumps/diagonals across the weapon. Any branch source selection must first derive a real boundary set/ordered contour from the binary mask.

### Existing dispatch

`WeaponFXGenericLayerRenderer.draw(...)` contains a direct call to:

`WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V`

The Shock dispatch is already present in the inspected archive. Prefer retaining this dispatch and changing the Shock implementation behind it. Do not rewrite the generic renderer unless a verified integration need appears.

### Batch API

The inspected `Batch.smali` declares both:

- `draw(TextureRegion;FFFF)V`
- `draw(TextureRegion;FFFFFFFFF)V`

The nine-float overload is available in this exact archive and is the standard LibGDX rotated/scaled TextureRegion draw contract. Its nine floats represent position, origin, dimensions, scale and rotation. Verify the exact call word window and register bounds in the new class; do not assume that merely finding the descriptor makes a call safe.

### Particle atlas regions

`WeaponFXPixelParticleAssets.smali` registers:

- region 3: `px_arc_segment`, atlas rectangle 127,1, size 72×36;
- region 4: `px_arc_node`, atlas rectangle 201,1, size 24×24.

These are existing assets. No atlas modification is required for the first geometry experiment.

## Candidate history and current disposition

### v3.7.2 StrictRegisterWindow

- Archive: `WeaponFX_Shock_v3_7_2_StrictRegisterWindow_candidate.zip`
- SHA-256: `277f60b83c39e5e9d7800291f0f3f2e94b9c3d06ab45033bc7b4d94e33b84f38`
- Contains `WeaponFXShockRuntime.smali` and README.
- Static register-window rewrite was prepared to avoid v15/v16 usage.
- No Apktool/Smali assembly was performed by the assistant.
- Treat as a candidate, not an independently assembled or release-accepted implementation.

### v3.8 ReducedFlashRate

- Archive: `WeaponFX_Shock_v3_8_ReducedFlashRate_candidate.zip`
- SHA-256: `7b8e9f62ab8ccc0e93a4b7866c890472b84e4e0e7526911ae681c7c2cef49d43`
- Contains ShockMotion, ShockArcBurstRuntime, GenericLayerRenderer, ShockRuntime and README.
- Direct comparison showed its `WeaponFXShockRuntime.smali` is byte-identical to the v3.7.2 file. It did not add connected branch geometry.
- User-reported device result: v3.8 made the visual result worse; the main lightning branches still appeared static while the effect became less expressive. Do not use v3.8 as the new working baseline and do not repeat broad frequency reductions as a substitute for branch geometry.

### v3.7 dynamic motion reference

GitHub document: `docs/weaponfx/WEAPONFX_SHOCK_DYNAMIC_MOTION_V3_7_2026-12-06.md`.

It describes independent oscillation for sampled core points and burst particles, but explicitly states that full polyline/branch geometry was not implemented. Preserve that distinction.

## Required design for the next implementation

Implement a separate helper class, tentatively:

`WeaponFXShockBranchRenderer.smali`

Keep the public call boundary from GenericLayerRenderer narrow. Prefer passing the existing Batch, WFXM point array, weapon frame rectangle and attack flag (or an equivalent verified compact contract).

### Geometry pipeline

1. Derive boundary pixels from the binary mask. A pixel is a boundary candidate when it is opaque and at least one selected neighbour (4- or 8-connected policy, to be documented) is transparent or outside the 140×140 cell.
2. Select a small number of spatially separated emission anchors from the boundary. Do not use arbitrary consecutive entries from the row-major opaque-point array.
3. Build each main branch as an ordered polyline from a fixed/slowly varying anchor through intermediate vertices to a free endpoint.
4. Keep the root attached to the weapon boundary. Animate intermediate vertices independently with smooth time-based functions and stable per-branch/per-vertex phases; do not call random for every frame.
5. Draw each segment using the rotated/scaled `Batch.draw(TextureRegion;FFFFFFFFF)V` overload. Calculate angle from the segment vector and length from its vector magnitude. Preserve the segment aspect ratio/texture proportions and avoid gaps/overlap at joints.
6. Add a limited number of shorter secondary branches attached to intermediate main-branch vertices. Give them independent phase/lifetime so the whole structure does not flash in unison.
7. Keep the core and branch animation clocks separate from burst scheduling. Do not slow all particle motion to solve excessive flash frequency.
8. Preserve existing Cold and Fire implementations. Do not edit Cold motion/runtime or Fire rendering for this task.

### Visual acceptance criteria

- Main branches visibly change their *shape*, not merely their screen position or alpha.
- Roots remain attached to the weapon/mask boundary.
- The eye can follow a branch for a short interval before it morphs.
- Branches remain distinct from the core and from micro-sparks.
- Idle and attack states both show live geometry; attack may increase activity but must not become a continuous strobe.
- No arbitrary straight lines across the weapon caused by row-major point ordering.

## Mandatory Smali and patch validation

Use Python for extraction, editing, diffing and static validation.

Before delivering a patch:

- Recheck this exact base archive SHA-256.
- Verify every class, field, method and invoke descriptor against the archive.
- Calculate physical register count correctly: locals plus parameter words; account for p-register aliases.
- Check every register operand, wide pair, invoke word count, `invoke-*/range` contiguity, branch label and duplicate method.
- Check Batch color/state is not leaked or unintentionally changed.
- ZIP must contain only new/modified files plus README.
- Include base SHA, changed-file list, static validation results and tests not performed in README.
- Do not claim Smali assembly, Apktool build, installation or runtime validation unless actually performed.

## Current status / next action

- Source inspection: complete for the classes and contracts listed above.
- Root cause of static-looking main branches: confirmed at the implementation level; current runtime places isolated sprites at sampled mask points and does not render a connected, time-varying polyline.
- New branch renderer: not yet implemented.
- New patch ZIP: not yet created.
- Apktool assembly/APK build/device test: not performed by the assistant.
- Next action: implement and statically validate boundary extraction + connected branch geometry in the separate helper, then connect it to the existing Shock dispatch with the smallest possible hook. Keep v3.7.2 only as a candidate reference; reject v3.8 as the visual baseline.
