# WeaponEnchantmentFX Smali Runtime Draft v0.1

## Why this tranche
The current environment has Java/Javac but no D8, dx, smali, apktool, or Android SDK toolchain. The existing repo audit confirms Java helpers are used in classes2 but does not document exact DEX conversion commands. To keep progress moving without falsely claiming Java-to-DEX, a narrow Smali runtime draft was prepared as an alternate integration path.

## Files in draft ZIP
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXSmaliRuntime.smali`: static render helper, master toggle defaults OFF, Fire toggle defaults ON, hero-only gate, Fire DamageType ordinal 1, animation index 12 (`fire_small`), frame draw through existing Batch.
- `smali/net/fdgames/GameEntities/Character.smali`: hook inserted immediately before the final return in `Character.a(Batch)`, after vanilla Batch color restoration. Hook passes size, actor x-anchor (`v()+A0()`), y-anchor (`w()-8*size`), and stateRelativeTime.
- `README_DRAFT.txt`: limitations.

## Baseline checks
- Current baseline archive: `EK ENB 3.0_src(20261130-144338).zip`.
- Verified exact `Character.a(Batch)` descriptor and `.locals 14`; one final return.
- Verified `Character.size:F`, private `Character.A0()I`, `MapSprite.v()I`, `MapSprite.w()I`, `MapActor.stateRelativeTime:F`, `Character.sheet`, `CharacterSheet.L()WeaponStats`, `WeaponStats.damageType`, nested enum descriptor and enum ordering. Fire ordinal is 1.
- Verified `GameAssets.s` array and `EffectAnimation.animation`; selected index 12 corresponds to `fire_small` from prior asset/runtime audit.
- Python ZIP CRC and structural assertions PASS. Hook insertion count exactly 1; method has final return.

## Important limits
- This is **draft source**, not an assembled or installable patch. Smali assembler validation and APK build were not possible in this environment.
- Runtime placement is actor-centered/anchor-based, not hand-accurate. In-game calibration required.
- The draft uses simple static toggles; no settings UI yet. Master defaults OFF for safe install.
- It does not currently use the Java Core selector or Java file logger. Dedicated log integration is a later tranche.
- No gameplay values, weapon sprites, or damage logic changed.

## SHA-256
`WeaponEnchantmentFX_SmaliRuntime_Draft_v0.1.zip`: `c33b441bc82459fefcccdca5a6abb446b06fffcf4495ed80c96697bb158d127a`


## Correction: draft v0.1 invalid; v0.2 structural correction
A review of the exported v0.1 ZIP found that the hook had been inserted at the first `return-void` in the class, which was inside `<clinit>`, not in `Character.a(Batch)`. Do not install v0.1.

Draft v0.2 was regenerated from the current baseline using exact method descriptor selection. Python structural checks pass: exactly one hook in `Character.a(Batch)`, none in `<clinit>`, target method's final return used, ZIP CRC passes. v0.2 SHA-256: `14c37f4e2bb6a86ba49fa37066642f1c76b5a9ad0db0a46a636242dd99a8b26e`. Still no Smali assembly/APK validation, so v0.2 is not install-ready.


## v0.2 defect and v0.3 correction
- v0.2 null guards for seven object references were inverted and returned on non-null. Do not install v0.2.
- v0.3 fixes those null checks and keeps the array-size guard for effect index 12.
- Structural Python validation and ZIP CRC pass. Hook remains unique inside Character.a(Batch), before final return, and absent from <clinit>.
- v0.3 SHA-256: 89c2e40bb570e01fb4e6e778975917b103f6e65f32569c0ed87b8b9738296cc3.
- Still not assembled or APK-build-tested; not install-ready.


## v0.3 six-argument invoke defect; v0.4 correction
- v0.3 hook used six arguments with ordinary `invoke-static`, exceeding 35c's five-register limit. Do not install v0.3.
- v0.4 moves args to contiguous v8-v13 and uses `invoke-static/range`. Character target method `.locals 14`, p0/p1 are v14/v15, so scratch range does not overlap parameters.
- Python checks PASS: ZIP CRC, exact target method hook uniqueness, no hook in class initializer, invoke-static/range registers and target locals.
- SHA-256: `64419c954c587c5b4c10fe0b47dff5d1e48c73ed031870d9cedd23e81eb39816`.
- No Smali assembly/APK build yet; v0.4 not install-ready.


## v0.4 high-register defect and v0.5 correction
- Review found that `.locals 16` places incoming parameters p0-p5 in v16-v21. The helper used some high p-registers directly in instruction families with restricted register encodings. v0.4 is invalid-risk and must not be installed.
- v0.5 copies p0-p5 into v0-v5 immediately with `move-object/from16` and `move/from16`; constrained instructions then operate on low registers. Reworked register allocation to retain 16 locals without direct high-register operands in constrained instructions.
- Python checks PASS: ZIP CRC; parameter-copy ordering; constrained-op high-parameter scan; exact hook uniqueness; range call; Fire enum ordinal; effect array index guard.
- SHA-256: `5c06bd84947bac98c4d5338b33b4171cf9744aa8a403926b52e541195c9b9a97`.
- **Not assembled/APK-built/game-tested. v0.5 remains draft and not install-ready.**


## v0.5 defect: Batch.draw invoke encoding; v0.6 correction
- Further audit found the helper's `Batch.draw(TextureRegion,FFFF)` call used six register operands (receiver plus five arguments) with ordinary `invoke-interface`, exceeding 35c's five-register limit.
- v0.6 copies receiver and arguments into contiguous low registers v0-v5 and uses `invoke-interface/range {v0 .. v5}`.
- Python checks PASS: ZIP CRC; exactly one draw range call; no oversized ordinary invoke-interface register list; prior high-parameter checks and hook uniqueness retained.
- v0.6 SHA-256: `a408da8edf5d6abf5a0089f4a55b543826c1129cffc33cf31868a52baef7cff4`.
- **Not assembled/APK-built/game-tested; do not install.**


## v0.6 Batch color inheritance risk; v0.7 correction
- Audit found the v0.6 overlay drew using the incoming Batch color, which could tint the FX and potentially propagate unintended render color state. v0.6 is superseded; do not install.
- v0.7 reads packed Batch color, sets neutral white for the overlay, draws using the verified range invoke, then restores the original packed color.
- Baseline API signatures verified: Batch.getPackedColor()F, Batch.setColor(FFFF)V, Batch.setColor(F)V, and Batch.draw(TextureRegion;FFFF)V.
- Python checks: ZIP CRC PASS; helper branch labels PASS; color save/set/draw/restore sequence PASS; draw range invoke PASS; high register v17 removed from constrained operands. Character hook remains exactly once in the target render method.
- v0.7 SHA-256: `a3eaf282f0130408f72a4a34efba2545b92fa961fd4f6382b8f57bf76c0a244b`.
- Static review only. No Smali assembler/APK build/game test. Not install-ready.


## v0.7 color-state risk and v0.8 exception containment
- v0.7 neutralizes Batch color for FX and restores the packed color after drawing. Static checks passed, but the draw/restore sequence could still leak color if an exception occurred.
- v0.8 wraps set-white/draw/restore in a catch-all. The handler attempts packed-color restoration, has a nested catch if restoration also fails, and logs one render error per process.
- Added `WeaponEnchantmentFXLog.smali`: append-only UTF-8 output to `Download/Log_ek/WeaponEnchantmentFX_log.txt`; log-write failures are caught and sent to Android Log.e.
- Final v0.8 static validation: ZIP CRC PASS; helper labels PASS; `.locals 19` accommodates all referenced v0-v18 registers; catch ranges and handler labels present; dedicated logger class present.
- SHA-256: `783ced355049d19667c786f9538f293e52eb9bea8a7e3439daf966178490e5cc`.
- This is not assembled/APK-built/game-tested. Do not install.


## v0.9 early master gate
- Character render hook now tests `masterEnabled` before computing anchor, scale and animation time or calling the helper. OFF-by-default path jumps directly to return, minimizing render overhead.
- Static Python validation: ZIP CRC PASS; exactly one hook in exact target method, absent from class initializer; locals/register bounds pass; helper register max v18 fits `.locals 19`; master gate branch present.
- ZIP SHA-256: `b2d81ee5411705aeeed563ce9e4fce6d33b46c90d1da55f7512ebcb83e081669`.
- No assembly/APK/game validation; not install-ready.


## Candidate v1.0: deeper baseline/API/register audit
- Rechecked the v0.9 runtime helper and render hook against the supplied current baseline.
- Confirmed Fire enum ordinal is 1 and effect index 12 is `fire_small`.
- Verified API descriptors for `CharacterSheet.L()`, `WeaponStats.damageType`, `Enum.ordinal`, `Animation.getKeyFrame(F)`, TextureRegion dimensions, Batch color methods and draw.
- Register bounds pass: target render method `.locals 14`; injected hook uses only in-range locals. Helper `.locals 19`, max v18. Both multi-argument calls use range forms. No ordinary invoke with >5 register operands.
- ZIP CRC, helper/hook/logger label references, exact hook location and uniqueness pass.
- Candidate ZIP SHA-256: `e1f766b87f4ea38ba7320a2c5061c1c7b146bd4e8cb13e2467f435d36c3fa56a`.
- Candidate is ready for user-side Apktool M assembly attempt only. No assembly, APK build, install or game test was performed. FX position remains actor-relative and uncalibrated; settings UI absent; master toggle OFF by default.


## v1.0 build failure and v1.1 register correction
- Apktool M 2.4.0-261120 user build reported `Invalid register: v16. Must be between v0 and v15` for runtime and logger classes.
- Runtime used high registers in constrained instructions, not just range-capable operations. v1.1 reduces locals to 16, confines registers to v0-v15, places packed color in v13 and catch/error temporaries in v15.
- Logger locals reduced to 6 to keep parameter p0 at v6 and conservatively minimize register footprint.
- Python register scan: no v16+ refs in either new class; ZIP CRC PASS. SHA-256 `be0cd10efbe79c2c7b99f11eff21dd76fda86142a014c71b414ecfed6f2c5b0d`.
- v1.1 remains unassembled and untested; awaiting Apktool M retry.


## v1.1 Apktool M parser failure and v1.2 logger fix
- v1.1 failed only on `WeaponEnchantmentFXLog.smali` with null-reference parser error (`...n() on a null object reference`).
- Logger catch block syntax was nonconventional/malformed. v1.2 replaces the logger with baseline-style catch structure using `_0` labels and conventional `.catchall` directive placement.
- Logger register scan: only v0-v5; ZIP CRC PASS. SHA-256 `bcd0735fa026695280a60d9e7eabc68238852ec8bc9ac1b3ac28fc1306a9ba58`.
- v1.2 not yet assembled, APK-built, installed, or game-tested.


## v1.2 user build and safe-runtime smoke test PASS (2026-11-30)
- User confirms Apktool M build succeeds with v1.2 candidate.
- Main menu, save load, and gameplay smoke test all passed.
- This confirms integration and the master-OFF path only. Active FX rendering and placement are not yet tested.
- v1.2 ZIP SHA-256: `bcd0735fa026695280a60d9e7eabc68238852ec8bc9ac1b3ac28fc1306a9ba58`.
- Next tranche: create a controlled activation path and test Fire overlay visually. Keep master OFF by default; do not change gameplay logic.
