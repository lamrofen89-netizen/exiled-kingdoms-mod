# ItemManager audit archive

This directory contains the complete source-document archive transferred from the ChatGPT Library folder `/Exiled kingdoms mod/Аудит` and the additional audit Markdown files attached separately in the project conversation.

## Start here

- [F-016 read-only physical/record diagnostics patch v1.1](../audits/ITEMMANAGER_F016_DIAGNOSTICS_PATCH_V1_1_2026-11-21.md) — enables the current audit hooks, adds InstanceId validity classification, and records the next runtime test matrix. The first v1 artifact is withdrawn; use v1.1 only.

- [2026-11-21 HeroEquipmentItemBridge VerifyError and physical consistency runtime check](../audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md) — current user-tested one-file correction and open inactive-companion persistence question. Note that its `item_manager_debug_4.txt` is a different upload from the historical 2026-11-17 F-012/F-017 Log 4.
- [Physical Consistency Fix v1 patch notes](../../patches/ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.md).
- [Patch registry and Smali change ledger](PATCH_CHANGE_LEDGER.md) — exact ZIP hashes, source-archive comparisons and integration status.
- [Finding status crosswalk](FINDING_STATUS_CROSSWALK.md) — what later patches changed, what remains open, and stale/conflicting finding-register entries.
- [Latest lifecycle follow-up: F-005 and F-012](updates/ItemManager_Lifecycle_F005_F012_2026-11-17.md) — current-source evidence and corrected conclusions.
- [F-006 PhysicalAudit output recheck](updates/ItemManager_Audit_Update_2026-11-19_F006_PhysicalAudit_Output.md) — confirms the remaining line-concatenation defect and partial owner context from adjacent trace rows.
- [F-008 Ground Loot capacity guard audit](updates/ItemManager_Audit_Update_2026-11-19_F008_CapacityGuard.md) — confirms the helper has no callsites and records the separate player/NPC loot creation routes.
- [Latest lifecycle/transfer audit: F-012–F-017](updates/ItemManager_Audit_Update_2026-11-17_F012_F017_Companion_Transfer_Lifecycle.md) — active Companion Exchange paths, Hero owner-binding gap, orphan persistence and Ground Loot restore ordering.
- [F-018 reachability check](updates/ItemManager_Audit_Update_2026-11-17_F018_CharacterWindow_Reachability.md) — closed as unreachable: current CharacterWindow opens the companion bag, not an existing Ground Loot object.
- [F-013/F-014/F-015/F-024 runtime evidence](updates/ItemManager_Audit_Update_2026-11-17_F013_F014_F015_F024_Runtime_Evidence.md) — F-014 TAKE and F-015 STORE/swap paths confirmed in logs 2/3; F-013 and F-024 remain conditional without a natural trigger.
- [F-012/F-017 post-restore hook review](updates/ItemManager_Audit_Update_2026-11-17_F012_F017_PostRestore_Hook_Review.md) — exact current-Smali load order and minimal two-helper post-restore candidate.
- [F-012/F-017 Log 4 runtime confirmation](updates/ItemManager_Audit_Update_2026-11-17_F012_F017_Log4_Runtime_Confirmation.md) — Hero backpack/equipment bind before grimoire; 109 records including 36 Ground Loot records preserved exactly across restore/post-restore snapshots; missing-record fallback remains untested.
- [F-016 equipment transition trace](updates/ItemManager_Audit_Update_2026-11-17_F016_Equipment_Transition_Trace.md) — latest Smali archive review; Lost Inventory bridge coverage and a conditional companion unequip path that can move stale bag metadata into an empty equipment key.
- [F-012/F-017 candidate patch v1](updates/ItemManager_PostRestoreSync_F012_F017_patch_v1.md) — one-file Serializer patch; ZIP verified and runtime-confirmed by Log 4.
- [F-023/F-025/F-027 status](updates/ItemManager_Audit_Update_2026-11-17_F023_F025_F027_Status.md) — F-023 closed for the checked TMX archive, F-025 cancelled by user, F-027 remains undefined.
- [Runtime journal: Log 12/13 Ground Loot roundtrip](../audits/ITEMMANAGER_LOG12_LOG13_GROUND_LOOT_ROUNDTRIP_2026-11-17.md) — Companion equipment → Ground Loot → save/load → Hero equipment, InstanceId 22 preserved.

1. [Audit protocol for AI agents](protocol/README_ItemManager_Audit_Protocol_AI_Agents.md)
2. [Current source/version matrix and compatibility warning](BASELINE_MATRIX.md)
3. [Current project roadmap v4](roadmap/ItemManager_Project_Status_Roadmap_2026-11-17_v4.md) — supersedes v3 with the current Smali SHA, log 2/3 findings and F-012/F-017 candidate patch.
4. [Latest chronology correction handoff](chronology/ItemManager_v3_Chronology_Correction_Handoff-1.md)
5. [Latest InstanceId eligibility ADR v2](adr/ItemManager_ADR_InstanceId_Eligibility_2026-11-17_v2.md)
6. [Latest audit updates: F019](updates/ItemManager_Audit_Update_2026-11-17_F019.md) and [F025/F022](updates/ItemManager_Audit_Update_2026-11-17_F025_F022.md)
7. [F-022 reachability completion: exact quest and world resources](updates/ItemManager_Audit_Update_2026-11-17_F022_Quest_World_Completion.md) — exact-version quest/rumor data checked; no supplied-data invocation found.

## Archive layout

- `protocol/`: audit protocol.
- `archive/source-baseline-2026-11-14-15/`: original Library documents, preserved under their original filenames. These documents describe the earlier Smali source hash shown in the baseline matrix.
- `continuations/`: continuation files v1.31 and v1.32 that were attached separately and had not been copied into the Library folder.
- `adr/`: InstanceId eligibility architecture decision records.
- `updates/`: dated finding updates and LoadLifecycle patch notes.
- `roadmap/`: roadmap snapshots v1, v2 and v3. The unversioned v1 file existed twice in the Library/conversation inventory with matching content; one canonical copy is stored here.
- `chronology/`: correction handoff concerning the chronology of IntegrationGaps patch v3.

## Preservation rules

The imported source documents were copied as source material, not silently rewritten to match the current Smali archive. Versioned files are retained rather than collapsed into a single "latest" document. When two copies of the same unversioned roadmap were found, their displayed content matched and only one canonical copy was retained.

Do not treat the historical audit archive as proof that every finding was revalidated against the 2026-11-17 source. Use the baseline matrix and the latest dated updates to understand what is current. Preserve the original audit text; record corrections in dated updates or new versions.

## Scope boundaries

Armor-set auditing remains deferred until ItemManager and equipment upgrades are complete. Hybrid map research, dungeon generation and other mod subsystems must remain in their own documentation trees.
