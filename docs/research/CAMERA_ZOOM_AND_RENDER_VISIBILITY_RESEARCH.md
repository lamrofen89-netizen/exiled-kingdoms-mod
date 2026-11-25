

## Follow-up audit: camera map-edge boundaries versus zoomed viewport (2026-11-25)

### Current active renderer: viewport and fixed map-edge margin

Directly verified in current archive SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`.

Renderer `Le/a/a/a;`:
- Android/non-desktop initialization selects a camera viewport of **600 × 338** world units (fields static `u/v`).
- Camera map-edge margin field `k:F` is initialized in the renderer constructor to **96** world units.
- The Android initialization branch sets viewport dimensions but does not replace `k`; therefore the Android branch retains the 96-unit margin.
- Desktop branches choose different viewport sizes and margins: 128 or 160 world units depending on screen width.
- The outdoor camera-follow clamp (in the frame method) applies the fixed margin to target/follow coordinates: min coordinate = margin, max = map pixel dimension minus margin. It does **not** calculate the clamp from the camera's current zoom or viewport half-size.
- This clamp is gated by the map/config outdoor-camera-boundary flag. The flag's full semantics are not yet separately audited.

### Hybrid renderer: same fixed-margin architecture

Directly verified in `GameLevelRenderer.initialize()`:
- Android/non-desktop viewport: **533 × 300**.
- The renderer constructor initializes `cameraMargin` to **96**.
- The Android initialization branch sets the viewport but does not overwrite `cameraMargin`; it remains 96.
- Desktop viewport branches use 600×338, 840×473, 820×462, or 880×495 depending on display-width branch, and cameraMargin is 128 or 160.
- Outdoor follow target is clamped to [cameraMargin, map pixel size − cameraMargin], again using a fixed margin independent of camera.zoom or viewport half-size.

### Zoom/viewport interaction

Both renderers use an OrthographicCamera with fixed viewport dimensions and the camera's zoom field. The terrain parent renderer computes its view rectangle from viewport dimensions multiplied by camera.zoom and camera orientation/up-vector, centered on the camera. Consequently, increasing camera.zoom expands the world-space area considered by the camera and terrain culling.

The outdoor follow clamp is **not zoom-aware**. On Android:
- Current renderer viewport half-width/half-height at zoom 1 are 300 / 169 world units, while camera margin is 96.
- Hybrid viewport half-width/half-height at zoom 1 are 266.5 / 150, while camera margin is 96.
- At zoom values above 1, the view half-extents grow further, while the camera center still remains clamped using the same 96-unit margin.

This does not by itself prove a visible black/empty border on every map edge: maps may contain border tiles/background, and terrain culling clamps/filters its own draw range. It does prove that the camera center boundary does not guarantee that the full expanded viewport remains inside map bounds. The actual edge appearance must be tested on representative outdoor maps.

### Terrain culling is camera-derived, actor culling is independent

Current parent `BatchTiledMapRenderer.setView(OrthographicCamera)` directly multiplies viewportWidth and viewportHeight by camera.zoom and uses camera orientation/up-vector to derive the view rectangle. The isometric renderer converts the rectangle into tile ranges and applies its own tile padding/clamps. Thus zoom-out is already reflected in terrain view bounds; no fixed 288/448 actor-distance constant is involved in this terrain calculation.

The near-visible actor collector remains independently limited by its player-relative axis-aligned range (previously verified: 288 default, 448 under the unknown flag). Therefore coordinated zoom needs at least two distinct concerns:
1. **Map-edge camera boundary policy:** decide whether the camera center should be clamped by a zoom-dependent viewport half-extent, whether the map should permit off-edge viewing, or whether edge padding/background is intentional.
2. **Actor inclusion policy:** extend actor candidates independently from terrain bounds, without globally changing gameplay `visibleToPlayer` semantics.

### Current vs Hybrid edge behavior comparison

| Property | Current active | Hybrid |
|---|---:|---:|
| Android viewport | 600 × 338 | 533 × 300 |
| Android camera margin | 96 | 96 |
| Margin changes with zoom | No | No |
| Outdoor center clamp | Fixed margin from map edge | Fixed margin from map edge |
| Terrain culling | Camera viewport × zoom-derived | Camera viewport × zoom-derived |
| Actor visibility | Independent player-distance candidate range | Independent near actor collector; far extension remains source-audit item |
| Full viewport guaranteed inside map at edge | No, not by the center clamp alone | No, not by the center clamp alone |

### Research conclusion (not implementation decision)

A zoom-out feature is unlikely to require a separate terrain multiplier just to make terrain culling respond to camera.zoom: the current terrain culling bounds are already derived from the zoomed camera. The unresolved edge issue is camera-center clamping versus expanded viewport size, while the actor-list range is a separate independent visibility bottleneck.

Potential future behavior choices (not selected):
- Keep original edge clamp and allow the viewport to show beyond map edges.
- Clamp camera center by zoom-dependent half-viewport dimensions, with map-size guards for small maps.
- Add deliberate edge padding or use existing map background behavior.
Any choice must preserve current behavior at default zoom and be runtime-tested; no implementation is authorized.

- **2026-11-25 follow-up:** Verified current and Hybrid Android viewport sizes, fixed 96-unit camera margins, and that outdoor camera clamp is not zoom-aware. Terrain culling is zoom-derived; actor visibility remains independent.
