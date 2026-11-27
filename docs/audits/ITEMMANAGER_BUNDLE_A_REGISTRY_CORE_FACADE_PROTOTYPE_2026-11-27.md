# ItemManager Bundle A — Registry facade/Core structural prototype (2026-11-27)

## Scope
A Python transformation prototype was applied in memory to the exact source baseline. It is not a release ZIP and does not alter the uploaded archive.

## Transformation
- The 8 existing Registry API bodies are renamed to package-visible static Core methods.
- Their method-level Registry synchronization is removed.
- Internal Registry-to-Registry calls are redirected to Core.
- Existing public Registry signatures are retained as thin delegates.
- 8 `public static synchronized` facade methods are appended to ItemStatusManager. They acquire the canonical Manager class monitor and call Registry Core.
- Facade naming: `registryGetOwner`, `registryBindItems`, `registryResolveOwner`, `registryFindBoundObject`, `registryClearOwner`, `registryResetForNewGame`, `registryUnbindItems`, `registryClearOwnerType`.

## Structural checks
- Registry method count: 18 (original 10 plus 8 public delegates)
- Manager method count: 35 (original 27 plus 8 facades)
- Duplicate method headers: 0 in both transformed classes
- All 8 Core methods, public delegates, and Manager facade signatures aligned
- Simple v-register/.locals validation: 0 errors
- No Apktool/DEX build has been performed; the checker is a limited structural validation and not a Smali assembler.

## Known incomplete dependencies
This prototype still has unresolved lock edges:
- `bindItemsCore` calls migration, whose synchronization/access must be migrated.
- Seed, Trace, and Forge synchronized callers of Registry APIs must be reworked.
- LifecycleDiagnostic directly traverses live Registry and Manager maps.
- Persistence currently performs direct canonical state access under its own lock.
Therefore, this prototype must not be packaged as an installable patch or described as globally lock-safe.

## Next
Continue exact-source review of Manager/Migration/Seed/Persistence and diagnostic lock edges. Retain the facade prototype only as a tested structural experiment; revise or discard it based on the complete lock graph.
