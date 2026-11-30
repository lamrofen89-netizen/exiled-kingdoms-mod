# WeaponEnchantmentFX Java Core

Pure Java selection/configuration core, intentionally independent of LibGDX and game API classes. This is the first source tranche for FX v0.1.

## Build and test

Requires a JDK (tested here with JDK 21):

```sh
javac -Xlint:all -d out $(find src test -name '*.java')
java -cp out net.fdgames.mod.weaponfx.WeaponEnchantmentFXCoreTest
```

Expected: `WeaponEnchantmentFXCoreTest: 10 PASS`.

## Current behavior
- Master switch defaults OFF.
- Fire sub-toggle defaults ON.
- Fire selects already-loaded GameAssets.s animation index 12 (`fire_small`).
- Other damage types intentionally return no effect; their strips/placement need separate calibration.
- This core does not yet draw, classify game actors, access GameAssets, or write logs. Those are bridge/runtime responsibilities.
- Source only. Java-to-DEX conversion and runtime integration are not yet verified.
