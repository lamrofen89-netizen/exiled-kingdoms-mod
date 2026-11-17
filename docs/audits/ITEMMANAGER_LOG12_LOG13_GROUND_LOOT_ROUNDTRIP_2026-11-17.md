# ItemManager runtime journal — Companion ↔ Ground Loot ↔ Hero roundtrip (2026-11-17)

## Evidence scope

This note records two user-supplied runtime logs as one continuous item-identity scenario. It does not claim a new Smali static audit or APK build.

- Log 12: `item_manager_debug_12.txt`
  - SHA-256: `35d5392282187abdb7005701a8436b91b8ff21b7e3c936479aca79629864c085`
  - 969 lines; 124,536 bytes.
- Log 13: `item_manager_debug_13.txt`
  - SHA-256: `f57c85f52dc9dd10864686fa62ab1759e677e4f01cc2051be622461edf3c651a`
  - 1,219 lines; 93,818 bytes.

The exact Smali archive/build used to produce these two runtime logs is not independently identified by the logs. Do not automatically attribute their behavior to the repository's current 2026-11-17 static source baseline (`smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9)).

## Scenario reconstructed across both logs

The same physical item, `itemId=206`, retained `InstanceId=22` through the following sequence:

1. **Log 12 — initial load and restore**
   - `LOAD_SUCCESS`.
   - `PERSIST_RESTORE_POST_SNAPSHOT` reports `nextInstanceId=23`.
   - The item is in Hirge's equipment slot 106 with InstanceId 22.

2. **Log 12 — Companion unequip**
   - `GrimoireCompanionGearV5.unequipSlot` adds item 206 to Hirge's backpack slot 0.
   - The initial destination record is temporarily observed as ID 0.
   - `RECORD_SWAP` then moves InstanceId 22 from equipment slot 106 to backpack slot 0.
   - Operation ends with `COMPANION_UNEQUIP / UNEQUIP_COMMITTED`.

3. **Log 12 — Companion drop to Ground Loot**
   - `GrimoireCompanionGearV5.dropBagSlotOne` creates Loot object `G10:116`.
   - The new destination is initially observed as `RAW` / ID 0.
   - `TRANSFER_SOURCE_RECORD` transfers InstanceId 22 to `GROUND_LOOT:G10:116`, slot 0.
   - `TRANSFER_SUCCEEDED`; the source slot is removed.
   - The Ground Loot snapshot confirms item 206 / ID 22.

4. **Log 12 — persistence capture**
   - `PERSIST_CAPTURE_INCLUDE` contains 22 records: 13 Hero, 8 Companion, and 1 Ground Loot record.
   - The Ground Loot record for item 206 / ID 22 is included.
   - `PERSIST_EXPORT`, `SAVE_BEGIN`, and `SAVE_WRITTEN` complete.

5. **Log 13 — subsequent load**
   - A later `LOAD_BEGIN` and `LOAD_SUCCESS` occur in this second log.
   - `PERSIST_RESTORE_POST_SNAPSHOT` restores `GROUND_LOOT:G10:116`, item 206, InstanceId 22.
   - This establishes a save/load roundtrip across Log 12 and Log 13. The logs do not independently prove that the Android process was force-stopped between them.

6. **Log 13 — Ground Loot TAKE to Hero**
   - `GLP_BEGIN_REQUEST` / `GLP_BEGIN_ACCEPTED` start the pickup.
   - Hero backpack is initially observed as a `RAW` Items object.
   - Vanilla insertion places item 206 in slot 5.
   - The destination record is initially ID 0; `TRANSFER_SOURCE_RECORD` then transfers source InstanceId 22.
   - `TRANSFER_SUCCEEDED`; source is removed and the transfer finishes with item 206 / ID 22 in Hero backpack slot 5.
   - The following `GLP_CANCEL` is cleanup after successful transfer, not a failed TAKE.

7. **Log 13 — Hero equip**
   - The subsequent owner-binding operation migrates the previously RAW Hero backpack object into canonical owner `HERO:PLAYER`.
   - The migration snapshot contains item 206 / ID 22 in slot 5.
   - `HERO_EQUIP` swaps item 206 / ID 22 from backpack slot 5 into equipment slot 106.
   - Operation ends with `EQUIP_COMMITTED`.

8. **Log 13 — persistence capture**
   - `PERSIST_CAPTURE_INCLUDE` again contains 22 records: 8 Companion and 14 Hero.
   - Item 206 / ID 22 is captured under Hero equipment slot 106.
   - `PERSIST_EXPORT`, `SAVE_BEGIN`, and `SAVE_WRITTEN` complete.

## Confirmed runtime conclusion

For this tested item and sequence, the identity chain is continuous:

`COMPANION equipment 106 → COMPANION backpack 0 → GROUND_LOOT G10:116 slot 0 → SAVE → LOAD → HERO backpack 5 → HERO equipment 106`

At every observed transition the item remains `itemId=206`, `InstanceId=22`. Both persistence captures include the expected owner/slot record. No `ERROR`, `EXCEPTION`, `MISMATCH`, `ROLLBACK`, or `TRANSFER_FAILED` event was found in either log.

The temporary ID 0 on a newly created destination slot is not, by itself, an identity-loss event in this trace: the source record is subsequently transferred and the destination is observed with ID 22.

## Limits and unresolved questions

- This is runtime confirmation for one item and one route, not proof of every transfer path.
- The logs do not establish a forced process restart between save and load.
- The exact Smali source/build identity for these logs is not independently proven. Re-run against the current source baseline if strict current-build confirmation is required.
- During Ground Loot TAKE, the Hero backpack is initially RAW. It is migrated to `HERO:PLAYER` on the subsequent owner-binding/equip path. The ID survives in this test, so this is an observation to track, not a demonstrated defect.
- The reverse route `Hero → Ground Loot → Companion backpack/equipment → Save/Load` is not a valid normal-UI test target in the current source: the shared `Lootable` TAKE handler inserts into the Hero backpack through `Character.q(I)`, while `CompanionBagTransferBridge` accepts only a `COMPANION` source owner. Do not schedule this reverse route unless a separate, reachable game mechanic is found.

## Next runtime test

Use an eligible non-stackable equipment item with a known InstanceId:

1. Drop it from Hero backpack or equipment to Ground Loot.
2. Pick it up with Companion using the normal Companion Exchange/loot route available in the current UI.
3. Move it through Companion backpack and equip it.
4. Save, load that save, and verify the same InstanceId remains on the same physical item.
5. Check that the Hero source and Ground Loot source no longer retain duplicate records.

Keep the raw logs outside GitHub; publish only summarized evidence and their hashes.


## Follow-up source check — reverse route reachability (2026-11-17)

The current supplied `smali.zip` (SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`) was checked with Python:

- The shared `Lootable` TAKE path in `e/a/d/e/h.smali` invokes `Character.q(I)` to add the item to the Hero backpack.
- The same path calls `GroundLootPickupBridge.begin(...)` and `CompanionBagTransferBridge.begin(...)`; each bridge independently validates its source owner type.
- `GroundLootPickupBridge` accepts only `GROUND_LOOT`.
- `CompanionBagTransferBridge` accepts only `COMPANION`; therefore it rejects a Ground Loot source.
- The store path's `HeroToCompanionTransferBridge.begin(...)` accepts a destination owner of type `COMPANION`, not `GROUND_LOOT`. `ContainerItemIdentityTransfer` is explicitly restricted to MapContainer and WorldContainer.

This confirms that the normal Lootable TAKE route is Hero-directed and that the proposed Ground Loot → Companion leg is not implemented by the current shared handler. The previous “remains untested” wording is superseded; this is a reachability limitation, not an untested identity-preservation scenario.
