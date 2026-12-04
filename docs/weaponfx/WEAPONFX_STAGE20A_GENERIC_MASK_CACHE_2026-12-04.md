# WeaponFX Stage 20A — generic WFXM cache candidate (2026-12-04)

## Baseline
- User-uploaded source: `EK ENB 3.0_src.zip`
- SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`
- 5,052 ZIP entries; 4,825 Smali files; ZIP CRC passed.

## Added helper
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericMaskCache.smali`

Methods:
- `load(String path, int columns, int rows): byte[]`
- `getOpaquePoints(String path, int frame, int columns, int rows): int[]`

## Cache isolation
- Raw WFXM data is cached by exact resource path.
- Decoded point arrays are cached by resource path, frame and grid.
- Both public cache methods are synchronized.
- This prevents the single-global-mask problem when different equipment items are rendered in succession.

## WFXM validation
The helper supports only:
- 9×11 atlas, 99 frames
- 4×5 atlas, 20 frames
- 140×140 pixels per cell
- 2,450 bytes per frame
- 12-byte WFXM v1 header

Header byte layout was verified directly against the batch assets: magic, version, columns, rows, cell-width byte 140, reserved byte 0, cell-height byte 140, then frameBytes 0x0992. The 140 and 0x92 fields are signed bytes in Smali comparisons and must be compared as -116 and -110 respectively.

## Validation
- 161/161 WFXM files passed exact header, layout and file-length checks.
- 139 assets are 9×11; 22 are 4×5.
- 14,201 total frame slots decoded.
- 339,031 opaque points recovered, matching the batch aggregate.
- Smali static checks: branch labels resolve, no duplicate labels, explicit local registers fit v0–v15, Gdx.files.internal and FileHandle.readBytes signatures match the exact baseline.
- ZIP CRC passed.

## Limits
- No Smali assembler was available; this candidate is not assembler-verified.
- No APK build, install, launch or device test was performed.
- The cache is not yet wired to WeaponFXLayerProbe or a renderer. Do not install this candidate by itself.
- Existing Zweihander and Shortbow paths remain unchanged.

## Candidate artifact
`WeaponFX_GenericMaskCache_Stage20A_Candidate_2026-12-04.zip`
SHA-256: `231e86296df4d32722ca07bbc113bd328e41a65a6827bd83e318f24adc65686d`
