# WeaponFX Spirit Sacred Atlas Runtime v2 — 2026-12-10

## Purpose

Replace Spirit's square 1x1 particle marks with distinct pixel-art primitives while preserving its existing particle pool, emission cadence, motion arrays, palette, WFXM coordinate sampling, SpiritGlow, Sacred Bridge, and dynamic-light systems.

## Source inspected

- User-provided archive: `EK ENB 3.0_src.zip`
- SHA-256: `01dc6ee44bcd468fe3f73e42ed871bd9f96de047ea9f324a75ea6bdba0d77b27`
- ZIP entries: 5,094
- Relevant source: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritRuntime.smali`
- The source confirms Spirit loaded `weaponfx/shock_pixel_1x1.png` and drew every particle through the same square `TextureRegion`. Particle `kind` is assigned by `frame % 3`, so three particle classes are currently active.

## Implementation

Patch: `WeaponFX_Spirit_Sacred_Atlas_Runtime_v2_2026-12-10.zip`

SHA-256: `884e3386b4f5268996c23391dc2ccd2f8ac20862a331066a43ad461919d9c776`

Files:
- New `WeaponFXSpiritSacredPrimitiveAssets.smali`
- Modified `WeaponFXSpiritRuntime.smali`
- New asset `assets/weaponfx/spirit_sacred_primitives_64x64.png`

Atlas: 256x64 RGBA, four 64x64 cells:
- index 0: Sacred Mote (tapered comet / spark)
- index 1: Sacred Wisp (curved energy ribbon)
- index 2: Sacred Star (four-point glint)
- index 3: Sacred Burst (reserved for the dedicated attack burst renderer)

The runtime maps existing particle kinds 0/1/2 to Mote/Wisp/Star. The fourth cell is not yet wired to the separate attack burst. Atlas texture uses Nearest filtering and is disposed from `WeaponFXSpiritRuntime.dispose()`. If loading fails, the helper falls back to the original Spirit pixel region.

## Preserved behavior

- Existing 108-slot particle arrays and update/spawn logic are unchanged.
- Existing kind selection, velocity, age, lifetime, size, phase and palette logic are unchanged.
- Existing WFXM point sampling and coordinate transforms are unchanged.
- Existing SpiritGlow, Sacred Bridge, Spirit shared PointLight and burst-light systems are not modified.
- Fire, Poison and Shock are not modified.

## Static validation

- Verified libGDX `TextureRegion(Texture,int,int,int,int)` constructor in the supplied Smali source.
- Verified libGDX `Batch.draw(TextureRegion,float,float,float,float)` signature.
- Checked local/parameter register bounds in both changed Smali files.
- Checked narrow invoke register limits, invoke-range windows, duplicate labels, and `const/high16` literal alignment.
- ZIP CRC verified.

## Not yet performed

- No Smali assembler / Apktool executable was available in the authoring environment.
- DEX assembly, APK build, install and in-game visual/runtime tests are not performed.
- Asset path must be copied into the decoded APK's `assets/weaponfx/` directory, alongside the Smali patch.

## Next steps

1. Install the patch and build with Apktool M.
2. Confirm atlas loads (and no fallback is used).
3. Review Mote/Wisp/Star at normal gameplay scale on short and long weapons.
4. Only after that, connect the fourth Burst sprite to the attack burst runtime and tune its timing/scale.
5. Keep Fire/Poison/Shock unchanged during Spirit validation.
