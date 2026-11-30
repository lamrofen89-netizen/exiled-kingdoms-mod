# Audit index

Current audits and historical records for the Exiled Kingdoms Android/Smali project.

## Forge roadmap

- [Forge expansion roadmap — 2026-11-26](FORGE_ROADMAP_2026-11-26.md) — planned expansion sequence; elemental damage/resistance integration is next, with the remaining features explicitly not yet specified.

## Current

- [ItemManager Container TAKE and Late-Seed Follow-up — 2026-11-30](ITEMMANAGER_CONTAINER_TAKE_LATE_SEED_FOLLOWUP_2026-11-30.md) — current-build runtime confirmation still needed for Map/World TAKE; late dynamic-quest insertion is conditional coverage gap; duplicate `alchemy_chest` construction is static but reachability unconfirmed.

- [ItemManager Container Membership Boundary Follow-up — 2026-11-30](ITEMMANAGER_CONTAINER_MEMBERSHIP_BOUNDARY_FOLLOWUP_2026-11-30.md) — static-confirmed missing exact current-collection membership checks in Map/World container binding; gameplay defect not confirmed, no patch.

- [ItemManager Owner-specific Bridges — 2026-11-30](ITEMMANAGER_OWNER_SPECIFIC_BRIDGES_2026-11-30.md) — static key review for Hero, Companion, Ground Loot, map/world containers and Lost Inventory; no confirmed defect, with a fail-closed container rebind lifecycle risk noted.

- [ItemManager Persistence and Owner Lifecycle Follow-up — 2026-11-30](ITEMMANAGER_PERSISTENCE_OWNER_LIFECYCLE_FOLLOWUP_2026-11-30.md) — static review of OwnerRegistry bind/unbind/clear/reset, legacy migration, and scoped Ground Loot capture/restore; no new confirmed defect found.

- [ItemManager Restore Fallback and IMJ5 diagnostic review — 2026-11-30](ITEMMANAGER_RESTORE_FALLBACK_AND_IMJ5_REVIEW_2026-11-30.md) — current source audit: Create/Replace Core static review, IMJ5 marker semantics, and a static stale-state risk in null/unknown-version restore; focused reset patch prepared, runtime pending.

- [IMJ4 ValidatedSwapCore revalidation and SwapSlot Java-Core candidate — 2026-11-29](IMJ4_VALIDATED_SWAP_CORE_REVALIDATION_AND_SWAP_SLOT_NEXT_2026-11-29.md) — confirms ValidatedSwapCore was already in baseline/runtime exercised; records the next same-owner SwapSlot Java-Core Type B candidate and validation.

- [Forge Upgrade UI Display Audit — 2026-11-25](FORGE_UPGRADE_UI_DISPLAY_2026-11-25.md) — Forge UI audit; runtime TEST 01 Hero card PASS, TEST 02 Companion card PASS, TEST 03 transfer preservation PASS/CLOSED, TEST 04 Shop Sale grouping + selected quantity PASS/CLOSED, TEST 05 containers/ground items PASS/CLOSED, TEST 06 Hero equipped tooltip + elemental icons PASS/CLOSED. Remaining runtime checklist: Hero/Companion badges, Quickbar, CharacterWindow tooltip contexts, ForgeWindow, custom Exchange display.

- [ItemManager physical consistency and HeroEquipmentItemBridge VerifyError — 2026-11-21](ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md) — one-file correction integrated byte-for-byte in current source; cumulative ItemManager patch changes owner-confirmed as previously tested.
- [Independent ItemManager restart validation, logs 16/17 — 2026-11-21](ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md) — save/full-stop/fresh-load succeeds; stale ItemRecords in physically empty Companion bag slots remain an open reconciliation issue.
- [Deepfrost Cognac Ground Loot / InstanceId eligibility — 2026-11-17](ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md) — resolved and runtime-confirmed by the project owner.

## Historical

- [ItemManager Logs 67, 69 and 73 — 2026-11-13](ITEMMANAGER_LOG67_69_73_2026-11-13.md) — tied to the 2026-11-13 Smali baseline; retain as evidence history, not current source truth.
- [Stackable InstanceId guard v1](ITEMMANAGER_NO_STACKABLE_INSTANCEID_GUARD_v1.md) — historical patch audit; consult current source before reusing implementation details.

Historical audits must not be silently rewritten. When new evidence supersedes an old conclusion, update the current status documents and add a new dated audit.


Current-source note (2026-11-21): the project owner confirms that the ItemManager changes represented in the latest `smali.zip` were already validated in the preceding project conversations. See [source baseline matrix](../SOURCE_BASELINE_MATRIX.md) and [patch change ledger](../itemmanager-audit/PATCH_CHANGE_LEDGER.md). Do not reopen completed patch tests without new evidence.


Current-source note (2026-11-21): the project owner confirms that the ItemManager changes represented in the latest `smali.zip` were already validated in the preceding project conversations. See [source baseline matrix](../SOURCE_BASELINE_MATRIX.md) and [patch change ledger](../itemmanager-audit/PATCH_CHANGE_LEDGER.md). Do not reopen completed patch tests without new evidence.


- [F-005 RestoreNull / Unknown-Version audit](ITEMMANAGER_RESTORE_NULL_UNKNOWN_2026-11-21.md): prior multi-save legacy-load test recovered and reconciled; one-file cleanup candidate prepared, pending user build/runtime acceptance.


- [ItemManager Log 21 final physical consistency — 2026-11-22](ITEMMANAGER_LOG21_FINAL_PHYSICAL_CONSISTENCY_2026-11-22.md): compact closure record for F-016 after save/restore and all-owner physical inventory checks.


- [Forge Badge System v1.2 — 2026-11-26](FORGE_BADGE_AUDIT_2026-11-26.md) — all badge contexts user-confirmed working; central equipment literal correction and red badge standard verified in-game; test stage closed.


## Camera subsystem

- [Camera subsystem status, zoom-control patch lineage, and camera/render visibility continuation plan](../camera/README.md) — source audit dated 2026-11-26. The camera zoom Settings v4 payload is integrated in the supplied source; render visibility research remains open.


## Java migration integration candidates

- `java-migration/integration/ForgeUpgradeData_JavaIntegration_v1/` — first candidate that switches the existing Smali ForgeUpgradeData API to Java core through a concrete ItemStatusManager adapter. Java compile/link PASS; D8/APK/runtime pending. **Do not install Smali delegate without classes4.dex.**

- [Forge elemental damage/resistance Java research checkpoint — 2026-11-27](FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md) — audit-first research started from existing GitHub audits; current-source verification pending.

- [Forge elemental/resistance research — rules data audit update](FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md) — `rules.zip` audited; counts of primary elemental, secondary typed damage, item typed damageBonus, and resistance-bearing rows recorded.


- [Forge elemental/resistance research — legacy balance-data exclusion rule (2026-11-27)](FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md) — exclude legacy dialog-Forge "+1/+2/+3" equipment from new-system balance samples; data rows remain untouched.


## Java migration

- [ItemManager Java Migration Audit — 2026-11-27](ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md) — current-source architecture, public API footprint, migration phases and invariants. Static audit complete; Java implementation not started.
- [ItemManager Java Transfer/Owner Adapter Contract — 2026-11-27](ITEMMANAGER_JAVA_TRANSFER_OWNER_CONTRACT_2026-11-27.md) — exact-slot transfer rules, stable-owner boundary, failure semantics and next prototype test matrix.
- [ItemManager Transfer Core Runtime + Next Swap Prototype — 2026-11-28](ITEMMANAGER_TRANSFER_CORE_RUNTIME_AND_NEXT_SWAP_2026-11-28.md)


- [Diagnostic coverage rule and SwapSlot/MoveSlot patch — 2026-11-29](DIAGNOSTIC_COVERAGE_SWAP_MOVE_2026-11-29.md) — establishes mandatory diagnostic review for every new patch; adds actual facade-path markers and before/after snapshots for SwapSlot and MoveSlot. Static validation passed; user build/runtime pending.


- [Diagnostic VerifyError correction — 2026-11-29](DIAGNOSTIC_COVERAGE_VERIFYERROR_FIX_2026-11-29.md) — fixes missing ItemRecord casts in the diagnostic facades; original diagnostic ZIP must not be used.

- [ItemManager Record Create/Replace seam audit — 2026-11-29](ITEMMANAGER_RECORD_CREATE_REPLACE_SEAM_2026-11-29.md) — targeted mutation census and Type B v1 candidate; static validation and 53 synthetic checks PASS, runtime acceptance pending.

- [ItemManager Record Create/Replace diagnostic coverage follow-up — 2026-11-29](ITEMMANAGER_RECORD_CREATE_REPLACE_SEAM_2026-11-29.md) — seven gameplay scenarios mapped; v2 adds explicit guard-bypass and owner-map-create markers; static validation PASS, runtime pending.

- [ItemManager Record Create/Replace + Ground Loot startup crash guard — 2026-11-29](ITEMMANAGER_RECORD_CREATE_REPLACE_SEAM_2026-11-29.md) — startup ClassCastException chain audited; combined load guard patch prepared; static PASS, runtime pending.

- [ItemManager Lifecycle Reset Core v1 — 2026-11-30](ITEMMANAGER_LIFECYCLE_RESET_CORE_V1_2026-11-30.md) — source-backed null/unknown restore and New Game lifecycle reset candidate; M-first reset, IID counter, Registry/seed cleanup, generation; static PASS, runtime pending.

- [ItemManager Lifecycle Reset Core v1 — with logging — 2026-11-30](ITEMMANAGER_LIFECYCLE_RESET_CORE_V1_2026-11-30.md) — dedicated buffered lifecycle log; current candidate supersedes no-log archive; static checks PASS, build/runtime pending.

- [ItemManager MoveSlot Java-Core v1 — 2026-11-30](ITEMMANAGER_MOVESLOT_JAVA_CORE_V1_2026-11-30.md) — low-risk adapter/core relocation candidate; 5/5 model scenarios and static validation pass; user build/runtime pending.
