# Project status and handoff

**Last consolidated:** 2026-11-17 (release-focus checkpoint)  
This is the current handoff snapshot. It distinguishes source inspection, static validation, and user-reported runtime confirmation.

## Current Smali source baseline

- Archive: `smali.zip` (user-supplied 2026-11-17)
- Size: 5,626,181 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC: passed (`testzip() == None`)
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`

This supersedes the 2026-11-13 baseline. It is source, not an APK build. Per-file hashes for key ItemManager classes are recorded in [ITEM_MANAGER.md](ITEM_MANAGER.md).

## Patch/source history

- [ItemManager patch registry and Smali change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md) reconstructs the supplied source sequence from the post-v3 backup through the current 2026-11-17 archive.
- The current source contains exact file payloads from the GainItem/Companion patch, equipment-only InstanceId eligibility patch, and Cognac Ground Loot patch. The Cognac scenario is user runtime-confirmed; GainItem has four successful logged grants. Equipment eligibility code presence is statically confirmed, but the full acceptance matrix is separate.
- The F019 post-restore sync and combined F005/F012/F019 lifecycle ZIPs are candidates only and are not integrated in the current source.
- The one-time WORLD/MAP container seed cache first appears in the 2026-11-16 18:38 snapshot, after the supplied backup. It statically mitigates the historical F-025 repeated-seed window; current-build runtime confirmation is still pending. Late additions to already-seeded containers remain a static concern only, without a demonstrated gameplay failure. See the [release-focus checkpoint](itemmanager-audit/updates/ItemManager_Release_Focus_2026-11-17.md).

## Latest ItemManager audit and runtime result

- [Deepfrost Cognac Ground Loot audit — 2026-11-17](audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md)
- Deepfrost Cognac (itemId 5037) previously produced an empty/unusable Ground Loot bag.
- Root cause: physical non-stackability was incorrectly treated as proof of InstanceId eligibility.
- The patch separated physical merge rules from InstanceId eligibility using the existing `ItemStatusManager.shouldSkipInstanceId(I)Z` method.
- Patch: `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip`, SHA-256 `15a6e7d923ba593f26e3a9479fc87bdd3ae2f5973e088650221ff35c8dac84e9`.
- User runtime confirmation (Log 10): loaded a save in the previously empty bags; Cognac appeared and all tested operations worked. Issue is resolved.


## Latest runtime transfer confirmation — Logs 12/13 (2026-11-17)

- [Detailed journal](audits/ITEMMANAGER_LOG12_LOG13_GROUND_LOOT_ROUNDTRIP_2026-11-17.md).
- Runtime evidence confirms one item (`itemId=206`, `InstanceId=22`) moved from Hirge equipment → Hirge backpack → Ground Loot `G10:116`, was included in save data, restored on a subsequent load, then moved to Hero backpack → Hero equipment and included in the next save.
- The route passed in these logs without observed transfer failure, mismatch, rollback or exception.
- The exact Smali build identity for these runtime logs is not independently established; do not treat this as current-source build verification. A forced app-process restart between save and load is also not proven.
- Next complementary runtime test: Hero → Ground Loot → Companion → Save/Load.

## Audit status and boundaries

- The old Logs 67/69/73 journal remains available as a historical record tied to its 2026-11-13 source baseline. Its findings are not automatically current.
- The old Ankh of Life and Black Shard cleanup concerns require re-audit against the 2026-11-17 Smali before being classified as active defects.
- Armor-set audit is paused until ItemManager is complete and equipment upgrades are implemented.
- Keep Hybrid research separate from ItemManager and other subsystem documentation.
- Keep raw debug logs, APKs, proprietary assets and save files out of the repository.

## Immediate next tasks

1. Continue ItemManager audit using this exact source baseline; inspect unresolved transfer, removal, persistence/rebind and quickbar paths.
2. Recheck the historical Ankh of Life and Black Shard findings against current Smali before proposing any patch.
3. Record each new runtime scenario separately and update the audit journal.
4. Only after ItemManager is stable, resume equipment-upgrade work; armor-set audit remains deferred.

## Mandatory workflow

- Inspect the latest user-provided Smali archive before every code change.
- Use Python for Smali analysis and patch preparation.
- Prefer helper classes and narrow hooks; verify exact signatures and register bounds.
- Patch ZIPs contain only changed/new files.
- Never claim build or runtime testing unless performed.
