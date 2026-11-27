# ItemManager Bundle A — Restore semantics preservation audit (2026-11-28)

## Exact baseline
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
Source: `ItemManagerPersistence.restore(Data)`.

## Ordering and behavior verified
1. `ContainerIdentitySeed.clearSeeded()` is called before validating the input Data object/version.
2. Null Data logs `RESTORE_NULL`; it does not clear canonical Manager owners.
3. Unknown version logs `RESTORE_UNKNOWN_VERSION`; it does not clear canonical Manager owners.
4. Valid version 1 logs `RESTORE_BEGIN`.
5. Pre-restore Lifecycle dump runs before Manager owners are cleared.
6. Manager owners map is then cleared.
7. Saved owners are traversed in order. Owner is recreated through Registry `getOwner(ownerType,ownerId)`; null result skips that owner.
8. For each owner, a new slot HashMap is created.
9. Record validation skips stackable/identity-excluded records, non-positive itemId, and non-positive instanceId.
10. Valid record creates a new ItemRecord.
11. Status map is copied with `putAll` currently shallow (prototype deep-copy correction needed).
12. Record is inserted into owner slot map; max valid instanceId+1 is tracked, with minimum counter 1.
13. Owner map is installed even when its records map is empty.
14. nextInstanceId becomes max(saved nextInstanceId if positive, restored max+1, minimum 1).
15. PERSIST_IMPORT boundary logs owner map size.
16. Post-restore Lifecycle dump runs for valid, null, and unknown-version paths before return.

## Partial-failure semantics
- Seed cache is cleared before input validation.
- For valid version, canonical owners are cleared before owner reconstruction.
- No rollback is present; exception midway leaves cleared/rebuilt partial state and the counter may not yet be assigned.
- Preserve this behavior unless an explicitly separate transaction design is approved. Do not silently add rollback or all-or-nothing semantics.

## Locking implications
Current restore owns Persistence monitor P while calling Seed, Registry, Manager and LifecycleDiagnostic. This is P->S/R/M/D.
Proposed canonical routing must remove P as a lock domain and ensure valid restore mutation occurs under M.
Lifecycle dumps should not be invoked from within the mutation critical section with file output. Instead:
- pre-snapshot: detached capture/output before mutation;
- restore mutation: M gate;
- post-snapshot: detached capture/output after mutation.
This preserves the visible diagnostic stages but changes timing so logs are outside the canonical lock.

## Status
Source-backed behavior audit only. No implementation/build/runtime claim.
