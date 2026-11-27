# ItemManager Bundle A — Persistence Snapshot Ownership Audit (2026-11-27)

## Exact source
Archive: `EK ENB 3.0_src(5).zip`
SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
ZIP integrity: passed.

## Confirmed capture behavior
`ItemManagerPersistence.capture()` is `static synchronized` on the Persistence class and directly iterates the canonical `ItemStatusManager.owners` WeakHashMap and nested record HashMaps.

For each non-stackable record it:
- consults `ItemManagerTraceDiagnostic.isOperationActive()`;
- otherwise invokes `ItemManagerPhysicalResolver.getPhysicalItemId(owner, slot)` while capture is synchronized;
- logs per-record decisions while capture is synchronized;
- assigns the live `ItemRecord.statuses` HashMap directly to `RecordData.statuses`.

The status map is therefore aliased into the captured Data object, not detached. `ItemStatusManager.ItemStatus` is mutable (fields `value:J` and `expiresAt:J`).

## Confirmed restore behavior
`restore(Data)` is also synchronized on Persistence. It:
- calls `ContainerIdentitySeed.clearSeeded()`;
- emits lifecycle diagnostics;
- clears canonical Manager owners directly;
- rebuilds owners through Registry `getOwner(type,id)`;
- creates new ItemRecords and status HashMaps;
- copies saved statuses with `putAll`, which copies map entries but retains the same mutable ItemStatus value objects from Data.

Thus capture aliases the live statuses map, while restore shallow-copies the map and still aliases each mutable status object. The Data snapshot is not detached in either direction.

## Lock/latency consequences
Capture holds P while canonical Manager data is traversed, while Trace is queried, physical Items are sampled, and debug output is emitted. Restore holds P while invoking Seed, Registry, Manager state mutation, Lifecycle diagnostic, and logging. This confirms P-first lock order and long critical sections are not compatible with a simple M-first migration.

## Snapshot correction requirement
A detached RecordData must contain:
- scalar slot/itemId/instanceId values;
- a new statuses HashMap;
- newly allocated ItemStatus values copied by primitive `value` and `expiresAt` fields.

Restore must likewise create new ItemStatus instances from saved scalar values, rather than copying mutable object references.

## Verification status
This is a source-baseline audit. It does not include an implementation patch, APK build, install, or runtime validation.
