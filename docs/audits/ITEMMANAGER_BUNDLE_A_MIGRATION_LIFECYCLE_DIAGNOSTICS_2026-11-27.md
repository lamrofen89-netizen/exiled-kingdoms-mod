# ItemManager Bundle A — Migration & Lifecycle Diagnostic Ownership Audit (2026-11-27)

Exact source archive: `EK ENB 3.0_src(5).zip`
SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## ItemOwnerMigration.migrate
The method is `static synchronized` on Migration class and directly accesses `ItemStatusManager.owners` (WeakHashMap). It also calls `ItemOwnerMigrationDiagnostic.dump` before and after migration and logs conflicts through ItemStatusDebugLog. This is Mi-first while mutating canonical Manager state, so it must move behind the canonical Manager gate. The migration algorithm's conflict behavior must be preserved: legacy entries are copied only when canonical lacks the slot; conflicting legacy record is logged and canonical record remains; legacy map is removed after merge loop.

## ItemOwnerMigrationDiagnostic.dump
This method directly reads the Manager owners map and traverses live per-owner HashMaps/ItemRecords, logging each record. It is unsynchronized and therefore can race with Manager mutations. It must consume a detached snapshot or be called only within a verified canonical gate, with logging outside the gate.

## ItemManagerLifecycleDiagnostic.dump
The lifecycle diagnostic directly traverses:
- Registry `owners` map;
- Registry `itemsOwners` WeakHashMap;
- Manager `owners` WeakHashMap;
- per-owner record maps and mutable statuses maps;
- physical Items slots (0..19).

It emits logs during traversal and performs physical slot sampling while traversing live structures. It is unsynchronized and can observe mixed-time state or race with mutations. It also includes identity hashes useful for diagnostics; snapshot design must preserve scalar identity-hash values, but must not retain live owner tokens, Items objects, records, status objects, or maps beyond capture. Physical sampling should be a separate phase from canonical map snapshot.

## Implementation constraints
- Preserve migration's merge/conflict semantics and order.
- Convert migration to M-first serialization without changing callsites/signatures.
- Provide diagnostic snapshot DTOs with scalar fields and copied status values; diagnostic output and physical sampling after snapshot capture.
- Any helper class introduced should avoid a class-per-skill style; a small shared snapshot helper/DTO family is preferable.
- No implementation or APK/runtime validation is claimed by this audit.
