# ItemManager Bundle A Facade Implementation Blueprint #1 — 2026-11-27

## Source baseline
`EK ENB 3.0_src(5).zip`
SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

This is source-level implementation planning only. No production Smali has been edited.

## Lock rule
- Canonical monitor M: `ItemStatusManager.class` (static synchronized Manager facade and canonical operations).
- Registry monitor R: `ItemOwnerRegistry.class`, only entered from M for mutations.
- Seed monitor S and Trace state monitor T are subordinate/short-lived. Never S/T→M/R.
- No Registry internal method calls Manager while R is held.
- Existing public Registry APIs become unsynchronized forwarding wrappers. They must not retain R while forwarding to M.

## 1. ItemStatusManager facade additions
Proposed descriptors (names provisional, descriptors exact):
- `bindOwnerItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`
- `clearOwnerFromRegistry(Ljava/lang/String;Ljava/lang/String;)V`
- `unbindOwnerItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- `clearOwnerTypeFromRegistry(Ljava/lang/String;)V`
- `resetOwnerRegistryForNewGame()V`
- `seedContainerItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- `clearContainerSeedCache()V`
- `captureItemManagerData()Lnet/fdgames/mod/ItemManagerPersistence$Data;`
- `restoreItemManagerData(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V`

All are static synchronized on M. They orchestrate narrow Registry methods, then canonical work, and do not perform Registry file I/O.

### Bind facade order
1. Null Items returns null, preserving current contract.
2. Boundary marker and Verify probe are moved outside M/R where possible.
3. M enter.
4. Registry R resolve owner token only; R release.
5. Migration runs under M without Mi monitor.
6. Registry R installs Items→token; R release.
7. M release; detached diagnostics/output.
8. Return exact token or null.

Do not install Items binding before migration. Five direct callsites consume return token/null.

### clearOwner facade order
1. Validate type/id and construct stable key.
2. R lookup token; R release.
3. If token exists, canonical clear under M.
4. R exact-token remove owner key; R release.
5. Preserve all Items bindings.
If canonical clear throws, owner key remains. Exact token compare protects a replacement owner.

### unbindItems facade order
1. R detach only requested Items→token binding; validate token type and requested type/id; determine whether any exact-token bindings remain; R release.
2. If invalid or shared, stop.
3. Canonical clear under M.
4. R exact-token owner key removal; R release.
Preserve current partial failure semantics: binding is detached before canonical clear; if clear fails, owner key remains.

### clearOwnerType facade order
1. R snapshot matching owner tokens (detached list); R release.
2. For each captured token: canonical clear under M; then R exact-key/exact-token removal; R release. Do not remove key if canonical clear fails.
3. Only after owner-token loop succeeds, R detach all matching-type Items bindings, including orphan bindings.
4. Preserve partial progress on exception. Do not bulk-remove keys/bindings before canonical clears.

### reset
Registry-only reset clears owner and Items-binding maps. It must not silently reset canonical records/counter/statuses. New Game's full reset is Bundle B and must be coordinated separately.

## 2. ItemOwnerRegistry public/internal split
Public descriptors retained, synchronized modifier removed:
- `bindItems(Object,String,String)`: forwards to Manager facade; returns same token/null.
- `clearOwner(String,String)`: forwards to Manager facade.
- `unbindItems(Object,String,String)`: forwards to Manager facade.
- `clearOwnerType(String)`: forwards to Manager facade.
- `resetForNewGame()`: forwards to Manager facade (Registry-only semantics).
- `getOwner(String,String)` and `resolveOwner(Object)`: read-only synchronized R methods can remain; audit caller context after patch.

Proposed R-only internals (synchronized on R, never call M):
- `resolveOwnerKeyLocked(String,String)`: exact token lookup.
- `bindItemsLocked(Object,OwnerToken)`: install Items binding and return token.
- `detachItemsLocked(Object,String,String)`: validate/remove requested binding and return detached token plus shared-binding status. Prefer a compact result object/helper rather than a multi-word tuple.
- `removeOwnerKeyIfSameLocked(OwnerToken)`: reconstruct key from token fields and remove only if map value is exact token.
- `snapshotOwnerTypeLocked(String)`: detached ArrayList of exact tokens.
- `detachOwnerTypeBindingsLocked(String)`: remove all type bindings, including orphan binding-only tokens.
- `resetRegistryLocked()`: clear maps only.

Do not hold R while canonical Manager clear, migration, file logging, reflection, or physical inspection runs.

## 3. ItemOwnerMigration
Current public `migrate(Object,Object)` is synchronized on Mi, directly reads/writes canonical owners and emits diagnostics.

Candidate:
- Public API retained as non-synchronized wrapper only if external compatibility is needed; direct calls must route through Manager M facade.
- Add `migrateLocked(Object,Object)` with no synchronized modifier and canonical mutation under M.
- RAW absent remains no-op; canonical absent moves RAW map reference; canonical present copies missing slots; canonical wins collisions.
- No independent Mi monitor while canonical state is touched.
- Diagnostic before/after data should be detached snapshots; reflection/file output after M release. Diagnostic correctness is secondary to transaction safety, but preserve existing log labels where feasible.

## 4. ContainerIdentitySeed
- Public `seed(Object,String,String)` becomes unsynchronized wrapper to Manager facade.
- Add `seedLocked(Object,String,String)` called only with M held; narrow S only for cache access.
- Seed must use M→R owner resolution, then M→S cache update, never S→M/R.
- Public `clearSeeded()` forwards to Manager `clearContainerSeedCache()`; internal `clearSeededLocked()` uses S while M held.
- The 20-slot seeding loop stays outside Registry R. Cache check/update and canonical seeding must be serialized with M.
- Bundle B still owns New Game atomic reset; Bundle A does not claim lifecycle atomicity.

## 5. ItemManagerPersistence
Public descriptors remain:
- `capture()Data`
- `restore(Data)V`
They become non-synchronized wrappers into M facade methods. Add `captureLocked()` and `restoreLocked(Data)` bodies with no P monitor.

Capture:
- canonical map/counter/status reads occur under M;
- return detached Data;
- Serializer output/prettyPrint happens after capture returns;
- no live canonical map or status map reference may escape.

Restore:
- M held for canonical rebuild and Registry owner resolution (M→R);
- seed cache clearing is M→S;
- version/null/unknown baseline reset policy remains Bundle B, but current P→M race is removed;
- diagnostics should use detached snapshots/output outside M where possible.

Persistence must not retain independent P monitor over canonical data.

## 6. ItemManagerTraceDiagnostic
Current `logSlot` is synchronized T, resolves Registry R and reads canonical records/physical Items while T is held, then writes output.

Candidate:
- `logSlot` becomes non-synchronized.
- Manager snapshot method reads canonical owner/record under M and Registry under M→R, returning detached fields.
- Trace operation state (activeOperationId/stage) is copied under T separately.
- Physical Items reads are done after M/R/T are released.
- Build log line from detached data and write after all monitors release.
- Never nest T→M/R. Caller transaction may already hold M, so Manager snapshot is reentrant.
- Operation begin/end methods retain short T-only state changes. Review global operation nesting separately; thread ownership is not introduced by this Bundle A patch.

## 7. Diagnostic callsite relocation
`ItemManagerVerifyDiagnostic.probe` currently runs from Registry.bindItems under R and performs reflection/file logging. Move it before M/R.
`ItemOwnerMigrationDiagnostic.dump` currently runs inside Mi around canonical mutation. Replace with detached snapshot capture under M and output after M.
`ItemManagerLifecycleDiagnostic.dump` and `ItemManagerMigrationDiagnostic.dump` currently traverse canonical state unsynchronized. Convert to detached Manager snapshots; physical evidence collected after canonical lock release.
`ItemManagerTraceDiagnostic.logSlot` must not hold T while querying M/R or writing output.

## 8. Register/Smali constraints
- Proposed facade locals are planning estimates only.
- Use `/range` for invokes exceeding five argument words or reduce helper descriptors.
- High literals use `const/16`, `const-wide`, etc.; never force into `const/4`.
- Count parameter words (including receiver for instance calls), wide pairs, and locals before patch.
- Keep new methods short; move loops and formatting to helpers.
- Python source checker must validate descriptors, register boundaries, invoke argument words, labels, branch targets, wide register pairs, and duplicate labels.
- Prefer static synchronized methods over manual monitor-enter/exit to avoid exception-handler complexity.

## 9. Acceptance gates before production patch
1. Source caller scan confirms every public wrapper and return contract.
2. Python facade model covers success/failure ordering and exact token race.
3. Source diff only in planned files/new helpers.
4. Smali static checker PASS.
5. User's Apktool build PASS.
6. Runtime smoke tests: bind/RAW migration; shared unbind; last unbind; clearOwner binding preservation; clearOwnerType orphan binding; delayed old-token cleanup; Persistence save/load; Seed; Trace logs.
7. No APK/build/runtime claim until the user reports actual test results.

## Validation boundary
Blueprint derived from current source. No production Smali changes, no DEX/APK build, installation, or game runtime tests.


## 10. Public Registry read facade correction

The first blueprint version covered public mutation facades. Exact source review found that two-phase cleanup exposes intermediate map/binding states to direct R-only readers unless the read APIs also serialize on M.

Public read APIs that must be M-first wrappers:
- `getOwner(String,String)`: 2 direct source callsites, currently bindItems and Persistence.restore; both move under M.
- `resolveOwner(Object)`: 26 direct source callsites; includes Manager synchronized methods, bridges, DebugLog, Seed, TraceDiagnostic, and dormant ForgeTooltipDiagnostic.
- `findBoundObject(Object,int)`: 1 direct source callsite, ItemManagerPhysicalResolver.

Proposed Manager read facades (static synchronized M):
- `getRegistryOwner(String,String)Object`
- `resolveRegistryOwner(Object)Object`
- `findRegistryBoundObject(Object,int)Object`

Public Registry read wrappers must be non-synchronized and forward to M facade. Internal methods are R-only and called while M is held. This prevents readers from observing canonical-clear/key-remove or binding-detach/canonical-clear intermediate states during two-phase cleanup.

Model: `ItemManager_BundleA_ReadFacade_Model_2026-11-27.zip`, SHA-256 `0f4b8e66c2e6b0a933e8aa467e82b9b9709d0c3f92596702aa14f340d962ea13`; ZIP PASS; `PASS checks=14`. Model only.

Caller caveat: `ForgeTooltipDiagnostic.logSelection` is synchronized and has zero direct callsites in the current baseline. Because it will call M-first public read APIs if ever activated, it is a dormant F→M potential edge; before adding a caller, remove its broad F monitor or redesign its diagnostic state update. TraceDiagnostic is already planned to become non-synchronized before calling M.
