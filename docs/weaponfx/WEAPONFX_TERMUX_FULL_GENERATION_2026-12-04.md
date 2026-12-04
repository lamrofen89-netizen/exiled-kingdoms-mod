# WeaponFX Termux full mask generation — 2026-12-04

## Status

**Offline full generation completed and structurally verified.** This is an EWW geometry PNG/TXT output set, not a runtime WFXM release and not an in-game validation.

The Windows generator v2 source was retained unchanged. A separate Termux adaptation was used on Android.

## Inputs and working layout

- Composite source archive previously audited in Stage 2: `composite.zip`, SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797` (406 ZIP entries, 402 PNG, CRC PASS).
- Termux generator folder: `~/WeaponFX_Mask_Generator_Termux`.
- Composite input used for the full run: `~/WeaponFX/assets/composite`.
- Full output directory: `~/output`.
- Control output retained separately under `~/output/weaponfx`.
- Full preview directory: `~/output/preview_full`.
- A symlink `~/assets -> ~/WeaponFX/assets` was created earlier to satisfy the generator's default path convention. The full generation command explicitly overrode `COMPOSITE_DIR`, so its input path is unambiguous.

## Full generation command

The user ran:

```bash
cd ~/WeaponFX_Mask_Generator_Termux
set -o pipefail
COMPOSITE_DIR="$HOME/WeaponFX/assets/composite" \
OUT_DIR="$HOME/output" \
./generate.sh 2>&1 | tee ~/WeaponFX_full_generation.log
```

The terminal summary was:

```json
{
  "selected_families": 60,
  "processed_families": 49,
  "generated_or_validated_sheets": 161,
  "errors": 0,
  "unsupported_or_excluded_families": 11,
  "mode": "generate"
}
```

The full-run CSV `~/output/generation_report.csv` contains 60 rows: 49 with status `generated`, 11 with status `excluded`. Exclusions report `unsupported kind; no exact Eww KIND or explicit alias`; they are registry policy exclusions, not generation errors.

## Full preview command and path correction

The Termux wrapper's default paths are:

- `MASKS_DIR=$WORK/output/weaponfx`
- `PREVIEW_DIR=$WORK/output/preview`

That default is intended for the control sample directory. The full-run PNGs are at the root of `~/output`, so the full contact sheets were generated with explicit overrides:

```bash
cd ~/WeaponFX_Mask_Generator_Termux
MASKS_DIR="$HOME/output" \
PREVIEW_DIR="$HOME/output/preview_full" \
./preview.sh
```

The result was **161 JPG contact sheets** in `~/output/preview_full`.

No generator source, registry, or preview wrapper was edited to achieve this; only environment variables were overridden.

## Delivered result archive

User supplied `WeaponFX_full_results.zip`. It was inspected with Python:

- SHA-256: `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`
- ZIP entries: 545
- ZIP integrity test: PASS (`ZipFile.testzip() == None`)
- Uncompressed content: 31,803,740 bytes (~30.3 MiB)

### Archive inventory

| Location / artifact | Count | Meaning |
|---|---:|---|
| `output/*.png` | 161 | Full-run geometry atlases |
| `output/*.txt` (paired with PNG) | 161 | Per-atlas geometry metadata |
| `output/index.txt` | 1 | Generated index |
| `output/preview_full/*.jpg` | 161 | Full-run contact sheets |
| `output/weaponfx/*.png` | 16 | Earlier control-sample atlases |
| `output/weaponfx/*.txt` | 16 | Earlier control-sample metadata |
| `output/weaponfx/index.txt` | 1 | Control-sample index |
| `output/preview/*.jpg` | 16 | Earlier control-sample previews |
| Reports | 6 | JSON/CSV generation and validation reports |
| `WeaponFX_full_generation.log` | 1 | Full-run terminal log |

Totals across the archive: 177 PNG, 179 TXT, 177 JPG, 3 JSON, 3 CSV, 1 LOG. The two TXT files beyond the 161 geometry pairs are the two `index.txt` files in the full and control output directories.

### Pair and image validation

- All 161 root-level full-run PNG files have a matching TXT with the same basename.
- All 161 root-level full-run PNG files have a matching JPG in `preview_full`.
- All 161 full-run PNGs opened successfully with Pillow.
- All 161 PNGs are RGBA. Dimensions vary by weapon family and frame layout; there is no single expected atlas size for every family.
- Control outputs remain present separately and were not overwritten.
- The full-run root report records 49 generated / 11 excluded / 161 sheets / 0 errors.
- The validation report records the same family/sheet counts in `validate-only` mode.
- The nested `output/weaponfx/generation_report.json` is a prior control-run report for GEO-032 (`skipped-existing`); it is not the authoritative full-run report. Use `output/generation_report.json` and `output/generation_report.csv` for the full run.

## Important directory semantics

There are two distinct output locations in the archive:

1. `output/` — authoritative full-run outputs: 161 generated PNG/TXT pairs.
2. `output/weaponfx/` — preserved earlier control outputs: 16 PNG/TXT pairs.

The initial confusion came from counting only `output/weaponfx`, while the full generator was configured with `OUT_DIR=$HOME/output` and wrote its full-run assets directly into `output/`.

Likewise, the default `preview.sh` points at `output/weaponfx`, so it produced only 16 old control previews until `MASKS_DIR` and `PREVIEW_DIR` were explicitly overridden. The full previews are in `output/preview_full`.

## What is verified, and what is not

### Verified

- Termux generator executed the full registry pass.
- 49 supported families generated; 11 excluded by explicit registry/EWW-kind rules.
- Summary reports 161 sheets and zero errors.
- Full-run CSV contains exactly 49 `generated` and 11 `excluded` rows.
- 161 PNG/TXT pairs and 161 matching contact sheets exist in the delivered archive.
- ZIP integrity, PNG readability, dimensions/modes, and basename pairing passed.
- Three control families were previously generated and inspected structurally: GEO-054 zweihander, GEO-047 shortbow, GEO-032 shortbow ranged.
- Original Windows generator v2 was not replaced or modified.

### Not yet verified

- A human visual sign-off of every one of the 161 contact sheets.
- Pixel-level correctness of every geometry mask against all source animation frames.
- Runtime WFXM conversion for all families.
- Runtime asset loading or WeaponFX rendering for the full set.
- APK assembly, installation, or gameplay tests for these generated assets.

**Do not treat the EWW PNG/TXT outputs as ready-to-copy runtime WFXM assets.** They are offline geometry products. WFXM conversion, runtime mapping, and device validation remain separate gates.

## Current recommended next steps

1. Perform visual review of all 161 contact sheets, grouped by geometry family/type; flag suspicious, empty, clipped, or misaligned shapes.
2. Review outliers and non-standard shapes separately; do not broaden registry aliases by visual guess.
3. Approve representative families and document any manual geometry overrides.
4. Only then define/verify the conversion mapping from EWW PNG/TXT to runtime WFXM.
5. Convert a small approved representative set first, then test in-game before scaling to the rest.

## Preservation instructions

Keep these local artifacts until the visual audit and WFXM bridge are complete:

- `WeaponFX_full_results.zip`
- `WeaponFX_full_generation.log`
- original `composite.zip`
- `WeaponFX_Mask_Generator_Termux`
- original Windows `WeaponFX_Mask_Generator_v2`

Do not rerun full generation just to create previews. Use the existing PNGs and the explicit `MASKS_DIR="$HOME/output"` override.
