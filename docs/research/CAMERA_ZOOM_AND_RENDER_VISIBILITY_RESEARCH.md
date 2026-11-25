

## Follow-up audit: isometric terrain tile bounds and actor bucket draw range (2026-11-25)

### Current active source: terrain culling is not a single fixed padding value

Directly inspected `Le/a/c/a;->e()V`:
- Reads the parent renderer's camera-derived view rectangle.
- Converts rectangle corners through the isometric coordinate conversion.
- Calculates base tile row/column bounds.
- Adds base **2-tile padding** to relevant bounds.
- Applies layer-specific additional padding based on layer-name categories (`roofs`, `scenery`, `bridge`, `objects`), because art can extend beyond its nominal tile.
- Under the separate current static platform/config flag `ExiledKingdoms.h`, additional padding is added to those layer bounds.
- Clamps the final ranges to map dimensions before drawing.

This means the terrain renderer already scales its selected tile window with camera zoom and then applies additional art-safety bands. It is not appropriate to blindly add a global terrain multiplier before checking whether a specific zoom level exposes a missing layer band.

### Actor bucket drawing is constrained by the terrain-selected tile window

The same renderer maintains a 96×96 bucket grid with 32-world-unit cells. The visible candidate list is filtered by player-relative distance first; admitted candidates are assigned to buckets by map coordinates. During terrain rendering, bucket draw calls are made for tile/range cells selected by the camera-derived tile bounds. A sprite therefore needs both:
1. to pass the independent Player-relative candidate-range filter and be admitted into a bucket;
2. to have its bucket fall within the renderer's current tile-range draw loop.

The two gates are independent. A larger terrain view does not admit actors outside the near list; a larger actor candidate range does not force buckets outside the camera-derived tile loop to draw.

### Hybrid source

Hybrid's `GameMapRenderer.renderMap()` similarly converts the camera-derived parent view bounds to isometric tile ranges, applies layer-dependent bands/offsets, and clamps ranges to map dimensions. Its actor visibility update is a separate 288/448 candidate filter and bucket assignment.

### Implication

A future zoom feature should **not** initially alter terrain padding. First validate that the camera-derived tile bounds and existing layer bands cover the zoomed viewport correctly. The likely independent bottleneck is actor admission to the visible list. If runtime tests reveal clipped tall scenery/roofs at particular zoom levels, investigate that specific layer's bounds rather than globally expanding all terrain ranges.

- **2026-11-25 follow-up:** Verified current isometric terrain layer bands, base padding/clamps, and two-stage actor visibility (candidate-range admission plus camera/tile bucket draw bounds).
