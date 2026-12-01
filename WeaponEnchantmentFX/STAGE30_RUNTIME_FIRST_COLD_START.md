# Stage30 Runtime-first Cold Start
Date: 2026-12-01
Branch: weapon-enchantment-fx

## Goal
User decided to stop spending time on offline flame geometry until runtime feasibility is proven. First target is visible Fire overlay in-game, even if rough.

## Current baseline
Uploaded `EK ENB 3.0_src.zip` inspected with Python (5,035 ZIP entries).
- Existing hook in `Character.a(Batch)` at method tail.
- Existing runtime helper and settings/logger classes present.
- Player-only gate.
- Master toggle defaults OFF; Fire toggle ON.
- Primary Fire and secondary Fire classification.
- Core `fire_small`: GameAssets.s[12].
- Glow `fire_medium`: GameAssets.s[14].
- Settings checkbox wiring found in `smali/e/a/d/k1.smali`.

## Patch prepared
`WeaponEnchantmentFX_Stage30_FireOnly_RuntimeFix_v0.1.zip`
Only changed file: `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXSmaliRuntime.smali`.
- Active glow removed from first test path (core fire only).
- Dormant glow method's X/packed-color register collision corrected; best-effort color restoration added.
- Follow-up Python review corrected coordinate arithmetic to use low locals.
- No other Smali files changed.

ZIP CRC PASS. SHA-256 `a553619df105360bb291539c898b45a484aca873fa53edbf4c6b7a4b664d1a9b`.

## Static checks
Python structural checks pass for glow removal, Fire index, Player/master gates, secondary Fire route, packed-color capture, and low-local coordinate arithmetic.

## Not verified
No Smali assembly, APK build, install, or in-game test. Actor-relative placement is not yet a true weapon transform.

## Next
Build in the user's Apktool M toolchain. Test hero with Fire weapon: master OFF/ON, idle, movement, 8 facings. Capture screenshots and `WeaponEnchantmentFX_log.txt`. Add glow only after the core overlay is proven.


## Stage31 continuation — Procedural Fire Core (2026-12-01)
Stage30 in-game sprite test was confirmed working by user video. This only proves the render hook can draw an overlay; it is not the final procedural fire and its position is actor-relative, not weapon-transform calibrated. Stop further sprite geometry tuning.

Stage31 created an offline pure-Java generator:
- `ProceduralFireCore.java`, dependency-free, 48x88 RGBA frame output (0xRRGGBBAA).
- Tapered flame envelope, animated center drift, multi-frequency edge turbulence, tongue modulation, outer alpha and inner hot core.
- Java compile and smoke test PASS (dimensions, non-empty, temporal change).
- Python preview mirror generated contact sheet/sample. Offline only.

Package: `WeaponEnchantmentFX_Stage31_ProceduralFireCore_v0.1.zip`
SHA-256: `d230e59361d3b8bdbbfc5405e055bfd1b2e1568838d884251a8fa26ea8df25bb`
Report: `WeaponEnchantmentFX/STAGE31_PROCEDURAL_FIRE_CORE_2026-12-01.md`

Not yet: Smali bridge, Pixmap/Texture creation, runtime mask sampling, weapon anchor, APK build/install/in-game test. Stage32 should implement the smallest Pixmap RGBA8888 -> Texture cache -> Batch draw bridge, rate-limited, and test procedural output separately. Do not return to sprite geometry tuning.


## Stage32 continuation — Procedural Runtime Bridge (2026-12-01)
Stage32 source patch routes Fire classification to Stage31 algorithm-generated RGBA, bypassing native Fire sprite rendering in active path.

New Java bridge `ProceduralFireRuntime.java`: Pixmap RGBA8888; cached Texture; generated texture update every >=40ms; Batch.draw(Texture); packed color restored in finally. Stage31 `ProceduralFireCore.java` included unchanged.
Modified runtime Smali: low-register v0-v3 bridge call after Fire classification; existing gates/classification retained; returns instead of native sprite path. Actor-relative anchor only.

Baseline exact APIs verified: Pixmap ctor/drawPixel; Texture(Pixmap)/draw(Pixmap,int,int); Batch getPackedColor/setColor/draw(Texture,float,float,float,float).

Tests: Stage31 javac + smoke test PASS; static Smali checks PASS (bridge, low regs, retained gates/classification, unique labels).

Patch: `WeaponEnchantmentFX_Stage32_ProceduralRuntimeBridge_v0.1.zip`
SHA-256: `ecdf03a2b11549b90544a4cb9d23fff51f1ad7f60353ffd9821bc14fa6cd06be`

Not verified: bridge Java compile with GDX classpath, D8, Smali assembly, APK build/install/in-game. Test only after user/toolchain builds it. Next: compile/merge Java bridge, build, test generated flame with toggle, idle/movement/facings. Do not return to sprite geometry.


## Stage32 crash and recovery (2026-12-01)
User reported crash after Stage32 patch. Exact crash log `crash_1796141919067.txt` shows `NoClassDefFoundError` / `ClassNotFoundException` for `net.fdgames.mod.weaponfx.procedural.ProceduralFireRuntime`, called by `WeaponEnchantmentFXSmaliRuntime.draw` in the render loop.

Root cause: Smali bridge call was added, but Java bridge was not compiled/D8-merged into the APK. Source-only Java in patch is not runtime-visible.

Recovery archive: `WeaponEnchantmentFX_Stage32_CrashRecovery_v0.1.zip`, SHA-256 `6fddcd9ff3a328e4b80408d8d823856af6c01237615fe97eece3b457163ce5f9`. It restores Stage30 Fire-only Smali, no procedural Java reference. Only one Smali replacement + README.

No local apktool/smali/d8 executables detected, so assembly/build/install not verified.

Stage33 must: compile Java against exact GDX/game classpath; D8; merge dex; verify class descriptor in dex; then and only then introduce Smali call. Never ship a source-only Java bridge referenced by active Smali.
Report: `WeaponEnchantmentFX/STAGE32_CRASH_RECOVERY_2026-12-01.md`.


## Stage33 audit correction
Earlier note about master/fire and secondary Fire gates being inverted was a false positive. Actual conditions correctly require masterEnabled=true, fireEnabled=true, and for secondary path has_secondary_damage=true with positive secondary_Damage and Fire secondary type. Do not modify these gates.
Recovery archive verified against uploaded baseline: CRC valid; one runtime Smali + README; zero ProceduralFireRuntime refs; native sprite path retained. Runtime Smali SHA-256 `6951a6b36624e338792089dfb054832d3c0029a086f573c00f11f5207ca4538c`. Assembly/APK build not performed.
Correction report: `WeaponEnchantmentFX/STAGE33_AUDIT_CORRECTION_2026-12-01.md`.


## Stage33 procedural Smali candidate (2026-12-01)
Candidate ZIP: `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.1.zip`, SHA-256 `f83c383d9fa160eb464ff74648d30b1d7099e2e5ab82b7792eb1ddf20d6b619b`. Adds new `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali` only; no hook/gate changes. 48x88 RGBA Pixmap/Texture, tapered animated pixel mask (narrow top, broad base), upload throttle 25fps, scaled centered Batch draw.

Static checks: archive CRC PASS; duplicate labels none; unresolved branches none; max explicit local v13 with 16 locals declared. GDX signatures checked against current uploaded baseline. Not assembled or APK-built: assembler/apktool absent. Treat as candidate only, do not install until assembled and verified.

Gate audit: master/fire gates and secondary Fire checks are correct. Prior inversion claims were false positives; leave logic unchanged.
Report: `WeaponEnchantmentFX/STAGE33_PROCEDURAL_RUNTIME_SMALI_CANDIDATE_2026-12-01.md`.


## Apktool M register error and corrected candidate v0.2
User's Apktool M 2.4.0-261120 build reported `Invalid register: v16` in ProceduralFireRuntime.smali. v0.1 used `.locals 16`; parameter aliases mapped above v15. The intermediate .locals 14 version was not guaranteed safe. Corrected candidate v0.2 uses `.locals 12` (16 total registers, p0-p3 mapped v12-v15), and loop variables use v11/v8. ZIP CRC PASS; explicit local max in draw v11; no v12+ explicit references. SHA-256 `51e7a95cdac843a1c738b18ead61cb68737626c59f02e854988e7f7c95e666d0`. Try candidate `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.2_registersafe.zip`; still source-only and not assembled in this environment.


## Stage33 v0.2 VerifyError / v0.3 fix
User crash log reports VerifyError: v7 Float but expected Texture in `ProceduralFireRuntime.draw`. Cause: Batch.draw(Texture,FFFF) invoke range omitted Texture argument, passing Batch + 4 floats. v0.3 fixes invoke range to `{v6 .. v11}` with v6 Batch, v7 Texture, v8 x, v9 y, v10 width, v11 height. ZIP `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.3_drawfix.zip`, SHA-256 `992c7bb5a5c68287b4320378d592501f2aa551a0382d7d0ea397274b92d44aed`. ZIP CRC pass; explicit max register v11. Not assembled/APK built locally.


## Stage33 v0.4 and v0.5 (2026-12-01)
User corrected interpretation: v0.3 looked static; after v0.4 Pixmap transparent-clear patch, visible edge motion appeared. Confirmed baseline Pixmap methods `setColor(I)`, `fill()`, `drawPixel(III)`.

v0.4 candidate ZIP CRC passed. v0.5 candidate fixes scanline center drift (`frame+y` to frame-only phase) to target staircase silhouette while preserving whole-flame animation. Candidate ZIP SHA-256 `d47c9c0e7141b8c4798d0e10e971ca897db57ee8e83284eaa7f3c6cb16bf5b14`. Source-only; assembly/APK/game test pending.


## Generator v0.6 prototype (2026-12-01)
Video confirms v0.5 still has a cone/block silhouette; it is not a visual success. Offline Python prototype v0.6 preserves 48x88 RGBA and proposes a connected lower body plus three independently animated tongues (different heights/offsets/oscillation), deterministic frame-index phase, warm palette, transparent edges. Prototype ZIP SHA-256 `7df871e6774add5b06bc37e7cfc8f973936f9d3001440b6defea7bd1a8ab48de`. This is Python preview only, not Smali, not assembled, not game-tested. Next port geometry to low-register-safe Smali helpers and retain texture cache/clear path. Report: `STAGE33_PROCEDURAL_FIRE_GENERATOR_V06_2026-12-01.md`.


## v0.6 Smali port candidate (2026-12-01)
Ported a simplified integer tongue mask into existing ProceduralFireRuntime Smali: lower body from y=22, expanding base, three separate tongue helper calls with different centers/top thresholds/widths, deterministic 16-phase animation. Only colorAt() replaced and tongueAlpha() added. Existing Pixmap clear, Texture cache/update, Batch draw, hooks/gates unchanged.

Candidate ZIP `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.6_tongues.zip`, SHA-256 `5f32e11800633d8044497771fe22d8932d7c4c4019e10653283453617b55d924`. Static ZIP CRC/labels/branch targets/register bounds pass. Offline mirror preview exists, but not assembled or APK/game-tested. Report: `STAGE33_PROCEDURAL_FIRE_SMALI_V06_2026-12-01.md`.


## v0.6 Smali build error and v0.6.1 fix (2026-12-01)
Apktool M rejected candidate v0.6: `Invalid register count: 6. Must be between 0 and 5, inclusive.` Cause: three non-range `invoke-static` calls to six-parameter tongueAlpha. Corrected to `invoke-static/range {v1 .. v6}` in v0.6.1. ZIP CRC PASS; three range calls verified. Patch SHA-256 `48cb81fa0d2efc5e3909165331ecc213e9958bfcd3dda1cbae3037dd2dc36c4e`. Build not performed here; user should retry.


## v0.6.1 visual rejection and v0.7 prototype (2026-12-01)
User video: v0.6.1 remains a trapezoid/cone, tongues do not separate, color muddy. Reject v0.6 visual design. Static review found broad body overlaps tongue masks and tongueAlpha is nearly constant opaque within shape.

Offline v0.7 prototype: lower-only body + three independent tapered tongues, softer silhouette alpha and hot inner core, 16 deterministic phases. ZIP SHA-256 `234ea0b35edc6404b05cb9f288c7692736ce63c0ef578f853d96cb9af460c908`. Python preview only; not Smali/APK. Next inspect silhouette before porting.


## Procedural generator v0.8 (2026-12-01)
Reviewed v0.7 contact sheet; it remained spiky/stylized, so continued offline Python iteration. v0.8 changes body envelope and tongue geometry: irregular tapered lower body, phase wobble, four curved tongues, alpha union, inner hot channel. Fixed body-fade and tongue-tip-fade direction bugs. Preview is more connected and animated but remains stylized; not yet approved for Smali port. ZIP SHA-256 `7be93e8ba8253ac07860c61f32b3353f3b5bde967d485db1c3b1832b6fcb344b`. Validation PASS: 48x88 RGBA, deterministic repeat, phase variation, nonempty alpha. Python prototype only, no game test. Report details appended to Stage33 v0.6 report.


## Fire-cell simulation v0.1 experiment (2026-12-01)
User approved trying a fundamentally different generator. First Python prototype uses 96x176 heat grid, 48x88 output, bottom ignition, upward convection, lateral diffusion/drift, cooling and seeded turbulence. ZIP SHA-256 `d6cf8603d37ef92b488795528a1583d6a3a8072ae85ae4acd722b44a63db2795`. Preview still broad-column shaped, rejected as visual result. Python experiment only; no Smali or game integration. Continue iterating heat model before any port.


## Fire generator experiments v0.2/v0.3 (2026-12-01)
After v0.1 broad column, v0.2 heat-cell update still looked scanline/column-like and was rejected. v0.3 particle plume: patchy ignition base, rising particles, velocity/lifetime variance, lateral turbulence, expanding/fading anisotropic footprints and intensity-buffer palette. Preview more flame-like but still short/spiky; not accepted, no Smali port. ZIP SHA-256 `719eaa7020f962a54ef5d6b3d7ec26aaff7c3a4b87f053924c1758824065feb5`.


## Fire particle simulation v0.4 (2026-12-01)
Python-only iteration improves v0.3 sparse-speck result: distributed ignition, correlated plume-center wander, varied particle rise/life, vertical footprint, modest smoothing, restrained palette. Offline validation PASS (16 frames, deterministic same seed, phase variation). Still stylized/torch-like, not accepted for Smali. ZIP SHA-256 `3093693b5acb2100cc4920479278c17b1fde11d5a0324a8c230b52b67461905c`. Report appended to Stage33.


## Noise-shaped flame candidate (research iteration v0.9; artifact filename v0.8) (2026-12-01)
Inspected prior Stage16 generator source: coherent multi-scale noise + tapered body + moving separate tongues + hot core. Adapted to target 48x88 with 144x264 internal render, 16 deterministic phases, 6 tongues and palette/core. This preview is better than cellular/particle variants but not user-approved, no Smali port. ZIP SHA-256 `add53a8196048bb4d37a7c457850f04fee1ae6185c7dc69ebfeba13586a73585`; CRC PASS, 22 entries. Prior v0.5/v0.6/v0.7 field/cell attempts rejected due horizontal band/weak flame artifacts. See Stage33 report.


## Noise-shape iterations v0.9-v1.2 (2026-12-01)
Further offline iterations on Stage16 noise model: v0.9 uneven/noisy body and branch side tongues became blob/smoke-like; v1.0 contrast/core improved but remained narrow; v1.1 three lobes/base widened; v1.2 wider body still torch-like. None accepted or ported. Comparative archive SHA-256 `bc37cba13eb5a5c098a236d2a3d5de1a6179b036322f022244fbe4c78345ce91`. Conclusion: stop blind parameter tuning of this model; research target proportions or original/source assets. Report updated.


## Flamberg weapon-aligned prototype target (2026-12-01)
Prior mask analysis contact sheets show candidate atlases `female_mainhand_zweihander.png` and `female_mainhand_zweihander2.png` (contact sheet 03). This is a plausible two-handed/wavy-blade source for a flamberg-like weapon, but exact item name-to-atlas mapping is not verified. Current workspace contains contact sheets and analysis outputs only; the original graphics atlas PNGs are missing, and Stage0 analyzer archive copy is truncated/corrupt. ENB source ZIP search did not find literal Flamberg/Flamberge name.

Do not infer exact mask from low-resolution contact sheet. Need original graphics/assets archive or the two atlas PNGs to crop real frames and alpha masks. Planned test once source restored: extract idle/attack frames, select sword mask, skeleton/axis, build weapon-local flame strips around blade (not a vertical column), 3-5 small hot zones, edge leakage and sparse particles; render at actual game sprite size before runtime port.
