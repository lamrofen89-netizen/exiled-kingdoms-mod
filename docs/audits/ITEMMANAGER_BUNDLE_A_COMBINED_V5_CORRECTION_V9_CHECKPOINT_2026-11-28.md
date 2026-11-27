# ItemManager Bundle A — Combined v5 integration correction and v9 checkpoint (2026-11-28)

## Important correction
The earlier v5 combined scratch preflight claimed 0 internal invoke-resolution warnings. A subsequent source-backed invoke scan found that `ItemManagerPersistence.captureCore()` and `restoreCore()` call `copyStatuses(HashMap)`, but the helper method itself was missing from the combined v5 overlay. The earlier checker did not catch this omission. Therefore v5 must not be treated as a structurally complete integration.

## Corrections implemented in v7+
- Restored the verified `copyStatuses(HashMap)` helper from the focused deep-copy prototype. It creates a detached HashMap and fresh ItemStatus instances, copying `value` and `expiresAt`; null values remain null.
- Added Manager-gated OwnerMigrationDiagnostic route:
  - Public `dump(String,Object)` is a compatibility delegate.
  - `ItemStatusManager.dumpItemOwnerMigration(String,Object)` is synchronized and acquires canonical M.
  - Diagnostic implementation renamed `dumpCore` and made package-private, so external callers cannot bypass the facade.
- The original diagnostic algorithm and output format are retained; this is an interim coherent-gate correction, not yet a detached diagnostic snapshot.

## Combined scratch v9
Archive: `ItemManager_BundleA_COMBINED_scratch_v9_20261128.zip`
- 15 changed-only Smali files.
- SHA-256: `ab036365fbfaac0e2ff6ccd3ec385e52f361c4385b67a9528142cc256a2a0e39`.

## Validation
- Project targeted checker: 94 methods, 0 errors; 1 expected warning because the changed-only archive lacks `ItemManagerVerifyDiagnostic.smali`.
- Expanded overlay checker: 190 methods, 0 structural errors (duplicate headers, labels, missing branch labels, explicit v-register range).
- Internal `net/fdgames/mod` invoke resolution: 0 unresolved.
- ZIP CRC: PASS.
- No Apktool assembly, APK build, installation, or runtime test.

## Still open
- Persistence physical validation and diagnostic output remain inside M.
- LifecycleDiagnostic remains a live traversal/logging routine under M, not detached.
- OwnerMigrationDiagnostic is now M-gated but still live traversal and I/O under M.
- Need audit remaining direct canonical field access and lock routes; then implement detached snapshot/output phase split.
