# WeaponEnchantmentFX Java Core + Runtime Bridge

Source-only first implementation tranche for FX v0.1. The selector/configuration core is game-independent. The runtime renderer bridge uses verified game descriptors and LibGDX APIs, but is compiled here against **test-only stubs** matching those signatures.

## Build and tests (JDK 21)

Compile source, tests, and test-only API stubs:

```sh
javac -Xlint:all -d out $(find src test-stubs test -name '*.java')
java -cp out net.fdgames.mod.weaponfx.WeaponEnchantmentFXCoreTest
java -cp out net.fdgames.mod.weaponfx.runtime.WeaponEnchantmentFXRuntimeTest
```

Verified in this environment: Core **10 PASS**, Runtime Bridge gate/draw geometry **3 PASS** (compiled with test-only stubs).

**Important:** `test-stubs/` is compile/test scaffolding only. Never include these stub classes in APK/DEX output. Java-to-DEX conversion, exact game-class linkage, Smali hook, APK integration and in-game rendering are not yet verified. The test stubs now model the actual nested `Damage.DamageType` class descriptor.

## Current behavior
- Master switch defaults OFF; Fire sub-toggle defaults ON.
- Fire selects existing animation strip index 12 (`fire_small`).
- Runtime gate requires actor to be `Final.Player`; NPC/companions are excluded.
- Classification reads `Character.sheet.L().damageType`, i.e. primary weapon damage type, not additional damage bonus.
- Runtime bridge uses existing `GameAssets.s[index].animation.getKeyFrame(time)` and draws one centered frame at the caller-provided anchor.
- Fire X/Y offsets are isolated public calibration values, initially zero.
- Other damage types intentionally produce no overlay yet.
- FX exceptions are caught so the cosmetic bridge cannot propagate an exception into vanilla rendering. First failure is logged once. Low-volume logger appends to `Download/Log_ek/WeaponEnchantmentFX_log.txt` on classification changes and first render exception; never per-frame.
