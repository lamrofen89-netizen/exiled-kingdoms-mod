# Patch archive index

This directory contains patch documentation and, when uploaded, patch archives. Each archive must be checked against its stated base before installation.

## ItemManager patches

For the full file-level history, exact archive hashes, source-snapshot comparisons and finding impact, see the [ItemManager patch registry and change ledger](../docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md).

| Patch | Status | Documentation |
|---|---|---|
| `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip` | Integrated in current Smali (all 7 files exact match); installed by user and runtime-confirmed. | [2026-11-17 audit](../docs/audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md) |
| `ItemManager_NoStackableInstanceId_guard_patch_v1.zip` | Installed by user; runtime-confirmed for tested stackable-ID prevention scenario | [v1 audit](../docs/audits/ITEMMANAGER_NO_STACKABLE_INSTANCEID_GUARD_v1.md) |
| `ItemManager_Companion_Sale_SlotMove_patch_v2.zip` | Installed by user; partial runtime confirmation | [v2 patch notes](ItemManager_Companion_Sale_SlotMove_patch_v2.md) |
| `HeroToCompanion_IdentityTransfer_patch_v1.zip` | Superseded; experimental baseline | [v1 patch notes](HeroToCompanion_IdentityTransfer_patch_v1.md) |
| `HeroToCompanion_IdentityTransfer_patch_v2.zip` | Static correction prepared; APK build/runtime test pending unless newer evidence supersedes this note | [v2 patch notes](HeroToCompanion_IdentityTransfer_patch_v2.md) |

**Binary archive status:** Patch notes and hashes do not imply that the ZIP binaries are hosted in this repository. Verify the actual binary is present before treating a repository entry as a downloadable patch.

## Additional patches reconstructed from supplied project files

| Patch | Status in current source | Notes |
|---|---|---|
| `GainItem_CompanionGrimoire_patch_v1.zip` | Both files exactly match current Smali | Four successful GainItem grants and companion grimoire behavior are recorded as runtime-confirmed in the 2026-11-17 roadmap. |
| `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip` | Both files exactly match current Smali | Code is integrated in the current source; the earlier “prepared, not installed” roadmap note is superseded by this later source snapshot. Runtime acceptance of the full eligibility matrix remains separate. |
| `GrimoireCompanionGearV5_VerifyError_fix_v1.zip` | Exact match in the 2026-11-17 04:44 source; later edits are present | Register correction is retained in the current Grimoire file. |
| `ItemManager_IntegrationGaps_patch_v3.zip` | User-confirmed applied before backup | Do not reapply. Only 5/9 payload files match backup byte-for-byte; later edits explain the remaining differences. |
| `F019_Hero_PostRestore_Sync_patch_v1.zip` | Not present in current source | Candidate only. |
| `ItemManager_LoadLifecycle_F005_F012_F019_patch_v1.zip` | Not present in current source | Candidate only; conflicts with the later Green Card eligibility decision and must not be applied as-is. |

See the change ledger for exact SHA-256 values and per-file evidence.

## Current Smali source baseline

- User-supplied archive: `smali.zip` (2026-11-17).
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- 4,936 ZIP entries; 4,719 Smali files; ZIP CRC passed.
- This replaces the obsolete 2026-11-09 baseline previously recorded here.

## Excluded from repository

- Raw debug logs.
- APKs, proprietary game assets, saves, credentials and signing keys.
- Superseded patch archives unless needed for historical reproducibility.
