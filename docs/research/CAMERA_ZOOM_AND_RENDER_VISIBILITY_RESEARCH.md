

## Follow-up audit: monsters are rendered through the dynamic NPC category (2026-11-25)

Direct current-Smali trace:
- `MonsterSpawn` constructs a `net/fdgames/GameEntities/Final/NPC` instance from a `Rules.Spawn`.
- It assigns spawn/map coordinates and ID, then calls `GameLevelData.a(NPC)` to add the spawned entity to the dynamic NPC collection.
- `GameLevelData.y()` includes that `npcs` collection in the combined map-sprite candidate list consumed by the renderer.
- Therefore spawned monsters use the same renderer candidate category as dynamic NPCs, rather than a separate `Monster` render-list category.

### Potential category-aware far rendering

A renderer-only expanded list derived from dynamic NPCs is technically a narrower candidate than widening the full combined list: it could extend visibility for spawned monsters and dynamic NPCs while not automatically extending the radius for loot, mapItems, plants, traps, staticNPCs, mapEffects and projectiles.

However:
- The dynamic NPC category includes more than monsters (ordinary NPCs, companions/summons, etc.).
- A monsters-only far list would require a verified hostility/type predicate; `NPC` class identity alone is insufficient.
- This is a research candidate, not a recommendation to patch yet. The exact hostile predicate and gameplay visibility side effects must be audited first.

### Verified current collector categories

| Category | Included in combined renderer candidates | Monster-specific? |
|---|---|---|
| Dynamic NPCs | Yes | Contains spawned monsters, but also other dynamic NPCs |
| StaticNPC | Yes | Separate static category |
| Loot | Yes | No |
| Map items | Yes | No |
| Map effects | Yes | No |
| Plants | Yes | No |
| Traps | Yes | No |
| Projectiles | Yes | No |
| Player | Appended | No |

- **2026-11-25 follow-up:** Traced MonsterSpawn -> NPC -> GameLevelData.npcs -> combined renderer candidate list; monsters are part of dynamic NPC rendering, not a separate collector category.
