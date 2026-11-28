# ItemManager Bundle A — Lifecycle Diagnostic v12 final overlay preflight

**Date:** 2026-11-28  
**Source baseline:** `EK ENB 3.0_src(5).zip`  
**Baseline SHA-256:** `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`  
**Scratch v12 SHA-256:** `4fbe78df93a3c6ec7daa8203748381f37544b351959e5b89afac6a8603118d5e`

## Scope

This is a source/static preflight of the exact v12 overlay. It is not an Apktool assembly or runtime test.

## Checks performed

- Baseline ZIP: 5,004 entries; ZIP CRC PASS.
- v12 scratch ZIP: CRC PASS; 3 entries (README + 2 Smali files).
- Changed Smali files: `ItemManagerLifecycleDiagnostic.smali` and `ItemStatusManager.smali`.
- Full baseline+v12 overlay created for static checking.
- Bundle A checker v2: **86 targeted methods, 0 errors, 0 warnings**.
- Changed-class method descriptor scan: no duplicate method descriptors.
- Route review: public Lifecycle dump obtains detached output lines through synchronized Manager capture; logging loop is outside capture facade; compatibility wrapper descriptor remains.
- Changed file SHA-256:
  - LifecycleDiagnostic: `d9d19d91ceb6d14ce6bc53828d33f8e0ee221e97223259ff09f405b3c66b1152`
  - ItemStatusManager: `3fc9793d104892fe23b65a627c54a5320fa4b752e2792c23ae30e22f12a2dc0a`

## Interpretation

v12 reduces lock-held diagnostic I/O by moving text output outside the Manager monitor. Canonical data is formatted into detached strings under M. Physical `Items.e(slot)` reads and formatting remain inside M, so the lifecycle diagnostic is only partially detached and may still hold the global lock while sampling physical containers.

## Artifact

A changed-only patch candidate was packaged as:

`ItemManager_BundleA_Lifecycle_v12_patch_candidate_20261128.zip`

Contains README and exactly the two changed Smali files. ZIP CRC PASS.

## Not performed

- Smali assembly or Apktool build.
- APK installation.
- Runtime/gameplay test.
- Validation of all Bundle A changes as a single release patch; this candidate is specifically the Lifecycle v12 delta.

## Next

The v12 Lifecycle delta is now patch-candidate-ready after static overlay checks. Next gate is an assembly/build validation. The optional v13 improvement would move physical sampling outside M using a transient worklist, but it is not a blocker for the v12 patch candidate and should be evaluated separately to avoid endless audit churn.
