# ItemManager Transfer Core Smali Candidate v3 — VerifyError correction

Date: 2026-11-28

## Runtime evidence

User supplied startup crash:
`java.lang.VerifyError` in `ItemStatusManager.transferSlotIfMatches`, verifier detail `copy-reference v0<-v2 type=Integer`.

The v2 facade reused v2 as the integer source-slot argument during contiguous Core argument preparation, then attempted `move-object v0, v2` to restore the source-record diagnostic snapshot. At that point v2 held an integer, causing the verifier type conflict. This was confirmed directly from the v2 patch source and matches the crash message. Candidate v2 is superseded.

## v3 candidate

Archive: `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v3_VerifyErrorFix_20261128.zip`
SHA-256: `92b477c2cbe5a7425aaa02ab35da060154327e35dfc90c56baa1fe82cb52bac3`

Changed-only archive contents:
- `smali/net/fdgames/mod/ItemStatusManager.smali`
- `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`
- `README.md`

Correction:
- Source-record snapshot is saved in v6 before Core argument setup overwrites v2.
- After Core invocation, snapshot is restored into v0 from v6.
- v6 is then available for diagnostic string reuse.
- No other Core semantics or DEX placement change.

## Static validation

Python checks PASS:
- ZIP CRC.
- Exactly 3 entries, no duplicates.
- Method `.locals 11`.
- Explicit local register references remain v0..v10.
- Branch targets resolved.
- Snapshot save occurs before Core invoke.
- Snapshot restore uses v6.
- Erroneous `move-object v0, v2` is absent.
- Core remains in `smali_classes2`.
- Runtime ENTER/SUCCESS/failure markers remain in Core.

No Smali assembler/Apktool build, APK install, or runtime validation performed. This is a static correction candidate pending user build gate.

## Focused next gate

1. Apply v3 over the exact baseline and build.
2. Confirm startup reaches main menu.
3. Trigger one transfer and confirm `[IM_TRANSFER_CORE_V2] ENTER` in the log.
4. Confirm `SUCCESS` for a successful transfer and a categorized failure marker for a deliberately failing validation case.
5. Spot-check same InstanceId, Forge status and source preservation on failure.
