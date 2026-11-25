

## Follow-up audit: bucket render call sites and actor draw behavior (2026-11-25)

### Bucket method is actor-only after map-light handling

Current private bucket draw method `Le/a/c/a;->a(II)V`:
- draws bucket-specific map lighting first, if present;
- iterates the native actor bucket;
- writes `MapSprite.visibleToPlayer=true`;
- calls each actor's normal `MapSprite.a(Batch)` draw method.

### Two call sites are confirmed in the main renderer method

Both calls are in `Le/a/c/a;->e()V` and use the same tile coordinates:

1. Around current Smali line 1607: within the main tile/layer traversal and conditional path, before the remainder of the per-tile render logic.
2. Around current Smali line 2181: near the end of another conditional per-tile path, after a tile texture draw.

The two calls are not proven to be duplicate passes over the exact same set of tiles: their surrounding conditions differ (the branch flags and layer/render conditions). A render-only far actor drawn inside this private method could therefore be drawn more than once on a frame or in more than one render branch. This rules out using the method as a blind far-actor injection point without per-frame/per-actor deduplication and a deeper call-site branch audit.

### Normal actor drawing is not a trivial texture-only operation

- `StaticNPC.a(Batch)` resolves its sprite region (lazy sprite-index initialization), then draws the texture region at actor world coordinates.
- `Character.a(Batch)` contains more than the base sprite: level/floor-dependent shadow rendering and color changes, global color/lighting interactions, and additional sprite/render-state logic continue after the base draw. It uses renderer color state and restores/changes Batch color through the renderer's color helper.
- Therefore calling the normal actor draw method for far actors may reproduce important appearance, but could also execute visual state side effects. It must be validated by actor type and by frame/render branch.

### Hook decision

The private bucket method remains a possible map-order integration point, but **not yet safe for direct far-actor injection**. Next audit:
- label the two call sites' enclosing render conditions precisely;
- map their layer/tile traversal and determine which one is the canonical actor depth pass;
- determine if a separate render-only pass can be inserted once per frame at a safe depth point;
- identify actor subclasses beyond Character and StaticNPC and whether their normal draw methods are side-effect safe.

No implementation or runtime test has been performed.
