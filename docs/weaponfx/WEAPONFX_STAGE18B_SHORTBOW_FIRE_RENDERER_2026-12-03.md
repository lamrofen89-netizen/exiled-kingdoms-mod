# Stage18B — shortbow fire renderer integration (2026-12-03)

## Scope
Add an isolated male shortbow renderer alongside the existing zweihander fire renderer. Preserve the existing sword implementation and both existing Character probe call sites.

## Baseline
- `EK ENB 3.0_src(20261203-153045).zip`
- SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`
- Character.smali contains two calls to `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, int, float, float, float, float)`, after the two weapon draw variants.
- Existing `WeaponFXLayerProbe` matches only `mainhand_zweihander` / `composite/male_mainhand_zweihander`.
- Existing `WeaponFXMaskCache` is fixed to a 9×11, 1260×1540 atlas and a single zweihander WFXM file.
- Existing renderer's working sword path includes a shared DynamicLight singleton. The shortbow renderer intentionally omits that light update to avoid competing with or mutating the sword's live PointLight state. It reuses the animated `fire_small` effect and existing glow helper.

## Patch
Archive: `WeaponFX_Stage18B_Shortbow_Fire_Renderer_Patch.zip`  
SHA-256: `9a2590c4e1a64905f7d0f49124b763e5135e9ef760f995cb43f99afe2fc9a3`

Contains seven files:
- Modified `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali`: adds a male `mainhand_shortbow` branch, validates the exact GameAssets composite index, and dispatches to `ShortbowFireRenderer`. The original zweihander branch remains in place.
- New `ShortbowFireRenderer.smali`: isolated copy of the proven mask-bound particle renderer; uses the existing fire_small animation and shared subtle glow. It does not call `WeaponFXDynamicLight.updateFromMask`.
- New `ShortbowMaskCache.smali`: selects mask cache by actual live backing texture width (560 or 1260).
- New `ShortbowMaskCacheMain.smali`: 9×11 / 99-frame mask cache.
- New `ShortbowMaskCacheRanged.smali`: 4×5 / 20-frame mask cache.
- New assets `assets/weaponfx/male_mainhand_shortbow.wfxm` and `assets/weaponfx/male_mainhand_shortbow_ranged.wfxm`.

## Mask details
- Main atlas mask: 1260×1540, 9×11, 99 cells, 3,578 points; file size 242,562 bytes.
- Ranged atlas mask: 560×700, 4×5, 20 cells, 1,254 points; file size 49,012 bytes.
- Both masks use source alpha >=32, 140×140 cells, WFXM v1 12-byte header and MSB-first 2,450-byte frame packing.
- Main WFXM SHA-256: `9b7c5f4aa955eca0d2ce0571553c19ddaad6a4c31992baea271b9953a205fd3d`.
- Ranged WFXM SHA-256: `b854a8b5aec3e6150078cdc2067c761f23b808f1d7903b81c5b37f2f55c7fda5`.

## Validation
- Python static scan: all branch targets resolve in the five Smali files.
- Cache constants verified: main 99 frames / 0x3b382 bytes; ranged 20 frames / 0xbf74 bytes.
- Renderer has no reference to the sword cache or DynamicLight update method.
- ZIP CRC: PASS; seven entries.
- No Smali assembler, Apktool build, APK installation, launch, or device test was performed. Treat this as an integration candidate, not a confirmed in-game effect.

## Known limitation / next stage
This stage renders the bow itself only. Projectile.smali was inspected: projectile draw is separate, has a live sprite field and angle, and uses the rotated Batch.draw overload. Next Stage18C will add a narrowly gated arrow-only fire trail at the projectile draw site, using the exact sprite ID and existing angle/transform. Do not apply a generic fire effect to all projectile types. Then build/test the combined patch on device and tune emission density against the actual bow sprite.
