

## Follow-up audit: exact current camera-boundary gate semantics (2026-11-25)

### Correction to the earlier simplified wording

The current renderer's fixed-margin clamp is **not yet proven to be an outdoor-only clamp**. It is gated by:
- the renderer's frame-mode branch (the normal camera-follow path),
- the map/level state check,
- Player/state conditions,
- and map configuration boolean `Le/a/c/b;->j:Z`.

The map configuration loader assigns `j` based on the **presence of an `outdoor` metadata key**: when that key is present, `j` is set false; when absent, it is set true. The camera clamp block executes only when `j` is true. The exact semantic meaning of the `outdoor` metadata key and the surrounding level-state check must be fully traced before describing this clamp as outdoor/indoor behavior.

Therefore, previous tables' wording "outdoor center clamp" should be treated as provisional shorthand. The verified statement is: **fixed-margin clamp is conditionally applied under the current renderer's map-config/state gate; zoom and viewport size are not part of its margin calculation.**

Hybrid uses a separately named `GameMap.outdoor` boolean in its camera-follow clamp. Its condition is explicit in the Hybrid source. The current obfuscated map-config gate is not yet confidently mapped to that exact semantic.

- **2026-11-25 follow-up:** Corrected the interpretation boundary: current camera clamp is fixed-margin but its exact map/config gate is not yet semantically resolved; it must not be called outdoor-only without further tracing.
