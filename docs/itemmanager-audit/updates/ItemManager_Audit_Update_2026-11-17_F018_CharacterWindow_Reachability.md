# ItemManager audit update — F-018 CharacterWindow Ground Loot reachability

## Baseline

- Current source: `smali.zip`
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`
- Static callsite census performed with Python across the complete Smali archive.
- No APK build or runtime test was performed.

## Finding

Historical F-018 proposed that CharacterWindow could deposit a tracked item into an existing Ground Loot object without the identity-transfer bridge.

## Current callsite census

The current archive contains one CharacterWindow instance creation:
- `e/a/d/y.smali` constructs `Le/a/d/e/h;` once and stores it in the HUD window field.

The external callsites of `CharacterWindow.a(int, Lootable, Character)` are:
1. `GrimoireV5$ExchangeOpener.run()`: passes a newly created `NPCBagLootable`, with mode 1. This is the active Companion Exchange path.
2. `e/a/d/e/l.touchDown()`: passes `null` as the Lootable and mode 0; it is not a Ground Loot/container opener.
3. The two-argument overload delegates internally to the three-argument overload with the current Player and the supplied Lootable; no additional external Lootable caller was found.

The active ExchangeOpener explicitly constructs `NPCBagLootable` from the current companion NPC. No current Smali callsite passes a Ground Loot object to CharacterWindow.

## Drop-button distinction

The CharacterWindow drop routine `t()` does not deposit an item into the current Lootable. In its mode-0 branch it calls `GameLevel.a(x,y,itemId)`, which constructs a new `Loot` object and adds it through `GameLevelData.a(Loot)`. That is a new Ground Loot creation path, not a deposit into an existing Ground Loot pile.

The active Companion Exchange route uses mode 1 and a companion bag. It does not establish the historical F-018 existing-Ground-Loot target.

## Disposition

**CLOSED — false positive / no current reachable CharacterWindow → existing Ground Loot path found.**

This closure is limited to the current Smali archive and its callsites. It does not close other Ground Loot transfer findings such as F-013, nor does it change the separate Ground Loot creation/drop identity flow.

No patch is warranted for F-018 on this baseline.
