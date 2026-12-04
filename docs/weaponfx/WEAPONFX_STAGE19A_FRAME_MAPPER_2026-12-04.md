# WeaponFX Stage 19A — pure frame mapper helper (2026-12-04)

## Source baseline
- Uploaded source: `EK ENB 3.0_src.zip`
- SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`
- ZIP integrity: passed; 5,052 entries, 4,825 Smali files.
- Exact TextureRegion and Texture signatures were checked in this archive.

## Change
Added only:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFrameMapper.smali`

Public method:
`map(TextureRegion)I`

Returns -1 for invalid input. Valid descriptor:
- bits 0..6: frame index
- bit 7: horizontal UV flip (U > U2)
- bit 8: vertical UV flip (V > V2)
- bit 9: ranged layout marker (4x5); clear means 9x11

Accepted live atlas dimensions:
- 1260x1540, grid 9x11, 140x140 cells
- 560x700, grid 4x5, 140x140 cells

Validates non-null texture, physical texture dimensions, 140x140 region, one-cell UV span, grid-aligned origin, and row/column bounds. Destination rectangle signs are deliberately not included in the packed descriptor.

## Static validation
- 9 labels, 23 branch instructions, 0 unresolved branch targets.
- `.locals 15`; static parameter p0 maps to v15; no register above v15.
- All called TextureRegion/Texture methods exist with exact signatures in the uploaded baseline.
- ZIP CRC: PASS.
- Patch ZIP contains exactly the new helper and README.

## Explicit limits
- No Smali assembler was run.
- Helper is not yet wired into WeaponFXLayerProbe.
- No resolver, generic renderer, or new mask cache is included in this stage.
- Existing Shortbow and Zweihander paths are untouched.
- No APK build, install, or device test was performed.

## Next implementation step
Add the side-effect-free asset resolver and connect the mapper to a new generic mainhand path, while retaining the existing dedicated Shortbow and accepted Zweihander branches. Offhand remains a later isolated stage after mainhand regression checks.
