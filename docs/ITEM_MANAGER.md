# ItemManager architecture, invariants and current audit status

**Last consolidated:** 2026-11-13  
**Detailed latest journal:** [Logs 67, 69 and 73](audits/ITEMMANAGER_LOG67_69_73_2026-11-13.md)

## Purpose

Track individual identity for non-stackable items using ItemRecord / InstanceId while items move between supported owners and slots. ItemManager is a universal identity and ownership foundation. Future item upgrading / smithing mechanics belong in separate systems and are outside this audit.

## Owner model

Owner tokens observed in the project include:

- `HERO:PLAYER`
- `GROUND_LOOT:<level>:<loot-id>`
- `MAP_CONTAINER:<level>:<x>:<y>`
- `WORLD_CONTAINER:<id>`
- `COMPANION:<npc>` (exact owner ID format must be verified against current Smali)

## Non-stackable-only identity invariant

- One physical non-stackable item has one InstanceId. That ID follows the item through transfers.
- Stackable items are tracked by itemId and quantity in the slot; they must not receive individual InstanceIds.
- Do not regenerate an existing valid InstanceId during owner binding, save/load, reorder or transfer.
- The central creation gate is `ItemStatusManager.getRecord(Object;IIZ)ItemRecord`; the current v1 guard prevents create-capable requests from assigning InstanceIds to stackable items.
- Do not duplicate stackable checks across every caller unless a new path bypasses the central gate.

## Transfer principles

1. Capture the source record before physical mutation.
2. Confirm the physical destination and exact slot after mutation.
3. Move the existing record and preserve its InstanceId.
4. Do not infer a destination slot from an add method's boolean return value.
5. For stackable merge, identify the pre-existing destination stack slot.
6. For physically empty slots, ensure no useful stale status record remains before binding or transferring.
7. If postconditions fail, preserve diagnostic evidence rather than deleting the source record blindly.

## Important observed API semantics

- `Items.i(itemId)` removes the first slot matching an item ID; it is not a caller-selected slot.
- `Items.j(slot)` is the exact-slot removal path.
- `Items.a(II)Z` returns a boolean, not a destination slot index.
- `ItemStatusManager.transferSlotIfMatches` requires a matching source record and an empty destination status slot.
- `ItemOwnerRegistry.bindItems` performs owner binding/migration; it does not itself create item records.
- `clearOwner` and `clearOwnerType` have different cleanup behavior; verify exact implementation before relying on either.

## Narrow bridge responsibilities

- `GroundLootPickupBridge`: only non-stackable Ground Loot → Hero backpack pickup.
- Ground Loot owner binding and lazy identity initialization are separate responsibilities.
- Companion exchange, companion drop, equipment, shop sale, containers and TAKE ALL are distinct flows. Use separate narrow hooks rather than broadening an unrelated bridge.
- GroundLootCapacityGuard limits manual Grimoire drop to 20 occupied Ground Loot slots. It does not block automatic TAKE ALL overflow.

## Latest confirmed evidence

- STORE, single-item container TAKE, MapContainer TAKE ALL (including Hero backpack overflow to Ground Loot), and Ground Loot TAKE ALL fixes have prior runtime confirmations recorded in the historical audit journal.
- Ground Loot manual 20-slot guard: warning and refusal confirmed by the user in game.
- Log 73 (2026-11-13) exposed a new gap: a fresh spider drop, itemId 575 (Dagger of Poison), entered Ground Loot without an InstanceId and then reached the Hero backpack via TAKE ALL without one.
- Root cause: `GroundLootBridge.bindLoot(Loot)` binds the owner but does not create missing ItemRecords; `TakeAllIdentityTransfer` only transfers an existing source record.
- The latest supplied Smali baseline does not yet contain the proposed lazy initialization pass.

## Current baseline

- Archive: `smali(20261113-044839).zip`
- SHA-256: `6d4e0a1a1a747f42862a5954ade8a037d3785825f7e78d909dff7fbe6fee6700`
- 4,918 ZIP entries; ZIP CRC passed.
- GroundLootBridge SHA-256: `3c9f800e1db57e08cc1ed62222cc1bfbe995f21f57624ad8072105f2a8f23bf1`.

## Remaining actionable audit gaps

1. Fresh Ground Loot non-stackable drops must receive InstanceIds at owner initialization, before TAKE / TAKE ALL.
2. Ankh of Life consumption (itemId 2613) uses destructive ID-based removal without verified exact-slot ItemRecord cleanup.
3. Black Shard cleanup (itemIds 2600 and 2601) removes items from WorldContainer, Hero backpack and lostBackpack without explicit per-slot ItemRecord cleanup.

Conditional / deferred:
- `Items.ekPurge()` can leave a stale ItemRecord if an invalid item definition is purged; no ordinary gameplay reproduction is established.
- Loot merge destination overflow remains a low-priority stress-case failure-propagation concern.
- Do not patch speculative paths without current Smali verification and runtime evidence.

## Required workflow

- Before any Smali change, inspect the exact current `smali.zip` and verify every method/field signature and register constraint.
- Prefer a new helper and minimal hooks; do not globally alter shared removal methods.
- Use Python for Smali archive analysis and patch construction.
- Patch ZIPs must contain only new or modified files.
- Keep static inspection, Apktool build, and in-game runtime confirmation as separate statuses.
- Never claim an APK was built or tested unless it actually was.
- Keep raw debug logs out of this repository; publish audit summaries and SHA-256 hashes instead.
