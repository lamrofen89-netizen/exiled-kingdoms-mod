# ItemManager architecture and invariants

## Purpose

Track individual identity for non-stackable items using ItemRecord / InstanceId while items move between supported owners and slots.

## Owner model

Owner tokens observed in the project include:

- `HERO:PLAYER`
- `GROUND_LOOT:<level>:<loot-id>`
- `MAP_CONTAINER:<level>:<x>:<y>`
- `WORLD_CONTAINER:<id>`
- `COMPANION:<npc>:<spawn-id>`

Exact token construction must be verified against the current Smali before changes.

## Transfer principles

1. Capture the source record before physical mutation.
2. Confirm the physical destination and exact slot after mutation.
3. Move the existing record and preserve its InstanceId.
4. Do not infer a destination slot from an add method's boolean return value.
5. For stackable merge, identify the pre-existing destination stack slot.
6. For physically empty slots, ensure no useful stale status record remains before binding or transferring.
7. If postconditions fail, preserve diagnostic evidence rather than deleting the source record blindly.

## Important observed API semantics

- `Items.i(itemId)` removes the first matching item ID, not a caller-selected slot.
- `Items.j(slot)` is the exact-slot removal path.
- `Items.a(II)Z` returns a boolean; it is not a destination slot index.
- `ItemStatusManager.transferSlotIfMatches` requires a matching source record and an empty destination status slot; it transfers the existing record object.
- `ItemStatusManager.transferSlot` can overwrite destination status and must not be used casually for pickup.
- `ItemOwnerRegistry.bindItems` performs owner binding/migration; it does not itself create item records.
- `clearOwner` and `clearOwnerType` have different cleanup behavior; verify exact implementation before relying on either.

## Narrow bridge responsibilities

- `GroundLootPickupBridge`: only non-stackable Ground Loot → hero backpack pickup.
- Companion exchange, companion drop, batch pickup, equipment, and shop sale are distinct flows. Use separate hooks/bridges rather than broadening the Ground Loot bridge.

## Open questions

- Batch TAKE ALL transfer and rollback safety.
- Companion equipment owner binding and cross-owner swaps.
- Hero → Companion source cleanup and exact destination identity.
- Shop sale identity cleanup.
- Persistence/rebind across save/load.
- MapContainer and WorldContainer binding.
