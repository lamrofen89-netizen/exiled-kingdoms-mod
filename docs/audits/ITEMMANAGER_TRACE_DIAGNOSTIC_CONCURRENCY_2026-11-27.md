# ItemManager TraceDiagnostic concurrency audit — 2026-11-27

## Source baseline
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Exact source observations
- `ItemManagerTraceDiagnostic.beginOperation(String)` and `endOperation(String)` are `static synchronized` on monitor T and mutate static global state: `activeOperationId`, `activeOperationType`, `activeDepth`, `nextOperationId`.
- Root operation begins only when activeOperationId is not positive; nested begin increments global depth and retains the root ID/type.
- Nested end decrements depth; root end resets active ID/type/depth.
- No thread identity/owner field is tracked. Synchronization protects field mutation but does not establish logical per-thread nesting. If concurrent threads call begin/end, a second thread can be classified as nested inside the first thread's root operation. This is a source-supported diagnostic limitation; actual concurrent caller behavior is not established.
- `logSlot` is `static synchronized` and holds T while it resolves Registry owner (R), reads physical Items, reads canonical ItemStatusManager owners/records, and calls `ItemStatusDebugLog.logText` (file I/O). It creates T→R and holds T during potentially slow I/O.
- `snapshotItems(stage, Items)` is not synchronized and loops 20 slots, invoking `logSlot` for each.
- `ItemStatusDebugLog.logText/logBoundary` are not synchronized. Private `write` appends to a session file through FileOutputStream/Writer, catches errors, but concurrent calls may race/interleave. No source-supported lock edge to Manager/Registry exists inside write.

## Candidate Bundle A change
1. Public `logSlot` becomes non-synchronized.
2. ItemStatusManager provides a synchronized detached slot-diagnostic snapshot (M→R if token resolution needed): owner type/id, owner/token identity, physical itemId/units, canonical record itemId/InstanceId and copied statuses. No file output under M.
3. Trace reads active operation ID through a short synchronized T accessor, releasing T before obtaining M. Do not nest T and M.
4. Compose output from detached fields and write after M/R/T release.
5. `beginOperation/endOperation` should become state-only synchronized helpers that return a detached log string. Public wrappers emit returned text after T release. This reduces monitor hold time while preserving current global nesting semantics.
6. A separate follow-up decision is needed for operation grouping: preserve global state for compatibility in Bundle A, or introduce ThreadLocal/per-thread operation contexts in a behavior-changing diagnostic revision. Do not silently switch semantics.
7. File writer may be serialized with a dedicated log lock L; L must never be held while calling Manager/Registry. This prevents interleaving without adding canonical lock edges.

## Caller scope
- `logSlot`: 86 source references.
- `snapshotItems`: existing wrapper loops 20 slots; this remains useful after `logSlot` refactor.

## Validation status
Source audit only. No production Smali changes, build, DEX/APK, or game runtime tests.


## Additional synchronous diagnostic I/O scope — 2026-11-27

- `ItemManagerVerifyDiagnostic.probe` is called from `ItemOwnerRegistry.bindItems` while R is held. It performs first-use reflection over declared methods and logs via file writer; move probe to public facade before M/R entry.
- Source scan found `ItemStatusManager` has 12 synchronized methods that emit `logBoundary/logText`; Registry has 4 synchronized logging methods; ContainerIdentitySeed 1 synchronized logging method; Persistence capture/restore 2 synchronized logging methods; Trace begin/end/logSlot 4 logging methods.
- Bundle A lock-safety priority: eliminate reverse lock edges and live canonical diagnostic traversal while locked. Boundary marker file I/O under M may remain temporarily if removing it requires invasive wrappers; it has no source-supported lock acquisition edge back to Registry/Manager, but it can increase critical-section latency. Track as diagnostic-I/O performance follow-up rather than falsely claiming all file I/O is outside locks.
- `ItemManagerVerifyDiagnostic.probe` is a better early move because it is one-time reflection and currently occurs inside R.


## Bundle A detached Trace snapshot API follow-up

- Exact output field schema and proposed detached snapshot recorded in `ITEMMANAGER_BUNDLE_A_TRACE_SNAPSHOT_API_2026-11-27.md`.
- Proposed `logSlot` flow: M→R canonical snapshot, release; short T operation-state snapshot, release; physical read/format/write outside locks. `logSlot` becomes non-synchronized.
- Snapshot contains scalar/string fields only, never OwnerToken/Items/ItemRecord/status map refs. Physical bag fields remain diagnostic samples, not canonical transaction data.
- Remaining caveat: when caller already holds M, logging may occur while caller's M remains held; diagnostic cannot release caller lock. It removes T→M/R inversion and T-held I/O.
