# WeaponFX — mass mask integration checkpoint (2026-12-04)

## Active source baseline

- User-provided source: `EK ENB 3.0_src.zip`
- SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`
- ZIP entries: 5,052; Smali files: 4,825; ZIP CRC: PASS.
- This is the active WeaponFX baseline. It is distinct from the older ItemManager audit source recorded at the top of the general cold-start document. Do not use the ItemManager source hash as the WeaponFX baseline.

## Mass WFXM batch

- Archive: `WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip`
- SHA-256: `c25e8aaee1f832c63aab05426febb1e845fa9b0ec33f12974e150f6d2f5430d6`
- 161 WFXM files: 139 layouts 9×11 (1260×1540), 22 layouts 4×5 (560×700).
- Each cell is 140×140. All 161 WFXM basenames have exact same-stem composite PNGs.
- Manifest totals: 9,298 active frames, 339,031 set bits, 228,938 source TXT sample points.
- Batch structural status: 161 PASS, 0 review, 0 errors. Source alpha containment and TXT sample retention checks passed.
- This establishes data/filename/layout integrity, not that every equipment asset is reachable in live gameplay or visually approved.

## Runtime candidates and current static validation

- `WeaponFXAssetResolver` candidate SHA-256: `497c92f39d0dc0cf834bf0149c7d0d6d0a6baa4722af60d9035242b10df39de0`.
- `WeaponFXFrameMapper` candidate SHA-256: `8520269c76e2c2af22f6b0abeb2cf396322ac16827074f25727c6c78e5df118c`.
- `WeaponFXGenericMaskCache` Stage20A R2 patch SHA-256: `3ba52d691988d1cd32311aaa6eef4311dfcd06cfeba0e24662c5945e5b8e8b95`.
- Stage20A R2 fixes the byte-array/register collision in `getOpaquePoints()`: the WFXM byte array remains in `v5`; cache-key separator uses `v7`.
- Python UV/layout model: 56,804 cases across all 14,201 cells and four UV orientations (normal, X-flipped, Y-flipped, both flipped); 0 failures. This is a model test, not Smali execution. Reproducible standard-library validator: [tools/weaponfx_validate_wfxm_batch.py](../../tools/weaponfx_validate_wfxm_batch.py). Executed against the batch: PASS, 161 files, 14,201 frames, 339,031 points, 56,804 transform cases, 0 errors.
- Resolver uses side-effect-free scanning of loaded `AnimationLoader.a` names and checks the current `spriteIndex` slot. It does not call `GameAssets.b()` during per-frame resolution.
- FrameMapper recognizes only the two known physical atlas sizes, requires a 140×140 live region, derives frame from min(U,U2)/min(V,V2), and packs UV flip flags separately from signed destination geometry.

## User-confirmed Shortbow diagnostic recovery

- Stage20B R1 HeaderFix archive SHA-256: `acfa2258e8a83bf5358900cf33a0d5df486e323e4020bb9829ed2090c8899ca7`.
- User reported that Shortbow mask connection works after R1.
- The supplied post-fix log shows Main and Ranged load success, Ranged cache hits, and nonzero point counts for frames 8–11 (19, 27, 23, 23); Main also loads and returns points.
- The same log contains an earlier failed Ranged header-validation sequence before the successful sequence. Do not treat it as a new post-fix failure.
- The Shortbow and Zweihander specialized render paths remain protected. Combat/movement state switching is confirmed working and must not be modified.

## Current runtime architecture boundary

- Existing `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, int, float, float, float, float)` dispatches only the dedicated male Shortbow and Zweihander paths. Other weapons currently return without generic rendering.
- Existing `WeaponFXLayerRenderer.draw(Batch, TextureRegion, FFFF)` is coupled to `WeaponFXMaskCache.frameIndex(TextureRegion)` and `getOpaquePoints(frame)`; it cannot simply be pointed at the generic cache.
- The generic cache contract is `getOpaquePoints(String path, int frame, int columns, int rows)[I`.
- Offhand is inserted by `Player.W()` and is observable through the same post-draw sprite loop. `CharacterSheet.F()` supplies the offhand key unless mainhand is two-handed. Mainhand and offhand must be resolved separately by exact live spriteIndex match.
- Dynamic-light centroid mapping currently consumes untransformed mask points. For the generic path, either transform the centroid consistently or keep dynamic light disabled until the transform path is validated. `WeaponFXDynamicLight.updateFromMask()` also caches its centroid by point-array identity (`lastPoints`). If the generic path allocates a fresh transformed array every draw, centroid recalculation occurs every frame. Prefer a stable transformed-point cache keyed by resource/frame/flip flags, or implement a centroid transform that avoids allocating a new point array.
- UV flips (U>U2, V>V2) and signed destination width/height are independent. Apply each exactly once.

## Next implementation steps

1. Implement a generic renderer with explicit arguments: resource key/path, frame, grid columns/rows, UV flip flags, Batch, live effect TextureRegion and destination rectangle.
2. Add a coordinate-transform helper; do not mutate the source point array cached by `WeaponFXGenericMaskCache`.
3. Reuse the proven `fire_small` animation/particle behavior, but initially omit generic dynamic-light updates until centroid transforms are validated.
4. Add a narrow fallback in `WeaponFXLayerProbe` only after resolver and mapper return valid descriptors. Keep Shortbow and Zweihander branches unchanged.
5. First device-control weapon: `male_mainhand_battleaxe`. Then test sword, axe, two-handed, ranged and offhand cases.
6. Only after representative runtime tests pass, enable the generic fallback for the remaining manifest entries.

## Validation boundary

- Completed: source ZIP integrity/hash, WFXM batch structural/manifest audit, exact composite filename mapping, candidate source inspection, Python UV model.
- User-confirmed: Shortbow R1 restored Main/Ranged mask loading.
- Not completed: generic renderer implementation, Probe fallback integration, Smali assembly, DEX build, APK build/install, or device testing of the generic path.
- Do not claim all 161 masks are runtime-integrated. They are prepared and structurally validated; generic dispatch is still pending.
