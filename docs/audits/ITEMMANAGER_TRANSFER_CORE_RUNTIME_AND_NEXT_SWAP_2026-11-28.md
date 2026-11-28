# ItemManager Transfer Core Runtime Check + Validated Swap Prototype — 2026-11-28

## Current source
EK ENB 3.0_src.zip — SHA-256 `76aabc415d62fedff6bd085afd68192f2b1f694719166788318d9d798d3f77fc`; 5,012 ZIP entries, 4,789 Smali files (4,764 in smali/, 25 in smali_classes2/), ZIP CRC PASS.
The archive includes `ItemStatusDebugLog.smali`, `ItemStatusManager.smali`, `ItemTransferEngine.smali`, and `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`. The older v6 candidate was tied to the earlier `EK ENB 3.0_src(7).zip` SHA `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`; do not apply it blindly to this newer baseline.

## Lite Logger v2 runtime evidence
User installed `ItemManager_Logging_Lite_Filtered_v2_20261128.zip` and supplied logs.
- `item_manager_debug_2.txt`: 2,203 bytes, 12 lines.
- 11 `[IM_TRANSFER_CORE_V2] ENTER` calls, all 11 with `TRANSFER_SUCCEEDED`.
- No Transfer Core failure markers, mismatch markers, or transfer failures found.
- Compared with prior full log `item_manager_debug_1.txt` (1,417,092 bytes), volume is reduced by about 99.84% (~644×).
- `init_log.txt`: startup, save/load, transitions and menu return look normal; repeated `quest:bounty_solliga` errors are unrelated and not attributed to ItemManager.
- A framework `framework-fault-test` isolation diagnostic in the compact log is explicitly labeled as a test, not a gameplay failure.

**Disposition:** Transfer Core V2 is runtime-confirmed for the 11 logged operations. This does not close the full ItemManager Java migration.

## Logger formatting follow-up
Static source inspection confirms the logger writes incoming strings verbatim. Some caller messages lack a line ending or contain literal escaped `\\n`. Candidate patch `ItemManager_Logging_Lite_NewlineFix_v1_20261128.zip` changes only `ItemStatusDebugLog.smali` to normalize escaped line breaks and append a line ending when missing. ZIP integrity and source structure/register bounds checked. No assembler, APK build, install or runtime test by assistant.

## Next transaction prototype: validated cross-owner swap
Current `ItemStatusManager.swapSlotsAcrossOwnersValidated`:
1. resolves owners in the facade;
2. obtains/creates owner maps;
3. snapshots source and destination ItemRecord references;
4. clears both previous slot bindings;
5. rebinds only records matching the expected post-mutation physical itemIds.
The prototype `ItemManagerValidatedSwapCore` extracts only this mutation logic; synchronized facade, owner resolution and diagnostics remain Smali. It preserves exact record references, handles same-owner swaps, and clears mismatches.

Java compile/test: **PASS 14 assertions** (matching records, source/destination mismatch cases, empty maps, same-owner two-slot and same-slot, null owner).
Prototype archive: `ItemManager_ValidatedSwapCore_JavaPrototype_v1_20261128.zip`.

## Not done / gate
- Prototype is not integrated into production Smali.
- D8 and baksmali are not installed in this assistant environment.
- No Java-to-Smali conversion, APK build, install or runtime test.
- Existing Smali implementation remains authoritative.
- Next step is to verify the project Java-to-Smali pipeline and exact ItemRecord/facade contract, then prepare a narrow Type B integration candidate only when conversion can be validated.

## Files
- `ItemManager_Logging_Lite_NewlineFix_v1_20261128.zip` — logger-only candidate.
- `ItemManager_ValidatedSwapCore_JavaPrototype_v1_20261128.zip` — source/test prototype, no production patch.
