# WeaponFX Stage 12 — live UV and raw-mask validation (2026-12-03)

## Input
User-confirmed Stage 10 test log: `WeaponEnchantmentFX_log.txt` (61 lines).

## Live UV results
- Parsed 24 FXUV records, in two groups of 12 (sample counter resets between groups).
- All records: `spriteIndex=2`, texture 1260×1540, region 140×140.
- All 24 UV rectangles recover a 140×140 source cell aligned to the 9×11 grid.
- 19 unique source cells were sampled.
- No descending U/V endpoints appeared in these records.
- One record has negative destination width: log line 43, sample 1 of the second group, destination `x=1083, y=-150, w=-140, h=140`, source cell row 3, column 0.
- This directly confirms negative destination width in FXUV, not only in FXGEOM.

## Pixel-level mask validation
- Reopened source `composite/male_mainhand_zweihander.png` from the verified `composite.zip`.
- Compared its complete 1260×1540 alpha channel with Stage 11 `zweihander_alpha_9x11.png`: exact pixel-for-pixel match.
- Compared every sampled cell independently: 24/24 exact matches.
- Therefore live UV-to-(row,column) reconstruction selects the exact raw alpha mask cell for all records in this log.

## Mirror handling conclusion
- UV orientation flags and destination rectangle signs are separate data.
- In this log: UV flip-X=0, UV flip-Y=0, destination flip-X=1, destination flip-Y=0.
- If the overlay uses a normalized positive destination rectangle, the mask must be mirrored horizontally for negative destination width. If the overlay draw reuses the same signed destination width as the base sprite, do not mirror the mask a second time.
- No descending-UV sample was captured, so the UV-flip branch remains untested on-device.

## Diagnostics
- The log contains two groups of 12 samples; the sample counter restarts at 1.
- `FXDIAG STAGE61` reports 108 animated mask-bound particles drawn.
- The log does not identify idle/walk/attack state names, so sampled rows are not assigned to those states.
- `Settings.load() returned false` is present, but preceding gates report settings=true and drawing proceeds. Not interpreted as a proven fault.

## Artifacts
- `live_uv_mask_validation.csv`: all 24 records with decoded row/column and mirror flags.
- `sampled_mask_cells_contact.png`: contact sheet of the 19 unique sampled cells.
- `negative_destination_width_mask.png`: raw source mask vs horizontally mirrored normalized-destination version for the negative-width sample.
- `validate_fxuv_masks.py`: reusable offline validator.
- Source/mask pair included for reproducibility: `male_mainhand_zweihander_source.png` and `zweihander_alpha_9x11.png`.
- Local bundle: `WEAPONFX_Stage12_Live_UV_Mask_Validation.zip`.
- SHA-256: `232b316a9db95f6a4bbb6fefd798dc952d0e052b53af6f57b804bbfd37b12ceb`; ZIP CRC PASS.

## Status
Offline validation only. No Smali/Java changes, runtime renderer changes, APK build or device test by the assistant.
