# F-008 — Ground Loot capacity guard callsite audit (2026-11-19)

## Baseline and method

- Current Smali: `smali.zip`
- SHA-256: `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`
- Python archive-wide exact-reference scan; direct inspection of the guard and relevant drop producers.
- No source edits, APK build or runtime test.

## Guard implementation

`mod/GroundLootCapacityGuard.smali` defines only `canDropAtPlayer()Z`. It:

- obtains the current player and active Ground Loot list;
- ignores null/destroyed Loot objects;
- checks loot coordinates using the same offset/radius comment as the vanilla `Le.a.c.b.a(II)` lookup (absolute coordinate difference less than 36 after a 32-unit offset);
- counts non-empty slots across nearby Loot inventories;
- returns false once the count reaches 20; otherwise returns true.

## Callsite census

An exact archive-wide reference scan finds no invocation of `GroundLootCapacityGuard` and no reference to its method descriptor outside its own class. The helper is therefore present but currently unused.

Relevant loot creation/drop routes found:

- `GameLevel.a(III)V` creates a Loot object and registers it in GameLevelData. Current direct callsites include the obfuscated UI class `e/a/d/e/h.smali`, `CharacterSheet.smali`, `GrimoireCompanionGearV5.smali`, `GrimoireGearV5.smali`, and two fallback branches in `LostInventoryIdentityBridge.smali`.
- `GameLevel.a(IILjava/util/ArrayList;I)V` creates a Loot from an item list; the current direct callsite is `NPC.smali`.
- `GrimoireStackDropHelper.createGroundStack(II)Z` is called from both Hero and Companion Grimoire classes and creates/registers a new Loot directly.
- `LostInventoryIdentityBridge.recoverOverflow()` can either delegate to `GameLevel.a(III)V` or create an exact Loot object itself before transferring identity.

This confirms that the unused guard is not automatically applied to the visible Hero/Companion Grimoire stack-drop helper or the generic GameLevel drop entry points.

## Status

- **CONFIRMED / STATIC:** F-008 remains open. The guard exists, but there are zero callsites in the current archive.
- **UNRESOLVED DESIGN:** the intended policy boundary is not established. The guard may have been intended only for player-originated drops, not NPC loot, quest rewards, death loot or all Ground Loot creation.
- **NOT RUNTIME-VERIFIED:** no current-build test was performed.

## Implementation caution

Do not insert the guard indiscriminately into every Loot constructor or GameLevelData registration path. That would potentially suppress NPC/death loot and other game-generated drops. First define whether the limit applies to player-originated drops only, and whether the count means occupied slots, Loot objects or item quantity. Then hook the narrowest player-drop entry points and preserve the vanilla overflow behavior.

No patch is prepared.
