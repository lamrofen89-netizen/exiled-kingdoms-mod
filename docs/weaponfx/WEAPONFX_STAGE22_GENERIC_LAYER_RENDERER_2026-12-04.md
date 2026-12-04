# WeaponFX Stage 22 — Generic Layer Renderer candidate (2026-12-04)

## Scope

Added a separate renderer candidate:

- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`
- Archive: `WeaponFX_GenericLayerRenderer_Stage22_Candidate_2026-12-04.zip`
- SHA-256: `de554633894cac54c0060fc8c4b22096a1b9bc3c5be99be679e1288166948ff4`

Source baseline: user-uploaded `EK ENB 3.0_src.zip`, SHA-256 `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`.

## Public contract

`draw(Batch, TextureRegion, float dstX, float dstY, float dstWidth, float dstHeight, String compositeKey): void`

The key must be the exact value returned by `WeaponFXAssetResolver.resolve()`, e.g. `composite/male_mainhand_battleaxe`.

The renderer derives `weaponfx/male_mainhand_battleaxe.wfxm`. The path is relative to LibGDX internal assets; it must not be prefixed with `assets/`.

## Implementation

- Separate class cloned from the existing proven Stage61 particle renderer. Existing renderer is not modified.
- Uses `WeaponFXFrameMapper.map(TextureRegion)` to decode frame index, UV flip flags and main/ranged layout.
- Uses `WeaponFXMaskTransform.getPoints(path, frame, columns, rows, flipX, flipY)`.
- Preserves independent UV flip operations and signed destination-rectangle geometry.
- Preserves the 108-particle `fire_small` animation, glow and elapsed-time source.
- Passes the stable transformed point array to `WeaponFXDynamicLight.updateFromMask()`, retaining the existing isolated Throwable catch around dynamic-light update.
- Uses the same particle-to-mask coordinate mapping as Stage61.

## Static validation

- All branch labels resolve; no duplicate labels.
- `.locals 16`; highest referenced local is `v15`.
- Six-word transform call uses `invoke-static/range {v10 .. v15}`.
- Helper method descriptor and path construction reviewed.
- ZIP CRC passes; archive contains only the new renderer and README.

## Dependencies

Requires existing/prepared classes:
- `WeaponFXAssetResolver`
- `WeaponFXFrameMapper`
- `WeaponFXGenericMaskCache` Stage20A R2
- `WeaponFXMaskTransform` Stage21
- Existing runtime dependencies referenced by the cloned renderer.

## Explicitly not done

- No Smali assembler execution.
- No DEX/APK build, install, launch or device test.
- Not wired into `WeaponFXLayerProbe`.
- No Shortbow or Zweihander code changed.
- Not a standalone/installable integration patch.

## Next

Review the complete helper chain together, then add a narrow Probe fallback for male mainhand battleaxe only. Preserve existing Shortbow and Zweihander dispatch branches.
