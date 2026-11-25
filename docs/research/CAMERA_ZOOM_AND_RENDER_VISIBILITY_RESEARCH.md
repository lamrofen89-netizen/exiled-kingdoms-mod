

## Follow-up audit: Hybrid camera-state priority and active-renderer branch comparison (2026-11-25)

### Hybrid render-loop state ordering (directly verified)

Source: `smali/net/fdgames/Render/GameLevelRenderer.smali`, `render(F)V`.

The outer render preconditions must be satisfied before camera logic runs: screen/game rendering enabled, renderer not suspended, and Player present. If Conversation is open, the map renderer is forced to refresh visible sprites before its regular visibility update.

The camera-state sequence is:

1. **Overview/map mode (`GameHud.getMode() == 1)**: camera zoom is assigned from map width divided by 12 and the level is paused. This is a distinct mode branch, not the ordinary gameplay zoom target.
2. **Gameplay camera branch (`getMode() == 0)**: camera target/follow logic runs.
   - **Conversation focus has priority over MobIntro and Player-follow**, but only when Conversation is open and its conversation NPC ID is positive. The target is the conversation window's coordinates, with its Y coordinate offset by 64 world units.
   - Otherwise, **MobIntro focus** is queried. If a positive focus ID resolves to an actor, the camera target is that actor's coordinates, with Y offset by 64.
   - If neither scripted focus applies, the target is the Player coordinates, also with the Y offset.
   - On outdoor maps, the target is clamped against cameraMargin and map pixel dimensions.
3. **MobIntro camera-position adjustment**: when Conversation is not open and MobIntro has a positive focus ID, camera position is additionally interpolated toward the intro panel-derived screen coordinate. This is a separate camera-position adjustment after the target calculation.
4. **Conversation/MobIntro/normal zoom handling** (after camera target processing):
   - Conversation open: shifts camera X according to conversation-window width and moves zoom toward 0.75, with a 0.33×delta step, but only while zoom is above 0.75.
   - Else if MobIntro focus is active: interpolates zoom toward 0.75 using a delta-based factor capped at 1.0; this is a separate scripted zoom path.
   - Else normal gameplay: if the introZoom flag was set by the prior intro camera adjustment, it is cleared and zoom is reset to 1.0; then zoom is clamped down to 1.5, eased upward toward 1.0 if below it, and eased downward toward 1.0 if above it, using 0.33×delta.
5. Camera shake is applied, then `OrthographicCamera.update()`. Other rendering follows.

**Priority conclusion (Hybrid):** overview/map mode is outside the ordinary gameplay camera branch. Within gameplay camera targeting, Conversation (valid NPC target) > MobIntro actor focus > Player-follow. For zoom, Conversation > MobIntro > normal gameplay target/clamp. The MobIntro position interpolation and zoom handling are related but distinct blocks; do not treat them as one atomic camera operation.

### Current obfuscated renderer: branch comparison (exact source verified, semantic mapping incomplete)

Source: `smali/e/a/a/a.smali`, `Le/a/a/a;->a(F)V`.

- Current renderer checks the HUD mode value `p()`. Mode value **1** assigns camera zoom from a map/configuration integer divided by 12 and pauses GameLevel, matching the broad overview-mode behavior seen in Hybrid.
- The main camera-follow block is entered when the HUD mode is **not 2**. Mode **2** skips that camera-follow block, indicating a separate camera-control/state path. Its semantic identity is not yet confirmed from the exact current source.
- The current follow target is derived through obfuscated HUD calls. A boolean state is checked; when active and a positive target ID is available, coordinates are obtained from a HUD-selected object/window. Otherwise target coordinates are derived from Player. Outdoor camera bounds use renderer field `k` and map pixel dimensions.
- A camera-position offset is applied in a separate state using a HUD-provided value and static renderer scale. The camera zoom in this state moves toward **0.75** at **0.33 × delta**.
- In the other camera branch, zoom is clamped to **1.5**, then eased toward **1.0** at **0.33 × delta**.
- Current method has camera-mode branches and an overview branch, but string/method-name obfuscation prevents a confident one-to-one mapping of Hybrid's Conversation and MobIntro states yet.

### State mapping table

| Camera state | Hybrid exact behavior | Current obfuscated evidence | Mapping confidence |
|---|---|---|---|
| Overview/map mode | Mode 1; zoom map width/12; pauses level | Mode 1; config/map integer divided by 12; pauses level | High, behaviorally equivalent |
| Normal Player-follow | Mode 0; target Player, outdoor clamp | Main follow block when mode != 2; Player-derived fallback target | High for broad role |
| Conversation focus | Valid conversation NPC/window target; Conversation zoom branch | HUD-selected target/window state appears in camera logic, but exact state identity not fully mapped | Medium/low |
| MobIntro focus | Focus actor target + panel-position adjustment; scripted zoom branch | Obfuscated target-ID/focus and special zoom branches exist; exact equivalent unconfirmed | Low/medium |
| HUD/free-camera special state | Not yet independently named as a separate Hybrid HUD/free-camera mode in this render branch; zoom special behavior is tied to scripted branches and mode structure | Mode 2 skips main follow; separate boolean/HUD offset path reaches 0.75 zoom | Unresolved |
| Fade/transition | Render preconditions/suspended and lifecycle resets govern whether render camera logic executes; initialize/fade reset are separate | Setup/reset callers verified previously; exact state gating in this method still needs classification | Partial |

### Design implications (research only)

- User zoom should be active only in the confirmed ordinary gameplay-follow state. Overview mode should retain its map zoom rule. Mode 2 and scripted focus states must be identified before deciding whether they suspend, preserve, or ignore user input.
- Hybrid demonstrates explicit scripted focus precedence. A controller that writes zoom after the renderer's state logic could break Conversation/MobIntro camera framing. A controller that writes before it could be overwritten by the renderer's per-frame easing/clamps.
- Camera target and zoom state need separate state-aware handling: target/focus priority is not identical to zoom priority.
- Current source already contains an independent special 0.75 zoom state and an overview state; neither should be treated as normal gameplay zoom.
- No implementation or patch is authorized. This remains source research.

- **2026-11-25 follow-up:** Verified Hybrid camera target and zoom branch order; compared broad branch structure to current obfuscated renderer and recorded confidence limits.
