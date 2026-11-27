# ItemManager Java Migration — Transfer/Owner Adapter Contract (IM-J1/J2 prep)

Date: 2026-11-27
Branch: forge-java-migration
Status: contract/design only; no production Smali or Java integration changed.

## Why this checkpoint

The isolated IM-J1 state core now has 51 passing checks for state operations, validated transfer and validated swap. The next migration risk is not the map operation itself: it is resolving stable owners and physical slots correctly before invoking the state core.

This document defines the boundary to implement next. It is based on the 2026-11-27 ItemManager Java migration audit and the current prototype. It does not replace the requirement to inspect a fresh user Smali archive before any production edit.

## Ownership contract

- Owner resolution remains adapter responsibility. The pure Java state core receives stable, already-resolved owner keys/tokens only.
- Do not invent or duplicate an owner registry in the Java core.
- Preserve ownerType + ownerId token identity and current weak physical-object binding behavior in the production compatibility layer.
- Hero, each Companion, Ground Loot and container owners remain distinct.
- Bind/unbind/migrate/clear lifecycle semantics must be audited as a single boundary with ItemStatusManager; do not migrate one side while the other retains hidden state.
- A transfer between owners moves the exact existing ItemRecord reference. It must not create a new InstanceId or clone statuses.
- Owner migration must not be confused with physical inventory mutation. The adapter validates physical slot/itemId and transaction outcome; the core moves identity state only.

## Exact-slot transfer contract

For each transfer adapter:

1. Capture the source stable owner, exact physical source slot, source itemId and existing record/InstanceId before physical mutation.
2. Validate that source record's itemId matches the expected physical item.
3. Perform or observe the physical game mutation using the existing game path.
4. Resolve the destination stable owner and exact destination physical slot after mutation.
5. Read destination physical itemId from that exact slot.
6. Call the validated state operation with observed physical values.
7. On success, source record is removed and the same record reference is bound at destination.
8. On failure, do not create identity or perform broad cleanup. Report only actionable failure/anomaly.

The core must never scan inventory slots by itemId to choose a source slot when the transaction already supplies a physical source slot. Any legacy path that lacks an exact slot must be separately audited and may use a narrowly scoped resolver only after verifying duplicate-item behavior.

## Stackable and identity eligibility

- Physical stackability is not the same as InstanceId eligibility.
- Stackable transfers must not create per-stack identity records.
- Preserve the current identity-eligibility rules and source APIs; do not infer them from item names or UI.
- Ground Loot pickup remains Hero-only and uses its dedicated bridge. It is not a universal transfer route.

## Destination semantics

- The simple transferSlot operation has a caller precondition: the physical destination is empty. It can displace a destination state record; this behavior is retained only for compatibility.
- The validated transfer path rejects a matching destination record as occupied.
- A mismatched destination record may be treated as stale only when the adapter confirms the physical destination now contains the expected transferred itemId.
- If the destination is empty/unknown physically, failed validation must leave the source record unchanged and must not remove destination state.

## Owner/transfer test matrix for the next prototype step

| Scenario | Expected core/adapter result |
|---|---|
| Same owner, different slots | Preserve exact record and InstanceId; physical slot validation governs |
| Hero → Companion | Move same record reference; stable owner tokens distinct |
| Companion → Hero | Same, without Hero owner being raw/unbound Items |
| Hero → Ground Loot | Dedicated bridge; preserve exact identity |
| Ground Loot → Hero pickup | Hero-only pickup bridge; preserve exact identity |
| Container → Hero/Companion | Exact source and destination slot validation |
| Destination occupied by matching item | Reject as occupied; no mutation |
| Destination stale record, physical item confirms incoming item | Replace stale destination record and move source record |
| Destination stale record, physical item does not confirm incoming item | Reject; both records unchanged |
| Missing/unresolved owner | Reject/no creation |
| Duplicate itemId in source inventory | Exact source slot wins; no itemId scan substitution |
| Stackable | No InstanceId record transfer |
| Transfer fails physically | No identity move; no broad cleanup |
| Owner unbind/rebind | Existing lifecycle contract preserved; no duplicate owner token or second map |

## Required next implementation work

1. Inspect the latest user-provided Smali archive and revalidate exact owner registry, transfer bridge and ItemStatusManager APIs.
2. Census all transfer callsites that pass exact slots versus itemId-only paths.
3. Add prototype tests for stable-owner separation, missing owner, exact-slot duplicate itemId, same-owner move, owner migration/binding lifecycle and failed physical mutation.
4. Define compatibility adapter methods that return/use existing ItemRecord references, not copied DTOs.
5. Only then prepare a narrow Type B patch for a single verified bridge/facade seam.

## Non-scope

- No persistence port.
- No save format change.
- No owner registry rewrite.
- No broad stale-record cleanup.
- No ItemRecord/ItemStatus descriptor change.
- No DEX/APK build or runtime claim.
