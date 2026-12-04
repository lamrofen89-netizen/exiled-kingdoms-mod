# WeaponFX Shortbow Ranged mask header fix (2026-12-04)

## Root cause
The Stage18B `ShortbowMaskCacheRanged.load()` loader validated the ranged WFXM header with the main atlas dimensions:
- Expected columns = 9 (wrong)
- Expected rows = 11 (wrong)

The actual ranged A56 file header is:
- Columns = 4
- Rows = 5
- Cell size = 140x140
- Frame bytes = 2450
- Total file size = 49,012 bytes

This caused the ranged mask load to fail before frame decoding. `ShortbowMaskCacheRanged.frameIndex()` already maps 4x5 correctly, so the mismatch was specifically in header validation.

## Patch
- `WeaponFX_Shortbow_RangedMask_HeaderFix_2026-12-04.zip`
- SHA-256: `3f75a5a3667c50ba82dbffb790807d7ad785a11621abe3bbf55322eb92b84d4d`
- Contains only `ShortbowMaskCacheRanged.smali` and README.
- Changes only the two expected header bytes: columns 9→4 and rows 11→5.
- Main Shortbow cache and renderer are unchanged.
- The A56 WFXM assets are unchanged.

## Validation
- Actual A56 ranged WFXM header read directly: `57 46 58 4d 01 04 05 8c 00 8c 09 92`.
- Loader now expects columns=4 and rows=5.
- Static branch-label scan: 18 branch targets, all resolve.
- Register range v0-v7 with `.locals 8`.
- ZIP CRC passed.
- No Smali assembler, APK build, install, or device test was performed.

## Install
Apply this Smali replacement together with the previously supplied A56 asset replacement. Do not replace or revert the A56 WFXM files. The patch is not a standalone APK.
