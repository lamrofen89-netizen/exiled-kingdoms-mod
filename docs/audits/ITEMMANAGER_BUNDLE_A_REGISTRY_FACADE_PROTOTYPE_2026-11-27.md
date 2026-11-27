# ItemManager Bundle A — Registry Facade Prototype (2026-11-27)

## Why
Item identity must remain stable across Hero/Companion inventory, equipment, quickbar, ground loot, exchange/transfer, persistence, and recovery. Bundle A's goal is to reduce lock-order hazards while preserving owner-token identity and existing API callsites.

## Baseline confirmation
Source archive: `EK ENB 3.0_src(5).zip`
SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

Registry API inventory:
- `getOwner`
- `bindItems`
- `resolveOwner`
- `findBoundObject`
- `clearOwner`
- `resetForNewGame`
- `unbindItems`
- `clearOwnerType`

Scan across the archive found 70 direct Registry invocations: resolveOwner 34, bindItems 26, unbindItems 3, getOwner 2, clearOwner 2, resetForNewGame 1, clearOwnerType 1, findBoundObject 1. Several callsites are unsynchronized; API signatures must remain stable.

## Prototype architecture (not yet released)
A Python-generated scratch prototype was created locally:
- Existing Registry implementations renamed to private static Core methods.
- Public Registry signatures become thin delegates to synchronized facade methods in ItemStatusManager.
- ItemStatusManager facade methods acquire the canonical Manager monitor, then call Registry Core.
- Existing Manager methods calling public Registry facades re-enter the Manager monitor safely in principle, subject to Smali/build validation.

Structural prototype checks:
- Registry: 18 methods, no duplicate method headers.
- Manager: 35 methods, no duplicate method headers.
- All 8 public facade signatures, private Core signatures, and Manager synchronized facade signatures were found and aligned.
- This is a structural prototype only; no Apktool build or runtime test performed.
- Scratch files are not yet a release patch and have not been assembled into a ZIP.

## Critical remaining blocker
`ItemManagerLifecycleDiagnostic.dump` directly traverses Registry `owners` and `itemsOwners` and Manager `owners`. It currently logs live map/token/record/status objects and samples physical Items slots during traversal. It must be redesigned around detached snapshots before the Registry lock-domain transition is considered complete.

Direct Registry map access outside Registry was found in:
- `ItemManagerLifecycleDiagnostic.smali`

No other direct Registry map accesses were found in the scanned archive.

## Next steps
1. Review generated facade/Core Smali with register/descriptor checks and Apktool-compatible syntax checks.
2. Rework LifecycleDiagnostic into detached snapshot capture and post-capture output/physical reads.
3. Audit Migration, Seed, Persistence, Trace, and ForgeTooltip for remaining lock edges.
4. Preserve the established cleanup failure/partial-progress semantics.
5. Produce changed-file patch ZIP only after full Bundle A static gate.
6. Do not claim build or runtime validation without actually performing those steps.
