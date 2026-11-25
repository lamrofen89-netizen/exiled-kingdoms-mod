

## Follow-up audit: hostile faction predicate and render bucket branch conditions (2026-11-25)

### Hostility predicate: what it actually tests

Current `GameObject.i()Z` is not a monster classifier. It calls `WorldFactions.a(worldfactions, WorldFaction.a)`, where `WorldFaction.a` is the initialized faction identifier **100**.

The `WorldFactions.a([ILjava/lang/Integer;)Z` implementation checks at most the first two faction IDs in the supplied array against the target faction. This supports interpreting `GameObject.i()` as a faction-based hostility/predicate against faction 100, but it does not establish “is monster”:
- dynamic NPCs include non-monster characters and companions;
- faction assignment is rules/map driven;
- this predicate alone cannot safely classify every monster or exclude every non-monster without runtime and rules-level validation.

Candidate far-render filtering may use this hostility predicate as one criterion, but must separately validate NPC type/category and verify intended faction semantics before treating the result as “hostile monsters only.”

### Render call-site branch conditions: partial exact mapping

Both actor bucket draw calls are in `Le/a/c/a;->e()V`, invoked with current tile bucket coordinates `(v12,v9)`.

Call site A (~1607):
- Requires branch flag `v16` true, render condition `v4` true, and `v5` false.
- Calls actor bucket draw, then proceeds into another conditional tile/layer operation.
- The surrounding render logic includes additional conditions for renderer field `B` and map/tile state.

Call site B (~2181):
- Requires Boolean branch `v8` true, `v4` true, and `v5` false.
- Appears after a tile texture Batch.draw call in this branch.
- Then jumps to the next tile-loop path.

The two sites share the `v4 && !v5` gate but have different outer flags (`v16` versus Boolean `v8`) and different surrounding render operations. This is not yet a complete semantic mapping of those obfuscated flags to layer names or a canonical pass. It remains unsafe to inject far actors directly at either site without frame/tile deduplication and a full branch/layer analysis.

### Research next steps

1. Map `v16`, `v4`, `v5`, and `v8` back to their initialization/loop semantics and tile/layer branch identities.
2. Identify a once-per-frame render location after camera/tile setup but at a depth/order-compatible point.
3. Audit NPC subclasses/category fields and spawn rules to separate monsters from friendly/neutral dynamic NPCs; validate hostile predicate 100 against actual game faction data.
4. Establish conservative zoom-out bound from actor coverage and map-edge constraints, or prove the render-only far pass can cover the viewport.

No code changes or runtime tests have been performed.
