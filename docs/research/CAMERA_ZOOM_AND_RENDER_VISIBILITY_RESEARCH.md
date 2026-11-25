

## Hybrid comparison: camera-boundary policy (2026-11-25)

The inspected Hybrid renderer target-selection path also clamps the **camera center** to map pixel bounds using a configurable margin, and only applies this clamp when `GameMap.outdoor=true`.

- Hybrid margin defaults to 96 and has platform/viewport branches that raise it (128/160).
- It does not use the camera viewport half-extents or current zoom in this target clamp.
- Therefore the same viewport-overrun risk exists in Hybrid if zoom-out is introduced/allowed; the outdoor flag and margin are not a viewport-aware zoom boundary solution.
- Current renderer uses its map-config boolean `j` for the clamp, with margin `k`; metadata loader behavior differs from Hybrid's explicit `outdoor` property. Do not port the Hybrid clamp policy blindly.

The Hybrid comparison confirms this is a shared architectural limitation rather than evidence that Hybrid already solves zoom-out edge clipping.
