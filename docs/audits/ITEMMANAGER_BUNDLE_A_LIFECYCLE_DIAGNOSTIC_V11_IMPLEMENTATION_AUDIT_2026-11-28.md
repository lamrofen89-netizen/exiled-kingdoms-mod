# ItemManager Bundle A — LifecycleDiagnostic snapshot implementation audit (2026-11-28)

## Source and overlay
- Baseline: `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
- Overlay under review: `ItemManager_BundleA_COMBINED_scratch_v11_20261128.zip`, SHA-256 `c0428c1eca9551ce72aff6eaa0f36eac606badfba0b5fd98088417e780324eda`.
- This audit is source/overlay analysis only; no production Smali edit, assembly, APK build or runtime test in this checkpoint.

## Actual v11 route
`ItemManagerLifecycleDiagnostic.dump(String)` is a non-synchronized public wrapper and calls Manager's synchronized `dumpItemManagerLifecycle(String)`. That facade calls `dumpCore(String)`. The full dump therefore executes under canonical M.

## Canonical live traversal in dumpCore
The implementation currently:
1. Builds and emits a header with time, nextInstanceId, and sizes of Registry owners, Registry itemsOwners and Manager owners.
2. Traverses Registry owners and emits owner-key/token identity.
3. Traverses Registry itemsOwners and emits object identity/class and token identity.
4. For Items bindings, samples physical slots 0..19 through `Items.e(I)`, emits non-empty itemId/units.
5. Traverses Manager owners and each per-owner slot map; emits ItemRecord itemId/instanceId through `ItemStatusDebugLog.logRecordObject`.
6. Traverses each ItemRecord status map and emits status key/value/expiresAt through `logStatusSnapshot`.
7. Emits footer.

## Risk
- M is held for all map traversal, physical reads, StringBuilder formatting and logger/file output. The diagnostic is lock-coherent, but it can prolong global lock latency.
- It passes live owner/record/status objects to diagnostic helpers while still under M. Current helpers resolve/format/log synchronously; they do not retain those references, but this couples the diagnostic implementation to helper behavior.
- Existing output includes identity hashes. Any detached design must preserve the sampled hashes, not call identityHashCode on later objects.
- Physical sampling currently happens while M is held. A snapshot design may move physical sampling outside M, but this changes the consistency window: canonical data is sampled at time A, physical bag state at time B. The output must make that distinction explicit or keep physical sampling under M if strict correlation is preferred.

## Detached snapshot design options
### Preferred, conservative split
- Manager facade captures canonical-only scalar/string DTOs under M: counters, owner key/type/id, token identity hash, binding object identity hash/class, record slot/itemId/instanceId, status key/value/expiresAt.
- DTO contains no live OwnerToken, ItemRecord, ItemStatus, HashMap, or WeakHashMap references.
- LifecycleDiagnostic formats/emits canonical lines after facade returns.
- Physical Items sampling remains a separate post-lock phase using a temporary strong-reference worklist of Items objects captured during Phase A. Sample slot 0..19 with `Items.e(I)`; log physical samples outside M. Label canonical snapshot and physical observation separately, and include capture/sample timestamps if the existing diagnostic schema can tolerate it.
- To avoid a large refactor of output formatting, first build detached line strings under M and then perform only logger writes outside M. This reduces lock-held I/O but still holds M for formatting. A second iteration can move formatting out using DTOs.

### Lock/semantics requirements
- Preserve public `dump(String)V` descriptor.
- Public call routes through M for canonical capture only; no direct canonical map traversal outside M.
- No Registry R acquisition from post-lock formatting.
- No ItemRecord/ItemStatus/live map references in returned snapshot.
- Logging must happen after the synchronized Manager capture returns.
- Physical read exceptions should preserve diagnostic best-effort behavior and must not mutate canonical state.
- Avoid converting the diagnostic into a new transaction or lifecycle mutation.

## Validation plan for implementation
1. Structural Smali checks: method descriptors, registers, p-register boundaries, wide pairs, literal range, invoke word counts, branch labels, duplicate methods.
2. Overlay-aware internal invoke resolution, including every new DTO constructor/helper.
3. Callsite route check: capture method has only M-first route; post-lock dump consumes detached data only.
4. Model tests: canonical snapshot immutability after source mutations; status deep-copy; empty-owner/token cases; binding identity/hash capture; physical sampling outside canonical lock; exception isolation.
5. ZIP CRC and changed-only contents.
6. User build/runtime gate: trigger lifecycle snapshots during save/load/new game and verify output completeness and no gameplay regression. Assistant has not performed Apktool build or game test.

## Conclusion
v11 LifecycleDiagnostic is still a synchronized live dump, not the detached snapshot model referenced by earlier planning. The next implementation should split canonical capture from output, with physical sampling explicitly treated as a later observation. Until implementation and structural validation are complete, v11 remains scratch-only.
