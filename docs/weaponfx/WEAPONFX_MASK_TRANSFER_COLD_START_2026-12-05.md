# WeaponFX mask-transfer cold start — 2026-12-05

## Goal

Finish transferring weapon masks from the current sprite-derived WFXM assets into the shared generic WeaponFX pipeline. Preserve the already working zweihander and shortbow fire effects. Expand coverage by verified weapon asset keys, not by assumptions.

## Current accepted source archive

- `EK ENB 3.0_src.zip`
- SHA-256: `10cd315a282b8023c0ec26f080d91cefdc3e56093b98aa70d0b6d4001693c6e9`
- 5,061 ZIP entries; Python ZIP inspection succeeded.
- This is the exact archive uploaded on 2026-12-05. Re-check it before any Smali edits.

## Current runtime state

User reports that **fire is visible again** after Stage26 First Pass + R1 + R2 + R3.

Confirmed paths in the uploaded archive/log:
- Zweihander: `WeaponFXLayerRenderer` + `WeaponFXMaskCache`, Stage61.
- Shortbow: `ShortbowFireRenderer` + separate main/ranged mask caches, Stage18B.
- Generic weapon layer: `WeaponFXGenericLayerRenderer`, resolver, generic cache, frame mapper and mask transform, Stage22.
- Stage26 motion helper: `WeaponFXParticleMotion.horizontal(String,int,float)` and `vertical(String,int,float)`.

Latest log:
- `WeaponEnchantmentFX_log.txt`
- SHA-256: `296549f98870cd6b9891813f9a3cd4a2230b86eca119226c9e627a88fd294dd2`
- 1,169 lines.
- Contains earlier exceptions from failed intermediate runs, but later successful draw markers:
  - FXBOW STAGE18B
  - FXGENERIC STAGE22
  - FXDIAG STAGE61
- Each reports 108 animated mask-bound particles. Motion profiles for channels -1, 0, 1, 2 and 3 appear in later successful records.
- Mainhand sheets: 1260×1540, 9×11 cells. Ranged sheets: 560×700, 4×5 cells. Cell size 140×140.

## Stage26 patch chain

Applied in order:
1. `WeaponFX_Stage26_IndependentParticleMotion_FirstPass_2026-12-05.zip`
2. R1 Register Fix — SHA-256 `516088c80ef8ec1f4b7302c930943a035f50ee6696c5025f7796c1e006fadeba`
3. R2 Verifier Type Fix — SHA-256 `c7e38444e08ff5a9f8288d695ddf6581e1f13421ac63c32520f8b9844c7aad90`
4. R3 Horizontal Verifier Type Fix — SHA-256 `00aa1f772dd68ee198f0bc2a7f8d1ec4b0d36d73e0d39e657da952dc8ae8bf1f`

R1 fixed register-window issues. R2 fixed integer-to-float use in `vertical()`. R3 fixed the corresponding issue in `horizontal()`. R1 build passed per user; R3 recovery is confirmed by user report. Assistant has not independently built or run the APK.

Full report: [Stage26 particle-motion recovery](WEAPONFX_STAGE26_PARTICLE_MOTION_RECOVERY_2026-12-05.md).

## Important limitation

Stage26 provides deterministic per-particle/channel motion variation. It is not a full particle lifecycle system. Do not claim independent birth/death, lifetime, alpha fade, gravity, or per-particle state storage without further implementation and tests.

## Prior accepted design and source research

- [Universal pipeline cold start (2026-12-03)](WEAPONFX_UNIVERSAL_PIPELINE_COLD_START_2026-12-03.md)
- [Atlas and sprite reference](WEAPONFX_ATLAS_AND_SPRITE_REFERENCE.md)
- [Stage22 generic renderer report](WEAPONFX_STAGE22_GENERIC_LAYER_RENDERER_2026-12-04.md)

Earlier research established:
- Mainhand composite sheets use 9×11 frames of 140×140.
- Ranged weapon overlays use 4×5 frames of 140×140.
- Shortbow has separate mainhand and ranged WFXM candidates.
- The generic resolver/cache/transform pipeline exists; the remaining task is coverage and correctness, not a wholesale renderer rewrite.
- Exact damage enum order is Normal, Fire, Cold, Shock, Death, Toxic, Spirit. Keep damage IDs, proc categories, UI icons and effect sprite names distinct.

## H10 alchemist test-stock update — 2026-12-05

- Inspected the supplied `H10.tmx` and identified Alchemist Marelle as object ID 87 (`alchemist_marelle`).
- Added item IDs 501 (Iron Dagger), 502 (Iron Shortsword), and 603 (Oaken Bow) to her `shop_items`. Existing 370 (Willow Wand) and 380 (Staff of Force) were already present and retained.
- Her shop modifier 0.8 and all other map properties are unchanged.
- Patch: `H10_Alchemist_WeaponFX_Test_Stock_Patch.zip`, SHA-256 `63fb2e0ed8d1f52b721220673aff2f6bb29b38daee7b23fcf307339567738c8d`. Contains only `H10.tmx` and README. XML parse and ZIP CRC passed.
- Report: [H10 alchemist WeaponFX test stock](H10_ALCHEMIST_WEAPONFX_TEST_STOCK_2026-12-05.md).
- Corresponding male WFXM resources exist for dagger, shortsword, longbow, staff and wand. Map stock change is not runtime mask validation.

## Current in-game validation boundary

Recorded successful families: Zweihander (dedicated Stage61), Shortbow (dedicated Stage18B), and Battleaxe-family generic renderer (Stage22/23 diagnostic path). Do not generalize this to every color/shape variant.

Still lacking confirmed in-game mask validation: dagger, shortsword, longsword, greatsword, longbow/greatbow, staff/greatstaff/spiritstaff, wand/rod, single-hand axe variants, hammer/warhammer, mace, maul, offhand axe/shortsword, and female weapon variants generally. Axe of the Depths has a separate candidate patch but is not broad axe-family validation.

## Next concrete action

Audit the uploaded baseline and current repo docs to produce a **weapon-to-mask coverage matrix**:
- exact composite asset key;
- source PNG and dimensions;
- grid layout;
- WFXM path and presence;
- frame count and non-empty frame count;
- runtime branch/cache currently used;
- in-game validation status.

Then choose the next missing representative weapon family and add it through the generic pipeline, leaving the working zweihander and shortbow paths unchanged.

## Working rules

- Use Python for Smali inspection and all sprite/mask processing.
- Prefer helper classes and narrow hooks; keep original game logic intact.
- Verify signatures, fields, asset paths, register types and invoke formats against the exact uploaded baseline.
- ZIP patches contain only new/modified files.
- Validate ZIP CRC, Smali labels, register windows, invoke argument types and WFXM dimensions before delivery.
- Do not claim APK build/device testing unless actually performed.
- Document every accepted result and artifact hash in GitHub; keep this cold start current.


## Cold motion v1 device review — 2026-12-05

- User installed `WeaponFX_Cold_NewMotion_v1_candidate.zip` and supplied `787257.mp4`.
- Cold particles are visible, but the effect is not accepted: particles spread into a loose, nearly circular cloud around the character/weapon instead of staying compact and attached to weapon geometry.
- This is a visual finding; coordinate-space double application is a hypothesis, not a confirmed root cause.
- Keep separate Cold motion helper; do not revert to Fire motion as final design. Trace WFXM-local → world/screen transform and ensure Cold offsets are applied exactly once in local space.
- Keep Fire and Longbow Stage24 unchanged. Isolate Cold light until particle attachment is corrected.
- Detailed continuation: [Cold motion v1 device review](WEAPONFX_COLD_MOTION_V1_DEVICE_REVIEW_2026-12-05.md).
- No assistant-side Smali assembly/APK build. Candidate remains unaccepted.


## Cold motion v2 compact displacement candidate — 2026-12-05

- Exact v1 helper audit found excessive amplitudes, not a double world/character transform.
- v1 helper max horizontal displacement: ±0.30 frame width; vertical: approximately 0.28125 frame height.
- Generic renderer maps WFXM points into the supplied weapon frame rectangle and then adds Cold offsets scaled by frame width/height. Probe forwards the same rectangle values; no second center translation was found in this path.
- Motion-only candidate: `WeaponFX_Cold_NewMotion_v2_CompactMotion_candidate.zip`, SHA-256 `77140a168defba9686638670011b951af0f7f0606388f0a1a00bbed04d687688`. Only `WeaponFXColdMotion.smali` is replaced; horizontal scale 0.30 → 0.012, vertical scale 0.25 → 0.012.
- Python local-register checks and ZIP CRC PASS. No Smali assembly/APK/device test by assistant. Candidate is pending user build/runtime review.
- Preserve Fire, WFXM sampling, atlas, dynamic light and Longbow Stage24. Next test this isolated candidate before making further changes.
- Full diagnosis and validation boundary: [project cold-start update](../COLD_START.md), section 50.
