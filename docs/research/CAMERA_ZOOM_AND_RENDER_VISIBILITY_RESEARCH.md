

## Follow-up audit: map-edge visibility under zoom-out (2026-11-25)

The current renderer's native camera target clamp is a **center-point clamp**, not a viewport-aware clamp:

- It clamps the target center to map pixel dimensions minus the configured margin when map-config `j=true`.
- The clamp does not subtract/add the camera's current viewport half-extents scaled by zoom.
- Therefore the camera center can remain inside the native allowed margin while the visible viewport extends beyond map bounds when zooming out.
- Terrain culling ranges are clamped to map tile dimensions, but this does not by itself establish that all screen-edge pixels are filled by terrain/background.

This is a second zoom-out risk, separate from actor coverage: zoom-out may expose outside-map edges/void or incomplete edge composition, depending on the map's layers and background.

### Combined zoom-out constraints

Before allowing zoom below native 1.0, two systems need verification or mitigation:

1. **Actor coverage:** render-visible actors are filtered by fixed player-relative candidate ranges, independent of zoom.
2. **Map edges:** native center clamp is not viewport-aware; zoom-out expands the visible footprint past the allowed camera-center margin.

Potential solutions to investigate later:
- Calculate viewport-aware camera-center bounds from current zoom, viewport dimensions, map dimensions, and map metadata; preserve map-specific native boundary semantics.
- Keep a conservative zoom-out minimum until far-actor rendering and edge behavior are tested.
- Where a map is too small to satisfy viewport-aware bounds, decide whether to allow map-edge exposure, clamp zoom, or use a map-specific policy.

No implementation or runtime test has been performed.
