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


## User build feedback / register correction
Apktool M 2.4.0-261120 reported: `Invalid register: v16. Must be between v0 and v15, inclusive` in the candidate draw() method. Candidate v0.1 used `.locals 16`, causing p0-p3 to map beyond v15. The attempted intermediate .locals 14 was not sufficient guarantee.

Corrected candidate v0.2: `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.2_registersafe.zip`, SHA-256 `51e7a95cdac843a1c738b18ead61cb68737626c59f02e854988e7f7c95e666d0`. draw() now uses `.locals 12` (16 total registers incl. p0-p3); pixel loop uses v11 for x and v8 for width. Static check: max explicit local v11, no explicit v12+ references in draw, ZIP CRC passes. This directly addresses the reported register-range failure, but assembly has not been run here; user should try this candidate.


## v0.2 runtime crash: VerifyError and v0.3 fix
User log `crash_1796145720601.txt` reports VerifyError at `ProceduralFireRuntime.draw`: register v7 was Float but expected Texture. Root cause: invoke-interface/range for Batch.draw(Texture,FFFF) was passed only Batch + four float registers; Texture receiver argument was omitted from register list. v0.3 fixes range to six registers: v6=Batch, v7=Texture, v8=x, v9=y, v10=w, v11=h. Candidate ZIP `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.3_drawfix.zip`; SHA-256 `992c7bb5a5c68287b4320378d592501f2aa551a0382d7d0ea397274b92d44aed`; Smali SHA `767b6f8a99a58117151eb5656208c2c04a7a73fd9695f0b6b0fc8dfa67bf2d1e`. ZIP CRC passes, max explicit register v11. Assembly/APK build not performed locally.


## v0.4 runtime feedback and v0.5 smooth-center candidate (2026-12-01)
User reports that v0.3 appeared static, and after v0.4 Pixmap-clear patch, motion became visible along the effect edge. This corrects the earlier mistaken interpretation of the screenshot/video: v0.4 motion is specifically edge movement.

v0.4 adds transparent Pixmap clear via `setColor(0)` + `fill()` before rasterization. Baseline confirms `Pixmap.setColor(I)`, `fill()`, and `drawPixel(III)` exist. `drawPixel` forwards to Gdx2DPixmap.setPixel; `fill()` clears via Gdx2DPixmap.clear.

Static review identifies a likely cause of the strongly stair-stepped silhouette: center drift used `(frame + y) % 9`, shifting the flame center on every scanline. v0.5 candidate changes it to `frame % 9`, making the center drift frame-based rather than scanline-based. ZIP: `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.5_smoothcenter.zip`; SHA-256 `d47c9c0e7141b8c4798d0e10e971ca897db57ee8e83284eaa7f3c6cb16bf5b14`; class SHA `73dbef86d734b26996ea4a6b9a3fe2d269eab209b019ea211c4dd51b46483756`. ZIP CRC PASS; contents are only class + README. Not assembled or APK-tested locally.
