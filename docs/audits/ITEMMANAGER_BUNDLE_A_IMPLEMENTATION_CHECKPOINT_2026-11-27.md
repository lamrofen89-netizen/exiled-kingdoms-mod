# ItemManager Bundle A implementation checkpoint — 2026-11-27

## Baseline
- Source archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- This is an implementation checkpoint, not an installable final Bundle A patch.
- No Apktool build, DEX assembly, installation, or in-game test has been performed.

## Implemented locally
Changed Smali files in the checkpoint ZIP:
- `ItemStatusManager.smali`
- `ItemOwnerRegistry.smali`
- `ItemOwnerMigration.smali`
- `ContainerIdentitySeed.smali`
- `ItemManagerPersistence.smali`
- `ItemManagerLifecycleDiagnostic.smali`
- `ItemManagerTraceDiagnostic.smali`

### Registry M-first public facades
Public descriptors retained; public wrappers are no longer synchronized on Registry R. They forward to static synchronized ItemStatusManager M facades:
- `getOwner` / lookup-or-create
- `resolveOwner`
- `findBoundObject`
- `bindItems`
- `clearOwner`
- `unbindItems`
- `clearOwnerType`
- `resetForNewGame`

Internal Registry methods retain short R synchronized regions and are called through M-first paths.

### Bind and migration
- `bindItems` public wrapper runs Verify probe before entering M.
- Manager order: M → Registry owner lookup (R) → R release → migration under M → Registry binding install (R).
- `ItemOwnerMigration.migrate` public descriptor is retained as M-forwarding wrapper; source implementation is now `migrateLocked`, non-synchronized on Mi.
- RAW absent remains no-op; canonical absent moves legacy map reference; canonical present copies missing slot records; canonical wins collisions.
- Binding is installed after migration.

### Cleanup facades
- `clearOwner`: canonical clear then exact-token owner-key removal; Items bindings remain.
- `unbindItems`: validates exact object/type/id and detaches binding first; canonical clear and exact key removal only when no other binding references the token.
- `clearOwnerType`: snapshots matching owner tokens, clears and exact-removes sequentially, then detaches matching-type bindings including orphan bindings. Partial-progress semantics are preserved.
- `resetForNewGame`: Registry-only maps reset through M. Full canonical lifecycle reset remains Bundle B.

### Seed and persistence
- Seed/clear public APIs forward to M; internal seed/cache methods use subordinate S. Seed resolves owner through R-internal method rather than public M wrapper.
- Persistence capture/restore public descriptors forward to M; internal methods no longer hold independent P monitor over canonical data.
- Capture now copies each status HashMap into detached RecordData rather than retaining the canonical status-map reference.
- Restore semantics for null/legacy/unknown version are not changed here; clean baseline reset is Bundle B.

### Diagnostics
- Lifecycle diagnostic public dump forwards to M-gated internal dump, so direct canonical and Registry map traversal is serialized. File I/O still occurs while M is held; latency remains a known limitation.
- Trace `logSlot` public wrapper forwards M-first to synchronized T internal method. This removes the active T→M inversion; output and physical reads still occur under M/T and are not detached yet.
- Verify probe moved outside M/R on bind.
- Dormant ForgeTooltipDiagnostic has zero direct callsites in the baseline; redesign before activation.

## Validation
- Static checker v2: 85 targeted methods, 0 errors for registers, p-register bounds, invoke word counts, labels/branch targets, duplicate methods. It is not a Smali assembler.
- Facade acceptance: 32 assertions PASS.
- Cleanup semantics model: 12 checks PASS.
- Existing migration/persistence interleaving model: 24 tests PASS before the capture-alias behavior was changed; its alias-specific assertion must be updated to the new detached-copy behavior before rerunning as a full suite.
- ZIP integrity PASS.
- Checkpoint ZIP SHA-256: `28f9a84fdb3b5a77c68a670f3045666e3ffa6833a8e801e0f8e2afceb2a17160`.

## Remaining Bundle A work
1. Review/reconcile diagnostic snapshots and file-I/O scope.
2. Verify all public/internal caller paths and monitor context against the merged source.
3. Run the upgraded checker and focused models after every final adjustment.
4. Assemble one final patch ZIP containing only changed/new Smali files.
5. User runs Apktool build; only then proceed to runtime smoke tests.

## Current status
Implementation is progressing. This checkpoint is not installable and should not be used as a standalone patch.
