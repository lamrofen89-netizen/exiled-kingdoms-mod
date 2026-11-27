# ItemManager Bundle A — Lifecycle diagnostic snapshot design (2026-11-28)

## Exact baseline source
`ItemManagerLifecycleDiagnostic.dump(String)` reads and logs:
- scalar nextInstanceId;
- Registry owners map size and entries (OwnerToken type/id + identity hash);
- Registry Items bindings map size and entries (Items identity hash, class name, owner token identity);
- Manager owners weak map size and owner entries;
- per-owner records count and record keys;
- ItemRecord itemId/instanceId and status map key/value/expiry;
- physical Items slots 0..19 (itemID and units).

## Problems
The diagnostic traverses Registry and Manager mutable structures without synchronization, while writing output during traversal. It can race with mutation, observe mixed-time state, and can retain no stable representation of what was observed. Physical Items getters are mixed into structural traversal.

## Detached snapshot proposal
Create a small shared diagnostic snapshot DTO (one helper class, not one class per record) containing only:
- header scalars: stage string, timestamp, nextInstanceId, map sizes;
- preformatted immutable strings for Registry owner and binding lines;
- Manager owner identity hash/type/id scalars;
- record keys, itemId, instanceId;
- status key, value, expiry scalars;
- physical sample requests separated from structural data.

No OwnerToken, Items, ItemRecord, ItemStatus, HashMap, WeakHashMap, or Entry objects should escape the canonical Manager gate in the detached snapshot.

## Physical sampling
Physical Items reads are not canonical ItemManager state. Do not perform slot reads or file output inside the snapshot gate. Sampling should be a separate diagnostic phase after snapshot creation. If a physical reference is required for sampling, use a transient request list and discard it immediately after sampling; it must not be stored in the detached snapshot or persistence DTO.

## Output
Build log lines from the detached snapshot and write them after the canonical gate has been released. This preserves coherent canonical state and reduces monitor hold time.

## Integration dependency
This design depends on all Registry and Manager mutations using the canonical `ItemStatusManager.class` gate. The scratch Registry/Seed/Trace/Forge facades are separate prototypes and have not yet been combined. Until integration, wrapping LifecycleDiagnostic alone would not guarantee coherent Registry traversal.

## Status
Design/audit checkpoint only. No implementation or build claim.
