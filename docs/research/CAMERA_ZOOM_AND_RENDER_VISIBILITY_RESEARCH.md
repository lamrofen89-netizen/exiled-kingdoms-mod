

## Follow-up audit: renderer-only far actors can preserve gameplay visibility if drawn without the shared flag (2026-11-25)

### Direct current source facts

- The current bucket draw method `Le/a/c/a;->a(II)V` iterates sprites in the tile bucket, writes `MapSprite.visibleToPlayer = true`, then calls `MapSprite.a(Batch)`.
- The concrete `Character.a(Batch)` draw method was inspected. It does not read `visibleToPlayer` as a precondition for drawing; the renderer invokes the draw method directly.
- The shared `visibleToPlayer` field has gameplay consumers (previous audit), so a far-only actor should not pass through the current flag-setting bucket path unchanged.

### Candidate renderer-only path (not approved for implementation)

A source-supported design candidate is:
1. Build a separate far-actor candidate/list from the dynamic NPC collection, optionally filtered through the existing faction hostility predicate after exact classification/testing.
2. Exclude actors already admitted to the near-visible list to avoid duplicate draw.
3. Assign far actors to the existing 96×96/32-unit map-coordinate buckets (or a compatible render-only bucket structure).
4. Draw far actors through the normal map/tile bucket iteration to preserve approximate map draw ordering.
5. Call their `MapSprite.a(Batch)` draw method without writing `visibleToPlayer=true`; keep gameplay visibility state unchanged.
6. Rebuild at the existing or separately tuned refresh interval, while ensuring membership changes when zoom/camera range changes.

### Why direct "draw all far NPCs after terrain" is less attractive

Drawing a far actor list in a single pass after terrain would bypass the current tile/bucket ordering. Actors could appear in front of or behind scenery/near actors incorrectly. Bucket integration or another map-order-aware pass is preferable, but exact insertion/hook points must be mapped.

### Compatibility/performance caveats

- The candidate NPC list is dynamic and can contain hostile actors, neutral NPCs, companions and summons. A hostile filter needs runtime validation.
- Near/far overlap must be identity-safe; no actor may be drawn twice.
- The shared bucket grid is clamped to 0..95 and uses 32-unit cells; stress-test map coordinate boundaries.
- Drawing far actors without changing `visibleToPlayer` preserves the known shared gameplay visibility state, but any other render-side actor state/tint/animation effects still require review.

This is a design candidate only. No helper class, hook, or patch has been created.

- **2026-11-25 follow-up:** Verified direct MapSprite draw does not require the shared visibility flag; documented a bucket-ordered render-only far-actor path that avoids mutating gameplay visibility.
