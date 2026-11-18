# ItemManager lifecycle follow-up — 2026-11-17

## Baseline

- Current source: `smali.zip`
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`
- Scope: re-check of F-005 and F-012 against current Smali and available runtime logs.
- No APK build or new runtime test was performed during this follow-up.

## F-005 — restore with absent/unknown ItemManager data

### Static source evidence

Verified in `ItemManagerPersistence.restore(Data)`:

1. `ContainerIdentitySeed.clearSeeded()` executes before the data/null/version checks.
2. For version 1, `ItemStatusManager.owners` is cleared and records are reconstructed.
3. For null data (`RESTORE_NULL`) or unknown version (`RESTORE_UNKNOWN_VERSION`), the method does not clear `ItemStatusManager.owners`.
4. `Serializer.LoadGame()` calls restore only after the ordinary game and level state have loaded.
5. New-game initialization separately calls `ItemStatusManager.resetForNewGame()` and `ItemOwnerRegistry.resetForNewGame()`.

### Runtime-log evidence

- `item_manager_debug_6.txt`: a load begins with 3 registry owners, 3 Items bindings and 3 status owners. The load then emits `RESTORE_NULL`. The post-restore snapshot still contains those 3 owners and their records (including HERO:PLAYER and two companion owners). The subsequent LOAD_SUCCESS snapshot retains them.
- `item_manager_debug_8.txt`: a different load follows a GameData reset. Its pre-load registries are empty; after `RESTORE_NULL`, the post-restore registries remain empty. A later `INV_PURGE`/owner-binding sequence creates the hero owner binding.

This confirms at runtime that the null-restore path preserves whatever ItemManager records are already resident in the process. It does **not** prove those retained records were wrong for the newly loaded game, nor does it show a player-visible InstanceId corruption. The stale-state risk is real; its harmful outcome remains unproven.

### Assessment

F-005 remains open as a lifecycle risk. A targeted test is needed: load a legacy save without `itemManagerData` after a current save with known, distinct hero/companion items in the same app process, then compare physical slot contents against the surviving ItemManager records and InstanceIds. Restarting the app between the saves would not test this specific risk.

## F-012 — hero post-load binding/synchronization

### Static source evidence

- `HeroItemManagerBridge.syncCurrentHero(GameData)` exists.
- There are zero callsites of `syncCurrentHero` in the current Smali archive.
- `HeroItemManagerBridge.sync(...)` has callsites in `GameData`, `Player`, and `GrimoireGearV5`.
- The `Player.y0()` callsites are in `GameData.d()` and `ScriptedAction`; the method binds the hero backpack/equipment and then resets/rebuilds inventory state. They are not demonstrated to be normal Serializer post-load hooks.
- `Serializer.LoadGame()` calls `ItemManagerPersistence.restore()` after loading, but does not explicitly call `syncCurrentHero()`.

### Runtime-log evidence

- In `item_manager_debug_6.txt`, the post-`RESTORE_NULL` and LOAD_SUCCESS snapshots contain HERO:PLAYER owner state and a binding for the hero CharacterInventory. This demonstrates that a hero binding exists by the time those snapshots are emitted, but it does not establish whether it was reconstructed for the newly loaded objects or retained from the pre-load session.
- In `item_manager_debug_8.txt`, the post-restore snapshot is empty; shortly afterwards `INV_PURGE` and `OWNER_BIND_BEGIN` occur, followed by hero inventory audit activity. This is consistent with a later lazy binding path.

### Assessment

The explicit post-load `syncCurrentHero()` hook is absent. However, runtime logs show that hero owner state/binding can be present after loading, including via later lazy operations. Absence of that particular call is not proof of lost InstanceIds. F-012 remains an integration/provenance question, not a confirmed runtime defect.

## Important correction to prior notes

Earlier wording implied that the lack of `syncCurrentHero()` alone established a post-load hero identity loss. That conclusion was too strong. Current evidence establishes an absent explicit hook only; available logs show post-load hero binding state but do not distinguish retained from newly reconstructed state.

## Release focus

- Do not patch yet.
- Highest-value test: load a legacy save without `itemManagerData` after a current save in the same app process, then verify whether any retained records disagree with physical itemId/slot contents.
- For F-012, trace the first normal hero backpack/equipment operation after Serializer load and determine whether binding happens before the first ItemStatusManager lookup/mutation. Do not add a redundant sync hook unless this trace or a runtime test demonstrates a gap.
- Keep quest/loot generation internals out of scope; only verify whether an eligible item receives and retains its InstanceId through existing ItemManager entry points.


---

## Addendum — F-005 stale-owner reuse risk revalidated against 2026-11-17 Smali

### Current-source facts

- `ItemManagerPersistence.restore(null)` logs `RESTORE_NULL` and returns without clearing `ItemStatusManager.owners`.
- `restore(unknownVersion)` also returns without clearing that map.
- The valid version-1 path does clear `ItemStatusManager.owners` before importing records.
- `ItemStatusManager.resetForNewGame()` and `ItemOwnerRegistry.resetForNewGame()` are called from `GameData.a(PlayerCreation, I)`, the new-player/new-game initialization path.
- The ordinary Serializer load path replaces the active GameData singleton with the deserialized `SaveGameData.gamedata` object, then calls `restore(itemManagerData)`. It does not call either new-game reset method.
- The canonical `ItemOwnerRegistry.owners` map is not cleared on `RESTORE_NULL` or `RESTORE_UNKNOWN_VERSION`. A later binding of a newly deserialized Items object can therefore resolve to the same canonical OwnerToken while the previous ItemStatusManager records remain in memory.

### Concrete conditional failure mechanism

If a current save first creates an ItemRecord for an eligible equipment item at Hero backpack slot N, then a legacy save without `itemManagerData` is loaded in the same process with a different physical instance of the same itemId at the same slot N, the stale record can be reused:

1. `restore(null)` leaves the prior canonical owner records in `ItemStatusManager.owners`.
2. The new deserialized Hero backpack object is later bound to the existing `HERO:PLAYER` OwnerToken.
3. `HeroItemManagerBridge.sync()` calls the normal InstanceId lookup for the physical item at slot N.
4. `getRecord()` returns an existing record when its stored itemId equals the current physical itemId; it does not know that the record came from a different save.
5. The new physical item can inherit the previous save's InstanceId and statuses.

This is a static conditional mechanism. Existing logs showing records after `RESTORE_NULL` establish retention, but do not by themselves prove that the retained record was reused by a different physical item.

### Targeted natural test

1. In the current mod, place an eligible non-stackable equipment item with itemId X in Hero backpack slot N and save. Record its InstanceId.
2. Without restarting the app, load an original/legacy save that has no `itemManagerData` and has a separate physical item with the same itemId X in the same Hero backpack slot N.
3. Open Hero Grimoire to trigger the normal lazy binding/sync.
4. Compare the InstanceId after sync with the first save's InstanceId.

Expected result if F-005 manifests: the second physical item reuses the first save's InstanceId. A different itemId or different slot would not prove this specific reuse case.

### Disposition

F-005 remains OPEN / STATIC-CONFIRMED conditional stale-state risk. No runtime reproduction has been claimed. Do not add a post-restore Hero sync in isolation until the null/unknown restore policy is decided; otherwise sync may legitimize stale records. The combined load correction must distinguish valid imported snapshots from absent/unsupported data, clear stale ItemStatusManager records when no compatible snapshot exists, then bind/sync current Hero objects and reseed loaded Ground Loot as required by F-017.


---

## Addendum — F-005 revalidated against 2026-11-19 Smali

**Current source:** `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.  
**Method:** Python archive-wide exact-callsite scan and direct inspection of the current Smali methods. No source edits, APK build or runtime test.

### Confirmed current-source details

1. Archive-wide scan finds exactly one direct invocation of `ItemManagerPersistence.restore(Data)`: `Helpers/Serializer.smali:664`. It runs after the normal game/level load and after the game-level post-load call at line 660.
2. The same Serializer method then calls `HeroItemManagerBridge.syncCurrentHero(GameData)` at line 669 and `GroundLootBridge.bindLevel(GameLevelData)` at line 675. These are post-restore hooks and do not change the null/unknown restore policy.
3. `ItemManagerPersistence.restore()` clears `ContainerIdentitySeed` before validating the snapshot. It clears `ItemStatusManager.owners` only after confirming non-null data with version 1. The null and unknown-version branches only log and reach the common return.
4. `ItemOwnerRegistry.getOwner(type,id)` returns the existing canonical OwnerToken from its static `owners` HashMap when the same owner key is requested. `ItemOwnerRegistry.resetForNewGame()` clears both the canonical owner map and Items-object bindings, but the current Serializer load path does not call it.
5. `ItemStatusManager.owners` is a WeakHashMap keyed by owner objects. Since canonical OwnerTokens remain strongly held by `ItemOwnerRegistry.owners`, the old token remains available as the key after a null/unknown restore. A newly deserialized Items object can bind to that same token.
6. The new-game reset remains in `GameData.a(PlayerCreation, I)`, where both ItemStatusManager and ItemOwnerRegistry are reset. That is a separate new-game path, not an ordinary save-load cleanup.

### Refined assessment

**CONFIRMED:** the current source retains ItemStatusManager owner records and canonical OwnerTokens on null/unknown ItemManager snapshots. The sole Serializer restore call is followed by Hero sync and Ground Loot binding.

**CONDITIONAL MECHANISM:** when a newly loaded eligible physical item has the same itemId and slot as an old record under the reused canonical owner token, normal lookup can accept that record. This can carry the previous save's InstanceId/statuses onto a different physical item. The current archive confirms the necessary static conditions; it does not prove a player-visible corruption on this exact source build.

**Not a defect by itself:** retaining the monotonic `nextInstanceId` high-water mark across a legacy load is not classified as harmful. Do not reset it to 1 as part of a null/unknown restore fix without a separate collision analysis.

### Narrow correction boundary (design only; not implemented)

If the policy is to prevent cross-save stale-record reuse, the narrow candidate is to clear `ItemStatusManager.owners` when the ItemManager snapshot is absent or unsupported, while preserving the canonical owner registry and the monotonic InstanceId counter. Subsequent Hero sync and Ground Loot binding can then rebuild records for the newly loaded physical objects. This remains a design proposal pending review of all load/transition semantics; no patch is prepared.

### Runtime test still required

Use one process, without force-stopping the app between loads:

1. In a current save, place an eligible equipment item with itemId X in Hero backpack slot N and record its InstanceId.
2. Load a legacy save lacking `itemManagerData`, containing a separate physical item with the same itemId X in the same Hero slot N.
3. Inspect the post-load debug snapshot and then trigger Hero sync/Grimoire access.
4. Compare the resulting InstanceId and status map with the first save.

A matching old InstanceId on the second physical item would reproduce the conditional mechanism. Merely observing old records after `RESTORE_NULL` is retention evidence, not proof of reuse.
