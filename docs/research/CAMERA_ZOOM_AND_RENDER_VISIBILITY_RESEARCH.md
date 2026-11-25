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
