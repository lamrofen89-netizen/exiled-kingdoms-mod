

## Follow-up audit: camera drag bounds are center/tile bounds, not viewport bounds (2026-11-25)

Current renderer direct camera translation methods `a(II)V` and `b(II)V` construct a candidate camera position and call private `a(Vector3)Z` before applying the translation. That helper converts the candidate camera position to map coordinates and rejects positions whose converted tile coordinate is outside the map's coordinate limits. It does not inspect camera.viewportWidth/Height or camera.zoom.

Thus there are multiple independent camera-boundary mechanisms:
- normal follow clamp: fixed map-config margin (96 Android baseline, with unresolved semantic gate);
- drag/pan guard: candidate camera center must map inside map tile coordinates;
- terrain culling: camera viewport × zoom, then isometric tile-range padding and map clamping.

None of these direct boundary checks is viewport-half-extent-aware. A future zoom controller should not assume changing zoom automatically changes either follow clamp or drag guard.

### Nominal viewport vs actor-range comparison (orientation caveat)

Using the raw OrthographicCamera viewport dimensions as a simple nominal comparison, not a precise world-axis culling extent:
- Current 600×338 viewport at zoom 1.0 has nominal half-width 300, slightly larger than the ordinary 288 actor candidate threshold; at 1.5 it is 450.
- Hybrid 533×300 viewport at zoom 1.0 has nominal half-width 266.5; at 1.5 it is 399.75.
- Because camera orientation/up-vector and isometric conversion affect the actual culling rectangle in world/map coordinates, these arithmetic values are not a direct runtime threshold prediction. They illustrate the independent scale mismatch only.

- **2026-11-25 follow-up:** Verified current drag/pan guard uses map tile-coordinate bounds only, without viewport or zoom-aware extents.
