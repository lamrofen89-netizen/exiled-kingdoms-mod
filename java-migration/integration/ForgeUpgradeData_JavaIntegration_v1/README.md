# ForgeUpgradeData Java integration candidate v1

**Base source SHA-256:** `667667ee2147d11895c771d87472844435d4bf0f0ea0216c164738796c4f77ad`

This candidate keeps the existing public Smali API but delegates `getLevel`, `setLevel`, `clearLevel`, and `getArmorLevel` to Java core in an added DEX. It is an integration candidate, not game-tested.

The Java adapter directly calls the verified current Smali ItemStatusManager API signatures. The compile-only stub is not to be packaged. The D8 batch script produces `classes4.dex` to avoid overwriting existing dex files.

Static validation: current archive CRC passed; exact ItemStatusManager method signatures checked; Java core and adapter compiled against the stub; core and adapter linkage tests passed.

Not performed: D8, APK build/injection, install, runtime testing. Follow the build and test instructions in the included README before installation.

## Patch layout and D8 command

The Smali replacement is rooted at `smali/net/fdgames/mod/ForgeUpgradeData.smali`; extract the ZIP at the Apktool project root. The D8 script is in `build/build_classes4.bat` and expects Java source/stub folders at candidate root under `java/`.

On Windows, from the candidate folder, run:
```bat
build\build_classes4.bat "C:\\Android\\Sdk\\build-tools\\VERSION\\d8.bat"
```
The script writes `build\\out\\classes4.dex`. Inject that file into the rebuilt APK as `classes4.dex`, after verifying the APK does not already contain that DEX name. Do not install until the Java DEX is present alongside the Smali delegate.
