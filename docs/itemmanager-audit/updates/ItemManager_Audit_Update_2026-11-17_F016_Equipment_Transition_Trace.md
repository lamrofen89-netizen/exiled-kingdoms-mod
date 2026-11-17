# F-016 equipment transition trace — 2026-11-17

## Source baseline

Latest uploaded archive inspected in this continuation:

- File: `smali.zip`
- SHA-256: `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`
- Size: 5,626,348 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC: passed.

This differs from the previously documented baseline `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. The new archive is therefore treated as a separate inspected source baseline. Log 4 remains runtime evidence for the APK used in that test; source observations from this archive are not automatically attributed to that APK unless the build provenance is established.

The current archive contains the exact `Serializer.smali` file from `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip` (SHA-256 `c01dabb31e059a5f4003ebe2854c8703d51afc8c7c91a062860d5559aaea36bb`). Its post-restore order is:
1. `ItemManagerPersistence.restore(itemManagerData)`;
2. `HeroItemManagerBridge.syncCurrentHero(GameData.O())`;
3. `GroundLootBridge.bindLevel(GameLevelData.s())`.

This confirms that the candidate Serializer patch is integrated into the newly uploaded archive. No APK build was performed in this audit.

## F-016 — confirmed reverse-reconciliation gap

Log 4 remains the runtime evidence:
- HERO equipment slots 105–108 and COMPANION:adaon slot 111 had physical itemId 0 while retaining ItemRecords.
- Those records survived the post-restore boundary and were included by a later persistence capture.
- No duplicate numeric InstanceId was found.

The new source inspection confirms that the general reverse pass is still absent:
- Hero and companion equipment audits inspect occupied physical slots; empty equipment slots are skipped.
- Hero and companion gear rendering only calls `getInstanceId()` when a physical item is present.
- Persistence capture serializes canonical owner records without checking that the physical slot still contains the recorded item.
- Persistence restore reconstructs records without comparing them with physical inventory contents.

## Hero equipment and Lost Inventory paths

The current source already contains `LostInventoryIdentityBridge`; the earlier note that `Player.F0()` and `Player.J0()` have no dedicated identity bridge is outdated for this archive.

- `Player.F0()` calls `onLoseBegin`, routes backpack/equipment copies through `copyBackpackSlot` and `copyEquipmentSlot`, then calls `onLoseCopied`. The bridge transfers matching records to LOST owners and clears the old Hero source slots.
- `Player.J0()` calls `beginRecover`, uses `recoverAdd` / `recoverOverflow` for the lost backpack and equipment, then calls `finishRecover` to reconcile remaining lost items.
- The Log 4 file contains no Lost Inventory bridge trace markers, so the log does not show either lifecycle method executing during the tested interval. These methods therefore cannot currently be named as the origin of the observed records.
- Normal Hero Grimoire unequip uses `ItemStatusManager.moveSlot()`; Hero equip/unequip hooks use `swapSlots()` / `moveSlot()`, and the removal-by-itemId hook verifies that the inventory object is the current Hero inventory before clearing a slot.

**Disposition:** the origin of the four Hero equipment orphans remains unresolved. The current post-restore Hero sync does not clear them because empty equipment slots are intentionally skipped by the existing audit/sync path.

## Companion equipment — new conditional orphan route

The current `GrimoireCompanionGearV5` path exposes a concrete conditional route:

1. `unequipSlot(slotCode)` reads the equipped item and obtains the companion bag's first physically empty slot using `Items.b()`.
2. It adds the equipped item with `Items.a(itemId, 1)`.
3. It then calls `ItemStatusManager.swapSlots(bag, destinationSlot, 100 + slotCode)`.
4. It clears the physical equipment field only after the record swap.

There is no unconditional `ItemStatusManager.clearSlot(bag, destinationSlot)` before the add. The generic `Items.a(II)` hooks clear a destination only when a specific transfer bridge is active; ordinary manual companion unequip does not activate those transfer transactions.

If the first physically empty companion bag slot already has a stale ItemRecord, `swapSlots()` moves that record into the now-empty equipment key while moving the valid equipment record to the bag. This can create exactly the F-016 shape: an ItemRecord attached to an empty companion equipment slot.

Related behavior:
- `buildSlots()` binds the companion equipment inventory to `COMPANION:<spawn_id>` and runs a read-only audit.
- `makeSlot()` calls `getInstanceId()` only for occupied equipment slots; it does not clear records for empty slots.
- `equipItem()` also swaps bag/equipment records. A stale record in an empty equipment key can therefore be displaced into an empty bag slot and later moved back by an unequip operation.
- The successful Log 3 companion equip/swap scenario does not test this stale-destination condition.
- Log 4 contains no `COMPANION_EQUIP`, `COMPANION_UNEQUIP`, `EQUIP_COMMITTED`, `UNEQUIP_COMMITTED` or `RECORD_SWAP` markers. The candidate route is static-only and is not proven to be the origin of Adaon's slot-111 record.

## Current disposition

- **F-016 overall:** runtime-confirmed orphan persistence; no general reverse reconciliation.
- **Hero equipment orphan origin:** unresolved. Lost Inventory has a dedicated bridge in the inspected archive, but Log 4 does not show it executing.
- **Companion equipment:** a new conditional stale-destination route exists in `GrimoireCompanionGearV5.unequipSlot()`. It is not yet runtime-confirmed.
- No broad cleanup patch was prepared. A global post-restore cleanup would risk changing owner records before all physical inventories are ready and is not justified by this trace alone.

## Next targeted investigation

Trace how an empty companion bag slot can retain a record, then test the specific sequence against a save that already contains an orphaned companion equipment record:
- inspect the bag destination record immediately before `unequipSlot()`;
- record the physical destination slot and its ItemRecord;
- observe the record swap;
- verify whether a record appears in the newly empty equipment key;
- save and compare the persistence snapshot.

Do not repeat the already-confirmed Companion TAKE, Hero-to-Companion STORE or successful equip/swap scenarios. No APK build or runtime result is claimed here.
