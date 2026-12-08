# WeaponFX module audit — 2026-12-08

## Scope and baseline

- Source archive: `EK ENB 3.0_src.zip`
- SHA-256: `c5f5346142de5aaefad65b4cd49b2e740c8e3dd8f1a30246142e5ada2a89b48e`
- ZIP integrity: PASS
- Runtime package: 43 Smali classes
- Audit type: static source inspection and call-path review. No runtime profiler or APK build was run.

## Decision: one global switch

`WeaponEnchantmentFXSettings.load()` reads `ek_weapon_fx/master_enabled`, caches the result, and mirrors it to `WeaponEnchantmentFXSmaliRuntime.masterEnabled`.

The old `fireEnabled` field had no separate settings preference. It duplicated the global gate in the Fire runtime and was also used as a broad gate in the generic, legacy weapon, and Shortbow renderers. That created inconsistent behavior where Cold/Shock/Poison had special bypasses.

The patch removes `fireEnabled` completely. `masterEnabled` is the only global enable/disable switch. Individual `fireRequested`, `coldRequested`, `shockRequested`, and `poisonRequested` flags continue to select their own visual paths. Future Spirit/Decay flags should follow the same model.

`WeaponFXLayerProbe.inspect()` now checks the cached master setting immediately after resetting per-frame request flags, avoiding sprite and asset resolution while the module is disabled.

A constant zweihander composite key was changed from a per-call `StringBuilder` construction to `const-string`.

## Static verification of patch

- No `fireEnabled` references remain in the full Smali tree after overlaying the patch.
- No duplicate labels or unresolved branch labels in changed classes.
- `.locals` declarations were not changed.
- ZIP CRC: PASS.
- Apktool assembly, DEX verification, APK build/install and in-game testing were not performed.

## Optimization findings

### P1 — repeated key construction and synchronized mask lookups

`WeaponFXMaskTransform.getPoints()` is `static synchronized` and is reached from the generic renderer's draw path. Each call builds a composite cache-key String with `StringBuilder`, performs a `HashMap` lookup, and returns the cached transformed point array on a hit. Thus even a cache hit still incurs monitor contention and temporary key allocations.

`WeaponFXGenericMaskCache.getOpaquePoints()` has the same general shape: synchronized access and a newly built key string on every lookup. The expensive 140×140 bit scan and point-array allocation occur only on a cache miss, which is good; the repeated lookup overhead remains.

Recommendation: benchmark first, then consider a render-thread-confined fast path or a compact structured key. Do not remove synchronization until all call sites are proven to run on the LibGDX render thread.

### P1 — cache growth policy is inconsistent

`WeaponFXMaskTransform.transformedCache` clears the entire map at 256 entries. This can cause a burst of repeated transforms after the threshold is crossed.

`WeaponFXGenericMaskCache.dataCache` and `pointCache` have no visible size bound in the inspected implementation. `pointCache` may retain arrays for many mask/frame combinations over a long session.

Recommendation: use a bounded cache with predictable eviction, ideally aligned between raw mask data, decoded points and transformed points. Keep active weapon frames hot. Measure memory before selecting a limit.

### P1 — repeated asset-key work in the per-frame probe

`WeaponFXAssetResolver.resolve()` builds composite keys and validates the sprite slot against `AnimationLoader.a`. The generic draw path also derives the WFXM path with `substring`/`concat` and passes it through `WeaponFXTemplateResolver`.

The fixed zweihander key allocation was removed in this patch. Generic weapon resolution still performs repeated string work.

Recommendation: introduce a narrowly scoped last-resolution cache keyed by actor identity, sprite slot/index, gender and current mainhand/offhand identifiers. Invalidate when equipment or sprite index changes. Do not cache by actor alone.

### P2 — particle rendering draw-call budget

Poison's draw path can render up to 36 mask-core pixels plus its active particle pool (108 slots are scanned each pass). Each visible pixel is an individual `Batch.draw` call. The pool avoids per-particle object creation, which is good, but the draw-call count can still be substantial.

Cold and Shock also use pixel/arc primitives and should be measured separately.

Recommendation: instrument active particle count and actual `Batch.draw` count before changing visual density. If needed, use an active-count/compact iteration strategy or a carefully tuned visual budget. Preserve the accepted Poison appearance.

### P2 — diagnostic and geometry paths

Some diagnostic helpers build large `StringBuilder` messages. Most are guarded by one-shot diagnostic masks/flags, so they are not automatically per-frame hot spots. Keep them out of release hot paths where possible, but do not spend effort removing one-time diagnostics before measuring actual rendering costs.

### P2 — dynamic-light update paths

Fire, Cold, Shock bow/arc and Poison have separate light lifecycle/update logic. PointLight construction is expected to be infrequent, but per-frame light updates and timer ticks need profiling. Keep the RayHandler disposal hooks effect-specific; do not replace them with a broad reset that invalidates a live handler.

## Recommended optimization order

1. Add lightweight counters/timing around mask lookup, asset resolution, particle draw count and light update cost.
2. Optimize per-frame key construction and cache lookups without changing particle visuals.
3. Put explicit, coordinated bounds on mask caches.
4. Profile Batch.draw count before changing particle counts or merging draw operations.
5. Only then consider consolidating duplicate Shortbow cache paths or shared effect helpers.

## Compatibility constraints

- Keep `masterEnabled` as the sole global switch.
- Do not change accepted Fire, Cold, Shock or Poison visual behavior during cache refactoring.
- Preserve the Poison-specific `RayHandler.dispose()` reset.
- Preserve Shock's separate arc-light cleanup and dynamic-light reset order.
- Spirit and Decay must use independent effect flags/runtimes and must not introduce another global enable switch.
