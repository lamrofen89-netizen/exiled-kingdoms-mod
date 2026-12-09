# WeaponFX FrameMapper atlas-coordinate audit and candidate v0.1 — 2026-12-09

## Finding

The current `WeaponFXFrameMapper.map(TextureRegion)` derives the atlas cell using normalized UV minima:
- column = round(min(U,U2) * columns)
- row = round(min(V,V2) * rows)

It then packs `row * columns + column` and separately records UV flip flags.

The supplied Eww reference implementation does not derive the cell from normalized UVs. In `WeaponFX_by_Eww/HOW_IT_WORKS.md`, the documented frame address is `region.getRegionX() / 140` and `region.getRegionY() / 140`. The reference Java source `WeaponFX_by_Eww/code/WeaponFx.java` uses integer region coordinates to look up its per-frame cell.

This is a concrete implementation mismatch. It is a stronger lead for the common mace-family misalignment than creating a dedicated `macerd` mask. It has not yet been proven as the sole runtime cause because the exact UV/region-coordinate convention must be confirmed on-device.

## Current source

- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `fb4eb78c3f1a0e67d7c9469a5ab728de826ceb43f11d96e59af2dada73d15c1f`
- ZIP entries: 5,085; CRC passed.
- Relevant files:
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFrameMapper.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXMaskTransform.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericMaskCache.smali`

## Data path verified

1. `WeaponFXGenericLayerRenderer.draw()` calls `WeaponFXFrameMapper.map(region)`.
2. The packed result supplies frame index, flipX, flipY and layout.
3. `WeaponFXMaskTransform.getPoints()` loads the WFXM frame and applies per-cell flips.
4. `WeaponFXGenericMaskCache.getOpaquePoints()` reads frame data at offset `12 + frame * 0x992` (0x992 = 2,450 bytes).
5. Fire v3 receives this transformed point array for both particle births and surface rendering.

Thus a wrong frame address affects all mask-driven effects, not only Fire and not only maces. The user reports that non-mace families look correct, so the candidate must be regression-tested broadly.

## Candidate patch

- ZIP: `WeaponFX_FrameMapper_AtlasCoordinates_v0.1.zip`
- SHA-256: `e39ecbf04f70900ec19f8e85a615ab51d1ce1df2213cafd8397f0cffe694b4b3`
- Replaces only `WeaponFXFrameMapper.smali`, plus `README.txt`.
- Uses `TextureRegion.getRegionX()/getRegionY()`, validates 140px cell alignment and atlas bounds, computes row-major frame index, and retains UV ordering only for flip flags.
- Recognized layouts remain 1260x1540 (9x11) and 560x700 (4x5).
- Does not alter WFXM assets, mask generation, particle pool, Fire light, Cold, Shock or Poison runtimes.

## Static validation

- ZIP CRC: PASS.
- All branch targets resolve.
- Register references stay within `v0..v15` for `.locals 16`.
- Required TextureRegion method descriptors are present.
- No Smali assembler/Apktool, DEX verification, APK build, install or in-game test was performed.

## Test plan

1. Build with Apktool M and report any assembler/VerifyError.
2. Test the same mace in both facing directions and compare the flame position on the head.
3. Test male/female if available.
4. Regression-test sword, axe, staff/wand, bow and ranged bow.
5. Check Fire plus at least one non-Fire mask-driven effect, because the mapper is shared.
6. If all remain correct, accept the mapper correction. If other families shift, revert and inspect the actual TextureRegion integer-coordinate semantics before any further patch.

Status: **static-validated candidate; not runtime accepted**.
