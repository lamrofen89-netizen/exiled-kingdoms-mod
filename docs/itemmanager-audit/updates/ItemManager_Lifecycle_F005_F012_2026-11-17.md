# ItemManager lifecycle follow-up — 2026-11-17

## Baseline

- Current source: `smali.zip`
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`
- Scope: re-check of F-005 and F-012 against the current source. Static analysis only; no APK build or runtime test performed.

## F-005 — restore with absent/unknown ItemManager data

Verified in `ItemManagerPersistence.restore(Data)`:

1. `ContainerIdentitySeed.clearSeeded()` executes before the data/null/version checks.
2. For version 1, `ItemStatusManager.owners` is cleared and records are reconstructed.
3. For null data (`RESTORE_NULL`) or unknown version (`RESTORE_UNKNOWN_VERSION`), the method does not clear `ItemStatusManager.owners`.
4. `Serializer.LoadGame()` calls restore only after the ordinary game and level state have loaded.
5. New-game initialization separately calls `ItemStatusManager.resetForNewGame()` and `ItemOwnerRegistry.resetForNewGame()`.

Assessment: the stale-record condition is statically real for a null/unknown ItemManager snapshot. A harmful collision with a newly loaded legacy save is not yet runtime-proven. The likely risk is process/session-local: records from a previous loaded game can remain associated with stable owner keys and slot numbers. Do not label this a confirmed player-visible loss/corruption without a reproducer.

## F-012 — hero post-load binding/synchronization

Verified:

- `HeroItemManagerBridge.syncCurrentHero(GameData)` exists.
- There are zero callsites of `syncCurrentHero` in the current Smali archive.
- `HeroItemManagerBridge.sync(...)` has callsites in `GameData`, `Player`, and `GrimoireGearV5`.
- The `Player.y0()` callsites are in `GameData.d()` and `ScriptedAction`; the method binds the hero backpack/equipment and then resets/rebuilds inventory state. These are not demonstrated to be normal Serializer post-load hooks.
- `Serializer.LoadGame()` calls `ItemManagerPersistence.restore()` after loading, but does not explicitly call `syncCurrentHero()`.

Assessment: the explicit post-load sync hook is absent. However, absence of that particular call is not proof of lost InstanceIds: owner binding can also occur through other methods, and the exact first post-load inventory access path remains to be traced. F-012 stays open as an integration/provenance question, not a confirmed runtime defect.

## Important correction to prior notes

Earlier wording implied that the lack of `syncCurrentHero()` alone established a post-load hero identity loss. That conclusion was too strong. Current evidence establishes an absent explicit hook only. Runtime impact remains unverified.

## Release focus

- Do not patch yet.
- Next narrow check: trace the first normal hero backpack/equipment access after Serializer load, and determine whether `bindItems` / hero sync happens before any ItemStatusManager lookup or mutation.
- Separately, decide whether legacy saves without `itemManagerData` are expected to be loaded in a session that already contains live ItemManager records. If yes, add a targeted regression test for loading a legacy save after a current save without restarting the app.
- Keep quest/loot generation internals out of scope; only verify whether an item that is eligible for InstanceId receives and retains its record through existing ItemManager entry points.
