# Stage30 Runtime-first follow-up — current baseline audit
Date: 2026-12-01
Branch: `weapon-enchantment-fx`

## Source
User supplied `EK ENB 3.0_src.zip`, 5,035 ZIP entries. Python inspection confirmed current runtime classes and Character hook are already present in this baseline.

## Verified baseline facts
- `Character.a(Batch)` contains one runtime call at the method tail, after normal render/color restore.
- Hook passes actor, Batch, scale, actor X anchor, actor Y anchor, stateRelativeTime.
- Runtime helper is Player-only.
- Master toggle defaults OFF; Fire toggle defaults ON.
- Fire classification accepts primary Fire, and a secondary Fire path is present.
- Core Fire uses `GameAssets.s[12]` = `fire_small`.
- Glow uses `GameAssets.s[14]` = `fire_medium`.
- Settings checkbox wiring exists in `smali/e/a/d/k1.smali`.
- Logger class exists under runtime package.

## Critical review and patch
Previous static audit findings are confirmed in the uploaded baseline runtime helper. The glow routine has a register collision: calculated X is overwritten by packed Batch color and the packed value is then used as draw X and color restoration. Glow also lacks robust color restoration around draw exceptions.

Prepared a source patch:
`WeaponEnchantmentFX_Stage30_FireOnly_RuntimeFix_v0.1.zip`
- Changed file only: `WeaponEnchantmentFXSmaliRuntime.smali`
- Active glow call removed; initial runtime test is core fire only.
- Dormant glow method's X/color register collision corrected and best-effort exception-safe restoration added.
- Follow-up Python review corrected the patched coordinate arithmetic to use low local registers only.
- Character hook, settings, logger, assets, and other classes are unchanged.

ZIP CRC: PASS.
SHA-256: `a553619df105360bb291539c898b45a484aca873fa53edbf4c6b7a4b664d1a9b`

## Static validation
Python checks PASS:
- Active glow call removed from draw path.
- Fire index 12 retained.
- Master gate and Player gate retained.
- Secondary Fire classification retained.
- Packed Batch color captured for core draw.
- Glow X and packed-color storage no longer collide; arithmetic uses low local registers.

## Remaining
No Smali assembly, APK build, install, or in-game test. The hook remains actor-relative, not weapon-transform calibrated. Next gate is user-side assembly/build with Apktool M; after build, test Fire weapon on hero with master ON/OFF, idle, walking, and all 8 facings. Do not claim runtime success until observed.
