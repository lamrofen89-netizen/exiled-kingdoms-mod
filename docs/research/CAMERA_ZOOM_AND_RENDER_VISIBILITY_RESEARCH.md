

## Follow-up audit: native sprite buckets and potential far-render hook (2026-11-25)

### Exact native bucket insertion

Current isometric renderer `Le/a/c/a;` method `a(ArrayList)` rebuilds the native sprite buckets:

- It refreshes on the existing visibility cadence.
- It clears the `96 × 96` bucket grid.
- Mobile admission uses threshold **0x120 = 288** world units per axis.
- Alternate/desktop admission uses **0x1C0 = 448** world units per axis.
- Accepted sprites are placed in `n` (near/accepted list) and into a bucket using `x+8` and `y-24`, divided by **32**.
- Bucket coordinates are clamped to **0..95**.
- Native admission resets `visibleToPlayer=false`; native draw sets it true.

The actor admission condition is strict per-axis (`abs(dx)<range AND abs(dy)<range`), not radial distance.

### Bucket draw method

The private `a(II)V` bucket draw method:
1. Draws any tile/bucket map light through the map-light bucket helper.
2. Iterates the native actor bucket.
3. For each non-null sprite, writes `visibleToPlayer=true`.
4. Calls `MapSprite.a(Batch)`.

This method is called from more than one rendering branch in the isometric renderer. Therefore a far-render extension cannot blindly draw a far bucket every time the native bucket method is invoked without checking whether it would duplicate actors across layer/render passes.

### Hook candidate and unresolved ordering

A render-only far bucket structure using the same 96×96 / 32-unit coordinates is still the strongest candidate for map-order integration, because it could draw far actors near their native tile bucket rather than in one late screen-wide pass.

However, this audit has **not** yet established:
- which of the bucket-method call sites are the authoritative actor-depth pass versus repeated layer/conditional passes;
- whether far actors can safely be drawn before, after, or interleaved with native actors in each tile bucket;
- how to ensure a far sprite is drawn once per frame when the same tile bucket may be invoked from multiple branches;
- whether existing actor-specific drawing side effects (particles, highlights, labels, effects) are acceptable for render-only distant actors.

The next source audit should map each `a(II)V` call site to its enclosing render branch and identify a single-pass actor draw path. Until then, the render-only far actor mechanism remains an architectural candidate, not an implementation-ready hook.
