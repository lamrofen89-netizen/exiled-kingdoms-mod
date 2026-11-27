# ItemManager Bundle A facade API map — 2026-11-27

## Purpose
Proposed internal API routing to preserve external descriptors while enforcing Manager-first canonical lock order. Source baseline: `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`. Design-only.

## Proposed routes

| Existing public API | Proposed internal route |
|---|---|
| `ItemOwnerRegistry.bindItems` | non-sync public facade → Manager synchronized bind facade → Registry bind-only synchronized internal → Migration internal under M |
| `ItemOwnerRegistry.clearOwner` | public facade → Manager synchronized clear facade → Registry remove-key internal → canonical clear; **binding map preserved** |
| `ItemOwnerRegistry.unbindItems` | public facade → Manager synchronized facade → Registry exact Items detach internal → canonical clear only when last exact Token binding |
| `ItemOwnerRegistry.clearOwnerType` | public facade → Manager synchronized facade → Registry collect/remove owner entries + matching bindings internal → canonical clear captured owner-map Tokens |
| `ItemOwnerRegistry.resetForNewGame` | public facade → Manager synchronized facade → Registry reset internal; New Game atomicity remains Bundle B coordinator task |
| `ContainerIdentitySeed.seed` | public facade → Manager synchronized seed facade → internal seed body |
| `ContainerIdentitySeed.clearSeeded` | public facade → Manager synchronized cache reset → internal cache clear |
| `ItemManagerPersistence.capture` | public non-sync wrapper → Manager synchronized capture facade → detached `captureLocked` Data |
| `ItemManagerPersistence.restore` | public non-sync wrapper → Manager synchronized restore facade → `restoreLocked` rebuild |
| `ItemManagerTraceDiagnostic.logSlot` | non-sync Trace facade → detached Manager snapshot → short Trace state read → formatting/output outside locks |

## Proposed Manager facade descriptors (names provisional)
- `bindOwnerItems(Object,String,String):Object`
- `clearOwnerFromRegistry(String,String):void`
- `unbindOwnerItems(Object,String,String):void`
- `clearOwnerTypeFromRegistry(String):void`
- `resetOwnerRegistryForNewGame():void`
- `seedContainerItems(Object,String,String):void`
- `clearContainerSeedCache():void`
- `captureItemManagerData():ItemManagerPersistence.Data`
- `restoreItemManagerData(ItemManagerPersistence.Data):void`
- `snapshotTraceSlot(String,Object,int,int):String` (or detached diagnostic DTO if status/identity fields require structured output)

All Manager facade methods must be static synchronized so M is the existing ItemStatusManager class monitor. Names/descriptors are proposals; validate register pressure and class compatibility before patch.

## Registry internals (proposed)
- `bindItemsRegistryLocked(Object,String,String):Object`: resolve/create token and bind object only; no migration, no diagnostics/file I/O.
- `removeOwnerKeyLocked(String,String):Object`: remove key and return exact old token; preserve Items bindings.
- `unbindItemsRegistryLocked(Object,String,String):Object`: remove requested binding; return exact token only when last binding is removed and matching owner-map entry was removed.
- `clearOwnerTypeRegistryLocked(String):ArrayList`: capture canonical tokens from owner map, remove matching owner entries and all matching-type bindings; return captured tokens for canonical clear.
- `resetRegistryLocked():void`: clear owner map and Items bindings only; called under M.

## Important diagnostic route
`ItemManagerVerifyDiagnostic.probe` is currently called inside synchronized Registry bind. Move the one-time reflection probe to public facade before M/R entry. Migration before/after dumps must not iterate live canonical records under Mi/R; either detached snapshots or remove verbose migration dumps from transaction path.

## Reset scope
This Bundle A routing only establishes M→R and removes reverse lock paths. New Game still calls Manager, Registry and seed reset APIs separately. Atomic New Game/load lifecycle reset belongs to Bundle B and must not be claimed as completed by Bundle A.

## Validation gate
- All existing public descriptors preserved or explicitly inventoried.
- Internal locked methods have no external callers.
- Every internal method documents required held monitor.
- Cleanup API semantics preserved (clearOwner keeps binding; unbind last-token; clearOwnerType removes all type bindings).
- No partial Bundle A integration.
- No production Smali/build/runtime tests performed.
