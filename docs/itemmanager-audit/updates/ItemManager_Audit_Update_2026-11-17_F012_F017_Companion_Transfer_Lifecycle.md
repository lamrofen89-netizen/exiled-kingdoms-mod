# ItemManager lifecycle and transfer follow-up — 2026-11-17

## Baseline and scope

- Current source: supplied `smali.zip`
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`
- Archive integrity: ZIP CRC passed; 4,719 Smali files.
- Scope: re-check F-012 and active Companion Exchange transfer paths F-014/F-015; confirm F-016 reverse-pass behavior and F-017 load ordering.
- No APK build or new runtime test was performed. Findings below are static-source conclusions for this exact archive.

## F-012 — Hero owner binding after ordinary load

### Confirmed source facts

1. `Serializer.LoadGame()` replaces the active `GameData` singleton with the deserialized `SaveGameData.gamedata` object before the normal load lifecycle continues.
2. The normal load path calls `ItemManagerPersistence.restore(itemManagerData)` after the game and level state are loaded.
3. `HeroItemManagerBridge.syncCurrentHero(GameData)` exists but has zero callsites in the current archive.
4. `Player.y0()` binds the hero backpack and equipment inventory, but its current callsites are new-game/reset/scripted-action paths, not the ordinary Serializer load path.
5. `GrimoireGearV5.refresh()` binds the hero backpack and calls `HeroItemManagerBridge.sync()`. This is a lazy UI binding path, not a guaranteed post-load hook.
6. Active Companion Exchange opens the vanilla `CharacterWindow` using `NPCBagLootable`. That adapter binds the companion bag only; it does not bind the current Hero backpack.

### Revised assessment

F-012 is no longer only an abstract missing-hook concern. The absent Hero binding after load is exercised by active Companion Exchange transfer paths described under F-014 and F-015. Do not claim a universal loss on every load: ordinary Hero Grimoire refresh can later bind the new object to the restored canonical owner token. The defect is path-dependent and occurs when Companion Exchange is used before that lazy Hero binding.

## F-014 — Companion single TAKE into Hero backpack

### Active path

- `GrimoireV5$ExchangeOpener.run()` constructs `NPCBagLootable` and opens `CharacterWindow`.
- `NPCBagLootable.<init>()` binds and seeds the real companion bag as `COMPANION:<spawn_id>`.
- `CharacterWindow` calls `CompanionBagTransferBridge.begin()` before adding the item to the Hero backpack.
- `Items.smali` calls `CompanionBagTransferBridge.onBackpackNewSlot()` after a new slot is physically populated.
- `CompanionBagTransferBridge.finish()` calls `transferSlotIfMatches()` after physical removal from the companion bag.

### Confirmed gap

`CompanionBagTransferBridge.onBackpackNewSlot()` clears the destination slot record but does not bind the destination Hero backpack to `HERO:PLAYER`. If Hero Grimoire has not been opened since load, `resolveOwner(heroBackpack)` returns the raw `Items` object. The transfer therefore places the record under that raw object rather than the canonical `OwnerToken`.

`ItemManagerPersistence.capture()` serializes only entries whose owner key is an `ItemOwnerRegistry$OwnerToken`. A record left under the raw Hero `Items` object is omitted from the save snapshot. After save/load, the physical Hero item can be synchronized with a newly created InstanceId, replacing the previous identity.

### Disposition and test

- Static path: confirmed.
- Runtime outcome: not yet tested on the current build.
- Natural test: load a save with a tracked non-stackable equipment item in the companion bag; do not open Hero Grimoire; use Companion Exchange to TAKE it into the Hero backpack; save immediately; reload; then open Hero Grimoire and compare InstanceId.
- Expected diagnostic evidence: transfer succeeds at the physical/record-transfer layer, but the item record is not included under canonical `HERO:PLAYER` in `PERSIST_CAPTURE_INCLUDE`; after reload, Hero sync reports/creates a new record.
- Do not repeat the already-tested Ground Loot roundtrip; this is a distinct Companion TAKE → Hero Backpack → Save/Load route.

## F-015 — Hero to Companion STORE

### Active path

The same active `GrimoireV5$ExchangeOpener → NPCBagLootable → CharacterWindow` route handles STORE from Hero backpack to companion bag.

### Confirmed gap

1. `HeroToCompanionTransferBridge.begin()` requires both source and destination to resolve to `OwnerToken` objects, with owner types `HERO` and `COMPANION`.
2. `NPCBagLootable.<init>()` binds only the companion bag. It does not bind `GameData.backpack`.
3. After ordinary load, the current Hero backpack is a deserialized object and has no guaranteed mapping to the canonical Hero token until a later Hero binding path runs.
4. `ContainerItemIdentityTransfer` explicitly accepts only `MapContainer` and `WorldContainer`; it does not cover `NPCBagLootable`.
5. In `CharacterWindow`, when no container identity transfer is pending, `ContainerItemIdentityTransfer.finish()` returns true. The physical source removal then proceeds, while inactive `HeroToCompanionTransferBridge.finish()` does nothing.

Thus, after load and before Hero Grimoire binding, a normal STORE can remove the physical item from the Hero backpack without moving its existing record. The record remains under canonical `HERO:PLAYER` at a now-empty source slot; the companion destination item later receives a new record when synchronized.

### Disposition and test

- Static path: confirmed and reachable through the active Companion Exchange opener.
- Runtime outcome: not yet tested on the current build.
- Natural test: load a save with a tracked equipment item in Hero backpack; do not open Hero Grimoire; open Companion Exchange; STORE that item to the companion; save and inspect the source owner record.
- Expected evidence: `HTC_BEGIN_ACCEPTED` is absent; physical item is removed; the prior Hero record remains under the canonical Hero owner at the empty source slot and is eligible for `PERSIST_CAPTURE_INCLUDE`.
- This also provides a natural orphan-record source for F-016.

## F-016 — missing reverse reconciliation pass

### Current-source confirmation

- `ItemManagerPhysicalAudit.auditBag()` and `auditEquipment()` iterate physical slots and skip empty slots.
- `auditSlot()` checks the record corresponding to an occupied physical slot. It does not enumerate all owner-map records.
- `ItemManagerPersistence.capture()` enumerates canonical owner maps and serializes records without verifying the corresponding physical slot/itemId.
- `ItemManagerPersistence.restore()` reconstructs records from the snapshot without checking the loaded physical inventory.
- `ItemStatusManager.moveSlot()` returns without action when the source record is missing.
- `ItemStatusManager.swapSlots()` can relocate an existing record without validating that it corresponds to a live physical item.

### Disposition

F-016 remains STATIC_CONFIRMED. There is no general reverse pass that detects and removes records attached to physically empty slots. F-015 now supplies a concrete active path that can leave such a canonical orphan. Because capture/restore do not perform physical reconciliation, that orphan can persist across save/load. A later same-itemId insertion into the same slot can reuse the stale record because `getRecord()` returns an existing record when itemId matches.

This does not justify a broad cleanup patch without a policy for owner lifecycle and legitimate transient slot states. It does establish that the reverse-pass gap is real and relevant to an active flow.

## F-017 — Ground Loot seeding before persistence restore

### Confirmed ordering

1. `Serializer.LoadGame()` deserializes and installs the saved GameData.
2. `GameLevelData.a(GameLevelData)` installs the loaded level and calls `GroundLootBridge.bindLevel()`.
3. `GroundLootBridge.bindLevel()` binds each loaded Ground Loot owner and calls `GroundLootIdentitySeed.onLootBound()`.
4. Only later does `Serializer.LoadGame()` call `ItemManagerPersistence.restore()`.
5. For valid version-1 data, restore clears `ItemStatusManager.owners` and rebuilds it from the saved snapshot.
6. There is no post-restore `GroundLootIdentitySeed` or `GroundLootBridge.bindLevel` call in the current Serializer path.

### Disposition

F-017 remains CONDITIONAL. Any Ground Loot records created by the pre-restore seed but absent from the valid persistence snapshot are erased by restore and are not recreated in this load path. If the snapshot contains all corresponding records, no loss occurs. The exact natural source of a missing Ground Loot record in an otherwise valid current-version snapshot is not yet demonstrated. Do not mark this as a universal Ground Loot identity loss.

## Consolidated remediation candidate (not applied)

The smallest common correction for F-012/F-014/F-015 is to bind/synchronize the current Hero objects after the normal GameData load and after ItemManager persistence restore, using the existing `HeroItemManagerBridge.syncCurrentHero(GameData)` helper. This would make the Hero backpack and equipment resolve to the restored canonical token before Companion Exchange operations can run.

F-017 needs a separate post-restore pass over the loaded level's Ground Loot, using the existing `GroundLootBridge.bindLevel(GameLevelData)` path or an equivalent verified helper. These are candidates only; no Smali patch was made in this audit update.

## Verification boundary

- Exact source archive checked: SHA-256 above.
- Static callsites and method bodies inspected with Python.
- No APK was built.
- No runtime test was performed in this follow-up.
