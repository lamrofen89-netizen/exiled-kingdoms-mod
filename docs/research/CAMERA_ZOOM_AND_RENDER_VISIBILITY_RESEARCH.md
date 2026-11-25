

## Bestiary faction parsing and NPC faction assignment traced in current Smali (2026-11-25)

Current archive inspected: `/mnt/data/smali.zip`.

### Confirmed data pipeline

- `Rules.Load()` loads `data/rules/bestiary.txt` in subtask 8/12 (around Smali lines 1628–1634).
- Bestiary parser stores column 15 (zero-based index 15 in split row, the faction text column) directly in `Spawn.faction` (`Rules.smali`, around 2061–2067).
- It also stores sprite name, `size`, and sets `extraSize` when the sprite name contains `_large`.
- `NPC(Spawn)` passes `Spawn.faction` through `WorldFactions.c(String)->[I` to the Character/GameObject constructor.
- NPC refresh/update path also recalculates world faction IDs from its spawn definition and writes them to GameObject.
- `WorldFactions.c(String)` resolves faction strings to one or two integer faction codes. It supports special substitutions `#civilian#` and `#guard#`, and comma-separated two-faction definitions.
- The resolver searches the runtime `WorldFactions.factionList` by faction ID and returns the corresponding code. Unknown faction IDs log a caution and fall back to integer 105.
- The legacy helper enum `GameEntities.Helpers.Factions.Faction` only has ENEMY, NEUTRAL, PLAYER, ENEMYGUARD. It is not the full Bestiary faction vocabulary and should not be used as a universal Bestiary classification.

### Implication for render-only distant NPC filtering

A Bestiary faction label is not a static enum/category guaranteed to map to “monster”. It is resolved against runtime world faction definitions, whose relationships may be dynamic. The existing hostile predicate is therefore meaningful only in relation to current world faction relationships and player faction; it is not a reliable permanent “monster-only” type tag.

For a safe render-only far list, the likely source remains dynamic NPC candidates, but filtering should be based on validated spawn metadata/categories and/or a carefully defined runtime predicate. Avoid changing shared `visibleToPlayer` or native gameplay visibility state. Faction-based selection must account for neutral NPCs, friendly/player factions, scripted changes, two-faction assignments, and special civilian/guard tokens.

No code changes or runtime tests performed.
