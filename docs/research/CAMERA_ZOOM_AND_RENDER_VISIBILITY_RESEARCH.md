

## User-facing zoom controls proposal (2026-11-25)

### HUD controls

Proposed control layout: two round **− / +** buttons near the top-center of the gameplay screen.

- **+** increases camera zoom (moves the camera closer).
- **−** decreases camera zoom (moves the camera farther away).
- Buttons should use a modest fixed step (candidate: 0.10 or 0.15); exact step and limits are not yet selected.
- Buttons should be visually unobtrusive/partially transparent but have sufficiently large touch targets.
- Controls must consume their own touches and must not interfere with movement, attack, existing HUD controls, or edge-pan behavior.
- Controls should only be shown when the feature is enabled in Settings.

### Settings toggle

Add a checkbox in the existing settings screen, label:

**«Включить zoom»**

The checkbox controls visibility and availability of the two HUD zoom buttons. When unchecked, both controls are hidden and user zoom input is disabled. This is a visibility/feature toggle; it does not necessarily imply camera zoom is reset to the native value, which requires a separate policy decision.

### Candidate behavior and safety constraints

- User zoom is intended for ordinary Mode 0 gameplay, with no ConversationWindow/scripted camera state.
- Suspend user override in Mode 1 overview and Mode 2 WorldMapImage reposition mode, and during transitions/reset camera lifecycle.
- Terrain/map culling already responds to OrthographicCamera zoom; actor visibility is a separate system and remains the major limitation for distant actors.
- Button handlers should change a controller-owned target zoom, not repeatedly write the camera directly. The controller should apply the target at the verified frame-order hook after native camera-state decisions and before camera.update()/terrain setView().
- When the feature is disabled, native camera behavior should remain intact.
- Settings persistence implementation, exact settings-screen insertion point, button placement coordinates/scaling, default toggle state, zoom step, min/max zoom, and reset/persistence behavior are **not yet audited or decided**.

This is a UI/behavior proposal only. No Smali implementation or runtime testing has been performed.
