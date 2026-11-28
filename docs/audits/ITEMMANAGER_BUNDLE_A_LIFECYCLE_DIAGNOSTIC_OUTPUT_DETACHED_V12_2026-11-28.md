# ItemManager Bundle A — LifecycleDiagnostic output-detached v12 scratch (2026-11-28)

## Artifact
- `ItemManager_BundleA_COMBINED_scratch_v12_20261128.zip`
- SHA-256: `4fbe78df93a3c6ec7daa8203748381f37544b351959e5b89afac6a8603118d5e`
- ZIP CRC: PASS.
- Changed-only entries: `ItemManagerLifecycleDiagnostic.smali`, `ItemStatusManager.smali`, README.
- Overlay is based on v11 scratch, not a release patch.

## Implemented
- Lifecycle public `dump(String)` obtains a detached `ArrayList<String>` through synchronized Manager capture.
- The Manager capture facade holds M while canonical maps are traversed and while detached diagnostic strings are formatted.
- Record/status fields and owner identity/type/id are emitted as strings. No live ItemRecord or ItemStatus references leave the capture method.
- Logging/file output happens after the synchronized Manager facade returns.
- Existing Manager `dumpItemManagerLifecycle(String)V` descriptor remains as an unsynchronized compatibility forwarder.
- New Manager facade: `captureItemManagerLifecycle(String)Ljava/util/ArrayList;`.

## Lock and consistency boundary
This is a conservative first iteration: physical `Items.e(slot)` sampling and StringBuilder formatting still occur under M. It removes diagnostic output/I/O from the lock but does not yet move physical reads or all formatting out. The canonical and physical data are therefore sampled in the same lock interval, preserving current correlation. Next iteration may separate physical sampling into a post-lock worklist, but would introduce a documented time gap and must preserve identity hashes.

## Static validation
- LifecycleDiagnostic: 4 methods, 0 register/p-register/label/branch errors.
- ItemStatusManager: 49 methods, 0 register/p-register/label/branch errors in targeted checker.
- LifecycleDiagnostic invoke-word check: 0 errors.
- ZIP CRC: PASS.
- Manager facade route manually verified.
- No Smali assembly, Apktool build, installation or runtime test.

## Acceptance
v12 is scratch-only. It is not a final patch. User-side assembly/build and runtime smoke test are still required. Focus tests: diagnostic before/after new game, load/save, owner binding, empty canonical owner, record/status preservation, output completeness, and confirm logger I/O occurs outside M.
