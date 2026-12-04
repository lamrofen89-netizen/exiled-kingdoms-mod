# WeaponFX EWW → WFXM v1 bridge candidate — zweihander
**Date:** 2026-12-04  
**Status:** offline candidate generated and validated; not device-tested.

## 1. Input contract

- Full geometry archive: `WeaponFX_full_results.zip`
- Source composites: `composite.zip`
- Full archive SHA-256: `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`
- Composite archive SHA-256: `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`
- Weapon: `male_mainhand_zweihander`
- Source: `composite/male_mainhand_zweihander.png`
- Source MD5 prefix in EWW TXT: `b5ff9589e26c`

## 2. Conversion rule

The bridge converts the EWW **A channel (business-end coverage)** to a one-bit WFXM v1 mask. It does not threshold raw source alpha.

Default candidate:
- Threshold: `A >= 56`.
- Rationale: EWW samples TXT emission points from `coverage > 0.22`; after PNG quantization, the minimum A value at every TXT point is 56.
- All 1,693 EWW TXT sample points are retained.
- Frame order: row-major, `row * columns + column`.
- Pixel order: MSB-first.
- Empty cells are zero-filled.

WFXM v1 contract:
- 12-byte header: `5746584d01090b8c008c0992`.
- 9×11 = 99 frames.
- 140×140 pixels per frame.
- 2,450 bytes per frame.
- Total file size: 242,562 bytes.

## 3. Candidate result

Runtime path:
`assets/weaponfx/male_mainhand_zweihander.wfxm`

- File size: 242,562 bytes.
- Active frames: 65/99.
- Set bits: 2,839.
- EWW TXT sample points: 1,693.
- TXT points omitted: 0.
- Mask bits outside source alpha: 0.
- SHA-256: `1b869c5eb3f2c0ac10512be85b5a30f722c8c9db2add02167833ed1420744846`.

Threshold comparison:
| EWW A threshold | Active frames | Set bits | All TXT points retained |
|---:|---:|---:|---|
| >=1 | 65 | 3,450 | Yes |
| >=32 | 65 | 3,133 | Yes |
| >=56 | 65 | 2,839 | Yes |

The archive also contains an A>0 diagnostic alternative. The default runtime-path file uses A>=56.

## 4. Legacy comparison and limitation

The Stage13 runtime audit documents the legacy zweihander WFXM as 5,979 set bits across 69 active frames. The new EWW A>=56 candidate has 2,839 bits across 65 active frames.

This is a substantial density/frame-count difference. The legacy WFXM bytes were not attached in this turn, so no byte-for-byte diff or exact mapping of the four additional legacy active frames was possible. EWW's generator intentionally skips row 10 ("death row"), but that does not prove that all four legacy-only cells are in row 10.

The candidate must be visually compared in-game before replacing the current asset.

## 5. Why this remains a hybrid

WFXM v1 stores only a binary emission mask. It discards:
- R brightness;
- G position along the weapon;
- B glow field;
- tip and light coordinates;
- per-point t and weight.

The original EWW packed RGBA PNG/TXT must remain the authoritative semantic geometry source. Do not discard it. A future extended runtime format can consume those fields without changing the meaning of this v1 compatibility mask.

## 6. Delivered archive

`WeaponFX_WFXM_Bridge_Zweihander_candidate_2026-12-04.zip`

SHA-256:
`c0f64e30acc734c7fe8d87015294c283fcbd3bdd92ee834ba26424babfd92779`

Contains only bridge artifacts:
- `assets/weaponfx/male_mainhand_zweihander.wfxm`
- `candidates/male_mainhand_zweihander_A_gt0.wfxm`
- `tools/eww_to_wfxm_v1.py`
- `preview/zweihander_WFXM_A56_contact_sheet.png`
- `reports/manifest.json`
- `reports/threshold_comparison.json`
- `reports/validation.json`
- `README.md`

The converter was rerun against the same archives; its output SHA-256 matched the delivered WFXM byte-for-byte.

## 7. Runtime status

- Offline conversion: PASS.
- Source MD5 validation: PASS.
- Crop/grid bounds validation: PASS.
- Source-alpha containment: PASS.
- TXT point retention: PASS.
- MSB-first pack/unpack round-trip: PASS.
- APK assembly: not performed.
- Device installation/launch: not performed.
- In-game visual comparison: pending.
