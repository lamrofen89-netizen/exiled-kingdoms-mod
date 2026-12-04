# WeaponFX EWW → WFXM v1 batch conversion — 2026-12-04

## Result

The successful in-game test of `male_mainhand_zweihander.wfxm` established the A>=56 bridge candidate as the accepted conversion rule for the first mass batch.

- 161 root-level EWW PNG/TXT pairs converted.
- 139 main grids: 9×11, 140×140 frames, WFXM size 242,562 bytes.
- 22 ranged grids: 4×5, 140×140 frames, WFXM size 49,012 bytes.
- Threshold: EWW RGBA A channel >=56.
- 161/161 passed automated structural validation; 0 review failures; 0 conversion errors.
- Aggregate: 9,298 active frames, 339,031 set bits, 228,938 TXT emission sample points.

The 16 files under `output/weaponfx/` are duplicate control-run copies. Their PNG/TXT bytes match the corresponding root-level files exactly, so they were not counted twice.

## Validation gates

For every sheet:

1. PNG atlas dimensions match the TXT declaration.
2. TXT source MD5 matches the exact source composite PNG in `composite.zip`.
3. Every WFXM set bit is inside the source composite sprite alpha.
4. Every TXT emission sample point is retained at A>=56.
5. The source dimensions select the correct 9×11 or 4×5 WFXM header/grid.
6. MSB-first packing round-trips and file size matches the WFXM v1 contract.

Input archive SHA-256:

- `WeaponFX_full_results.zip`: `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`
- `composite.zip`: `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`

## Zweihander regression anchor

The batch output `male_mainhand_zweihander.wfxm` is byte-identical to the candidate tested by the user:

- SHA-256: `1b869c5eb3f2c0ac10512be85b5a30f722c8c9db2add02167833ed1420744846`
- 65 active frames; 2,839 set bits; 1,693 TXT points.

## Important limits

- PASS means structural/geometry integrity, not that every weapon has been separately installed and visually approved in-game. Zweihander is the only mask confirmed by the user in-game so far.
- Low-density masks such as female battleaxerd, daggers, rod and wand passed source-alpha and point-retention checks. Their visual density is not automatically a defect; they remain candidates for targeted visual review.
- WFXM v1 stores only a binary mask. EWW RGBA PNG/TXT remains the authoritative semantic source for R/G/B, tip/light coordinates and per-point t/weight.
- No Smali or renderer code changed. No APK was built or tested by this batch operation.

## Batch artifact

Local archive: `WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip`

SHA-256: `c25e8aaee1f832c63aab05426febb1e845fa9b0ec33f12974e150f6d2f5430d6`

Contains only the 161 runtime WFXM files plus the reproducible Python converter, manifest, summary and a compact mask overview. It does not contain the full project or source sprite archives.
