# ItemManager Status Mutation Core v1 — static candidate (2026-11-30)

**Current user baseline:** `EK ENB 3.0_src.zip`  
**Baseline SHA-256:** `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`  
**Patch:** `ItemManagerStatusMutationCore_v1_CurrentBaseline.zip`  
**Patch SHA-256:** `ec4ea95b597cbe0e7eca063a3f12d2a77912137a6a5a591b538ae5d631b2bf53`

## Scope

Extracted only the HashMap mutation in `ItemStatusManager.setStatus` and `removeStatus` into `smali_classes2/net/fdgames/mod/ItemManagerStatusMutationCore.smali`. The existing facade retains signatures, synchronization, diagnostic boundaries, getRecord calls, create/read policy, null guards, and ItemRecord object. Set still constructs the nested ItemStatus(value, expiresAt) and replaces only the requested key. Remove affects only the requested key and does not create records/IIDs.

## Validation

- Java-equivalent core: 13 assertions PASS.
- Static baseline constructor/signature verification PASS.
- Facade integration/call-path assertions PASS; set still calls getRecord with create=true, remove with create=false.
- Label/register checks PASS.
- ZIP integrity PASS; changed-only overlay contains two Smali files plus README.
- **No Apktool assembly, APK build, installation, or runtime testing yet.** User build/runtime gate is pending.

## Next

User builds and installs candidate. In-game checks: Forge upgrade/status set; remove status through Forge upgrade path; set replacement/overwrite; confirm existing statuses remain unaffected and no inventory/UI regression. Capture ItemManagerStatusMutationCore markers/log if instrumentation is later added; current patch does not add extra verbose logging.
