# ItemManager MoveSlot Java-Core Migration v1 — Audit

**Date:** 2026-11-30
**Baseline:** `EK ENB 3.0_src.zip`
**Baseline SHA-256:** `11e113f0d34528a4f4966502153dcb2ee6123693a7c3e1e5b3ab30b08a342ea5`
**Candidate:** `ItemManager_MoveSlot_JavaCore_v1_candidate.zip`
**Candidate SHA-256:** `9605ba1d853e67b56f72f934fafaf1928c05b663670dd1f8d9df40024eeb5fd2`

## Source behavior inspected
`smali_classes2/net/fdgames/mod/ItemManagerMoveSlotAdapter.smali` currently:
1. Rejects null owner.
2. Resolves only an existing `ItemStatusManager.owners` map.
3. Rejects a missing owner map.
4. Removes the source slot key.
5. If a record existed, puts the exact same record object at destination, replacing any destination record.

No owner map, identity or record creation occurs. Same-slot move preserves the record through remove-then-put. Missing source is a no-op.

## Change
The adapter core method now delegates to new `ItemManagerMoveSlotCore` under `smali_classes2`. Public facade and diagnostics remain unchanged. The operation's semantics are unchanged.

## Validation
- Java-equivalent model: 5/5 scenarios PASS (null map, missing source, normal move, destination replacement, same-slot move).
- ZIP CRC: PASS.
- Changed-only contents: adapter, new core, README.
- Static signatures/labels/register bounds reviewed: PASS.
- Smali assembly, APK build, install, runtime: NOT performed.

## Runtime gate
Build with Apktool M. Move a Forge-upgraded item between slots and verify its Forge status and InstanceId remain attached. Optionally test occupied destination replacement. Do not repeat unrelated accepted tests.
