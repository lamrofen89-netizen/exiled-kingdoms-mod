# Project status and handoff

**Last consolidated:** 2026-11-18. This is the current handoff snapshot. It distinguishes source inspection, static validation, and user-reported runtime confirmation.

## Current Smali source baseline

- Archive: `smali(20261117-201522).zip` (user-supplied)
- Size: 5,626,348 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC: passed
- SHA-256: `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`

This supersedes the older 2026-11-17 13:57 source baseline (`229f1af...`). It is source, not an APK build. Per-file hashes for ItemManager classes are recorded in [ITEM_MANAGER.md](ITEM_MANAGER.md).

## Grimoire interaction unification — started 2026-11-18

- A repository review found prior partial Grimoire/UI research in [HYBRID_RESEARCH.md](research/HYBRID_RESEARCH.md) and companion ItemManager slot-operation analysis in the historical ItemManager core audit, but no completed audit/spec for Hero/Companion interaction parity.
- New subsystem documentation: [Grimoire interaction unification](grimoire-unification/README.md).
- First shared primitive: `GrimoireBagMoveOps.moveOrSwap(Items,from,to)`, used by both Hero `moveInPack` and Companion `moveBagSlot`.
- Patch: `Grimoire_Unified_Bag_Movement_patch_v1.zip`; SHA-256 `c94b866e364af99be7dfa5cf2ed22c1bb383d2fcbb5c9807cb99decca7319051`.
- Static descriptor/register checks and Python state-model checks passed. ZIP CRC passed.
- Not built with Apktool and not runtime-tested. This is only the shared bag-movement foundation; drag/drop between equipment and backpack and the shared input controller remain pending.
- Detailed update: [shared bag movement v1](grimoire-unification/updates/2026-11-18_unified_bag_movement_v1.md).

## Patch/source history

- [ItemManager patch registry and Smali change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md) reconstructs the supplied source sequence through the 2026-11-17 source archive.
- The current source contains exact file payloads from the GainItem/Companion patch, equipment-only InstanceId eligibility patch, Cognac Ground Loot patch, and post-restore hooks as recorded in the ItemManager audit docs.
- The F019 and combined lifecycle candidate ZIPs remain subject to the status recorded in the ItemManager change ledger; do not apply candidates blindly.

## Latest ItemManager audit and runtime result

- [Deepfrost Cognac Ground Loot audit — 2026-11-17](audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md)
- Deepfrost Cognac (itemId 5037) previously produced an empty/unusable Ground Loot bag. The cause was conflating physical non-stackability with InstanceId eligibility.
- The patch separated physical merge rules from InstanceId eligibility using `ItemStatusManager.shouldSkipInstanceId(I)Z`.
- User runtime confirmation (Log 10) reported that Cognac appeared and tested operations worked.

## Latest runtime transfer confirmation — Logs 12/13 (2026-11-17)

- [Detailed journal](audits/ITEMMANAGER_LOG12_LOG13_GROUND_LOOT_ROUNDTRIP_2026-11-17.md).
- Runtime evidence confirms itemId 206 / InstanceId 22 moved from Hirge equipment → backpack → Ground Loot → save/load → Hero backpack → Hero equipment in the logged route.
- Exact APK/source identity for those logs is not independently established; do not treat this as current-source build verification.

## Audit status and boundaries

- Continue ItemManager audit independently from Grimoire interaction work.
- Keep Hybrid research separate from ItemManager and other subsystem documentation.
- Keep raw debug logs, APKs, proprietary assets and save files out of the repository.

## Mandatory workflow

- Inspect the latest user-provided Smali archive before every code change.
- Use Python for Smali analysis and patch preparation.
- Prefer helper classes and narrow hooks; verify exact signatures and register bounds.
- Patch ZIPs contain only changed/new files.
- Never claim build or runtime testing unless performed.
