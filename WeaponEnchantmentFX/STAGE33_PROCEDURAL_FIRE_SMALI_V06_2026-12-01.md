# Procedural Fire Smali Port v0.6 Tongue Mask — 2026-12-01

## Scope
Ported a simplified integer mask from the Python v0.6 concept into the existing Smali ProceduralFireRuntime. Replaced only colorAt() and added tongueAlpha() helper. Existing Pixmap clear, cached Texture, update throttle, Batch.draw, and runtime hook/gates remain unchanged.

## Geometry
- lower body starts at y=22 and expands to the base
- three tongue mask calls with separate centers/top thresholds/widths
- deterministic frame phase cycling 16 states
- integer-only geometry and RGBA alpha/color assembly (no trig)
- helper uses six integer parameters, low-register-safe locals

## Candidate
ZIP: `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.6_tongues.zip`
SHA-256: `5f32e11800633d8044497771fe22d8932d7c4c4019e10653283453617b55d924`
Smali SHA-256: `11fad9a83008734dd12e78dafbc1c988e45918abdbc8a8b07e1ea9e6e071b2e1`

## Static checks
- ZIP CRC: PASS
- duplicate labels: none
- branch targets resolved: PASS
- explicit max local register: v11 (draw method has 12 locals); helper parameter aliases map v6-v11, helper declares 6 locals
- archive contains only runtime Smali + README
- offline mirror preview generated for 16 phases; geometry is visibly multi-peaked, but pixel scale remains coarse and preview is not an in-game result

## Not verified
No Smali assembler/Apktool available in this environment. Not assembled, APK-built, installed, or tested in-game. Candidate only.

## Next
User should build/test candidate. If the silhouette remains too conical, adjust tongue centers/top/width and body envelope based on screenshot/video. Then replace wall-clock phase with audited ENB game-time source; do not combine this with geometry validation.


## Apktool M build failure and v0.6.1 fix
User build log: `Invalid register count: 6. Must be between 0 and 5, inclusive.` Root cause is the three ordinary `invoke-static` calls to `tongueAlpha(IIIIII)I`, which pass six argument words; non-range invoke supports at most five. v0.6.1 changes only those calls to `invoke-static/range {v1 .. v6}`. ZIP CRC PASS; three range calls confirmed; no remaining six-word ordinary invokes. Candidate ZIP SHA-256 `48cb81fa0d2efc5e3909165331ecc213e9958bfcd3dda1cbae3037dd2dc36c4e`. No local assembly; user should rebuild with Apktool M.


## v0.6.1 visual rejection and v0.7 geometry prototype
User video shows v0.6.1 silhouette remains a trapezoid/cone with weak tongue separation and muddy color. Reject as visual progress. Static code review: body envelope overlaps tongue masks heavily; tongue helper returns nearly constant opaque alpha inside mask, and lower body is broad and flat-edged. Do not iterate this geometry further.

Offline v0.7 Python visual prototype narrows the broad body to lower area, creates three independently oscillating narrow tongues with tapered tips, soft silhouette alpha and a hotter inner core. Preview artifact ZIP `WeaponEnchantmentFX_ProceduralFireGenerator_v0.7_VisualPrototype.zip`; SHA-256 `234ea0b35edc6404b05cb9f288c7692736ce63c0ef578f853d96cb9af460c908`. This is Python only, not a Smali/APK patch. Next: inspect preview and only then port geometry; keep runtime update/Texture path unchanged.


## v0.7 visual review and v0.8 Python iteration (2026-12-01)
Inspection of the v0.7 contact sheet showed repeated straight, narrow tongues and a broad triangular body; it still reads as stylized spikes rather than natural flame. Continued offline generator work only; no Smali port yet.

v0.8 Python prototype changes: irregular tapered lower envelope, phase-driven center/edge wobble, four curved tongues with distinct lean/width, alpha union, inner hot channel. Fixed two prototype mask-direction bugs during iteration: body fade direction and tongue-tip fade direction. Final contact sheet shows connected flame with multiple moving tongues, though still stylized and pixel-art sharp; not yet approved for Smali port.

ZIP `WeaponEnchantmentFX_ProceduralFireGenerator_v0.8_Prototype.zip`; SHA-256 `7be93e8ba8253ac07860c61f32b3353f3b5bde967d485db1c3b1832b6fcb344b`. Validation: 48x88 RGBA, deterministic same-phase output, phase variation, nonempty alpha PASS. Offline Python only; not Smali/APK/game-tested.


## Fire-cell simulation experiment v0.1 (2026-12-01)
User agreed to try a fundamentally different generator. First offline Python heat-cell experiment uses a 96x176 grid rendered to 48x88: continuous bottom ignition, upward convection, lateral drift/diffusion, cooling, seeded random turbulence, and temperature-to-color mapping. ZIP `WeaponEnchantmentFX_FireCellSimulation_v0.1_Prototype.zip`; SHA-256 `d6cf8603d37ef92b488795528a1583d6a3a8072ae85ae4acd722b44a63db2795`. The first preview still trends toward a broad vertical column and is not accepted visually. This is a research prototype only, no Smali port/game test. Next experiment: improve branching/heat decay and palette, compare variants before considering runtime.


## Fire generator experiments v0.2/v0.3 (2026-12-01)
Continued after user approval. v0.2 revised cellular heat propagation but preview remained a broad, scanline-like column/low flame; rejected. v0.3 pivots to a particle plume: patchy continuous base ignition, rising particles with varied velocity/life, turbulent lateral drift, expanding/fading anisotropic blobs accumulated into an intensity buffer, then palette/alpha mapping. Preview is more broken and flame-like but still short/spiky at 48x88; not visually accepted, no Smali port.

Prototype ZIP: `WeaponEnchantmentFX_FireParticleSimulation_v0.3_Prototype.zip`; SHA-256 `719eaa7020f962a54ef5d6b3d7ec26aaff7c3a4b87f053924c1758824065feb5`. Python-only; NumPy/Pillow; deterministic seed.


## Fire particle simulation v0.4 (2026-12-01)
Continued particle-plume experiments. v0.4 increases particle density and makes ignition more distributed, adds a correlated wandering plume center, vertically anisotropic footprints, modest smoothing and a restrained palette to reduce v0.3 sparse speck appearance. Offline tests PASS: 16 phases, deterministic seed output, phase variation, expected 264x144 supersampled field. Preview is more coherent but still torch/stylized, not visually approved. ZIP `WeaponEnchantmentFX_FireParticleSimulation_v0.4_Prototype.zip`; SHA-256 `3093693b5acb2100cc4920479278c17b1fde11d5a0324a8c230b52b67461905c`. Python-only; no Smali port/game test.


## Noise-shaped flame prototype v0.9 (2026-12-01)
Continued and inspected the earlier Stage16 generator embedded in `ProceduralWeaponFX_Stage16_InGameFlameTest_v4.zip`. Its multi-scale coherent noise, tapered body, separate tongue sway and hot core produced a visibly better shape than the recent cellular/particle attempts. Adapted this model to 48x88 target via 144x264 render and downsample, with six phased tongues, multi-scale noise, center drift, core/palette, 16 phases.

Prototype ZIP: `WeaponEnchantmentFX_FireGenerator_v0.8_NoiseShape.zip` (artifact version label v0.8 in filename; project iteration called v0.9 to avoid confusion with earlier v0.8 geometry prototype). SHA-256 `add53a8196048bb4d37a7c457850f04fee1ae6185c7dc69ebfeba13586a73585`. ZIP CRC PASS; 22 entries; Python-only preview, not Smali/APK/game-tested. Preview looks more flame-like but still stylized and not user-approved. Important: v0.5 field advection, v0.6 noise plume and v0.7 cell experiment were rejected internally due to thin horizontal bands/weak flame shape; no patch produced from those.


## Noise-shape iterations v0.9-v1.2 (2026-12-01)
Continued offline iteration on the Stage16 noise model. v0.9 introduced uneven body/noise, 4 lobes and side branches; result became blob/smoke-like. v1.0 reduced fuzz and increased core/contrast; still narrow column. v1.1 reduced to 3 main lobes and broadened base; still torch-like. v1.2 broadened the body envelope further; still not visually accepted. Comparative ZIP `WeaponEnchantmentFX_NoiseShape_Compare_v0.9-v1.2.zip`, SHA-256 `bc37cba13eb5a5c098a236d2a3d5de1a6179b036322f022244fbe4c78345ce91`. Offline previews and Python scripts included. No Smali/APK integration. Conclusion: the current noise-shape approach is plateauing; pause parameter tweaking and research other silhouettes/target aspect or source flame assets.


## v0.9d corrected-orientation noise flame (2026-12-01)
Inspected v0.9 contact sheets and found coordinate-orientation mistakes in the attempted widened body/tongues: y=0 is top and y=1 is bottom. Earlier v0.9a/b drafts therefore inverted taper and/or core placement. v0.9d corrected mask/body taper and heat palette/core orientation. Preview is more readable as a flame than v0.8, with broad lower body, four irregular tongues, multi-scale noise, hot yellow lower core and red upper tips. Still stylized, not approved for runtime port.

ZIP `WeaponEnchantmentFX_FireGenerator_v0.9d_NoiseShape.zip`; SHA-256 `fe7f3d5713992d3340f150494016283b79dc7cd9cd8884b727b9abda677aed42`; size 192,373 bytes; ZIP test PASS, 5 files. Python determinism check PASS (same phase identical; adjacent phase differs; 48x88 output). Python only; no Smali/APK/game test. Includes script, README, contact sheet, GIF, frame.
