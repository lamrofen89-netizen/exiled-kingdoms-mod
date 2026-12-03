# WeaponFX Stage 10 — live UV log reconstruction (2026-12-03)

## Input
User-provided `WeaponEnchantmentFX_log.txt` from the bounded FXUV diagnostic candidate. The file contains 40 lines and 12 FXUV samples.

## Result: UV-to-cell mapping confirmed
All FXUV entries report:
- `spriteIndex=2`
- texture `1260×1540`
- region `140×140`
- U/V endpoints aligned to the 9×11 composite grid.

Reconstruction from live UV endpoints:
- Sample 1: column 0, row 3, source pixel rectangle (0,420)–(140,560).
- Samples 2–9: columns 1–8, row 4, source x=140..1260, y=560..700.
- Samples 10–12: columns 1–3, row 4 again, with destination y changing from 93 to 73.
- All 12 sampled UV rectangles are 140×140 and grid-aligned. No UV-level horizontal or vertical flip is present in these 12 samples.
- Destination rectangles in all FXUV lines are positive 140×140.

This is strong confirmation that the Stage 8 min/max UV reconstruction and 140-pixel cell derivation work on live runtime data.

## Important additional observation: negative destination width
Earlier `FXGEOM` lines in the same log include:
- `w=-140` with U increasing from 0 to 1/9.
- Another sample has `w=+140`.

This shows that a mirrored draw can be represented by a negative destination width while UV endpoints remain increasing. Therefore the renderer must not infer all mirroring exclusively from UV ordering. It must preserve destination rectangle signs too. The 12 FXUV samples themselves did not capture a negative destination rectangle, so the precise negative-width rendering behavior still needs a controlled sample with FXUV logging enabled.

## What the log does and does not prove
Proves:
- live texture dimensions and region dimensions;
- source cell row/column recoverable from UV;
- exact 140×140 grid alignment for these samples;
- runtime hook receives destination rectangle values;
- existing renderer reports 108 animated mask-bound particles drawn in the diagnostic path.

Does not prove:
- which samples correspond to idle, walk or attack; the log has no action-state labels;
- full coverage of all 11 rows or every direction;
- UV-descending TextureRegion behavior in this run;
- whether negative destination width is the only mirror mechanism;
- correctness of all weapon frames or all genders.

## Generated artifact
`weaponfx_stage9_uv_reconstruction.csv` contains all 12 decoded samples, source cell coordinates, UV flip flags and destination rectangle signs.

## Next action
Extend the diagnostic deduplication key to include destination width/height signs, not only UV endpoints. Capture at least one negative-width destination sample and one sample with descending U if the game actually produces it. Also add a compact animation/facing state label if available. Then build a per-cell mask cache keyed by sprite asset + source row/column + UV flip, with destination mirroring applied separately.

## Runtime changes and validation
No new Smali changes were made in this analysis. The user had already applied and run the bounded diagnostic candidate. This report is based on the returned runtime log. No APK rebuild or device test was performed by the assistant.


## Diagnostic follow-up candidate
After reviewing the negative-width `FXGEOM` line, a replacement diagnostic candidate was prepared:
- Archive: `WEAPONFX_Stage10_UV_Diagnostic_DstSign_candidate.zip`.
- SHA-256: `af09d593a85e8ee73266d33196a966c25821bcf2236e345078756f10739df2de`.
- Contains only the same `WeaponFXLayerProbe.smali` file.
- Retains the 12-sample cap and existing UV logging. The deduplication key now also compares the signs of destination width and height, so a change from positive to negative draw dimensions is logged even when UVs stay unchanged.
- The emitted `dst=x,y,w,h` fields already preserve the actual signed values.
- Static checks performed: source archive SHA matched the Cold Start; one-file ZIP CRC passed; all branch labels resolve; new code uses only the existing `.locals 8` range and declared parameters.
- Not assembled: no Smali assembler/Apktool available here. Do not treat this candidate as build-verified.
- Apply as a replacement for the previous diagnostic `WeaponFXLayerProbe.smali`, not as an additional patch to be overlaid blindly.
