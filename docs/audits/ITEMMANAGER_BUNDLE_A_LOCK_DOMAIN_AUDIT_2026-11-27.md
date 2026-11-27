# ItemManager Bundle A — Lock Domain Audit (2026-11-27, source-baseline pass)

## Source baseline
- Archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP integrity: passed (`testzip()` returned no corrupt entry)
- Source roots: `smali/`, `smali_classes2/`
- This document describes inspection of the actual baseline. It does **not** claim a reconstructed patch has been built or runtime-tested.

## Synchronized-method inventory

| Class | Synchronized methods | Lock domain |
|---|---:|---|
| ItemStatusManager | 19/27 | `ItemStatusManager.class` |
| ItemOwnerRegistry | 8/10 | `ItemOwnerRegistry.class` |
| ItemOwnerMigration | 1/2 | `ItemOwnerMigration.class` |
| ContainerIdentitySeed | 2/3 | `ContainerIdentitySeed.class` |
| ItemManagerPersistence | 2/3 | `ItemManagerPersistence.class` |
| ItemManagerTraceDiagnostic | 4/7 | `ItemManagerTraceDiagnostic.class` |
| ForgeTooltipDiagnostic | 1/2 | `ForgeTooltipDiagnostic.class` |
| ItemManagerLifecycleDiagnostic | 0/2 | no method monitor |
| ItemOwnerMigrationDiagnostic | 0/2 | no method monitor |

No explicit `monitor-enter` instructions were found in these nine classes; synchronization is through method-level `synchronized` flags.

## Confirmed cross-domain calls / risk edges

- `ItemOwnerRegistry.bindItems` holds Registry lock while calling `getOwner` and `ItemOwnerMigration.migrate`.
- `ItemOwnerRegistry.clearOwner`, `unbindItems`, and `clearOwnerType` hold Registry lock while invoking `ItemStatusManager.clearOwner` (Manager lock).
- `ItemOwnerMigration.migrate` holds Migration lock and directly accesses `ItemStatusManager.owners`, with diagnostics that also read the same canonical map/records.
- `ContainerIdentitySeed.seed` holds Seed lock, calls Registry `resolveOwner`, and then Manager `getInstanceId`; this creates Seed→Registry and Seed→Manager nesting.
- `ItemManagerPersistence.capture` holds Persistence lock while directly traversing canonical Manager owners/records and consults Trace operation state.
- `ItemManagerPersistence.restore` holds Persistence lock, calls `ContainerIdentitySeed.clearSeeded` and Registry `getOwner`, and directly clears/repopulates Manager canonical state.
- `ItemManagerTraceDiagnostic.logSlot` holds Trace lock while calling Registry `resolveOwner`.
- `ForgeTooltipDiagnostic.logSelection` holds Forge lock while calling Manager `getInstanceId` and Registry `resolveOwner`. It has no direct callsites in this baseline (dormant), but its lock shape is unsafe if activated.

## Design conclusion

A naive removal of `synchronized` from Registry/Migration/Seed/Persistence/Trace wrappers is not safe: it would expose map mutation and snapshots to concurrent callers. Nor is adding `ItemStatusManager.class` monitor manually to each method a trivial mechanical change because the methods contain multiple early returns and nested calls.

The target architecture needs a consistent M-first gate for canonical state and Registry state, with internal lock-free core methods used only under that gate. Public facades should be thin wrappers. Diagnostics should consume detached snapshots, and physical probes / output should not be performed while canonical map locks are held where practical.

## Semantics that must be preserved in implementation

- `getOwner(type,id)` is lookup-or-create; `clearOwner(type,id)` must remain lookup-only for absent owners.
- `bindItems`: physical probe occurs before canonical binding; migration must succeed before binding is installed.
- `clearOwner`: canonical clear precedes owner-key removal; failure must preserve key and bindings.
- `unbindItems`: detach requested binding first; if another exact-token binding remains, stop. Otherwise clear canonical owner and then remove key. On clear failure, detached binding remains detached while owner key remains.
- `clearOwnerType`: snapshot matching owner key/token pairs, clear each canonical owner and remove its exact key only after successful clear; detach matching Items bindings only after owner-token pass completes. Preserve partial progress on failure.
- Persistence capture must produce detached record/status snapshots, not expose live maps/records.
- Reset coordination is not automatically atomic across Manager, Registry, and Seed; lifecycle reset requires explicit coordinated sequencing.

## Next implementation stage

1. Establish a single M-first synchronization boundary and private/core APIs; do not perform broad mechanical monitor stripping.
2. Rework Registry operations against the documented exception/partial-state semantics.
3. Route migration through the M-first boundary and detach diagnostics from live canonical state.
4. Rework persistence capture/restore lock routing and snapshot ownership.
5. Rework seed and trace/lifecycle diagnostics.
6. Run Python structural checks and register/monitor validation; only then assemble changed-file ZIP.
7. APK build/runtime remain separate verification gates and will not be claimed without actual execution.
