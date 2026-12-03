# WeaponFX Stage 11 — per-cell raw alpha mask atlases (2026-12-03)

## Source and reproducibility
- Composite archive: `composite.zip`
- SHA-256: `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`
- Python/Pillow extraction from verified assets in `composite/`.

## Result
Generated six full 9×11 alpha-mask atlases for male mainhand composite assets:
- `male_mainhand_longsword.png`
- `male_mainhand_zweihander.png`
- `male_mainhand_axe.png`
- `male_mainhand_staff.png`
- `male_mainhand_hammer.png`
- `male_mainhand_dagger.png`

Each output mask is 1260×1540 and preserves the exact source alpha channel for all 99 cells. The CSV contains 594 cell records. No thresholding, shadow cleanup, or hand-authored segmentation is applied. This is intentionally a raw geometry layer.

## Lookup contract
Use `(asset_id, row, column)` as the cell key. Runtime UV reconstruction derives row/column from the physical source rectangle. UV endpoint ordering and destination rectangle signs remain separate transform properties; do not bake mirror variants into duplicate masks.

## Artifacts
Local bundle: `WEAPONFX_Stage11_PerCell_Alpha_Mask_Atlases.zip`.
SHA-256: `d55d32073e9de0a0dfcd138f47f27560c68d61581f34300195cd6b2014ebbdfc`.
ZIP integrity: CRC PASS.

Contents:
- six `*_alpha_9x11.png` atlases;
- `stage11_cell_index.csv` with bbox and nonzero alpha count per cell;
- `stage11_mask_manifest.json`;
- `stage11_mask_contact.png`;
- this report.

## Limitations
- Raw masks include all source alpha, including any shadows/stray components. No heuristic cleanup is applied.
- These PNGs are research artifacts, not WFXM and not yet a runtime serialization contract.
- Stage 6 segment profiles remain provisional and are not baked into these atlases.
- No Smali/Java changes, APK build, or device test.

## Next action
Use the Stage 10 diagnostic to capture at least one negative destination-width sample. Then build an offline Python validator that takes each FXUV record, recovers the source cell and both mirror states, and extracts the matching per-cell mask. Compare the extracted mask to the source atlas cell pixel-for-pixel before implementing a runtime cache.
