# ItemManager lifecycle patch hook checklist — 2026-11-27

## Scope
Static source-derived implementation checklist only. Proposed new helper API names are design labels. No production edits, DEX/APK build or runtime tests.

## A. Atomic lifecycle reset/restore

| Exact source method | Current ItemManager calls | Candidate change |
|---|---|---|
| `GameData.a(PlayerCreation,int)` | resetForNewGame M; resetForNewGame R; clearSeeded S separately | Replace split reset calls with one M-first coordinator reset. Preserve later New Game setup and Hero sync. |
| `ItemManagerSaveBridge.afterLoad(SaveGameData)` | restore(save.itemManagerData), then bindParty, Hero sync, GroundLoot bindLevel | Restore must internally establish clean baseline before null/version branch and rebuild valid data under M. Keep bind order after GameData/Level installation. |
| `ItemManagerPersistence.restore(Data)` | clears Seed cache, then current-version branch clears Manager map and rebuilds; null/unknown exits without clean state | M-gated reset + version branch + restore. Legacy/null/unknown leave baseline; valid restores exact records/counter. |
| `ItemManagerSaveBridge.beforeSave(SaveGameData)` | Hero sync, bind Party, capture | M-gated detached snapshot. Serialize after lock release. |
| `Serializer.a(int,int)` LoadGame | installs loaded GameData, completes level load, calls afterLoad | No separate pre-JSON reset needed if afterLoad coordinator atomically resets/restores before rebinding; verify call order after implementation. |
| `GameLevelData.C()` | GroundLoot reset, lastID=1 | Keep owner-type reset and level-ID reset semantics, but route cleanup through safe Registry two-phase contract. |
| `GameLevelData.k()` | GroundLoot reset then clears level lists | Keep cleanup semantics. Reset may be idempotent after New Game coordinator; do not remove without caller review. |

## B. Registry and canonical synchronization

| Exact source method | Required |
|---|---|
| `ItemOwnerRegistry.bindItems(Object,String,String)` | M→R; migration under M; no R→M nested call. |
| `ItemOwnerRegistry.clearOwner(String,String)` | detach token under R; release R; clear exact token under M. |
| `ItemOwnerRegistry.unbindItems(Object,String,String)` | remove object binding under R; if last binding and owner map still points to exact token, detach; release R; clear token under M. |
| `ItemOwnerRegistry.clearOwnerType(String)` | detach matching tokens and bindings under R; clear detached exact tokens under M. |
| `ItemOwnerRegistry.resetForNewGame()` | coordinator-owned M→R clear; no independent reset interleaving. |
| `ItemOwnerMigration.migrate(Object,Object)` | canonical map access under M; remove separate Mi monitor. Collision policy remains canonical-wins unless explicitly changed. |
| `ContainerIdentitySeed.seed(Object,String,String)` | M-first; owner resolve/seeding under canonical gate; no S→M/R. Prefer cache under M. |
| `ContainerIdentitySeed.clearSeeded()` | M-gated; atomic with lifecycle reset. |
| `ItemManagerPersistence.capture/restore` | M; capture detached deep snapshot; restore clean baseline and valid rebuild. No P monitor over canonical map. |
| `ItemManagerTraceDiagnostic.logSlot` | no Registry resolve while T held; immutable snapshot before logging; no T→M/R. |
| `ItemStatusManager.transferSlotIfMatches` and other transaction methods | Keep vanilla physical mutation boundary and exact-record commit; diagnostics must not participate in correctness or hold file I/O under M. |

## C. Owner validation hook list

### HERO:PLAYER
- `HeroItemManagerBridge.sync` / `syncCurrentHero(GameData)`: validate current GameData identity and exact backpack/inventory.
- `Player.y0()`: current Player/backpack/inventory lifecycle path; validate before binding; preserve clear-old-inventory and replacement order.
- `GameData.a(PlayerCreation,int)`: newly created Hero objects are current within New Game; bind after coordinator reset.
- `GrimoireGearV5.refresh()`: validate current Hero backpack.
- `HeroEquipmentItemBridge.onEquip/onUnequip`: preserve existing inventory identity check; `beforeRemoveByItemId` needs the same current inventory check.
- `HeroBackpackRemovalBridge.beforeRemove`, `ShopSaleItemRecordBridge.removeSoldItem`, `RewardItemIdentityBridge.onRewardAdded`: validate exact current backpack before bind.
- `GrimoireExchangeV5.transferSlot`: validate current Hero endpoint and current selected Companion before transaction.

### COMPANION
- `Party.a(NPC)`: bind only after append; validate roster lookup returns exact NPC.
- `CompanionOwnerBindingBridge.bindParty(GameData)`: validate supplied GameData is current; each NPC exact roster member.
- `CompanionQuickbarHooks.useSlot`: resolved current NPC; exact identity check before bind/use.
- `GrimoireCompanionGearV5.buildSlots/buildBag`: current roster identity before direct bind.
- `NPCBagLootable.<init>(NPC)` (ExchangeOpener): selected NPC must be current Party object.
- `GrimoireExchangeV5.transferSlot`: validate selected NPC and bag/equipment references.

### MAP_CONTAINER
- `MapContainer.h()` → `ContainerOwnerBindingBridge.bindMapContainer`: validate exact object in current `GameLevelData.r()`; preserve stable owner mismatch refusal and seed idempotence.

### WORLD_CONTAINER
- `WorldContainer.h()` → `bindWorldContainer`: validate exact object in current GameData collection and matching ID. Add read-only membership helper because `GameData.d(String)` creates on miss.

### GROUND_LOOT
- `GameLevelData.a(Loot)`: list insertion precedes bind; retain.
- `GroundLootBridge.bindLevel(GameLevelData)`: compare supplied loot-list identity to current `GameLevelData.t()`; iterate only current list.
- `GroundLootBridge.mergeSlot(Loot,Loot,int)`: validate current source and allow fresh constructor destination only through this caller-proven path. This method's sole source caller is Loot constructor merge.
- `GroundLootBridge.onLootDestroyed(Loot)`: cleanup does not require list membership; it can be called after removal.
- `GroundLootIdentitySeed.onLootBound`: validate current destination lifecycle; preserve transfer-before-fallback seed ordering.

### LOST_BACKPACK / LOST_EQUIPMENT
- `LostInventoryIdentityBridge.ensureBoundItems`: current GameData fields or explicit recovery transaction capture.
- `onLoseBegin`: lifecycle owner clear before new Lost Inventory state.
- `recoverOverflow`: captured source object and newly inserted current Ground Loot destination within recovery transaction.
- `finishRecover`: reconcile, then unbind captured/current objects; stale objects rejected after transaction finishes.

## D. Existing API/helper needs

- GameData current-instance read-only check: private static current pointer; `O()` is lazy and can instantiate when null, so it is not ideal as a validator.
- GameData WorldContainer membership helper: private list; existing `d(String)` lookup-or-create must not be used for validation.
- Current MapContainer list exists via `GameLevelData.r()`; current Loot list via `t()`. Compare object identity.
- Party lookup by spawn_id exists via `Party.b(String)`; compare object identity.
- Lost Inventory transaction capture state needs explicit lifecycle, not generic Registry acceptance.

## E. Regression checklist

- New Game reset atomic and generation advance.
- Current/valid/legacy/null/unknown same-process Load.
- Save snapshot detached from live maps.
- Bind/migration under M; no deadlock in M/R/S stress.
- Shared owner unbind and exact delayed cleanup.
- Stale Hero/Companion/Map/World/GroundLoot objects reject.
- Companion just-added after roster insertion accepts.
- Ground Loot ordinary insertion-before-bind, bindLevel current list, constructor merge exception, cleanup after removal.
- Lost Inventory capture allowed only during recovery.
- Stackables excluded; mismatch policy explicit.
- Swap behavior matches production caller semantics.
- DEX descriptors/registers/classes2 placement and APK package validation.

## Next
Turn this checklist into a patch sequence with files-only patches, starting with lock-safe Registry cleanup and lifecycle reset coordinator. Do not patch until DEX/toolchain inspection is available or the user explicitly supplies the build/validation workflow.
