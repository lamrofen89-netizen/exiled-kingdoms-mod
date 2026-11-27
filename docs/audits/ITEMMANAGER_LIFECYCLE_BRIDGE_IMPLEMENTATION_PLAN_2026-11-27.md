# ItemManager lifecycle/owner bridge implementation plan — 2026-11-27

## Status
Planning only. No production Smali/Java modifications, DEX/APK build, installation or runtime tests.

This plan is based on the exact caller matrix and lifecycle lock audit. Proposed helper APIs below are design names, not existing source signatures.

## Stage 0 — Freeze validation contract
1. Treat `ItemStatusManager.class` monitor M as canonical state gate.
2. Registry token/binding map uses R; canonical+Registry operations are M→R.
3. Cleanup detaches under R and releases R before exact-token clear under M.
4. Seed cache is moved under M or made subordinate M→S; no S→M/R.
5. Trace snapshots owner/slot/item data before file serialization and never resolves Registry under T.
6. Persistence capture/restore and Migration stop independently synchronizing over canonical Manager state.
7. Validated-swap mismatch behavior is decided before Core integration.

## Stage 1 — Lifecycle coordinator

Proposed new helper: `ItemManagerLifecycleCoordinator` (package `net.fdgames.mod`).

Responsibilities:
- `resetForNewGame`: M-gated canonical reset, R-gated Registry token/binding reset, seed-cache reset, InstanceId=1, generation increment.
- `resetBeforeLoad`: same clean baseline before version branch.
- `restoreCurrentVersion`: rebuild only from valid current-version snapshot while M remains held; owner tokens created under M→R.
- Legacy/null/unknown version: remain clean baseline; do not retain previous save state.
- Provide one lifecycle boundary so New Game/Load cannot interleave with canonical transaction or seed operation.

Do not combine reset locks until ContainerIdentitySeed has been changed to obey the new order.

## Stage 2 — Registry cleanup and migration

Existing source methods that require attention:
- Registry bindItems/getOwner: M→R; RAW migration occurs under M, not an independent Mi monitor.
- clearOwner/unbindItems/clearOwnerType: detach exact tokens/bindings under R; exact token records are cleared after R release under M.
- New Game reset: coordinator owns atomic reset; avoid separately invoked M/R resets from the current GameData New Game path.
- Preserve shared owner semantics: clearing one object binding does not clear records while another object remains bound to the exact token.

Candidate invariants:
- Registry never calls ItemStatusManager while holding R.
- Migration never touches canonical map without M.
- Delayed cleanup only removes the detached token, never a new token for the same textual owner key.

## Stage 3 — Owner-specific validation bridge

Proposed new helper: `ItemManagerOwnerBindingBridge`, or split validators by owner family if register/API complexity requires it.

It should not trust arbitrary caller-supplied owner type/id pairs. Each family validates physical membership before calling low-level Registry binding.

### HERO
- Validate exact current GameData and current backpack + Player sheet inventory.
- Existing HeroEquipment onEquip/onUnequip already compare passed inventory with current sheet inventory; preserve this and extend to beforeRemove path.
- HeroItemManagerBridge.sync/syncCurrentHero currently accept supplied object graphs without current-instance comparison.
- Proposed read-only current-GameData check must avoid the lazy `GameData.O()` getter side effect when static GameData is null. A targeted helper inside GameData may be needed.

### COMPANION
- Validate object identity against Party lookup by spawn_id.
- Party.add path is valid after the NPC is appended; Quickbar path resolves current NPC; bindParty must validate current GameData/Party.
- NPCBagLootable ExchangeOpener and Companion Grimoire/Exchange direct bind paths need current-roster validation.
- Do not accept a stale NPC object merely because spawn_id matches a current roster entry.

### MAP_CONTAINER
- Validate exact object membership in current `GameLevelData.r()` list before binding.
- Keep existing OwnerToken mismatch refusal.
- The getter path may repeatedly invoke validation; it must remain idempotent and avoid seeding duplicate InstanceIds.

### WORLD_CONTAINER
- `GameData.d(String)` is lookup-or-create and cannot be used as validator.
- `worldContainers` is private. Add a read-only membership helper in GameData, or another non-creating validator, before bridge integration.
- Compare object identity and requested ID.

### GROUND_LOOT
- Ordinary bind requires current list identity from `GameLevelData.t()` and current-level key.
- `GameLevelData.a(Loot)` adds to current list before binding; preserve this order.
- `bindLevel` must reject a supplied level whose loots list is not the current list.
- `onLootDestroyed` cleanup must not require list membership because callers can remove the Loot first.
- **Merge-constructor exception:** GameObject constructor allocates uniqueID; Loot constructor merges source entries from current list into a freshly-created destination before that destination is inserted. Only this explicit constructor-scoped path may bind a destination not yet in the current list. Source must be current-list member; destination must be proven fresh by caller provenance, not a generic flag accepted from arbitrary code.

### LOST_BACKPACK / LOST_EQUIPMENT
- Bind current GameData lost fields on ordinary paths.
- Recovery may capture an old object for a bounded transaction; only those captured references are valid until transaction finish.
- Finish recovery unbinds empty/captured objects. No generic post-transaction rebinding.

## Stage 4 — Target callsite groups

| Group | Current source callers | Planned action |
|---|---|---|
| Hero lifecycle | Player.y0; GameData New Game; SaveBridge beforeSave/afterLoad | Route through lifecycle coordinator/current-Hero bridge; preserve New Game ordering but remove split reset. |
| Hero UI/equipment | GrimoireGear.refresh; HeroEquipment onEquip/onUnequip/beforeRemove; Items.ekPurge | Validate current Hero object graph; preserve existing inventory identity check. |
| Hero transactions | HeroBackpackRemoval; ShopSale; Reward; Exchange; TakeAll; ContainerToHero; transfer bridges | Validate destination/current Hero once at transaction entry; captured transaction references remain scoped. |
| Companion | Party add; bindParty; Quickbar; GrimoireCompanionGear buildSlots/buildBag; NPCBagLootable; GrimoireExchange | Validate exact live roster NPC; explicit just-added path after append. |
| Map/world containers | MapContainer.h; WorldContainer.h | Bridge validates current collection identity; world needs read-only helper. |
| Ground Loot | GameLevelData add; bindLevel; merge constructor; transfer/pickup; destroy cleanup | Current-list validation on bind, explicit merge construction context, cleanup exempt from membership. |
| Lost Inventory | Player lose/recover hooks; recovery overflow; finishRecover | Current-field + transaction-capture validation. |

Do not globally validate every transfer endpoint independently if the operation intentionally holds captured physical references. Validate owner at transaction entry and preserve exact endpoint/token evidence through commit.

## Stage 5 — Save/Load and snapshots
- Capture canonical state under M as detached owner/slot/ItemRecord-status snapshot; no live HashMap references in saved payload.
- JSON serialization/file diagnostics happen after M release.
- Load resets clean baseline before version decision. Current-version data restores under M; legacy/null/unknown leave baseline.
- Bind live objects only after loaded GameData/Level/Party structures are installed.
- Reset generation is supplemental; membership validation remains mandatory.

## Stage 6 — Regression suite
Minimum tests before injection:
1. M/R and M/R/S deadlock stress.
2. Bind/migrate/transfer concurrency.
3. Shared token last-unbind.
4. Delayed old-token cleanup race.
5. New Game + current Load + legacy/null/unknown Load same process.
6. Save snapshot detached from live status maps.
7. Hero stale GameData/backpack/inventory rejected.
8. Companion stale same-spawn_id NPC rejected; just-added after append accepted.
9. MapContainer stale same-coordinate object rejected.
10. WorldContainer absent/stale object rejected without creating container.
11. Ground Loot ordinary bind, load bind, constructor merge destination exception, rollback cleanup after list removal.
12. Lost Inventory current fields/captured transaction object/post-transaction stale object.
13. Seed repeated getters/cache clear preserve identity; mismatched item replacement policy explicit.
14. Stackable/excluded items remain without InstanceId.
15. Transaction Core move/swap behavior matches production caller semantics.
16. Verify class descriptors, DEX references, registers, classes2 placement and APK packaging.

## Toolchain / integration boundary
Current environment lacks D8/DX/Smali/Baksmali/Apktool. Existing classes2 Java-backed precedent is source-confirmed, but exact conversion commands/tool versions are not recovered. Do not create Java production files and claim integration until conversion/disassembly can be inspected.

## Next action
Before code, create a hook-by-hook patch checklist with exact source method/callsite and guard contract, then decide which read-only helpers need targeted injections into GameData/GameLevelData. Keep production changes minimal and preserve vanilla physical mutation/rollback.
