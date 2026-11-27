# ItemManager Owner Binding and Rebind Audit — 2026-11-27

## Exact source

- Archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Static Python extraction/review only.

## Registry semantics

`ItemOwnerRegistry.bindItems(object, ownerType, ownerId)`:
1. Runs verify probe.
2. Obtains/creates canonical OwnerToken for requested type/id.
3. Calls `ItemOwnerMigration.migrate(object, newToken)`.
4. Unconditionally writes `itemsOwners[object] = newToken`.

The migration helper moves RAW/object-keyed records only. It does not move records from an object's previously resolved canonical OwnerToken. Therefore, if the same live physical object is rebound from token A to token B, its lookup immediately resolves to B while any existing records remain under A. The old records are not migrated and can become orphaned from that object. This is a source-supported API risk; the model reproduces the semantic shape. **No production caller was found in this audit that demonstrably changes a live object's owner type/id.**

`ContainerOwnerBindingBridge.bindIfNeeded` is safer: it resolves existing OwnerToken and returns without rebinding when type/id mismatch. It logs `CONTAINER_OWNER_BIND_MISMATCH`.

## Caller families reviewed

| Caller family | Owner identity | Rebind guard | Assessment |
|---|---|---|---|
| Hero backpack/equipment (HeroItemManagerBridge, GrimoireGearV5, Exchange, Reward, sale/removal/equipment bridges) | HERO:PLAYER | Most direct bind calls; stable hard-coded token | No owner change observed in inspected routes. |
| Companion NPC bag/equipment (CompanionOwnerBindingBridge, NPCBagLootable, Companion Grimoire, Exchange) | COMPANION:spawn_id | Direct bind; stable NPC spawn_id expected | Same-owner binding is idempotent. Reuse of one live Items object with changed spawn_id not demonstrated. |
| Map container | MAP_CONTAINER:CurrentLevel:x:y | bindIfNeeded rejects mismatch | Protected against live-object owner change. |
| World container | WORLD_CONTAINER:id | bindIfNeeded rejects mismatch | Protected against live-object owner change. |
| Ground Loot | GROUND_LOOT:CurrentLevel:uniqueID | Direct bind; lifecycle unbind on destroy | Owner key is level-scoped and object destruction unbinds. Rebind across a changed key not demonstrated. |
| Lost Inventory | LOST_BACKPACK/LOST_EQUIPMENT:PLAYER | ensureBoundItems skips any existing OwnerToken; binds only RAW objects | Does not forcibly rebind an already canonical object. Captured old objects are explicitly unbound after recovery if empty. |
| Hero purge | HERO:PLAYER | Direct bind | `Items.ekPurge` has one discovered production callsite in Hero Grimoire Gear refresh. |
| New Game | Registry reset | Clears canonical owners and object bindings | Separate M/R reset atomicity race remains documented. |

## Lifecycle notes

- `Player.y0()` binds current Hero backpack and inventory to HERO:PLAYER, clears the inventory owner's records, then replaces the CharacterInventory object. The old inventory object is weakly bound and may later be collected. This is a deliberate reset/replacement path, not owner-token rebind.
- Companion `bindNpc` registers existing bag and equipment inventory using NPC.spawn_id; it does not create missing containers. Party save bridge calls this on live roster.
- Ground Loot `unbindItems` removes an object binding and only clears canonical records when the last object sharing the OwnerToken is unbound.
- Lost Inventory cleanup unbinds empty captured LOST objects. If records remain, the object is retained and reassigned to GameData lost container.
- Map/world container binder intentionally refuses owner mismatch, then identity seeding runs only after accepted binding.

## Model

`ItemManager_OwnerBinding_Model_2026-11-27.zip`
- SHA-256: `ec9103df5bf0d2dfb661de7a945f6b95274d5c8c21e80392d341f5e0e0ee6c8a`
- ZIP integrity: PASS
- Python unittest: **12 PASS**

Model scenarios: RAW migration, canonical-vs-RAW conflict precedence, same-token binding, canonical rebind orphaning, no old-token migration on rebind, shared token across objects, shared-owner unbind retention, last-unbind cleanup, wrong-token unbind no-op.

This model tests the source semantics, not Android/game runtime behavior.

## Conclusion

- Registry API has a **potential rebind orphaning hazard**, but inspected production callers use stable identity schemes and the guarded map/world container bridge. No actual owner-changing caller was proven.
- Do not patch `bindItems` globally without deciding how to handle an already-canonical object's records: reject rebind, detach/migrate exact old-token slots, or reconcile against physical state. Silent reassignment is unsafe.
- Candidate Java Core/adapter rule: owner binding should return a structured result (`BOUND`, `ALREADY_BOUND`, `OWNER_MISMATCH`, `RAW_MIGRATED`) and should not change an established canonical token unless a lifecycle adapter explicitly authorizes/reconciles the transition.

No production edits, DEX conversion, APK build, installation or runtime tests.
