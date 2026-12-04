# WeaponFX full geometry output — visual and structural audit (2026-12-04)

## Inputs and integrity

- `WeaponFX_full_results.zip`: SHA-256 `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`; 545 ZIP entries; CRC test PASS.
- `composite.zip`: SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`; 406 ZIP entries; CRC test PASS.
- The six current WeaponFX documents and the project Cold Start were fetched from the repository before the audit.
- Full-run output is the root `output/`, not `output/weaponfx/`. The latter contains only the 16 earlier control outputs.

## Structural inventory

- Root full-run output contains 161 geometry PNGs, 161 matching per-atlas TXT files, and 161 matching JPG contact sheets in `output/preview_full/`.
- The additional root TXT entry is `index.txt`; it is not an extra geometry record.
- All 161 generated outputs have an exact same-basename source PNG in `composite.zip`.
- Source atlas dimensions: 139 sheets at 1260×1540 (9×11 cells of 140×140) and 22 sheets at 560×700 (4×5 cells of 140×140).
- Generated geometry PNG dimensions are variable and compact/packed (for example, 500×145 for male zweihander and 459×40 for male shortbow ranged). They are not source-sized 1260×1540 / 560×700 alpha atlases. The TXT frame records carry source-cell and packed-atlas coordinates; the bridge must decode this representation rather than treating the PNG as a source-aligned atlas.
- Generator report: 60 selected families, 49 processed/generated, 11 registry/EWW-kind exclusions, 161 sheets, 0 generation errors. The 11 exclusions are unsupported-kind/no-exact-alias policy exclusions, not generation failures.
- In all 32 multi-member families, normalized per-frame geometry records are identical across family members after excluding packed-atlas placement coordinates. This supports the documented family-shared-geometry behavior.

## Point-to-source geometry validation

A Python audit parsed every frame record in all 161 TXT files and mapped each emission point through its source cell coordinate into the corresponding original composite PNG.

- Total emission points: 228,938.
- Exact non-transparent source-alpha pixel hits: 192,715 (84.18%).
- Points within a 1-pixel neighborhood of non-transparent source alpha: 228,938 (100%).
- Points outside source alpha with a 1-pixel tolerance: 0.
- No malformed point-record lengths and no zero-point frame records were found in the generated TXT set.
- Per-frame point count remains within the documented maximum of 32.

This validates spatial containment of sampled emission points against the original weapon-layer alpha. It does **not** prove that the selected points are semantically ideal (blade vs grip, head vs shaft, both bow limbs, crystal vs rod), nor does it validate runtime UV selection or visual effect quality.

## First-pass visual review

All 161 contact sheets were surveyed in grouped batches. Higher-resolution spot checks included zweihander, axe, battleaxe, hammer, staff, rod, wand, shortbow main atlas, shortbow ranged atlas, and longbow ranged atlas.

- No general off-sprite displacement or obvious systematic clipping was apparent in the reviewed contact sheets. The point-to-alpha test independently supports the absence of spatial leakage.
- Axe and blunt families generally emphasize the head/impact end. The shaft distribution still needs semantic approval according to the intended effect profile.
- Staff/rod/wand previews tend to concentrate emission toward terminal regions. This may be intentional for crystal/tip effects; the acceptable shaft density remains a design decision.
- Longbow ranged previews show points distributed along the bow limbs. Shortbow ranged is a separate 4×5 / 20-frame asset and must remain decoded independently from the 9×11 main atlas.
- These observations are a first-pass visual triage, not a human semantic sign-off of every pixel or every frame.

## Priority semantic outlier: GEO-007 / female battleaxerd

- Generated representative: `female_mainhand_battleaxerd`, kind `axe`, 57 frame records, 392 points, average 6.9 points per record (minimum 1, maximum 32).
- Comparison representative `female_mainhand_battleaxe`: 64 frame records, average 29.7 points per record.
- The two source sheets have similar aggregate alpha occupancy across their 99-cell grids: 69 non-empty cells each; mean non-transparent pixels per cell across the full grid are 116.5 for battleaxerd and 117.4 for battleaxe.
- The battleaxerd contact sheet visibly has sparse emission samples in many poses. Since its source alpha is not correspondingly sparse, this is a semantic-density outlier worth investigating. It is **not yet a confirmed generator defect**; the weapon silhouette and pose mapping are not identical, and the difference may be intentional.
- The earlier semantic-review note about a 49.2 px adjacent-cell tip jump has not been independently recalculated in this pass. Keep it as a review lead, not a confirmed measurement.
- Other low-density families (dagger, rod, wand, and some staff variants) should be compared with their actual silhouette and desired effect profile before any threshold change.

## Decisions and next actions

1. Keep all generated results unchanged. No generator source, registry, PNG, TXT, or WFXM file was modified during this audit.
2. Manually inspect GEO-007 frame-by-frame and determine whether its low sample density is acceptable for the red battleaxe silhouette. Check the semantic weighting/coverage stage before considering a generator change.
3. Review staff/rod/wand and dagger density as intentional design questions, not automatic failures.
4. Preserve separate 9×11 main and 4×5 ranged frame decoders.
5. Only after semantic approval, implement and validate the EWW PNG/TXT → WFXM conversion. Validate source-cell mapping, packed offsets, point count, local coordinates, and frame coverage before runtime integration.
6. No Smali/Java changes, WFXM bridge, APK build, install, or device test were performed in this audit.

## Evidence boundary

The point-to-alpha result is a reproducible Python check against the two supplied archives. Contact-sheet review is a visual triage. Neither result alone certifies semantic correctness of every weapon family or runtime behavior.
