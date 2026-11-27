# ItemManager Bundle A facade caller review — 2026-11-27

## Baseline
Exact caller scan against `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`. Design audit only.

## 1. Bind callsites and monitor status
All direct callers of `ItemOwnerRegistry.bindItems(Object,String,String)` were scanned. No caller method is declared `synchronized`, and no caller has explicit `monitor-enter` before the invocation.

Caller families:
- Player/Hero lifecycle: `Player.y0`, `HeroItemManagerBridge.sync`, `HeroEquipmentItemBridge.onEquip/onUnequip/beforeRemoveByItemId`, `HeroBackpackRemovalBridge`, `ShopSaleItemRecordBridge`, `RewardItemIdentityBridge`.
- UI/Companion: `GrimoireCompanionGearV5.buildSlots/buildBag`, `GrimoireExchangeV5.transferSlot`, `CompanionOwnerBindingBridge.bindNpc`, `NPCBagLootable.<init>`.
- Transfers/containers: `Items.ekPurge`, `ContainerOwnerBindingBridge.bindIfNeeded`, `ContainerToHeroTransferBridge.begin`, `TakeAllIdentityTransfer.onBackpackNewSlot`.
- Ground/Lost inventory: `GroundLootBridge.bindLoot`, `LostInventoryIdentityBridge.ensureBoundItems/onLoseBegin/recover paths`.

No source caller currently holds an explicit caller monitor across bindItems. This reduces the facade conversion risk, but does not prove runtime thread context or eliminate reentrant callbacks.

## 2. Cleanup caller monitor review
Direct callers of `clearOwner`, `unbindItems`, and `clearOwnerType` also have no synchronized declaration and no explicit monitor-enter before their calls:
- `clearOwner`: Player lifecycle and LostInventory onLoseBegin.
- `unbindItems`: GroundLoot destruction and LostInventory finishRecover paths.
- `clearOwnerType`: GroundLoot reset.

Registry currently holds R in public synchronized cleanup methods and invokes `ItemStatusManager.clearOwner` (M), producing R→M. ItemStatusManager transaction paths resolve Registry while M is held, supporting M→R. Proposed public facades must acquire M first and invoke R-only detach internals; no internal R method may call M.

## 3. Reentrant API paths
- `bindItems`: current Registry method calls `getOwner` (R reentrant) and migration (Mi); proposed facade will hold M, enter R to bind, leave R, then run migration under M. Do not execute migration while R is held.
- `clearOwner`: current R→Manager clear. Proposed M→R remove/collect, release R, then clear canonical state while M remains held. Binding preservation is mandatory.
- `unbindItems`: proposed M→R remove requested Items binding and determine exact-token shared membership. Release R, clear canonical owner only when last binding is gone.
- `clearOwnerType`: proposed M→R collect exact tokens and detach all type bindings, then clear canonical records under M after R release. Preserve current behavior of removing orphan type bindings too.
- `reset`: Registry reset currently does not call Manager; still route through M so reset is serialized with canonical lifecycle operations.

## 4. Registry getOwner/resolveOwner caller context
`getOwner` direct external references are in bindItems and Persistence.restore. Persistence.restore is synchronized on P, not M. ItemStatusManager `resolveOwner` calls occur in synchronized Manager methods and several bridge methods; bridge calls themselves do not hold explicit monitors. Bundle A must address Persistence separately and avoid P over canonical state.

## 5. Exceptions and reentrancy
Java `static synchronized` facade methods naturally release M on exceptional exit. Registry internal synchronized methods similarly release R. The proposed contract should avoid manual `monitor-enter/exit` sequences unless absolutely required, reducing Smali exception-handler/register complexity.

No production exception behavior was executed. Synthetic model checks monitor unwind as a language-level contract only.

## 6. Deterministic model
`ItemManager_BundleA_Facade_Model/facade_model.py` models:
- M→R contract with no reverse edge;
- facade/reentrant path shape;
- exception unwinding;
- exact-token delayed cleanup race;
- shared Items binding cleanup;
- source-preserving clearOwner semantics;
- clearOwnerType orphan-binding cleanup.

Result: `PASS checks=21`. Model-only; not a Smali, Java concurrency, Android, or game runtime test.

## 7. Patch ordering refinement
1. Add M facade methods first; register budgets and exact descriptors are checked before touching public Registry methods.
2. Registry internals must be R-only and return detached token(s)/data. No Registry internal call to Manager.
3. Migration and seed internals are called only while M is held; no Mi/S monitors over canonical state.
4. Persistence wrappers move canonical capture/restore to M; P no longer guards canonical state.
5. Trace/diagnostics snapshot under M (and R in canonical order), release locks, then perform output.
6. Run source-wide caller and monitor scan after patch; compile/build gate remains unavailable in current environment.

## Validation boundary
No production Smali changed. No DEX/APK build or runtime test. Existing source callers do not hold explicit monitors at these public API callsites; runtime thread ownership remains unknown.


## 8. bindItems return contract

Source scan found 26 direct bindItems calls. **Five consume the returned OwnerToken** with immediate `move-result-object`; 21 ignore the return. Consuming callsites:
- `GrimoireGearV5.refresh` — captures return but then performs its own Hero sync path.
- `ShopSaleItemRecordBridge.removeSoldItem` — uses token to clear exact slot identity after physical removal.
- `ContainerToHeroTransferBridge.begin` — null return blocks transfer identity path.
- `TakeAllIdentityTransfer.onBackpackNewSlot` — captures return, then continues destination capture.
- `RewardItemIdentityBridge.onRewardAdded` — null return gates identity creation.

Therefore public descriptor and exact return-token/null behavior are mandatory. No callsite relies on Registry method being synchronized as an API promise, but all 26 direct callsites must remain valid after wrapper conversion.
