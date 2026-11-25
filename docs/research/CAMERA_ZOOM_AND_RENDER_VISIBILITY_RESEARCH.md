

## Follow-up audit: camera viewport, zoom-out implications, and native target branches (2026-11-25)

### Native camera target branches re-confirmed from current renderer

The current frame method `Le/a/a/a;->a(F)V` confirms:

- ConversationWindow visible: camera target is taken from ConversationWindow coordinates; horizontal scripted offset is applied; native zoom approaches **0.75**.
- Mode 0 and no conversation: target is Player coordinates, with Y offset **+64 world units**.
- Player target clamp is conditional on map config `j=true`; margin field `k` is used on both axes, against map pixel dimensions.
- After selecting/adjusting target, native follow movement is applied. When camera/player separation exceeds **320 world units**, the renderer snaps that axis to the target, then applies its normal smooth movement of **80 units × delta**.
- Mode 1 overview: camera zoom is map width / 12 and GameLevel is paused.
- Mode 2: main camera-follow logic is bypassed.
- Ordinary Mode 0 zoom is native-targeted to **1.0**, with native upper clamp **1.5**. Conversation branch approaches **0.75**.

These are direct current-Smali findings. They reinforce that the zoom controller must not fight the conversation/overview/Mode-2 camera state.

### Viewport sizes

Current renderer camera construction sets these viewport values:

- Android branch: **600 × 338**.
- Desktop/platform branches: several width-dependent presets (for example 780×495, 840×473, 820×462, 772×439, and 780×439; exact branch conditions are in renderer constructor). These branches also use different camera-boundary margins.
- Camera is an OrthographicCamera. Terrain renderer receives it after camera update and derives terrain culling from camera viewport and zoom.

### Zoom-out and actor-visibility risk

The already-audited actor candidate filter is player-relative and independent of camera zoom, using a **288 world-unit per-axis range on mobile** and **448 on the alternate platform branch**. The Android viewport's nominal half-width is 300 world units at zoom 1.0, before considering isometric projection and actor sprite extents. Therefore even native framing is close to the actor admission boundary; the exact mismatch cannot be judged from simple screen-axis arithmetic alone.

Illustrative nominal viewport calculations (not a verified projection/culling equivalence):

| Zoom | Android nominal half-width | Nominal half-height | Interpretation |
|---|---:|---:|---|
| 1.0 | 300 | 169 | native framing |
| 0.9 | 333 | 188 | wider view; actor range may be insufficient |
| 0.8 | 375 | 211 | actor omissions increasingly likely |
| 0.75 | 400 | 225 | very likely to expose actor-list coverage gaps |
| 0.7 | 429 | 241 | actor coverage clearly becomes a limiting factor |

This is only a geometric warning: the renderer is isometric, and actor admission uses world-coordinate axes, so viewport corners and sprite extents need a runtime/transform-aware audit before declaring a safe numeric zoom minimum.

### Current design consequence

- **Zoom-in (camera closer; zoom value > 1):** narrows visible world area and should not require widening the player-relative actor candidate range. Native zoom ceiling **1.5** is a conservative initial ceiling pending testing.
- **Zoom-out (camera farther; zoom value < 1):** expands visible world area while actor admission remains unchanged. This is the riskier direction and should not be implemented as unrestricted zoom until render-only far-actor coverage is solved or a conservative tested minimum is established.
- Do not widen the gameplay-shared `visibleToPlayer` flag merely to support zoom-out. Use a render-only candidate/list and bucket path if actor coverage needs to be extended.

No implementation or runtime testing has been performed.
