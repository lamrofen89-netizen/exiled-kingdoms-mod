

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


## Native actor bucket traversal and supplemental-pass placement (2026-11-25)

Current renderer `Le/a/c/a;->e()V` iterates tiled-map layers and performs actor-bucket drawing from inside the tile/layer traversal, not as one final actor pass. Its private `a(II)V` method:
1. draws per-cell lighting via `Le/a/c/c;->a(IILBatch)Z` when applicable;
2. retrieves actor sprites from renderer bucket array `o[[x][y]]`;
3. sets each sprite's shared `visibleToPlayer` to true;
4. calls `MapSprite.a(Batch)`.

The bucket population method `a(ArrayList<MapSprite>)V` builds a cached 96x96 grid of 32-unit cells. It selects candidates using strict axis checks against the player: Android range 288 units (desktop branch 448). For each admitted candidate it also adds to the near-list `n`, assigns bucket cell from `(x+8)/32` and `(y-24)/32` with clamping, and resets `visibleToPlayer=false`. The bucket cache is rebuilt at its existing update interval.

The renderer invokes its private bucket draw at two locations in `e()V` (around current source lines 1607 and 2181). The first site is confirmed to be within the `objects` layer condition; the second has different, not-yet-fully-mapped gating conditions. Therefore a simple extra draw at the end of `e()V` would not preserve native depth ordering, and injecting at both sites risks duplicate supplemental actors.

Architecture implications:
- Native rendering is tile/layer-integrated and depth-sensitive. The native bucket mechanism is the best ordering reference, but it also mutates `visibleToPlayer`, so it cannot be reused unchanged for a render-only far pass if the requirement is to preserve gameplay visibility state.
- A separate render-only bucket grid could mirror the native cell assignment/traversal and draw only supplemental candidates, but it must be coordinated with the native bucket traversal to avoid drawing candidates twice and must not update shared visibility flags.
- A final pass after all layers is simpler but currently not proven depth-correct. It could make actors appear in front of roofs/bridges/objects incorrectly. Do not select this placement without a visual/depth audit.
- The 96x96 grid and 32-unit cells are not a hard rendering-distance limit by themselves; the native actor admission range is the axis-distance check. However, expanding admission into existing native buckets would change shared visibility behavior and is not acceptable for the render-only design.

Research only; no implementation or runtime tests performed.


## Native admission range as a clean deduplication boundary (2026-11-25)

The current renderer's actor-bucket rebuild method `a(ArrayList<MapSprite>)V` was inspected directly:
- Android branch sets native admission range to `0x120` (288 world units); alternate Hybrid/desktop branch sets `0x1C0` (448).
- Admission is a strict axis-aligned square: `abs(actor.x-player.x) < range AND abs(actor.y-player.y) < range`.
- Actors admitted to this native square are added to near-list `n` and the native 96x96/32-unit buckets. Actors outside it are not added to the native buckets.
- Bucket cell uses `(actor.x+8)/32` and `(actor.y-24)/32`, then clamps each coordinate to 0..95.
- Native bucket rebuild resets `visibleToPlayer=false` for admitted actors.

Design consequence: the native admission square itself can serve as a geometric deduplication boundary for a future supplemental candidate scan. Supplemental candidates would be dynamic NPCs in the camera-expanded traversal area but outside the native admission square. This avoids needing to inspect or alter `visibleToPlayer` for duplicate detection. It does not solve depth placement by itself: the supplemental draw must still be integrated with the tile traversal at the correct actor-depth point, and must not be called twice at both native bucket draw sites.

The renderer uses the same 32-unit cell convention for actor bucket assignment and tile traversal coordinates (player/map tile coordinate conversion divides by 32). This supports a possible render-only grid keyed by map cell, but the exact supplemental draw hook/call cadence and layer semantics remain unresolved.

Research only; no implementation or runtime tests performed.


## Camera-derived tile traversal rectangle and loop ordering (2026-11-25)

Additional direct inspection of current renderer `Le/a/c/a;->e()V` around the traversal setup and nested loops:

- The renderer transforms camera/view rectangle corner points through its map-coordinate conversion helper, then converts the resulting coordinates to tile indices using the current tile scale.
- The derived tile bounds include a small safety expansion (approximately two tile indices on relevant edges) before clamping.
- Bounds are clamped against current map width/height, so traversal does not intentionally iterate tile indices outside the loaded map.
- Traversal uses nested loops: outer row index `v9` advances from the starting row bound toward the row end; inner column index `v12` advances from the starting column through the inclusive upper column bound. Each inner iteration processes tile/layer work for that coordinate.
- Zoom-dependent behavior is explicitly checked in traversal: when camera zoom is not exactly 1.0, the native player-relative tile-distance optimization is bypassed. Terrain traversal can therefore expand with zoom while actor admission remains fixed at its native square.

Implication: the tile loop offers repeated coordinate-level insertion opportunities, better than a final pass for depth ordering. However, the supplemental render-only grid must establish which of the two native bucket-draw sites corresponds to each layer/depth phase and must not draw the same supplemental cell twice. Loop order alone does not prove the correct actor insertion point.

Research only; no implementation or runtime tests performed.


## Mapping both native actor draw sites by layer flags (2026-11-25)

Direct Smali audit of `Le/a/c/a;->e()V` establishes the following more precise call-site behavior:

- The renderer derives per-layer flags from the layer name: `objects`, `scenery`, `bridge`, `roofs`, and `ground`. These flags alter traversal margins and branch behavior.
- The first native actor bucket call (`a(II)V`, around line 1607 in the current extracted file) is gated by the `objects` layer flag (`v16`), a tile/map condition (`v4`), and a separate exclusion flag (`v5`). It occurs before later tile-specific rendering work for that coordinate.
- The second native actor bucket call (around line 2181) is not a generic second pass. It is gated by a Boolean derived from the tile's map-data/texture state (`v8`), the same map/tile condition (`v4`), and exclusion flag `v5`. It occurs after the renderer's tile texture draw and door-related processing in that coordinate's branch.
- Both calls are inside the per-coordinate traversal. Their differing predicates and positions mean they are separate native depth opportunities, not redundant unconditional calls.
- `objects` changes the layer's traversal-margin profile and activates the first actor insertion point. Other layer types can reach the second insertion point depending on their tile/map-data conditions. The exact visual depth relationship of all layer combinations still requires a layer-by-layer control-flow table and/or in-game visual test; the call-site predicates alone do not prove that a supplemental pass belongs at either site.

Design conclusion: supplemental render-only actors cannot safely be injected indiscriminately at both native calls. A future design must explicitly select the matching depth phase for each supplemental actor/cell, and must avoid any `visibleToPlayer` write. The current evidence favors continued control-flow mapping rather than implementation.

Research only; no code changes or runtime tests performed.


## Tile-processing branch semantics around actor insertion points (2026-11-25)

Further control-flow tracing around the two calls:

- The per-coordinate tile data is obtained with `mapLayer.a(x,y)` and stored as renderer field `C`. The first actor insertion site is evaluated after the tile-coordinate setup and before the later tile-specific texture/door processing.
- The first call is selected by the layer-name flag `objects`, plus the tile/map eligibility Boolean `v4` and the overview/exclusion Boolean `v5` being false.
- The second call follows the tile's texture draw and door branch. Its Boolean `v8` is assembled from the current tile's saved/known tile-state array (`GameLevelData` map data) and renderer state; it is not simply a second unconditional actor call.
- The layer flags are not mutually exclusive because they are detected by substring matching. Layer-specific margin presets are assigned in sequence (`roofs`, `scenery`, `bridge`, `objects`), so if a name contains multiple recognized substrings, the later assignment can override earlier presets. The optional platform/config flag adds further margins.
- For `ground`, the renderer has a zoom check: when camera zoom differs from 1.0, the player-relative Manhattan tile-distance cutoff (`<12`) is bypassed. At native zoom, tiles beyond that threshold can be skipped. This confirms that zoom-out affects terrain traversal, but this optimization is separate from actor admission.

These observations narrow the actor-call map but do not yet establish a universally correct supplementary actor insertion point. Layer names and map-state predicates vary by tile and map; depth correctness remains a required visual validation.

Research only; no implementation or runtime tests performed.


## Native draw-site gating booleans v4/v5/v8 (2026-11-25)

Direct current-Smali trace resolves most of the gating around both native actor calls:

- `v5` is initialized from HUD mode `p()==1`. It is the overview/map mode exclusion flag for these actor insertion sites. When true, both actor draw sites are suppressed by `if-nez v5`.
- `v4` is the current tile's eligibility result. It is built from the renderer's zoom/ground-layer distance logic and tile/map-state check (`GameLevelData.m(x,y)`). In the `ground` layer at native zoom 1.0, player-relative Manhattan distance must be `<12`; at non-native zoom this distance cutoff is bypassed. The tile state check is still required for the renderer's eligible tile path.
- `v8` at the second site is a boxed Boolean initialized false. It becomes the tile texture/draw eligibility result for the branch; for object-layer door processing it can be replaced with door state (`Door.v()`), and the fallback path uses the tile texture region. Therefore the second actor call follows the texture/door rendering branch and is conditional on the resulting Boolean being true.
- First actor draw: `objects` layer flag (`v16`) AND `v4` AND not overview (`v5`). It occurs before object/tile-specific drawing.
- Second actor draw: `v8` AND `v4` AND not overview (`v5`). It occurs after tile texture/door processing.

This clarifies why neither insertion point is universally applicable: the first is object-layer-specific, the second is tied to tile texture/door branch state. The existing calls are native actor-bucket rendering, not evidence that a supplemental actor should be drawn at either point. Supplemental placement still requires a depth/layer rule and duplicate prevention.

Research only; no implementation or runtime tests performed.


## Follow-up: tile texture/door branch and native actor draw phase (2026-11-25)

The second actor insertion point was traced farther through current `e()V`:

- The tile's saved render-state byte is read from the renderer's tile-state grid. A positive state is treated as already marked; otherwise branch logic considers renderer state and overview exclusion.
- The renderer obtains the tile's texture region from the tile-data object. If a door is present on an `objects` layer, door state can supply/replace the texture region and the Boolean branch state. Otherwise it uses the tile texture region.
- The texture region is prepared and drawn through the Batch's vertex-array draw path. The second native actor call follows that draw and is gated by the resulting Boolean, tile eligibility `v4`, and overview exclusion `v5`.
- Secret-door handling has its own state/color path and may affect the tile texture/color setup before the second insertion point.

This reinforces that the second call is a post-tile-texture insertion phase, not a universal post-layer actor pass. Native bucket drawing is interleaved with individual tile processing and state/door branches.

Research only; no implementation or runtime tests performed.


## MapSprite depth metric and tile traversal relationship (2026-11-25)

Current Smali inspection of `MapSprite` and `Character` establishes a concrete depth/projection relationship:

- `MapSprite.v()` returns `x + y - (u()/2)`, where `u()` is the sprite's footprint/size-related integer. This is the actor's depth key, adjusted by half its footprint.
- `MapSprite.w()` returns `(y - x)/2`, a second isometric coordinate used by draw positioning.
- `Character.a(Batch)` uses these values for sprite placement: the `v()` result is adjusted by the Character-specific `A0()` vertical offset, and `w()` is used as the other draw coordinate. Thus actor rendering is based on projected actor coordinates and footprint, not just native bucket index.
- Renderer tile traversal uses two tile indices (current loop coordinates). It derives projected world coordinates using half-tile dimensions: one projected axis is the sum of the two indices multiplied by half tile width; the other is their difference multiplied by half tile height. This matches the isometric diagonal structure represented by the MapSprite coordinate helpers.
- Native actor buckets are assigned from actor world coordinates with their own fixed cell transform and offsets: `(x+8)/32` and `(y-24)/32`, clamped to 96×96. The bucket cell is therefore an admission/storage partition, not a direct depth key.

### Design implication

A supplemental render-only NPC grid cannot safely reproduce native visual order by sorting only on bucket coordinates or by drawing all supplemental NPCs after terrain. The evidence points to projected actor depth/footprint and the renderer's per-tile diagonal traversal being the relevant ordering relationship. A future solution should map each supplemental actor to a renderer traversal phase (or another proven equivalent depth phase), while preserving the native actor admission square as the deduplication boundary.

The exact ordering of every actor relative to roofs, bridge layers, scenery, and object tiles is still not fully established. This is a finding, not yet a complete depth algorithm.

Research only; no implementation or runtime tests performed.


## Supplemental actor depth mapping: verified coordinate helpers (2026-11-25, current archive)

Rechecked against the current `smali.zip` (2026-11-25) rather than relying on the earlier summary:

- `MapSprite.v()` is exactly `x + y - u()/2`.
- `MapSprite.w()` is exactly integer `(y - x)/2`.
- `Character.a(Batch)` consumes `v()` with the Character-specific `A0()` offset and `w()` for placement. The Character draw method also has state/color/shadow-related work, so invoking it from an additional pass is not equivalent to a pure sprite draw.
- Renderer `e()` computes view bounds by transforming camera rectangle corners through the renderer's matrix and dividing by tile-scaled values; it then applies layer-specific tile margins and iterates tile indices. This means a simplistic actor-to-tile mapping cannot be assumed from the visible screen projection alone.
- Native actor bucket assignment remains a separate fixed coordinate transform (`(x+8)/32`, `(y-24)/32`) and should not be reused as the supplemental actor's depth coordinate.

### Research correction/precision note

The prior note described tile traversal's isometric world conversion in simplified proportional terms. The current Smali shows the actual traversal bounds are obtained from camera-corner matrix transforms followed by division by the layer/tile scale, with per-layer margins. This confirms the broad diagonal relationship but does **not** yet provide a proven direct formula mapping an NPC's `v()/w()` to a precise native tile-loop insertion coordinate. That direct mapping remains open and must not be guessed.

Research only; no implementation or runtime tests performed.


## Renderer loop granularity and actor insertion coordinates (2026-11-25)

A further direct trace of current renderer `e()V` confirms the native actor calls are inside the per-tile nested traversal, not outside it:

- The renderer obtains tile data using `layer.a(v12, v9)`; `v12` advances by one in the inner loop, while the row variable `v9` is advanced by the outer traversal.
- The same `(v12, v9)` coordinates are passed to map/tile-state predicates and to native actor bucket draw `a(II)`.
- Tile eligibility and ground-specific checks can skip the current tile and continue the inner loop. Native actor draw is therefore attached to a concrete tile iteration and its branch conditions.
- The native bucket itself is not keyed by tile: its actors are pre-binned in the 32-unit world-coordinate grid. Each bucket may be reached from multiple tile-loop coordinates, so repeated draw/visibility side effects are possible in the native path depending on surrounding branch/state logic. This is another reason supplemental actors need explicit duplicate handling rather than blindly mirroring both call sites.

### Remaining unknown

The current source trace does not yet establish a mathematically exact mapping from an NPC's depth helper values to the renderer's `(v12,v9)` loop order, including actor footprint and layer overlap. The native traversal's camera-derived bounds are known, but depth phase equivalence is still unproven.

Research only; no implementation or runtime tests performed.


## Search for reusable actor ordering/sorting (2026-11-25)

A repository-wide scan of the current Smali archive for Java sorting/comparator patterns and MapSprite depth-helper call sites found no actor-list sort using MapSprite.v()/w(), and no identified global actor comparator/order pass.

Verified call-site observations:
- MapSprite.v() and MapSprite.w() are used in the renderer class e/a/a/a.smali in a section that calculates projected positions for a sprite-related UI/overlay operation, not an identified actor collection sort.
- The other direct helper call sites are in individual entity classes (including Character and StaticNPC) for their own draw/placement logic.
- The scan found unrelated sorting/comparator implementations (UI, asset packing, pathfinding, etc.), but no proven reusable actor-depth sorter.

### Conclusion / next direction

At this point there is no evidence of a pre-existing global NPC visual-sort utility that a supplemental far-NPC pass can simply reuse. Native visual ordering remains integrated into the renderer's tile/layer traversal. Continue investigating whether a render-only supplemental actor can be inserted into an existing traversal phase with minimal duplication, or whether the native actor draw path can be extended without changing shared gameplay visibility state.

This is an archive-wide search finding, not proof that no ordering logic exists in every possible form. No implementation or runtime testing performed.


## Confirm all MapSprite batch-draw call sites (2026-11-25)

A current-archive scan for calls to MapSprite.a(Batch) found a single call site: renderer class e/a/c/a.smali, inside the native bucket draw method.

At that call site, the renderer retrieves one actor from its bucket array, obtains the active Batch from the tiled renderer, and invokes MapSprite.a(Batch). The surrounding native path also writes the actor's visibleToPlayer state before drawing.

### Implication

There is no second established actor batch-draw pipeline to reuse for supplemental NPC rendering. The native bucket method is the only verified central draw call site, but extending it naively would still inherit native bucket admission, tile traversal timing, and visibleToPlayer side effects. A supplemental path therefore needs either a separately controlled render-only candidate collection and a proven insertion point/order, or a carefully isolated extension to the native draw flow that does not widen gameplay visibility state.

No implementation or runtime testing performed.


## Native actor bucket draw and rebuild audit (2026-11-25, current archive)

### Rebuild method `a(ArrayList<MapSprite>)`
- Rebuild is time-gated by GameLevel time and a renderer field, with cadence constant `H` (previously traced to approximately 0.2 game time).
- The supplied sprite list is scanned. Each actor is admitted when both absolute coordinate differences from Player are strictly less than the selected range.
- Android range is `0x120` (288); alternate platform range is `0x1c0` (448).
- Admitted actors are copied into a near/admitted list and assigned to a 96×96 array of ArrayLists using `(x+8)/32` and `(y-24)/32`, clamped to 0..95.
- The bucket arrays are cleared and repopulated during rebuild. Each admitted actor's `visibleToPlayer` is explicitly reset to false.
- This rebuild method does not sort actors inside each bucket; insertion order follows the source list order.

### Draw method `a(II)`
- Before drawing the actor bucket, the method may draw a map-effect bucket using the same `(p1,p2)` coordinates.
- It then iterates the selected actor bucket in ArrayList insertion order.
- For each non-null actor, it writes `visibleToPlayer=true` and immediately invokes `MapSprite.a(Batch)`.
- There is no local per-actor duplicate guard, depth sort, or visibility-state preservation in this method.

### Important implications
1. Native bucket contents preserve source-list order, not a proven depth order.
2. The draw method itself is not render-only: it mutates the shared gameplay `visibleToPlayer` field.
3. The bucket method has no protection against being invoked more than once for the same actor/bucket during a renderer frame; duplicate handling depends on the wider tile traversal/call-site conditions.
4. The 96×96 bucket grid is a storage/admission structure, not a depth-sorted rendering structure.
5. A supplemental far-NPC mechanism cannot safely reuse this method as-is without avoiding the visibility mutation, duplicate draws, and ordering limitations.

Research only; no code changes or runtime tests performed.


## Source-list ordering feeding native buckets (2026-11-25)

Current archive method `GameLevelData.y()` constructs the combined MapSprite source list in fixed collection-group order: mapItems, mapEffects, dynamic NPCs, loots, plants, traps, staticNPCs, projectiles, then Player. Each group is copied in its own ArrayList's existing iteration order; no coordinate/depth sorting is performed in this method.

Before assembly, the method removes destroyed entries from several collections and resets/removes destroyed dynamic NPCs. Therefore, the native renderer's actor bucket insertion order is a consequence of collection grouping and collection insertion order, not visual depth sorting.

For the user's requested supplemental visibility feature, this supports a candidate collection specifically from the dynamic `npcs` list, rather than the combined MapSprite list. This remains a render-only candidate-source conclusion; it does not solve draw phase/depth insertion.


## Dynamic NPC position vs destination and render depth (2026-11-25)

Current Smali was rechecked for `MapActor`, `MapObject`, `MapSprite`, and `Character`:

- `MapActor.G()Coords` returns the actor's `destination` field, not its current rendered position.
- Actor movement updates the current `MapObject.x/y` coordinates incrementally from movement speed and delta time; destination coordinates are consulted to stop/clamp movement. The current coordinates therefore represent the moving actor position, while `destination` is path/movement target state.
- The renderer's native actor admission/bucket transform reads the actor's current `x/y`, not `G()` destination.
- `MapSprite.v()/w()` and `Character.a(Batch)` likewise use current actor coordinates for projection/drawing. A supplemental far-NPC candidate must therefore use current `x/y`, never the destination getter, or moving NPCs could be assigned to a future depth/cell and appear displaced or prematurely visible.
- Character footprint/size contributes to its projected draw/depth offset. This means even using current actor coordinates alone is insufficient to prove a tile-loop insertion point for every character footprint.

### Design implication

A render-only supplemental candidate collection should be based on current actor coordinates and actor footprint/depth values. Do not derive render position from `MapActor.G()`. Exact conversion from actor projection/depth to the renderer's `(v12,v9)` tile traversal insertion phase remains unproven; this audit does not authorize implementation.

Research only; no code changes or runtime tests performed.


## Layer traversal order and character footprint audit (2026-11-25)

Current renderer `Le/a/c/a;->e()V` directly iterates the runtime Tiled map layer collection in its existing order. It filters for visible layers and tile-layer instances, then derives behavior from each layer name using substring checks for `objects`, `scenery`, `bridge`, `roofs`, and `ground`. The Smali renderer does not hard-code a universal order for these named layers; actual order is supplied by the loaded map's layer collection. The archive contains no TMX map files to independently verify per-map layer ordering.

The renderer uses different margin profiles for recognized layer names, with later matching branches able to overwrite earlier values when a layer name contains multiple recognized substrings. The `objects` flag also activates the first native actor insertion site; other tile-state branches can reach the second insertion site. This reinforces that an NPC's correct depth phase is map-layer/tile-state dependent rather than a universal “before/after roofs” rule.

### Character footprint

Current `MapSprite.u()I` is abstract and is implemented by entity subclasses. The current `Character` implementation returns `0x8c` (140), while `StaticNPC` returns `0x20` (32). Character's `v()` depth helper subtracts half of that footprint from `x+y`, while other MapSprite types use their own footprint values. Dynamic NPCs use Character behavior, so their actor depth key includes a character-specific footprint adjustment. This is not a direct renderer tile-loop coordinate and must not be treated as an exact insertion formula without tracing the renderer's coordinate conversion and actor-specific draw offsets.

### Research conclusion

- The map layer sequence is runtime map data; there is no single fixed layer order established by the current Smali.
- Existing native actor drawing is interleaved with tile processing and layer-specific predicates.
- Character footprint is materially different from StaticNPC footprint and affects depth calculation.
- The current archive lacks TMX map examples, so per-map ordering and overlap cases remain open.
- A supplemental far-NPC pass cannot be assigned one universal layer phase from this evidence. Continue tracing coordinate/depth conversion and consider whether native actor rendering can be safely extended while isolating gameplay visibility state.

Research only; no code changes or runtime tests performed.


## Camera-corner conversion and traversal coordinate audit (2026-11-25)

Reinspection of current renderer `e()V` around traversal-bound setup:

- The renderer constructs the four camera/view rectangle corners from its culling rectangle, transforms each corner through private helper `a(Vector2)` (map/render coordinate conversion), then divides the converted coordinates by the current layer/tile scale.
- Integer traversal bounds are formed from those transformed corners and expanded with small fixed padding (including +2/-2 adjustments), then layer-specific margin presets are applied and bounds clamped to map width/height.
- The traversal loops use outer coordinate `v9` and inner coordinate `v12`; each coordinate is passed to tile lookup, map-state checks, and native actor bucket draw.
- The renderer does not compute traversal bounds from NPC depth keys. It computes a camera-derived rectangle and then traverses map coordinates. The actor draw calls are attached to eligible coordinates within this rectangle.

### Implication for a supplemental NPC insertion

This confirms the traversal is camera-bounds driven and offers per-coordinate hooks, but does not establish a direct mapping of actor `x/y`, `MapSprite.v()/w()`, or Character footprint to the exact `(v12,v9)` coordinate that should draw it. A direct formula would require fully resolving the private conversion helper, layer scaling, isometric coordinate convention, and Character draw offsets. The existing actor bucket transform remains distinct and cannot be substituted as a depth coordinate.

Research only; no code changes or runtime tests performed.


## Private coordinate conversion helper: matrix construction and inverse (2026-11-25)

Current renderer `Le/a/c/a;` was rechecked directly:

- Constructor initializes transform matrix `g` as identity, applies a scale whose factors are derived from square-root constants, then applies a -45-degree rotation.
- It copies `g` into matrix `h`, then calls the Matrix4 inverse operation on `h`.
- Private helper `a(com.badlogic.gdx.math.r)` takes the input vector's two coordinates, places them into reusable Vector3 `i` with z=0, transforms it by inverse matrix `h`, and returns the reusable Vector3.
- The traversal-bound setup transforms all four corners of the parent renderer's culling rectangle through this helper, then reads the converted coordinate components, divides by tile/layer scale, integer-converts, and adds the previously audited padding/margins.

### What this proves and what it does not

The helper is an inverse of the renderer's static isometric map transform, not a direct actor-depth-to-tile mapping. It converts culling-rectangle corner coordinates into renderer/map coordinate space. The renderer's traversal bounds are therefore derived by inverse-transforming the camera rectangle and applying scale/margins.

This provides a verified conversion path for camera bounds. It still does not establish a correct supplemental actor insertion formula: actor projection uses Character-specific offsets and footprint/depth helpers, while traversal bounds use the inverse matrix plus layer scale and margins. A direct actor-to-loop-coordinate mapping would need to trace those actor draw offsets and compare the exact projected actor location with the renderer's tile coordinate convention.

Research only; no code changes or runtime tests performed.


## Character draw projection offset: drawsize-dependent (2026-11-25)

Current `Character.smali` was inspected at its private `A0()I` helper and normal Batch draw paths:

- `A0()` starts from 140 world/projection units (`0x8c`) and computes `140 * (1 - drawsize) / 2`, integer-converted.
- Normal Character draw paths use `MapSprite.v() + A0()` as one draw coordinate and `MapSprite.w()` as the other. Some alternate/state branches use different coordinate arrangements, including offsets for flipped/alternate drawing.
- Dynamic `drawsize` therefore affects the actual rendered Character projection offset. It is not just a constant footprint correction.
- Character draw also includes additional state-dependent rendering behavior (shadow/floor/color and other branches) that a supplemental call must preserve if it invokes the existing draw method.

### Implication

A far-NPC insertion key cannot be based only on `MapSprite.v()`, current `x/y`, or a fixed Character footprint. At minimum, the normal projected coordinate includes `A0(drawsize)`; the renderer traversal uses the inverse static isometric matrix and per-layer scale/margins. These coordinate systems are not yet reconciled into a proven insertion-phase formula. Research only; no implementation or runtime tests performed.


## Shared visibility flag: read sites and save/restore risk (2026-11-25)

Current archive scan found additional visibleToPlayer reads outside native bucket drawing:

- Camera/render controller Le/a/a/a; reads the flag from the renderer's admitted actor list for a visibility-dependent operation.
- The same controller reads it for dynamic NPCs and static NPCs in separate paths.
- Renderer companion class Le/a/c/b; reads it while iterating dynamic actors.
- GameLevel.a(F)V resets the field to false for its cached sprite list during update processing before invoking each sprite's update method.
- Spawn/summon paths in MonsterSpawn and SkillActions assign the field as part of actor initialization/state setup.

### Temporary save/restore proposal assessment

A wrapper that saves the old Boolean, allows native bucket draw to set it true, then restores the old value is **not established as safe**:

1. Native bucket rebuild explicitly resets admitted actors to false; this is already part of renderer/update visibility lifecycle.
2. Native bucket draw writes true immediately before calling MapSprite.a(Batch). Other code reads this shared field for visibility-dependent behavior, so restoring can erase a legitimate render result, while not restoring can leak a supplemental render result into gameplay/UI checks.
3. The draw method has entity-specific side effects (Character shadows/floor/color/render state), so it is not merely a flag-setting sprite blit.
4. Timing matters: render and gameplay/update paths consume this field at different points. The current archive audit has not established a frame-order contract that would make temporary mutation plus restoration harmless.

### Safer narrow possibility, still unproven

The only verified central MapSprite Batch draw call is inside the native bucket draw method. A supplemental renderer hook could theoretically call the existing MapSprite.a(Batch) draw method directly for candidates while not writing visibleToPlayer. This avoids the specific shared-flag mutation, but it still inherits draw-side effects and does not solve correct depth phase, duplicate suppression, or candidate lifecycle. It is a research direction, not an implementation recommendation yet.

Research only; no code changes or runtime tests performed.


## Character Batch draw method side-effect audit (2026-11-25, current archive)

Inspected `Character.a(Batch)V` and its initial `MapActor.z()` call directly.

### What the method does
- Calls `MapActor.z()`, which clears and rebuilds the shared `GameAssets.a` animation-frame collection from the actor's animation-set names and the animation loader's available sets.
- Applies a special floor/outline-like texture draw in the game-level/actor-state branch before the main animation loop.
- Reads global alpha from `GameAssets.b`; when not 1.0, sets Batch color using the renderer's global color channels and alpha.
- Iterates the shared `GameAssets.a` texture-region collection and draws each region using actor projection (`MapSprite.v()` + Character `A0()` and `MapSprite.w()`), actor size, and facing-dependent alternate coordinates.
- Applies special color for `t0()` actor state and resets Batch color in conditional branches to the renderer's global color.

### Direct-call risk assessment

- The method does not directly read or write `visibleToPlayer` in the inspected body. This supports the narrow possibility of invoking it from a render-only path without changing that shared flag.
- It is **not a pure draw function**: it rebuilds a shared global animation-frame collection (`GameAssets.a`) via `MapActor.z()`, changes Batch color, and can draw a special state-dependent extra texture before the normal animation frames.
- The shared animation collection makes concurrent/reentrant draw calls unsafe in principle. The ordinary renderer appears sequential, but no runtime test was performed.
- The Batch color is restored only through the method's existing conditional logic. A supplemental caller must not assume the method always leaves the Batch in an arbitrary caller-provided color state.
- The draw method uses the actor's own animation-set/state and coordinates, so it is preferable to recreating the sprite drawing logic; however, calling it at an extra phase could duplicate state-dependent floor/outline effects and still render at incorrect depth.

### Conclusion

There is no verified clean, side-effect-free Character sprite-draw primitive to extract or reuse. The existing `Character.a(Batch)V` is a possible render-only entry point because it does not touch `visibleToPlayer`, but it must be treated as a full actor render operation with shared animation-cache and Batch-state side effects. The next research step is to trace the renderer's Batch color/state lifecycle and identify whether native draw can be split into (1) animation-frame preparation and (2) actual actor draw without introducing duplicate global-cache work; do not implement yet.

Research only; no code changes or runtime tests performed.


## Renderer Batch color lifecycle and Character draw restoration audit (2026-11-25, current archive)

Direct inspection of current renderer `Le/a/c/a;->e()V` and `Character.a(Batch)V` clarifies the Batch color contract:

- At the beginning of each visible tile-layer render, the renderer obtains the active Batch and copies its current RGBA values into the renderer's shared Color object `I`. Static `Le/a/c/a;->f()Color` returns this captured layer-start color.
- The renderer itself does not call Batch.setColor in `e()V`. Tile/entity tint and alpha are primarily supplied through packed vertex-color values prepared for the renderer's texture draw paths. The layer ends through the tiled-renderer superclass end method.
- Character drawing may call Batch.setColor for a special floor/outline-like draw, global alpha (GameAssets.b != 1), or special actor state `t0()`. Its reset calls use renderer `f()`, i.e. the captured layer-start color, rather than saving and restoring whatever arbitrary Batch color the caller had immediately before this actor.
- If the actor has neither the alpha override nor the special-color state, Character's ordinary animation loop does not set Batch color. Thus a supplemental call cannot assume it will normalize Batch color on entry or restore an arbitrary incoming color on exit.
- The reset behavior is conditional: the method resets at the end when alpha override was active or special state `t0()` was active; otherwise it may leave the incoming Batch color untouched. The special floor draw path resets to the renderer baseline after its extra texture operation.

### Integration implications

1. A supplemental actor call made within an active tile layer would inherit the Batch state at that exact point. The renderer's captured color is a layer baseline, not a universal save/restore stack.
2. Wrapping the call with a manual color save/set/restore could isolate Batch color, but this has not been validated against the special floor/outline branch, animation state, or tile tint/alpha semantics. No such wrapper is approved yet.
3. Reusing Character's full draw method remains possible in principle, but its shared animation-frame rebuild, conditional Batch color changes, and extra state-dependent texture draw mean it is not a clean sprite-only operation.
4. The renderer's end-of-layer Batch lifecycle is not a safe substitute for per-actor state isolation. Research should next inspect the shared animation-frame preparation path and determine whether it can be split from the actor's actual draw operation without changing behavior.

Research only; no code changes or runtime tests performed.


## Batch color snapshot feasibility and animation-frame preparation split (2026-11-25)

### Color snapshot API verified in bundled LibGDX Smali

The current archive includes `com.badlogic.gdx.graphics.Color` with a copy constructor `Color(Color)` and mutating `set(Color)`. Batch exposes `getColor()` and `setColor(Color)`, both already referenced by Character drawing.

This establishes a technically available state-isolation primitive: a caller could copy the incoming Batch color, invoke a draw operation, and restore the copy. However, this is only an API-level possibility. It does not prove that arbitrary supplemental actor calls preserve the correct layer tint/alpha or state-dependent floor/outline behavior, nor does it solve depth ordering. The renderer's own shared layer baseline Color `I` is mutable and is not a per-actor state stack.

### Animation frame preparation is coupled to draw

Current `MapActor.z()Array<TextureRegion>`:
- clears the global `GameAssets.a` animation-frame collection;
- iterates the actor's animation-set names;
- searches the global `AnimationLoader.a` set collection by name;
- selects the Animation for the actor's current state and facing;
- obtains the key frame from actor frame-time `B()`;
- appends each selected TextureRegion to the shared global collection.

Character's Batch draw immediately consumes that shared `GameAssets.a` list. No per-actor immutable frame list or clean frame-preparation API was identified in this trace. Extracting frame selection into a per-actor collection would be a possible refactor, but it would require changing the existing Character/MapActor draw contract and validating ordering, animation timing, missing-set behavior, and every special draw branch. This is not a small isolated hook at the current evidence level.

### Updated assessment

- Batch color snapshot/restore is possible using verified LibGDX APIs, but remains untested and does not authorize a supplemental draw.
- The animation-frame collection is global and rebuilt for each Character draw; a clean render-only split is not currently present.
- The native Character draw method remains the least behavior-divergent sprite renderer, but it is a full stateful operation, not a pure blit.
- Depth insertion remains the blocking architectural uncertainty. No implementation should begin until a reliable supplemental actor-to-traversal phase mapping or a native-renderer extension strategy is demonstrated.

Research only; no code changes or runtime tests performed.


## Actor projection-to-traversal coordinate formula (2026-11-25, analytical derivation)

This audit resolves the renderer's inverse matrix mathematically from the current Smali matrix operations, but the final actor-to-loop insertion phase remains **candidate, not runtime-verified**.

### Matrix operation verification

Current renderer constructor:
- initializes Matrix4 identity;
- applies scale X = sqrt(2)/2 and Y = sqrt(2)/4;
- applies rotation -45 degrees;
- copies the resulting matrix and inverts it for the private culling-corner conversion helper.

Bundled Matrix4 Smali confirms both scale and axis-rotation methods multiply the current matrix by the supplied transform. Under the LibGDX column-vector convention, the resulting forward transform is S*R(-45):
- forward projected X = 0.5*(mapX + mapY)
- forward projected Y = 0.25*(-mapX + mapY)

Its inverse is therefore:
- mapX = projectedX + 2*projectedY
- mapY = projectedX - 2*projectedY

The private renderer helper applies this inverse to the input vector, then the traversal setup divides the transformed components by the current layer scale and converts to integer bounds with padding/margins.

### Candidate actor-to-traversal coordinate

Character's normal draw anchor is:
- projectedX = MapSprite.v() + Character.A0(drawsize)
- projectedY = MapSprite.w()

Using the verified inverse matrix, a candidate traversal coordinate before layer scale is:
- loop-coordinate component 1 = projectedX + 2*projectedY
- loop-coordinate component 2 = projectedX - 2*projectedY

Substituting current MapSprite helpers and Character footprint:
- MapSprite.v() = x + y - 70 (Character u=140)
- MapSprite.w() = (y-x)/2 (integer arithmetic)
- A0(drawsize) = 70*(1-drawsize), integer converted

For the normal draw branch, this simplifies approximately to:
- component 1 = 2*y - 70 + A0(drawsize)
- component 2 = 2*x - 70 + A0(drawsize)

Then each component is divided by the renderer's current layer scale, consistent with camera-bound traversal conversion. Integer truncation in MapSprite.w(), A0(), and loop-bound conversion means the expression is not exact for every fractional/movement coordinate.

### What is now supported and what remains unproven

Supported by direct Smali and matrix derivation:
- the inverse is linear and has the above form;
- actor normal-draw anchor can be transformed into the same map coordinate basis used for camera-bound corners;
- the mapping is tied to Character's normal draw projection and drawsize offset;
- current actor x/y, not destination, feed these helpers.

Still unproven:
- which coordinate component maps to outer row vs inner column in the current renderer's loop for all layer scales;
- the correct integer rounding and insertion phase relative to tile rendering;
- footprint/animation/shadow/floor texture extents, alternate Character branches, and overlap with roofs/bridges/scenery;
- whether one actor should be drawn at a single traversal coordinate or multiple layer phases.

This is a significant coordinate-mapping advance, but it does not yet authorize code implementation. Next research should compare this candidate mapping with native bucket cell transform, loop variable usage, and actor draw projection offsets, then formulate a small visual test matrix for future implementation.

Research only; no code changes or runtime tests performed.


## Candidate coordinate components matched to renderer loop axes (2026-11-25)

Additional control-flow inspection of current `e()V` resolves the traversal loop axes:
- Outer loop variable `v9` begins at the transformed c-coordinate upper bound and decrements toward the lower bound.
- Inner loop variable `v12` begins at the transformed b-coordinate lower bound and increments through the upper bound.
- Tile lookup is `layer.a(v12,v9)`, so `v12` is the first map/tile coordinate (inner column) and `v9` is the second (outer row).
- The camera bounds are formed from the inverse-transformed culling corners: b-coordinate bounds use left/top and right/bottom corners; c-coordinate bounds use bottom/left and top/right corners, with padding and layer margins.

Combining this with the inverse matrix derivation gives a **candidate** actor traversal coordinate:
- inner coordinate (`v12`) = (projectedX + 2*projectedY) / layerScale
- outer coordinate (`v9`) = (projectedX - 2*projectedY) / layerScale

For normal Character projection, the simplified numerator forms are approximately `2*y - 70 + A0(drawsize)` for inner coordinate and `2*x - 70 + A0(drawsize)` for outer coordinate, subject to integer/truncation details.

This matches the loop-axis ordering mathematically, but still does not establish the correct draw phase. A per-actor insertion coordinate could be computed, yet the correct relationship to tile texture/door/roof/bridge branches, actor footprint extents, and duplicate calls remains to be validated. Research only; no implementation or runtime tests performed.


## Supplemental NPC insertion phase audit (2026-11-25)

Current renderer `Le/a/c/a;->e()V` confirms two native actor-bucket draw sites inside the tile traversal, but neither is universal:

- **Site 1** is gated by the layer-name `objects` flag, tile eligibility (`v4`), and overview exclusion (`v5`). It calls the renderer's native bucket draw `a(v12,v9)`. The call then has additional actor/outline-like tile-state work under the objects branch.
- **Site 2** is reached through the texture/door/secret-door state path. Its Boolean (`v8`) can be altered by door state and fallback texture handling; it is also gated by tile eligibility and overview exclusion. It calls the same native bucket draw `a(v12,v9)` only when that state Boolean is true.
- The tile traversal advances inner `v12` and outer `v9` in the already-established order. Both actor calls are associated with the current tile coordinates, not a separate global actor pass.

### Implication for supplemental render-only NPCs

There is no proven single tile branch that is guaranteed to run once per tile across all relevant map layers and simultaneously preserves native actor depth semantics. Injecting supplemental NPC drawing at Site 1 would miss layers without the `objects` substring; injecting at Site 2 would miss cells where the texture/door state branch is false. Injecting at both risks duplicate supplemental draws and state-dependent overdraw. A final pass after terrain would also break roof/bridge/foreground ordering.

The actor coordinate conversion now gives a candidate tile coordinate, but **matching a coordinate is not enough to establish the correct draw phase**. The actor's depth may span adjacent traversal cells due to footprint, drawsize, animation/floor/shadow effects, and alternate Character draw branches. The two native sites do not expose a universal, side-effect-free Character draw primitive.

**Conclusion:** no safe insertion point is approved yet. Continue research by tracing actual map layer configurations and the native bucket method's per-cell actor ordering/visibility behavior. No code changes, patch, or runtime test were performed.


## Native bucket admission, ordering, and cache lifecycle audit (2026-11-25)

### Bucket draw method `Le/a/c/a;->a(II)V`
- First calls the tile-effect/lighting helper for the cell (when its predicate is true), then returns early if actor bucket grid is null.
- Retrieves the `ArrayList` for the requested cell and iterates it from index 0 upward.
- For each non-null actor, sets `MapSprite.visibleToPlayer = true`, then calls `MapSprite.a(Batch)`.
- No sorting by x/y/depth is performed inside the bucket. Draw order is insertion order from the source list as it was bucketed.
- The method's visible flag write is a shared state side effect, so expanding native buckets to distant actors would also expand gameplay-visible state unless a separate render-only path or carefully verified save/restore mechanism is used.

### Bucket construction method `Le/a/c/a;->a(ArrayList)`
- Rebuild cadence is gated by GameLevel time against a stored time plus approximately 0.2 (the exact behavior is time-based, not every renderer invocation).
- Native admission is a strict axis-aligned square around Player current `x/y`: Android range 288; alternate platform range 448. Both absolute coordinate differences must be strictly less than range.
- Admitted actors are appended to the cached near-list in source order.
- Bucket indices are derived from actor current coordinates: `(x+8)/32` and `(y-24)/32`, then clamped to 0..95. The same actor is appended to that cell's list, preserving source-list order.
- On bucket rebuild, the admitted actors' shared `visibleToPlayer` values are set false before subsequent cell draws set them true for actors actually drawn.
- The source passed to this method is `GameLevel.d`, not a freshly constructed per-render list.

### Source-list/cache lifecycle
- Renderer caller `Le/a/a/a;` passes `GameLevel.d` to the bucket builder.
- `GameLevel.a()` rebuilds `GameLevel.d` from `GameLevelData.y()` and is called from ordinary update `GameLevel.a(F)` before actor update processing.
- `GameLevel.d` is a cached combined MapSprite list; it is not the renderer's near-visible list. Its source `GameLevelData.y()` has cleanup-capable combined-list behavior documented in the prior audit; avoid invoking it from a render hook merely to obtain candidates.
- Renderer bucket refresh then filters this cached list and performs the native grid placement.

### What this makes promising, and what remains unsafe

The native bucket mechanism is the strongest depth-preserving candidate: supplemental actors assigned to the same 32-unit bucket can be drawn during the existing tile traversal rather than in a final overlay pass. However, simply widening the admission square and feeding distant NPCs into native buckets is **not approved**: native bucket drawing writes `visibleToPlayer=true`, and bucket construction resets admitted actors' flags. This shared flag is gameplay state.

A future prototype would need a render-only supplemental admission list/bucket mechanism that does not alter `visibleToPlayer`, while preserving the same native cell traversal and insertion ordering. The current method is not depth-sorted within a cell, so supplemental insertion order must be deliberately defined and tested against native actor order. Reusing the native bucket draw method for supplemental actors also repeats Character.draw side effects; whether save/restore of visibility around this synchronous call is sufficient has not been proven.

Research only: no code edits, build, or runtime tests performed.


## Native bucket draw isolation and hook feasibility (2026-11-25)

### Exact private bucket draw behavior
Current renderer private method `Le/a/c/a;->a(II)V`:
1. Checks the cell's lighting/effect predicate and may draw that cell's lighting/effect helper first.
2. Returns if the native actor bucket grid `o` is null.
3. Gets the native list at `o[p1][p2]` and iterates forward.
4. For each non-null MapSprite, writes `visibleToPlayer=true` then invokes `MapSprite.a(Batch)`.

This confirms the native bucket method combines lighting work with native actor draw and shared visibility-state writes. A supplemental method should **not** simply be added to the native list or widen its admission logic.

### Hook idea: separate render-only bucket draw after native draw
A separate supplemental grid could be queried at the existing tile traversal coordinates, and draw its candidates with `MapSprite.a(Batch)` while leaving `visibleToPlayer` untouched. This avoids modifying native bucket admission/reset and avoids a final overlay pass. The helper should not call `GameLevelData.y()` or rebuild gameplay collections in the render loop; it should use a prepared cached dynamic-NPC source.

However, the renderer has two call sites for private `a(II)V`, each guarded by different layer/tile-state predicates. They are not proven mutually exclusive. Calling a supplemental draw immediately after both native calls can duplicate supplemental NPCs when both sites execute for the same traversal cell. A frame/cell dedup stamp or a single carefully selected call site would be required; choosing only Site 1 risks omission on layers without `objects`, while Site 2 is state-dependent. Layer-scale coordinate differences also remain to be proven against supplemental bucket indexing.

### Current patch readiness
The native actor draw operation itself is reusable as a synchronous call and does not require a new sprite renderer, but Character draw has shared animation-frame and Batch-color side effects already documented. Direct MapSprite draw also does not guarantee a clean state contract. Therefore the first patch can likely be kept small, but must include a render-only candidate cache, supplemental grid, duplicate prevention, and state isolation/diagnostic guards. No implementation or runtime tests performed.


## Supplemental candidate source audit: direct dynamic-NPC list (2026-11-25)

Current archive verifies a direct getter for the dynamic NPC collection: `GameLevelData.w()Ljava/util/ArrayList;` returns the `npcs` field, typed `ArrayList<NPC>`. This avoids using combined `GameLevelData.y()` during rendering. The latter is cleanup-capable: it removes destroyed entries across multiple entity lists and invokes GroundLootBridge cleanup for destroyed loot before constructing the combined MapSprite list.

The direct NPC getter itself is a simple field return, but its list is mutable game data. A render helper should not mutate it, and must filter destroyed entries (`GameObject.destroy`) and nulls. The dynamic NPC collection is a better candidate source than GameLevel.d's combined list for the requested uniform dynamic-NPC visibility extension. StaticNPCs remain separate and should not be included in the first prototype, consistent with the target being dynamic NPCs.

This is a source-selection improvement, not a proof of correct render timing, bucket coordinates, depth ordering, or draw-state safety. Research only; no implementation/runtime test.


## Supplemental bucket coordinate mapping: native assignment can be reused (2026-11-25)

A re-check of the current archive resolves an important coordinate concern. Native actor buckets are assigned with the exact world-coordinate formulas `(x+8)/32` and `(y-24)/32`, clamped to 0..95. The native renderer's tile traversal calls the bucket draw with its current indices `(v12,v9)`. This is the proven native mapping for ordinary actors; supplemental candidates do not need a separate inverse-isometric projection merely to be assigned to cells.

Therefore a supplemental render-only grid can use the same assignment formula and be queried with the same traversal indices, while retaining its own lists and avoiding the native `visibleToPlayer` writes. The previous inverse-transform coordinate derivation remains useful for understanding traversal/depth geometry, but is not needed for supplemental bucket indexing.

This removes coordinate formula uncertainty for the grid assignment. Remaining major blockers are draw-site/layer phase selection (the two native call sites have different predicates and may both occur), duplicate prevention across repeated layer traversal, and Character/Batch state isolation. The map loader confirms layer tile dimensions come from TMX `tilewidth/tileheight`, but the current Smali archive contains no TMX maps to verify per-map layer ordering or special layer configurations.

Research only: no implementation or runtime test.


## Duplicate suppression feasibility across native draw sites (2026-11-26)

### Verified control-flow relationship
In current `Le/a/c/a;->e()V`, Site 1 occurs in the `objects`-flag branch with `v16 && v4 && !v5`. It invokes native `a(v12,v9)`, then continues with additional objects-layer draw work. Site 2 is a later independent texture/door/secret-door Boolean branch (`Boolean(v8) && v4 && !v5`) and also invokes native `a(v12,v9)`. The control flow does not establish mutual exclusion between the two conditions. A tile/layer traversal cell can therefore plausibly reach both native calls; this is not runtime-proven but must be treated as possible.

### Dedup strategy candidate
Because both sites are inside the renderer's single `e()V` traversal invocation, a renderer-local traversal serial incremented once at method entry could act as a render-pass stamp. Supplemental actors could store a last-drawn serial (or the helper could keep an identity-based per-pass set) to suppress duplicate draws when both sites are reached. This would avoid depending on an external/global frame counter. The exact lifetime of `e()V` (one invocation per rendered frame versus additional calls) must still be confirmed by tracing the caller and runtime behavior; if it is not one invocation per frame, the stamp should be scoped to a traversal invocation, which is still the relevant duplicate domain for these two sites.

### Phase decision for first prototype
A single Site 1 hook is structurally simpler and has a clear objects-layer association but is not guaranteed to cover every layer configuration. A hook after both native calls with pass-stamp dedup is more coverage-oriented, but supplemental NPCs will draw at the first eligible call site encountered for the tile, making the resulting phase depend on layer order and tile state. With no TMX maps in the current archive, map-specific layer ordering remains unknown.

**Recommended first experiment:** hook supplemental draw at Site 1 only (objects branch), with render-pass dedup/state guard and diagnostic logs. This is a conservative prototype with known omissions, not a general solution. If objects layers are absent or do not cover expected maps, use diagnostics to guide a second version. Avoid Site 2 in Patch 1 until layer ordering and phase behavior are runtime observed.

Research only; no implementation or runtime tests.


### Caller trace for renderer traversal serial
The current archive call site is in `Le/a/a/a;->a(F)V` (GameLevelRenderer update/render method), which sets the renderer Batch color, sets the camera view on `Le/a/c/a;`, and then invokes `Le/a/c/a;->e()V` once at this call site. This supports a renderer-local traversal serial incremented at entry to `e()V` as a robust dedup scope for supplemental actors, without requiring a global frame clock. The audit establishes one call from this method body, but does not establish all runtime callers or whether the method is invoked exactly once per display frame.


## Experimental Patch 1 prepared (2026-11-26)

A conservative render-only supplemental dynamic-NPC prototype has been prepared against the current archive SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`.

Patch scope:
- New `net/fdgames/mod/camera/CameraSupplementalNPC.smali` helper with a separate HashMap bucket grid keyed by native bucket coordinates, dynamic NPC source `GameLevelData.w()`, destroyed/null filtering, 0.2 game-time refresh, and traversal-pass duplicate stamps.
- Renderer `Le/a/c/a;->e()V` calls helper `beginPass()` at traversal entry and supplemental `draw(renderer,v12,v9)` only after native draw Site 1 in the `objects` branch.
- Candidate square is 2x native per-axis range (Android 576; alternate native range 896), excluding candidates inside the native admission square. This is fixed and not coupled to camera zoom.
- Supplemental draw does not write `visibleToPlayer`. Batch color is copied/restored around the supplemental bucket draw.
- Enabled by default; public `enabled` field and `setEnabled(Z)` method provide a code-level switch. No UI or config persistence.
- Diagnostic log tag `EKCameraNPC`: cache candidate/range refresh and one-time confirmation that supplemental draw is reached.

This is an experimental patch package, not a tested release. Static checks found no duplicate labels, unresolved branch targets, or non-range invoke register operands above v15. Apktool/smali assembler was unavailable in this environment; APK assembly and runtime tests remain required. Known limitations include objects-layer coverage only, map-specific depth/layer behavior, Character draw side effects beyond Batch color, and fixed 2x range.


## Patch 1 static audit finalization (2026-11-26)

The experimental package was regenerated after a static review. The supplemental bucket lists are now recycled through a pool at the 0.2-second cache refresh to reduce allocation churn. The helper has a public code-level enable switch (default enabled) and `setEnabled(Z)`; no UI/config persistence.

Static validation against the current Smali archive:
- Branch labels: unique and resolved.
- Non-range invoke operand registers: all <= v15; invoke operand counts <= 5.
- Hook placement/signatures: verified against current renderer source.
- Direct game API signatures: verified for GameLevel time/player, GameLevelData dynamic NPC list, platform range flag, MapSprite draw, Color copy, Batch get/setColor.
- Patch contains only the renderer file, new helper class, and README.

**Not validated:** smali assembly, APK build, or runtime. Apktool/smali assembler is unavailable in the current environment. Treat Patch 1 as experimental and build before installation.


## Patch 1 Fix 4 runtime observation and next visibility test (2026-11-26)

The user reports that the current Fix 4 patch builds/launches and produces the first runtime log. The log contains:
- `CameraSupplementalNPC: refresh candidates=1 range=576`
- `CameraSupplementalNPC: first supplemental NPC draw reached`
- subsequent map transitions H10 -> G10 -> H10 and return to menu, with no CameraSupplementalNPC failure recorded.

This confirms the helper's candidate-refresh path and supplemental draw call were reached at runtime. It does **not** visually confirm that a distant NPC became visible or that the expanded visibility boundary is at a particular location. The log's candidate count is only 1 for the observed scene.

User observation: camera does not appear farther zoomed out; movement may feel smoother, but camera zoom/follow code is not modified by Patch 1. The perceived smoothness is anecdotal and its cause is unknown; do not attribute it to the patch without measurements.

### Corrected test approach
The expanded/native visibility boundary is currently beyond the screen in the ordinary view, so it cannot be visually located. The next test should use a camera zoom-out (larger world area on screen) so the viewport can include the region where the native 288-unit admission square and supplemental outer range (576 units) diverge. Then visually inspect NPC appearance relative to the screen and compare patched/unpatched behavior or known native/supplemental zones.

### Next task for new dialogue
1. Inspect the current Fix 4 ZIP and current Smali archive before editing.
2. Implement a camera zoom-out control/prototype using minimal hooks/new helper class, keeping existing camera follow behavior intact. Do not confuse this with changing supplemental NPC range.
3. Verify exact camera update ordering and camera field/API signatures against the current archive. Apply zoom after native target/mode logic and before camera update/culling setup where appropriate; suspend or avoid overriding scripted/conversation/overview modes.
4. Ensure zoom changes the actual viewport/culling bounds and evaluate map-edge behavior; the current renderer clamp is not viewport-aware.
5. Re-run the supplemental NPC visibility experiment with a wider camera view, recording the visible boundary and where supplemental NPCs appear. Include performance, duplicates, and roof/bridge depth observations.
6. Maintain strict register validation, including physical p-register mapping when .locals is high, and avoid high registers in Apktool M non-range invokes. Do not claim APK build/runtime validation unless performed.

Patch 1 remains experimental. Runtime log confirms call reachability only; visual range/depth correctness remains unverified.
