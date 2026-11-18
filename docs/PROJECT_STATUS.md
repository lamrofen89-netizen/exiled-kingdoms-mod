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

## Grimoire interaction unification — active work 2026-11-18

- A repository review found prior partial Grimoire/UI research in [HYBRID_RESEARCH.md](research/HYBRID_RESEARCH.md) and companion ItemManager slot-operation analysis in the historical ItemManager core audit, but no completed audit/spec for Hero/Companion interaction parity.
- Current source baseline remains `smali(20261117-201522).zip`, SHA-256 `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`.
- Source inspection confirmed Hero uses `GearSlot$1` with full gear/pack/quickbar drag routing. Companion already has `GrimoireCompanionGearV5$BagDrag` for bag↔bag and bag↔quickbar, but no equipment drag targets.
- Corrected patch: `Grimoire_Companion_Equipment_Drag_patch_v2.zip`, SHA-256 `8f9e742a1c386b7d5f1c1399cd4979f83071e66f0554ac3ac50433af4945d540` (see [implementation update and build-fix notes](grimoire-unification/updates/2026-11-18_companion_equipment_drag_v1.md)). v1 failed Apktool M because one six-word invoke used the non-range form; v2 stages contiguous `v0..v5` and uses `invoke-direct/range`.
- Patch changes only `GrimoireCompanionGearV5.smali` and `GrimoireCompanionGearV5$BagDrag.smali`. It adds equipment drag sources/targets, bag→explicit equipment-slot drop, and equipment→chosen empty bag-cell drop via existing companion operations.
- Static checks passed: ZIP CRC, method balance, branch-label validation, in-archive method-reference validation, register-range scan, and scan for non-range invokes with more than five register words.
- Not independently assembled with Apktool and not runtime-tested. Equipment→occupied bag swaps and Hero-equivalent accepted-target highlighting remain pending.
- The earlier `Grimoire_Unified_Bag_Movement_patch_v1.zip` is superseded/abandoned; do not install or combine it.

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
