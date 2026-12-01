# Stage33 — Java→DEX integration gate

Stage32 crashed because the active Smali invoked a Java bridge absent from DEX. Stage33 is not flame visual refinement; it is a packaging/integration verification stage.

## Gate sequence
1. Keep the CrashRecovery Smali active; no bridge reference in render loop.
2. Obtain/build Java compiler + exact libGDX classpath. Baseline source archive has Smali only, no .jar/.dex artifacts.
3. Compile Stage31 core + Stage32 runtime bridge together. Treat compilation as failed unless actual compiler output is captured.
4. Run D8 with Android API level compatible with target. Capture command/output.
5. Inspect produced dex for exact descriptors:
   - Lnet/fdgames/mod/weaponfx/procedural/ProceduralFireCore;
   - Lnet/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime;
6. Merge the dex into APK dex set and verify class descriptor after merge (not just in intermediate output).
7. Only then add the Smali invocation. Keep exception fallback and master/Fire toggles.
8. Build/install; test toggle OFF/ON, Fire weapon, idle/movement/facings, logs.

## Environment finding
Current working container has no apktool, smali, or d8 executable. The uploaded baseline source ZIP has no .dex, .jar, or .apk binaries; it includes decompiled Smali including libGDX classes. Therefore this environment cannot complete the actual Java→DEX integration.

## Guardrail
Do not create a patch where Smali references a Java class unless the class is verified present in the final DEX set. No source-only bridge calls.
