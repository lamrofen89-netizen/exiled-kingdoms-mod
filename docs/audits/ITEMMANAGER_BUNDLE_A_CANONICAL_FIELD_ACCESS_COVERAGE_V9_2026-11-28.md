# ItemManager Bundle A — Canonical field access coverage v9 (2026-11-28)

## Exact artifact
Combined scratch v9:
- `ItemManager_BundleA_COMBINED_scratch_v9_20261128.zip`
- SHA-256: `ab036365fbfaac0e2ff6ccd3ec385e52f361c4385b67a9528142cc256a2a0e39`
- Baseline: `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Direct canonical field access scan
Full combined baseline+overlay scan found these reference counts:
- `ItemStatusManager.owners`: 24
- `ItemStatusManager.nextInstanceId`: 8
- `ItemOwnerRegistry.owners`: 8
- `ItemOwnerRegistry.itemsOwners`: 9

Initialization writes occur in class initializers.

Runtime external access routes:
- Persistence capture/restore Core is called only from synchronized Manager facades.
- Migration Core is reached through the synchronized Manager migration facade; migration diagnostics are now M-gated.
- LifecycleDiagnostic Core is reached through the synchronized Manager lifecycle facade.
- Trace `logSlotCore` is reached through synchronized Manager facade (M -> Trace monitor T).
- Move/Swap adapter Cores are reached through synchronized Manager facades.
- Registry and Seed Cores are package-private and routed through Manager facade APIs.
- OwnerMigrationDiagnostic Core is package-private and routed through Manager facade.

Manager private `getRecord` directly accesses owners and nextInstanceId; its nine direct callers in the combined source were verified to be synchronized Manager methods.

## Lock graph conclusion
The canonical field paths reviewed are M-first. Remaining monitor domain T is reached only M->T through the routed logSlot path. Trace begin/end/isOperationActive operations use T but do not acquire M or traverse canonical maps in the audited methods.

## Remaining performance/consistency debt
- Persistence capture performs physical sampling and debug logging under M.
- LifecycleDiagnostic performs live canonical traversal, physical slot sampling and output under M.
- OwnerMigrationDiagnostic performs live record traversal and output under M.
These are gate-coherent interim routes, not detached snapshots; lock hold duration and mixed physical/canonical timing remain to be improved.

## Validation scope
Source-backed callsite/field-reference scan. This does not establish runtime thread safety, verifier acceptance, or behavior under exceptions. No Apktool assembly/build/runtime test.
