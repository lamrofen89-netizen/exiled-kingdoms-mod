# ItemManager Bundle A — Persistence physical validation split analysis (2026-11-28)

## Source-backed behavior in baseline capture()
The current synchronized `capture()`:
1. Iterates canonical Manager owner WeakHashMap.
2. Skips non-`OwnerToken` keys.
3. Iterates each owner's records.
4. Skips records whose itemId `shouldSkipInstanceId()` returns true (stackable/identity-excluded behavior).
5. If Trace operation is active, bypasses physical validation and includes record.
6. Otherwise calls `ItemManagerPhysicalResolver.getPhysicalItemId(ownerToken,slot)` while Persistence monitor is held.
7. If resolver returns `-1`, includes record as unverified and logs.
8. If physical ID is <= 0, skips record.
9. If physical item ID mismatches record itemId, skips record.
10. Includes matched record, copying scalar identity and currently status-map reference (deep-copy scratch fixes aliasing only).
11. Writes typed record diagnostic log for include/skip cases and boundary log before return.

## Resolver API verified
- `ItemManagerPhysicalResolver.getPhysicalItemId(Object ownerToken, int slot): int`
- `ItemOwnerRegistry.findBoundObject(Object ownerToken, int slot): Object` (public synchronized baseline)

## Split design
To remove physical sampling and logging from canonical lock:
### Phase A — canonical capture under Manager lock
- Copy every eligible OwnerToken owner and all record scalar/status data into detached Data DTO.
- Capture a separate transient sampling request list containing only the required temporary OwnerToken/Items association and slot/itemId scalars, for non-stackable records.
- Capture Trace operation-active flag once.
- No logging, physical slot reads, or callbacks.
- Do not place sampling request objects into Data DTO.

### Phase B — outside Manager lock
- For each request, use the physical resolver/Items read best-effort.
- Preserve existing outcomes:
  - active-operation snapshot: include without physical validation;
  - resolver returns -1: include as unverified;
  - physical <=0: skip;
  - mismatch: skip;
  - match: include.
- Apply filtering to detached DTO data, not canonical maps.
- Emit the existing diagnostic messages after sampling.
- Discard transient request list after completion.

## Concurrency caveat
Physical contents can change between canonical capture and sampling. The output must label the phase as best-effort and not imply an atomic physical+canonical snapshot. The existing code has a narrower in-lock sampling window, but its cross-lock risk and long critical section are the reason for the split. This is an intentional tradeoff and must be visible in diagnostics/docs.

## Preserve failure semantics
Do not mutate canonical Manager state during capture. If physical sampling/logging throws, no canonical data has been changed. Current capture is read-only; maintain this.

## Status
Exact behavior and resolver signatures audited. Design checkpoint only; not yet implemented.
