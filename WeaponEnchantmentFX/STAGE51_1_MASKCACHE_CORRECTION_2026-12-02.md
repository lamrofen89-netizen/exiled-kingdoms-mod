# Weapon FX Stage51.1 — MaskCache correction report

Date: 2026-12-02
Branch: weapon-enchantment-fx

## Why this correction exists
A source-level review of the exported Stage51 component found two concrete Smali defects:
1. `pointCache` was declared twice in the same class.
2. `getOpaquePoints(I)[I` reused the pixel count as the first output-array index. A non-empty frame could therefore write beyond the allocated array.

## Changes in Stage51.1
- Removed the duplicate field declaration.
- Added a separate output cursor initialized to zero for the packed coordinate array.
- Marked `load()` synchronized to avoid concurrent first-load races.
- If `Gdx.files` is not initialized yet, `load()` now returns false without setting the permanent failure latch, allowing a later retry.

## Validation
- Packaged validator executed successfully.
- 1,940,400 mask bits compared against `male_mainhand_zweihander.png`: zero mismatches.
- 69 of 99 frames contain opaque pixels.
- ZIP CRC: PASS.
- Archive SHA-256: `fd4e872c3befc7ee4a6aca4cee0833eb31d8ff093603717ed3d3cd9c702b52e7`.

## Important scope boundary
This is a corrected MaskCache component only. It is not a unified weapon FX patch. It does not contain the persistent particle system, per-layer renderer, Character hook integration, or legacy actor-anchor path removal. Smali assembly, DEX conversion, APK build and device rendering were not performed.
