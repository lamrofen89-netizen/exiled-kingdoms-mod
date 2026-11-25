

## Follow-up audit: zoom-dependent tile traversal versus actor visibility (2026-11-25)

In the current isometric renderer main tile traversal `Le/a/c/a;->e()V`, the per-tile processing optimization checks camera zoom:

- When native camera zoom is exactly **1.0**, a tile can be skipped by a player-relative Manhattan-distance condition (sum of absolute tile-coordinate differences must be below **12**), unless other branch conditions force processing.
- When camera zoom is **not 1.0**, this distance optimization is bypassed, so the renderer processes the expanded tile traversal region determined earlier by camera/terrain view bounds.
- This is evidence that the tile/render traversal already has a zoom-aware expansion path; zoom does not simply rely on the native 12-tile player-neighborhood shortcut.

Important distinction:
- This condition affects per-tile traversal/render processing.
- The actor bucket admission method remains the separately audited fixed player-relative 288/448 world-unit filter.
- Therefore the renderer can process more map tiles after zoom changes while still having an actor-list coverage gap. This reinforces the need for a render-only actor range rather than widening tile processing or shared visibility flags.

The traversal condition is directly confirmed in current Smali; the exact relationship between its expanded tile range and camera viewport corners is still not fully geometrically proven.
