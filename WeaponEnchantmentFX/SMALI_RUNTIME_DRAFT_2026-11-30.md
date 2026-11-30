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
