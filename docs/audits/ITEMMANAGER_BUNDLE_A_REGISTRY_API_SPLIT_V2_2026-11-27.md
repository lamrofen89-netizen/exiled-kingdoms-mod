# ItemManager Bundle A Registry Public/Internal API Split v2 — 2026-11-27

## Source baseline
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Public descriptors retained
Public `ItemOwnerRegistry` descriptors remain unchanged but lose the synchronized modifier and become forwarding wrappers into static synchronized ItemStatusManager M facades.

| Registry API | Exact descriptor | Manager facade | Current direct callers | Semantics |
|---|---|---|---:|---|
| getOwner | `(String,String)Object` | `getRegistryOwner(String,String)Object` | 2 | lookup-or-create stable OwnerToken |
| bindItems | `(Object,String,String)Object` | `bindOwnerItems(Object,String,String)Object` | 26 | migrate first, then install binding; return exact token/null |
| resolveOwner | `(Object)Object` | `resolveRegistryOwner(Object)Object` | 26 | Items binding token or original object; null→null |
| findBoundObject | `(Object,int)Object` | `findRegistryBoundObject(Object,int)Object` | 1 | exact token/type slot-range physical object lookup |
| clearOwner | `(String,String)V` | `clearOwnerFromRegistry(String,String)V` | 1 | clear canonical and exact owner key; preserve Items bindings |
| resetForNewGame | `()V` | `resetOwnerRegistryForNewGame()V` | source lifecycle | Registry maps only; full New Game reset Bundle B |
| unbindItems | `(Object,String,String)V` | `unbindOwnerItems(Object,String,String)V` | 2 | detach binding; canonical clear only last exact token |
| clearOwnerType | `(String)V` | `clearOwnerTypeFromRegistry(String)V` | 1 | per-token canonical clear/key remove, then type bindings incl. orphan |

Counts are source-callsite scan results for the baseline; the bind caller count was separately confirmed as 26.

## Manager facade behavior
All Manager facade methods are static synchronized on M. Public Registry wrappers do not hold R while forwarding.

### Owner creation/read
`getRegistryOwner` calls R-only lookup-or-create. Existing token identity is returned; absent key creates and inserts one token. It must not be implemented as lookup-only.

### Owner resolution
`resolveRegistryOwner` calls R-only resolution:
- null object → null;
- Items binding exists → exact bound token;
- no binding → original object (RAW).

### Physical object lookup
`findRegistryBoundObject` calls R-only lookup preserving current slot range: bag 0..19; equipment 100..111. It searches Items bindings by exact token identity and matching physical object type.

## Proposed Registry internal descriptors (R-only, never call M)
- `lookupOwnerRegistryLocked(String,String)Object`: lookup-only, used by clearOwner; no token creation.
- `getOwnerRegistryLocked(String,String)Object`: lookup-or-create stable token.
- `bindItemsRegistryLocked(Object,OwnerToken)Object`: install Items binding and return token.
- `resolveOwnerRegistryLocked(Object)Object`: binding lookup or original object.
- `findBoundObjectRegistryLocked(Object,int)Object`: existing slot/type search.
- `detachItemsRegistryLocked(Object,String,String)OwnerToken`: remove requested binding; return token only when valid and no remaining exact-token bindings; otherwise null.
- `removeOwnerKeyIfSameRegistryLocked(OwnerToken)Z`: exact token guard.
- `snapshotOwnerTypeRegistryLocked(String)ArrayList`: detached token list.
- `detachOwnerTypeBindingsRegistryLocked(String)V`: remove every binding of type, including orphan binding-only tokens.
- `resetRegistryLocked()V`: clear Registry maps only.

Each internal method is synchronized on R and must remain R-only. Manager M facade calls them with M already held. Avoid helper return shapes requiring >5 invoke words; use small detached result objects if necessary.

## Required ordering
- Bind: probe/boundary outside locks → M → R owner lookup/create → release R → M-only migration → R install binding → release R/M → diagnostics.
- clearOwner: M → R lookup-only → release R → canonical clear M → R exact-key removal.
- unbind: M → R detach/last-binding decision → release R → canonical clear if last → R exact-key removal.
- clearOwnerType: M → R token snapshot → release R → per token canonical clear then exact-key removal; after successful loop, R detach all type bindings.
- Reset: M → R map reset. Full canonical lifecycle reset is Bundle B.

## Read consistency reason
Public reads also route M-first. Otherwise R-only readers can observe intermediate cleanup states after R is released for canonical clear. Exact monitor scan:
- getOwner: 2 callers, both synchronized wrappers (Registry bindItems, Persistence restore).
- resolveOwner: 26 callers; 12 synchronized ItemStatusManager methods already under M, 14 without explicit monitor. No monitor-enter found.
- findBoundObject: 1 non-synchronized PhysicalResolver caller.
- Seed and Trace wrappers lose S/T synchronization before M-first reads.
- ForgeTooltipDiagnostic has zero direct callsites; synchronized F→M is dormant and must be reviewed before activation.

## Validation
Public descriptors unchanged. Python source scan should verify all callers, invoke words, wrapper forwarding and internal call graph. Model archives: facade 21 checks, exception semantics 9, read facade 14. Model-only. No production Smali changes, build or runtime tests.
