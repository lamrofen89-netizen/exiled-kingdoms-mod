# ItemManager Bundle A Public Read Facade Audit — 2026-11-27

## Baseline
Exact scan against `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Caller counts
- `getOwner(String,String)`: 2 direct callers — Registry.bindItems and ItemManagerPersistence.restore.
- `resolveOwner(Object)`: 26 direct callers — ItemStatusManager canonical methods, bridges, debug logging, seed, TraceDiagnostic, ForgeTooltipDiagnostic.
- `findBoundObject(Object,int)`: 1 direct caller — ItemManagerPhysicalResolver.getPhysicalItemId.

**Correction:** `getOwner` is not a pure read; it is lookup-or-create for `OwnerToken`. M-first serialization must preserve stable token creation/reuse. The model now includes this identity check.

## Why public read facades are necessary
The first M-first cleanup design releases Registry R while canonical clear runs under M, then reacquires R to remove owner keys. Existing public R-only reads could observe transitional states:
- clearOwner: owner key/binding still present while canonical records are already cleared.
- clearOwnerType: canonical clear completed per token but key/binding removal may not yet have happened.
- last unbind: Items binding removed while owner key/canonical state remain until later phases.

The original Registry cleanup methods held R across canonical clearing, so R readers could not observe these intermediate states. To preserve atomic read visibility, public Registry reads also route M-first.

## Proposed read API
Manager static synchronized M facades:
- `getRegistryOwner(String,String)Object`
- `resolveRegistryOwner(Object)Object`
- `findRegistryBoundObject(Object,int)Object`

Public Registry `getOwner`, `resolveOwner`, and `findBoundObject` retain exact descriptors but become unsynchronized wrappers. Internal R-only helpers are called under M. This serializes read observations with cleanup and canonical mutation.

## Dormant Forge diagnostic caveat
`ForgeTooltipDiagnostic.logSelection` has zero direct callsites in this baseline. It is synchronized and calls Registry/Manager read paths. With M-first wrappers, this is a dormant F→M potential edge. Before activating a callsite, convert the broad F monitor into a short state-only synchronization or redesign the diagnostic. TraceDiagnostic is already planned as non-synchronized before calling M.

## Model
`ItemManager_BundleA_ReadFacade_Model_2026-11-27.zip`
SHA-256: `0f4b8e66c2e6b0a933e8aa467e82b9b9709d0c3f92596702aa14f340d962ea13`
- ZIP integrity PASS.
- Python model `PASS checks=14`.
- Demonstrates R-only intermediate-state visibility vs M-first serialization for clearOwner, clearOwnerType, and last unbind.
- Model only; no Java/Smali/Android/game execution.

## Implementation gate
No production Smali changed. Read facades must be added before cleanup implementation; source-wide callsite scan and lock review must be rerun after patch.


## Caller monitor-context scan

- `getOwner`: 2/2 callers are synchronized public APIs (Registry.bindItems, Persistence.restore); both will become non-synchronized wrappers routing to M.
- `resolveOwner`: 26 callers; 12 are synchronized Manager methods (already hold M/reentrant), 14 have no explicit monitor. No explicit `monitor-enter` found in any direct caller.
- Of synchronized non-Manager callers: Seed `seed` (S) and Trace `logSlot` (T) will become non-synchronized wrappers; ForgeTooltipDiagnostic (F) is dormant with zero callsites and must be redesigned before activation.
- `findBoundObject`: 1 caller PhysicalResolver, non-synchronized, no explicit monitor.
- This monitor scan confirms no explicit caller monitor blocks the M-first wrapper conversion. It does not prove runtime thread ownership.
