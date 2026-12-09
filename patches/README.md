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
| `Companion_Grimoire_Drag_Feedback_patch_v1.zip` | Historical intermediate; its drag-feedback work was followed by the later DragTap sequence. The final Companion Grimoire state is user-confirmed working; do not reapply this older patch. | [v1 notes](Companion_Grimoire_Drag_Feedback_patch_v1.md) and [regression review](../docs/grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md) |
| `Companion_Grimoire_DragTap_Regression_patch_v2.zip` | Intermediate candidate superseded by the later access-fix and tap-selection sequence; do not install v2 alone. Final current Companion Grimoire behavior is owner-confirmed working. | [v2 notes](Companion_Grimoire_DragTap_Regression_patch_v2.md) |

Current Grimoire source baseline for this work: `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`. The older 2026-11-19 baseline block above is historical and does not describe this newer upload.


| `Companion_Grimoire_DragTap_AccessFix_patch_v3.zip` | Intermediate access-fix stage in the cumulative DragTap sequence. Its standalone pending status is superseded by the later user-confirmed Companion Grimoire checkpoint. Do not reapply independently. | [v3 notes](Companion_Grimoire_DragTap_AccessFix_patch_v3.md) |

Historical note: v2 alone was unsafe because of the confirmed `IllegalAccessError`; v3 was the intermediate access correction. The final accepted source supersedes both standalone candidates.


## Companion Grimoire tap selection correction — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.zip` | Intermediate tap-selection stage in the cumulative Companion Grimoire work. The project owner confirms the resulting changes were tested in the preceding conversations; the final current source supersedes this standalone candidate. | [v1 patch notes](Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.md) |


## Companion Grimoire labels and Hero-style halo — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Companion_Grimoire_Labels_Halo_patch_v1.zip` | Intermediate implementation stage. Hero-style halo and Companion equipment labels are now user runtime-confirmed; later source edits and the final bag-label fix supersede this standalone candidate. | [v1 patch notes](Companion_Grimoire_Labels_Halo_patch_v1.md) and [implementation audit](../docs/grimoire-unification/updates/2026-11-21_companion_labels_halo_patch_v1.md) |

Current source for this candidate: `smali.zip`, SHA-256 `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`. Candidate ZIP SHA-256: `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`.


## Companion Grimoire final accepted patch — 2026-11-21

| Patch | Status | Documentation |
|---|---|---|
| `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip` | **User runtime-confirmed.** One-file payload matches the latest supplied Smali archive byte-for-byte. Prevents equipment captions from drawing over backpack item icons while preserving visible white captions on equipment slots. | [v1 patch notes](Companion_Grimoire_Bag_Item_Labels_Fix_v1.md) and [runtime checkpoint](../docs/grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md) |

- Patch ZIP SHA-256: `cc7ced894dad3ee71c02eab8eea4485f9e34af2f145fdfeb38a9cc3d12ff9af0`.
- Current source archive SHA-256 at the original checkpoint: `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3` (historical; superseded by current cumulative archive `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`).
- Exact source payload: `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`, SHA-256 `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b`.
- At the original 8bf9 checkpoint, three non-drawable files from the v3 quickbar/slot-label patch matched that archive. The later cumulative source has further edits to Companion Grimoire controller/Quickbar files; use the current hashes in the final accepted-state section below rather than assuming the old matches still apply.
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


## Companion Grimoire — final accepted state (2026-11-21)

The older Drag Feedback v1, DragTap v2/v3, TapSelection v1 and Labels/Halo v1 entries above describe intermediate stages. Their old `candidate` / `build pending` statuses are superseded by the final user-confirmed checkpoint. Do not reinstall or retest those intermediate ZIPs as independent patches.

User-confirmed final behavior:
- Halo works for Hero and Companion.
- Companion equipment-slot labels are visible and white.
- Backpack cells no longer draw equipment-slot captions over item icons.
- Tapping one occupied Quickbar cell and then another occupied cell swaps bindings for both Hero and Companion.
- The final one-file `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip` payload remains exact in current source.

Current `smali.zip` (`c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`) Grimoire-related file hashes:
- `GrimoireGearV5.smali`: `708312a85cd45441bd05f81bebafc5445a1ff6d7452132824d7814a1148c41c0`
- `GrimoireCompanionGearV5.smali`: `452bcbea8206b989dd520a952dab6037cfdf5cb00f04088db318ab033abeeadf`
- `GrimoireCompanionGearV5$BagDrag.smali`: `19425a95626058b5285c1af3602c9a54ab0b5dfed7dbdc837e28893224aca678`
- `GrimoireCompanionGearV5$BagTap.smali`: `c921e1da80d6c66cad5579da3a8994cd5ab88a4a7256650096320e74b0e568d0`
- `GrimoireCompanionGearV5$EquipmentLongPress.smali`: `36e2bff18402a6c69b65eea6aee17b2c455b7d77aaa3863a3f0ad870973d67a8`
- `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`: `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b`
- `GrimoireCompanionGearV5$SlotTap.smali`: `bcf3100716f4d01df6ff9b6ad538cb500b24656326f7f12f9eec0b2ca1f168f0`
- `CompanionQuickbarHooks.smali`: `20e2f458c79d79b871345aa583de5bb42c046f5c2874f4c6b954ac9148f711a3`
- `CompanionQuickbarDebugLog.smali`: `9202d0409ff7129526741f6fbd95ec4204f004a0e1901548e85b6655717c7264`

These are the hashes of the current cumulative source, not claims that every historical ZIP remains byte-identical. The final runtime checkpoint and current source baseline supersede the older patch-preparation snapshots.


## ItemManager F-005 RestoreNull cleanup candidate — 2026-11-21

- Patch: `ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip`
- ZIP SHA-256: `5302159f96edcd1b785e3a0aa1a7be4ea2d152b8a4660762a4e7656b745660e6`
- One replacement: `smali/net/fdgames/mod/ItemManagerPersistence.smali`
- Clears `ItemStatusManager.owners` for null and unsupported-version snapshots; preserves canonical owner tokens, object bindings and the monotonic `nextInstanceId` counter.
- Static checks passed. Not yet integrated, APK-built or runtime-tested.
- The user's earlier multi-save test is already documented and is not to be repeated; acceptance should verify the new clear/reseed behavior.
- [Patch notes](ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.md) · [Audit](../docs/audits/ITEMMANAGER_RESTORE_NULL_UNKNOWN_2026-11-21.md)


## ItemManager F-016 read-only diagnostics — 2026-11-21

- Patch: `ItemManager_F016_Consistency_Diagnostics_patch_v1_1.zip`
- ZIP SHA-256: `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`
- One replacement: `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali`; payload SHA-256: `3d93bf3f99f9fbc763774059cabcba09c0f7c0dbe4e17995255f3226c12a194f`.
- Prepared against current `smali.zip` SHA `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- Enables existing read-only physical/record scans and adds correct InstanceId validity classification. No new hooks and no mutation/cleanup.
- Static checks passed; no Apktool assembly, APK build, installation or runtime test by the maintainer.
- F-016 remains open pending user runtime logs and full record/physical-slot reconciliation. The original v1 archive (SHA-256 `0d6a5b99c5d70deffff9af1daf19f02d78de51363a28b31fb690cc6b537207ec`) is withdrawn due to inverted InstanceId branching; use v1.1 only.
- [Patch notes](ItemManager_F016_Consistency_Diagnostics_patch_v1_1.md) · [Audit](../docs/audits/ITEMMANAGER_F016_DIAGNOSTICS_PATCH_V1_1_2026-11-21.md) · [Change ledger](../docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md).


## ItemManager lightweight logging patch v1 — 2026-11-22

- Patch ZIP: `ItemManager_Logging_Lightweight_patch_v1.zip`
- SHA-256: `28170d2f033d45bddedbe27a28abab047219b6a4c03e9076597e3afb926cf78e`
- Base `smali.zip` SHA-256: `d36ea6a35033669396bff99f53dec82f48ff2c3edb93b916d34b6601c145abf9`
- Two replacement files: `ItemStatusDebugLog.smali`, `ItemManagerTraceDiagnostic.smali`.
- Verbose file output is disabled by default; diagnostic formatting is skipped. Operation bookkeeping remains enabled for persistence integration.
- Static checks passed. Apktool build and runtime test pending.
- [Patch notes](ItemManager_Logging_Lightweight_patch_v1.md).


## Forge information panel reference — 2026-11-22

| Patch | Status | Documentation |
|---|---|---|
| `forge_panel_patch.zip` | **User screenshot-confirmed; exact payload integrated** in current `smali.zip`. All three files match byte-for-byte. Do not reapply over this source. | [Forge panel reference and construction rules](Forge_Panel_Reference_v1.md) |

- Patch ZIP SHA-256: `363e2a7187e112a9ed8022f3281395aecaa55768e34c9778b2acb4a54dc7e93a`.
- Current source archive SHA-256: `ed6e20a1ca6768cb1a9fed723e62e3f591811f4714f238fb7d1caa7d601349`.
- Payloads: `ForgeWindow.smali`, `ForgeWindow$Close.smali`, `ForgeAssets.smali`; all exact matches in current source.
- The user-provided screenshot confirms the panel's visible layout and contrast in-game. It does not certify unrelated Forge selection/upgrade mechanics or an independent APK build.
- Current source baseline: [BASELINE_2026-11-22_0936.md](../Кузница/BASELINE_2026-11-22_0936.md).


## Forge per-instance stat application — 2026-11-22

| Patch | Status | Documentation |
|---|---|---|
| `Forge_Instance_Stats_ItemManager_patch_v1.zip` | **Prepared candidate; static checks only.** Applies stored per-instance upgrade levels to the existing equipment defense sum and off-hand damage bonus. Apktool build and runtime test pending. | [Patch README](../Кузница/Forge_Instance_Stats_ItemManager_patch_v1.md) |

- Patch ZIP SHA-256: `3f67cadbffdf44b14b6d0b3b0fb4ad2e3941a7920bf90009f2f4adb039a8f8b1`.
- Preparation base: `smali.zip`, SHA-256 `ed6e20a1ca6768cb1a9fed723e62e3f591811f4714f238fb7d1caa7d601349`.
- Replacements: `CharacterInventory.smali`, `ForgeSelectionBridge.smali`.
- Uses existing `FORGE_UPGRADE_LEVEL` status stored in the ItemManager `ItemRecord`; no shared `Rules.Item` definition is modified.
- The patch recalculates cached hero equipment totals after upgrading an equipped item.
- No DEX/APK assembly or in-game validation is claimed. Do not treat this as verified-smali until the user builds and tests it.


## Forge ItemManager diagnostics — 2026-11-22

| Patch | Status | Documentation |
|---|---|---|
| `Forge_Debug_Diagnostics_patch_v1.zip` | Prepared against the current 2026-11-22 Smali archive; diagnostics only. Apktool build/runtime test pending. | [Patch notes](Forge_Debug_Diagnostics_patch_v1.md) |

- ZIP SHA-256: `3ac1f13df9c4e7746081693e2f1e493376577ea0e7c9c2cb7c69949da0ce675a`.
- Base `smali.zip` SHA-256: `ed6e20a1ca6768cb1a9fed723e62e3f591811f4714f23854fb7d1caa7d601349`.
- Output: `Download/Log_ek/forge_debag_N.txt`.
- The patch traces Grimoire selection, capture, InstanceId, status read/write/readback, upgrade guards and finish/clear.
- Source audit found no Grimoire reader or icon badge renderer for `FORGE_UPGRADE_LEVEL`; see patch notes.


## Forge main-hand damage integration — 2026-11-22

| Patch | Status | Documentation |
|---|---|---|
| `Forge_Mainhand_Damage_ItemManager_patch_v1.zip` | Candidate prepared against the current 2026-11-22 Smali archive; static review only. APK build/runtime test pending. | [Patch notes](Forge_Mainhand_Damage_ItemManager_patch_v1.md) |

- ZIP SHA-256: `1ef8be3c75ac835bfceddda0f2e1800993ca3c424f9e9c3d72bef886f0c30348`.
- Base Smali SHA-256: `b0716aff1146a7918093e3ba24bfa2aebd9fa9fa8fdd8d6acdad4ce039fd28d7`.
- Adds per-instance main-hand upgrade level to the inventory-backed min/max damage calculation paths in `CharacterSheet`.
- Adds `MAINHAND_DAMAGE_APPLY` logging and fixes the Forge debug logger newline.
- Does not implement the Grimoire `+N` badge or secondary/proc damage.


## Forge Badge System v1.2 — 2026-11-26

| Artifact | Status | Notes |
|---|---|---|
| `Forge_Badge_Central_Equipment_Fix_v1.zip` | Historical initial patch | Central equipment badges. SHA-256 `9777c4cba532ce2a77854f645f13cfdd2993b98a38192814ef742e2c7b0b3b80`. |
| `Forge_Badge_Central_Equipment_Fix_v1_1_literal_fix.zip` | Corrected patch, user-tested in final cumulative result | Fixes `const/4` literal range for indices 8–11. SHA-256 `7254a4d0b4c769becfadf4d525f002a6634be9a2177212ba883529747dd9929`. |
| `Forge_Badge_Red_Overlay_v1_2_patch.zip` | **Runtime-confirmed by user** | New badges red (`Color.RED`). SHA-256 `0c5291542fe39a7981f2c4f6b244f8b6b3c278f736e11764ababc831f717a737`. |

- [Forge Badge audit](../docs/audits/FORGE_BADGE_AUDIT_2026-11-26.md)
- [Patch details and hashes](Forge_Badge_Patches_v1_2.md)
- The three ZIP binaries are **not hosted in this GitHub commit**; only audit/docs and hashes are recorded. They remain available as conversation attachments.


## ForgeUpgradeData Java Port v3 — Production Clean (2026-11-27)

| Patch | Status | Documentation |
|---|---|---|
| `ForgeUpgradeData_JavaPort_v3_PRODUCTION_CLEAN.zip` | **User runtime-confirmed; accepted stable version.** Probe removed; Grimoire lag gone. | [Audit](../docs/audits/FORGE_UPGRADE_DATA_JAVA_PORT_V3_2026-11-27.md) |

- ZIP SHA-256: `b5a64a180734ba806cb41f9c477e4cbd138a2a0547863b7be5b20f7f9fb1050b`.
- Current source baseline: `EK ENB 3.0_src.zip`, SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`.
- Exact payload match confirmed for `ForgeUpgradeData.smali` and `ForgeItemStatusAdapter.smali`; Java Core classes are already present and probe-free.
- Runtime evidence: InstanceId 117 level 0→1; InstanceId 204 level 2→6; cap 6 enforced. User subsequently confirmed Production Clean works.
- No maintainer-side Apktool build claimed.

## WeaponFX Fire v3 Visual Replacement v0.3 — 2026-12-09

| Patch | Status | Documentation |
|---|---|---|
| `WeaponFX_Fire_v3_Visual_Replacement_v0.3.zip` | Static-validated candidate; user-side Apktool build and runtime visual test pending. | [Fire v3 audit](../docs/weaponfx/WEAPONFX_FIRE_V3_VISUAL_REPLACEMENT_2026-12-09.md) |

- ZIP SHA-256: `9e0ec28d7fd23c7ebffb3a124b30e51f035d9bc1a6dfae0f8d9a0b83464a5962`.
- Exact base: `EK ENB 3.0_src.zip`, SHA-256 `4263c051bf5bbe1e53edb84967c9f1ee32a1b154536d48ede3eeb80ba349cbf5`.
- Four Smali replacements plus README. Fire v2 Light unchanged; Cold loop byte-identical; Shock and Poison unchanged.
- Static label/register/invoke-arity/ZIP checks passed. No Smali assembler, Apktool build or device test was performed by the maintainer.
- The ZIP binary is **not hosted in this GitHub commit**; it is available as a conversation attachment. Verify the actual archive before installation.

## WeaponFX Fire v3.4 Soft Radial Particles — 2026-12-09

| Patch | Status | Documentation |
|---|---|---|
| `WeaponFX_Fire_v3_Soft_Radial_Particles_v0.3.4.zip` | Static-validated visual-fix candidate; build/device validation pending. | [Fire v3.4 audit](../docs/weaponfx/WEAPONFX_FIRE_V3_SOFT_RADIAL_PARTICLES_2026-12-09.md) |

- ZIP SHA-256: `976f222ef71a038da8c1a6b10020b5da2b4df136944d774316accecf9123c1e2`.
- Fixes square particles by replacing the stretched 1x1 pixel with a 48x48 soft radial RGBA sprite; uses Linear filtering and smaller particle sizes.
- Includes four Smali files, new asset `weaponfx/fire_particle_radial_48.png`, and README. Copy the new asset to the game's asset root at the exact internal path.
- Fire v2 Light, Cold, Shock and Poison preserved. The persistent Fire v3 pool and WFXM spawn positions remain.
- No Apktool/DEX build or device test performed by maintainer. ZIP binary remains a conversation attachment, not hosted in this GitHub commit.


## WeaponFX Fire v3.5 Weapon Sheath + Visible Particles — 2026-12-09

| Patch | Status | Documentation |
|---|---|---|
| `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.zip` | Static-validated candidate; user-side build/device test pending. | [Fire v3.5 audit](../docs/weaponfx/WEAPONFX_FIRE_V3_WEAPON_SHEATH_PARTICLES_2026-12-09.md) |

- ZIP SHA-256: `65cd6e74d836f8ea9bb443f65aeb0c03dd73de03f83b75fad3e070c57e6ad74c`.
- Adds two-layer warm sheath sampled from up to 24 WFXM points per frame; particle sprite scale increased to 12% of the weapon's larger dimension.
- Includes four Smali files, radial PNG asset and README. Asset path remains `weaponfx/fire_particle_radial_48.png`.
- Fire v2 Light, Cold, Shock and Poison preserved. Static label/register/ZIP checks pass; no maintainer-side Apktool build or device test.
- ZIP binary remains a conversation attachment, not hosted in this GitHub commit.


## WeaponFX Fire v3.5.1 Invoke-Range Build Fix — 2026-12-09

| Patch | Status | Documentation |
|---|---|---|
| `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.1.zip` | Static-validated build-fix candidate; user-side Apktool build pending. | [Invoke-range fix audit](../docs/weaponfx/WEAPONFX_FIRE_V3_5_1_INVOKE_RANGE_FIX_2026-12-09.md) |

- ZIP SHA-256: `d32c023124df7dd48531876ce7b0737d01f8528ac38a25c7d41b33da23416e70`.
- Fixes two six-word Batch.draw calls by using contiguous `invoke-interface/range {v10 .. v15}`.
- ZIP CRC, invoke word-count and label audits pass. No maintainer-side Apktool build or device test.
- Includes four Smali files and the required radial PNG asset. Replace the complete set; do not mix with v0.3.5.


## WeaponFX Fire v3.5.2 Mask Coordinate Fix — 2026-12-09

| Patch | Status | Documentation |
|---|---|---|
| `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.2.zip` | Static-validated coordinate-fix candidate; user-side build/runtime confirmation pending. | [Mask coordinate audit](../docs/weaponfx/WEAPONFX_FIRE_V3_5_2_MASK_COORDINATE_FIX_2026-12-09.md) |

- ZIP SHA-256: `22a76b2d2ab5c0b987985ef0071be1497569a8b5234ccead2c01845c13d0cb5f`.
- Fixes the sheath's packed mask coordinate scale from 1/65535 to 1/140, matching existing WeaponFX decoders.
- ZIP CRC PASS; modified pool label audit PASS. No maintainer-side Apktool build or device test.
- Complete six-file set including radial PNG; replace v0.3.5.1 files as a unit.
