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

This document starts the joint investigation in the canonical active-mod repository. Findings will be labeled:
- **Confirmed:** directly verified in the correct source/archive or runtime test.
- **Reference observation:** observed in Hybrid source, not yet validated against active version.
- **Hypothesis:** plausible explanation or design direction, not proven.
- **Open:** evidence still needed.

## User's target behavior

1. Add controllable zoom/height adjustment, preferably with simple `+` and `-` controls.
2. Define safe minimum/maximum zoom and step size.
3. Determine whether camera zoom is overwritten by normal game logic, transitions, map changes, or other camera states.
4. Adjust terrain/map rendering boundaries in a coordinated way.
5. Investigate actor/NPC/monster visibility separately from terrain visibility.
6. Preserve existing camera behavior, map transitions, HUD, touch controls and performance when the feature is disabled or at default zoom.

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

## Comparison matrix (to be filled with verified evidence)

| Subsystem | Hybrid source evidence | Active source evidence | Compatibility | Status |
|---|---|---|---|---|
| Camera class/owner | Pending correct-source inspection | Pending current Smali | Unknown | Open |
| Camera zoom field | Pending | Pending | Unknown | Open |
| Camera update/overwrite path | Pending | Pending | Unknown | Open |
| Camera bounds/clamp | Pending | Pending | Unknown | Open |
| Terrain culling | Pending | Pending | Unknown | Open |
| Actor visibility/culling | Pending | Pending | Unknown | Open |
| Spatial buckets/list | Pending | Pending | Unknown | Open |
| Far actor rendering | Pending | Pending | Unknown | Open |
| Attached UI/effects | Pending | Pending | Unknown | Open |
| Map-transition behavior | Pending | Pending | Unknown | Open |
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
