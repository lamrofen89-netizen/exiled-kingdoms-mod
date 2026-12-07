# WeaponFX ShockCore integration audit — 2026-12-07

## Scope and baseline

- Smali baseline: `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b` (5,076 entries; ZIP CRC PASS).
- External assets: `weaponfx.zip`, SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e` (57 WFXM masks and two radial PNGs; ZIP CRC PASS).
- WFXP ordered paths candidate SHA-256 `0cc985a3d51a7b2c1c2e86f345478a04ab5552094d7c84b5a11d7500c225a0fa`.
- Skeleton masks candidate SHA-256 `fece250aae8eecb0453f9f228f4328f8678c1f4d665674e49fc2515734fc9d1a`.
- Decoder v1.2 SHA-256 `064e17f5ecfba788bff7880ca112d105e1071854331afd85d10aed1bfa38f09f`.
- Path Resolver v1 SHA-256 `cb91103e0028d1b6b6b39eefd777724aa3efc86392b2598676fed7d93e8ce341`.
- Accepted detached-burst candidate v3.11 SHA-256 `26578f3c21bca61e90faf8f9e62d48f204273d7ca60413418c73e1369109e3aa`.

## Verified geometry pipeline

- WFXM is a 140x140 bit plane, MSB-first, row-major, 2,450 bytes per frame, 12-byte header.
- Mask transform applies X/Y flips before the WFXM point array reaches the renderer.
- Skeleton preprocessing keeps disconnected source components separate and confines output pixels to the one-pixel dilation of the source mask.
- WFXP v1 uses a 13-byte header: magic/version/grid/140x140/uint16 BE frame count/two reserved zero bytes. Each frame has uint16 BE path count; each path has uint8 node count followed by x,y byte pairs.
- Independent Python audit: 57 files, 5,169 frames, 9,573 paths, 57,727 nodes. Coordinate bounds, 8-neighbour adjacency, frame counts, reserved bytes and exact EOF all pass.
- WFXP is ready as ordered geometry input. It does not itself implement branch timing, activation or fade.

## Verified renderer seam

- `WeaponFXGenericLayerRenderer.draw(Batch, TextureRegion, FFFF, String)V` maps the live atlas region through `WeaponFXFrameMapper.map(TextureRegion):I`.
- Packed metadata: low 7 bits frame index; 0x80 X flip; 0x100 Y flip; 0x200 selects ranged 4x5, otherwise main 9x11.
- It constructs the WFXM path (including `_ranged` when needed), canonicalizes it with `WeaponFXTemplateResolver.resolve(String):String`, and obtains transformed points through `WeaponFXMaskTransform.getPoints(String, I, I, I, Z, Z):[I`.
- Existing dispatch calls `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V` followed immediately by `WeaponFXShockArcBurstRuntime.draw(Batch,[I,FFFF,Z)V`.
- Preferred integration seam: replace the v3.10 no-op ShockRuntime implementation while preserving its public signature and leave v3.11 Burst byte-for-byte unchanged. Extra WFXP metadata must be explicitly preserved/passed if needed.
- Valid empty point arrays currently return before Shock dispatch. Add Shock-only fade/update there. A null decode remains a load failure, not an empty frame.

## Component readiness

| Component | State | Decision |
|---|---|---|
| Skeleton masks | Python preprocessing and bounds verified | Retain |
| Ordered Paths WFXP | Independent parser audit PASS | Use as primary geometry |
| Decoder v1.2 | Static Smali candidate; not assembler/build tested | Integrate after static re-audit |
| Path Resolver v1 | Static Smali candidate; not assembler/build tested | Integrate after canonical resolver |
| ItemIdentityBridge | Candidate only; not wired | Defer unless runtime state requires per-instance identity |

## Integration hazards

1. WFXP coordinates are mask-local and not yet transformed by live X/Y flip flags. Apply flips exactly once.
2. Main sheets are 9x11/99 frames; ranged sheets are 4x5/20 frames. The WFXP path must match the canonical WFXM template including `_ranged`.
3. Resolver expects the canonical output of `WeaponFXTemplateResolver.resolve()`, not the raw sprite key.
4. Pixel core must be built from individual pixel primitives. Do not use the rejected `px_arc_segment` / `px_arc_node` art as the core.
5. The supplied cyan radial PNG is suitable only for a soft underlay, not branch geometry. New texture ownership must have a safe lifecycle and restore Batch color/blend state.
6. Preserve Fire, Cold, existing WFXM cache and Shock Burst v3.11.
7. No Smali assembler, DEX/Apktool build, APK installation or device test has been performed.

## Integration implementation plan

- Add a dedicated ShockCore runtime using canonical WFXP path, decoder, frame selection and one-time flip transform.
- Implement stable branch/node activation and fade, plus a small bounded number of deterministic secondary branches.
- Draw true pixel geometry, not atlas lightning sprites.
- Add a Shock-only empty-frame update/fade path; keep null decode distinct.
- Keep existing GenericLayerRenderer public API and Burst v3.11 call unchanged wherever possible.
- Package WFXP assets under the exact internal paths returned by PathResolver.
- Run Python label/register/invoke/descriptor audits before producing a minimal patch ZIP.

## Conclusion

The four preparation components are useful and should not be discarded. The geometry data is independently validated. The missing deliverable is the integrated runtime and its pixel drawing path. This audit is not an integration patch and must not be installed.


## Integration candidate v0.1 implementation checkpoint

Candidate archive: `WeaponFX_ShockCore_Integration_v0_1_candidate.zip`  
SHA-256: `7cf73cfb17e6468e45f977c2e1851641c55cc04306277946480eb5d3e3cb6032`

### Files and runtime flow

- Replaced `WeaponFXGenericLayerRenderer.smali` with a narrow integration change. The existing public draw signature is retained. The renderer preserves the canonical WFXM path and packed frame metadata before later rendering code reuses its local registers.
- New dispatch passes Batch, canonical WFXM path, frame index, row/column layout, X/Y flip flags, destination rectangle and attack state to `WeaponFXShockCoreRuntime.draw(...)`.
- `WeaponFXShockCoreRuntime` resolves the WFXP path through `WeaponFXShockPathResolver`, loads bytes through `WeaponFXShockPathDecoder`, extracts the live frame record and draws each ordered path node using a dedicated 1x1 white PNG tinted cyan/blue.
- X/Y flips are applied once to WFXP coordinates. The renderer's existing WFXM transform remains untouched.
- The legacy `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V` dispatch is removed. `WeaponFXShockArcBurstRuntime` v3.11 remains as a separate subsequent layer and is included in the candidate archive.
- `WeaponFXPixelParticleAssets.dispose()` calls the new runtime's `dispose()`. This reuses the verified game lifecycle call from `ExiledKingdoms.dispose()`; no extra lifecycle hook in the game class is required.
- Decoder cache hits now validate rows, columns and declared frame count before returning cached bytes.

### Static validation

- Python method-local label/register audit: PASS (six Smali files).
- Runtime dispatch descriptor and required LibGDX descriptors checked against the exact baseline: PASS.
- WFXP assets included: 57; each path is under `weaponfx_shockcore_paths/`.
- ZIP CRC: PASS; 65 entries total (six Smali files, 57 WFXP assets, one PNG and README).
- No assembler or Apktool was available. Smali assembly, DEX build, APK installation and device testing were NOT performed.

### Known v0.1 limitations

- This version renders the ordered skeleton paths as connected pixel nodes. It does not yet generate bounded secondary procedural branches.
- The elongated cyan radial underlay is not integrated yet. Existing IceGlow remains unchanged.
- Core rendering is stateless: the `fade(Batch)` entry is currently a no-op and an empty frame draws no core pixels. There is no retained per-instance particle state.
- ItemManager InstanceId is not used; geometry is keyed by canonical sprite template and animation frame.
- The visual result is not yet accepted. This is a build/test candidate, not a release patch.

### Next checkpoint

First obtain a successful user-side Smali/Apktool build. Then test dagger, staff/wand, longbow normal and ranged animation, greatbow normal and ranged animation, and a two-handed weapon at normal gameplay scale. Check flip handling, pixel density, texture disposal and coexistence with v3.11 bursts. Only after this should secondary branch growth and the elongated glow underlay be tuned.
