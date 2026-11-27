

## Current source baseline and Java DEX preparation (2026-11-27)

The user's latest source archive was inspected: **4761 Smali files in `smali/` (classes.dex) and 18 in `smali_classes2/` (classes2.dex)**. The integrated `ItemManagerMoveSlotAdapter.smali` is currently in classes2.dex. This source archive does not establish the target APK's full DEX layout.

The Java source kit was updated:
- Standalone Java compile and tests: **7 checks PASS**.
- Added `build/test_java.bat`.
- Updated D8 build script to run tests first and invoke D8 through `com.android.tools.r8.D8`.
- D8 is still unavailable in this environment; no classes3.dex or APK has been generated.
- Current kit archive: `ItemManager_IMJA3_MoveSlot_JavaSource_DexBuildKit_v2.zip`.
- ZIP integrity: PASS.
- SHA-256: `c3c3e56a6fff9a8443c990cf8adb6a0d43175010caa43a87ec135ea3dc6191b3`.

The Java adapter remains a migration candidate, not a production Java DEX. The working Smali implementation is the user's current installed baseline. The intended next milestone is a reproducible Java-to-DEX build on the user's Windows PC, then exact APK DEX-slot verification before integration.


## Java → Smali pipeline update (2026-11-27)

The migration direction is clarified: Java remains the primary module source, while generated Smali is the integration artifact for the current Apktool M workflow. DEX is only a temporary conversion format in this pipeline, not a required deliverable.

Prepared clean kit: `ItemManager_IMJA3_MoveSlot_JavaSource_SmaliPipeline.zip` (SHA-256 `2537a137a07d93e062e708472d66ebd6cb994ff41df08c2326d54ae3d43eb8b1`). It includes Windows and Termux Java→class→temporary DEX→baksmali scripts, README, Java source and tests; generated build outputs excluded. Java test harness: **7 checks PASS**. Shell syntax checked. D8/baksmali end-to-end conversion is not validated because those tools are not installed in this environment. No generated Smali, APK build, injection, install or runtime test has occurred.

