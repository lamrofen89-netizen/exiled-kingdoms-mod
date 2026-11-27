# ItemManager Bundle A Canonical/Registry Lock Coverage Matrix — 2026-11-27

## Baseline
EK ENB 3.0_src(5).zip, SHA-256 94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293.

## Canonical direct field scan
- ItemStatusManager.owners: 19 method references including static initializer and private getRecord. Production canonical methods in ItemStatusManager are synchronized M. Private getRecord is called only from synchronized Manager methods. classes2 Move/Swap adapters each have one callsite from synchronized Manager transaction methods and already execute under M.
- ItemStatusManager.nextInstanceId: 6 method references including static initializer/getRecord. Reset is M; Persistence capture/restore currently P; LifecycleDiagnostic unsynchronized.

## External canonical readers/mutators requiring Bundle A conversion
| Class/method | Current monitor | Planned domain | Action |
|---|---|---|---|
| ItemManagerPersistence.capture | P | M | non-sync public wrapper; captureLocked under M; detached Data |
| ItemManagerPersistence.restore | P | M | non-sync wrapper; restoreLocked under M; M→R/S |
| ItemOwnerMigration.migrate | Mi | M | non-sync facade/internal migrateLocked; canonical mutation under M |
| ItemManagerLifecycleDiagnostic.dump | none | M→R | detached snapshot; no live map traversal |
| ItemOwnerMigrationDiagnostic.dump | none, called inside Mi | M snapshot | detach canonical diagnostics; output outside M where possible |
| ItemManagerTraceDiagnostic.logSlot | T | M→R snapshot then T state | non-sync; detached canonical snapshot, short T, output after |
| ItemManagerMoveSlotAdapter.moveSlotRecord | none | already M | no extra lock; one Manager caller |
| ItemManagerSwapSlotAdapter.swapSlotRecords | none | already M | no extra lock; one Manager caller |

## Registry direct field scan
- owners field: 7 method references including static initializer; external reader LifecycleDiagnostic only.
- itemsOwners field: 8 method references including static initializer; external reader LifecycleDiagnostic only.
- After LifecycleDiagnostic snapshot conversion, all direct Registry field access should be inside ItemOwnerRegistry methods. This is an explicit acceptance scan.

## Required Bundle A lock coverage
- M owns all canonical records/status maps/counter reads and mutations.
- M→R for Registry mutation and public read facades; Registry internal methods are R-only and never call M.
- Migration canonical mutation M-only, no Mi monitor.
- Persistence capture/restore M-only, no P monitor over canonical state.
- Seed public wrapper M-first; cache monitor S subordinate.
- Trace canonical snapshot M→R; T only for state snapshot, never T→M/R.
- Lifecycle/Migration diagnostics use detached M snapshots; physical sampling/output outside M/R when caller context permits.
- Existing synchronized Manager transaction methods and classes2 adapters remain under M; do not add adapter monitors.

## Validation gate
After implementation, Python scan must prove:
1. all direct owners/nextInstanceId accesses are M-owned except static initialization;
2. all external Registry map references are removed;
3. all public Registry mutation/read wrappers are non-synchronized and route to M;
4. Registry internal helpers do not call M;
5. no P/Mi/S/T→M/R reverse edge remains in active source paths;
6. exact caller descriptors/registers/invoke-word counts/labels validated.

No production Smali changes, build or runtime tests in this audit.
