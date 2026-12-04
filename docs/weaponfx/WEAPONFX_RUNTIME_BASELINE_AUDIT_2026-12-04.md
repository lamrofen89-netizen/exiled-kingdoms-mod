# WeaponFX runtime baseline inspection — 2026-12-04

## Exact uploaded source

- File: `EK ENB 3.0_src.zip`
- SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`
- ZIP entries: 5,052
- Smali files: 4,825
- ZIP CRC: PASS (`testzip() == None`)
- This hash differs from the previously documented Stage18B source hash `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`; this upload is now the exact inspected baseline for the next WeaponFX patch. Do not silently call it byte-identical to the earlier archive.

## Confirmed runtime classes

Present in the uploaded archive:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali`
- `WeaponFXMaskCache.smali`
- `WeaponFXLayerRenderer.smali`
- `WeaponFXDynamicLight.smali`
- `ShortbowFireRenderer.smali`
- `ShortbowMaskCache.smali`
- `ShortbowMaskCacheMain.smali`
- `ShortbowMaskCacheRanged.smali`
- `ShortbowMaskDiagnostics.smali`

## Current dispatch behavior

- `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, int, float, float, float, float)` is called from the existing Character draw hook (verify call sites before editing).
- Probe first validates Player, spriteIndex, and CharacterSheet.
- `CharacterSheet.A()Ljava/lang/String;` returns an empty string when no main-hand weapon exists; otherwise it returns `mainhand_` + the inventory weapon sprite name.
- Current Probe has an exact male `mainhand_shortbow` branch, validates `GameAssets.b("composite/male_mainhand_shortbow")` against the live spriteIndex slot, and dispatches to `ShortbowFireRenderer`.
- Otherwise Probe has an exact male `mainhand_zweihander` branch, validates `GameAssets.b("composite/male_mainhand_zweihander")`, and dispatches to `WeaponFXLayerRenderer`.
- All other weapons currently return without rendering. This is not a universal 161-mask dispatcher.

## Current mask/cache limitations

- `WeaponFXMaskCache` is hard-coded to `weaponfx/male_mainhand_zweihander.wfxm`, 9×11, 99 frames, 140×140 cells.
- Shortbow has a separate cache pair: main 9×11 and ranged 4×5; cache selection currently uses live texture width 1260 or 560.
- `WeaponFXLayerRenderer` directly calls `WeaponFXMaskCache.frameIndex(TextureRegion)` and `getOpaquePoints(frame)`.
- The uploaded source archive contains no `.wfxm` assets and no `assets/weaponfx/` directory entries. The WFXM batch must therefore be overlaid separately into the decoded APK/assets tree; source archive alone is not the complete build input.

## Integration design direction

- Preserve the existing shortbow-specialized path initially; it has separate main/ranged atlas handling and its existing threshold differs from the new batch.
- Add a narrowly scoped generic main-hand dispatch for the EWW batch, deriving the candidate composite key from verified CharacterSheet data and gender, then validating the live spriteIndex exactly as the existing branches do.
- The generic cache must support both 9×11 and 4×5 layouts, select the correct WFXM path for the exact sprite key, and avoid cross-weapon cache contamination. Prefer an explicit path/key passed through the renderer/cache call chain over mutable global "current mask" state.
- Do not claim that every one of the 161 outputs is mapped to a runtime asset solely because filenames look similar. Build an explicit manifest mapping EWW basename → composite asset key → atlas layout → runtime WFXM path; mark unresolved aliases/variants separately.
- Offhand is not covered by `CharacterSheet.A()`; inspect the separate offhand draw path and its exact asset/spriteIndex contract before integrating offhand masks.
- Do not replace the Stage18B shortbow assets with A>=56 batch outputs without a controlled comparison and device test.

## Validation and scope

- Python ZIP integrity/count/hash checks completed.
- Key Smali classes inspected directly from the exact uploaded source.
- No Smali files modified in this audit.
- No APK build, install or device test performed.
- Next: build the explicit runtime asset mapping and inspect the offhand draw call path; then implement a minimal generic main-hand loader/cache and test representative weapon families.
