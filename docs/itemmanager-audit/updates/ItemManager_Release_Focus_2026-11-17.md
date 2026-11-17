# ItemManager release-focus checkpoint — 2026-11-17

**Current source:** `smali.zip`  
**SHA-256:** `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`  
**ZIP integrity:** passed; 4,936 entries; 4,719 Smali files.  
**Scope:** release stabilization only. No Smali edits or APK build were performed in this checkpoint.

## Working direction

The objective is to finish and release ItemManager, not to audit or modify unrelated game systems. ItemManager owns individual item identity and identity continuity across supported inventory/container operations and save/load. It does not own quest conditions, loot-table generation, or general game-content logic.

Do not investigate quest generation or `loot.txt` further unless a concrete ItemManager failure demonstrates that an eligible item created by vanilla game logic fails to receive or preserve its identity. Do not change vanilla quest/loot behavior.

## F-025: old runtime finding versus current source

### Historical evidence

The older audit v1.30 records F-025 as runtime-confirmed for a MapContainer TAKE scenario. The failure sequence was:

1. Identity transfer from the container source slot to Hero succeeds.
2. The physical source item has not yet been removed.
3. A diagnostic snapshot obtains the container through `Lootable.h()`.
4. That getter performs owner binding and invokes `ContainerIdentitySeed.seed()`.
5. A second identity record can be created for the still-occupied source slot.
6. Physical source removal then leaves the newly created record on an empty slot.

The same historical document says the analogous WorldContainer path had not been separately runtime-tested.

### Current-source mitigation

The current source adds `ContainerSeedRegistry` and a one-time seed guard for `WORLD_CONTAINER` and `MAP_CONTAINER` objects. `ContainerIdentitySeed.seed()` returns immediately when the same `Items` object has already completed its seed pass. `ContainerOwnerBindingBridge` invokes the seed helper from the MapContainer and WorldContainer binding paths.

This is a static mitigation for the historical repeated-seed window: once the initial seed has occurred, subsequent diagnostic getter calls on that same `Items` object should not create another source-slot record.

**Status:** historical F-025 remains runtime-confirmed on its older tested source; the current mitigation is statically present but has not been separately runtime-verified. Do not mark fully closed until a current-build MapContainer TAKE regression test confirms that no source record remains after physical removal. WorldContainer remains a separate untested variant.

### Separate late-addition concern

The one-time cache does not automatically observe later mutations to an already-seeded `Items` object. That is a static lifecycle concern, not a demonstrated loss of InstanceId. No current runtime test has established that a supported gameplay operation adds an eligible item after the initial seed and leaves it without an InstanceId.

Do not broaden this into a quest/loot-system audit. Do not modify `Items` mutation methods or invalidate the cache without a concrete reproduction showing an eligible item is missed.

## Persistence/rebind: next focused audit

Current Smali inspection found:

- `Serializer` calls `ItemManagerPersistence.restore(itemManagerData)` after normal game state loading.
- `ItemManagerPersistence.restore()` clears the container seed cache before processing data.
- For valid version-1 data, it clears `ItemStatusManager.owners` and imports records for owner objects resolved by `ItemOwnerRegistry.getOwner(ownerType, ownerId)`.
- For null or unknown-version data, it logs the condition and returns through the common post-snapshot path without clearing `ItemStatusManager.owners`.
- `HeroItemManagerBridge.syncCurrentHero(GameData)` exists, but current-source callsite search found no invocation of this method. The normal `GameData` constructor calls `HeroItemManagerBridge.sync(...)`; that is not the same as a post-restore sync after deserialization.

These are static observations. They do not by themselves prove a user-visible loss or duplication. Next inspect owner-registry lifecycle and the exact load/new-game flows to determine whether stale owners can survive a null/unknown restore and whether the Hero backpack/equipment objects are rebound before the first identity-sensitive operation.

Do not apply the old F005/F012/F019 LoadLifecycle candidate ZIP as-is. Its insertions are absent from current source and its Green Card assumptions predate the equipment-only eligibility decision.

## Release-focused rules

1. Keep confirmed working scenarios closed unless changed code or a regression gives a reason to reopen them.
2. Prioritize demonstrated identity loss, duplication, stale records, or transfer failures over hypothetical edge cases.
3. Keep physical stackability separate from InstanceId eligibility.
4. Do not change quest generation, loot-table conditions, or unrelated game logic.
5. Before any patch, reproduce or establish a concrete current-source call path and verify exact signatures.
6. Use narrow hooks/helper classes where possible; use Python for Smali analysis and editing.
7. Patch ZIPs contain only changed/new files. No full project archive.
8. Record static findings, build results, and runtime confirmation separately.
9. Update this checkpoint, the finding crosswalk, project status and cold-start handoff whenever evidence changes.
10. Never claim APK build or runtime validation unless actually performed.

## Next action

Continue the persistence/rebind audit: inspect `ItemOwnerRegistry`, save-load and new-game call paths, then classify F-005 and F-012 against the current source. No code changes until the lifecycle is understood and a concrete defect is established.
