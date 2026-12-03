# WeaponFX Stage 13 — runtime mask semantics and mirror-transform audit (2026-12-03)

## Source files inspected
Accepted source archive: `EK ENB 3.0_src.zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`.
- `WeaponFXMaskCache.smali`
- `WeaponFXLayerRenderer.smali`
- `WeaponFXDynamicLight.smali`
- `WeaponFXLayerProbe.smali`

## WFXM semantics: not a full silhouette
Compared authoritative `weaponfx/male_mainhand_zweihander.wfxm` (SHA-256 `abecf39ba89574baca83c50748ab9c2ebbb9b398f7095a763cf501d8e1555ff9`) with Stage 11's exact raw alpha atlas for `male_mainhand_zweihander`.
- WFXM payload contains 5,979 set bits across 99 cells; 69 cells are non-empty.
- Raw composite alpha contains 9,730 nonzero pixels.
- Every WFXM set bit is inside a nonzero source-alpha pixel: 0 points outside the raw sprite.
- WFXM selects 5,979 / 9,730 = 61.45% of raw opaque pixels.
- Therefore current WFXM is a curated sparse particle/emission-point mask, not a complete sprite silhouette. It must not be replaced by a thresholded copy of Stage 11 alpha masks.
- Stage 11 raw alpha atlases are geometry source material; WFXM remains a distinct effect-emission selection layer.
- Per-frame comparison and contact sheet are included.

## Binary format/runtime contract
`WeaponFXMaskCache` expects:
- 12-byte WFXM v1 header;
- 9 columns × 11 rows = 99 frames;
- each frame 140×140 pixels;
- 2,450 bytes per frame, MSB-first bit order;
- total file size 242,562 bytes.
- Internal path currently hard-coded to `weaponfx/male_mainhand_zweihander.wfxm`.
The existing parser already decodes per-frame points and caches them in `int[][]`.

## Current frame lookup and transform
- `frameIndex(TextureRegion)` verifies region size 140×140, then computes column from `min(U,U2)*9` and row from `min(V,V2)*11`. It returns row-major `row*9+column`.
- It does not preserve U/V endpoint ordering as flip flags.
- `WeaponFXLayerRenderer` maps local mask X using `dstX + (localX/140)*dstWidth`, and Y using `dstY + (1-localY/140)*dstHeight`.
- Signed destination width is therefore carried into particle positions. For the Stage 12 negative-width sample with ascending U, this is the appropriate transform if mask X coordinates correspond to source-cell X.
- However, if TextureRegion U is descending while destination width is positive, current renderer does not reverse local mask X. The same issue affects `WeaponFXDynamicLight.updateFromMask`, which calculates centroid from normalized point coordinates and multiplies by signed destination width but receives no UV flip flags.
- Stage 12 log contains no descending-U/V sample, so this path remains untested on device. Stage 7 source audit confirmed AnimationSet can create a horizontally flipped region using negative source width, so this is a real supported runtime path to account for.
- Generalized cache lookup must also key/validate weapon asset identity and texture dimensions; a row/column alone is not globally unique.

## Architectural recommendation
Keep three layers separate:
1. Raw per-cell source alpha atlas (Stage 11).
2. Per-cell effect/emission mask, derived from raw alpha with explicit segment/profile rules and optional manual overrides.
3. Runtime transform metadata: UV flip flags + signed destination rectangle.

For normalized positive destination rectangles, apply the combined UV/destination orientation once. If drawing with the original signed rectangle, preserve that sign and apply only UV flip to local mask coordinates. Never double-flip.

## Status
Static Smali audit + Python pixel analysis only. No Smali/Java changes, APK build, or device tests by the assistant.
