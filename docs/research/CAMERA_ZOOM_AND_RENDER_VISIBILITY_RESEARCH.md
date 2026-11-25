

## Runtime hostility predicate and faction relationship dynamics (2026-11-25)

Further inspection of current Smali:

- `GameObject.i()Z` checks its `worldfactions` array against `WorldFaction.a` (player faction code, initialized as 100) through `WorldFactions.a([I,Integer)`.
- The array predicate checks both faction slots when present, so the hostile predicate is not restricted to the first assigned faction.
- `WorldFaction` contains a runtime `hostileFactions` set; faction relationships are data/runtime relationship state, not a fixed mapping from Bestiary label.
- The Bestiary spawn faction string can be changed/reapplied through NPC update paths; faction relationship values also have runtime reputation/relationship adjustment paths.

Therefore `GameObject.i()Z` is a current hostility-to-player predicate, not a permanent monster classification. It could be useful as one filter for render-only distant candidates if the design intentionally wants currently hostile NPCs, but it would omit neutral/temporarily non-hostile monsters and include any hostile NPC type. It must not be used as the sole classifier if the goal is “all monsters at distance.”

No code changes or runtime tests performed.


## Universal dynamic-NPC render candidate source (2026-11-25)

Inspection of the current `smali.zip` confirms that `GameLevelData.y()Ljava/util/ArrayList;` builds a unified `ArrayList<MapSprite>` containing multiple map-object categories, including dynamic NPCs, static NPCs, loot, plants, map items, map effects, traps, projectiles, and the player.

Important behavior:
- The getter performs cleanup of destroyed entries in several source collections while constructing/refreshing the list. It is not a pure read-only getter and should not be called redundantly from a render-only loop.
- `GameLevel.a()V` rebuilds the cached `GameLevel.d` list: clears its existing lists, copies dynamic NPCs into a separate NPC list, adds the player, then assigns the unified list returned by `GameLevelData.y()` to `GameLevel.d`.
- `GameLevel.d(I)MapSprite` uses the cached unified list for ID lookup, rebuilding it only when the cache is null/empty.
- The unified list is useful as a validated source of currently registered MapSprites, but it is not itself proof of native render visibility or a ready-to-use far-render list. A render-only candidate pass must still identify NPC instances, determine whether each is already native-rendered, and avoid changing shared gameplay visibility state.

Design implication for the camera goal:
- No faction, monster/human, hostility, or AI classification is required. The desired criterion is simply: existing dynamic NPC actor, within the expanded camera/render area, not already rendered by the native visibility path.
- The source-list retrieval should be cached/owned by an update hook or reuse an existing refreshed actor list rather than invoking the cleanup-capable getter every frame.
- Candidate drawing must preserve native depth ordering. `MapSprite.v()I` and `MapSprite.w()I` provide map-derived ordering/coordinate values, but their use in a safe supplemental render pass remains to be traced against the native bucket traversal.

Source: current archive `smali.zip`, inspected directly. Research only; no implementation or runtime tests performed.


## GameLevel cached sprite list refresh cadence (2026-11-25)

Current Smali confirms `GameLevel.a(F)V` calls `GameLevel.a()V` in its ordinary non-paused update path. That method clears and rebuilds `GameLevel.d` from `GameLevelData.y()`, and the list is therefore refreshed as part of the game-level update, not solely on map-load events.

`GameLevel.d` is public static `ArrayList<MapSprite>`. This makes it a potential existing source for a supplemental render candidate scan without adding a separate collection or repeatedly invoking the cleanup-capable `GameLevelData.y()` getter. It still contains mixed MapSprite types, so NPC filtering and native-render deduplication are required. The list is gameplay/update infrastructure, not a render-visibility result.

Research only; no code changes or runtime tests performed.
