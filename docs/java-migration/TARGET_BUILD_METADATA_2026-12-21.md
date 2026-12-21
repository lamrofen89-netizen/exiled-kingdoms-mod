# Target Build Metadata — 2026-12-21

Extracted from `EK ENB 3.0_src_new.zip`:

| Property | Value |
|---|---|
| APK filename | `EK ENB 3.0_src.apk` |
| Package | `net.enb.mod` |
| Version name / code | `3.0 / 3` |
| minSdkVersion | `16` |
| targetSdkVersion | `29` |
| compileSdkVersion metadata | `37` |
| Apktool M | `2.4.0-261014` |
| Launcher activity | `net.fdgames.ek.android.MainActivity` |
| Orientation | `sensorLandscape` |

## Build implications

- The D8 `--min-api 23` argument used in the Termux smoke test is not a production decision.
- Termux currently has Android SDK platforms API 35 and 36, while the decoded manifest records compileSdk 37. Check API-specific references before choosing the compile-time platform.
- The archive contains decoded `res/` and `unknown/` content but no `resources.arsc`, `assets/`, or complete APK container. It is suitable for source/API analysis, not a complete APK rebuild input.
