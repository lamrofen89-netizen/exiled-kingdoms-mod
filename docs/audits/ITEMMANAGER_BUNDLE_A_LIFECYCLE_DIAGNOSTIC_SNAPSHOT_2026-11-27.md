# ItemManager Bundle A Lifecycle Diagnostic Detached Snapshot Audit — 2026-11-27

## Source baseline
EK ENB 3.0_src(5).zip, SHA-256 94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293.

## Direct Registry field scan
- ItemOwnerRegistry.owners: 7 method references in Registry class plus LifecycleDiagnostic.
- ItemOwnerRegistry.itemsOwners: 8 method references in Registry class plus LifecycleDiagnostic.
- External direct reader: ItemManagerLifecycleDiagnostic.dump(String), unsynchronized, no explicit monitor.
- Registry methods are the only other field access. This supports an encapsulation gate: after diagnostic conversion, no external direct Registry map traversal should remain.

## LifecycleDiagnostic current behavior
It emits:
1. snapshot header: stage/time, nextInstanceId, owners-map count, Items-binding count, canonical status-owner count;
2. every owner key + token identity hash;
3. every Items binding: Items identity/class + owner identity hash;
4. physical non-empty bag slots (0..19): itemId/units;
5. every canonical owner map: owner identity + record count;
6. every record: slot/itemId/instanceId;
7. every status: key/value/expiresAt;
8. snapshot end marker.

Direct live traversal is currently unsynchronized. It can race with canonical or Registry mutations and encounter concurrent map changes. Physical reads are diagnostic only.

## Proposed detached capture
Manager static synchronized M method captures canonical and Registry snapshot under M→R:
- nextInstanceId and map counts;
- owner key + token identity hash (and ownerType/id when token);
- Items binding identity hash/class + owner identity/type/id;
- canonical owner identity, record slot/itemId/instanceId;
- status key/value/expiresAt copied by value;
- temporary strong references to bound Items objects for post-lock physical sampling.

No ItemRecord, ItemStatus, canonical map, or OwnerToken references retained in snapshot DTO. Temporary Items references exist only in diagnostic worklist so weak-map keys remain alive while physical evidence is sampled; they are not logged as references.

Physical slot reads occur after M/R capture and outside Registry/canonical locks when caller context permits. If dump is invoked from an existing M caller, M remains held by caller; diagnostic I/O under M is a known temporary latency risk.

## Caller contexts
Direct dump callsites:
- GameLevelData.E() — no synchronized declaration/monitor-enter.
- GameData.N() — no synchronized declaration/monitor-enter.
- Serializer.a(II) — no synchronized declaration/monitor-enter.
- ItemManagerPersistence.restore(Data) — synchronized P currently; proposed public wrapper becomes non-synchronized and delegates to M. Internal restore may call capture helper under M.

## Output strategy
Keep diagnostic text labels/field order where feasible, but format from detached snapshot. logRecordObject currently calls logRecord, which resolves Registry and logs; snapshot emitter should use detached fields directly to avoid reacquiring Registry per record and avoid live record refs. logStatusSnapshot can be replaced by formatting detached status values. This avoids diagnostic output calling public M-first read facades while a caller already holds M (reentrant is safe, but unnecessary).

## Model
ItemManager_BundleA_LifecycleDiagnosticSnapshot_Model_2026-11-27.zip
SHA-256: e6a6409c74eedeca2f5de7e40959ff0d34f539422be9f55ca2ef1dd81aca95a1
- ZIP integrity PASS.
- Python model PASS checks=12.
- Checks scalar record/status copy, Registry identity hashes, counts, InstanceId counter and temporary physical worklist.
- Model-only; no production changes/build/runtime tests.

## Implementation gate
Replace direct diagnostic field traversal with Manager snapshot facade before Bundle A acceptance. Source-wide scan must confirm no external direct references to ItemOwnerRegistry.owners/itemsOwners. No production Smali changes, assembly, DEX/APK build, or runtime tests.
