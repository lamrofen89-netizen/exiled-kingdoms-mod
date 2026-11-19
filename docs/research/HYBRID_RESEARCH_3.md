# Hybrid Mod Research Journal — Volume 3

Continuation of the Hybrid-vs-active-mod research. Volume 1 preserves the initial inventory and feature-system research. Volume 2 preserves the combat feedback, damage and death-attribution audit. This volume revalidates the active render integration boundary against the newly supplied 2026-11-19 Smali archive.

## Scope and baseline

- Purpose: identify Hybrid mechanics that can be selectively adapted to the active Exiled Kingdoms: Enhanced Edition mod.
- Current active source: user-supplied `smali.zip`.
- SHA-256: `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.
- Size: 5,629,305 bytes.
- ZIP entries: 4,936; Smali files: 4,719; ZIP CRC passed.
- Prior active baseline used in Volume 2: SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- The prior archive binary is not mounted in this session. Therefore this pass does not claim a byte-level old-vs-new archive diff. It rechecks the relevant current files directly.
- Hybrid reference archive previously used by Volume 2: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`. Its binary is not mounted in this session; Hybrid-side behavior below is carried forward from the already documented exact-archive inspection, not freshly re-extracted here.
- Method: Python ZIP validation, full Smali string scan and direct inspection of current render classes. Read-only; no Smali edits, APK build or runtime test.

## Current active source: Character sprite rendering revalidation

### Concrete class path

- `MapSprite` defines the abstract Batch draw contract `a(Batch)V`.
- `MapActor` remains abstract and does not provide a concrete Batch draw implementation.
- `Character.a(Batch)V` is the concrete character sprite draw method.
- Both `Final/NPC` and `Final/Player` extend `Character` and inherit this draw method.
- The actual isometric map renderer is obfuscated `Le/a/c/a;`, source attribute `ADTIsometricTiledMapRenderer.java`. Its tile draw routine retrieves each visible `MapSprite` and dispatches `MapSprite.a(Batch)` polymorphically. The renderer is therefore not the named `net/fdgames/Render/GameLevelRenderer` stub.

### Current Character draw state composition

Current `Character.smali`:
- Size: 456,062 bytes.
- SHA-256: `c99123e8c1520f5c24547fca5125cdf89adafdc349b7704a3896ef29460b0684`.

Current `Character.a(Batch)V` performs these operations:

1. Draws selected/target marker content in its preliminary branch.
2. Applies the scene tint returned by `Le/a/c/a.f()`.
3. Applies the global alpha value from `GameAssets.b` when it differs from 1.
4. Iterates `GameAssets.a`, the actor's TextureRegion list, and draws each sprite layer.
5. For `t0() == true`, switches to the static semi-transparent dark Character color while drawing the sprite layers.
6. Restores the scene tint after the sprite loop / method path.

The base `Character.t0()` returns false. `NPC.t0()` overrides it using `CharacterSheet.Y()`; Player inherits the base behavior.

The current draw method has no HitFlash timestamp, intensity, flash color or CombatFx call. It must preserve scene tint, global alpha and NPC dark tint if a flash layer is ever added.

### Archive-wide absence scan

The 4,719 current Smali files were scanned case-insensitively for:
- `shake`
- `cameraShake`
- `screenShake`
- `trauma`
- `CombatFx`
- `drawFlash`
- `onHit`
- `onKill`

No matches were found. This supports the earlier conclusion that the active archive does not currently contain Hybrid's named CombatFx subsystem or an obvious named equivalent. It does not prove that no unrelated obfuscated implementation can affect the camera or character rendering.

## Current active camera lifecycle

Main renderer:
- Descriptor: `Le/a/a/a;`.
- Source attribute: `GameLevelRenderer.java`.
- Size: 86,919 bytes.
- SHA-256: `2a3e659cc80815b40058502f5c355d1d295ac936b98fbc59d019f8ad2d4b4b95e`.
- Camera field: `g: OrthographicCamera`.

The current render method has one `OrthographicCamera.update()` call at line 1231. The other occurrence in this class is in camera construction at line 3419.

Important ordering detail:
- The render method calculates/tracks the normal camera position and zoom before the update.
- Immediately after `camera.update()`, a HUD-mode branch can adjust `camera.position.y` using a UI-derived offset.
- Rendering then continues through the map renderer and the remaining world passes.

This post-update position adjustment is an important integration constraint. A shake implementation must not overwrite or accumulate the normal camera target or the later HUD offset.

### Camera shake adaptation boundary

Hybrid's documented implementation applies a temporary offset to the OrthographicCamera position immediately before `camera.update()`, then subtracts that same offset from the mutable position immediately afterward. The updated camera matrices retain the shaken view while the persistent position is restored.

For the active renderer, the corresponding narrow insertion boundary is around the single render-time update at line 1231, not the constructor update. If implemented later, the hook must:

1. Calculate the temporary shake offset from a monotonic wall-clock source, as Hybrid does, or explicitly choose another clock.
2. Add the offset to the current camera position immediately before the render-time update.
3. Call `camera.update()` with the temporary position.
4. Subtract exactly the same offset immediately after update, before the existing HUD-mode position adjustment.
5. Leave the normal camera tracking, zoom and HUD offset logic intact.
6. Clear or neutralize state on level transition, renderer replacement and disabled setting.

This is an integration design only. No camera helper or patch has been created.

## HitFlash adaptation boundary

Hybrid's documented `CombatFx.drawFlash` redraws the target actor's existing TextureRegions, temporarily using a silhouette shader when available and a blend-only fallback otherwise. It snapshots/restores Batch shader, blend functions and color, including an exception path.

The active common draw method `Character.a(Batch)` remains the narrowest shared place for a per-character flash because Player and NPC inherit it. However, it already composes scene tint, global alpha and NPC dark tint.

A safe future integration should not simply replace Batch color with white or draw a full-screen overlay. It should:
- keep per-target flash state outside Character's serialized schema, preferably in a new helper keyed by Character identity;
- compose the flash with the current scene tint/global alpha and preserve the NPC tint behavior;
- draw only the target Character's existing sprite layers;
- snapshot and restore Batch shader, blend source/destination functions and Color on every exit path;
- avoid replacing the active particle/sprite effect pipeline or the active CharacterEffects class.

The current active `Character.a(Batch)` is a suitable candidate boundary, but exact Smali insertion and register impact must be checked again if implementation is selected.

## Hybrid behavior carried forward from Volume 2

The following are findings from the previous exact Hybrid archive inspection, retained as reference rather than newly reverified against a mounted Hybrid ZIP:

- Hybrid `CombatFx.onHit(target, attacker, damage, critical)` ignores disabled state, null targets and non-positive damage; stores a short-lived per-target flash in a WeakHashMap.
- Ordinary hit intensity is 0.65, critical intensity 1.0; a new hit refreshes the target entry.
- Flash duration is 0.16 seconds, driven by `System.nanoTime()`, independent of game-time scaling/pause.
- Hybrid uses a silhouette shader when available and a lower-alpha blend fallback.
- Player damage at or above 12% of maximum HP can trigger shake; critical hits dealt by Player can request a smaller shake.
- Qualifying kills can request a larger shake through Hybrid's MobTactics path.
- Hybrid applies shake before camera update and restores the mutable camera position after update.

See Volume 2 for the original detailed call-path and threshold evidence.

## Integration assessment

| Component | Current active status | Porting assessment |
|---|---|---|
| FloatingText | Active obfuscated counterpart `Le/a/d/x;` already exists | Do not port Hybrid FloatingText |
| General particle/sprite effects | Active renderer already owns particle and SpriteEffect collections | Do not replace the active effects pipeline |
| HitFlash | No named CombatFx/drawFlash/onHit symbols; common Character draw path identified | Candidate for a small helper and narrow render hook |
| Camera shake | No shake-named symbols found; render-time camera update boundary identified | Candidate for a small helper around the existing camera update |
| CharacterEffects | Active and Hybrid schemas differ materially | Never replace wholesale |

## Evidence classification

### CONFIRMED from current 2026-11-19 Smali
- Archive SHA, size, entry count, Smali count and ZIP CRC.
- Current Character, MapActor, NPC, Player and main renderer file hashes.
- Player and NPC inherit Character.
- Character has the common Batch draw implementation and its current tint/alpha/NPC-state composition.
- Isometric renderer dispatches through MapSprite.a(Batch).
- Main renderer's render-time camera update and subsequent HUD position adjustment.
- No occurrences of the searched CombatFx/hit-flash/camera-shake identifiers in the current archive.

### CARRIED FORWARD from prior Hybrid archive inspection
- Hybrid CombatFx hit/kill thresholds, flash duration/intensity, WeakHashMap state, shader/blend restoration and camera shake envelope.
- Hybrid's call placement in its own Character, MobTactics and GameLevelRenderer paths.

### INTERPRETATION
- A new helper can add Hybrid-like HitFlash and camera shake without replacing active combat state or the existing general effects pipeline.
- The render-time camera update and Character draw method are the narrowest current integration boundaries identified.

### NOT VERIFIED
- Byte-level difference between the 2026-11-19 active archive and the previous 2026-11-17 active archive, because the previous ZIP binary is not mounted in this session.
- Fresh extraction of Hybrid source behavior, because the Hybrid ZIP binary is not mounted in this session.
- Runtime compositing, performance, camera behavior under all HUD modes and visual quality.
- Whether any unsearched obfuscated helper creates an unrelated visual shake/tint effect.

No Smali, assets, APK or gameplay state modified/tested.
