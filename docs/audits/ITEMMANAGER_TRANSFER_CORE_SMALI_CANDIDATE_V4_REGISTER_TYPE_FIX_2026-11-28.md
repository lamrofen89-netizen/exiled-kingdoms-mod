# ItemManager Transfer Core Smali candidate v4 — register type correction

Date: 2026-11-28

## Runtime result for v3

User report: candidate v3 still crashed at startup. Crash report verifier detail:

```
java.lang.VerifyError: Verifier rejected class net.fdgames.mod.ItemStatusManager
transferSlotIfMatches(...): [0x56] register v8 has type Reference: ItemRecord but expected Reference: java.lang.String
```

Game init log confirms initialization proceeded to Main Menu before the class verifier failure surfaced from a lifecycle diagnostic call. The class itself was rejected, so this is a Smali register type problem, not gameplay logic.

## Root cause

Inspection of the exact v3 method shows `v8` is assigned the destination-slot `ItemRecord` snapshot. Six failure branches assign their diagnostic label to `v6` but erroneously invoke `ItemStatusDebugLog.logText(String)` using `v8`. ART therefore sees an ItemRecord where String is required.

## v4 candidate

Archive: `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v4_RegisterTypeFix_20261128.zip`

SHA-256: `1a72f3e6a23f12d1002e37522ca6d29e7d8bfb7807a568c97b0b89b5f5aa1335`

Exactly three entries:
- `smali/net/fdgames/mod/ItemStatusManager.smali`
- `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`
- `README.md`

Correction: all six failure-branch `logText` calls use `v6`, whose String label is assigned immediately in each branch. `v8` is retained as the destination-record snapshot for the record-object diagnostic calls. The source snapshot remains restored from `v6` into `v0` after Core execution as in v3.

## Static validation

- ZIP CRC test: PASS.
- Exactly 3 entries, no duplicate paths: PASS.
- `.locals 11`: PASS.
- `logText(String)` calls using `v8`: 0.
- `logText(String)` calls using `v6`: 8.
- Core placement in `smali_classes2`: retained.

## Test status

This is a static candidate only. No Smali assembler, Apktool build, APK installation, or runtime test has been performed. v3 is superseded. Next gate: build v4, verify launch/load-save, then perform one real transfer and check Core execution markers before proceeding.
