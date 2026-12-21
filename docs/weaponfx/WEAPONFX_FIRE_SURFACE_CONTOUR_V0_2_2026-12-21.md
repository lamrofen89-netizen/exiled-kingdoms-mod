# WeaponFX Fire Surface Contour v0.2 — 2026-12-21

## Runtime evidence motivating the change
The user tested `WeaponFX_Fire_Surface_Sheath_Off_v0.1.zip` in game and supplied a screenshot. The large orange cloud disappeared completely while the character and weapon remained visible. This is runtime confirmation that the old Surface Sheath was the source of the unwanted cloud in that test scenario. It does not prove that every Fire lighting issue is solved.

## Baseline
- Exact source: `EK ENB 3.0_src.zip`
- SHA-256: `869eb2142b97ea6eab1a4e46e793f80e410b9a4ccf40bee8a7d3e24505f1f95f`
- ZIP CRC passed.

## Implementation
Patch: `WeaponFX_Fire_Surface_Contour_v0.2.zip`
- Replaces the old `drawSurface` call with a separate `drawSurfaceContour` method in `WeaponFXFireParticlePoolRuntime.smali`.
- Old method rendered two large translucent squares per sampled mask point. New method renders one compact warm marker per sampled mask point, up to 16 points.
- Marker width/height is 7.5% of the larger absolute weapon dimension, centered on each sampled mask coordinate.
- Batch packed color is saved and restored.
- ParticlePool spawn/update/draw, Fire PointLight, mask decoding, Cold, Shock, Poison, Spirit and shared lighting are not modified.
- The old method is no longer on the active call path in this file.

## Static validation
- Python-based source extraction and patching.
- 10 method declarations and 10 method endings.
- One active callsite to `drawSurfaceContour`; no callsite to old `drawSurface`.
- New method labels and branch targets checked.
- Explicit compact-format register audit passed; no v16+ register appears in a 4-bit register field.
- ZIP CRC passed.
- Patch SHA-256: `e4479d1385cb9d101cc6d6d00e034ff028667b94998a24a2c0a7e1055ae15d95`.

## Not performed
No Smali assembler/Apktool assembly, APK build, install or device runtime test was performed here. v0.2 is a test candidate, not runtime-accepted.

## Device test
Apply to the exact baseline SHA above. Check the same weapon and location:
1. Small warm contour accents should remain visible.
2. The broad orange cloud must not return.
3. Compare darkness and proximity to a campfire.
4. Check weapon switching, location transition and return to main menu for stale visuals.

Record visual feedback before further changing marker size, density or color. Do not modify ParticlePool or Fire PointLight during this acceptance test.
