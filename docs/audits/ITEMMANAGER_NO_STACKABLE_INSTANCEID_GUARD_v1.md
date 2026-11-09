# ItemManager audit: prevent InstanceId creation for stackable items

Date: 2026-11-09  
Status: runtime-confirmed for the tested open/inspection/persistence session.

## Problem

Opening hero and companion grimoires created personal InstanceIds for stackable inventory items even though stackable items are tracked by itemId and quantity, not by per-item identity.

The pre-patch `item_manager_debug_2.txt` showed 28 unnecessary IDs across two cycles for 14 stackable items. The creation path was not persistence restore: it was create-capable lookup from inventory synchronization and grimoire equipment/backpack rendering.

## Verified source path

The current source archive was inspected directly:

- `smali/net/fdgames/mod/ItemStatusManager.smali`
  - `getRecord(Object;IIZ)ItemRecord`, `.locals 10`, creates a new record when its create argument is true.
  - `getInstanceId(Object;II)J` calls `getRecord(..., true)`.
  - `isStackableItem(I)Z` already exists and checks `Rules.f(itemId).booleanValue()`.
- `smali/net/fdgames/mod/HeroItemManagerBridge.smali`
  - `sync(Items, CharacterInventory, CharacterSheet)V` requests InstanceIds for backpack/equipment items without a stackable check at those call sites.
- `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`
  - create-capable InstanceId calls occur for equipment and backpack slots.
- Persistence capture/restore already filters stackable items.
- `ItemOwnerRegistry.bindItems` is owner binding/migration, not a general record-creation source.
- `GroundLootPickupBridge` already checks stackable status and remains intentionally restricted to non-stackable GROUND_LOOT → hero backpack pickup.

## Patch

Patch: `ItemManager_NoStackableInstanceId_guard_patch_v1.zip`

- ZIP SHA-256: `54dffd997a005a250aebbe7e97268e49af479a543c073ec2372ff0aefd78f08e`
- Contains exactly one file: `smali/net/fdgames/mod/ItemStatusManager.smali`
- Patched file SHA-256: `125824125a033e4b445d7753b8e4ed6c067ce315b36b2293d7618d9b430c992e`
- Original file SHA-256 in the input archive: `9ed1e85eadd196554dc713828c55cc8265c3aee4e0f433bbed68e5a58af540e6`

The guard is centralized in `getRecord()`: for create-capable requests, invalid item IDs (<= 0) and stackable item IDs return null. Read-only requests (`create=false`) are unchanged. No `.locals` growth and no caller classes were modified.

## Exact input baseline

- Archive: `smali.zip`
- Size: 5,573,377 bytes
- SHA-256: `d40da604bc23327ce596fc4bf7c19bcf9272d59902697baf6b4c55975929fb66`
- ZIP entries: 4,903
- Smali files: 4,686
- Total uncompressed Smali payload: 35,028,360 bytes

The supplied archive is the unpatched input baseline. The user installed the patch ZIP separately. Do not claim that the original archive itself contains the patched ItemStatusManager.

## Runtime evidence

Post-install log: `item_manager_debug_3.txt`

- SHA-256: `6828a3f25931288070c617ce01653f04a2e7baa618d7e1586f0efe03883df740`
- 3,475 lines; 315,499 bytes.

Observed markers:

| Marker | Count |
|---|---:|
| CREATE | 0 |
| PERSIST_CAPTURE_INCLUDE | 130 |
| PERSIST_RESTORE | 4 |
| VERIFY_PROBE_OK | 6 |
| INV_SWAP | 6 |
| SAVE_WRITTEN | 2 |
| Exception | 0 |
| FATAL | 0 |
| ERROR | 0 |

### Interpretation

1. No new ItemRecords were created in the tested session.
2. Stackable items in hero and companion/container inventories appeared as `NO_RECORD`, which matches the project invariant.
3. Existing non-stackable IDs remained readable.
4. Observed inventory slot swaps kept the IDs with their physical items.
5. Persistence capture and restore retained existing records; observed `nextInstanceId` remained 502.
6. No explicit `TRANSFER` or `GROUND` markers were present. This log does not prove the full hero/companion/ground transfer route.

## Decision

Keep v1 unchanged. Do not rewrite `HeroItemManagerBridge`, `GrimoireCompanionGearV5`, or Persistence without new evidence. The central guard solves the observed stackable-ID creation defect with a narrow change.

## Build status

No APK build was performed in this audit environment. The user installed the patch and supplied runtime evidence. Do not describe the patch as independently rebuilt here.

## Next test

Trace one non-stackable physical item through the complete route:

1. Hero backpack → companion backpack.
2. Companion backpack → hero backpack.
3. Hero or companion backpack → ground.
4. Ground → hero backpack pickup.
5. Save/reload after transfer.

Record the same InstanceId at every stage. Keep the existing restriction that only the hero picks up ground loot; do not broaden `GroundLootPickupBridge` to companion inventories.
