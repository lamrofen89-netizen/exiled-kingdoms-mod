

## Follow-up audit: existing HUD Stage is a feasible control surface (2026-11-25)

### Current HUD input/render infrastructure

Direct current-source verification:
- HUD class: `Le/a/d/y;` (current obfuscated class).
- It owns a Scene2D `Stage` in field `b`.
- The constructor creates the Stage with the default constructor, then adds many existing HUD actors/tables to it.
- Public `a()LStage;` returns the Stage.
- GameScreen builds an `InputMultiplexer` and adds the HUD Stage before the GameScreen input handler; the multiplexer becomes the global input processor. Stage actors can therefore handle and consume touch input before GameScreen camera/game input.
- HUD method `j()V` draws the Stage.
- HUD method `z()V` calls Stage.act(deltaTime), so added actors receive normal Scene2D updates.
- The HUD Stage is therefore an existing screen-space UI/input/render surface; a small additional control pair does not require a new Stage or a separate input processor.

### UI hook feasibility

A future helper could create its own Scene2D actors and attach them to the existing Stage using the public getter, avoiding broad edits to the HUD's original actor/table construction. Exact initialization timing and resize/scale integration still need to be mapped before proposing a hook.

### Touch/input side effects

Because the Stage is first in the InputMultiplexer, the zoom controls should:
- consume their button touches to prevent GameScreen camera/game input from also receiving them;
- avoid overlapping the existing edge-pan touch zones or other HUD buttons;
- respect HUD scaling/reposition routines and orientation/resolution changes;
- be hidden or disabled during overview, conversation, scripted camera focus, and other states where user zoom should be suspended.

### Research status

The existing Stage is a confirmed UI integration point. This is not authorization to implement, and exact control placement or lifecycle hook remains open.

- **2026-11-25 follow-up:** Verified HUD Stage ownership, actor draw/act, and InputMultiplexer order; recorded a minimal Scene2D control integration path for later design.
