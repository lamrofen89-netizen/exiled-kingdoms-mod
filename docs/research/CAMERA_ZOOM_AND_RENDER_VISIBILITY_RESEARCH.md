

## Follow-up audit: camera matrix update order, transient HUD offset, and shake (2026-11-25)

### Current active renderer ordering

In the current renderer frame method `Le/a/a/a;->a(F)V`, the verified order around camera/render setup is:

1. Camera target/follow and state-dependent zoom adjustments.
2. In the HUD-offset state, a temporary X camera-position adjustment is applied before `OrthographicCamera.update()`.
3. Camera update occurs.
4. The temporary HUD X offset is reversed in the camera's position vector after the update, while the updated combined camera matrix retains the computed projection/view state from the pre-update offset. This is a temporary offset pattern; do not confuse it with a persistent camera target change.
5. The camera-mode check and renderer setup continue.
6. The terrain renderer's parent `setView(camera)` receives the camera and derives its culling bounds from the camera's current viewport and zoom. This is after the camera update.
7. The lighting handler receives the camera afterward. Further UI/render operations follow.

Camera shake/lighting interactions are still being audited separately; this ordering observation does not establish every shake source or its lifecycle.

### Hybrid comparison

Hybrid render logic likewise contains state-specific camera positioning and scripted focus adjustments, with camera update and downstream map renderer/light setup in the render method. The exact transient-offset equivalence to current obfuscated HUD state is not established. Do not assume the current HUD offset and Hybrid conversation/MobIntro adjustments map one-to-one.

### Hook-point implication

Any eventual zoom controller that must affect terrain culling should operate before the camera update and before the terrain renderer's `setView(camera)` call. However, it must be inserted after the renderer's native mode/target zoom decisions or it may be overwritten; the exact safe insertion point depends on the state-priority map. A post-update camera zoom write would be too late for a coherent camera combined matrix and would risk terrain-culling/projection mismatch.

No code implementation or patch is authorized.

- **2026-11-25 follow-up:** Recorded the current renderer's camera update ordering and temporary HUD offset pattern; highlighted the requirement that a future zoom adjustment precede camera.update() and terrain setView().
