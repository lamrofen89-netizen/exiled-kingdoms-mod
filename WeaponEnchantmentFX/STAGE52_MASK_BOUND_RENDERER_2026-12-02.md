# Weapon FX Stage52 — mask-bound renderer prototype

Date: 2026-12-02
Branch: weapon-enchantment-fx

## Delivered archive
- `WeaponFX_Stage52_MaskBoundRenderer_Prototype.zip`
- SHA-256: `39ae24b5f9362ce9a96e2f9f74b2665f53cf1d620d5613bab5cc38d71e8df9b8`
- ZIP integrity and bundled Python static validator: PASS.

## Runtime integration
- Updated `Character.a(Batch)` to pass Batch + TextureRegion + exact draw rectangle through both normal and mirrored per-layer hook sites.
- Hook signature is now `inspect(Character, Batch, TextureRegion, index, x, y, width, height)`.
- The probe is restricted to the Player instance, exact sheet key `mainhand_zweihander`, gender `male`, and the matching GameAssets composite index.
- Added `WeaponFXLayerRenderer.draw(Batch, TextureRegion, x, y, width, height)`.
- Renderer uses `WeaponFXMaskCache.frameIndex()` and `getOpaquePoints()`; it draws 12 animated `glowing_ashes` regions at mask-opaque coordinates.
- Particle phase uses `System.nanoTime()`, independent of actor state-relative time.
- Mask y is converted from top-origin atlas coordinates to bottom-origin LibGDX draw coordinates. Negative draw width is preserved, so mirrored placement uses the actual draw transform.
- Batch packed color is saved/restored; renderer catches Throwable and logs the first failure.
- Removed the old actor-anchor `WeaponEnchantmentFXSmaliRuntime.draw()` call from Character's render method to prevent the legacy overlay being drawn alongside the layer-bound renderer.
- Existing master setting and Fire toggle gate the new renderer.

## Confirmed source APIs
The current source archive confirms:
- `Batch.draw(TextureRegion, float, float, float, float)`
- `Batch.getPackedColor()`
- `Batch.setColor(float)`
- `Batch.setColor(float,float,float,float)`
- `Animation.getKeyFrame(float)`
- `GameAssets.b(String)`
- `Character.j0()`
- `CharacterSheet.A()`

## Validation performed
- Both normal/mirrored Character hook sites updated exactly once each.
- Character method locals increased from 15 to 16; the 8-argument hook uses a contiguous `invoke-static/range v8..v15`.
- Probe-to-renderer six-argument call uses `invoke-static/range v8..v13`.
- Renderer Batch.draw uses `invoke-interface/range v26..v31`.
- Old actor-anchor call absent from patched Character method.
- WFXM header/length checked.
- Bundled `tools/validate_stage52.py` executed successfully.
- ZIP CRC PASS.

## Limitations and required device test
- This is the first integrated mask-bound ember renderer prototype, not a finished flame simulation.
- It draws 12 tiny animated glowing-ash sprites. Point selection advances through row-major opaque pixels; motion can jump at disconnected silhouette regions.
- Only the male neutral zweihander is supported. No other weapons, female atlas, companions, elemental classification expansion, attack bursts or +1/+6 visual tiers.
- The internal asset must be installed as `assets/weaponfx/male_mainhand_zweihander.wfxm` so `Gdx.files.internal("weaponfx/male_mainhand_zweihander.wfxm")` can read it.
- **No Smali assembly, DEX conversion, APK build, install or in-game rendering test was performed here.** Python static checks do not prove Smali verifier acceptance. Treat the archive as a build candidate and inspect Apktool M output before installing.
- First device test should enable the existing Weapon FX master setting, equip the neutral male zweihander, then inspect normal and mirrored facings. Check startup, grimoire opening, and color/tint restoration.
