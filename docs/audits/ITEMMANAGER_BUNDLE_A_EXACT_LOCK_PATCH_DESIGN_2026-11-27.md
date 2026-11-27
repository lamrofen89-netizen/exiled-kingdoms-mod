# ItemManager Bundle A exact lock patch design — 2026-11-27

## Scope
This document converts the source-supported lock graph into a file-level implementation design. It is design-only: no production Smali was changed, assembled, or runtime-tested.

Source baseline: `EK ENB 3.0_src(5).zip` (SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`).

## Canonical lock
- M = `ItemStatusManager.class` monitor; protects canonical owners map, ItemRecord/status contents, InstanceId counter and canonical reset.
- R = `ItemOwnerRegistry.class` monitor; protects Registry owners and Items bindings.
- Candidate order: **M → R**. No path may hold R, T, Mi, P, or S and then acquire M.
- Diagnostics and file I/O occur after detached snapshots and lock release.

## File-by-file design

### `ItemOwnerRegistry.smali`
- Read-only `getOwner`, `resolveOwner`, `findBoundObject`: Registry-only read operations; never acquire M.
- `bindItems`: remove implicit Registry-only synchronized entry; route through an M-first entry. Under M, perform Registry token resolution/binding under R, then migrate RAW records under M. Do not hold R while migration runs.
- `clearOwner`: preserve source semantics: remove owner-map entry and canonical records, but **do not detach Items→Token bindings**. Implement as M facade; Registry lookup/detach is not needed for binding removal.\n- `unbindItems`: two-phase exact-token cleanup. Under R remove only the requested Items binding; if no other binding points to the exact Token, detach its owner-map entry only if identity matches. After R release, clear canonical records under M. Shared bindings preserve records.\n- `clearOwnerType`: preserve source semantics: collect tokens in the owner map and remove those entries; clear canonical records for those tokens under M; then remove all matching-type Items bindings under R, including bindings whose token was not in owner map. Delayed cleanup must not delete a new same-key token. Do not unify these three APIs into one generic detach behavior.
- `resetForNewGame`: remove standalone split-reset authority; invoke only through lifecycle coordinator holding M then R, plus seed cache reset.
- Smali monitor handling must be exception-safe. Do not add monitor-enter without a matching monitor-exit on every normal/exceptional path. Prefer a narrow verified helper rather than duplicating complex monitor/finally blocks.

### `ItemOwnerMigration.smali`
- Remove independent Mi monitor.
- Migration is called only with M already held.
- RAW absent: no-op. RAW present/canonical absent: move map reference. Both present: canonical wins and only missing slots are copied, preserving current semantics.
- Diagnostics must not read canonical records under Mi-only protection.

### `ContainerIdentitySeed.smali` and `ContainerSeedRegistry.smali`
- Seed creation and seeded-cache check/mark/clear become part of M-protected operation.
- Remove standalone S monitor from seed/reset paths; no S→M or S→R ordering.
- Preserve existing behavior: only WORLD_CONTAINER/MAP_CONTAINER are cached once per Items object; NPC/companion constructor seeding behavior remains unchanged.
- Identity validation against resolved owner remains.

### `ItemManagerPersistence.smali`
- Capture/restore must run under M, not independent P.
- Capture creates detached Data: owner/slot/record metadata and **deep-copied statuses HashMap**, not a live statuses reference. Physical reconciliation and diagnostics should consume snapshot/evidence outside M where safe.
- Save serialization remains after snapshot lock release.
- Restore begins with clean canonical baseline (owners empty, nextInstanceId=1, seeded cache cleared) before version branching. Current valid version rebuilds; null/legacy/unknown leaves clean baseline.
- Registry token/binding invalidation must be coordinated by lifecycle boundary; clearing only canonical map is insufficient.

### `ItemManagerTraceDiagnostic.smali`
- `logSlot` must not hold T while calling Registry or reading canonical Manager maps.
- Caller builds detached diagnostic data under M (and M→R if token resolution is needed), then releases locks and submits it to Trace/log output.
- Operation-ID synchronization can remain separately protected only after checking its concurrency semantics; do not silently change active-operation model in Bundle A.

### Diagnostics
- `ItemManagerLifecycleDiagnostic.dump`: replace live multi-map traversal with detached canonical snapshot under M; Registry snapshot M→R; physical evidence and output after release.
- `ItemOwnerMigrationDiagnostic.dump`: consume a snapshot; Mi does not protect canonical writers.
- `ForgeTooltipDiagnostic`: do not hold F while querying Registry/Manager; snapshot first, emit after release.
- All status maps copied deeply. No diagnostic/file logging while M/R held.

## Bundle A acceptance gate
1. No canonical map/counter/status access outside M.
2. No R→M, T→R/M, Mi→M, P→M, or S→M/R lock edge.
3. bind+migrate race: M-first; RAW migration is atomic relative to canonical transactions.
4. Two-phase cleanup: shared owner binding, last unbind, delayed exact-token cleanup, same-key new token all pass.
5. Seed/reset race and idempotent seed pass.
6. Persistence capture detached from later mutations; restore current/null/legacy/unknown policies pass.
7. Lifecycle and Migration diagnostic readers produce coherent snapshots; no live HashMap iteration outside locks.
8. Java/model stress plus Smali register/descriptor review; APK build/runtime tests are separate required gates.

## Important implementation limitation
The current toolchain available in this work session lacks D8/DX, Smali/Baksmali and Apktool. Therefore Bundle A is not yet production-ready and no build/runtime claim is made. This design intentionally avoids issuing a partial patch because partial lock migration can introduce a new inversion.
