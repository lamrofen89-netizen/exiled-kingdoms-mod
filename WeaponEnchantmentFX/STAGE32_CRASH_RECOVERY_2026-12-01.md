# Stage32 Crash Recovery — 2026-12-01

## Crash diagnosis
Crash log: `crash_1796141919067.txt`.
Exception: `NoClassDefFoundError` / `ClassNotFoundException` for `net.fdgames.mod.weaponfx.procedural.ProceduralFireRuntime`, called from `WeaponEnchantmentFXSmaliRuntime.draw` in the render loop.

## Root cause
Stage32 changed the active Smali branch to invoke the Java runtime bridge, but the bridge was not included in the game's DEX. The ZIP had Java source only, not a compiled/merged class. This was an integration packaging failure, not a procedural algorithm failure.

## Recovery patch
`WeaponEnchantmentFX_Stage32_CrashRecovery_v0.1.zip` restores the Stage30 Fire-only runtime Smali and removes the unresolved Java bridge call. It contains only the replacement Smali and README.
SHA-256: `6fddcd9ff3a328e4b80408d8d823856af6c01237615fe97eece3b457163ce5f9`

## Verification
- Crash stack directly identifies missing bridge class.
- Compared Stage30 runtime file: no `ProceduralFireRuntime` reference.
- Confirmed local environment has no `apktool`, `smali`, or `d8` executable available; no APK assembly/build was performed.

## Stage33 rule
Before Smali references a Java bridge: compile Java against the exact game's libGDX classpath, D8 to dex, merge into a verified dex location, inspect that the class descriptor is present, and only then wire Smali. No source-only bridge calls in runtime patches.
