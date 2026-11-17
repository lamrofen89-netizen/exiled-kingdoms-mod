# ItemManager audit update — 2026-11-17

## Control baseline

- Input archive: `/mnt/data/smali.zip`
- SHA-256: `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`
- Previous archive in the working directory: `smali(20261116-183816).zip`
- Current archive contains the same `ContainerIdentitySeed` / `ContainerSeedRegistry` one-time seed guard as the previous archive.
- This pass was static analysis only. No Smali files were modified; no APK was assembled or run.

## F-025 — repeat seed during Map/World Container TAKE

### Current-source finding

The old F-025 runtime trace (14 Nov) demonstrated that `ContainerWindowDebugLog.log()` called `Lootable.h()` at the dangerous point after `ContainerToHeroTransferBridge.finish()` and before physical source removal. The getter on MapContainer/WorldContainer calls `ContainerOwnerBindingBridge`, which calls `ContainerIdentitySeed.seed()`.

The current Smali contains an intervening mitigation not reflected in the old audit status:

- `ContainerIdentitySeed.seed()` checks `ContainerSeedRegistry.isSeeded(items)` for `MAP_CONTAINER` and `WORLD_CONTAINER`.
- After the first completed seed pass it calls `markSeeded(items)`.
- `ContainerSeedRegistry` uses a `WeakHashMap` keyed by the Items object.
- `clearSeeded()` is called by new-game initialization and `ItemManagerPersistence.restore()`.
- `Items` does not override `equals()`/`hashCode()` in its Smali class, so the current WeakHashMap key behavior is effectively object identity.

Therefore, for a container whose Items object has already completed its initial seed pass, the later diagnostic getter at `TAKE_SOURCE_REMOVE_BEGIN` does not repeat the seed. The old F-025 failure mechanism is statically guarded in the current source. The old 14-Nov runtime trace predates this mitigation and cannot prove the current build.

### Remaining caveat introduced by one-time seeding

The one-time cache also means a later item inserted into an already-seeded MapContainer is not picked up by another ordinary `seed()` call. A concrete direct-add path exists:

- `MapContainer.u()` checks a dynamic quest variation's `item_id` and inserts it with `Items.a(itemId)`.
- The map parser calls `u()` after loading a container.
- The quest-completion callback `e/a/d/g$d.smali` calls the map's `k()V`, which iterates loaded MapContainers and calls `u()` again.
- If that container's Items object was seeded earlier, the new item is not covered by the cached initial pass.
- `ContainerToHeroTransferBridge.begin()` only starts identity transfer when `getRecordIfExists()` returns a record. If no record exists, it allows vanilla TAKE, so an eligible non-stackable quest item could be moved without an InstanceId.

The supplied current `items.txt` does not establish whether every possible dynamic-quest `item_id` is stackable or non-stackable. Treat this as a conditional but concrete coverage gap, not as a confirmed runtime defect.

### F-025 disposition

- Original duplicate-seed mechanism: statically guarded in current Smali by one-time seed cache.
- Runtime confirmation against a build from the current archive: still required.
- New caveat: late dynamic-quest item insertion into an already-seeded MapContainer may bypass identity creation.
- No patch produced in this pass.

### Runtime acceptance checks

1. Build from the current archive and TAKE one eligible non-stackable item from a MapContainer.
2. Verify there is no new `ITEM_RECORD CREATE ownerType=MAP_CONTAINER` between `CONTAINER_TO_HERO_TRANSFER_SUCCEEDED` and `TAKE_SOURCE_REMOVE_DONE`.
3. Verify the emptied source slot has no residual ItemRecord.
4. Repeat for a WorldContainer.
5. If a dynamic quest can insert an eligible non-stackable item into a MapContainer after that container has already been opened/seeded, verify that the item receives an InstanceId before it can be taken. If such an item exists, add a narrow seed-on-insert hook to `MapContainer.u()` or an equivalent verified path.

## F-022 — duplicate `alchemy_chest` WorldContainer owner key

### Current-source finding

`GameData.d(String)` searches `worldContainers` and returns the first matching `id`. If no match exists, it creates and appends a WorldContainer. For `alchemy_chest`, the method then creates and appends a second WorldContainer with the same `id`, populates the second object, and returns it.

Consequences:

- First call for `alchemy_chest`: returns the second, populated object.
- Later call: iteration finds the first, empty object and returns it.
- Both objects have separate `Items` instances but the same canonical ItemManager owner key: `WORLD_CONTAINER:alchemy_chest`.
- The populated object's initial stock includes itemId 3204 (`Essence Gloves`, non-stackable according to the supplied `items.txt`) plus stackable potion items 5020 and 5021.
- Since ItemManager records are keyed through the canonical OwnerToken, two physical Items objects with the same owner token can collide on slot-based records.

### Reachability boundary

- `GameData.d(String)` is called by a generic `ScriptedAction` path using a runtime string, and by several UI callbacks for known container IDs such as `vault`, `vault2`, `vault3`, `vault4`, and `bag_of_holding`.
- The current Smali and supplied `rules.zip` do not contain another literal `alchemy_chest` reference outside the special-case implementation in `GameData.d(String)`.
- No `alchemy_chest` event was found in the supplied `item_manager_debug_6.txt` or `item_manager_debug_7.txt`.
- The current evidence therefore confirms the duplicate construction and owner-key collision mechanism, but does not prove that the current game data invokes `GameData.d("alchemy_chest")` in a reachable player flow.

### F-022 disposition

- Static duplicate construction: confirmed.
- Same ItemManager owner key on two physical Items objects: confirmed by the owner-key construction path.
- Runtime cross-talk / current-data reachability: not confirmed.
- Do not patch until a current game-data caller or runtime log proves the special key is used. If reachable, the narrow correction is to avoid creating/returning two physical containers for the same id; do not solve it by inventing a second owner key unless the game semantics require two independent chests.

## Next order

1. Complete current-build runtime confirmation for F-025 MapContainer and WorldContainer TAKE.
2. Resolve whether late dynamic-quest MapContainer insertions can be eligible non-stackables; if yes, add a narrow seed-on-insert hook.
3. Establish `alchemy_chest` reachability from the exact game data / runtime trace before changing `GameData.d(String)`.
4. Continue with the remaining roadmap: F-019 residual `Patching` path, F-024 rollback, F-012/F-017 save-load lifecycle, F-023 MapContainer key census, then F-026 reachability.
