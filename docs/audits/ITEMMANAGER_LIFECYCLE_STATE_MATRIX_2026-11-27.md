# ItemManager Lifecycle State Matrix — 2026-11-27

## Exact source baseline

- Archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Python extraction/review; no production edits.

## Lifecycle matrix

| Event | ItemStatusManager owners / counter | Registry token cache / object bindings | Seed cache | Ground Loot |
|---|---|---|---|---|
| Save | capture snapshots owners/counter | unchanged | unchanged | current level bound during capture preparation |
| Valid v1 Load | owners cleared/rebuilt; counter restored to max(saved counter, highest ID + 1) | not cleared; canonical tokens reused via getOwner; old weak object bindings remain until GC or explicit unbind | cleared before restore | post-load level bind runs after restore |
| Legacy/null ItemManagerData Load | **not cleared; counter not reset** | not cleared; later stable bindings can resolve old records | cleared | post-load level bind runs |
| Unknown version | **not cleared; counter not reset** | not cleared | cleared | post-load level bind runs |
| New Game | reset owners and counter to 1 | Registry owners + object bindings cleared in separate call | cleared in separate call | GameLevelData.k() calls GroundLootBridge.resetAll() |
| GroundLoot resetAll | no direct reset | clearOwnerType("GROUND_LOOT") may clear canonical owners and bindings for that type | unchanged | owner-type cleanup |
| ContainerSeed clear | no direct reset | unchanged | ContainerSeedRegistry cleared | unchanged |

## Exact Save/Load order

### Save

1. Serializer constructs SaveGameData and assigns GameData, GameLevelData, queue and game version.
2. ItemManagerSaveBridge.beforeSave:
   - sync current Hero;
   - bind Party companions;
   - ItemManagerPersistence.capture();
   - assign itemManagerData.
3. Serializer immediately calls Json.prettyPrint(SaveGameData).
4. Capture's RecordData stores the statuses HashMap reference, not a deep copy. The inspected Serializer path prettyPrint follows synchronously and no intervening ItemManager mutation call was found. Concurrent mutation remains unverified.

### Load

1. Serializer parses SaveGameData, including up to three attempts if saved level data is empty.
2. Installs loaded GameData into the global GameData reference.
3. Loads/restores the level and completes level post-load work.
4. ItemManagerSaveBridge.afterLoad:
   - ItemManagerPersistence.restore(itemManagerData);
   - bind Party companions;
   - sync current Hero;
   - bind current Ground Loot level.
5. Load completion diagnostics.

### restore branches

- `restore(null)`: clears ContainerIdentitySeed cache, logs RESTORE_NULL, returns. Canonical owners and nextInstanceId remain unchanged.
- Unknown version: clears seed cache, logs unknown version, returns. Canonical owners and counter remain unchanged.
- Valid v1: clears canonical ItemStatusManager owners; rebuilds owner maps via Registry.getOwner; creates validated non-stackable ItemRecords; imports statuses; restores counter to max(saved counter, highest restored InstanceId + 1).
- Registry canonical token cache and object binding WeakHashMap are not cleared on valid restore.

## New Game exact sequence

`GameData.a(PlayerCreation,int)` is not synchronized and performs:

1. `ItemStatusManager.resetForNewGame()` (M): clear owners; nextInstanceId=1.
2. `ItemOwnerRegistry.resetForNewGame()` (R): clear canonical token map and physical object bindings.
3. `ContainerIdentitySeed.clearSeeded()` (S): clear seed cache.
4. Construct new Party, backpack and Player; Hero bridge syncs new objects.
5. `GameLevelData.k()`: invokes GroundLootBridge.resetAll(), which calls Registry.clearOwnerType("GROUND_LOOT"), then clears level lists.

The first three resets are separate synchronized calls (M, R and S), not one atomic lifecycle operation. A concurrent bind/record operation between status reset and registry reset can statically leave a canonical record whose binding is then cleared by Registry reset. The deterministic Python model demonstrates this interleaving. No concurrent runtime reproduction exists; if gameplay/lifecycle is effectively main-thread-only, practical exposure may be low.

## Additional valid-load stale-object binding risk

Valid restore clears the canonical owners map but does not clear Registry's object binding WeakHashMap or token cache. Stable token objects are reused by `getOwner(type,id)`. Therefore, an old live physical object that remains weakly bound to a stable owner can resolve into the newly restored owner map after load. This is a source-supported possibility if old objects remain reachable; no stale callback/UI/runtime scenario was reproduced.

## Python model

ZIP: `ItemManager_Lifecycle_Model_2026-11-27.zip`  
SHA-256: `8cd83b5af32aafdd373923e2bf182634e1e95f1141cc1d1c244e386682cefad`  
ZIP integrity: PASS  
Tests: **12 PASS**

Covered:
- Null/legacy and unknown-version restore preserve old canonical records and counter.
- Valid restore clears prior owner state and reconstructs IDs/counter.
- Old stable token cache is reused across valid restore.
- Old object binding can resolve newly restored records.
- New Game's sequential reset domains.
- Deterministic interleaving between status reset and Registry reset can leave a record after binding is cleared.
- Candidate lifecycle reset behavior.

Model only; no Android/game runtime test.

## Candidate lifecycle API (not implemented)

A safe lifecycle boundary should be designed with the existing lock graph in mind:

1. Load: detach/invalidate old object bindings and token lifecycle before restoring snapshot; then restore records/counter; bind only current loaded objects.
2. Legacy/null/unknown: choose explicit reset/migration policy. Never silently retain a prior save's static owner map.
3. New Game: reset canonical Manager state, Registry bindings/token cache and seed cache as one coordinated lifecycle boundary.
4. Do **not** simply add a synchronized M→R helper while existing Registry cleanup paths still nest R→M. The lock graph audit already proves that direction conflict. Cleanup must first be normalized to detach-under-R, release R, then clear exact owner under M, or another lock-safe contract.
5. Preserve GroundLoot reset semantics and verify its cleanup is not duplicated or broadened.
6. Add lifecycle tests for save-slot switching, legacy save after current save, unknown version, New Game, retained old object references, and interleaving reset/bind.

No production Smali/Java changes, DEX conversion, APK build/install or runtime tests.


## Same-process Load entrypoints follow-up

The load method `Serializer.a(int slot, int mode)` has multiple source callsites:

- Main load menu callback `e/a/b/e.a(F)`: dispatches `MENU_LOAD_DISPATCH`, then calls Serializer load.
- Save/load confirmation callback `e/a/d/h$d.result(Object)`: on affirmative response, calls Serializer load.
- Save/load UI `e/a/d/h.a(I)`: direct load branches call Serializer load.

The inspected caller branches do not invoke ItemStatusManager/Registry reset before Serializer load. This makes switching to another save through the in-game load UI a source-supported same-process path, not merely a hypothetical external caller. The legacy/null-data stale-state risk is therefore reachable by UI flow if a legacy save is loaded after ItemManager state was populated in the current process. Actual stale InstanceId/status reuse remains conditional on same owner/slot/itemId and is not runtime-reproduced.


## Ground Loot and location-reset follow-up — 2026-11-27

Exact-source methods/callers re-opened in `EK ENB 3.0_src(5).zip`:

- `GroundLootBridge.resetAll()` calls `ItemOwnerRegistry.clearOwnerType("GROUND_LOOT")`.
- `ItemOwnerRegistry.clearOwnerType(type)` removes matching canonical OwnerToken entries and calls `ItemStatusManager.clearOwner(token)`; it then removes every weak object binding whose token has that owner type. Other owner types remain untouched.
- `GameLevelData.C()`: calls `GroundLootBridge.resetAll()`, then sets `GameLevelData.lastID=1`. It is called from `GameLevel.InitializeLevel` and the map-respawn routine.
- `GameLevelData.k()`: calls `GroundLootBridge.resetAll()` before clearing level NPC, Loot, container and other lists. It is called during New Game and level cleanup/reset paths.
- New Game's ItemStatusManager/Registry/Seed resets occur earlier in `GameData.a(PlayerCreation,int)`; the later `k()` Ground Loot cleanup is redundant in state effect after the full Registry reset but preserves the level lifecycle contract.
- `k()` does not reset GameLevelData.lastID. `C()` does. Neither directly resets the global ItemManager nextInstanceId; that counter is reset only by ItemStatusManager.resetForNewGame() in the inspected reset paths.

### Reset invariants verified in the source-derived model

Model archive: `ItemManager_LifecycleReset_Model_2026-11-27.zip`, SHA-256 `108a087e53a6f671d65cecc9a3eaa8025bc949958403aaa578212d58713717cc`. ZIP integrity PASS; Python model **13 checks PASS**.

- Ground Loot reset removes its canonical records/tokens and live object bindings while preserving Hero records.
- Rebinding the same Ground Loot owner key after reset creates a fresh token with no old record.
- `C()` resets the level-local ID counter to 1 but leaves the global InstanceId counter unchanged.
- `k()` clears Ground Loot identity but leaves the level ID and global InstanceId counters unchanged.
- Repeated reset calls are idempotent.
- New Game clears all modeled owner state and resets global InstanceId counter to 1.

This is a source-derived deterministic model, not an Android runtime reproduction. The prior lifecycle matrix model remains separate and its 12-test result is not replaced or aggregated.

### Assessment / next step

The inspected Ground Loot cleanup is internally consistent with the stable owner key and level-local ID reset: cleanup removes old owner bindings before ID reuse, so a new object using a reused level ID does not inherit the old Ground Loot token/record. The broader New Game M/R/S reset remains non-atomic and the previously documented lock inversion still prevents a naive synchronized combined helper. No production patch is justified by this follow-up.

No Smali/Java production edits, DEX conversion, APK build, installation, or game runtime tests performed.


## Companion object/bag lifecycle follow-up — 2026-11-27

Static source review of Companion creation, bag lazy initialization, binding and party lifecycle:

- `Party.a(NPC)` checks existing roster entries by `spawn_id`. If a matching ID exists, it does not append/bind the new NPC; if new, it appends the NPC and calls `CompanionOwnerBindingBridge.bindNpc`.
- `CompanionOwnerBindingBridge.bindNpc` binds existing CharacterInventory and existing `NPC.bag` under `COMPANION:<spawn_id>`; it does not create a bag.
- `bindParty(GameData)` rebinds existing roster companions during save/load bridge preparation.
- `NPC.bag()` lazily creates an Items object when null. This is a creation point, not an identity owner assignment by itself.
- `NPCBagLootable` constructor calls bag(), binds the real bag to COMPANION:<spawn_id>, and seeds identity. The adapter is temporary and not serialized.
- Companion Grimoire `buildBag` calls bag(), binds it by spawn_id and performs physical audit before slot-loop identity reads/seeding. The UI path therefore establishes ownership before the bag is traversed.
- Quickbar `useSlot` resolves the live companion and calls bindNpc before bag/equipment use. Consumable bridge's `useBagSlot` is only called from this bound path in the inspected source. Quickbar `setSlotIndex` does not itself bind; its callsites are inside Grimoire UI paths after bag build.
- Party methods inspected show add/lookup/active-companion operations; no direct companion-list removal operation was found in Party. Dismissal/removal behavior outside Party was not exhaustively proven, so do not conclude global removal is impossible.

### Assessment

No live companion owner-ID rebind or bag replacement path was demonstrated. Stable `spawn_id` is the canonical companion owner key. Retaining records when active companion changes is consistent with the roster-based owner design. Existing weak bindings for old NPC/bag objects can coexist with new objects sharing the same spawn_id; this is a stale-object consideration, but the physical resolver's companion lookup searches the live Party roster rather than relying on arbitrary WeakHashMap iteration.

No production changes, DEX/APK build or runtime tests.


## Lifecycle lock-contract refinement — 2026-11-27

The candidate combined reset order M→R→S is **not safe with the current ContainerIdentitySeed implementation**: its static synchronized `seed` holds S while calling Registry resolveOwner (R) and Manager getInstanceId (M). The R and M calls are sequential, but S remains held across both; a reset holding M and waiting for S could deadlock with seed holding S and waiting for M.

Refined candidate:

- M is the canonical state/lifecycle gate.
- Registry state changes that touch canonical records use M→R. Registry cleanup must not call M while holding R.
- Seed operations acquire M first, perform owner resolution/record seeding, then acquire S briefly for cache bookkeeping. No S→M/R.
- New Game/reset can use M→R→S only after seed has been changed to obey the same hierarchy.
- Trace, Persistence and Migration stop using independent monitors for canonical-state access; diagnostics snapshot instead of nested reads.

Graph model: `ItemManager_LifecycleLockContract_Model_2026-11-27.zip`, SHA `82e758692d0f205d45f7ddf428d911746851ff7c9d4a35c3d31346bfc5732d46`; ZIP PASS; 12 checks PASS. Graph-only, not runtime proof.

No implementation. Exact seed-once cache behavior and races must be modeled with the two-phase cleanup model before any reset patch.


## Main-menu transition reset follow-up — 2026-11-27

Exact source caller: `e/a/b/e.a()V` (MainMenuScreen show) invokes `GameLevelData.E()` then `GameData.N()`. Neither method calls ItemStatusManager reset, Registry reset, GroundLoot reset or ContainerIdentitySeed clear. A scan of this screen class found no direct ItemManager reset references.

- `GameLevelData.E()` clears the static GameLevelData reference (with lifecycle diagnostics around it).
- `GameData.N()` clears the static GameData reference (with diagnostics).
- Canonical ItemStatusManager owner records/counter, Registry canonical OwnerToken cache, and seed cache therefore survive the main-menu transition until another explicit lifecycle reset/load branch runs. Weak physical-object bindings may disappear as old object graphs are collected; canonical tokens/records are not weakly keyed by physical objects and do not automatically disappear with them.
- Main-menu Save/Load UI is a source-supported same-process path. Valid ItemManager v1 restore rebuilds canonical records; New Game resets them; legacy/null/unknown ItemManagerData restore does not. This strengthens the already documented legacy-save contamination risk after returning to Main Menu.
- Exit-app caller also invokes GameData.N(), but application shutdown normally ends the process; no ItemManager reset is present there either.

This is source-supported static lifecycle behavior. It does not establish that stale records are used in a specific runtime sequence; the conditional same-owner/slot/itemId reuse scenario remains unreproduced. No production edits/build/runtime tests.


## Candidate clean-state boundary before every Load — 2026-11-27

The source-supported same-process Main Menu load path makes the previously identified legacy/null restore risk reachable through normal UI. Candidate policy: establish a clean ItemManager lifecycle boundary before branching on saved ItemManagerData, then valid data rebuilds the state; null/legacy or unknown-version data leaves the clean baseline. This should clear canonical owners/counter, Registry owner-token cache and physical bindings, and seed cache. The same reset coordinator can serve New Game, with the valid-load restore then importing the saved counter and records.

Model archive: `ItemManager_LoadResetPolicy_Model_2026-11-27.zip`, SHA-256 `22a902d723284c83da94f9df566091857cf7d75bae880713b01c08e16681846d`; ZIP integrity PASS; **17 checks PASS**. It compares current null-restore stale-state behavior against the candidate clean boundary, valid snapshot reconstruction, counter reset/restoration, old companion/ground owner cleanup and seed cache cleanup.

### Residual stale-object issue

The model explicitly does **not** claim that reset invalidates every retained old physical object. If an old object survives and is later passed to direct `ItemOwnerRegistry.bindItems`, it can be rebound to a newly created canonical token for the same stable owner key and thereby access restored records. The current API has no object-generation marker. A reset boundary alone clears old weak bindings but does not reject later stale-object rebinding. This needs either a generation-aware object/owner binding, a verified main-thread/lifecycle confinement contract that makes old callbacks impossible, or another explicit stale-object guard. No runtime scenario reproduced.

No production edits, DEX/APK build or runtime tests.


## Owner-specific stale-object binding coverage — 2026-11-27

A cross-owner binding review was performed after the load-reset candidate. Stable owner IDs alone do not prove a physical object belongs to the current lifecycle. Exact source summary:

| Owner | Stable key | Binding entry points | Current-object membership guard |
|---|---|---|---|
| HERO | `HERO:PLAYER` | HeroItemManagerBridge.sync/syncCurrentHero | No explicit comparison to current global GameData; sync uses supplied GameData fields. |
| COMPANION | `COMPANION:spawn_id` | bindNpc/bindParty; Party add; NPCBagLootable; Grimoire bag | bindParty iterates supplied roster; bindNpc itself does not verify roster membership. |
| MAP_CONTAINER | `MAP_CONTAINER:CurrentLevel:x:y` | MapContainer.h getter | Owner mismatch guard exists; no explicit current-level container membership test in bridge. |
| WORLD_CONTAINER | `WORLD_CONTAINER:id` | WorldContainer.h getter | Owner mismatch guard exists; no explicit live world-container membership test in bridge. |
| GROUND_LOOT | `GROUND_LOOT:CurrentLevel:uniqueID` | creation, bindLevel, transfer/merge | No explicit current-level loot-list membership test in bindLoot/ownerId. |
| LOST_BACKPACK / LOST_EQUIPMENT | fixed PLAYER owner IDs | recovery bridges | ensureBoundItems skips canonical objects and binds RAW; current GameData fields are used by normal recovery path, but generic bind has no lifecycle generation guard. |

### Ground Loot collision concern

`GroundLootBridge.ownerId(Loot)` uses the **current** GameData.CurrentLevel plus the Loot object's serialized uniqueID. `GameLevelData.C()` resets the level-local lastID to 1 and clears Ground Loot owner state. A retained old Loot object passed to `bindLoot` after reset is not membership-checked; it could therefore be assigned the current level + a reused ID and share a token with a new physical Loot object. Ground Loot physical resolution uses the generic Registry bound-object lookup, not a special current-list resolver. This is a conditional static risk; no stale callback/runtime collision was reproduced.

Normal inspected callers bind after adding new Loot to the current level list, bindLevel iterates the current list, and merge/transfer paths operate on current destinations. No current normal caller was shown passing an old object after level reset.

### Candidate guard direction

Prefer owner-specific live-membership validation at bridge boundaries, rather than generic ItemOwnerRegistry accepting any object/key pair:
- Hero sync: validate supplied GameData is the active loaded/new-game instance when appropriate.
- Companion: bind only the live NPC in the current Party roster, except an explicitly validated just-added companion.
- Map/world container: validate against current container collection/WorldContainer registry where possible; preserve stable key mismatch guard.
- Ground Loot: require object identity membership in current GameLevelData.loots for normal bind paths, with explicit creation/load/transfer call contracts.
- Lost Inventory: bind only current GameData lost fields or captured recovery objects within the recovery transaction.

This requires caller-context review before implementation so valid creation/load/transfer hooks are not rejected. No production changes or runtime tests.


### Ground Loot stale-bind collision model

ZIP: `ItemManager_GroundLootStaleBind_Model_2026-11-27.zip`; SHA-256 `01962de980725f94058926d71ec40627cc20a8cfdad48d0d8e6d8667d54bf2ac`; ZIP integrity PASS; **8 checks PASS**.

The model shows the owner-key collision after level reset/ID reuse if a retained old Loot object is bound after a new Loot with the same current-level key. Both physical objects then share the same token; generic bound-object lookup can choose either physical item. A current-list membership guard rejects the stale object and leaves only the current Loot binding. Model only; no stale post-reset binding callsite or runtime collision is proven.


## Live-membership validation API availability — 2026-11-27

Exact helper/accessor review for the candidate stale-binding guards:

- **Hero:** `GameData.O()` returns the current global GameData. `syncCurrentHero(GameData)` currently uses its parameter without explicit reference comparison against the global current object.
- **Companion:** `Party.b(String)NPC` is a read-only roster lookup by spawn_id and can be compared by object identity to validate a candidate NPC. `bindNpc` currently only checks null/spawn_id and does not perform this membership comparison.
- **MapContainer:** `GameLevelData.r()ArrayList<MapContainer>` returns the current level container list; object-identity membership can be checked without creating an object. `MapContainer.h()` currently binds on access.
- **Ground Loot:** `GameLevelData.t()ArrayList<Loot>` returns current level loot list; object-identity membership can be checked. `GameLevelData.a(Loot)` adds to the current list before bindLoot is called in the creation path.
- **WorldContainer:** `GameData.d(String)WorldContainer` is a lookup-or-create method; it creates and inserts a new WorldContainer when the ID is absent. It is not a safe read-only membership validator. The backing `worldContainers` field is private. A read-only membership helper would be needed if the bridge should reject stale WorldContainer objects.
- **Lost Inventory:** current GameData has direct `lostBackpack` and `lostEquipment` fields; recovery bridges capture old objects explicitly. Validation must distinguish current fields from intentionally captured transaction objects.

This narrows the implementation plan: current roster/list membership can be checked for Hero/Companion/MapContainer/GroundLoot using existing APIs. WorldContainer requires a new read-only accessor/helper; do not use the lookup-or-create method as a guard because that would create state on failed validation.

No production code changes or runtime tests.


## Integrated lifecycle coordinator candidate model — 2026-11-27

Model archive: `ItemManager_LifecycleCoordinator_Model_2026-11-27.zip`, SHA-256 `cb49dfddc7ee6bb27a1b3410149e67ce135e89ef417b3b9d92ad60513ab439b0`; ZIP integrity PASS; **24 checks PASS**.

The model combines the candidate clean lifecycle reset, generation/token freshness, owner-specific live-membership validation, map/world/companion seed behavior, Ground Loot owner-type reset, stackable skipping, shared-owner unbind semantics, and reset/reseed ordering.

Candidate contract reflected by the model:
- M-first lifecycle reset clears canonical records/counter, Registry token/bindings and seed cache; generation advances.
- Owner binding is accepted only when the bridge confirms current/live object membership. This is an input contract; actual bridge checks must be implemented separately.
- Map/world container seed-once behavior is cache-controlled; clearing cache does not duplicate matching InstanceIds. Companion seed has no cache but matching records remain idempotent.
- Ground Loot level reset clears only GROUND_LOOT owners/bindings and resets level ID where C() requires it; reused key gets a fresh token.
- Shared owner records survive unbind of one physical object and clear only after the last binding.

Model only. It does not prove Java monitor behavior, Android threading, actual weak-map iteration, DEX/Smali or runtime. WorldContainer membership validation still needs a read-only helper; candidate model assumes the bridge can supply live-membership evidence.
