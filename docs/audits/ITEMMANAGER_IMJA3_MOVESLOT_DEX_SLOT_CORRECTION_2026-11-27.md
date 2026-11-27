# IM-JA3 MoveSlot candidate correction: DEX slot — 2026-11-27

## Source baseline

- Current user archive: `EK ENB 3.0_src(1).zip`
- SHA-256: `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`
- ZIP contains exactly two Smali roots: `smali/` and `smali_classes2/`.
- This source layout corresponds to `classes.dex` and `classes2.dex`; the next candidate DEX slot is **`classes3.dex`**.
- The APK itself was not included in the source archive. Before injection, inspect the target APK and confirm `classes3.dex` is absent. Do not assume the slot is free.

## Correction

The previous IM-JA3 candidate incorrectly named the output `classes4.dex`. This was an unsupported slot assumption. The corrected candidate build script and README use `classes3.dex`.

## Candidate scope

Only `ItemStatusManager.moveSlot(Object,int,int)` is delegated. The synchronized Smali façade retains trace begin/end, boundary logging, owner resolution and source/destination diagnostics. The Java adapter mutates the existing package-visible `ItemStatusManager.owners` map and preserves the exact `ItemRecord` reference. It does not create records, statuses, InstanceIds or a parallel state map.

## Validation

- Java 8 compile: PASS (warnings only about obsolete source/target and unchecked test code).
- `ItemManagerMoveSlotAdapterTest`: **9 checks PASS**.
- Static checks: exact signature, synchronized facade, trace hooks, boundary log, owner resolver, Java delegate invoke, and classes3 naming PASS.
- ZIP integrity: PASS.
- D8, DEX generation, Smali assembly, APK build/injection, installation and runtime tests: **not performed**.

## Corrected archive

`ItemManager_IMJA3_MoveSlot_IntegrationCandidate_classes3.zip`

SHA-256: `70e9d730716de918fde409895fe1a3f1fc5cf060d0ac83a21f9d1e5668b3a468`

The archive contains only candidate sources, compile-only stub, test, build script and the one Smali method replacement. No compiled test artifacts are included.
