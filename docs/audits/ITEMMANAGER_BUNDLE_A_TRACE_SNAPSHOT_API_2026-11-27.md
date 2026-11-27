# ItemManager Bundle A Trace Snapshot API Audit — 2026-11-27

## Exact source baseline
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Current `logSlot` output schema
The current synchronized T method writes:
- active operation ID
- stage string
- timestamp
- owner type/id when resolved OwnerToken, otherwise RAW, or NULL
- owner identity hash
- Items/object identity hash and class name
- slot and caller-supplied physical item ID
- for Items bag slots 0..19: current physical item ID and units
- existing canonical record: itemId + instanceId, or `record=NONE`

It does not emit status-map contents. It directly reads ItemStatusManager.owners without M and resolves Registry while holding T.

## Proposed detached snapshot
New Manager method, static synchronized M, resolves owner M→R and reads canonical record under M. It returns a detached snapshot with only scalar/string fields:
- ownerType, ownerId or RAW/NULL indicator
- ownerIdentityHash
- objectIdentityHash, objectClass
- slot, callerPhysicalItemId
- recordPresent, recordItemId, recordInstanceId
- bagPhysicalItemId, bagUnits only when object is Items and slot is 0..19

The snapshot must not retain OwnerToken, Items, ItemRecord, status map, or canonical owner map references. Physical bag values may be sampled after M release because physical game state is not governed by M; this preserves current diagnostic nature rather than claiming a transactional physical snapshot.

## Proposed logSlot flow
1. Check debug-enabled flag.
2. Call Manager detached canonical snapshot (M→R, then release).
3. Snapshot activeOperationId under T in a short state-only method; release T.
4. Read physical Items slot/id/units and class/identity fields without M/R/T held where feasible.
5. Format the exact existing output fields.
6. Write log after all ItemManager monitors are released.

`logSlot` becomes non-synchronized. This removes T→R and T→canonical reads. If caller already holds M, M is reentrant and caller may continue holding M when T/output occurs; the diagnostic callsite itself cannot release caller's monitor. This is a remaining latency/lock-scope caveat, but no T→M/R reverse edge remains.

## Global operation state
Current Trace operation ID/type/depth is global, not thread-owned; synchronized begin/end do not prevent two threads from being grouped as nested. Bundle A preserves current grouping policy unless separately changed. Snapshotting operation state under T makes the read consistent, but does not fix thread attribution. Concurrent caller behavior remains unproven.

## Callers and monitor contexts
- `logSlot`: 86 source callsites (source scan), current T synchronized.
- Many calls originate inside ItemStatusManager M transaction methods, creating M→T.
- Current `logSlot` resolves Registry and reads canonical owners while T is held, supporting T→R and unsynchronized canonical reads.
- `ForgeTooltipDiagnostic` has zero current direct callsites; dormant synchronized F→Registry/Manager path remains a future activation concern.

## Implementation gate
The snapshot descriptor/class is provisional. Prefer a new helper snapshot class over expanding existing methods. Register budgets and exact descriptors must be Python-checked. No production Smali changes, assembly, DEX/APK build or runtime tests.
