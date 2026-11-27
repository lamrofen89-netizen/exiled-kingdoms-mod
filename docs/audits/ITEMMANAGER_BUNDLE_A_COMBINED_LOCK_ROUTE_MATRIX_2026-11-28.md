# ItemManager Bundle A — Combined lock route matrix (2026-11-28)

## Artifact reviewed
Combined scratch: `ItemManager_BundleA_COMBINED_scratch_v2_20261128.zip`
SHA-256: `b0f41b2994a1d4fd15a562c5549287f0fefab10c1d87a2f255b7ed324fa4f8a7`
Baseline SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Integrated routes
- Registry external APIs -> ItemStatusManager synchronized facade (M) -> Registry Core.
- Seed external APIs -> ItemStatusManager synchronized facade (M) -> Seed Core.
- Migration public API -> ItemStatusManager synchronized facade (M) -> Migration Core.
- Trace logSlot public API -> ItemStatusManager synchronized facade (M) -> Trace logSlotCore (T).
- Forge logSelection public API -> ItemStatusManager synchronized facade (M) -> Forge Core (Forge lock removed).
- Persistence restore's Seed cache clear now uses Manager facade.

## Verified callsite counts from baseline overlay
- Registry resolveOwner: 34 direct calls remain source-compatible; facade redirects all.
- Registry bindItems: 26 direct calls; facade redirects all.
- Migration.migrate: 1 call, Registry bindItemsCore.
- Seed.seed: no direct legacy calls remain in combined overlay; external callsites switched to facade.
- Seed.clearSeeded: no direct legacy calls remain in combined overlay; reset/restore callsites switched to facade.
- Trace logSlot: 86 direct callsites remain source-compatible; facade redirects all.
- Forge logSelection: 0 direct callsites in baseline.
- Persistence.capture/restore: 1 each, ItemManagerSaveBridge.

## Remaining synchronization domains
- ItemStatusManager class monitor (M): canonical intended domain.
- Trace monitor (T): still exists for beginOperation/endOperation/isOperationActive and synchronized logSlotCore. The routed logSlot path acquires M before T. Trace operation markers do not acquire M and do not traverse canonical maps.
- Persistence monitor (P): capture and restore remain synchronized and still acquire Manager/Registry/Seed paths in the combined scratch. This is the next lock/snapshot redesign target.
- LifecycleDiagnostic and OwnerMigrationDiagnostic: live map traversals, no detached snapshots yet.

## Lifecycle dump callsites
Baseline direct calls are found in GameLevelData, GameData, Serializer, and Persistence capture/restore. The callsite scan does not identify a unified canonical-gate guarantee for all of them. Therefore LifecycleDiagnostic must be converted to a Manager facade + detached snapshot before coherent reporting can be claimed.

## Conclusion
The combined facade transformation removes Registry, Seed, Migration, and Forge as independent monitors; routes Trace logSlot M-first; but does not complete the architecture. Persistence P and unsynchronized diagnostics remain open risks. No Apktool build/runtime validation.
