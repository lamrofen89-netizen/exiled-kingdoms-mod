# ItemManager Bundle A register budget and diagnostic scope review — 2026-11-27

## Exact source
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## 1. Existing method budget inventory

| Class / method | Current locals | Approx. method lines | Bundle A action |
|---|---:|---:|---|
| ItemStatusManager.getRecord(Object,I,I,Z) | 10 | 76 | unchanged canonical primitive |
| ItemStatusManager.clearOwner(Object) | 2 | 15 | keep API; possible internal token-only helper |
| ItemStatusManager.moveSlot(Object,I,I) | 7 | 48 | unchanged; already M |
| ItemStatusManager.swapSlotsAcrossOwners(Object,I,Object,I) | 10 | 68 | unchanged; already M |
| ItemStatusManager.swapSlotsAcrossOwnersValidated(Object,I,I,Object,I,I) | 10 | 83 | unchanged; already M |
| ItemStatusManager.transferSlot(Object,I,Object,I) | 8 | 55 | unchanged; already M |
| ItemStatusManager.transferSlotIfMatches(Object,I,I,Object,I) | 11 | 134 | unchanged; already M |
| ItemOwnerRegistry.bindItems(Object,String,String) | 2 | 20 | public descriptor becomes facade; internal R-only method added |
| ItemOwnerRegistry.clearOwner(String,String) | 3 | 41 | public descriptor becomes facade; detach/collect internal added |
| ItemOwnerRegistry.unbindItems(Object,String,String) | 8 | 52 | public descriptor becomes facade; exact-token detach internal added |
| ItemOwnerRegistry.clearOwnerType(String) | 7 | 65 | public descriptor becomes facade; detached-token collection added |
| ItemOwnerMigration.migrate(Object,Object) | 8 | 78 | move canonical work to M-only locked internal; diagnostics detached |
| ContainerIdentitySeed.seed(Object,String,String) | 5 | 80 | public facade; seed body M-first locked internal |
| ItemManagerPersistence.capture() | 14 | 155 | public wrapper; capture body M-locked internal |
| ItemManagerPersistence.restore(Data) | 14 | 130 | public wrapper; restore body M-locked internal |
| ItemManagerTraceDiagnostic.logSlot(String,Object,I,I) | 12 | 124 | non-synchronized facade; snapshot then output |

## 2. Proposed new Manager facade register budgets (design estimates)

These are conservative planning budgets, not compiled/assembled register counts.

| Proposed method | Parameter words | Suggested .locals | Total words | Notes |
|---|---:|---:|---:|---|
| `bindOwnerItems(Object,String,String)` | 3 | 3 | 6 | token + migration result only; call Registry internal, then Migration locked after R release |
| `clearOwnerFromRegistry(String,String)` | 2 | 3 | 5 | detached token; clear canonical state under M |
| `unbindOwnerItems(Object,String,String)` | 3 | 3 | 6 | Registry returns null/shared or exact token |
| `clearOwnerTypeFromRegistry(String)` | 1 | 4 | 5 | detached token list + iterator; clear each under M after R release |
| `resetOwnerRegistryForNewGame()` | 0 | 2 | 2 | registry reset and seed reset coordinated under M |
| `seedContainerItems(Object,String,String)` | 3 | 6 | 9 | owner validation, cache state, 20-slot loop; M→R and M→S only |
| `clearContainerSeedCache()` | 0 | 2 | 2 | M held; S subordinate |
| `captureItemManagerData()` | 0 | 1 | 1 | wrapper calls captureLocked and returns detached Data |
| `restoreItemManagerData(Data)` | 1 | 2 | 3 | wrapper calls restoreLocked; baseline/token/cache cleanup coordinated |
| `snapshotTraceSlot(String,Object,I,I)` | 4 | 8 | 12 | snapshot only; no file output; use low registers for constants |

Register budget acceptance:
- High literal constants must use `const/16`/`const-wide` where needed, not `const/4`.
- Invokes with more than five argument words require `/range` and contiguous registers, or a smaller helper descriptor.
- Do not clobber p-register values across invokes when they are needed later; copy to locals.
- Wide values use two registers.
- Keep new methods short; move loops/formatting to helpers.
- Python validate parameter/local boundaries, invoke word counts/opcodes, labels, branches, wide pairs and descriptors before build.

## 3. Diagnostic scope refinement

### Bind path
Current public `bindItems` runs boundary logging, `ItemManagerVerifyDiagnostic.probe`, owner lookup, `ItemOwnerMigration.migrate`, and binding insertion while R is held. Migration is synchronized on Mi and emits before/after dumps plus conflict records during canonical map migration.

Candidate:
1. M facade enters.
2. R internal resolves exact token and installs Items binding; release R.
3. M-only migration mutates canonical map.
4. Capture detached migration diagnostics/snapshot, then leave M.
5. Probe/reflection/file diagnostics and detached migration output happen outside M/R/Mi.

Preserve bind return value and null behavior. Existing callers do not hold explicit monitors at direct bind callsites.

### Cleanup
Registry internal methods mutate maps/bindings only and return detached tokens. Manager clears canonical state after Registry releases R, while M remains held. Preserve distinct source semantics:
- `clearOwner`: removes owner key + canonical records, preserves Items bindings.
- `unbindItems`: removes requested binding; canonical clear only when no exact-token binding remains.
- `clearOwnerType`: removes owner-map tokens and all matching-type bindings, including orphan binding-only tokens.

### Persistence and Trace
Persistence public descriptors become wrappers; the 14-local capture/restore bodies remain internal under M. Serializer I/O occurs after capture returns. Trace `logSlot` loses T-over-canonical/file-I/O: Manager returns detached fields, Trace state is read separately without nested locks, and output happens after locks.

## 4. Patch sequencing
1. Draft Manager facades and Registry R-only internals; use register budgets.
2. Draft cleanup detached-token return paths and source-semantic tests.
3. Convert Migration/Seed and verify no Mi/S→M/R edge.
4. Persistence wrappers/deep detached snapshot/clean restore.
5. Trace + canonical diagnostics snapshot/output split.
6. Python source scanner for descriptors/callsites/monitors/registers; patch ZIP contains only changed/new files.
7. Build gate: D8/DX/Smali/Baksmali/Apktool unavailable here; user build required before runtime.

## Validation boundary
Static source inventory only. Suggested local-register budgets are design estimates. No production Smali changed, no assembler/DEX/APK build, installation or runtime test.
