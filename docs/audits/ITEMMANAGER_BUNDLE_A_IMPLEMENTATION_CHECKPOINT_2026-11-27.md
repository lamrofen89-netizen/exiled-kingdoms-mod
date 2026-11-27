# ItemManager Bundle A implementation checkpoint — revision 3 — 2026-11-27

## Baseline
- Source: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Local checkpoint, not installable/final Bundle A.
- No Smali assembly, DEX/APK build, installation, or runtime tests.

## Eight changed Smali files
- `ItemStatusManager.smali`
- `ItemOwnerRegistry.smali`
- `ItemOwnerMigration.smali`
- `ContainerIdentitySeed.smali`
- `ItemManagerPersistence.smali`
- `ItemManagerLifecycleDiagnostic.smali`
- `ItemManagerTraceDiagnostic.smali`
- `ForgeTooltipDiagnostic.smali`

## Implementation
- Public Registry read/bind/cleanup/reset descriptors retained; wrappers forward M-first to synchronized ItemStatusManager facades.
- Registry internal methods are short R synchronized regions and only called through M-first paths.
- Bind: Verify probe outside M/R; M owner lookup; migration under M without Mi; install binding under R after migration.
- Migration preserves RAW absent no-op, canonical absent map-reference move, canonical-present missing-slot merge, canonical collision wins.
- Cleanup: clearOwner preserves Items bindings; **clearOwner uses lookup-only helper and does not create a token for a missing owner**; unbind detaches requested binding and clears canonical state only when last exact-token binding is gone; clearOwnerType snapshots tokens, clears/removes per-token, then detaches type bindings including orphan bindings; reset is Registry-only.
- Seed public APIs route through M, internal cache operations subordinate S.
- Persistence public capture/restore route through M. Capture status HashMaps are copied to detached RecordData maps. Restore policy for null/legacy/unknown remains Bundle B.
- LifecycleDiagnostic and Trace logSlot public entry points are M-first; diagnostic file I/O and physical reads remain under M/T as a latency limitation, not a reverse-lock edge.
- Dormant ForgeTooltipDiagnostic had zero direct callsites; synchronized modifier removed from logSelection to eliminate dormant F→M lock edge before activation.

## Validation
- Static checker v3: 88 targeted methods, 0 errors for register bounds, p-register bounds, literal ranges, wide pairs, invoke word counts, labels/branch targets and duplicate methods. Not a Smali assembler.
- Facade acceptance: 32 checks PASS.
- Cleanup semantics model: 13 checks PASS.
- Migration/persistence interleaving suite: 24 tests PASS after replacing capture-alias expectation with detached-copy expectation.
- Internal API caller matrix: 17 entries, 0 mismatches.
- ZIP integrity PASS.
- Checkpoint ZIP SHA-256: `00c8db808f3beeffcb3e4d9d3ba7ef0be06b135480f28ca54a74edc699d53e8c`.

## Remaining
- Final caller/lock review and diagnostic I/O scope decision.
- Run checker/models once more on final merged source.
- Produce one final Bundle A patch ZIP containing only changed/new Smali files.
- User's Apktool build is mandatory before runtime smoke tests.
