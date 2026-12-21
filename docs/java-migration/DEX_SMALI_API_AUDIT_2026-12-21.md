# DEX / Smali API Audit — 2026-12-21

## Exact target pair

- Source archive: `EK ENB 3.0_src_new.zip`
- Source archive SHA-256: `8368f49ffb03d38ba121ca8d27edd3a3b043ccf98793e89f4a5dc062c85bb0bb`
- `classes.dex`: DEX 035, 4,655,320 bytes, 4,840 class definitions, SHA-256 `dba98e2510680aee4eb86188d98934de99b90e50cd78bc30689596e95b9ed7ac`
- `classes2.dex`: DEX 035, 24,156 bytes, 39 class definitions, SHA-256 `0f628a5b62daf0dd215c5b411337da9f3a8467803f86fd86d842d8880fda79e7`

## Class descriptor parity

| Check | Result |
|---|---:|
| DEX class definitions, combined | 4,879 |
| Smali class declarations | 4,879 |
| Exact descriptor intersection | 4,879 |
| DEX-only descriptors | 0 |
| Smali-only descriptors | 0 |
| Duplicate descriptors between DEX files | 0 |
| `net.fdgames.mod` classes | 228 |

All descriptors were extracted from the DEX class/type/string tables and compared with each Smali `.class` directive. The parser handles `.class` lines both with and without access flags. This corrects the earlier incomplete regex pass.

## Decoded project metadata

- 5,646 ZIP entries; 5,282 files; 39,395,414 bytes uncompressed.
- 4,879 `.smali`, 312 `.xml`, 64 `.png`, 4 `.so`, plus properties/GLSL/font/signature files.
- Contains decoded `AndroidManifest.xml`, `original/AndroidManifest.xml`, and `apktool.json`.
- Does not contain `resources.arsc`, `assets/`, or `apktool.yml`.
- `apktool.json`: source APK `EK ENB 3.0_src.apk`, version 3.0 / code 3, minSdk 16, targetSdk 29, Apktool M 2.4.0-261014.
- Manifest package: `net.enb.mod`; compileSdk metadata: 37; launcher: `net.fdgames.ek.android.MainActivity`.

## Termux toolchain evidence

User-executed tests on HONOR MTN-NX1 / Android 17 / API 37:

- OpenJDK 21.0.11 `java -version` works, but `javac` aborts with `ProtoLogNative` native-registration error.
- OpenJDK 25.0.3 `javac` and `java` work.
- `javac --release 8` produced class-file major version 52.
- Build Tools path: `$ANDROID_HOME/build-tools/37.0.0/d8`; reports `D8 9.2.4-dev`.
- D8 successfully converted the probe class to DEX 035 (764 bytes) with `--min-api 23`.
- SDK platforms installed: API 35 and API 36.

Important: `--min-api 23` was only a smoke-test argument, not the production setting. Target metadata says minSdk 16 / targetSdk 29 / compileSdk 37. APK integration and on-device class loading have not been tested.

## Next technical stage

1. Build a compile-time API representation from exact target descriptors.
2. Validate nested classes, enums, access flags, overloads, and platform/library dependencies before generating Java stubs.
3. Compile a minimal Java class against real target API signatures, then D8 it.
4. Determine controlled multidex insertion and duplicate-class checks.
5. Only then create the permanent Java Foundation module.
