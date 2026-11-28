# 2026-11-28 handoff correction: IMJ4 and Java/Smali pipeline

## Decision correction
D8 is rejected. Do not use Java→DEX via D8 for the migration. The accepted direction is Java core source/test with Smali as the integration artifact for the current Apktool M workflow. A reliable automated Java-to-Smali conversion is not yet established; any proposed translation path must be demonstrated and validated before integration. Java tests alone do not validate Smali, APK build or runtime.

## Baseline
- Current: `EK ENB 3.0_src.zip`
- SHA-256: `76aabc415d62fedff6bd085afd68192f2f1f694719166788318d9d798d3f77fc`
- 5,012 ZIP entries; 4,789 Smali files; ZIP CRC PASS.
- Older sibling `EK ENB 3.0_src(7).zip`: SHA `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`. Do not use it as current baseline.

## Latest log review
- Last successful game session reached menu, loaded save/map, initialized supplemental NPC drawing, and saved.
- No VerifyError/FATAL/Exception or ItemManager failure in the latest successful session.
- Logger compact/whitelist behavior appears correct; the framework isolation diagnostic is expected.
- Forge log marker for MAINHAND damage apply is normal.
- The latest batch did not contain new Transfer Core transaction proof.
- Transfer Core remains unchanged; prior runtime checkpoint documented 11/11 logged operations successful.

## Next: IMJ4 Validated Swap Core
Extracted mutation semantics from `ItemStatusManager.swapSlotsAcrossOwnersValidated`: snapshot both record refs, clear prior bindings, rebind only records matching expected physical item IDs. The facade remains Smali and retains synchronization, owner resolution and diagnostics. Prototype preserves exact references and covers same-owner/same-slot behavior.
- Java tests: 14 assertions PASS.
- Prototype ZIP: `ItemManager_ValidatedSwapCore_JavaPrototype_v1_20261128.zip`.
- SHA-256: `eaf71e8a47739e906fbecb9eec8c5f404d06e0b83b5044be1d26f06fe06e54dd`.
- Not production-integrated; no Java-to-Smali conversion, Apktool M build, install or runtime test.

## Transition pack
Contains current source baseline, IMJ4 prototype, transition README and starter message. Raw logs/crashes excluded. Transfer Core is explicitly a no-touch boundary.
