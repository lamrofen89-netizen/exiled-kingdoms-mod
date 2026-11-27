# ItemManager Transfer Primitive and Caller Contract Audit — 2026-11-27

## Baseline

Exact inspected source: `EK ENB 3.0_src(5).zip`  
SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`  
ZIP CRC and targeted source extraction completed with Python. This is static source analysis only.

## Primitive policies

| Primitive | Behavior | Caller obligation / risk |
|---|---|---|
| `transferSlotIfMatches` | Source record must exist and match expected itemId. Destination absent succeeds. Same-item destination record rejects. Different-item destination record is replaced only if physical resolver confirms expected itemId. Failure preserves source. Success moves exact record reference. | Strictest current transfer API. Resolver evidence is itemId-only, not physical InstanceId. |
| `transferSlot` | Requires source record, but does not validate source itemId. Removes destination record unconditionally, removes source, inserts same reference. | Caller must prove source corresponds to physical item and destination is physically empty. Does not return result. |
| `swapSlotsAcrossOwnersValidated` | Removes both slot bindings, then moves each exact reference only if its itemId matches the caller-supplied expected itemId. Mismatches are discarded. | Caller snapshot/current-slot derivation is the trust boundary. |
| `moveSlot` + adapter | Removes source and inserts exact reference at destination, overwriting destination record. No validation. | Destination must be physically empty or an intentionally displaced record must already be staged elsewhere. |
| `swapSlots` + adapter | Exchanges exact references, including null state. | Appropriate when physical operation is a true swap and both slot identities were consistent. It does not reconcile itemId mismatch. |

## Caller audit

### Confirmed caller-side slot contracts

- `GrimoireGearV5.moveInPack`: checks target physical itemId is zero before using physical `Items.moveSlot` and ItemStatusManager `moveSlot`. For occupied targets it first obtains a free slot and performs a three-step physical+record move. Static sequence is coherent assuming the free-slot helper returns a physically empty slot.
- Legacy `e/a/d/e/i.smali`: Hero-backpack and Loot-container destination branches check the destination physical slot is empty before allocating/moving the item and calling ItemStatusManager `moveSlot`. Source and destination owner binding/lifecycle must remain verified in the broader caller audit.
- `GrimoireCompanionGearV5.moveBagSlot`: physical `swapSlots` and ItemStatusManager `swapSlots` are paired; this is a real slot swap, including empty target.
- Companion equipment/quickbar equipment paths use record `swapSlots` paired with physical equipment mutation. In the empty-equipment branch, orphan target record is explicitly cleared first. Occupied-equipment branch swaps records without itemId validation; a stale/mismatched record can therefore move to the wrong physical item. This is a reconciliation risk, not a reproduced runtime defect.
- Hero Equip uses `swapSlotsAcrossOwnersValidated` with expected IDs derived from the pre-mutation snapshot/current physical equipment; stronger validation than legacy primitives.

### Legacy direct `transferSlot` callers

1. `HeroEquipmentItemBridge.onUnequip`: physical equipment removal + backpack insertion precede the identity transfer. Exact destination slot is supplied, but source record itemId and destination-record occupancy are not validated. The destination is allocated as a new backpack slot, so physical emptiness is caller-supported. A stale record at that empty slot is overwritten. A source mismatch could transfer an unrelated identity record.
2. `GrimoireExchangeV5.transferSlot`: both owners are bound; source physical item is checked; destination first-free slot is captured before add and the game add path inserts at first free slot. For non-stackables, the caller's slot capture is statically coherent. However, legacy `transferSlot` does not validate source record itemId and overwrites any stale destination record. Stackables clear source identity instead of transferring.
3. `ItemTransferEngine.transferToEmptySlot`: wrapper has no source/destination validation and no discovered production callsite in this archive. Treat as unused utility, not a production route.

## Strict bridge transfer callsites

The following bridge families call `transferSlotIfMatches` and preserve source on failed identity transfer: GroundLoot pickup, Companion bag transfer, Hero→Companion, Container identity transfer, Container→Hero, TAKE ALL, Lost Inventory/recovery. Their individual source/destination capture and physical mutation sequencing still require caller-by-caller matrix coverage; the shared primitive is strict but does not make physical mutations transactional.

## Current policy observations

- The codebase has a strict validated transfer primitive, but some older routes still use unconditional `transferSlot`.
- The legacy method's destination overwrite is explicitly documented as caller responsibility. In two inspected production routes, destination allocation is physically first-free; stale ItemRecord occupancy is possible and gets silently overwritten.
- More important unresolved legacy weakness: `transferSlot` does not validate source record itemId. It can move a record that does not describe the physical source item if the source slot has stale data.
- The Move adapter likewise overwrites destination records. Current inspected UI callers guard physical empty destinations or stage occupied swaps through a free slot. This should be preserved as an explicit contract during migration.
- Companion equipment/quickbar `swapSlots` routes are less strict than Hero Equip's validated cross-owner swap; they rely on records being physically consistent before the mutation.

## Model

Python model archive: `ItemManager_TransferPolicy_Model_2026-11-27.zip`  
SHA-256: `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`  
Tests: **15 PASS**.

Tests cover strict transfer source validation, destination absent/stale/occupied states, confirmed stale replacement, source-preservation on failure, unconditional overwrite behavior, and validated swap reference-preservation/discard policy. This model validates the modeled API policy only; it is not game runtime testing.

## Recommended next audit

1. Build a per-route table for all `transferSlotIfMatches` callers: exact source capture, destination capture, physical mutation order, post-mutation validation, failure cleanup.
2. Audit every direct `swapSlots` equipment route against snapshots/current itemIds; identify which callers can reconcile mismatch rather than blindly exchange stale records.
3. Trace identity loss/duplication policy for failed record transfer after physical mutation. No rollback currently exists in the inspected bridges; decide whether record failure should preserve source, clear source, reconcile, or mark diagnostic.
4. Only after route policy is explicit, adapt Java Core result semantics and decide which legacy wrappers can be migrated.

No production Smali edits, DEX conversion, APK build, installation, or runtime tests performed.


## Strict transfer bridge failure-path matrix — follow-up

| Route | Physical mutation order | Identity transfer failure policy | Source physical state after failure | Assessment |
|---|---|---|---|---|
| GroundLootBridge.mergeSlot | destination add → identity transfer → source remove | Exact destination rollback; source untouched | Source remains | Strong local transaction/rollback. |
| GroundLootPickupBridge | Hero destination add and source removal happen before finish | Transfer failure preserves source record for diagnostics; no destination rollback | Source is already empty; destination item remains | Identity may remain stale at source; destination item can be untracked. Edge failure not reproduced. |
| CompanionBagTransferBridge (Companion→Hero) | Hero add/source removal before finish | Failed transfer clears source record; destination is not rolled back | Source empty; destination physical item remains | Failure can discard identity/status record. Static risk, not reproduced. |
| HeroToCompanionTransferBridge (Hero→Companion) | Destination add/source removal before finish | Failed transfer preserves source record; no destination rollback | Source empty; destination physical item remains | Preserves evidence but leaves source record orphaned and destination may be untracked. Static risk. |
| ContainerItemIdentityTransfer (Hero→Map/World/Ground container) | Reserve first-free destination → add → strict transfer; source removal occurs only after finish succeeds | Exact reserved destination slot rolled back on identity-transfer failure | Source remains | Strong local transaction; source removal is gated by successful identity transfer. |
| ContainerToHeroTransferBridge (Take) | Reserve Hero destination → Player add → identity transfer; container source removal occurs only after finish success | Exact Hero destination rolled back; bridge returns false | Container source remains | Strong local transaction for tracked non-stackables. |
| TakeAllIdentityTransfer | Per-item begin → Hero add → strict transfer; original source clear only if finish returns true | Destination physical slot and record rolled back; finish returns false | Source item remains | Strong source/destination gating for tracked item; verified by exact Items loop ordering. |
| LostInventoryIdentityBridge.recoverAdd | Source record validated → destination first-free add → strict transfer | Destination slot rolled back/record cleared on transfer failure | Recovery source remains | Copy path; failure does not consume source. |
| LostInventory overflow-to-ground | New Loot object created → transfer attempt | On failure exact created Loot is destroyed and removed from level list | Lost-inventory source remains in method's transfer context | Exact-object rollback; static path reviewed. |

### Failure-path conclusion

Most container/recovery paths have explicit rollback and source-removal gating. Three post-removal routes stand out as weaker: Ground Loot pickup, Companion bag transfer, and Hero→Companion transfer. They do not rollback the physical destination when identity transfer fails. Their policies differ: preserve stale source evidence (Ground Loot and Hero→Companion) versus clear source record (Companion→Hero). These are not confirmed bugs because the strict transfer normally succeeds when captures/bindings are valid, but they are inconsistent failure policies and should be made explicit in the Java Core/adapter contract.

A future adapter should return a structured result that allows the bridge to select a route-specific failure action: rollback destination, preserve source record for diagnostics, clear source record after confirmed removal, or retain source physical item. Do not centralize one universal rollback policy without accounting for the game operation's mutation order.

No production changes or runtime tests.


## Direct Companion swap caller audit — follow-up

| Caller | Physical operation | ItemRecord operation | Validation before record swap | Static assessment |
|---|---|---|---|---|
| `GrimoireCompanionGearV5.moveBagSlot` | Physical bag `swapSlots(p1,p2)` after source nonempty; target may be empty or occupied | `ItemStatusManager.swapSlots(p1,p2)` | Source physical nonempty; no source/destination record itemId comparison | Correct for consistent records; stale record can be exchanged without reconciliation. |
| `equipItem` / `equipItemAtSlot` | Source bag slot validated against selected itemId; target equipment read; if occupied, bag source is replaced with displaced item; otherwise source is removed | Swap bag key and equipment key (100+slotCode). Empty target explicitly clears orphan equipment record before swap | Physical source itemId and equipment slot are checked; Record itemId values are not checked before swap | Occupied target can move stale/mismatched records. Empty-target stale equipment record is explicitly cleared. |
| `quickbarEquipBagSlot` | Selected bag item validated; if equipment occupied, displaced item returned to bag cell; if empty, source removed | Swap bag/equipment record keys; empty target explicitly clears orphan record | Physical checks; no Record.itemId checks | Same mismatch risk as equipItem. |
| `unequipSlot` | Adds equipment item to first-free bag slot, then clears equipment physical slot | Clears stale bag destination Record and swaps bag/equipment record keys | Destination physical empty is checked by insertion/capture path; source record is not compared to equipment itemId | Destination orphan handled; source record mismatch can move wrong identity. |
| `dragUnequipToBag` | Validates requested target empty; performs unequip into first-free slot; then moves that bag slot to requested target | Clears target orphan Record, then `moveBagSlot` performs record swap alongside physical swap | Target physical emptiness; no Record.itemId reconciliation | Destination stale record handled; identity consistency of original equipment/bag records assumed. |

### Swap conclusion

Companion equipment/quickbar code is physically slot-aware and validates the selected item, but the record adapter is a pure reference swap. Hero Equip has a stronger validated API that conditionally moves only records matching expected itemIds. This is a consistency gap in validation policy, not a demonstrated wrong-item runtime result.

Migration candidate: introduce a structured `swapValidated` operation with explicit expected source/destination itemIds. For empty physical slots, expected ID 0 should clear a stale record. For occupied swaps, mismatch policy must be decided per route: retain/reconcile evidence or drop stale binding. Do not silently discard every mismatch until physical authority rules are approved.

No production changes or runtime tests.


## ClearSlot cleanup caller audit — follow-up

### Source-derived cleanup categories

- `ItemStatusManager.getRecord`: when physical itemId is identity-ineligible, clears the exact slot Record and returns no identity. Intentional cleanup for items that should not have InstanceIds.
- `HeroBackpackRemovalBridge.beforeRemove`: scans the same first matching itemId slot as `Items.i(itemId)`; clears exact non-stackable source slot before removal. Stackables are excluded. The source and hook search order align statically; the clear is pre-mutation, so it relies on the original removal operation succeeding.
- `HeroEquipmentItemBridge.beforeRemoveByItemId`: Hero-only; mirrors backpack-first behavior, then exact CharacterInventory equipment-field order. Clears the matching equipment-key record before original removal. Stackables excluded. Static ordering is coherent; pre-removal clear has no rollback if vanilla removal fails.
- `ShopSaleItemRecordBridge.removeSoldItem`: exact sale slot physically removed first; clears identity only when post-removal physical itemId is zero. If slot remains populated, preserves record.
- `GroundLootBridge.mergeSlot`: source record cleared after successful destination/identity transfer and physical source removal. Failed transfer clears destination Record and removes the inserted destination item.
- GroundLoot pickup, Companion bag transfer and other bridge source cleanup occurs only after source emptiness is confirmed; route-specific failure behavior is detailed above.
- Container/TAKE/recovery rollback clears exact reserved destination Record and physical slot. This is paired cleanup, not broad owner cleanup.
- `LostInventoryIdentityBridge.onLoseCopied`: clears all slot/equipment keys on the discarded old Hero backpack/inventory representations after copy/recovery operations; this is intentional lifecycle cleanup. `reconcileLostItems` clears records at physically empty slots, and itemId-mismatched records before exact-slot physical removal/reconciliation.
- `ItemTransferEngine.clearSlot`: wrapper has no discovered production callsite in this archive.

### Cleanup conclusion

Most direct clearSlot paths are exact-slot and physically conditioned, or explicitly discard old owner objects after a lifecycle copy. Two pre-removal Hero hooks are intentionally aligned with vanilla first-match removal order but clear before the physical mutation; their failure/exception rollback is not represented. This is a small migration edge to preserve or improve with a post-mutation validated cleanup result.

No production changes or runtime tests.


## Ground Drop identity-transfer failure path — follow-up

Additional strict-transfer caller: `DropIdentityDiagnostic.onGroundLootCreated` (despite its diagnostic class name, it performs the identity transfer). The source route is statically traced:

1. `GrimoireGearV5` / `GrimoireCompanionGearV5` / exchange UI captures source slot with `beginDrop`.
2. `GameLevel.a(x,y,itemId)` creates the Ground Loot object and calls `GameLevelData.a(Loot)`.
3. `GameLevelData.a(Loot)` binds the new Ground Loot, runs TAKE ALL transfer hooks, then DropIdentityDiagnostic transfer, then fallback identity seed.
4. DropIdentityDiagnostic scans the new Loot object for the expected itemId and invokes `transferSlotIfMatches(source exact slot → ground slot)`.
5. The caller removes the original source slot after the Loot creation callback and then calls `finishDrop`.

On strict transfer failure, the new Loot physical item is not rolled back, the source record remains until source removal, and the caller then removes the source physical item. The fallback identity seed runs after the failed transfer. Whether it creates a new InstanceId or another status representation in that failure branch depends on its exact seed eligibility and record state; the likely consequence is identity/status loss or a new identity, but this is not runtime-reproduced. This route joins the weaker post-removal failure group and should be included in the Java adapter failure policy.


## Java Core result mapping — IMJ8 v2 review

Exact verified IMJ8 v2 prototype source was re-opened. It has structured Move results (`MOVED`, `NO_SOURCE_RECORD`, `SOURCE_ITEM_MISMATCH`, `DEST_RECORD_CONFLICT`, `DEST_PHYSICAL_MISMATCH`, `INVALID_ARGUMENT`) and Swap results (`BOTH_RECORDS_MOVED`, `PARTIAL_MATCH_NOT_COMMITTED`, `NO_RECORDS_MATCHED`, `INVALID_ARGUMENT`). The swap's strict rule is important: a partial match does not detach either record. The verified prototype was recompiled with JDK21 `javac -Xlint:all` and rerun: **307 checks PASS**; ZIP CRC PASS. This remains research-only.

### Mapping to production routes

- Move success/failure should be separated from the bridge's physical mutation outcome. Core commit results alone do not decide whether the game item should be rolled back, source retained, or diagnostic evidence preserved.
- Legacy `transferSlot` routes need source itemId validation and physical destination proof before Core commit. Current caller capture of first-free slots is useful but insufficient to validate a possibly stale source Record.
- Strict `transferSlotIfMatches` routes already expose boolean success but lose failure reason. Structured results can distinguish owner/argument failure, source missing/mismatch, destination identity conflict, and physical mismatch; bridges then apply route-specific failure actions from the matrix.
- IMJ8 strict Swap partial-match preservation differs from production `swapSlotsAcrossOwnersValidated`, which removes both keys and moves only matching records. Before integration, define empty-slot stale-record cleanup and partial mismatch policy explicitly. Do not blindly replace production semantics with either policy.
- Direct Companion swaps need expected physical itemIds from the pre-mutation state. The bridge should choose a policy for each mismatch (preserve for diagnostics, clear confirmed stale binding, or move only matching side) instead of using an unvalidated reference swap.

### Proposed adapter boundary

1. Smali bridge captures exact OwnerTokens, slots, expected itemIds and physical destination evidence.
2. Physical game mutation is performed by existing vanilla/bridge logic.
3. Stateless Java Core commits canonical Record-reference mutation under the agreed ItemStatusManager lock.
4. Bridge consumes structured result and performs route-specific rollback/reconciliation. This layer must preserve the different failure policies documented above.
5. Diagnostics run from detached snapshots/post-commit state; lock graph normalization remains a separate required prerequisite.

No DEX conversion, Smali integration, APK build or runtime testing.


## Lost Inventory copy failure — high-priority static risk

Exact caller `Player.F0()` was re-opened. It loops old Hero backpack slots and calls `LostInventoryIdentityBridge.copyBackpackSlot(...)`; return value is ignored. It then replaces GameData.backpack and CharacterInventory, copies equipment through `copyEquipmentSlot` calls whose return values are also ignored, and finally calls `onLoseCopied` to clear the old Hero source maps.

For tracked non-stackable items, both copy helpers:
- capture an empty destination slot and clear any stale destination Record;
- physically add the copy;
- validate the destination itemId;
- call strict `transferSlotIfMatches`;
- on identity-transfer failure, remove the physical destination item, clear its Record, clear old source-map Records, and return false.

The caller does not retry with an untracked physical copy after that false result. The old backpack/equipment is subsequently replaced and source maps are cleared. Therefore, if strict identity transfer fails in this specific tracked-item copy branch, the physical item may be omitted from Lost Inventory. This is a source-supported failure-path risk, not a reproduced runtime defect.

No-slot fallback paths do physically add the item and clear source records, and untracked/stale-record paths add physical items directly. The risk is isolated to a failed identity transfer after a successful first add in the tracked non-stackable branch.

Recommended correction candidate: preserve the copy operation's physical result independently from identity transfer. If identity transfer fails, rollback the failed Record commit but retry/retain the physical item as an untracked copy, then clear source maps only after destination physical presence is confirmed. This needs exact failure semantics and a test before production patch.


## Lost Inventory copy failure policy model — update

The transfer-policy Python model now includes the exact current copy-failure behavior and a candidate physical-retention fallback. **15 tests PASS**. ZIP SHA-256: `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`. The test demonstrates the modeled branch outcome only; it does not reproduce the game. Candidate behavior retains the copied item untracked when strict identity transfer fails, instead of rolling back the physical copy and relying on an ignored false return.
