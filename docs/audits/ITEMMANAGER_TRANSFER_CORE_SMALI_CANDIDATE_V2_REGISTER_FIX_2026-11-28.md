# ItemManager Transfer Core Smali Candidate v2 — 2026-11-28

## Source baseline

Exact source: `EK ENB 3.0_src(7).zip`
SHA-256: `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`

## Why v1 was rejected

User-reported Apktool M build error in `ItemStatusManager.smali`:
`Invalid register: v16. Must be between v0 and v15, inclusive.`

v1 facade used `.locals 12` with five parameter registers, placing p4 at v16. The method's affected register format could not encode that register. v1 is superseded; do not apply it.

## Candidate v2

Archive: `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v2_20261128.zip`
SHA-256: `78456c42d07629209a7c28bef9d103c241fbd8307ef2562adb41d2933e50c3a8`

Changed-only files:
- `smali/net/fdgames/mod/ItemStatusManager.smali`: only `transferSlotIfMatches` replaced.
- `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`: new Core deliberately placed in DEX2.
- `README.md`.

## Correction

- Facade locals reduced from 12 to 11, placing p4 at v15.
- The source-record snapshot is moved into v0 only after the Core invoke returns, when the owners-map register is no longer needed.
- Core moved to `smali_classes2`, assembling into `classes2.dex`.
- Added unique runtime proof markers directly inside Core via existing `ItemStatusDebugLog.logText(String)`: `[IM_TRANSFER_CORE_V2] ENTER`, `SUCCESS`, and categorized `FAIL_*`. Seeing ENTER confirms the Core method was entered for that attempt; SUCCESS confirms its mutation branch returned success.

## Static validation

Python checks:
- ZIP CRC PASS; exactly 3 entries, no duplicates.
- Baseline hash confirmed.
- Overlay comparison confirms only `transferSlotIfMatches` changed in ItemStatusManager.
- `.locals 11`; no explicit v11/v16 in method; local register bounds PASS; p4 mapping is v15.
- Core entry/success/failure markers present.

## Not performed

No Smali assembler or Apktool assembly was run. No APK build, installation, or runtime test was performed. This is a static candidate pending the user's build and focused runtime gate.

## Runtime gate

1. Build candidate v2 with Apktool M.
2. Confirm game launches and save/load remains functional.
3. Exercise a normal transfer and capture log: `[IM_TRANSFER_CORE_V2] ENTER` followed by `SUCCESS`.
4. Exercise source-validation failures and stale destination physical-proof positive/negative cases; capture corresponding Core markers.
5. Check InstanceId, Forge status, source preservation on failure, same-owner/separate-owner routes, and save/load regression spot checks.



## Runtime VerifyError correction

User runtime crash: `VerifyError` in `ItemStatusManager.transferSlotIfMatches`, message `copy-reference v0<-v2 type=Integer`. Candidate v2 restored the source-record reference from v2 after v2 had been reused as an integer source-slot argument. v2 is superseded; see the v3 correction audit.
