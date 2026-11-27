# ItemManager Bundle A — Adapter canonical gate prototype v5 (2026-11-28)

## Baseline finding
The exact baseline contained two public helper classes under `smali_classes2` that directly mutate Manager's canonical owners WeakHashMap:
- `ItemManagerMoveSlotAdapter.moveSlotRecord(Object,int,int)`
- `ItemManagerSwapSlotAdapter.swapSlotRecords(Object,int,int)`

Baseline direct callsites:
- Move adapter: `ItemStatusManager.swapSlots(Object,int,int)`
- Swap adapter: `ItemStatusManager.clearOwner(Object)`

Both callsites were already inside synchronized Manager methods, so baseline use was gated. However, the adapter APIs were public and could bypass the canonical monitor if called independently.

## Scratch v5 transformation
- Public adapter API retained as compatibility delegate.
- Original bodies renamed `moveSlotRecordCore` and `swapSlotRecordsCore`, package static, unsynchronized.
- Added synchronized Manager facades `moveAdapterSlotRecord` and `swapAdapterSlotRecords`.
- Compatibility delegates route to Manager; current callsites remain unchanged.
- Record-reference move/swap semantics preserved.

## Artifact
`ItemManager_BundleA_COMBINED_scratch_v5_20261128.zip`
- 14 changed-only Smali files.
- SHA-256: `93ffe5f65791f7fb7a519f997ea71a032c6bf2d8da324c88737e8740555e632e`.

## Static checks
- Targeted preflight: 0 errors, 1 expected missing target warning in patch-only ZIP.
- Combined baseline+overlay: 185 changed-file methods checked, 0 duplicate method headers, labels, branch-target or register errors.
- Internal invoke resolution: 0 warnings.
- ZIP CRC: PASS.
- No Apktool assembly/build/runtime validation.

## Status
Scratch only. This closes the two identified public adapter bypass routes into canonical owners. Next audit all remaining canonical map reads/writes and external field accesses, then detached diagnostics and Persistence phase split.
