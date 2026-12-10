# WeaponFX Spirit visual audit — particle primitives and generator reuse

**Date:** 2026-12-10  
**User evidence:** gameplay capture `791618.mp4` (34.2 s, 59.78 fps).  
**Repository state inspected:** `main` at `e029d909c7a1814636279d4ba73db94757f936be` (latest commit returned by GitHub at inspection time).  
**Uploaded Smali source inspected:** `EK ENB 3.0_src.zip`, SHA-256 `01dc6ee44bcd468fe3f73e42ed871bd9f96de047ea9f324a75ea6bdba0d77b27`, 5,094 ZIP entries; CRC PASS.

## Visual finding from the latest capture

At normal gameplay scale, Spirit emissions read as detached square chips/dots rather than sacred sparks or flowing energy. The issue is the rendered primitive, not merely particle count or brightness. Increasing scale/alpha would make the square artifacts larger and more intrusive.

## Exact source findings

### Spirit
- `WeaponFXSpiritRuntime.drawParticles()` iterates a 108-slot pool with independent position, velocity, age, lifetime, size, phase and kind.
- Every particle kind currently calls the same `drawPixel(Batch, TextureRegion, x, y, size)`.
- `getPixel()` loads `weaponfx/shock_pixel_1x1.png` and sets Nearest filtering.
- Therefore `kind` currently changes tint/size, but not the underlying sprite silhouette. This is why the particles remain squares even when the palette and motion differ.
- The Sacred Bridge/Core/Burst helper classes are present in the inspected source, but the particle primitive renderer remains the 1x1 pixel path. The earlier Sacred Primitive Atlas package is not evidence of a connected runtime texture path.

### Fire
- `WeaponFXFireParticlePoolRuntime` is the strongest direct reference for fixing the square primitive problem.
- The accepted documented Fire v3.4 path replaces the stretched 1x1 texture with `weaponfx/fire_particle_radial_48.png`, a 48x48 RGBA soft radial sprite with transparent edges and Linear filtering.
- The Fire pool retains its 72-slot lifecycle, WFXM spawn points, velocity/age/lifetime/size/kind arrays and per-kind tint/fade. The visual primitive changes independently from the particle simulation.
- The same Fire runtime also has a separate mask-sampled sheath layer; it should not be copied wholesale into Spirit because Fire's broad warm sheath was already judged visually too dominant.

### Poison
- `WeaponFXPoisonRuntime` still uses the 1x1 white primitive with Nearest filtering.
- It achieves recognizable silhouettes by drawing multiple related marks per particle kind:
  - vapor: a single soft/low-alpha mote;
  - droplet: main body plus a short offset tail;
  - bubble: main body plus a small offset highlight.
- This is a useful geometry technique for Spirit, but its square primitive remains visible at larger scales.

### Shock
- `WeaponFXShockArcBurstRuntime` does not use a generic square-particle cloud as its defining visual.
- It creates short-lived directional micro-arcs and node/halo layers, with three independent pooled PointLight slots in `WeaponFXShockArcLightRuntime`.
- Its arc-segment and node assets are Shock-specific and must not be recolored/reused as Spirit art.

## Existing project asset/generator arsenal

1. **WeaponFX Mask Generator (Python/Termux):** produces WFXM weapon geometry masks, frame metadata, previews and validation reports. It generates spawn geometry, not particle artwork.
2. **Pixel Particle Prototype v2:** repository notes document a 256x256 RGBA atlas with 13 TextureRegions and a standalone Java `WeaponFXPixelParticleAssets` loader. Java compilation and stub lifecycle/region tests passed in that historical checkpoint. However, the exact safe game lifecycle hook was explicitly not integrated in that record. Do not assume the atlas loader is active in the current APK.
3. **Fire soft-radial asset workflow:** a proven precedent for replacing stretched 1x1 quads with authored RGBA particle silhouettes while preserving the existing pool/simulation.
4. **Poison multi-mark silhouettes:** a proven precedent for constructing droplets/bubbles from several coordinated stamps.
5. **Shock ordered-path tooling:** skeleton/path extraction can produce connected geometry for arcs, but Shock path formats and assets are element-specific.

## Recommended Spirit v2 direction

Do not replace the particle pool or motion model again. Keep the existing 108-slot pool, delta-time update, WFXM spawn anchors and attack cadence as the simulation layer. Replace only the drawing primitive selection:

- `kind 0 — Sacred Mote`: elongated teardrop/comet with a white/ivory head and warm-gold tail.
- `kind 1 — Sacred Wisp`: short curved crescent/ribbon, used sparingly and rotated to follow velocity.
- `kind 2 — Sacred Star`: four-point sparkle, rare and slightly larger.
- Attack-only accent: a compact multi-ray flash, with short lifetime and low emission count.

Use a dedicated Spirit atlas, not the Fire radial sprite alone and not Shock arc assets. The sprite silhouettes must be authored at a small pixel-art resolution with transparent padding; use Nearest filtering for crisp pixel edges unless visual comparison shows a controlled Linear filter is better. Each kind needs a distinct TextureRegion and geometry; tint/size alone is insufficient.

The first visual milestone should be an atlas/contact sheet plus an in-game-size preview rendered over representative weapon masks (straight sword, axe/hammer, zweihander, staff/wand). Only after approving those silhouettes should the runtime be hooked to the atlas.

## Integration and safety constraints

- Keep `WeaponFXSpiritRuntime` as the owner of the existing pool and delta-time simulation.
- Add an isolated Spirit primitive asset owner/helper with lazy load, exact region bounds validation, fail-soft behavior and explicit disposal.
- Verify the actual game asset root and lifecycle hook against the decoded project. Do not assume a PNG placed in a ZIP is automatically available at `weaponfx/...`.
- Change only the Spirit draw dispatch and asset lifecycle integration. Do not alter Fire, Poison, Shock, Cold, WFXM transforms, DamageType classification or shared DynamicLight behavior.
- Keep the existing Spirit general light and Sacred burst light independent from particle texture work.
- Check every Smali edit with Python: .locals/parameter mapping, v0-v15 restrictions for narrow invoke formats, invoke word count, `const/high16` literals, labels, method descriptors and ZIP CRC.

## Status

- Visual diagnosis: **confirmed by supplied capture and exact Spirit source**.
- Root cause: **confirmed** — every Spirit particle kind is drawn with the same 1x1 pixel region.
- Existing generator/asset options: **researched** — mask generator, Pixel Particle Prototype v2, Fire radial asset workflow, Poison multi-stamp geometry, Shock ordered paths.
- New Spirit atlas and runtime integration: **not yet implemented**.
- No Smali assembly, Apktool M build, DEX verification or device test is claimed in this audit.


## Procedural art prototype v2 — 2026-12-10

A deterministic Pillow generator and first four-shape contact sheet were produced after the source audit.

- Generator: `tools/weaponfx/generate_spirit_sacred_primitives.py`.
- Atlas: `WeaponFX_Spirit_Sacred_Primitives_Procedural_Atlas_v2.png` (256×64 RGBA; four 64×64 regions).
- Atlas SHA-256: `dc2863637bc8098da09d8fdb817d44c08b129598db94bdb494701c9edb08c5ee`.
- Package: `WeaponFX_Spirit_Sacred_Primitives_Procedural_Atlas_v2.zip`.
- Package SHA-256: `8abb62b140194eec96773de2c6a64447096ff8a5eadf76712b5f30683123c836`.
- Regions: 0 Sacred Mote, 1 Sacred Wisp, 2 Sacred Star, 3 Sacred Burst.
- The prototype uses authored pixel silhouettes with layered ivory/gold/white shapes; it does not use a stretched 1×1 texture for the shape itself.
- Generator and art are prototypes only. The PNG has not been installed into the decoded APK, and no Smali atlas loader/region dispatch is connected yet.
- Repository generator commit: `b0722ae81e7d3ba3217869843ebe0a38c3ee0c75`.

Next: test the four regions at actual in-game weapon scale, then implement an isolated Spirit atlas owner and per-kind TextureRegion selection. Preserve the existing particle pool and motion arrays. Do not mix the atlas into the previous Sacred Bridge patch until the exact asset root and disposal lifecycle are verified.
