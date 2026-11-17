# ItemManager audit update — F-013, F-014, F-015 and F-024

**Date:** 2026-11-17  
**Current Smali baseline:** `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`  
**Evidence:** user-provided `item_manager_debug_2.txt` (F-014) and `item_manager_debug_3.txt` (F-015); current-source audit notes for F-013/F-024.

This update records only the scenarios actually evidenced by the supplied logs. A successful operation does not prove every failure branch, and a static conditional risk is not promoted to a reproduced runtime defect.

## F-014 — Companion bag single TAKE

**Disposition: successful transfer path runtime-confirmed; guarded failure/cancellation path not exercised.**

Log 2 contains one successful Companion TAKE for Adaon:

- source companion slot: 16;
- itemId: 7344;
- InstanceId: 98;
- destination Hero backpack slot: 6, empty before insertion.

Sequence in the log:

1. Ground Loot bridge receives the request and rejects it, as expected for a non-GroundLoot owner.
2. Companion bag transfer begins and accepts source slot 16.
3. The item is physically added to Hero slot 6.
4. Destination capture records slot 6.
5. Companion source slot 16 is removed.
6. Transfer succeeds; the destination Hero record retains InstanceId 98 and the source record is removed.
7. Final source snapshot confirms slot 16 is empty.

The user's full-backpack attempt did not enter the bridge: the UI disabled the TAKE button before the operation could start. It therefore does not test bridge rollback/cancellation. No fault injection is justified by the available evidence.

**Conclusion:** the ordinary successful single-TAKE path preserves identity. Do not describe F-014 as a reproduced identity-loss bug. Keep only the untested guarded failure path as a residual question.

## F-015 — Hero to Companion STORE

**Disposition: successful STORE path and subsequent equipment swap runtime-confirmed.**

Log 3 contains three successful Hero → Adaon STORE operations:

| Operation | itemId | InstanceId | Companion bag slot |
|---|---:|---:|---:|
| opId 3 | 503 | 150 | 6 |
| opId 4 | 503 | 148 | 16 |
| opId 5 | 201 | 143 | 18 |

For all three, the log records accepted begin, physical insertion into the companion bag, successful identity transfer, and an empty Hero source slot. The two items with the same itemId 503 retain distinct InstanceIds 150 and 148, confirming per-instance identity rather than item-type identity.

The apparent final-state mismatch for InstanceId 143 is explained by the next operation, opId 6: Companion Equip moved itemId 201 / InstanceId 143 from bag slot 18 to equipment slot 100. The companion's prior equipment itemId 503 / InstanceId 102 moved in the opposite direction to bag slot 18. The swap records and final snapshot agree with this physical exchange. There is no duplicate InstanceId 143 in the Hero backpack.

**Conclusion:** the tested STORE and follow-up bag/equipment swap paths preserve identity. The earlier static orphan-source concern is not reproduced by this log. Do not repeat these same successful scenarios.

## F-013 — Ground Loot single TAKE stale Hero destination record

**Disposition: conditional static risk; no natural trigger identified.**

The bridge captures a destination Hero slot but does not clear destination metadata before capture. If an empty physical Hero slot already contains a stale ItemRecord, `transferSlotIfMatches()` can refuse the transfer. This requires a stale record to exist before the pickup.

The inspected natural Hero backpack removal paths clear metadata when the physical slot becomes empty:

- `GrimoireGearV5.dropAmount()`;
- `GrimoireGearV5.dropOne()` and its drop identity handling;
- `ShopSaleItemRecordBridge.removeSoldItem()` for sold items.

Ordinary consumables are outside the InstanceId tracking scope. No normal user-facing path that naturally creates the required stale empty-slot record has been identified.

**Conclusion:** retain as conditional/static only. Do not repeat ordinary Ground Loot pickup/drop tests. Reopen only if a concrete stale destination record is observed or a new code path capable of creating one is found.

## F-024 — Container STORE rollback destination cleanup

**Disposition: conditional and deprioritized; no demonstrated natural trigger.**

The `ContainerItemIdentityTransfer.finish_fail` branch physically removes the destination item through `Items.j(destinationSlot)` but does not call `ItemStatusManager.clearSlot(destinationItems, destinationSlot)`.

The earlier suspected reseed route is not supported: `Lootable.h()` runs before `ContainerItemIdentityTransfer.begin()`, so the seed occurs before the transfer; `ContainerSeedRegistry.isSeeded(Items)` prevents a second seed for that same Items object.

No natural path to `finish_fail` has been established. The remaining concern requires stale metadata already present in the destination slot or another concrete invalid branch.

**Conclusion:** keep conditional/deprioritized. Do not patch or runtime-test without evidence of an orphan destination record after STORE.

## Audit consequences

- F-014 and F-015 successful paths are confirmed by logs 2 and 3; prior crosswalk language implying an active, demonstrated identity-loss route must be corrected.
- F-013 and F-024 remain conditional static concerns, not reproduced failures.
- No APK build or test claim is made here; the runtime evidence is from the user's supplied game logs.
- The baseline remains the exact `smali.zip` SHA listed above.
