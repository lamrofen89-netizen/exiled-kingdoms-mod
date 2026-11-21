# Patch archive index

This directory contains patch documentation and, when uploaded, patch archives. Each archive must be checked against its stated base before installation.

## ItemManager patches

For the full file-level history, exact archive hashes, source-snapshot comparisons and finding impact, see the [ItemManager patch registry and change ledger](../docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md).

| Patch | Status | Documentation |
|---|---|---|
| `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip` | Integrated in current Smali (all 7 files exact match); installed by user and runtime-confirmed. | [2026-11-17 audit](../docs/audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md) |
| `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip` | **Integrated / exact match** in current `smali.zip`; user reports successful build/install and runtime tests. Current source payload SHA-256: `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`. ZIP SHA-256: `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`. | [Patch notes](ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.md) · [runtime audit](../docs/audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md) |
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
| `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip` | Exact `Helpers/Serializer.smali` payload match in latest uploaded Smali (2026-11-19) | Post-restore Hero sync and Ground Loot bind calls are present. Source integration only; APK/runtime status for this exact source remains unverified. |
| `Grimoire_Companion_Equipment_Drag_patch_v2.zip` | Latest uploaded Smali contains the equipment drag routes and helper methods described by the patch notes; exact ZIP payload equality was not checked because the patch binary was not available in this inspection | Record as source-present, not exact artifact match; static source presence does not establish build or runtime success. See [implementation update](../docs/grimoire-unification/updates/2026-11-18_companion_equipment_drag_v1.md). |
| `Grimoire_Highlight_Orange_Tint_patch_v1.zip` | Prepared; exact modified Smali file matches the latest supplied source snapshot; static only, APK/runtime test not recorded. | [Patch notes](Grimoire_Highlight_Orange_Tint_patch_v1.md) |
| `ItemManager_IntegrationGaps_patch_v3.zip` | User-confirmed applied before backup | Do not reapply. Only 5/9 payload files match backup byte-for-byte; later edits explain the remaining differences. |
| `F019_Hero_PostRestore_Sync_patch_v1.zip` | Not present in current source | Candidate only. |
| `ItemManager_LoadLifecycle_F005_F012_F019_patch_v1.zip` | Not present in current source | Candidate only; conflicts with the later Green Card eligibility decision and must not be applied as-is. |

See the change ledger for exact SHA-256 values and per-file evidence.

## Current Smali source baseline

- User-supplied archive: `smali.zip` (2026-11-21 20:35).
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- 5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed.
- `HeroEquipmentItemBridge.smali` exactly matches the ItemManager VerifyError patch payload.
- Five additional ItemManager classes changed and `ItemManagerPhysicalResolver.smali` was added. See [source baseline matrix](../docs/SOURCE_BASELINE_MATRIX.md).
- Source integration does not independently establish APK build/runtime status.

## Excluded from repository

- Raw debug logs.
- APKs, proprietary game assets, saves, credentials and signing keys.
- Superseded patch archives unless needed for historical reproducibility.


| `Companion_Grimoire_Drag_Feedback_patch_v1.zip` | Candidate prepared locally against `smali.zip` SHA-256 `ad57b3770d7b3c7839e0bfa9f47e1e4dc77fbae949832e5f2effed24c6426145`; ZIP SHA-256 `7cc0f2d78152ccd1a665a8f5568704bf16981133e1404e34f5208b358169d05a`; static checks passed | Visual-only drag feedback: stable Stage/coordinate Ghost creation, parent-owned drag state, accepted equipment target highlighting, and cancellation cleanup. No Apktool build or runtime test. [Patch notes](Companion_Grimoire_Drag_Feedback_patch_v1.md) |


 
## Companion Grimoire drag/drop regression — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Companion_Grimoire_Drag_Feedback_patch_v1.zip` | Payload already integrated byte-for-byte in active source `a443068...`; user-confirmed Ghost/follow/cancel and bag→equipment feedback, but regressions remain. Do not reapply. | [v1 notes](Companion_Grimoire_Drag_Feedback_patch_v1.md) and [regression review](../docs/grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md) |
| `Companion_Grimoire_DragTap_Regression_patch_v2.zip` | Static candidate, not built or runtime-tested. Fixes target hit-test ordering and adds bag tap-to-move. Hero-style halo highlight remains open. | [v2 notes](Companion_Grimoire_DragTap_Regression_patch_v2.md) |

Current Grimoire source baseline for this work: `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`. The older 2026-11-19 baseline block above is historical and does not describe this newer upload.


| `Companion_Grimoire_DragTap_AccessFix_patch_v3.zip` | Static access-fix candidate. Supersedes v2 for installation: fixes confirmed BagTap `IllegalAccessError` by moving private-state inspection into the owning class. Build/runtime pending. Separate SlotTap NPE remains open. | [v3 notes](Companion_Grimoire_DragTap_AccessFix_patch_v3.md) |

v2 is not safe to install as-is: user crash report confirmed an `IllegalAccessError` from BagTap reading private fields. Use v3 candidate instead, pending build/runtime test.


## Companion Grimoire tap selection correction — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.zip` | Static candidate against source SHA `2cb1dd8857aa91bc80ba36c729aea4ec0e8c895f86e263617d7c9d94c0860a53`; one modified Smali file. Occupied tap changes selection; empty tap moves selected item. Build/runtime pending. | [v1 patch notes](Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.md) |


## Companion Grimoire labels and Hero-style halo — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Companion_Grimoire_Labels_Halo_patch_v1.zip` | Three-file static candidate against source SHA `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`; aligns localized slot labels with Hero terminology and adds Hero-style pulsing accepted/hover halo rendering. No Smali assembly, Apktool build or runtime test. Binary is delivered in the conversation, not hosted here. | [v1 patch notes](Companion_Grimoire_Labels_Halo_patch_v1.md) and [implementation audit](../docs/grimoire-unification/updates/2026-11-21_companion_labels_halo_patch_v1.md) |

Current source for this candidate: `smali.zip`, SHA-256 `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`. Candidate ZIP SHA-256: `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`.


## Companion Grimoire final accepted patch — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip` | **User runtime-confirmed.** One-file payload matches the latest supplied Smali archive byte-for-byte. Prevents equipment captions from drawing over backpack item icons while preserving visible white captions on equipment slots. | [v1 patch notes](Companion_Grimoire_Bag_Item_Labels_Fix_v1.md) and [runtime checkpoint](../docs/grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md) |

- Patch ZIP SHA-256: `cc7ced894dad3ee71c02eab8eea4485f9e34af2f145fdfeb38a9cc3d12ff9af0`.
- Current source archive SHA-256: `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`.
- Exact source payload: `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`, SHA-256 `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b`.
- The v3 quickbar/slot-label patch's three other files remain exact matches in current source; its Drawable was superseded by subsequent caption fixes.
- The intermediate white-label v2 patch was reported by the user to have no visible effect and is not the final accepted fix.

### Frozen Grimoire source baseline

Latest user upload `smali.zip` (2026-11-21): 5,642,114 bytes; 4,941 ZIP entries; 4,724 Smali files; ZIP CRC passed; SHA-256 `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`.

This supersedes the earlier Grimoire candidate baseline SHA `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8` for new work. The ZIP binaries themselves are delivered in the conversation; this registry entry does not imply the binary is hosted in GitHub.


## Consumable radial cooldown — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Consumable_Radial_Cooldown_patch_v1_1_register_fix.zip` | **User runtime-confirmed.** Four-file payload matches the frozen current Smali source byte-for-byte. Supersedes v1, which failed assembly due to an invalid register. | [v1.1 patch notes](Consumable_Radial_Cooldown_patch_v1_1_register_fix.md) |

- Patch ZIP SHA-256: `d6234866dbef2c3cf7e5bddcd92e7acb9814ec7a90d6c0e2b84f25f39c242293`.
- Preparation base: `smali(20261121-132513).zip`, SHA-256 `2c987ccee0a5768fd604d28e33da7802f3ac0c40777305bd096f8850a0f6d3bf`.
- Previous frozen integrated source: `smali.zip`, SHA-256 `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876`; 5,642,730 bytes; 4,942 ZIP entries; 4,725 Smali files; ZIP CRC passed. Superseded by the 20:35 source archive above.
- All four patch payload files are exact byte-for-byte matches in the frozen source.
- The patch ZIP is documented here; its binary is not implied to be hosted in this repository.
- User runtime confirmation: independent Hero/Companion cooldowns; four in-game seconds; radial dark sector reveals the icon; no numeric timer; Grimoire and Quickbar; game-time pause behavior; item-use logic and touch handling preserved.
- No independent Apktool build or APK test is claimed by the maintainer.

## Current frozen Smali source baseline

- User upload: `smali.zip` (2026-11-21, cumulative ItemManager update).
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- 5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed.
- Supersedes the 20:35 predecessor SHA `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f` and the earlier radial cooldown baseline `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876`.
- See [source baseline matrix](../docs/SOURCE_BASELINE_MATRIX.md).


## ItemManager cumulative patch status — current source (2026-11-21)

`ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip` is integrated byte-for-byte in the current archive. The other ItemManager file changes and `ItemManagerPhysicalResolver.smali` are the cumulative result of earlier patch work, and the project owner confirms their effects were tested in the preceding conversations. They are accepted current-source changes, not a fresh unreviewed candidate. Do not reapply or request duplicate acceptance tests. See [the change ledger](../docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md).


## ItemManager cumulative patch status — current source (2026-11-21)

`ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip` is integrated byte-for-byte in the current archive. The other ItemManager file changes and `ItemManagerPhysicalResolver.smali` are the cumulative result of earlier patch work, and the project owner confirms their effects were tested in the preceding conversations. They are accepted current-source changes, not a fresh unreviewed candidate. Do not reapply or request duplicate acceptance tests. See [the change ledger](../docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md).


## ItemManager patch artifact lineage — reconciled with current Smali

The working audit folder's patch ZIPs were compared file-by-file with current `smali.zip` (SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`). `ItemManager_Diagnostics_Audit_patch_v2.zip` matches all three payloads; diagnostics v1 is superseded. `ItemManager_Physical_Consistency_Fix_v1.zip` matches four of six files; its ItemStatusManager and HeroEquipmentItemBridge files were replaced by the later exact-matching `register_fix` and `verify_crash_fix` patches respectively. The final VerifyError patch is fully integrated. CrossOwner Equip v1/v2 are historical candidates and are not exact matches to current source; do not reapply them. The project owner confirms the patch sequence and behavior were tested in the preceding project conversations. Full hashes and per-file results are in the [ItemManager change ledger](../docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md).
