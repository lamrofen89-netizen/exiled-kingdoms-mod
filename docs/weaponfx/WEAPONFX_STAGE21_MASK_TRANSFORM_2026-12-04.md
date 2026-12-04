# WeaponFX Stage 21 — stable UV mask transform helper (2026-12-04)

## Scope

Adds one helper class only:

- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXMaskTransform.smali`
- Patch: `WeaponFX_MaskTransform_Helper_Stage21_2026-12-04.zip`
- SHA-256: `21c98d4b7ca9a75110553253e796a68d15c43b7a5b2e9c541ff37392ee4ec707`

## Contract

`WeaponFXMaskTransform.getPoints(String path, int frame, int columns, int rows, boolean flipX, boolean flipY): int[]`

- Calls the canonical `WeaponFXGenericMaskCache.getOpaquePoints(path, frame, columns, rows)`.
- Preserves packed point format `(y << 16) | x`.
- Applies horizontal and vertical UV flips independently in 140×140 local coordinates:
  - flipX: `x = 139 - x`
  - flipY: `y = 139 - y`
- Does not inspect or alter destination rectangle signs. Geometry mirroring remains the renderer's responsibility.
- Caches transformed arrays by resource path, frame, grid and both flip flags. Repeated calls for the same tuple return the same array object, preserving the identity-based centroid cache contract in `WeaponFXDynamicLight.updateFromMask()`.
- Bounds transformed cache to 256 entries; it clears when full. This trades occasional recomputation after cache turnover for bounded memory.

## Validation

- Python structural checks: method descriptor, point-cache delegation, packed coordinate format, both independent flip operations and bounded cache policy reviewed.
- Exhaustive coordinate model: 4 UV flip combinations × 19,600 coordinates = 78,400 coordinate cases; all passed.
- ZIP contains only the new helper and README.

## Not performed

- No Smali assembler execution.
- No DEX/APK build, install or launch.
- No device/runtime test.
- Not wired into `WeaponFXLayerProbe`; not an installable complete WeaponFX integration patch.

## Next

Implement the separate generic layer renderer around AssetResolver, FrameMapper, GenericMaskCache and this transform helper. Keep Shortbow and Zweihander dispatch unchanged. Only then add a narrow mainhand test branch, initially male battleaxe.
