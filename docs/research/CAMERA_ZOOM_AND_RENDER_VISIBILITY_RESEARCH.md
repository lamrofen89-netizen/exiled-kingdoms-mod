# Camera Zoom and Render Visibility: Hybrid VR vs Active Mod

**Status:** Research in progress  
**Created:** 2026-11-25  
**Repository:** `lamrofen89-netizen/exiled-kingdoms-mod` (private; main)  
**Scope:** Joint research of Hybrid VR camera/rendering mechanisms and the active Android mod. No implementation authorized.

## Goal

Investigate whether the active Android mod can provide user-controlled camera zoom/height (for example, buttons `+` / `-`) and, separately, expand the visible terrain and NPC/monster range so that zooming out does not reveal empty areas or actors disappearing at independent visibility limits.

Hybrid VR is an **Android mod** and is a relevant practical reference. It was not designed as a PC-only project. Nevertheless, all Hybrid findings must be checked against the current active Smali baseline before they are treated as compatible.

## Research integrity / source status

An earlier preliminary camera summary used a repository that the project owner has explicitly corrected as **not the correct repository**. Those earlier repository-derived claims (class mappings, viewport numbers, culling multipliers, sprite-bucket dimensions and implementation details) are **withdrawn from this document as verified evidence**. They may be re-investigated from the correct Hybrid source, but must not be relied upon until source paths and code are verified.

The previous camera research file is present in the Library as `CAMERA_ZOOM_ANDROID_RESEARCH.md`, but its Hybrid-specific details are currently treated as **legacy notes requiring source verification**. The active-renderer findings below are independently recorded in this project's Hybrid research Volumes 2 and 3 and are not presented as Hybrid-source findings.

Findings are labeled:
- **Confirmed (active source audit):** directly recorded from active Smali source inspection in existing research volumes.
- **Legacy Hybrid reference note:** previous observation, not reverified against the correct Hybrid source.
- **Hypothesis:** plausible explanation or design direction, not proven.
- **Open:** evidence still needed.

## User's target behavior

1. Add controllable zoom/height adjustment, preferably with simple `+` and `-` controls.
2. Define safe minimum/maximum zoom and step size.
3. Determine whether camera zoom is overwritten by normal game logic, transitions, map changes, or other camera states.
4. Adjust terrain/map rendering boundaries in a coordinated way.
5. Investigate actor/NPC/monster visibility separately from terrain visibility.
6. Preserve existing camera behavior, map transitions, HUD, touch controls and performance when the feature is disabled or at default zoom.

## Existing active-renderer research (Volumes 2–3)

### Main world renderer and camera ownership — source-audited

The existing active-mod research identifies the actual world renderer as obfuscated `Le/a/a/a;`, source attribute `GameLevelRenderer.java`. The named `net/fdgames/Render/GameLevelRenderer` is a small stub and is **not** the main renderer.

Source audit details recorded in Volume 2:
- Main renderer owns an `OrthographicCamera` in field `g`.
- Camera-follow/target state uses fields `o/p`; temporary camera translation uses `f`.
- The render method `a(F)V` tracks the selected player/party actor and updates camera position.
- A free-camera/HUD state branch applies a HUD-provided horizontal offset and changes zoom gradually toward **0.75** using frame delta.
- Other HUD/desktop branches clamp or adjust zoom before the render-time `OrthographicCamera.update()`.
- Public `a(II)V` and `b(II)V` are camera translation/drag paths with map-bound checks.
- The render method has a single camera update in the audited baseline; constructor has a separate camera update.
- After the camera update, a HUD-mode branch can alter `camera.position.y` using a UI-derived offset. Hook order matters.

**Important limitation:** Existing notes describe zoom paths and the 0.75 free-camera target, but do not provide a complete verified table of every zoom assignment, clamp value, branch, or the exact current APK baseline hash for this dialogue. Those values must be re-extracted from the current user-provided Smali before proposing edits.

### Renderer audit baseline recorded in existing research

Volume 2 records active source archive SHA-256:
`229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.

Volume 3 records a subsequent render-focused source baseline SHA-256:
`2a3e659cc80815b40058502f5c355d1d295ac936b98fbc59d019f8ad2d4b4b95e`.

These are historical audit baselines, **not confirmed to be the current archive**.

### Isometric terrain renderer — active source audit

Existing Volume 3 identifies active isometric tile renderer:
- Descriptor: `Le/a/c/a;`
- Source attribute: `ADTIsometricTiledMapRenderer.java`
- It draws visible `MapSprite` objects through polymorphic `MapSprite.a(Batch)`.

The precise terrain culling rectangle, zoom-relative bounds, padding and timing still need a focused re-audit against the current archive.

### Actor drawing — active source audit

- `MapSprite` declares the draw contract.
- `Character.a(Batch)` is the common concrete actor draw path inherited by NPC and Player.
- The active isometric renderer dispatches `MapSprite.a(Batch)` for visible sprite entries.
- Existing research traced tint/global alpha and NPC-specific dark tint in `Character.a(Batch)`, but this is about visual composition, not actor range.
- The active sprite-bucket/visibility mechanism has not yet been fully mapped for this camera task. No verified claim is made about bucket size or near/far range.

## Legacy Hybrid reference notes — not verified against correct source

These are carried forward only as leads from the previous Library camera research, not facts:
- A 96×96 sprite bucket grid.
- A near-actor subset with a documented range around 288 world pixels per axis, with a special configuration around 448.
- A Hybrid VR extension that adds far sprites from the game-level sprite list while preserving the original near list.
- Terrain draw-distance multiplier presets previously noted as 2.6 / 4 / 6 / 9.
- A documented view-bounds expansion performed at map-render time.

**All of these require reinspection in the correct Hybrid source/archive.** Do not use them to design or patch until verified.

## Separate rendering systems to audit

Do not assume a single draw-distance variable controls everything. Audit these independently:

### A. Camera projection and viewport
- Camera type and owner/renderer.
- Viewport dimensions and world-units-per-screen mapping.
- Current zoom field and every assignment/update path.
- Camera target/follow, smoothing, clamps and map-boundary handling.
- State-specific camera values: gameplay, transition, map, dialogue, death, scripted sequences and other modes.
- Whether zoom is persisted per save, per session, or intentionally transient.

### B. Terrain / tile culling
- Tile renderer's camera/view bounds.
- Culling rectangle creation and update timing.
- Layer-specific padding or draw range.
- Map edge handling and whether zooming out exposes unrendered tiles.
- Performance cost of wider bounds.

### C. NPC / monster / actor visibility
- Actor visibility implementation and its relationship to camera bounds.
- Spatial buckets, lists, grids, distance checks, screen-space tests or other culling.
- Whether visible terrain can extend beyond actor draw limits.
- Sprite list rebuild and lifecycle behavior.
- Near/far actor handling, if present in Hybrid.
- Avoid duplicate actors, stale bucket references and incorrect visibility state.

### D. Effects and UI attached to actors
- Health bars, labels, selection markers, shadows, combat effects, projectiles and world indicators.
- Whether actor visibility and attached effects use different culling rules.
- HUD overlays and touch targets must remain screen-space stable.

## Comparison matrix

| Subsystem | Hybrid source evidence | Active source evidence | Compatibility | Status |
|---|---|---|---|---|
| Camera class/owner | Correct source pending | `Le/a/a/a;`, `GameLevelRenderer` | Unknown | Active owner confirmed; Hybrid pending |
| Camera zoom field | Correct source pending | Zoom paths exist in render method; exact fields/values pending current archive | Unknown | Partial |
| Camera update/overwrite path | Correct source pending | Camera follow/free-camera branches and clamps documented; exact source recheck needed | Unknown | Partial |
| Camera bounds/clamp | Correct source pending | Branch-specific clamps documented but exact values incomplete | Unknown | Partial |
| Terrain culling | Correct source pending | `Le/a/c/a;` tile renderer; bounds details pending | Unknown | Partial |
| Actor visibility/culling | Correct source pending | Common `Character.a(Batch)` draw; sprite-range mechanism pending | Unknown | Partial |
| Spatial buckets/list | Correct source pending | Not mapped in camera task | Unknown | Open |
| Far actor rendering | Correct source pending | No verified current extension | Unknown | Open |
| Attached UI/effects | Correct source pending | Existing actor draw and renderer effects mapped separately | Unknown | Open |
| Map-transition behavior | Correct source pending | Renderer lifecycle/transition paths need focused trace | Unknown | Open |
| Android performance | Runtime test required | Runtime test required | Unknown | Open |

## Candidate implementation architectures (not decisions)

### Option 1 — Camera zoom only
Adjust the camera zoom with narrow hooks and clamp it to a safe range. This is the smallest possible experiment, but terrain and actor culling may prevent a useful zoom-out.

### Option 2 — Terrain range only
Expand map/tile culling without changing camera projection. This may reveal more terrain but is not equivalent to zooming out.

### Option 3 — Coordinated zoom + terrain bounds
Change camera zoom and terrain culling together. This is the likely minimum architecture if the current renderer has independent tile limits.

### Option 4 — Coordinated zoom + terrain + actor visibility extension
Only consider after source audit proves that actor culling is independent and limits the result. Prefer an isolated helper and a far-actor extension while preserving the original near-actor path. The exact architecture must be based on verified source, not guessed from another version.

## Required source investigation

1. Identify the correct Hybrid VR repository/source and exact camera/render audit files.
2. Inspect Hybrid camera owner, projection, zoom controls/fields and update logic.
3. Inspect Hybrid terrain draw/culling expansion and timing.
4. Inspect Hybrid actor visibility, buckets/lists and any far-actor extension.
5. Inspect active current Smali for corresponding camera/render classes and methods.
6. Compare class/method/field mappings; treat deobfuscation references as a guide only.
7. Trace lifecycle and map transitions.
8. Record performance-sensitive loops, allocations and cache rebuilds.
9. Create a hook-point proposal only after current Smali verification.
10. Test incrementally in-game on Android; record device, baseline, zoom values, maps, visible terrain/actors, frame/performance observations and regressions.

## Current active baseline

No current `smali.zip` was attached in this camera-research dialogue. Active source verification is therefore pending. Before source edits:
- Obtain the latest user-provided Smali archive.
- Validate ZIP integrity.
- Calculate SHA-256 and inventory Smali files.
- Use Python for source searching/extraction and analysis.
- Verify every proposed class, method, field and register against that exact archive.

## Safety constraints for future implementation

- Research first; no code changes or patch archives during this phase.
- Prefer new helper classes and narrow hooks; keep original classes minimally changed.
- Do not invent signatures, mappings, field names or register layouts.
- Preserve original camera logic and use an opt-in/default-safe behavior.
- Patch archives, if eventually authorized, contain only changed/new files.
- No APK build or runtime-test claim unless actually performed.
- Do not begin implementation until research is complete and the project owner explicitly authorizes it.

## Initial next steps

- [ ] Locate and verify the correct Hybrid VR repository/source.
- [ ] Read the camera and render-visibility audits from that source.
- [ ] Extract camera-related code and document the verified Hybrid architecture.
- [ ] Inspect current active Smali baseline when uploaded.
- [ ] Populate the comparison matrix with source paths and exact signatures.
- [ ] Form a minimal hook design for camera zoom.
- [ ] Determine terrain and actor culling dependencies.
- [ ] Create a runtime test matrix before implementation.

## Change log

- **2026-11-25:** Created initial joint research document. Earlier claims from the incorrectly selected repository are explicitly unverified/withdrawn pending correct Hybrid source verification.
- **2026-11-25 follow-up:** Added source-audited active renderer/camera notes from existing Hybrid research Volumes 2–3. Legacy Hybrid VR values are clearly downgraded to leads awaiting correct-source verification.


## Current Smali audit: 2026-11-25 baseline (first direct verification)

Archive materialized from the project Library and inspected with Python:
- File: `smali(20261125-091356).zip`
- SHA-256: `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`
- ZIP entries: 4,971; ZIP integrity: passed.
- This is a current Library archive, but it should still be treated as the current source baseline only if the user confirms it is the intended working archive before code changes.

### Main renderer: zoom is actively managed every frame

Verified in `smali/e/a/a/a.smali`, source `GameLevelRenderer.java`, descriptor `Le/a/a/a;`, method `a(F)V`:
- Camera field `g` is `OrthographicCamera`.
- The renderer's frame method performs camera follow and mode-dependent zoom adjustment before `camera.update()`.
- In the HUD/free-camera branch, camera Y is offset using a HUD-provided value and a static scale, and zoom is gradually reduced toward **0.75** at `0.33 × delta` per frame, guarded by a comparison.
- In the ordinary branch, zoom is capped at **1.5** and eased toward **1.0** at `0.33 × delta` per frame. The exact branch is selected by HUD/free-camera state.
- Another branch sets zoom from a map/configuration integer divided by 12; this is an automap/overview path and must be traced separately before altering it.
- The method then calls `OrthographicCamera.update()`.

**Conclusion:** zoom is not a stable value that can safely be set once. A user override would need a state-aware hook that respects the existing free-camera, HUD, map overview and transition behavior. The ordinary branch's 1.0–1.5 behavior and the free-camera 0.75 target are not global settings and should not be replaced indiscriminately.

### Active actor range and spatial bucket grid — directly verified

Verified in `smali/e/a/c/a.smali`, source `ADTIsometricTiledMapRenderer.java`:
- Renderer keeps a public near-visible list `n: ArrayList<MapSprite>` and a private 2D bucket array `o: ArrayList<MapSprite>[96][96]`.
- Bucket cell size is 32 world units; coordinates are assigned using `(x + 8) / 32` and `(y - 24) / 32`, then clamped to grid indices 0..95.
- Before rebuilding, the renderer clears the near list and every bucket.
- It uses a game-time refresh marker `p` and static refresh interval `H = 0.2`; rebuild occurs when current GameLevel time exceeds the marker plus this interval.
- Actor candidates are filtered by absolute X and Y distance from Player independently, not by Euclidean radius.
- Normal range constant is **288 world units** (`0x120`). When static `ExiledKingdoms.h` is true, range is **448 world units** (`0x1c0`). The semantic name of this flag is not yet confirmed; do not assume it is a zoom setting.
- Accepted actors are appended to `n`, assigned into a bucket, and have `MapSprite.visibleToPlayer` set false during the rebuild. Bucket draw method `a(II)V` sets the selected sprites' visibility flag true and invokes their draw method.
- The grid/list rebuild is independent of the camera's zoom field. Camera zoom can therefore expose an area outside the actor candidate range.

**Confirmed mismatch risk:** ordinary camera zoom changes the viewport, while actor inclusion is bounded by an independent fixed axis-aligned Player-distance filter (288, or 448 under the unknown flag). Thus zooming out can show terrain beyond the actor range and make NPCs/monsters pop into view near the boundary. This is a source-supported explanation for the behavior described by the user, though runtime reproduction on the current build is still required.

### Terrain culling status

The isometric renderer `Le/a/c/a;` does not contain a direct `setView` or named `viewBounds` field in the inspected Smali. Its superclass is a LibGDX renderer base, and the terrain/tile view-culling implementation is not yet traced. Do not assume the actor bucket range is also the terrain draw range.

### Current comparison status

| Subsystem | Current active source | Hybrid | Status |
|---|---|---|---|
| Camera owner | `Le/a/a/a;` / `GameLevelRenderer` | Correct source pending | Active confirmed |
| Zoom management | Per-frame branches; 0.75 free-camera target, ordinary 1.0–1.5 easing/clamp, separate map overview branch | Correct source pending | Active confirmed, exact all-branch map incomplete |
| Actor near range | 96×96 grid; 32-unit cells; 288 default / 448 under unknown flag; axis-aligned distance | Correct source pending | Active confirmed |
| Actor refresh | Game-time marker, interval 0.2 | Correct source pending | Active confirmed |
| Terrain culling | Superclass/map renderer path not traced | Correct source pending | Open |
| Far actor extension | No active far extension identified in this class | Correct source pending | Open |

### Next technical steps
1. Trace the parent renderer and terrain culling/view-bound method used by the current isometric map renderer.
2. Trace the unknown `ExiledKingdoms.h` flag and determine what setting enables the 448 range.
3. Inspect the remaining camera branches (map overview, transitions and mode switching) and list every zoom write.
4. Obtain the exact Hybrid source archive `smali_EK_Hybrid.zip` from the prior audit context. Its recorded SHA-256 is `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`, but the archive itself is not currently present in the Library/Project files, so Hybrid camera/render claims cannot yet be revalidated.
5. Only after these source checks, propose a hook architecture: independent zoom override state; zoom limits per camera mode; coordinated terrain bounds; actor far-list extension only if proven necessary. No code patch yet.


## Follow-up direct source trace: terrain culling and zoom branches

### Terrain culling bounds are camera-derived

Directly verified in the current Library Smali baseline `smali(20261125-091356).zip` (SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`):

- The isometric renderer `Le/a/c/a;` extends `Lcom/badlogic/gdx/s/j/k/a;`, source attribute `BatchTiledMapRenderer.java`.
- The parent renderer method `a(OrthographicCamera)V` sets the Batch projection matrix from camera `combined`, then calculates its culling rectangle `d` from the camera viewport width/height multiplied by `camera.zoom` and the camera's orientation/up-vector components.
- The resulting rectangle is centered on camera position and stored in the parent renderer's `d: Rectangle` field. Therefore, this terrain/tile culling bounds path is already viewport-and-zoom-derived; it is not a fixed actor-range constant.
- The isometric renderer's map-layer draw method `e()V` reads the rectangle's `x`, `y`, `width`, and `height`, transforms its corners through the renderer's isometric coordinate conversion, and derives tile index bounds. This confirms that terrain draw bounds flow from the parent rectangle into tile-range selection.

**Implication:** terrain range likely expands automatically with camera zoom through the parent culling rectangle. The exact tile-index padding and layer-specific offsets still need completion of the trace. A separate terrain multiplier may not be required for the first camera-zoom experiment, unlike actor visibility.

### Camera zoom assignments found in the current renderer

Direct scan of every `OrthographicCamera.zoom` read/write in `Le/a/a/a;`:

1. Constructor/init path assigns **1.8** before returning.
2. The map/overview state (`Le/a/d/y;->p()I == 1`) assigns zoom from config `Le/a/c/b;->d` divided by 12 and calls `GameLevel.b(true)`.
3. HUD/free-camera branch eases zoom down toward **0.75** at `0.33 × frame delta`, with a guard that only applies while zoom is above the target.
4. Ordinary camera branch clamps zoom to **1.5** if above that limit, then eases zoom toward **1.0** at `0.33 × frame delta` when below 1.0, or eases downward toward 1.0 when above 1.0. This is a per-frame overwrite/normalization path.

These paths are state-dependent. A persistent user zoom cannot simply write the camera field once; it must avoid fighting the normal branch and preserve overview/free-camera behavior.

### Meaning of the actor-range flag remains unresolved

The 448-unit actor range is selected by `Lnet/fdgames/ek/ExiledKingdoms;->h:Z`. Direct source scan shows:
- The field is static and initialized true in the declaration.
- The platform/application constructor contains a conditional initialization path that can set it false; it is not visibly assigned by the actor renderer itself.
- Its meaning is not established by the current trace. It must not be labeled as a zoom, quality, or visibility setting without tracing the constructor conditions and related settings.

### Updated research conclusions

- **Terrain culling:** camera-derived; zoom is included in the parent renderer's culling rectangle, then the isometric renderer converts rectangle corners into tile index ranges.
- **Actor culling:** separate fixed axis-aligned player-distance filter (288 or 448 world units), rebuilt on a 0.2 game-time interval.
- **Camera:** actively normalized each frame according to mode, with an initial 1.8 value, overview config path, free-camera 0.75 target, and ordinary 1.0 target / 1.5 upper clamp.
- **First implementation architecture hypothesis (not authorization):** a state-aware zoom controller may be sufficient to expand terrain naturally, but actor visibility still needs a coordinated extension. Do not modify terrain culling unless testing or the remaining tile-bound trace reveals a separate cap/padding limit.

### Remaining open trace
- Complete the isometric rectangle-corner transform and tile-bound padding/offset calculations.
- Identify the semantic purpose and initialization conditions of `ExiledKingdoms.h`.
- Trace state transitions into/out of map overview and HUD/free-camera modes, including whether zoom values are restored or overwritten.
- Verify Hybrid source/archive before compatibility comparison.

- **2026-11-25 follow-up:** Added direct source evidence for parent terrain culling and all currently located camera zoom assignments in the active renderer.


## Follow-up trace: terrain tile padding and actor-range platform gate

### Terrain tile-range padding (directly verified)

Current baseline archive: `smali(20261125-091356).zip`, SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`.

In `Le/a/c/a;->e()V`, the renderer reads the parent culling rectangle `d` and constructs four corners using the rectangle's X/Y/width/height. Each corner is converted through the renderer's isometric-coordinate transform `a(Rectangle)` (obfuscated descriptor verified in source). The converted coordinates are divided by the tile scaling value, converted to integer tile bounds, and expanded with a **2-tile margin** on the relevant sides before the bounds are clamped against map dimensions.

This means terrain bounds are not a separate fixed-world-distance cutoff in the audited path: they follow the camera-derived rectangle, then use a small fixed tile padding. No additional terrain-distance multiplier is presently evidenced in the active baseline.

### Meaning of `ExiledKingdoms.h` actor-range gate (partially resolved)

The field is declared `public static h:Z = true` in `net/fdgames/ek/ExiledKingdoms.smali`. Its constructor evaluates two platform-resolver boolean results (stored as static `q` and `r`), then computes `s = !q && !r`. If the initial `h` is true, `h` remains true only when `s` is true; otherwise it is set false.

When `h` remains true, the constructor reads the serialized property `fullscreen` and stores whether it contains `"1"` in static field `i`. The actor renderer itself reads `h` to choose the 448-unit range instead of 288.

**Interpretation boundary:** the source proves `h` is a platform-condition gate (dependent on two resolver flags), and that a fullscreen property is read in the `h=true` path. It does not yet prove the semantic names/meaning of the resolver methods or why the renderer uses the larger range. Do not label `h` as a specific desktop/VR/zoom feature until those resolver implementations and all related consumers are traced.

### Updated conclusions

- Terrain culling: camera-derived parent rectangle; four transformed corners; tile bounds use a 2-tile margin, then map-edge clamping.
- Actor culling: independent player-axis range 288/448, selected by a platform gate whose constructor logic is now partially traced.
- A terrain draw-distance multiplier is not justified by current active-source evidence; first experiment should not assume one is needed.

### Next
- Trace the two platform resolver methods feeding `q/r` and their concrete implementations.
- Trace all camera-mode state transitions and zoom restoration/overwrite behavior.
- Locate and verify the correct Hybrid source repository/archive.
- **2026-11-25 follow-up:** Added tile-bound padding and platform-gate evidence.


## Platform resolver trace completed (Android baseline)

Directly verified in current Smali baseline `smali(20261125-091356).zip` (SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`):

- Only concrete implementation of `IPlatformResolver` in this archive is `net/fdgames/ek/android/MainActivity.smali`.
- `ExiledKingdoms.<init>(IPlatformResolver)` assigns `q` from interface `i()Z`, and `r` from interface `a()Z`. It computes `s = !q && !r`, and if the static `h` gate was initially true, keeps `h=true` only when `s=true`; otherwise `h=false`.
- Android `MainActivity.i()Z` returns **true**.
- Android `MainActivity.a()Z` returns **false**.
- Consequently `q=true`, `r=false`, `s=false`, and the constructor sets `ExiledKingdoms.h=false` on this Android implementation.
- The actor renderer therefore selects the **288-unit per-axis range** on the audited Android baseline. The 448 branch is not active for the verified Android resolver.
- The constructor's `fullscreen` property read is guarded by `h=true`, so that path is skipped on the verified Android resolver.

This closes the platform-gate ambiguity for the current Android source: the 448 range is a non-Android/platform branch in this build. The exact semantic names of the resolver methods remain obfuscated, but their Android return values and resulting gate behavior are proven.

### Updated active-camera research conclusion

For Android, zoom-out reveals a terrain viewport that automatically expands its camera-derived culling rectangle and tile range (with 2-tile margin), while actor inclusion remains limited to a 288-unit axis-aligned Player range and is rebuilt on the 0.2 game-time interval. The camera and actor culling are therefore the primary coordination points. Terrain multiplier experiments are deferred unless runtime tests demonstrate an additional terrain limitation.

- **2026-11-25 follow-up:** Traced the concrete Android resolver and established that the 448 actor range is not active on the current Android implementation.


## Camera mode branch trace: overview vs HUD/free-camera control

Direct source verification in `Le/a/a/a;->a(F)V` and `Le/a/d/y;`:

- The overview/map zoom branch is selected when `Le/a/d/y;->p()I` returns **1**. It sets camera zoom to map configuration field `Le/a/c/b;->d:I / 12` and calls `GameLevel.b(true)`.
- The ordinary zoom normalization branch is selected when `p() == 0`. Within that branch, the HUD/free-camera adjustment is gated by `Le/a/d/y;->M()Z`.
- `M()` returns whether the HUD actor `j0` exists and is visible. When visible, camera focus is adjusted using a HUD-provided value and the zoom is eased toward **0.75**. This is not a global gameplay zoom setting; it is coupled to the visible HUD control state.
- If the HUD control is not visible, the ordinary branch clamps zoom above **1.5** and eases zoom toward **1.0** (both directions, using `0.33 × delta`).
- The frame method performs `OrthographicCamera.update()` after the branch logic.
- The renderer's public reset/entry method `a()V` sets its instance `q=false`, stores game time, and initializes zoom to **1.8**. The instance `q` is only written false in this class in the inspected baseline; its branch is not a user-controlled zoom state in the current trace.

### Mode-preservation implications

A user zoom override should not directly overwrite overview mode (`p()==1`) or the visible HUD/free-camera state (`M()==true`). Those paths have their own target zoom and camera focus behavior. The likely controllable target is the normal gameplay path (`p()==0` and `M()==false`), but hook placement and state-transition persistence remain open until the rest of the state lifecycle is traced.

- **2026-11-25 follow-up:** Documented overview and HUD/free-camera gating based on direct method/field verification.


## Direct comparison using newly supplied current archives (2026-11-25)

The user supplied both current archives in this conversation. They replace the previously missing Hybrid reference and the Library Smali baseline for this comparative phase.

### Archive integrity / identity

- Current mod: `smali.zip` — 4,971 ZIP entries; ZIP integrity check passed; SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`.
- Hybrid: `smali_EK_Hybrid.zip` — 2,205 ZIP entries; ZIP integrity check passed; SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

### Hybrid camera source directly inspected

- `smali/net/fdgames/Render/GameLevelRenderer.smali`, source `GameLevelRenderer.java`.
- Camera field: `orthographicCamera`.
- Frame method: `render(F)V`.
- Hybrid is deobfuscated in this area, allowing the control-flow to be read directly.

Verified Hybrid camera behavior:

1. HUD map/overview mode (`GameHud.getMode()==1`) sets camera zoom to `GameMap.widthInTiles / 12` and pauses GameLevel.
2. Normal camera mode (`getMode()==0`) calculates camera focus around the player or MobIntro focus actor. Conversation mode can use the conversation NPC coordinates.
3. Outdoor camera target is clamped using `cameraMargin=96` against map pixel width/height; this margin is a camera-position boundary value, not an actor-visibility range.
4. MobIntro focus branch animates zoom toward a computed target using a delta-time-scaled interpolation (factor capped at 1; multiplier 4.0). This is a scripted focus zoom, not a player zoom control.
5. Intro zoom can set zoom to 1.0 when `introZoom` is true.
6. Normal mode clamps zoom to at most 1.5 and eases it toward 1.0 using delta-time-scaled adjustment. The source does not expose a general player-controlled zoom setting in this render method.
7. `startLevelFadeIn()` resets camera zoom to 1.8.
8. The camera is updated and passed to `GameMapRenderer.setView(camera)` during rendering.

### Hybrid actor visibility source

- `smali/net/fdgames/TiledMap/GameMapRenderer.smali`, source `GameMapRenderer.java`.
- `updateVisibleSprites(ArrayList)` refreshes based on game time and `visibilityUpdateInterval`.
- It uses an axis-aligned per-coordinate distance test from player; Android/mobile branch uses **288**; `ExiledKingdoms.desktop` branch uses **448**.
- It rebuilds the visible list and spatial buckets and sets each accepted sprite's `visibleToPlayer=false` before bucket rendering marks visibility during draw.
- Bucket cell conversion matches the current renderer's previously audited formulas: approximately 32-world-unit cells with coordinate offsets and 0..95 clamp.

### Direct comparison: current Android baseline vs Hybrid

| Subsystem | Current supplied Smali | Hybrid supplied Smali | Result |
|---|---|---|---|
| Actor range on Android | 288 per axis | 288 per axis (desktop=false path) | Same base actor cutoff |
| Larger platform range | 448 under platform flag | 448 when desktop flag | Same numeric alternate range; flag semantics differ in naming/implementation |
| Refresh interval | 0.2 game-time (direct current audit) | `visibilityUpdateInterval` field; exact initializer value still to be extracted in this comparison | Confirm exact Hybrid interval before asserting identical timing |
| Actor bucket grid | 96×96, 32-unit cells | 96×96, 32-unit cells | Same architecture/scale |
| Camera normal target | 1.0; max 1.5 | 1.0; max 1.5 | Same base normalization behavior |
| Map/overview | config integer / 12 (current active obfuscated trace) | map width in tiles / 12 | Similar mode, but source expressions differ and require runtime/context verification |
| Scripted camera focus | current mode branch traced; complete lifecycle pending | MobIntro focus zoom explicitly present | Hybrid has a clear scripted-focus path; do not mistake it for user zoom |
| Outdoor camera clamp | current source branch traced, full transition audit pending | cameraMargin 96 against map pixel bounds | Hybrid margin is camera-position clamp, not render-distance multiplier |
| Terrain culling | parent camera-derived rectangle, 2-tile margin | inherited tiled-renderer setView path; no separate zoom-distance multiplier found in inspected GameMapRenderer | No evidence that Hybrid's 96 margin is terrain render range |

### Research correction / confidence boundary

The supplied Hybrid archive is now the correct source reference. Legacy notes about terrain draw multipliers (2.6/4/6/9) are **not confirmed by this direct renderer comparison** and remain unverified leads. The directly inspected Hybrid `GameMapRenderer` actor method is structurally the same 288/448 distance filter and does not itself show a farther-actor extension. If another Hybrid subsystem extends actor visibility, it must be found by tracing additional actor-list producers/consumers; it is not established by this method.

### Next comparative audit

- Extract Hybrid `visibilityUpdateInterval` initializer and compare to current 0.2.
- Trace any Hybrid actor-list extension, alternate render lists, or visibility bypass by searching all reads/writes of `GameLevel.list2`, `visibleSpriteBuckets`, and `visibleToPlayer`.
- Inspect Hybrid `GameMapRenderer` inherited `setView`/culling bounds and confirm no additional terrain multiplier elsewhere.
- Compare complete camera-mode transitions, intro zoom state, and map overview reset behavior with current obfuscated renderer.
- Continue documenting before implementation.

- **2026-11-25 comparative update:** Directly audited both newly supplied current archives; Hybrid source is no longer missing.


## Hybrid visibility interval and actor-list audit

Directly verified in the supplied Hybrid archive:

- `GameMapRenderer.visibilityUpdateInterval` is initialized to **0.2f**, matching the current Android renderer's directly audited 0.2 game-time refresh interval.
- All direct references to `GameLevel.list2` in the Hybrid archive were enumerated. The renderer receives that single list via `GameLevelRenderer.render(F)V` and calls `updateVisibleSprites(list2)`. The map renderer's visibility list is built from that input; this method does not append a farther-actor source/list.
- `visibleSpriteBuckets` is created/cleared and populated only by the accepted sprites inside the same 288/448 distance filter in `updateVisibleSprites`.
- The visibility bucket renderer marks selected sprites visible while drawing; no actor-range extension is implemented in the inspected `GameMapRenderer` path.
- The current Hybrid actor-render method therefore has no confirmed far-range actor extension. The prior legacy notes about a farther actor list remain unverified and are not supported by this direct class audit.

### Updated direct comparison confidence

The supplied current Android baseline and supplied Hybrid source match in the main actor-visibility architecture and constants: 0.2 game-time refresh, 288 Android/mobile range, 448 desktop/platform branch, 96×96 bucket grid, 32-unit cell scale. Differences in obfuscated/platform gate implementation do not alter the verified Android/mobile numerical path.

- **2026-11-25 follow-up:** Confirmed Hybrid visibility refresh interval and audited direct list/bucket references; no farther actor extension found in the inspected renderer path.


## HUD mode transitions: explicit camera zoom resets in both archives

Directly verified in both supplied archives.

### Current mod (obfuscated source)

- `smali/e/a/d/y$o.smali` and `smali/e/a/d/y.smali` contain HUD mode transition callbacks.
- Both transition paths set `GameLevelRenderer` camera zoom to **1.0** before/alongside changing HUD mode and game pause state.
- This is an explicit reset in the HUD transition callback, separate from the per-frame camera normalization.

### Hybrid (deobfuscated source)

- `smali/net/fdgames/UI/GameHud$6.smali` and `GameHud.smali` contain corresponding HUD mode transition paths.
- Both set `GameLevelRenderer.orthographicCamera.zoom` to **1.0** and update pause/mode/UI state.

### Implication for future zoom controller

A custom normal-gameplay zoom state would be reset to 1.0 when these HUD mode transitions execute, in both implementations. A later implementation must explicitly decide whether zoom is:
- intentionally reset on HUD mode transition; or
- saved/restored around that transition, with a state-aware hook that does not override overview or scripted zoom.

This reset is now a confirmed transition-level overwrite, not merely a suspected frame-loop conflict.

- **2026-11-25 follow-up:** Verified explicit zoom-to-1.0 reset in both current and Hybrid HUD mode transition callbacks.


## Follow-up audit: actor-list construction and visibility consumers (2026-11-25)

### Hybrid source: renderer input list is constructed upstream

Directly verified in supplied Hybrid archive:

- `GameLevel.list2` is a static `ArrayList<MapSprite>`, initialized in `GameLevel` static initialization.
- Its contents are populated by `GameLevelData.collectSprites()` in multiple lifecycle paths, including lazy refresh in `GameLevel.getSpriteById()` and a clear/rebuild path in `GameLevel` (direct source lines around 826–830 and 1338–1343 in the supplied archive).
- The world renderer passes this single `GameLevel.list2` input to `GameMapRenderer.updateVisibleSprites(list2)`.
- The visibility filter does not append a second, farther actor source. The buckets and near-visible list contain only the accepted input actors.

**Boundary:** this confirms the renderer's source list is a complete collected sprite list, then filtered by the renderer's fixed distance test. It does not by itself prove every actor class is included in `collectSprites()`; the collector's type-by-type membership still needs a dedicated audit.

### Hybrid `visibleToPlayer` is consumed outside drawing

The supplied Hybrid archive has additional readers of `MapSprite.visibleToPlayer` beyond the render pipeline, including:
- `GameLevelRenderer` visibility-dependent rendering branches;
- `WaypointWalk` AI behavior;
- `CompanionBrain` behavior;
- `GameMap` visibility-related checks.

There are also writes from game logic (including monster spawn, skills/rules and level initialization) as well as the renderer's rebuild/draw process.

**Important implementation implication:** the `visibleToPlayer` field is not a purely cosmetic renderer flag in this source. Changing the meaning or timing of this flag globally could alter AI/companion behavior, targeting or other gameplay checks. Any future zoom-range extension must distinguish renderer-only inclusion from game-logic visibility and must preserve original semantics unless a deliberate gameplay change is authorized.

### Current-mod archive: visibility readers/writers also span renderer and gameplay

Direct scan of the supplied current archive found the field's references in:
- main renderer `smali/e/a/a/a.smali`;
- isometric renderer `smali/e/a/c/a.smali`;
- renderer/gameplay check class `smali/e/a/c/b.smali`;
- `MonsterSpawn`, `GameLevel`, `MapSprite`, and `SkillActions`.

The current archive's obfuscated renderer also has separate list paths for regular actors, NPCs and static NPCs. It is not safe to assume that simply increasing the renderer's near-list filter is equivalent to changing all gameplay visibility. The exact current list-building and all consumer semantics remain to be traced in the next pass.

### Comparison conclusion

The research now supports a conservative design principle: **do not globally redefine `visibleToPlayer` as “visible at the selected zoom.”** A renderer-only far range should preferably be represented by an isolated list/bucket or helper state, while the original gameplay visibility flag and its existing readers remain unchanged. This is a design direction only, not an implementation decision.

### Next focused audit

1. Trace `GameLevelData.collectSprites()` type-by-type in Hybrid and the corresponding current obfuscated collector.
2. Identify current obfuscated equivalents of the actor-list source and enumerate all list membership categories.
3. Inspect the Hybrid `GameMapRenderer` inherited `setView` and terrain culling implementation; search other Hybrid classes for any actual terrain-range multiplier.
4. Continue camera lifecycle audit (fade-in/reset, level changes, overview/free-camera, scripted MobIntro focus).
5. Keep research updates committed to this document; no patches or implementation.

- **2026-11-25 follow-up:** Added upstream actor-list construction trace and identified that `visibleToPlayer` has gameplay consumers, so a renderer-only far-visibility extension must not casually alter the shared field.


## Follow-up audit: Hybrid collected-sprite categories (2026-11-25)

### Collector membership confirmed

Directly inspected `GameLevelData.collectSprites()` in the supplied Hybrid archive. It rebuilds a shared sprite list from these source collections:

- `mapItems`
- `mapEffects`
- `npcs`
- `loots`
- `plants`
- `traps`
- `staticNPCs`
- `projectiles`
- the Player object is appended explicitly

The collector also removes/drops destroyed objects from several source collections as part of its cleanup before building the list. The renderer receives the collected list, then its actor-range filter decides which entries are included in the near-visible list/buckets.

### Current archive compatibility remains unresolved at collector level

The current supplied archive is heavily obfuscated in the `GameLevelData` and renderer call paths. Python searches confirmed numerous references to obfuscated `GameLevelData` ArrayList-returning methods and renderer visibility checks, but the exact method-to-collection mapping for the current renderer input has not yet been reconstructed safely. Do not assume Hybrid collector method signatures or collection names are directly portable.

### Consequence for zoom research

The Hybrid renderer's fixed distance cutoff is downstream of a collected list that includes multiple sprite categories, not just NPC/monster actors. Any future far-range rendering helper must decide which categories should be extended and avoid unintentionally making distant loot, projectiles, plants, traps, map effects, or static actors visible under a rule intended only for monsters/NPCs. This category decision is not made yet.

- **2026-11-25 follow-up:** Enumerated Hybrid `collectSprites()` source collections and Player inclusion; current-obfuscated collector mapping remains open.


## Follow-up audit: Hybrid terrain culling and fog-of-war interaction (2026-11-25)

### Hybrid terrain bounds are camera-derived, with layer-specific tile padding

Directly verified in the supplied Hybrid archive:

- `GameMapRenderer.renderMap()` reads the inherited `OrthogonalTiledMapRenderer.viewBounds` rectangle.
- It transforms the rectangle corners into isometric tile coordinates, calculates tile ranges, applies base tile padding and additional offsets depending on layer names/roles (including scenery, bridge, roofs and ground), and clamps the ranges to map dimensions.
- The inherited `OrthogonalTiledMapRenderer.setView(OrthographicCamera)` sets the Batch projection and computes `viewBounds` from camera viewport width/height multiplied by camera zoom, orientation/up-vector components and camera position.
- The audited `GameMapRenderer` has no direct fixed terrain-distance multiplier in this path. Terrain bounds scale from camera zoom, then use layer-dependent tile padding.

This is consistent with the active renderer's previously verified camera-derived terrain rectangle, though the exact tile padding implementation differs between the two renderers.

### Hybrid zoom is also referenced by a fog-of-war update branch

A separate zoom read in `GameMapRenderer.renderMap()` is not a terrain draw-range multiplier. It participates in a conditional outdoor fog-of-war cell update path involving zoom value 1.0 and a player-relative tile-distance threshold. The precise gameplay intent of this branch remains to be documented, but it proves that changing camera zoom may alter more than projection and rendering bounds: it can interact with map visibility/fog processing.

**Implementation caution:** do not change zoom while assuming camera/render-only behavior. The fog-of-war update branch must be tested and understood before a persistent user zoom is implemented.

### Current vs Hybrid terrain conclusion

Both archives use camera-derived terrain culling bounds rather than a confirmed global terrain-distance multiplier. The active renderer has a documented 2-tile padding; Hybrid's renderMap calculates transformed viewBounds and uses layer-specific padding offsets. No 2.6/4/6/9 terrain multiplier has been confirmed in the supplied Hybrid renderer.

- **2026-11-25 follow-up:** Audited Hybrid inherited camera bounds, layer-specific tile padding, and a zoom-dependent fog-of-war branch; terrain multiplier claims remain unsupported.


## Follow-up audit: current-mod collector and camera reset lifecycle (2026-11-25)

### Current-mod actor/sprite collector is now mapped

Directly verified in the supplied current archive (`smali.zip`, SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`):

- The renderer receives `GameLevel.d`, a static `ArrayList<MapSprite>`, through `Le/a/a/a;` render method `a(F)V` and calls `Le/a/c/a;->a(ArrayList)V`.
- `GameLevel.d` is rebuilt by `GameLevel.a()V`; it is assigned from `GameLevelData.y()`.
- `GameLevelData.y()` constructs the list from the same categories directly verified in Hybrid: mapItems, mapEffects, NPCs, loots, plants, traps, staticNPCs, projectiles, then appends Player.
- The collector also removes destroyed entries from category collections before assembling the common list. Loot destruction invokes the mod's `GroundLootBridge` callback before removing the destroyed Loot object.
- The current renderer then filters this complete collected list using its independent near-range check and populates list/buckets.

### Collector comparison: current and Hybrid align in category coverage

The current obfuscated collector has now been mapped directly and its category coverage matches the Hybrid collector audit. The source method names differ, but this particular input-list architecture is compatible at the conceptual level: both collect multiple sprite categories into a common list, then the renderer applies a separate distance filter.

**Design caution remains:** extending far-range rendering should be category-aware. A broad far-render path could expose distant loot, traps, projectiles, map effects or plants, not only monsters/NPCs. Category policy must be decided before implementation.

### Camera lifecycle: level entry/reset

Direct scan of all camera zoom writes in the main renderer classes confirms the shared reset pattern:
- Current mod renderer `Le/a/a/a;->a()V` initializes camera zoom to **1.8**.
- Hybrid `GameLevelRenderer.startLevelFadeIn()V` initializes camera zoom to **1.8**.
- Both frame render methods contain mode-specific zoom normalization/assignment, so the 1.8 initialization value is not a persistent gameplay target; the normal render path subsequently applies its own state rules.
- HUD mode transition callbacks in both archives explicitly set zoom to **1.0** (documented in the preceding section).

The complete lifecycle of all level-change, death/reload and scripted-camera transitions is not yet closed. This section confirms the renderer entry/fade-in reset and mode callback reset only; do not claim save persistence or a universal reset policy.

### Current camera research design implication

A future user zoom feature likely needs an independent target/state and a state-aware application point in the ordinary gameplay camera branch, with explicit policy for HUD mode transitions and level-entry resets. The collector audit also indicates a potential renderer-only far-range list can be derived from the same complete sprite input, but it must filter by intended sprite categories and avoid changing the shared gameplay visibility field.

- **2026-11-25 follow-up:** Mapped current `GameLevelData.y()` sprite categories, confirmed current/Hybrid collector category parity, and verified renderer level-entry zoom resets to 1.8 in both archives.


## Follow-up audit: shared visibility field affects combat and gameplay rules (2026-11-25)

### Hybrid visibility consumers and writers enumerated

Direct scan of the supplied Hybrid archive found `visibleToPlayer` references in:

**Renderer / map visibility:**
- `GameMapRenderer.drawCell()` and `updateVisibleSprites()`;
- `GameLevelRenderer.render()`.

**Gameplay readers:**
- `WaypointWalk.step(NPC)`;
- `CompanionBrain.hostile(NPC)`;
- `GameMap.getHostilesAlongPath(...)`.

**Gameplay writers / state logic:**
- `GameLevel.update(F)`;
- `MonsterSpawn.spawn()`;
- `ItemPowers.raise(...)`;
- `MobArts.brood(...)`;
- `MobQuirks.summon(...)`;
- `Nemesis.ambush()`;
- `SkillActions.summonCreature(...)`.

This enumeration confirms that the shared visibility field participates in actor update/render state and hostile/path-related checks, as well as spawn and ability logic. A zoom-range feature must not globally broaden this flag.

### Current archive visibility references enumerated

Direct scan of current Smali found the corresponding visibility field referenced by:
- main renderer `Le/a/a/a;`;
- isometric renderer `Le/a/c/a;`;
- map/path hostile query class `Le/a/c/b;`;
- `MonsterSpawn`;
- `GameLevel` update;
- `SkillActions`.

The current renderer marks bucket-drawn sprites visible; the GameLevel update path resets visibility before sprite update; and the path/hostile query has a direct visibility read. The field therefore has gameplay semantics in the current archive as well.

### Conservative design constraint now stronger

The intended camera feature should separate:
1. **Original gameplay visibility** — preserve all existing writes/read semantics.
2. **Camera/render candidate visibility** — additional list or renderer-only state used to draw actors beyond the original 288-unit range.

The original near-list and bucket path should remain intact as the baseline. Any extra range must avoid duplicate drawing, stale actor references, and category leakage (e.g. distant loot/projectiles being drawn unintentionally).

### Next audit focus

- Trace the current and Hybrid hostile/path query methods to understand whether their visibility checks are tied to render buckets or to a separate map-visibility mechanism.
- Finish camera transition lifecycle beyond renderer entry/fade-in and HUD transitions: level changes, reload/death, scripted focus, conversation, overview.
- Search Hybrid outside the inspected renderer for any alternative actor visibility/render list or terrain range extension; only report if source evidence is found.

- **2026-11-25 follow-up:** Enumerated visibility consumers/writers in both archives; confirmed shared field has combat/path/gameplay readers and must remain untouched by renderer-only zoom range.


## Follow-up audit: Hybrid has no alternative far-render list in the supplied archive (2026-11-25)

### Search scope and direct result

A full string/reference scan of the supplied Hybrid archive for `visibleSpriteBuckets`, `visibleSprites`, `visibilityUpdateInterval`, `farSprites`, and `renderDistance` found:
- `visibleSpriteBuckets` references only in `GameMapRenderer.smali`;
- no `visibleSprites` field under that exact name;
- `visibilityUpdateInterval` only in `GameMapRenderer.smali`;
- no `farSprites` field;
- no `renderDistance` field under that exact name.

This does not prove there is no alternative draw mechanism under different names, but it provides no evidence for the legacy far-actor-list claim. The direct renderer and list-reference audits remain consistent: Hybrid's inspected map renderer uses one collected source list and one fixed-distance acceptance path.

### Zoom and fog-of-war branch: exact condition recorded, intent still open

In Hybrid `GameMapRenderer.renderMap()`, the fog-of-war update branch reads `GameLevelRenderer.orthographicCamera.zoom`. The inspected conditional compares zoom against **1.0**; when zoom is exactly 1.0, it also calculates Manhattan tile distance from the player and compares against **12**. If the condition allows the tile, the outdoor map's `fogOfWar` cell is updated.

**Interpretation remains open:** the exact branch condition is verified, but the surrounding render-state flags and cell-processing lifecycle need full semantic tracing before concluding whether custom zoom broadens, narrows, or otherwise changes exploration/fog updates. It is a required runtime test point for any camera override.

### Updated Hybrid comparison confidence

- No confirmed alternative far actor list or distance bypass in the supplied archive.
- The known near visibility list and bucket grid are the only directly identified actor visibility structure in the inspected renderer.
- Terrain culling follows camera-derived view bounds and layer padding; no global terrain multiplier confirmed.
- Zoom-dependent fog-of-war processing is a separate concern from tile culling and actor culling.

- **2026-11-25 follow-up:** Searched Hybrid for alternative far-render structures and recorded exact zoom/fog branch condition without over-interpreting its gameplay intent.


## Follow-up audit: camera lifecycle and reset callers (2026-11-25)

### Current active mod: renderer initialization and explicit reset callers

Directly inspected the current archive's renderer call sites and camera reset method:

- GameScreen invokes renderer initialization method `Le/a/a/a;->c()V` during screen setup, then the render loop invokes `Le/a/a/a;->a(F)V` each frame.
- The renderer's reset method `Le/a/a/a;->a()V` assigns camera zoom **1.8**.
- A direct caller of that reset was verified in `smali/e/a/d/h1.smali` around lines 605–611. This path also marks the level unpaused and then continues its area-visited handling; the precise UI/event semantics should be traced before labeling it more narrowly.
- Another reset caller exists in `smali/e/a/d/y$h.smali`; its callback context is a HUD/UI transition path.
- HUD mode callback `smali/e/a/d/y$o.smali` explicitly writes zoom **1.0** before changing pause state in the relevant branch.
- The renderer frame method then normalizes zoom again according to its active camera mode, so reset values are lifecycle entry values rather than persistent user settings.

### Hybrid: fade-in reset is reused by respawn and inn/window transitions

Directly verified caller paths in the supplied Hybrid archive:

- `GameHud$17.smali` calls `GameLevelRenderer.startLevelFadeIn()`, then `GameScreen.respawnMap()`, followed by player recovery logic. This is a respawn/recovery path.
- `InnWindow.smali` also calls `startLevelFadeIn()` when its relevant transition/close path is executed.
- `startLevelFadeIn()` resets camera zoom to **1.8** and resets fade/suspended state. The normal render method subsequently applies mode-dependent camera behavior.
- `GameScreen` initializes the renderer via `GameLevelRenderer.initialize()` and calls `render(F)` from its render loop.
- `GameHud$6` contains the explicit HUD mode camera reset to zoom **1.0** in its mode-switch branch.

### What is confirmed, and what remains open

Confirmed lifecycle overwrite/reset points now include renderer/screen initialization, level fade-in, respawn/recovery, an inn-related transition path, and HUD mode switching. This is enough to establish that an eventual zoom controller cannot assume a single persistent camera instance/value and must decide whether user zoom is reset, retained, or temporarily suspended across these states.

Still open: complete caller/context tracing for the current reset callers; death/reload and all map-transition paths; scripted focus/MobIntro; conversation focus; overview/map mode entry and return; pause/resume; and save/load behavior. No evidence yet supports zoom persistence in saves.

**Implementation remains unauthorized and research-only.**

- **2026-11-25 follow-up:** Mapped reset/fade-in callers in current and Hybrid source, including Hybrid respawn/recovery and InnWindow paths; lifecycle coverage is partial, not complete.


## Follow-up audit: Hybrid scripted camera focus (conversation and MobIntro) (2026-11-25)

### Hybrid render loop has scripted camera states that override ordinary player-follow

Direct inspection of `GameLevelRenderer.render(F)` found distinct branches for conversation focus and `MobIntro` focus. These are not merely UI overlays:

- Conversation state is detected through `GameHud.isConversationOpen()` and obtains conversation-window/NPC coordinates. The camera position is adjusted using those coordinates and conversation-window geometry; the renderer also applies a conversation-specific zoom calculation.
- `MobIntro.focusId()` is queried in the camera logic. The renderer can focus the intro actor, calculate intro-related zoom using panel width and current zoom, and maintain an `introZoom` state.
- The intro zoom is interpolated/adjusted in the render loop, then the normal gameplay zoom clamp/target logic is applied in surrounding branches. The exact full branch ordering and every exit/reset still need a line-by-line state diagram.
- The conversation and MobIntro states therefore represent scripted camera ownership/priority states. A user zoom override must not blindly write over them while active.

### Current archive status

The current obfuscated renderer frame method `Le/a/a/a;->a(F)V` was searched for equivalent explicit conversation/MobIntro string references, but obfuscation prevents a direct string-based equivalence check. The current archive's known camera branches and mode-specific zoom assignments remain confirmed; whether equivalent scripted-focus states are present under obfuscated calls is still an open mapping task.

### Camera-state priority implication (research only)

A future zoom controller should be state-aware rather than a simple unconditional camera-field write. At minimum, research must establish the priority and reset policy for:

1. normal player-follow gameplay;
2. HUD/free-camera mode;
3. overview/map mode;
4. conversation focus;
5. MobIntro/scripted focus;
6. fade-in/respawn/transition reset;
7. HUD mode switch.

No implementation or patch is authorized yet.

- **2026-11-25 follow-up:** Confirmed Hybrid conversation and MobIntro camera-focus branches in the renderer; these are additional override states to account for in a future state-aware zoom controller.


## Follow-up audit: Hybrid zoom and outdoor fog-of-war semantics (2026-11-25)

### Exact branch behavior from GameMapRenderer.renderMap()

The zoom-dependent branch was traced beyond the condition. In the inspected tile loop:

- The renderer defines a threshold value **zoom == 1.0** and Manhattan tile-distance threshold **12**.
- If camera zoom is exactly 1.0, the cell is eligible for the fog-of-war update only when its Manhattan distance from the player is **less than 12**.
- If zoom is **not exactly 1.0**, the distance comparison branch is bypassed and the code proceeds to the outdoor-map check and writes the current cell into `GameMap.fogOfWar`.
- The update is additionally guarded by surrounding map/tile-loop conditions and `GameMap.outdoor`; it is not a universal write for every map tile.

### Confirmed consequence / interpretation

This is not merely a visual fog rendering branch. It writes the map's fog/exploration state array. Therefore a custom zoom value other than exactly 1.0 can change which outdoor tiles are marked explored as the renderer iterates visible tiles. In the audited branch, the 12-tile Manhattan restriction is active at zoom 1.0 but bypassed for other zoom values.

This may be intentional behavior for Hybrid camera system, but its intent is not established by code alone. It is a potential gameplay side effect and must be considered separately from camera projection and terrain culling. A future zoom implementation must test exploration/fog behavior at every proposed zoom value and should not assume zoom changes are cosmetic.

- **2026-11-25 follow-up:** Traced the full branch and confirmed zoom != 1.0 bypasses the Manhattan-distance restriction before the outdoor fog-of-war cell write.

## Follow-up audit: lifecycle transition calls in Hybrid (2026-11-25)

Additional direct source references:

- `GameHud$17` calls `startLevelFadeIn()` and then `GameScreen.respawnMap()` in its recovery path.
- `InnWindow` calls `startLevelFadeIn()` and then `respawnMap()` in its relevant transition path.
- `ScriptedAction` contains more than one path calling `startLevelFadeIn()` around `respawnMap()` and other scripted map/recovery operations.
- `GameScreen.respawnMap()` is an explicit map rebuild/reload routine. Its full effects on renderer instance, camera object, actor list and save state still require a separate trace.

The lifecycle reset callers are therefore not limited to ordinary level entry. Scripted actions and UI recovery/transition flows also invoke the fade-in reset. The current source's analogous obfuscated reset callers still need a complete caller map.

- **2026-11-25 follow-up:** Confirmed additional ScriptedAction reset/respawn call sites; lifecycle map remains incomplete.


## Follow-up audit: current-obfuscated renderer reset caller map (2026-11-25)

### Direct callers of `Le/a/a/a;->a()V` (camera reset)

Python reference scan of the exact current `smali.zip` found these direct call sites:

- `smali/e/a/d/h1.smali`, method `a()V`: UI/level-related callback. Calls GameLevel pause/state logic, then renderer reset, then continues player/GameData handling.
- `smali/e/a/d/y$h.smali`, method `result(Object)V`: callback in a UI result flow. Performs asset/system cleanup, calls renderer reset, then continues HUD/GameData-related setup.
- `smali/net/fdgames/GameLogic/ScriptedAction.smali`, method `a()V` around source line 1300: scripted map/state transition path; reset follows game-level state change and GC, then continues map/HUD state handling.
- `smali/net/fdgames/GameLogic/ScriptedAction.smali`, another `a()V` around source line 4019: scripted actor/location transition path; obtains coordinates, resets renderer, then continues player relocation/state updates.
- `smali/net/fdgames/Helpers/Serializer.smali`, method `a(II)V`: serializer/map-load or restoration path; renderer reset occurs before resetting a GameLevelData flag and HUD-related continuation. Exact semantic label of this method requires a deeper method trace.

### Renderer initialization and render loop callers

- `smali/e/a/b/b.smali` invokes renderer `c()V` from its screen/setup path (line region around 659 in the supplied archive).
- The same screen/render class invokes renderer `a(F)V` from its frame loop (around line 5256).

### Comparison with Hybrid

The current obfuscated archive contains more direct reset caller categories than the earlier partial summary captured: UI callback, UI result callback, multiple ScriptedAction paths, and Serializer restoration path. The method names are obfuscated, so the above labels are intentionally based on caller context, not inferred names.

### Remaining lifecycle work

This is a direct-call map, not a complete transitive lifecycle map. Still open: classify each ScriptedAction path and Serializer method precisely; determine whether reset is followed by renderer recreation; trace death/reload and save/load in both archives; and map overview/conversation/MobIntro state entry and exit.

- **2026-11-25 follow-up:** Enumerated direct reset callers in current Smali by exact method descriptor; lifecycle includes UI, scripted and serializer/restoration paths.


## Follow-up audit: renderer reinitialization recreates the camera object (2026-11-25)

### Hybrid `GameLevelRenderer.initialize()`

Direct inspection of the complete method confirms that `initialize()` is more than a reset:

- It disposes/reinitializes level-render resources.
- It chooses viewport dimensions and camera margin according to platform/display branch.
- It frees/clears particle-effect state and loads map lights.
- It creates a **new `OrthographicCamera` instance** and assigns it to `orthographicCamera`.
- It creates a **new `GameMapRenderer` instance** for the current tiled map.
- It creates/reinitializes lighting/physics render resources and then calls `startLevelFadeIn()`, which sets the new camera zoom to **1.8**.
- `GameScreen.initializeScreen(Transition)` calls `GameLevelRenderer.initialize()` during screen/transition setup.

Thus map/screen transition initialization replaces the camera object and map renderer; a zoom state stored only in the old camera field would be lost.

### Current obfuscated archive: renderer setup also runs on transition

Directly verified current call site: `smali/e/a/b/b.smali`, private method `a(Transition)V`, invokes renderer `Le/a/a/a;->c()V` before continuing GameLevelData/transition setup. The renderer's `c()V` is its setup/initialization entry point, and the render loop later invokes `a(F)V`.

### Consequence for persistence design

A future user zoom state must be held outside the camera instance (for example, a dedicated mod-controller state) if it is intended to survive renderer/camera recreation. If the intended policy is to reset on map transitions, that controller must deliberately reset instead. Neither policy is chosen yet.

- **2026-11-25 follow-up:** Verified Hybrid initialize recreates both OrthographicCamera and GameMapRenderer and current transition setup invokes renderer initialization; camera-object replacement is a confirmed lifecycle event.


## Follow-up audit: direct OrthographicCamera zoom writes (2026-11-25)

A Python scan of exact field references `OrthographicCamera.zoom` in both supplied archives enumerated writes and reads.

### Current archive

Outside the LibGDX camera constructors, all direct writes are in the main obfuscated renderer `Le/a/a/a;` plus two HUD callbacks:
- renderer reset method `a()V`: zoom **1.8**;
- render frame `a(F)V`: mode/target/clamp/easing writes;
- HUD mode transition callback `Le/a/d/y$o;`: zoom **1.0**;
- HUD `Le/a/d/y;->c()V`: zoom **1.0**.

The field-reference scan found no additional gameplay-class camera zoom setter outside the main renderer and these HUD reset paths. Reads outside renderer include terrain parent culling, current isometric terrain draw logic and LibGDX camera/projection code.

### Hybrid archive

Outside camera constructors, direct writes are in:
- `GameLevelRenderer.render(F)`: mode and scripted/normal zoom branches;
- `GameLevelRenderer.startLevelFadeIn()`: reset **1.8**;
- `GameHud$6.touchDown(...)`: HUD mode reset **1.0**;
- `GameHud.returnToGame()`: zoom reset **1.0**.

Other zoom reads include terrain `OrthogonalTiledMapRenderer.setView`, light/shake calculations, map renderer fog-of-war logic and the UI window positioning code. The direct field scan found no separate gameplay camera controller writing zoom outside these renderer/HUD locations.

### Confidence and caveat

This scan covers exact direct field writes, not indirect camera manipulation through helper methods or changes to viewport/projection. It supports the conclusion that the renderer owns camera zoom during normal operation, with explicit HUD/reset exceptions. The full branch state diagram is still open.

- **2026-11-25 follow-up:** Enumerated direct zoom field writes and reads in both archives; renderer owns normal zoom, with verified HUD reset exceptions.


## Follow-up audit: Hybrid map rebuild, reload and fade-reset lifecycle (2026-11-25)

### `GameScreen.respawnMap()`: confirmed map-state rebuild, camera instance not recreated here

Direct inspection of `smali/net/fdgames/Screens/GameScreen.smali`, method `respawnMap()V`, confirms this routine begins by:
- logging the respawn/rebuild;
- resetting `MobIntro`;
- clearing `GameLevelData`;
- clearing level messages;
- resetting the last entity ID;
- reloading map doors and containers;
- iterating map-layer objects and rebuilding/reapplying actor/entity state through the large remainder of the routine.

The inspected method is a **map/game-level rebuild path**, but the direct evidence at its start does not itself show `GameLevelRenderer.initialize()` or replacement of the `OrthographicCamera`. Camera recreation is separately verified in `GameScreen.initializeScreen(Transition)` -> `GameLevelRenderer.initialize()`. Therefore do not conflate `respawnMap()` with camera-object recreation.

### Renderer lifecycle call distinctions

| Path | Verified effect | Camera recreation evidence |
|---|---|---|
| `GameScreen.initializeScreen(Transition)` | Transition setup and level/screen initialization | Calls renderer `initialize()`; that method creates a new camera and map renderer |
| `GameLevelRenderer.initialize()` | Disposes/reinitializes renderer resources, viewport/platform setup, camera/map renderer creation, then fade reset | **Yes** |
| `startLevelFadeIn()` | Clears suspended state, stores game-time fade start, writes zoom **1.8** | **No**; direct method resets the existing camera field |
| `GameScreen.respawnMap()` | Clears/rebuilds GameLevelData and map entities/objects; resets MobIntro and IDs | **Not established in this method** |
| `GameHud$17` recovery path | Calls fade reset, then respawnMap, then recovery logic | **No direct camera recreation shown** |
| `InnWindow` transition/recovery path | Calls fade reset and respawnMap | **No direct camera recreation shown** |
| `ScriptedAction` paths | Several fade-reset and respawn/rebuild operations | Caller-specific camera recreation remains to classify |

### Important design consequence

There are at least two distinct lifecycle operations:
1. **Camera object replacement** during renderer/screen initialization.
2. **Zoom reset on the existing camera** through `startLevelFadeIn()`, used in respawn/recovery and scripted/UI paths.

A future controller should treat both separately: surviving camera recreation requires external controller state, while fade-in reset policy must decide whether to reset or restore user zoom. This remains research only; no implementation authorized.

- **2026-11-25 follow-up:** Inspected Hybrid `respawnMap()` and distinguished map/entity rebuild from renderer/camera recreation. Camera recreation is verified in `initializeScreen`/renderer `initialize()`, not assumed for `respawnMap()`.


## Follow-up audit: Hybrid player-death camera lifecycle (2026-11-25)

### Death is a renderer timing/fade state, not a camera recreation path

Directly verified in the supplied Hybrid archive:

- `Player.die()` calls `GameScreen.logDeath()`, saves/stops game state, invokes the inherited character death logic, then calls `GameLevelRenderer.markPlayerDeath()`.
- `markPlayerDeath()` stores the current game time into renderer field `deathTime`.
- Renderer `computeFadeFactor()` checks `fadeInStartTime` first. If no active fade-in marker exists, it uses `deathTime` to calculate the death fade.
- During the death interval (up to two game-time units in the inspected branch), the fade factor is calculated from elapsed time. After that interval, the hardcore branch clears the death marker, saves/stops game state, clears the console and switches to the main-menu screen. The non-hardcore branch continues its renderer-side death/fade handling.
- Renderer initialization sets both `fadeInStartTime` and `deathTime` to sentinel **-1**, and renderer initialization later resets both markers again before constructing its camera.

### Camera zoom relevance

The inspected death lifecycle does not itself show a camera-object recreation or direct zoom write. It is a renderer-owned fade/timing state that can temporarily alter rendering. The user zoom controller, if eventually implemented, should not mistake death/fade for ordinary gameplay camera mode; its policy should either suspend camera input/override during death handling or explicitly preserve the user setting while the renderer's death effect proceeds.

### Evidence boundary

This death lifecycle is verified in Hybrid. Equivalent current-obfuscated death-state mapping is still open because current class/method names and call sites require an exact trace beyond string-based searching.

- **2026-11-25 follow-up:** Traced Player.die() -> GameScreen.logDeath() -> GameLevelRenderer.markPlayerDeath(), and renderer death-fade/hardcore menu behavior. Death is a fade/timing state; camera recreation/zoom writes were not established in this path.


## Follow-up audit: Hybrid load-game and scripted recovery fade/reset paths (2026-11-25)

### Serializer.LoadGame path

Direct inspection of `Serializer` around the `LoadGame()` flow confirms:
- Saved `GameLevelData` is loaded into the singleton.
- If the loaded level data is flagged as invalid, the code calls `GameScreen.respawnMap()` to rebuild without the bad level-data instance.
- Sprite caches and faction state are reset/rebuilt.
- Explored tiles and message queue are restored as applicable.
- Near the end of the load flow, `GameLevelRenderer.startLevelFadeIn()` is called.
- HUD skill buttons and window state are refreshed afterward.

This establishes that **load-game is a fade-reset path**, but the inspected call is not itself camera recreation. Camera replacement remains tied to renderer/screen initialization.

### Scripted recovery / sleep path

In `ScriptedAction`:
- The sleep/recovery action calls `GameLevel.sleep(...)`, then `startLevelFadeIn()`, then `GameScreen.respawnMap()`, followed by area-visit cleanup.
- Another scripted entry/relocation path obtains map entry coordinates, calls `startLevelFadeIn()`, then changes player coordinates. The inspected region does not show a camera object being recreated there.

### Screen initialization: new-game and respawn branches

`GameScreen.initializeScreen(Transition)` is the larger transition/new-area path:
- Marks transition state and updates the target area.
- Saves previous level state when applicable.
- Clears/reloads level data and map state.
- Constructs a new `GameLevel`.
- Branches between load/respawn handling and new-area initialization, with `respawnMap()` used in the relevant paths.
- Refreshes HUD/layout and calls `GameLevelRenderer.initialize()`, which recreates camera and map-renderer objects.

### Lifecycle classification updated

| Event | Map/game data | Fade/reset | Camera object |
|---|---|---|---|
| Load saved game | Loads level data; invalid data may trigger map rebuild | `startLevelFadeIn()` | Not recreated by the direct fade call |
| Scripted sleep/recovery | Sleep + `respawnMap()` | `startLevelFadeIn()` | Recreation not shown |
| Scripted relocation | Player coordinates changed to entry coords | `startLevelFadeIn()` | Recreation not shown |
| New area / transition setup | Saves old area, clears/reloads data, constructs GameLevel | Renderer initialization/fade | Recreated by `GameLevelRenderer.initialize()` |
| Death | Player death/save flow, records `deathTime` | Death fade state | No direct camera recreation/zoom write shown |

- **2026-11-25 follow-up:** Traced Serializer.LoadGame fade reset, ScriptedAction sleep/recovery and relocation paths, and GameScreen area initialization branches.
