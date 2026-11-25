

## Follow-up audit: actor collector composition and performance implications of a wider range (2026-11-25)

### Current active source: the near-visible renderer receives a combined candidate list

Verified current `GameLevelData.y()` builds a combined `MapSprite` list (`GameLevelData.b`) from these categories:
- mapItems
- mapEffects
- NPCs
- loots
- plants
- traps
- staticNPCs
- projectiles
- Player appended last

Destroyed entries are cleaned from category collections during this list-building method. The current renderer passes the combined `GameLevel.d` list to `ADTIsometricTiledMapRenderer.a(ArrayList)`, which performs the fixed player-relative visibility filter and bucket assignment.

### Hybrid source comparison

Hybrid's renderer also receives a combined map-sprite candidate list and applies its fixed 288/448 axis-aligned player-relative filter before building visible buckets. The previous Hybrid method audit found no separate far list or alternate actor pass.

### Cost model

The collector already scans the combined candidate list once on each visibility refresh (game-time interval 0.2). A larger candidate radius does not add a second scan or alter the spatial-bucket grid dimensions, but it increases:
- the number of accepted actors in the near list;
- bucket insertion count;
- number of sprites that can be drawn in camera-visible buckets;
- visibility flag reset/write work;
- potential draw calls, animation updates already performed by GameLevel, and downstream per-actor render work.

Because the combined list includes non-actor categories, a global radius increase would also admit loot, map objects/effects, plants, traps, static NPCs and projectiles. The source audit does not justify treating the combined list as "monsters only".

### Candidate design direction (not approved)

If later implementation is authorized, research suggests a **separate renderer-only candidate range or category-specific far-visible list** rather than changing gameplay visibility semantics or the entire shared list's global behavior. The category split must be verified at the source level and the runtime tests should measure draw cost on a crowded map. The existing 96×96/32-unit bucket grid may be sufficient for the map coordinate range, but its indexing/clamping and map dimensions need a separate stress check before relying on it for a wider range.

- **2026-11-25 follow-up:** Verified combined actor candidate categories and documented that wider radius primarily increases accepted sprites/bucket/render work, while the list scan already traverses the candidate collection.
