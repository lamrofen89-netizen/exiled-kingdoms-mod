# Stage33 ProceduralFireRuntime Smali candidate v0.1 — 2026-12-01

## Baseline
User-provided current source: `EK ENB 3.0_src.zip` (5,035 entries). Active runtime Smali references missing class `net.fdgames.mod.weaponfx.procedural.ProceduralFireRuntime`.

## Candidate
Archive: `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.1.zip`
SHA-256: `f83c383d9fa160eb464ff74648d30b1d7099e2e5ab82b7792eb1ddf20d6b619b`
Contains only new Smali class in `smali_classes2` and README. No hook/gate changes.

Implementation: 48x88 RGBA8888 Pixmap/Texture, tapered pixel mask (narrow top, broad base) with animated center/tongue modulation, frame upload throttled to ~25 FPS, scaled centered Batch texture draw.

## Static checks
- Corrected radius gradient: narrow top (y=0), broad base (y=87); vertical color gradient updated.
- ZIP CRC: PASS
- duplicate labels: none
- unresolved branch labels: none
- max explicit local register: v13; method declares v16 locals
- API signatures checked against uploaded baseline: Pixmap ctor/drawPixel, Texture ctor/draw(Pixmap,II), Batch.draw(Texture,FFFF)

## Limitations
This is source-only candidate. No smali assembler/apktool available here; assembly, APK build, install, and in-game tests NOT performed. Do not treat as install-ready until assembler and APK checks pass. Static checks do not prove syntax/verification correctness.

## Gate logic
Reinspection confirms existing gates are correct: false master/fire toggles exit, and secondary path requires has_secondary_damage, positive amount, non-null Fire type. Earlier claims of inverted gates were false positives; leave gates unchanged.
