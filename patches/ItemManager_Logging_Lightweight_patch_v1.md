# ItemManager lightweight logging patch v1

**Prepared:** 2026-11-22  
**Base archive:** `smali.zip`, SHA-256 `d36ea6a35033669396bff99f53dec82f48ff2c3edb93b916d34b6601c145abf9`  
**Base archive:** 4,946 ZIP entries, 4,729 Smali files; ZIP CRC passed.  
**Patch ZIP:** `ItemManager_Logging_Lightweight_patch_v1.zip`  
**Patch SHA-256:** `28170d2f033d45bddedbe27a28abab047219b6a4c03e9076597e3afb926cf78e`

## Payload

Only two replacement files:

- `smali/net/fdgames/mod/ItemStatusDebugLog.smali`
- `smali/net/fdgames/mod/ItemManagerTraceDiagnostic.smali`

## Changes

- ItemManager file logging is **disabled by default** (`ItemStatusDebugLog.enabled = false`).
- The session-start marker is removed, so normal play does not create numbered `item_manager_debug_*.txt` files.
- Logging entry points return before formatting records, boundaries, status snapshots, slot traces or script-item snapshots while disabled.
- Trace operation bookkeeping (`activeOperationId`, nesting depth and `isOperationActive()`) is preserved while output is disabled. This is important because persistence logic consults operation state.
- The public `setEnabled(Z)V` switch remains. A future targeted diagnostic patch can enable verbose logging without rewriting the logging subsystem.
- `ItemManagerPhysicalAudit.enabled` was already false in the supplied source and remains unchanged.
- No identity, ownership, persistence, transfer, equipment or inventory logic was changed.

## Validation

- Python verified source archive SHA-256, ZIP CRC and exact archive structure.
- Python checked the edited Smali methods for duplicate/missing branch labels.
- Patch ZIP CRC passed and contains exactly the two replacement Smali files.
- Payload SHA-256:
  - `ItemStatusDebugLog.smali`: `800a95e2c105d1093ec30b0122f5f29d44982aa5c6d1ecbe2e8f47ea2fc21184`
  - `ItemManagerTraceDiagnostic.smali`: `53cd2dcf69b3c253592502058e8fe72fd19a651f2e26ed9ca76c761b61b1e7ab`

**Not performed:** Apktool assembly, APK build, installation or runtime test. Install/build and confirm normal gameplay first. If a new ItemManager defect appears, enable diagnostics temporarily through a targeted debug change and turn them off again afterward.
