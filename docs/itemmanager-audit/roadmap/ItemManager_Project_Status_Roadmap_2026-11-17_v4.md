# Exiled Kingdoms ItemManager — current status and next steps (v4)

**Snapshot:** 2026-11-17  
**Current Smali baseline:** `smali.zip`  
**SHA-256:** `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`  
**Archive:** 4,936 entries; 4,719 Smali files; ZIP integrity checked.

This v4 snapshot supersedes v3 as the current working roadmap. The v3 file is retained as historical context; its baseline hash and pending-test list must not be treated as current.

## 1. Current implementation boundary

- ItemManager InstanceId eligibility is equipment-focused; ordinary stackables and non-equipment resources are outside per-instance tracking.
- Current source contains the equipment-eligibility implementation and the Cognac/Ground Loot eligibility correction.
- The successful ScriptedAction GainItem path is runtime-confirmed for four eligible grants, each receiving a distinct InstanceId.
- Companion Grimoire selection/highlight behavior is user-confirmed working.
- No APK assembly or build was performed as part of this audit update.

## 2. Latest runtime evidence

### F-014 — Companion bag single TAKE

Log 2 confirms one successful Adaon TAKE:
- itemId 7344;
- Companion source slot 16;
- Hero destination slot 6;
- InstanceId 98 preserved;
- source slot emptied and source record removed.

The full-backpack attempt was blocked by the UI before the bridge began; it does not test bridge rollback. Do not repeat the successful TAKE scenario.

### F-015 — Hero → Companion STORE

Log 3 confirms three successful STORE operations:
- itemId 503 / InstanceId 150 → Adaon bag slot 6;
- itemId 503 / InstanceId 148 → Adaon bag slot 16;
- itemId 201 / InstanceId 143 → Adaon bag slot 18.

All source slots emptied and destination records retained the same IDs. A subsequent equip swapped InstanceId 143 into equipment slot 100 and moved InstanceId 102 to bag slot 18; the final snapshot matches the physical state. Do not repeat these same scenarios.

### Log 12/13 — Companion → Ground Loot → Hero roundtrip

ItemId 206 / InstanceId 22 survived:
Companion equipment 106 → Companion backpack 0 → Ground Loot G10:116 slot 0 → save/load → Hero backpack 5 → Hero equipment 106.

The logs do not independently identify the exact Smali build or prove a forced process restart. This is runtime evidence for the recorded test build, not a blanket claim about every current-source lifecycle.

The proposed reverse route Ground Loot → Companion is not a normal-UI test target in current source: the shared Lootable TAKE handler inserts into the Hero backpack, while CompanionBagTransferBridge accepts only a COMPANION source owner.

## 3. Current finding dispositions

| Finding | Current status | Next action |
|---|---|---|
| F-005 | Static conditional stale-state risk; user already performed multi-save testing and Log 1 exists | Reconcile existing numeric InstanceIds and prior evidence. Do not ask for a repeat without a specific missing measurement. |
| F-012 | Static-confirmed missing immediate Hero bind after load | Candidate patch v1 prepared; validate after user APK build. |
| F-013 | Conditional stale Hero destination record | No natural trigger identified; no ordinary pickup retest. |
| F-014 | Successful single TAKE path runtime-confirmed | Closed for the tested successful path; failure branch remains untested and was not reached by UI full-backpack block. |
| F-015 | Successful STORE and bag/equipment swap runtime-confirmed | Closed for the tested successful paths; no repeated test needed. |
| F-016 | No universal reverse reconciliation for orphan records | Static finding remains; avoid broad cleanup until owner lifecycle policy is designed. |
| F-017 | Conditional pre-restore Ground Loot seed ordering gap | Candidate patch v1 prepared; validate with valid snapshot and a deliberately missing eligible Ground Loot record. |
| F-018 | CharacterWindow → existing Ground Loot route not found | Closed as reachability false positive. |
| F-019 | Closed for current supplied Smali and conversation/item data | Reopen only if a future grant path adds eligible non-stackable equipment. |
| F-022 | Duplicate alchemy_chest object/key statically confirmed; no supplied-data reachability found | Deprioritized; resume only with a concrete caller or runtime evidence. |
| F-023 | Zero coordinate duplicates in checked tmx(4).zip | Closed for that archive only. |
| F-024 | Rollback destination metadata cleanup is incomplete in a conditional branch | Deprioritized until a natural stale destination or reachable failure branch is demonstrated. |
| F-025 | Cancelled by user | Do not resume without explicit reopening. |
| F-026 | Companion TAKE ALL UI path is unreachable | Closed false positive; do not test a nonexistent button. |
| F-027 | Historical finding definition unavailable | Leave unresolved unless missing continuation documents v1.18–v1.41 are recovered. |

## 4. Candidate F-012/F-017 patch

Artifact: `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip`  
SHA-256: `1410d9b6f12dced2bc90ffc52d18ab31f1905a3d4354995f45070e0f16b008ac`  
Contains exactly one replacement file: `smali/net/fdgames/Helpers/Serializer.smali`.

After `ItemManagerPersistence.restore(Data)`, it calls the existing:
1. `HeroItemManagerBridge.syncCurrentHero(GameData.O())`;
2. `GroundLootBridge.bindLevel(GameLevelData.s())`.

The patch uses existing method signatures and the current `.locals 12` register allocation. ZIP integrity and one-file scope were checked. It is a candidate only: not integrated into the current Smali archive, not APK-built, and not runtime-tested.

F-005 remains separate: null/unknown restore still does not clear stale owner records. This patch does not claim to fix it.

## 5. Immediate next work

1. User builds the candidate F-012/F-017 patch against the stated current Smali baseline.
2. On a valid version-1 save, verify Hero backpack/equipment owner binding and InstanceIds immediately after load, before opening Hero Grimoire.
3. Verify saved Ground Loot IDs remain unchanged; separately verify a deliberately omitted eligible Ground Loot record is recreated by the post-restore seed.
4. Capture the lifecycle snapshot immediately after load and compare owner keys, physical slots, itemIds and InstanceIds.
5. If the patch passes, update the finding crosswalk and promote F-012/F-017 only to the level supported by the actual test results.

Do not repeat successful F-014/F-015 or Log 12/13 scenarios merely to generate more logs. Do not revisit F-025. Do not patch F-013/F-024 without a concrete stale-record trigger.

## 6. Documentation

- [Finding status crosswalk](../FINDING_STATUS_CROSSWALK.md)
- [Patch registry and Smali change ledger](../PATCH_CHANGE_LEDGER.md)
- [F-013/F-014/F-015/F-024 runtime evidence](../updates/ItemManager_Audit_Update_2026-11-17_F013_F014_F015_F024_Runtime_Evidence.md)
- [F-012/F-017 post-restore source review](../updates/ItemManager_Audit_Update_2026-11-17_F012_F017_PostRestore_Hook_Review.md)
- [F-012/F-017 candidate patch notes](../updates/ItemManager_PostRestoreSync_F012_F017_patch_v1.md)
- [Log 12/13 runtime journal](../../audits/ITEMMANAGER_LOG12_LOG13_GROUND_LOOT_ROUNDTRIP_2026-11-17.md)
