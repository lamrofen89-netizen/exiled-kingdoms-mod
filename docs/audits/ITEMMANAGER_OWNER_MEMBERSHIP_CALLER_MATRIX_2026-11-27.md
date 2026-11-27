# ItemManager owner membership caller matrix — 2026-11-27

## Exact source baseline
- `EK ENB 3.0_src(5).zip`
- SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Static Smali caller review. No production changes or runtime tests.

## Caller-family map

| Owner family | Binding entry points / callers | Current validation | Candidate boundary |
|---|---|---|---|
| HERO:PLAYER | Player.y0; GameData New Game; HeroItemManagerBridge.sync/syncCurrentHero; GrimoireGear.refresh; HeroEquipment onEquip/onUnequip/beforeRemove; HeroBackpackRemoval; ShopSale; Reward; Exchange transfer; save/load bridge | Most direct bind paths accept object and owner key. HeroEquipment onEquip/onUnequip compare supplied inventory to current player sheet inventory; beforeRemove does not. HeroItemManagerBridge.sync only checks non-null. syncCurrentHero uses supplied GameData but does not compare with global current GameData. | Validate current GameData identity + exact current backpack and current Player.sheet.inventory. Keep explicit transaction/current creation path exceptions where physical operations already capture objects. |
| COMPANION:spawn_id | Party add (after append); bindParty roster iteration; Quickbar resolved NPC; Companion Grimoire buildSlots/buildBag; NPCBagLootable ExchangeOpener; GrimoireExchange transfer | bindNpc checks null/spawn_id and binds existing inventory/bag, not current Party membership. Party.add appends before bind; Quickbar resolves current companion; bindParty iterates supplied roster. UI direct bind calls rely on selected NPC context. | Require exact object identity in current Party lookup by spawn_id. Party.add may validate after append; Quickbar/Grimoire/Exchange must validate live roster. Save/load bindParty must validate supplied GameData is current. |
| MAP_CONTAINER:CurrentLevel:x:y | MapContainer.h getter → ContainerOwnerBindingBridge | Current GameData/CurrentLevel and coordinates used to derive key; no identity check against current GameLevelData.r() list. Existing canonical-owner mismatch guard refuses rebind when a different token is already attached. | Validate exact MapContainer object in current map-container list and current level before binding. Keep mismatch guard. |
| WORLD_CONTAINER:id | WorldContainer.h getter → ContainerOwnerBindingBridge | Valid non-null Items/id and existing owner mismatch guard. No current collection membership check. GameData.d(id) is lookup-or-create and cannot be used as a read-only validator. | Add read-only current-world-container membership helper; validate object identity + ID before bind. |
| GROUND_LOOT:CurrentLevel:uniqueID | GameLevelData.a(Loot) creation (inserts into current list before bind); GroundLootBridge.bindLevel; mergeSlot; transfer/merge paths; cleanup on destruction | ownerId derives global current GameData.CurrentLevel and Loot.uniqueID. Creation adds before bind. bindLevel iterates passed level but does not compare that level to current level. mergeSlot binds both endpoints. Destroy cleanup may run after object was removed. | Ordinary bind requires current-level object identity and current list membership. bindLevel must validate the supplied level is current. mergeSlot needs an explicit constructor-scoped fresh destination exception. Cleanup/unbind must not require live-list membership. |
| LOST_BACKPACK / LOST_EQUIPMENT:PLAYER | LostInventoryIdentityBridge onLoseBegin, ensureBoundItems, recoverOverflow, finishRecover | Fixed stable owner IDs. ensureBoundItems skips any already canonical OwnerToken and binds RAW only. Recovery paths operate on captured/current fields; unbind occurs during finish. No generic lifecycle generation check. | Validate current GameData fields for ordinary binding. Explicitly captured recovery objects are allowed only inside a bounded recovery transaction. Old objects must be rejected after transaction completion. |

## Verified caller details

### HERO
- `HeroItemManagerBridge.sync` checks only non-null parameters, binds both supplied Items and CharacterInventory to HERO:PLAYER, then physical-audits.
- `syncCurrentHero(GameData)` derives backpack/player/sheet/inventory from its argument, but no identity comparison to `GameData.O()` is performed.
- Direct callsites include Player.y0, GameData New Game, GrimoireGear.refresh, ItemManagerSaveBridge beforeSave/afterLoad.
- HeroEquipment onEquip/onUnequip compare the passed CharacterInventory to the current Player sheet inventory before binding it; beforeRemoveByItemId binds the passed inventory without this comparison.
- HeroBackpackRemovalBridge and ShopSale/Reward bridges bind exact supplied Items to HERO:PLAYER and rely on caller context.
- GrimoireExchange transfer binds both Hero and Companion inventories directly; caller context is the live UI, not a membership validator.

### COMPANION
- Party.add appends the NPC to `companions` before calling bindNpc; this is a valid just-added boundary.
- Quickbar use resolves the live companion, then calls bindNpc before use.
- bindParty iterates a supplied GameData Party; no global GameData identity check.
- NPCBagLootable is constructed by GrimoireV5 ExchangeOpener from the selected companion and binds the real bag, not the temporary adapter.
- Companion Grimoire buildSlots/buildBag directly bind equipment and bag using spawn_id. No membership guard inside those methods.

### MAP_CONTAINER / WORLD_CONTAINER
- MapContainer.h and WorldContainer.h call the binding bridge every time the Items getter is accessed.
- Map owner ID is current level + coordinates. World owner ID is object id.
- Both use bindIfNeeded mismatch refusal, but neither bridge proves the container object belongs to the current live collection.

### GROUND_LOOT: creation exception and cleanup
- GameObject constructor allocates uniqueID via GameLevel.d() before insertion, so a fresh Loot object has an ID while its construction is in progress.
- GameLevelData.a(Loot) adds the object to the current level's `loots` list before GroundLootBridge.bindLoot.
- GroundLootBridge.bindLevel iterates the supplied level's loot list, but ownerId derives the global current GameData.CurrentLevel; supplied-level/current-level identity is not checked.
- GroundLootBridge.mergeSlot is called only from Loot constructor `<init>(IILjava/util/ArrayList;)`, in GameLevelData.D. The destination Loot is freshly constructed and not yet inserted into current loots; source Loot entries come from the current list. A current-list-only guard would incorrectly reject this valid merge-construction path.
- After constructor merging, GameLevelData.a adds the new destination and binds normally.
- onLootDestroyed is called in destruction/cleanup paths including GroundLoot list cleanup and Lost Inventory overflow rollback after list removal. Membership guards belong to bind, not unbind/cleanup.

## Proposed API boundary

Avoid one generic `bindItems(object,type,id)` that trusts caller-provided IDs. Prefer owner-specific bridge validation before Registry binding:
- `bindCurrentHero(gameData, bag, inventory)`
- `bindCurrentCompanion(npc, spawnId, allowJustAdded)`
- `bindCurrentMapContainer(container, currentLevel)`
- `bindCurrentWorldContainer(container, id)` with read-only membership
- `bindCurrentGroundLoot(loot, currentLevel)`
- `bindMergeConstructionDestination(destination, source, currentLevel, freshConstructionContext)`
- Lost Inventory transaction-scoped binding/capture API.

Registry can remain the low-level token allocator, but direct production callsites should be routed through validated bridges. Migration and transaction code must preserve original ItemRecord references.

## Membership-guard model
Archive: `ItemManager_OwnerMembershipGuard_Model_2026-11-27.zip`
- SHA-256 `b7a8022a64b507f9f3cc41fb6a25dd76fd0965c40607db63146f41164acb8797`
- ZIP integrity PASS; **32 deterministic checks PASS**.
- Covers Hero current GameData/fields, Companion roster and just-added timing, MapContainer current level/list, WorldContainer read-only membership, Ground Loot current list and add-before-bind, merge-construction exception, Lost Inventory current fields and captured transaction scope, and stable-owner mismatch.
- Model only; it assumes candidate membership validators and does not implement production hooks.

## Status / next
Caller families and valid exceptions are now mapped. Before implementation, decide whether to add owner-specific validated bridge APIs or retrofit existing bridge methods. Then prepare a narrow patch plan with exact callsite list and regression tests. No production changes, DEX/APK build or runtime tests.
