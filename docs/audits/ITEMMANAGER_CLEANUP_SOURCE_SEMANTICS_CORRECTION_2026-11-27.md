# ItemManager cleanup source-semantics correction — 2026-11-27

Baseline: `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

Exact re-read of `ItemOwnerRegistry.clearOwner`, `unbindItems`, `clearOwnerType`, and callers in LostInventoryIdentityBridge/GroundLootBridge corrected an overly generic earlier cleanup design.

## Preserve each API's distinct semantics

| API | Canonical record action | owners map | itemsOwners bindings |
|---|---|---|---|
| `clearOwner(type,id)` | clear records for exact current token | remove key | **preserve bindings** |
| `unbindItems(items,type,id)` | clear only when last Items binding to exact token is removed | remove exact token only on last binding | remove requested Items binding |
| `clearOwnerType(type)` | clear canonical records for tokens found in owner map | remove matching entries | remove all bindings whose token has this type, including tokens not in owners map |

## Caller evidence
- `LostInventoryIdentityBridge.onLoseBegin(Player)` calls `clearOwner` for LOST_BACKPACK/LOST_EQUIPMENT before retaining old Items references. Therefore `clearOwner` must not be changed into a full binding detach as part of Bundle A without a separate lifecycle behavior change and tests.
- `LostInventoryIdentityBridge.finishRecover` calls `unbindItems` only for Items that are not retained/reconciled into GameData.
- `GroundLootBridge.onLootDestroyed` uses `unbindItems`; `GroundLootBridge.resetAll` uses `clearOwnerType("GROUND_LOOT")`.

## Bundle A implementation implication
Do not implement one generic cleanup routine with identical detach semantics. Use Manager facade for M-first lock order, but preserve API-specific behavior. `clearOwner` does not require removing Items bindings. `unbindItems` and `clearOwnerType` have different binding-removal rules. All delayed removal must compare exact Token identity so same-key fresh owners survive.

This is a source-derived correction, not a production patch. No build/runtime test.

## Model validation
- Model archive: `ItemManager_CleanupSemantics_Model_2026-11-27.zip`
- SHA-256: `fba3d015e77ef33ba2d9ad3a02fd430180d0c55868def1b7c266587bb06d98ee`
- ZIP integrity PASS; `python test_cleanup_semantics.py` PASS, 43 deterministic checks.
- Model only; no production Smali/build/runtime tests.
