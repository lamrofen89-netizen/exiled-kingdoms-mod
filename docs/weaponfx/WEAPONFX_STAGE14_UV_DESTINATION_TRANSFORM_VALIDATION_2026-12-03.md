# WeaponFX Stage 14 — UV and signed-destination transform validation (2026-12-03)

## Source contract
Reopened the accepted `EK ENB 3.0_src.zip` baseline (SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`) and inspected `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali`.

The current point-placement equations are:
- `x = dstX + (localX / 140) * dstWidth`
- `y = dstY + (1 - localY / 140) * dstHeight`

This confirms the renderer carries the signed destination rectangle into point positions and uses an inverted local-Y convention. UV endpoint ordering is not passed into the current renderer, as documented in Stage 13.

## Offline validation
Added `validate_uv_destination_transforms.py`. It compares:
1. The source-local UV flip followed by the original signed destination rectangle.
2. A normalized positive destination rectangle with the combined orientation applied exactly once.

The test covers all 16 combinations of flipU, flipV, negative destination width and negative destination height. Seven normalized sample points are checked per combination (112 point checks total), including corners and interior points.

Result: 16/16 combinations pass; 112/112 point checks pass; maximum coordinate error is approximately `7.1e-15` (floating-point round-off). The output matrix is `uv_destination_transform_matrix.csv`.

For normalized positive rectangles, the combined reverse flags are:
- X: `negativeDstWidth XOR flipU`.
- Y: `negativeDstHeight XOR NOT flipV`, because the existing renderer inverts local Y before applying destination height.

If the original signed destination rectangle is retained, do not normalize it and then apply the same sign a second time. Apply UV flips to local mask coordinates once, then retain the signed rectangle. These are equivalent representations, not cumulative transforms.

## Limits
- This is a mathematical/offline validation of the audited equations, not a device test.
- Stage 12's live log contains negative destination width but no descending U/V sample. Therefore UV-flipped live rendering remains unverified on device.
- The current `WeaponFXLayerRenderer` implementation still does not receive UV flip flags. No runtime fix is included here.
- No Smali/Java files were changed; no APK was assembled or tested.

## Next concrete action
Implement a small helper-level transform prototype that accepts `(localX, localY, flipU, flipV, dstX, dstY, dstWidth, dstHeight)` and returns a point using the source signed-rectangle convention. Then add focused unit tests for pixel-center handling and compare helper output against a live descending-U sample before introducing a narrow runtime hook.


## Stage 15 follow-up: deterministic descending-U capture targets
Reopened Stage 8's `animationset_b_path_frame_map.csv`. Its private `AnimationSet.b()` path constructs horizontal flips using a negative source width. Nine mapped flipped frame slots exist across five `SpriteFacing` values: U frame 4; RU frames 3 and 7; R frames 2 and 6; RD frames 1 and 5; D frames 0 and 4. These are source-map indices, not direction labels observed in the live diagnostic. A separate capture plan is recorded in `WEAPONFX_STAGE15_DESCENDING_U_CAPTURE_PLAN_2026-12-03.md`.
