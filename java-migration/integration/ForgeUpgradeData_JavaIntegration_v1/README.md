# ForgeUpgradeData Java integration candidate v1

**Base source SHA-256:** `667667ee2147d11895c771d87472844435d4bf0f0ea0216c164738796c4f77ad`

This candidate keeps the existing public Smali API but delegates `getLevel`, `setLevel`, `clearLevel`, and `getArmorLevel` to Java core in an added DEX. It is an integration candidate, not game-tested.

The Java adapter directly calls the verified current Smali ItemStatusManager API signatures. The compile-only stub is not to be packaged. The D8 batch script produces `classes4.dex` to avoid overwriting existing dex files.

Static validation: current archive CRC passed; exact ItemStatusManager method signatures checked; Java core and adapter compiled against the stub; core and adapter linkage tests passed.

Not performed: D8, APK build/injection, install, runtime testing. Follow the build and test instructions in the included README before installation.