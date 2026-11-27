# ItemManager Bundle A facade/monitor mechanics — 2026-11-27

## Source inspected
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
Exact classes and method descriptors were re-read from this baseline. This is design-only; no production Smali was changed.

## 1. Avoid manual monitor-enter/exit where possible
`ItemStatusManager` methods are already `static synchronized`; their monitor is the class object (M). A facade method placed there can hold M while calling Registry's synchronized internal method (R), establishing M→R without manual Smali monitor-enter/exception-handler blocks.

### Bind flow candidate
- Keep the existing public `ItemOwnerRegistry.bindItems(Object,String,String)` descriptor for all existing callsites (26 references in source).
- Change it to a non-synchronized facade that delegates to a new `ItemStatusManager.bindOwnerItems(...)` static synchronized method.
- Manager facade calls a Registry internal method (e.g. `bindItemsRegistryLocked`) that remains synchronized on R and performs only owner token resolution + Items binding. It must not migrate canonical RAW records while R is held.
- After the Registry method returns (R released, M still held), Manager facade calls `ItemOwnerMigration.migrateLocked(Items,OwnerToken)`, which is no longer independently synchronized and assumes M.
- Return token. The public Registry facade must not emit migration diagnostics while M remains held; post-operation diagnostics should be performed after facade returns or replaced with detached diagnostic data.

This preserves existing caller descriptors while reversing the current unsafe R→M call path. Verify method access and every internal call before implementing.

## 2. Cleanup facade candidate
- Public Registry `clearOwner`, `unbindItems`, `clearOwnerType` descriptors remain.
- Each becomes a non-synchronized facade to a static synchronized Manager method.
- Under M, Manager calls Registry detach-only internal method(s) under R. Registry phase removes bindings and owner-map entries only when exact token identity still matches, and returns detached exact token(s).
- Registry lock is released before Manager clears canonical records (still M held).
- For `unbindItems`, remove the Items binding first; clear canonical owner only if no other object still references exact token. Registry method returns null when shared binding remains.
- For `clearOwnerType`, collect exact token identities and detach all matching bindings/owner entries in one R phase; then clear canonical records for captured tokens under M.
- No public Registry synchronized method may call ItemStatusManager while holding R.

## 3. Migration
Current `ItemOwnerMigration.migrate(Object,Object)` is static synchronized on Mi and called only by Registry.bindItems (one source caller). Candidate: rename to `migrateLocked`, remove synchronized, invoke only from Manager facade under M. Current semantics remain: RAW absent no-op; RAW present/canonical absent moves map; both present canonical wins and missing slots are copied. Current before/after diagnostics are not safe to emit under M; replace with detached snapshots or emit outside facade.

## 4. Seed/cache
- `ContainerIdentitySeed.seed` public descriptor remains and becomes facade to Manager synchronized `seedContainerItems`.
- Internal seed body becomes `seedLocked`; no S monitor. `ContainerSeedRegistry` is only accessed while M is held, including `isSeeded`, `markSeeded`, `clear`.
- `clearSeeded` facade calls Manager synchronized reset/cache method.
- Existing validation and semantics stay: resolve OwnerToken and verify exact owner type/id; only WORLD_CONTAINER and MAP_CONTAINER use seeded cache; constructor seed behavior for NPCBagLootable/COMPANION remains; non-stackable slots receive InstanceId only when needed.

## 5. Persistence facade
Current public capture/restore methods are static synchronized on P, not M. Candidate:
- Preserve public descriptors. Make public methods non-synchronized and delegate to Manager static synchronized facade methods.
- Rename bodies to `captureLocked` and `restoreLocked` (static, non-synchronized), invoked only with M held.
- Capture remains detached. Deep-copy every statuses map. No live ItemRecord/status reference in Data. Serialization happens after the synchronized Manager facade returns.
- Restore: M held; coordinate Registry binding/token invalidation and seed cache baseline before version branch; clear canonical owners and set nextInstanceId=1 first. Valid version rebuilds. Null/legacy/unknown remains clean. Diagnostic dumps must not be emitted while M is held.
- Before implementation, verify no direct callers of internal Locked methods and inspect save bridge order.

## 6. Trace facade/snapshot
`ItemManagerTraceDiagnostic.logSlot` is currently static synchronized (T), and 86 callsites exist. It resolves Registry owner, reads physical Items, and reads canonical map/status while holding T.
Candidate:
- Remove synchronized from public `logSlot`.
- Add a static synchronized Manager snapshot method that resolves owner (M→R), reads canonical record, and copies diagnostic fields/statuses into a detached object/string. Physical slot fields can be captured in that same M snapshot when caller supplies Items, but no file output.
- Add a short synchronized Trace accessor for `activeOperationId`; acquire/release T separately, never nested with M/R.
- Compose diagnostic line and call `ItemStatusDebugLog.logText` after M/R/T are all released.
- `beginOperation/endOperation` retain their separate synchronized semantics pending a concurrency audit; this design does not silently redefine active operation ownership.

## 7. Diagnostic readers
- LifecycleDiagnostic: Manager snapshot under M; Registry snapshot under M→R; release before physical traversal and output. Snapshot must deep-copy status maps.
- MigrationDiagnostic: no Mi-only live canonical traversal; consume detached snapshot or remove verbose before/after calls from migration path.
- ForgeTooltipDiagnostic: no F monitor while querying Registry/Manager; snapshot first and emit after release.

## 8. Proposed implementation order within atomic Bundle A
1. Add Manager facade/internal snapshot methods and Registry internal detach/bind methods; verify descriptors/registers.
2. Redirect public Registry bind/cleanup/reset APIs through Manager facade, preserving external descriptors.
3. Convert Migration and Seed to Locked internals; remove Mi/S monitor edges.
4. Convert Persistence public wrappers + Locked bodies; deep-copy statuses and clean baseline restore.
5. Convert Trace and diagnostics to snapshot-then-output.
6. Source-wide callsite scan; monitor-edge audit; Smali register/descriptor audit; model tests.
7. Only after all Bundle A files are integrated, compile/build gate. Partial Bundle A is not safe.

## 9. Source caller count
- `ItemOwnerRegistry.bindItems`: 26 call references.
- `ItemOwnerMigration.migrate`: one call from Registry bind.
- `ItemManagerPersistence.capture/restore`: one call each from ItemManagerSaveBridge.
- `ContainerIdentitySeed.seed`: three callsites (NPCBagLootable + ContainerOwnerBindingBridge paths).
- `clearOwner`: LostInventory bridge; `unbindItems` two LostInventory and GroundLoot; `clearOwnerType` GroundLoot; `resetForNewGame` GameData.
- Trace `logSlot`: 86 source call references.

## 10. Toolchain gate
Available JDK does not provide D8/DX, Smali/Baksmali or Apktool in this session. No production patch, DEX/APK build, or runtime test is claimed.
