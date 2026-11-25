

## Follow-up audit: bucket call-site layer mapping (2026-11-25)

Additional source tracing of current renderer method `Le/a/c/a;->e()V` clarifies call site A:

- The method iterates tiled-map layers and reads each layer name.
- It computes `v16` from `layerName.contains("objects")`.
- Call site A (~1607) is gated by `v16 && v4 && !v5`, so **the objects-layer condition is directly confirmed** for this bucket call.
- Layer-specific padding/bands are also computed earlier in the loop: roofs, scenery, bridge, and objects each use different tile traversal margins.

Call site B (~2181):
- The local register `v8` has been reused by this point in the large method, so its value at the call is not the earlier `scenery` layer-name boolean.
- It is a Boolean derived from the later tile/render condition, then gated by `v4 && !v5`.
- The exact semantic source of that Boolean and the render branch identity remain unresolved. It must not be labeled “scenery pass” from the earlier register assignment.

This is a useful correction: call site A is specifically tied to the **objects** map layer; call site B remains semantically unresolved. A safe far-actor injection point is still not established.
