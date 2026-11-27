# ItemManager Bundle A — Persistence two-phase capture semantic model (2026-11-28)

## Scope
Model-only verification for the proposed split of `captureCore()` physical validation. No Smali transformation was made in this checkpoint.

## Old capture decisions preserved in static model
For identity-eligible records:
- Trace operation active: include without physical sampling.
- Resolver `-1`: include as unverified.
- Physical ID <= 0: skip.
- Physical ID mismatch: skip.
- Physical ID == canonical record itemId: include.

Identity-excluded/stackable records are skipped. OwnerData is retained even when its records list is empty. Included records preserve slot/itemId/instanceId/status values.

## Proposed two phases
Phase A under canonical M: detached copy of owner/record/status values and transient validation requests; no physical reads or logging.
Phase B outside M: apply the same decisions to detached DTO and emit diagnostics. Physical sampling is best-effort and must be labelled as such because physical state may change between phases.

## Python model
A random equivalence test ran 500 generated cases varying owner counts, record counts, slots, identity eligibility, status data, Trace-active state, and resolver outcomes (-1, 0, positive match/mismatch values).

Results:
- Old model output == split model output: 500/500.
- Record inclusion decisions/log classifications matched: 500/500.
- Owner preservation and status values matched.

This test proves equivalence only when physical results are stable between phases. It does not model actual game threading, Smali execution, resolver side effects, or exceptions.

## Next implementation
Implement the split with a transient Work/Candidate DTO and run static Smali checks plus model tests. Keep owner-token/physical references transient and discard them after Phase B. No live ItemRecord/ItemStatus/Map references may escape Phase A.
