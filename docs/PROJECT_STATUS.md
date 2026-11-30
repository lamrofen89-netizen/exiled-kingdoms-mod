## CURRENT HANDOFF UPDATE — 2026-11-30 (ItemManager runtime acceptance + MoveSlot Java-Core candidate)

- Latest user source: `EK ENB 3.0_src.zip`; SHA-256 `11e113f0d34528a4f4966502153dcb2ee6123693a7c3e1e5b3ab30b08a342ea5`; ZIP CRC PASS; 150 mod Smali classes inspected; source layout `smali/` + `smali_classes2/`.
- User confirms additional runtime tests PASS: drop window, storage containers, world containers, inventory-to-inventory transfer. Forge upgrade status writes/readbacks successfully. No new crashes reported.
- These tested paths are accepted; do not repeat them absent regression.
- Current candidate: `ItemManager_MoveSlot_JavaCore_v1_candidate.zip`, SHA-256 `9605ba1d853e67b56f72f934fafaf1928c05b663670dd1f8d9df40024eeb5fd2`.
- Candidate delegates `ItemManagerMoveSlotAdapter.moveSlotRecordCore` to new `ItemManagerMoveSlotCore` in `smali_classes2`, preserving exact previous semantics: existing owner map only; source removal; exact record-reference move to destination; destination replacement; no identity/map creation.
- Model tests: 5/5 PASS. ZIP CRC and static checks PASS. APK build/runtime pending user.
- Next acceptance: Apktool M build; move a Forge-upgraded item between slots and verify InstanceId/status; optionally test occupied destination replacement. No need to rerun accepted drop/container/transfer tests.
- D8 remains rejected. Keep migration Java-first with manually integrated Smali cores and thin facades.
- Cold-start supplement: `docs/COLD_START_CURRENT_2026-11-30.md`; audit: `docs/audits/ITEMMANAGER_MOVESLOT_JAVA_CORE_V1_2026-11-30.md`.

## CURRENT HANDOFF UPDATE — 2026-11-30 (Status Mutation Core VerifyError correction)

- User runtime crash while attempting Forge upgrade: `VerifyError` in `ItemManagerStatusMutationCore.constructor()`.
- Root cause confirmed in BOTH new static utility classes: constructor method was mistakenly named `constructor()V` instead of JVM/Smali `<init>()V`. The method body called `Object.<init>` on an uninitialized receiver from a method not recognized as a constructor, triggering verifier rejection before mutation logic.
- Corrected patch: `ItemManagerStatusMutationCore_v1_WithLogging_registerfix_VerifierFix.zip` SHA-256 `6ce768b521b0444d947743d7112dbb786f6e8ee50b986d18eb87309a885dd125`.
- Both helper constructor names corrected. Existing range-invoke register fix and dedicated logging retained. ZIP CRC PASS; four changed-only files; static scan confirms no remaining bad constructor-name pattern.
- This supersedes the registerfix-only archive. Install/build ONLY the VerifierFix ZIP. No APK build/assembly by assistant.
- If build succeeds, continue the already planned single runtime test: launch, Forge upgrade, optional status overwrite, verify other status retention, save/load; collect `ItemManagerStatusMutation_log_N.txt`. No need to repeat tests just for logs.



## CURRENT HANDOFF UPDATE — 2026-11-30 (Status Mutation Core v1 candidate)

- Current user-provided baseline: `EK ENB 3.0_src.zip`, SHA-256 `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`, 5,020 ZIP entries / 4,797 Smali files; ZIP CRC PASS.
- Lifecycle Reset Core v1 with logging is **USER-CONFIRMED RUNTIME PASS**. Logs `ItemManagerLifecycle_log_1` and `_2` show New Game reset and repeated Restore reset; generation advances; v1 restore and null/legacy restore branches pass. Unknown-version restore remains deferred. Exact item A→B→A verification is not claimed from lifecycle logs alone.
- Next candidate: `ItemManagerStatusMutationCore_v1_CurrentBaseline.zip`, SHA-256 `ec4ea95b597cbe0e7eca063a3f12d2a77912137a6a5a591b538ae5d631b2bf53`. Only facade `ItemStatusManager.smali` and new `smali_classes2/.../ItemManagerStatusMutationCore.smali` plus README.
- Java-equivalent tests: 13 assertions PASS. Static checks and ZIP integrity PASS. **APK build/install/runtime pending user.**
- Audit: `audits/ITEMMANAGER_STATUS_MUTATION_CORE_V1_2026-11-30.md`.
- Do not repeat Lifecycle Reset Core tests absent regression. Continue small Java-Core migration blocks; D8 remains rejected.

# CURRENT CHECKPOINT — 2026-11-30 (Transfer Core v4 accepted; Lifecycle Reset Core candidate)

- Current inspected baseline: `EK ENB 3.0_src.zip`, SHA-256 `24cbbd727ba5fec75673833afbf0e6d0a343ea2b00daa95703c5457e9faf6075`; 5,018 entries / 4,795 Smali files; ZIP CRC PASS.
- Alternate uploaded archive `EK ENB 3.0_src(20261129-164135).zip`: SHA-256 `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`; 5,017 entries / 4,794 Smali. It removes `ItemManagerRecordCreateReplaceCore.smali` and differs in five files; current patch target is the first archive.
- Transfer Core v4 Clean Current Baseline LoggingOnly: user installed, APK build confirmed, game launch confirmed. Patch SHA `76a6845060d8193b32903065e27ee8d5765e5eb1c440fccbbb82d8335c2b5946`. Build/startup accepted; no new transfer-scenario test claimed.
- Lifecycle Reset Core v1 candidate: `ItemManager_LifecycleResetCore_v1_CurrentBaseline.zip`, SHA `7099a406e5ffa02dd55069f0cc89a0f182a62b13281253e7d5235d3c6b04a1c3`. Static PASS, model 8 scenarios/22 assertions PASS. No build/install/runtime yet.
- Next acceptance: build lifecycle patch; test version-1 save restoration, legacy/null restore after another save in same process, unsupported version, New Game reset, and consecutive save loads. See the dated lifecycle audit.


- Latest user source `EK ENB 3.0_src.zip`: SHA-256 `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`; 5,018 ZIP entries / 4,795 Smali files; ZIP integrity PASS.
- User confirmed ItemManager inventory performance is now fast after Quiet Default Logging v2. Keep detailed logging disabled by default.
- Logs #5: sampled Transfer Core V2 operations SUCCESS; Forge sample capture/read/upgrade/readback succeeded, level 0→1. No new runtime failure identified.
- Create/Replace Core static review: same-item reuse preserves exact record/IID/status; create-enabled missing/mismatch allocates a new shared IID and replaces; read-only missing/mismatch returns null. No core logic defect found in this pass.
- IMJ5 diagnostic debt: BYPASS_EMPTY_ITEM marker is emitted at method entry (not a true empty-item branch); legacy CREATE marker conflates create and replace; OWNER_MAP_CREATE is a pre-allocation marker, not postcondition.
- Static risk: null/unknown-version ItemManager persistence restore does not clear existing records or reset nextInstanceId, so stale state can survive loading a save without compatible sidecar data in the same process. Candidate `ItemManager_LegacyRestore_Reset_v1.zip` prepared (one Smali file + README); ZIP integrity PASS. No assembler/APK/runtime validation.
- Audit: `docs/audits/ITEMMANAGER_RESTORE_FALLBACK_AND_IMJ5_REVIEW_2026-11-30.md`.
- - Follow-up static audit (2026-11-30): OwnerRegistry bind/unbind/clear/reset and legacy migration reviewed; Ground Loot capture/restore is level-prefix scoped and validates against present Loot objects before scoped merge. No new confirmed defect. Diagnostic issue only: invalid-entry `removedIndex` label counts processed entries, not raw list position. Audit `docs/audits/ITEMMANAGER_PERSISTENCE_OWNER_LIFECYCLE_FOLLOWUP_2026-11-30.md`.
- Owner-specific bridge audit (2026-11-30): keys for Hero/Companion/Ground Loot/map/world/Lost owners reviewed; no confirmed collisions/defects. Container rebind guard is fail-closed; object reuse risk unproven. Audit `docs/audits/ITEMMANAGER_OWNER_SPECIFIC_BRIDGES_2026-11-30.md`.
Next: focused legacy/unknown restore reset runtime check if a suitable save exists; otherwise continue static persistence/OwnerRegistry audit. No accepted MoveSlot/SwapSlot/Hero Equip or previous IMJ5 scenarios need repeating.


- Container membership boundary follow-up (2026-11-30): Map/World bridge validation gaps are static-confirmed (no exact current collection membership check); no runtime defect confirmed and no production patch. Requirements: exact current MapContainer object membership/current level; read-only WorldContainer membership+ID; preserve mismatch refusal; do not guard cleanup or Ground Loot constructor merge exception with generic membership. Audit `ITEMMANAGER_CONTAINER_MEMBERSHIP_BOUNDARY_FOLLOWUP_2026-11-30.md`.


- Container TAKE/late-seed follow-up (2026-11-30): one-time Map/World seed mitigation is static; current-build runtime confirmation for MapContainer TAKE and WorldContainer TAKE remains open. Conditional gap: later dynamic-quest item insertion into an already-seeded MapContainer may bypass seeding; item eligibility unknown. F-022 `alchemy_chest` reachability was checked against exact-version supplied data and no caller was found; do not repeat the audit or patch/test absent new evidence. F-025 is dormant for routine ItemManager development; existing research is sufficient for Java migration, with only narrow clarification if a concrete migration question or contradictory evidence arises. Audit `ITEMMANAGER_CONTAINER_TAKE_LATE_SEED_FOLLOWUP_2026-11-30.md`.

---



## IMJ4 revalidation and next module — 2026-11-29

- `ItemManagerValidatedSwapCore` was already present in the current baseline and called from the synchronized facade. The previously prepared v5 candidate is redundant and removes diagnostics; **do not install v5**.
- Current runtime logs `item_manager_debug_4.txt` and `item_manager_debug_6.txt`: 12 IMJ4 calls, no mismatch/invalid-owner flags. This validates the existing helper path in the reported session.
- Expanded Java-equivalent standalone validation: 21 checks PASS for validated swap behavior and edge cases.
- **Next module: unvalidated same-owner SwapSlot mutation**. New Type B candidate `IMJ4_SwapSlot_JavaCore_TypeB_v1.zip`, SHA-256 `1e8130272b89e0adbe01f38c3baba71c97c97c8342d5bbebcaa237f9222ec184`. Changes only `ItemManagerSwapSlotAdapter.smali` delegation and new `ItemManagerSwapSlotCore.smali` under `smali_classes2`, plus README. Java compile/tests: 10 checks PASS. Static register/label/invoke/signature and ZIP checks PASS.
- User build/runtime gate pending. No Apktool M assembly, APK build, install or runtime test performed by assistant.
- Audit: `docs/audits/IMJ4_VALIDATED_SWAP_CORE_REVALIDATION_AND_SWAP_SLOT_NEXT_2026-11-29.md`.

---
# CURRENT CHECKPOINT — 2026-11-29: Hero Equip Java-Core migration accepted; next module planned

- **Hero Equip Java-Core: USER-CONFIRMED RUNTIME PASS.** ConstFix3 built with Apktool M and user reports equipment selection/equip swap works in game. Duplicate itemId/different InstanceId regression resolved using explicit source/destination context; vanilla physical equip unchanged.
- Accepted tested patch: `HeroEquip_InstanceId_JavaCore_Smali_Candidate_v1_ConstFix3.zip`, SHA-256 `9fe7c94112c6652ae628f6567c386bc7eda3d73f80ceba12b820841b59086155`.
- Current inspected source baseline: `EK ENB 3.0_src.zip`, SHA-256 `846828400fb4e9bb4f3bc653c154461b3fd0190747306534142479844e701e49`; 5,016 entries, 4,793 Smali files, CRC PASS.
- Java Core separately tested: 30 assertions PASS. The integration uses a thin Smali adapter/helper under the existing `smali_classes2` tree. D8 remains rejected; this is a manual Java-Core-to-Smali implementation workflow, not automated conversion.
- **Next candidate: ItemManagerValidatedSwapCore mutation logic.** Java prototype previously passed 14 assertions. Migrate only the validated swap mutation behind the existing synchronized facade. Preserve facade signatures, lock, owner resolution, logging, existing owner map and exact ItemRecord references. Keep Transfer Core unchanged. Next gate: re-inspect exact baseline and prototype/tests, build a focused integration plan, then prepare a Type B patch after static validation.
- Audit: `docs/audits/HERO_EQUIP_INSTANCEID_TRANSACTION_CORE_2026-11-29.md` updated with runtime acceptance and migration milestone.

---

# CURRENT CHECKPOINT — 2026-11-28: IMJ4 / migration pipeline decision

- **D8 rejected.** Do not route Java migration through Java→DEX/D8. Accepted direction is Java source with Smali as the integration artifact in the existing Apktool M workflow.
- Current baseline: `EK ENB 3.0_src.zip`, SHA-256 `76aabc415d62fedff6bd085afd68192f2f1f694719166788318d9d798d3f77fc`; 5,012 ZIP entries; 4,789 Smali files; CRC PASS.
- Transfer Core remains unchanged. Latest successful launch/load/map/save batch showed no new VerifyError; no transfer transaction markers were captured in that batch. Prior runtime checkpoint: 11/11 logged transfer operations succeeded.
- Next candidate: IMJ4 `ItemManagerValidatedSwapCore`, mutation extracted from `ItemStatusManager.swapSlotsAcrossOwnersValidated`. Java prototype test: 14 assertions PASS. Prototype-only, not production-integrated.
- Next gate: validate the non-D8 Java→Smali workflow and exact facade/ItemRecord contract, then prepare a narrow Type B patch only if the generated/translated Smali can be statically checked. User performs Apktool M build and runtime tests.
- Package for transition: current baseline archive + IMJ4 prototype + handoff notes; raw logs/crashes excluded.

---

## 2026-11-27 Java migration checkpoint

### IM-JA2 adapter prototype update

- Added standalone shared-state adapter prototype for clear/move/swap record operations. It uses the existing Manager `owners` map and preserves record references; no duplicate state is created.
- Java compile and test passed: **11 checks**. Prototype only; not DEX/APK/runtime tested and not installable.
- Files: `java-migration/prototypes/IMJA2/`.
- Next step remains exact façade-path review and selecting a low-risk method for integration behind the unchanged Smali wrapper.

 (newer than historical sections below)

- Current source baseline: `EK ENB 3.0_src(1).zip`, SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`; 5,001 ZIP entries / 4,778 Smali files; CRC passed.
- ItemManager IM-J1 Java StateCore remains a standalone prototype, not an APK patch. Tests: 51 checks passed in its standalone validation; no DEX/Smali integration or APK/runtime test.
- DTO/Facade compatibility audit completed. Keep existing Smali `ItemStatusManager`, `ItemRecord`, `ItemStatus` contracts during first migration stage. Existing external references make replacing fields/DTOs or duplicating the state map unsafe.
- New audit: [ItemManager Java DTO/Facade Compatibility Boundary](audits/ITEMMANAGER_JAVA_DTO_COMPATIBILITY_BOUNDARY_2026-11-27.md).
- Next: build/test the adapter boundary against the exact existing DTO/state references, then migrate a carefully chosen low-risk operation behind the unchanged façade.

---

# Project status and handoff

**Last consolidated:** 2026-11-21. This is the current handoff snapshot. It distinguishes source inspection, static validation, and user-reported runtime confirmation.

## Current supplied source baseline (2026-11-21 20:35)

User-supplied archive: `smali.zip`, after the radial cooldown and Grimoire updates.

- Size: **5,645,526 bytes**
- ZIP entries: **4,943**
- Smali files: **4,726**
- ZIP CRC: passed.
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`

This supersedes the earlier same-day `smali.zip` baseline SHA `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876`. The current archive contains the exact HeroEquipmentItemBridge VerifyError correction payload byte-for-byte. Four additional ItemManager classes were modified alongside HeroEquipmentItemBridge, and ItemManagerPhysicalResolver.smali was added in the same update. The maintainer verified source/archive integrity, not an APK build.

## Grimoire interaction unification — active work 2026-11-18

- Prior Hero Grimoire interaction research was performed in the conversation “Аудит холодного старта”. The repository does not yet contain a complete standalone transcription of that audit. Do not interpret the missing standalone document as missing research or restart the Hero audit from zero. Continue from the recovered conversation findings and reconcile them with the current source.
- Historical patch-preparation baseline: `smali(20261117-201522).zip`, SHA-256 `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`. The latest 2026-11-19 upload is a newer source snapshot; the v2 patch has not been independently rebuilt or runtime-tested against it.
- At the historical patch-preparation baseline, Companion had bag↔bag and bag↔quickbar drag only. The latest 2026-11-19 archive now contains the equipment drag target codes and the `dragEquipFromBag`, `dragEquipFromQuickbar`, and `dragUnequipToBag` routes described by v2. Exact patch-ZIP payload equality was not checked in this pass.
- Corrected patch: `Grimoire_Companion_Equipment_Drag_patch_v2.zip`, SHA-256 `8f9e742a1c386b7d5f1c1399cd4979f83071e66f0554ac3ac50433af4945d540` (see [implementation update and build-fix notes](grimoire-unification/updates/2026-11-18_companion_equipment_drag_v1.md)). v1 failed Apktool M because one six-word invoke used the non-range form; v2 stages contiguous `v0..v5` and uses `invoke-direct/range`.
- Patch changes only `GrimoireCompanionGearV5.smali` and `GrimoireCompanionGearV5$BagDrag.smali`. It adds equipment drag sources/targets, bag→explicit equipment-slot drop, and equipment→chosen empty bag-cell drop via existing companion operations.
- Static checks passed: ZIP CRC, method balance, branch-label validation, in-archive method-reference validation, register-range scan, and scan for non-range invokes with more than five register words.
- Not independently assembled with Apktool and not runtime-tested against the latest uploaded archive. Equipment→occupied bag swaps and Hero-equivalent accepted-target highlighting remain pending.
- The earlier `Grimoire_Unified_Bag_Movement_patch_v1.zip` is superseded/abandoned; do not install or combine it.

## Patch/source history

- [ItemManager patch registry and Smali change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md) now records the 2026-11-19 source archive and exact post-restore patch match.
- The current source contains exact file payloads from the GainItem/Companion patch, equipment-only InstanceId eligibility patch, Cognac Ground Loot patch, and post-restore hooks as recorded in the ItemManager audit docs.
- The latest uploaded source independently confirms an exact `Helpers/Serializer.smali` match for `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip`; F-012/F-017 hooks are source-integrated. Runtime status remains tied to the exact APK tested.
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


## Continuity correction — 2026-11-19

The detailed recovery state is maintained in [COLD_START.md](COLD_START.md). Key corrections:

- Latest source baseline remains the 2026-11-19 `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d` (5,629,305 bytes; 4,936 ZIP entries; 4,719 Smali files; ZIP CRC passed).
- The prior conversation “Аудит холодного старта” contains earlier Hero Grimoire interaction research. The statement in the Grimoire README that no complete prior Hero/Companion audit was found is incomplete and must not be used to restart that research from zero.
- User correction: Hero equipment → Quickbar works. It is confirmed working and is explicitly out of scope for fixes.
- Open Grimoire work is Companion equipment selection/double-tap and empty-slot behavior, plus runtime verification of the conditional Companion consumable Quickbar binding flow and its bag-mutation synchronization. Current source limits Companion Quickbar to eligible consumables (ItemType `j` + non-null `OnEquip`), so weapon/armor→Quickbar rejection is not a defect under the existing design. “Привязать” exists conditionally after selecting an eligible bag item and a Quickbar cell.
- Companion accessor crash fix was user-confirmed resolved; Log 16 showed unequip commits/InstanceId preservation; Log 19 showed slot/ItemManager record alignment. These logs do not prove the remaining UI interactions are fixed.
- `Grimoire_Companion_Equipment_Drag_patch_v2.zip` remains static-validated only, not independently built or runtime-tested against this baseline. `Grimoire_Unified_Bag_Movement_patch_v1.zip` remains abandoned.
- See [cold-start recovery protocol](COLD_START.md#recovery-protocol-after-a-lost-or-truncated-dialogue) for mandatory patch/test lineage and per-stage documentation updates.


## Continuity recovery checkpoint — 2026-11-19

- GitHub private-repository read/search/write access was rechecked. The canonical [COLD_START.md](COLD_START.md) was refreshed in commit `280e98ee7023499a5170324f34427eba2b54a60a`.
- For lost-dialogue recovery, use `COLD_START.md` as the primary handoff and the subsystem journals as evidence. Its newest addendum supersedes stale historical wording.
- Hybrid research has advanced through Volume 5. The Hybrid cold-start and Volume 5 contain Dungeon Trials mechanics, active data mapping, candidate hooks and unresolved runtime decisions. Research only; no implementation/build/runtime test.
- Hybrid potion behavior in `MobTactics` remains explicitly excluded: disable that Hybrid behavior and use the mod's own potion-use mechanics. Preserve active `AIWrapper`.
- Grimoire: Hero equipment → Quickbar is confirmed working and out of scope. Continue only the unresolved Companion Quickbar/selection/highlighting cases after checking the recovered audit and current Smali.


## Companion Grimoire source audit checkpoint — 2026-11-19

- Exact source-level findings and recovery state: [Companion selection and Quickbar source audit](grimoire-unification/updates/2026-11-19_companion_selection_quickbar_source_audit.md).
- Current Companion `showSlotTooltip(I)V` returns immediately for empty slots and unequips immediately on repeated same-slot selection, without the Hero 450 ms timing rule.
- A tap on a different occupied equipment slot should update selection in the source's normal branch. The user's Log 19 report says it did not; Scene2D listener registration/arbitration is the unresolved contradiction to inspect next.
- “Привязать” exists but is conditional on selecting an eligible consumable (ItemType `j` + non-null `OnEquip`) and first selecting a Quickbar cell. Companion Quickbar is not a weapon/armor quickbar.
- The historical DoubleTap patch remains static-only; installation/application is unconfirmed. Do not claim it was tested.
- Hero equipment → Quickbar remains confirmed working and out of scope.


## Companion Grimoire input arbitration — 2026-11-19

- Current source attaches both `SlotTap` and `BagDrag` to each equipment Table. Occupied equipment cells are therefore handled by overlapping tap/drag listeners; `BagDrag` starts after squared pointer movement exceeds 50.0. This is a plausible cause of tap inconsistency, not yet runtime-proven.
- Empty equipment cells have `SlotTap`, but `showSlotTooltip(I)V` exits immediately when the physical slot is empty.
- The historical DoubleTap patch SHA `9b7d018d7d39dfb79865a83330546ed752bbb48a8826872ca253726756545604` remains static-only and is not integrated in current source.
- Detailed evidence and next diagnostic step: [2026-11-19 Companion selection and Quickbar source audit](grimoire-unification/updates/2026-11-19_companion_selection_quickbar_source_audit.md). The cold-start was refreshed in commit `212c5a1131473ddd792adc0eead1af009e9fd6d3`.


## Companion Grimoire input arbitration — 2026-11-20

- New source baseline: user-uploaded `smali.zip`, SHA-256 `593a6bd44d472214b820ccfc2bcee827e85e19c2a46080824206ed0101d7543f`; ZIP CRC passed; 4,937 entries / 4,720 Smali files.
- Prepared `Companion_Equipment_DragTap_Order_patch_v1.zip`, SHA-256 `057f84f3d4c5a6da727d0bc37e6f30f3d7adae6797493301855cb71edf704b0a`; exactly three changed Smali files.
- Patch changes equipment listener order to BagDrag → SlotTap and makes drag suppression visible before SlotTap handles touchUp; it also clears stale suppression after normal gesture completion and at the next equipment touchDown.
- Static ZIP, labels, register bounds and inherited callback signatures checked. No assembler/Apktool build, APK install, launch or runtime test has been performed.
- DoubleTap remains unresolved (timestamp is still held in a listener destroyed by render); empty-slot selection remains separate; Log 19 occupied-slot switching symptom remains unexplained.
- Runtime matrix and exact implementation evidence: [2026-11-20 patch audit](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).


## Companion DragTap patch build correction — 2026-11-20

- Apktool M 2.4.0-261111 rejected patch v1 due to two six-register non-range `invoke-super` instructions in `GrimoireCompanionGearV5$SlotTap.smali`.
- Corrected replacement v1.1 uses `invoke-super/range {p0 .. p5}` for both inherited callbacks.
- v1.1 SHA-256: `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`; same three-file payload; ZIP CRC passed.
- Build/runtime status remains pending user's retry. See [patch journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).

## Companion Equipment DragTap Order v1.1 — runtime checkpoint (2026-11-20)

- v1.1 patch SHA-256: `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`; three-file payload matches byte-for-byte in the user's latest `smali(20261120-042606).zip` archive (SHA-256 `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`).
- User reports test cases 1–6 passed.
- Case 7 (InstanceId preservation on companion unequip) is confirmed by Log 20: Adaon's `itemId=101`, `instanceId=85` moved from equipment slot 105 to backpack slot 5 with the same ID; slot 105 was cleared and the operation committed.
- This confirms only the tested unequip transaction, not every equipment category.
- **Scope correction:** v1.1 fixes Drag/Tap ordering only. It does not solve the main Companion Grimoire problems. DoubleTap persistence, empty equipment-slot selection/highlighting, and broader selection behavior remain separate open tasks. Do not mark Companion Grimoire as complete or claim Hero parity.
- Keep ItemManager transaction logic untouched while continuing the UI investigation. No new APK build claim.
- Detailed evidence: [2026-11-20 DragTap patch journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).

## Companion Grimoire follow-up source audit — 2026-11-20

Against `smali(20261120-042606).zip` (SHA-256 `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`; ZIP CRC passed):

- **DoubleTap root cause confirmed:** Companion already has a 450 ms timer, but stores `lastTapTime/hasLastTap` on each `SlotTap` listener. First-tap selection calls parent `render()`, which clears/rebuilds the equipment tables and constructs new listeners. The second tap therefore sees fresh state and is treated as a first tap. Hero stores equivalent tap state on the persistent `GrimoireGearV5` controller.
- **Empty-slot behavior mismatch confirmed:** Companion returns early from `showSlotTooltip()` when the physical slot is empty. Hero explicitly handles an empty-slot tap by equipping a compatible selected backpack item or otherwise clearing selection and showing localized empty-slot feedback.
- Companion already highlights compatible empty equipment targets when a backpack item is selected. Preserve the current class, item-slot, ring, and two-handed/offhand eligibility checks. Hero does not keep an empty slot selected/highlighted after an ordinary empty-slot tap; parity means matching its feedback/selection behavior, not lighting every empty slot.
- Occupied-slot switching is covered by the user's passed DragTap test matrix cases 1–6; treat that tested behavior as confirmed unless later runtime evidence contradicts it.

No code changed and no APK build was performed in this audit stage. Implementation direction: parent-owned stable DoubleTap state and Hero-equivalent empty-slot handling. Keep ItemManager/InstanceId transactions, Hero Grimoire and Quickbar unchanged. Detailed analysis appended to [the DragTap patch journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).



## Current source override — 2026-11-20 (register-crash investigation)

The following source baseline and active issue supersede older source dates and stale Grimoire status above.

### Current user-provided archive

- Archive: `smali.zip` (uploaded for the new dialogue on 2026-11-20).
- Size: 5,632,848 bytes; ZIP entries: 4,938; Smali files: 4,721.
- ZIP CRC: passed.
- SHA-256: `647aeaec9eef2320a6ab81f28b0a63a1de89131b090536177987dee2c515a86b`.
- Supersedes the previous `smali(20261120-042606).zip` baseline SHA `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`.

### Active Companion Grimoire crash

- User reports a crash when opening Companion Grimoire. The cause was already established in the preceding dialogue as a **Smali register problem**.
- Do not reopen logging, listener-order, DoubleTap, or empty-slot behavior as competing explanations for this crash. Those are separate UI concerns.
- Next action: recover the exact offending method/register from the prior build/crash evidence, inspect that method in this exact archive, and make a minimal register correction. This status note does not invent an offending method or register number.
- Keep DragTap v1.1's user-confirmed behavior unchanged. ItemManager, InstanceId, transfer transactions, Hero Grimoire and Quickbar remain out of scope.
- No source edit, APK build, install or runtime test has been performed against this new archive yet.

The cold-start handoff contains the full startup protocol and archive details.


## Companion Grimoire EquipmentLongPress recovery — 2026-11-20

- New authoritative user-uploaded source: `smali.zip`, 5,637,419 bytes, 4,940 ZIP entries, 4,723 Smali files, ZIP integrity passed, SHA-256 `ddc7e6a0e28ac76e0d50319cce9e8a3e20305bf8ae8c6a3f045fc787e30b8a9a`.
- User confirmed hotfix v6 was not applied.
- Current source already contains `GrimoireCompanionGearV5$EquipmentLongPress` with `longPress(Actor, FF)Z`, matching the parent ActorGestureListener signature. `BagDrag.startLongDrag()V` exists and the listener is registered on the equipment Table with the same BagDrag instance.
- Equipment Table listener order: BagDrag → EquipmentLongPress → SlotTap. Both long-press listeners have separate GestureDetectors; both callbacks return true. EquipmentLongPress starts the ghost; SlotTap sets its longPressed flag, clears the pending double-tap candidate, and invokes the slot tooltip/render path.
- Scene2D lifecycle inspection does not confirm that render cancels the drag: Group.clearChildren() detaches children without calling Stage.unfocus/cancelTouchFocus, and Stage retains registered touch-focus records.
- No source edit or patch was made. No Apktool build, install, launch or runtime test was performed. Next step is the focused in-game long-press/drag matrix in the linked audit.
- Full evidence: [EquipmentLongPress recovery audit](grimoire-unification/updates/2026-11-20_equipment_long_press_recovery.md).


## Companion Grimoire drag feedback — 2026-11-21

- Current work baseline: user-uploaded `smali.zip`, SHA-256 `ad57b3770d7b3c7839e0bfa9f47e1e4dc77fbae949832e5f2effed24c6426145` (5,637,752 bytes; 4,940 ZIP entries; 4,723 Smali files; ZIP CRC passed). Supersedes prior 2026-11-20 baseline for this workstream.
- Runtime report: equipment→backpack drag unequip works; no accepted-target highlighting and no Ghost icon.
- Source-confirmed Ghost defect: saved `InputEvent` is pooled/released by `Stage.touchDown()` before `startLongDrag()` uses it. Store Stage and scalar coordinates instead.
- Source-confirmed highlight gap: `makeSlot()` only uses normal selection state; drag state is private to `BagDrag` and never drives equipment slot backgrounds.
- Next implementation: visual-only drag state + target frame refresh + stable Ghost coordinates. Do not modify the confirmed movement or ItemManager transfer routes.
- Candidate patch prepared locally: `Companion_Grimoire_Drag_Feedback_patch_v1.zip`, SHA-256 `7cc0f2d78152ccd1a665a8f5568704bf16981133e1404e34f5208b358169d05a`; static checks passed, but no Apktool build or runtime validation. See [audit](grimoire-unification/updates/2026-11-21_companion_drag_feedback_audit.md) and [patch notes](../patches/Companion_Grimoire_Drag_Feedback_patch_v1.md).


## Companion Grimoire regression review — 2026-11-21

- User runtime feedback on drag feedback v1: Ghost, movement, cancellation and bag→equipment feedback work; equipment→backpack drop does not unequip; highlight is too faint; bag→bag movement by drag/tap fails.
- Current Smali baseline verified: `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`.
- Source diagnosis: release target hit-test currently occurs after `endDragFeedback()` rebuilds tables; tap-to-move is not implemented in `BagTap`; hero uses explicit `hover`/`accept` visuals absent from companion path.
- Next patch will address target hit-test ordering, tap-to-move parity, and highlight contrast while preserving transfer/InstanceId logic. No patch yet.
- Details: [regression review](grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md).


## Companion Grimoire drag/drop regression patch v2 — 2026-11-21

- Active source baseline: `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`. This corrects stale 2026-11-19 baseline references for this Grimoire task.
- `Companion_Grimoire_Drag_Feedback_patch_v1` is already integrated byte-for-byte in the active source. User runtime test confirmed Ghost/follow/cancel and bag→equipment feedback, but exposed equipment→bag release, bag→bag drag/tap, and weak highlight issues.
- Static candidate `Companion_Grimoire_DragTap_Regression_patch_v2.zip`, SHA-256 `593cf13d09344c381a82db03821c60a0959439178c3a3d1f6815ad85685da309`, contains only BagDrag and BagTap. It moves hit-test before render/rebuild and adds tap-to-move using existing moveBagSlot. Static checks passed; build/runtime pending.
- Hero-style halo rendering remains open and is explicitly not included in v2. No claim of full regression closure.
- See [v2 patch notes](../patches/Companion_Grimoire_DragTap_Regression_patch_v2.md) and [regression review](grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md).


## Companion Grimoire v2 crash and v3 access fix — 2026-11-21

- Confirmed v2 runtime crash from `crash_1795253490762.txt`: `IllegalAccessError` in `BagTap.tap()` on private parent field `selectedFromSlot` (and the listener also directly accessed private `selectedItemId` / `selectedSlot`).
- v3 candidate `Companion_Grimoire_DragTap_AccessFix_patch_v3.zip`, SHA-256 `efd127d1806526e12ea1f6cbb9a66881903348d1710c774f64b722dbd01e8b7d`, moves selection inspection into owner method `handleBagTapTarget(I)V`. BagTap no longer reads private selection fields.
- Static ZIP/CRC and code-reference checks passed; build/runtime pending. v2 must not be installed as-is.
- Separate older NPE in `cancelEquipmentSlotTap()` has a null receiver from `SlotTap.tap()`; not included in v3 pending source/patch-stack verification.
- See [v3 notes](../patches/Companion_Grimoire_DragTap_AccessFix_patch_v3.md).


## Companion Grimoire occupied-slot tap correction — 2026-11-21

- Latest active source inspected: `smali(20261121-094209).zip`, SHA-256 `2cb1dd8857aa91bc80ba36c729aea4ec0e8c895f86e263617d7c9d94c0860a53`.
- Log 13 confirms unintended `moveBagSlot → Items.swapSlots` on taps to occupied destination slots; no fatal exception was present.
- Prepared `Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.zip` (SHA-256 `e427b3c2d0882b070b6ea7ed84d6c097c78670ca28b6822efec0aa324f3acd76`), one modified file. Occupied destination now changes selection; empty destination retains tap-to-move.
- Static validation only. Apktool build and runtime confirmation pending.
- [Patch notes](../patches/Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.md).


## Independent ItemManager restart validation — 2026-11-21

- Logs 16/17 cover a different character context (Amarisa), with a save, full game stop, fresh load, and further companion item operations.
- `LOAD_SUCCESS` and `SAVE_WRITTEN` are present in both logs; no fatal/error markers were found.
- Log 16 had two Companion stale-record mismatches in bag slots 1/2, cleared when those slots were mutated. Log 17 has no mismatch marker but still persists ItemRecords in physically empty companion bag slots 2, 4, 14, 16, 18 and 19. This is an open cleanup issue, not a persistence failure.
- [Detailed audit](audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md).

## Companion Grimoire labels and halo candidate — 2026-11-21

- Current baseline: `smali.zip`, SHA-256 `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`.
- Candidate `Companion_Grimoire_Labels_Halo_patch_v1.zip`, SHA-256 `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`, contains three files. It aligns the Companion slot names with Hero terminology and adds Hero-style pulsing accepted/hover halo rendering through a Drawable wrapper and live Stage hit-testing.
- Static validation only; no Apktool build or runtime test. [Patch notes](../patches/Companion_Grimoire_Labels_Halo_patch_v1.md).


## Companion Grimoire final runtime checkpoint — 2026-11-21

User confirmed: **“Супер. Все работает.”** after installing the final bag-label suppression patch.

Confirmed runtime behavior:
- Halo works for both Hero and Companion.
- Companion equipment-slot labels are visible and legible in white.
- Backpack cells no longer draw equipment-slot captions over item icons.
- Hero Quickbar occupied-cell selection followed by tapping another occupied cell swaps the two bindings rather than unbinding one.
- Companion Quickbar swap behavior also works.
- The final current source contains the exact one-file payload from `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip`.
- The three non-drawable files from `Companion_Hero_Quickbar_Swap_and_Slot_Labels_patch_v3.zip` also match the current archive byte-for-byte.

Current source file SHA-256:
- `GrimoireGearV5.smali`: `708312a85cd45441bd05f81bebafc5445a1ff6d7452132824d7814a1148c41c0`
- `GrimoireCompanionGearV5.smali`: `080322e280d99de8c2c44e03bbac61e1fc6c2f75ba3865073a35b07e4d250af6`
- `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`: `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b`
- `CompanionQuickbarHooks.smali`: `616c56a93ec59576823cb977c8a5871180260a035126080566eb921a498fcf00`

Patch lineage:
- `Companion_Hero_Quickbar_Swap_and_Slot_Labels_patch_v3.zip`: SHA-256 `1aaa751af35732cdd0019a377ef0f0346dd52964acef221067af040ba5413426`; its three unaffected payload files match current Smali. The drawable was subsequently revised by later label patches.
- `Companion_Grimoire_White_Slot_Labels_patch_v2.zip`: SHA-256 `ca57af381006ad359c5e0290959135af9216a373727a1027bd0802e2833d5273`; user reported no visible change. Treat as superseded, not as the final fix.
- `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip`: SHA-256 `cc7ced894dad3ee71c02eab8eea4485f9e34af2f145fdfeb38a9cc3d12ff9af0`; one-file payload exactly matches the current archive. User confirmed the result in game.

Validation boundary: archive CRC and exact patch-payload comparisons passed. User confirmed runtime behavior. No APK build is claimed by this checkpoint.

Detailed record: [Companion Grimoire runtime checkpoint](grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md).


## Consumable radial cooldown — user runtime-confirmed (2026-11-21)

- User reports: **“Все работает. Я доволен.”**
- Frozen source: `smali.zip`, 5,642,730 bytes, 4,943 ZIP entries, 4,726 Smali files, ZIP CRC passed, SHA-256 `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876`.
- Patch: `Consumable_Radial_Cooldown_patch_v1_1_register_fix.zip`, SHA-256 `d6234866dbef2c3cf7e5bddcd92e7acb9814ec7a90d6c0e2b84f25f39c242293`.
- Preparation base: `smali(20261121-132513).zip`, SHA-256 `2c987ccee0a5768fd604d28e33da7802f3ac0c40777305bd096f8850a0f6d3bf`.
- All four patch payload files are byte-for-byte identical to the corresponding files in the frozen source archive. The archive has one new Smali file relative to the prior Grimoire base.
- Confirmed behavior: independent Hero/Companion consumable cooldowns, four in-game seconds, radial icon reveal instead of numeric timers, display in Grimoire and Quickbar, progress based on game time, visual-only overlay.
- ZIP integrity passed. The v1.1 register fix was prepared after the v1 build error; user confirms the resulting feature works in game. No independent APK build is claimed.
- Detailed record: [patch notes](../patches/Consumable_Radial_Cooldown_patch_v1_1_register_fix.md).


## ItemManager physical consistency correction — 2026-11-21

- Patch: `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`, SHA-256 `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`; one-file payload `HeroEquipmentItemBridge.smali`.
- It corrects the `onEquip` verifier type conflict (register `v1`, offset `0x52`) and fixes the equipment identity transaction to use the actual target inventory and validated cross-owner swap/transfer operations.
- The user reports successful build/install and in-game testing. Log: [2026-11-21 physical consistency audit](audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md).
- The 20:35 archive contains the exact patched file payload; source integration is confirmed. No need to reapply the patch.
- Historical follow-up concerning inactive Grissenda/Amarisa ItemRecords: the project owner confirms that the related persistence changes and their effects were checked in the preceding project conversations. This is no longer a request to repeat the same test. Do not add blanket record cleanup; reopen only if a new data-loss symptom or contradictory log appears.


## ItemManager source delta review — 2026-11-21 20:35

The latest archive differs from the 15:58 archive in six paths: five modified classes (`HeroEquipmentItemBridge`, `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager`) and one new helper (`ItemManagerPhysicalResolver`). Exact hashes and archive details are in [the source baseline matrix](SOURCE_BASELINE_MATRIX.md).

The persistence capture now resolves a stable OwnerToken to its bound physical object and filters records when the physical slot is empty or contains a different itemId. This is intended to prevent stale records from being serialized, but creates an unresolved inactive-companion risk: if a valid companion inventory is not bound while the companion is inactive, its records may be omitted from the save. The project owner subsequently confirmed that the patch behavior and its tests were covered in the preceding project conversations. This older proposed test is superseded as a pending action; do not repeat it without new regression evidence.


## Current accepted source baseline and cumulative patch status — 2026-11-21

- Current archive: `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`, 5,645,526 bytes, 4,943 ZIP entries, 4,726 Smali files; ZIP CRC passed.
- The ItemManager VerifyError patch payload is integrated byte-for-byte.
- The other ItemManager source changes in this archive and the added physical resolver are the cumulative results of patches discussed in this and preceding project conversations. The project owner confirms their changes and effects were already tested there.
- These changes are accepted current-source state. Do not request duplicate tests or reapply their patches unless a new regression appears.
- Historical notes that described these paths as awaiting separate review are superseded by this owner clarification.
- No independent maintainer APK build is claimed.

See [source baseline matrix](SOURCE_BASELINE_MATRIX.md), [ItemManager change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md), and [ItemManager status](ITEM_MANAGER.md).


## Companion Grimoire final accepted checkpoint — supersedes earlier pending notes (2026-11-21)

The final user-confirmed checkpoint supersedes earlier sections that described Companion selection, drag/tap, halo and labels as pending. Confirmed behavior: Hero and Companion halo work; Companion equipment labels are white and legible; backpack cells no longer show equipment captions over item icons; occupied-cell Quickbar tap-to-tap swaps work for Hero and Companion. The intermediate Drag Feedback, DragTap v2/v3, TapSelection and Labels/Halo candidate statuses must not be treated as current open tasks or independently reapplied. See [final runtime checkpoint](grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md) and the [patch index](../patches/README.md).

Current source hashes for the principal Companion files are recorded in the patch index. The current archive is later than the earlier Grimoire checkpoint; use the current file hashes rather than carrying forward old snapshot hashes.


## Next ItemManager task — F-005 RestoreNull cleanup candidate (2026-11-21)

The prior user multi-save test is recovered and documented. `item_manager_debug_1(5).txt` records six same-process legacy loads with `RESTORE_NULL`; Hero records for slot 103 / itemId 100 / ID 2 and slot 105 / itemId 101 / ID 3 persist across the loads. This confirms retention but does not prove different physical instances inherited those IDs. Do not repeat the old test.

A one-file candidate is prepared: `ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip`. It clears only `ItemStatusManager.owners` in null/unsupported-version branches, preserving canonical owner tokens, physical bindings and `nextInstanceId`. The already-integrated post-restore Hero sync and Ground Loot bind then rebuild records. Static checks passed; patch is not yet integrated, APK-built or runtime-tested. See [audit](audits/ITEMMANAGER_RESTORE_NULL_UNKNOWN_2026-11-21.md) and [patch notes](../patches/ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.md).


## F-016 read-only diagnostic checkpoint — 2026-11-21

- Current source remains `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- Prepared [ItemManager F-016 diagnostics v1.1](../patches/ItemManager_F016_Consistency_Diagnostics_patch_v1_1.md), ZIP SHA-256 `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`, one replacement file `ItemManagerPhysicalAudit.smali`.
- The overlay enables existing read-only scans for 20 bag slots and 12 equipment slots and classifies record match, orphan empty slot, itemId mismatch, missing eligible record and invalid InstanceId. Existing Hero/Companion hooks are reused; no new hooks or mutation logic.
- Python static validation passed for current method/field references, callsites, method-scoped labels, register bounds, branch logic and ZIP CRC. No Apktool assembly or APK build was performed.
- The initial v1 archive is withdrawn due to inverted InstanceId branching. Install v1.1 only.
- Historical pre-Log-21 status: F-016 was OPEN while the user prepared runtime diagnostics. This was superseded by the Log 21 all-owner reconciliation; F-016 is now CLOSED for the accepted state.
- [Detailed F-016 audit](audits/ITEMMANAGER_F016_DIAGNOSTICS_PATCH_V1_1_2026-11-21.md) · [Finding crosswalk](itemmanager-audit/FINDING_STATUS_CROSSWALK.md) · [Patch ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md).


## ItemManager final physical consistency checkpoint — Log 21 (2026-11-22)

- Log 21 follows the Log 20 save/load sequence and checks the Hero plus all four companions.
- `LOAD_SUCCESS` restored 60 records across PLAYER, Amarisa, Grissenda, Adaon and Hirge. All restored InstanceIds were positive and unique.
- Physical bag/equipment scans reconciled with the corresponding ItemRecords; no invalid IDs, empty-slot orphan records, itemId mismatches or missing eligible records were reported.
- Logs 19/20 already established exact equality between the 60-record save capture and restore snapshot. Log 21 completes the physical post-load check.
- **F-016 CLOSED** for the accepted state. Do not add more ItemManager patches or repeat broad scans unless a new reproducible defect appears.
- Compact acceptance record: [Log 21 final physical consistency](audits/ITEMMANAGER_LOG21_FINAL_PHYSICAL_CONSISTENCY_2026-11-22.md).

### Diagnostic output policy

Normal logs should contain lifecycle success/failure, meaningful item operations and actionable errors. Per-slot scans, repeated record-match traces and full snapshots are temporary opt-in diagnostics only. Do not remove safeguards or transaction checks to reduce log volume. Any Smali logging change must be based on the latest supplied archive and retain a targeted diagnostic path.

### Superseded historical next-step note

The three-step plan above is historical and no longer active. F-016 is closed by Log 21, and the logging reduction is prepared as patch v1. The next feature workstream is the Equipment Upgrade Module. Hybrid research is deferred by explicit user decision.


## Project direction and ItemManager logging reduction — 2026-11-22

The next development workstream is the **Equipment Upgrade Module**, the feature for which ItemManager was originally planned. Hybrid research is explicitly deferred and is not the next task.

The uploaded source baseline is `smali.zip`, SHA-256 `d36ea6a35033669396bff99f53dec82f48ff2c3edb93b916d34b6601c145abf9` (4,946 ZIP entries; 4,729 Smali files; ZIP CRC passed).

Prepared [ItemManager lightweight logging patch v1](../patches/ItemManager_Logging_Lightweight_patch_v1.md), ZIP SHA-256 `28170d2f033d45bddedbe27a28abab047219b6a4c03e9076597e3afb926cf78e`. It changes only `ItemStatusDebugLog.smali` and `ItemManagerTraceDiagnostic.smali`: verbose file logging is off by default, expensive diagnostic string construction is skipped, and operation nesting bookkeeping remains intact. The physical audit was already disabled and is unchanged. The patch is documented and stored in `patches/`; it has not yet been integrated into the user's working source, Apktool-built or runtime-tested.

**Next sequence:** install/build and smoke-test the logging reduction; then open a new design/audit dialogue for the Equipment Upgrade Module. Keep ItemManager stable as its identity/ownership foundation. Do not start Hybrid work unless the user explicitly reopens it.


### Historical-plan supersession

Any older PROJECT_STATUS entry that lists Hybrid as the next workstream or F-016 as awaiting a full physical scan is superseded by the 2026-11-22 decisions: Log 21 closed F-016; lightweight logging patch v1 is prepared; the next feature is the Equipment Upgrade Module. Hybrid remains deferred.

## Equipment Upgrade Module — selection workflow update (2026-11-22)

The user tested the first Forge Grimoire-selection prototype. Confirmed behavior is limited to opening Hero Grimoire from the Forge button; selecting an item from its tooltip and returning it to the Forge panel are not yet working/confirmed.

The user-defined target flow is documented in [Forge Upgrade design](../Кузница/UPGRADE_ITEMMANAGER_DESIGN.md): replace the item's normal “Equip” action with “Select” only while Forge selection mode is active; close Grimoire and show the selected physical item in the existing upper-left reputation panel; show upgrade stat deltas and test costs (zero for now); Cancel returns the item to Hero backpack; Upgrade applies +1, charges costs, and draws a yellow +1 badge; Finish returns the upgraded item to backpack.

Use the latest user-supplied `smali.zip` for all implementation work. Preserve ItemManager identity: owner + slot + itemId + InstanceId. Do not use the historical `item_upg_<itemId>` storage because it merges identical item instances. The old EkFeat/EkUpgradeButton source is a historical reference from a different archive; verify all callsites and signatures against the current Smali before porting.

The Forge window's existing layout remains unchanged by explicit user instruction. Next implementation task: hook the Hero Grimoire item-card action in selection mode and complete the selection → Forge panel handoff. No new patch/build/runtime success is claimed for this next stage.


## Forge elemental/resistance expansion — research started (2026-11-27)

- Research checkpoint: [Forge Elemental Damage & Resistance Java Research](audits/FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md).
- Workflow is audit-first: reuse existing repository audits, then verify exact claims against the latest user-provided Smali using targeted Python inspection. No blind archive-wide scan.
- New Forge extensions default to Java module logic. Smali is limited to verified integration hooks/adapters.
- Existing Forge stable Core, badges/UI, and ItemManager are not to be rewritten for this task.
- No elemental/resistance formulas, unlock progression, costs, UI contract, or Forge-Level coupling are approved yet.
- Current source archive has not yet been confirmed/mounted in this dialogue context; no current-source verification or code patch has been performed.


### Current-source verification update — Forge elemental/resistance research (2026-11-27)
- Source `EK ENB 3.0_src.zip` SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`; 5,001 ZIP entries, 4,778 Smali files; Python ZIP integrity PASS.
- Targeted verification confirms resistance aggregation in `CharacterInventory.u()V`, two-handed off-hand exclusion, inventory getter, hardcoded-resistance bypass, raw-resistance diminishing-return conversion, and non-Normal mitigation in `CharacterSheet`.
- Current Forge main-hand level is added to inventory-backed min/max weapon damage. Since the primary DamageData component retains `WeaponStats.damageType`, current general Forge Damage already increases elemental primary damage on elemental weapons. It does not independently add to the separate WeaponStats secondary-damage component.
- Current Grimoire typed bonus/resistance display exists; Forge parameter preview remains Armor/primary min-max Damage only.
- Detailed verification and caveats: `audits/FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md`. No build/runtime test or new gameplay design approved.


### Forge research follow-up — typed damage data/display (2026-11-27)
- Current source parser verifies WeaponStats primary type, optional secondary typed damage, and proc fields; Rules.Item also has typed damageBonus and resistance fields.
- GrimoireGearV5 displays existing typed Item.damageBonus and six resistance values. ForgeParameterCore preview remains Armor/primary weapon min-max Damage only.
- The active rules/items data table is not present in the mounted source set, so individual weapon rows and elemental/secondary-damage prevalence are not yet verified.
- Research remains design-only; no formulas or upgrade choices approved. See dated Forge research audit.


### Java-first architecture proposal checkpoint — 2026-11-27
Research now includes a technical, no-formula Java-first architecture proposal: pure Java Core owns typed rules/calculation; ItemStatusManager-backed adapter stores per-instance state; Smali is only the game owner/type/slot bridge. Candidate resistance seam is inventory equipment aggregation; typed primary damage must be modified only after its type is known, and secondary damage is separate. No gameplay decisions approved. Rules/items data table unavailable in this context.


### Rules data audit completed — 2026-11-27
User-provided `rules.zip` SHA-256 `c6993218612736d8b76da1e93648c8e07bc383496fd968b97c0c4c8c34eb793a`. Python table analysis: 1,217 WeaponStats rows; 114 typed elemental primary rows; 700 rows with secondary damage (one missing type); 15 item typed damageBonus rows; 219 resistance-bearing item rows. Data coverage only; no formulas/eligibility decisions approved. Full results are in the dated Forge research audit.


## Forge elemental/resistance balance rule (2026-11-27)

Legacy dialog-Forge upgraded items in `rules/items.txt` (commonly named with `+1/+2/+3` or similar) are no longer part of the new Forge system. Exclude them from future balancing/statistical samples and comparisons. This is an analysis filter only; do not remove or edit rows automatically. Verify legacy classification rather than filtering every plus-named item blindly. See the dated elemental/resistance research audit.


## Java migration direction — 2026-11-27

Current sequence is **ItemManager Java migration → Forge Java migration → Elemental Damage/Resistance feature**. The elemental feature is paused until the Java architecture is established; secondary damage is not a standalone migration prerequisite. Start with [ItemManager Java Migration Audit](docs/audits/ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md). The current user source baseline used for that audit is SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`, ZIP CRC passed. Static architecture/callsite audit is complete; no Java implementation, DEX, APK build or runtime test has been performed. Preserve public ItemStatusManager Smali API compatibility, identity/owner/slot invariants, read-only non-creating behavior and save/load semantics.

## Java migration active checkpoint — 2026-11-27

Sequence: ItemManager Java migration → Forge Java migration → elemental/resistance implementation. The ItemManager current-source audit is complete. IM-J1 isolated prototype `ItemManagerStateCore.java` and smoke test are in the repository; `javac -source 8 -target 8` and 30 checks PASS. No production Smali integration, D8/classes4.dex, APK build or runtime test. See [ItemManager Java migration audit](audits/ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md).

**IM-J1 update:** 30 Java smoke checks PASS. Exact semantics verified in the prototype include non-positive itemId no-clear and positive identity-ineligible slot clear on read. No production integration/build/runtime testing.

### IM-J1 update — validated transfer

Prototype `transferSlotIfMatches` added, with adapter-supplied physical destination itemId. 44 checks PASS. It preserves identity/status on successful transfer and rejects source mismatch, missing source, occupied destination, and unverified stale destination. Not production-integrated; validated cross-owner swap and persistence remain pending.

### IM-J1 update — validated swaps

Added prototype `swapSlotsAcrossOwnersValidated` with exact current-source behavior: independently validate source/destination record itemIds against post-mutation physical itemIds, remove old bindings, move matching records, clear mismatches. Same-owner swaps tested. Java compile and **51 checks PASS**. Still not production-integrated.

### IM-J1 next checkpoint: DTO/facade compatibility

The current-source census confirms direct field access to ItemRecord.itemId/instanceId/statuses and ItemStatus.value/expiresAt from persistence, diagnostics, physical audits and LostInventoryIdentityBridge. These fields/descriptors must remain compatible. Current persistence is version 1 with stable ownerType/ownerId, per-slot records and nextInstanceId; capture physical validation and restore filtering/recomputed counter are documented in the dated audit. Next work is a DTO/facade contract, not production integration yet.

## ItemManager Transfer Core runtime checkpoint — 2026-11-28

- Current inspected source: EK ENB 3.0_src.zip — SHA-256 `76aabc415d62fedff6bd085afd68192f2b1f694719166788318d9d798d3f77fc`; 5,012 ZIP entries, 4,789 Smali files (4,764 in smali/, 25 in smali_classes2/), ZIP CRC PASS.
- User runtime log: 11 Transfer Core V2 calls, 11 successful; no failure/mismatch markers.
- Lite logging reduction: about 99.84% compared with the prior 1,417,092-byte full log.
- Logger newline formatting candidate prepared (logger-only; static checks, runtime pending).
- Validated cross-owner swap mutation extracted into Java prototype; **14 assertions PASS**. Not integrated, no DEX/APK build or runtime validation. D8/baksmali unavailable in this assistant environment.
- Do not reapply the old v6 candidate without rechecking its older baseline.


## Hero Equip InstanceId transaction prototype — 2026-11-29

Current baseline inspected: `EK ENB 3.0_src.zip`, SHA-256 `da7c04f0344751c4c542a480e0626dea2e4b0bbfd378c31d30abff0800cc6854`, 5,014 ZIP entries, 4,793 Smali files, CRC PASS. Confirmed regression: HeroEquipmentItemBridge uses post-hoc itemId-only snapshot diff; equal IDs can suppress transaction. Companion equip uses explicit source/destination slot transaction flow.

Prototype `HeroEquip_InstanceId_JavaCore_Prototype_v1.zip`: 30 Java assertions PASS. Java target resolver covers vanilla Hero slot mapping and ring selection; transaction core validates source/destination IID and post-state using existing validated-swap facade contract. Prototype only, no production Smali integration or APK/runtime test; D8 remains rejected. Updated artifact SHA-256: `ee9093ecae5ce27aa6f3f431b626ba221d51c99bef3af74ab3bfdb26ee327934`. See dated audit for details and next integration steps.


## Hero Equip InstanceId Smali candidate — 2026-11-29
Candidate `HeroEquip_InstanceId_JavaCore_Smali_Candidate_v1.zip` SHA-256 `1bfabc871db921e933399198dfcea6eb4130f4f153344c01af32f9eb21831151`. Three Smali files only. Explicit target index captured from vanilla equip branch; Java helper transaction by IID replaces post-hoc itemId diff gate. Python static validation PASS; Java source tests 30 assertions PASS; ZIP CRC PASS. Not assembled or APK-built, not installed/runtime-tested. D8 rejected. See dated audit.


## Smali const literal assembler correction — 2026-11-29
The first candidate failed Apktool M smali assembly because equipment sheet-index literals 8 and 9 were encoded with `const/4`, whose signed 4-bit literal range is -8..7. Corrected both to `const/16`. Corrected candidate SHA-256 `1bfabc871db921e933399198dfcea6eb4130f4f153344c01af32f9eb21831151`; ZIP CRC PASS; Python scan reports no out-of-range `const/4` literals. This is a static correction only; user rebuild/runtime remains pending.


## Diagnostic coverage process rule — 2026-11-29

New rule: every new patch immediately gets a diagnostic coverage review. Confirm actual call-path invocation, not just diagnostic helper availability. Add markers and before/after snapshots where needed; static-check reachability, descriptors, register/label safety and ZIP integrity before delivery. This was triggered by missing diagnostics in the installed SwapSlot and MoveSlot facade paths.

Candidate diagnostic patch: IMJ4_SwapSlot_MoveSlot_DiagnosticCoverage_v1.zip, SHA-256 e29ce30ef17a1d37912bef2bbedfe4b068b23098c7b90b37159fb5338b537265. One modified Smali file; mutation cores unchanged; static validation and ZIP CRC PASS. User APK build/runtime pending. See audit docs/audits/DIAGNOSTIC_COVERAGE_SWAP_MOVE_2026-11-29.md.


## Diagnostic patch VerifyError correction (2026-11-29)
User runtime reported VerifyError in moveAdapterSlotRecord and swapAdapterSlotRecords: generic Object from HashMap.get passed to typed ItemRecord snapshot helper. Original diagnostic patch is invalid; corrected patch adds explicit check-cast to ItemRecord after all object reads in both facades. Corrected ZIP SHA-256: 379204e3d9597d31a196516d3ff1847563d8bc411128d38688f423ebe23db33a. ZIP/static checks PASS, runtime pending. See docs/audits/DIAGNOSTIC_COVERAGE_VERIFYERROR_FIX_2026-11-29.md.


## Runtime acceptance checkpoint — MoveSlot / SwapSlot / Hero Equip (2026-11-29)

**Accepted runtime checkpoint.** User installed corrected diagnostic coverage and forced-log patches, then supplied fresh runtime logs. The intentionally injected `framework-fault-test` exception is expected diagnostic-isolation behavior from the Java research branch and is not a gameplay/mod regression.

- MoveSlot: **10 operations PASS**; each has BEGIN → BEFORE snapshot → CORE_CALL/RETURN → AFTER snapshot → END. Exact ItemRecord/InstanceId moved; source cleared.
- SwapSlot: **8 operations PASS**; occupied/occupied and empty/occupied examples verified; records and InstanceIds preserved.
- Hero Equip Java Core: **2 operations PASS**; flags=3, source/destination preconditions match, no mismatch/invalid-owner markers. Equal itemId/different InstanceId case correctly swaps physical identities.
- Diagnostic summary: mismatch=0; invalidOwner=0; all observed calls returned normally.
- `framework-fault-test` is EXPECTED/TEST PASS (isolation test), not ERROR.
- No additional user test run is needed for accepted paths unless a new regression appears.

### Current source baseline at checkpoint
- Uploaded source: `EK ENB 3.0_src.zip`
- SHA-256: `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`
- ZIP entries: 5,017; Smali files: 4,794; ZIP CRC: PASS.

### Accepted artifacts / boundaries
- Accepted Hero Equip Java-Core candidate: `HeroEquip_InstanceId_JavaCore_Smali_Candidate_v1_ConstFix3.zip`, SHA-256 `9fe7c94112c6652ae628f6567c386bc7eda3d73f80ceba12b820841b59086155`. User runtime PASS; do not modify without regression.
- SwapSlot Java-Core Type B candidate: `IMJ4_SwapSlot_JavaCore_TypeB_v1.zip`, SHA-256 `1e8130272b89e0adbe01f38c3baba71c97c97c8342d5bbebcaa237f9222ec184`. Java tests/static checks PASS; now runtime-validated with current diagnostic evidence.
- Corrected diagnostic coverage ZIP: `IMJ4_SwapSlot_MoveSlot_DiagnosticCoverage_v1_VerifierFix.zip`, SHA-256 `379204e3d9597d31a196516d3ff1847563d8bc411128d38688f423ebe23db33a`.
- Forced-log Lite filter fix: `IMJ4_DiagnosticForcedLog_LiteFilterFix_v1.zip`, SHA-256 `46f9720391f5706c132180aec89be66430b09f62437dd8535d4c9583f68c77d5`.
- ValidatedSwapCore baseline is accepted; old v5 candidate remains withdrawn/redundant and must not be installed.
- Transfer Core is no-touch. D8 remains rejected.

Next: continue the next Java migration seam without repeating accepted runtime tests.



## Next ItemManager migration seam — source audit (2026-11-29)

- Baseline reverified from user upload: `EK ENB 3.0_src(20261129-164135).zip`, SHA-256 `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`; 5,017 ZIP entries; 4,794 Smali files; CRC PASS.
- Targeted census of direct ItemRecord/map mutation selected the create/replace boundary in private `ItemStatusManager.getRecord(Object,int,int,boolean)` as the next design seam. This method is the central production creation path; create-enabled `getInstanceId` has 16 references in 13 Smali files.
- Proposed core is mutation-only: matching record returns exact reference; read-only missing/mismatch does not mutate; create path allocates current InstanceId, increments the counter and inserts/replaces slot binding. Facade retains owner resolution, eligibility, map policy, diagnostics, lock, and public descriptors.
- Current semantics with edge cases are documented, including non-positive itemId no-clear and positive identity-ineligible clear even on read-only lookup.
- Status CRUD (3 callsites) deferred as narrow/Forge-specific. Owner migration and persistence/ground-loot merge deferred as high-risk lifecycle operations. Transfer Core, Hero Equip, MoveSlot and SwapSlot accepted/no-touch.
- Audit document: `docs/audits/ITEMMANAGER_RECORD_CREATE_REPLACE_SEAM_2026-11-29.md`.
- **Status:** audit/source census PASS; design selected; implementation/tests/runtime not started.


## IMJ5 ItemRecord Create/Replace Java-Core candidate — 2026-11-29

- Baseline verified from latest user archive: `EK ENB 3.0_src(20261129-164135).zip`, SHA-256 `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`; 5,017 entries, 4,794 Smali, CRC PASS.
- Candidate: `ItemManager_RecordCreateReplace_JavaCore_TypeB_v1.zip`, SHA-256 `812d449213d36a411ab182fae491dec63849f40198854f0c21f18629bd2ceb77`. Two Smali files + README: private `ItemStatusManager.getRecord` mutation delegation and new helper in `smali_classes2`.
- Facade retains eligibility/rules, owner resolution, owner map create policy, synchronization, mismatch and CREATE logs, and public API descriptors. Core uses shared `nextInstanceId` and exact existing ItemRecord DTO/reference semantics.
- Static validation: 52 methods scanned; register/p-register bounds, labels, invoke word counts, method balance and descriptors PASS, zero errors.
- Synthetic Java semantic checks: 53 PASS. These model behavior; they do not execute assembled Smali.
- Production-path diagnostic markers/snapshots added around core call. Runtime acceptance requires targeted create/reuse/mismatch/eligibility/owner-map scenarios.
- Smali assembler/Apktool M build, APK install/runtime: NOT performed. Candidate is not accepted yet.
- Audit: `docs/audits/ITEMMANAGER_RECORD_CREATE_REPLACE_SEAM_2026-11-29.md`.


## IMJ5 Diagnostic Coverage Follow-up — 2026-11-29

- Rechecked candidate logging against actual gameplay tests. Tests 1–4 route through RecordCreateReplace Java core; tests 5, 6, and 7A are early facade guard paths and bypass core by design. V1 lacked explicit markers for these bypasses.
- Diagnostic patch v2: `ItemManager_RecordCreateReplace_JavaCore_TypeB_v2_DiagnosticCoverage.zip`, SHA-256 `267c167ac331fd4e1bee6f35a57ad78d43b95477e90d379c8a10afee72ca3a0f`. Added empty-item, identity-ineligible-clear, owner-map-readonly bypass markers and owner-map-create marker. Bypass markers are not claimed as core execution.
- Static validation: 52 methods scanned, register/branch validation PASS, 0 errors; ZIP CRC PASS. Assembly/build/install/runtime NOT performed. Enable ItemStatusDebugLog enabled+verbose for markers.
- V2 diagnostic package supersedes v1 for gameplay testing. Runtime acceptance still pending.


## Startup crash hotfix checkpoint — 2026-11-29

- Crash: `ClassCastException: com.badlogic.gdx.utils.r cannot be cast to Loot` in GroundLootBridge.bindLevel during saved GameLevelData load.
- Audited chain: bindLevel, GameLevelData loots typed loops, GroundLootPersistence restore. Guard alone is insufficient; sanitize the shared loots list at earliest post-load binding hook.
- Combined hotfix `ItemManager_IMJ5_v2_GroundLoot_LoadGuard_Combined_Hotfix.zip`, SHA-256 `f6488299912380feeb9f4cfa51f142831b8f0b6cda8849e3a379f41bb4c8fb97`. Valid Loot entries retained; non-Loot entries removed and logged.
- Static checks PASS (CRC, instance-of-before-cast, iterator removal, logging call, branch/register validation). No Smali assembly/APK build/install/runtime validation. Root cause of serialized unexpected object still unknown.


## F-025 disposition refinement — 2026-11-30

F-025 is dormant, not an active audit task. Ordinary ItemManager development must not repeat the analysis, runtime tests, or patch work. Existing research is sufficient for Java migration; re-open only a narrowly scoped question needed by a concrete migration task or new contradictory evidence.


## Lifecycle Reset Core v1 — dedicated diagnostic logging candidate (2026-11-30)

The no-log candidate is superseded. Use only `ItemManager_LifecycleResetCore_v1_CurrentBaseline_WithLogging.zip`.

- ZIP SHA-256: `f9524e995893bec930a164b753ac7e833a1e6ed3c2007d2496ed410dd37987b2`; 7 entries; ZIP CRC PASS.
- Current base: `EK ENB 3.0_src.zip`, SHA-256 `24cbbd727ba5fec75673833afbf0e6d0a343ea2b00daa95703c5457e9faf6075`.
- Changed-only payload: ItemStatusManager, GameData, ItemManagerPersistence, ContainerSeedRegistry, new LifecycleResetCore and LifecycleDebugLog in classes2, README.
- Dedicated numbered file: `Download/Log_ek/ItemManagerLifecycle_log_N.txt`.
- Logs reset reason, pre-reset owner-map count/IID counter/Registry token count/bindings/seed cache size, reset result and generation; restore version, v1 restored owner-map count and next IID, null/legacy and unknown version, completion.
- Logger buffers while M-first reset/restore is in progress and flushes only after `ItemStatusManager.class` is released. It is independent of ItemStatusDebugLog enable switches.
- Static checks: ZIP CRC, changed Smali local-register bounds, branch/exception labels, descriptors/call-path assertions PASS. No Smali assembler, APK build, install or runtime test performed. The previous lifecycle model (8 scenarios/22 assertions) remains model-only.

Runtime acceptance remains New Game, v1 restore, legacy/null restore after another save, unsupported version, consecutive loads, and checking the lifecycle log file.


## CURRENT HANDOFF UPDATE — 2026-11-30 (Status Mutation Core logging correction)

- Previous logging-free Status Mutation Core candidate was **withdrawn before testing**. Do not install it.
- Current candidate: `ItemManagerStatusMutationCore_v1_WithLogging.zip`, SHA-256 `9445c0884f6251e16775b2a55d5333541bd48b1857334b2c404049e63c5d8d60`.
- Added dedicated `ItemManagerStatusMutationDebugLog`; file path `Download/Log_ek/ItemManagerStatusMutation_log_N.txt`.
- Logs SET_RESULT (key/value/expiry/replaced/map sizes), SET_SKIPPED (null map/key), REMOVE_RESULT (key/existed/map sizes), REMOVE_SKIPPED, and write errors to Logcat.
- Static validation: changed-only ZIP, CRC PASS, new helper branch labels and register bounds checked. No APK build/install/runtime test by assistant.
- User's first test should include build/start, Forge status set/overwrite, preservation of other statuses, save/load, and log retrieval. Do not repeat tests merely to collect missing logging.
- Audit: `docs/audits/ITEMMANAGER_STATUS_MUTATION_CORE_V1_LOGGING_CORRECTION_2026-11-30.md`.


## Build-error correction (Apktool M register limit)
The logging candidate initially failed Apktool M with `Invalid register count: 6. Must be between 0 and 5` at the non-range invoke to `ItemManagerStatusMutationCore.set`. Corrected archive: `ItemManagerStatusMutationCore_v1_WithLogging_registerfix.zip`, SHA-256 `487de7acab94c9a2ef23b4d0d19b1c330435a027582b3d06a1f07a90eca5c886`. `setStatus` now uses `.locals 6`, stages the six argument words into contiguous `v0..v5`, and calls `invoke-static/range {v0 .. v5}`. ZIP CRC PASS. No APK build performed by assistant; user should retry build with this corrected archive. This correction is the only functional integration change.


## TAKE ALL Transfer Core constructor verifier correction — 2026-11-30

- Crash `crash_1796016692085.txt`: VerifyError rejects `ItemManagerTransferCore.constructor()` with expected initialization on uninitialized reference.
- Trigger stack is ground-loot TAKE ALL: `transferSlotIfMatches -> TakeAllIdentityTransfer.finishItem -> Items.h -> Loot.b -> CharacterWindow.touchDown`.
- Root cause confirmed by inspecting candidate ZIP: malformed constructor declaration `.method private constructor()V`; corrected to `.method private <init>()V`.
- Candidate `ItemManagerTransferCore_v4_ConstructorFix_WithLogging.zip`, SHA-256 `7c5d0706d57086dba3984334ec314068b4c9bcb9140af74d331c595f25b5ae63`. Changed-only 2-file ZIP; CRC PASS; core diagnostic logging retained.
- Baseline `EK ENB 3.0_src.zip` SHA-256 `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`. No APK assembly/build by assistant.
- Runtime test pending: install fix, build/start, TAKE ALL once on multi-item ground pile. If still failing, send fresh crash and diagnostics. Prior accepted transfer scenarios are not to be repeated absent regression.


## 2026-11-30 verifier/static audit result

Current baseline SHA: `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`. One confirmed malformed constructor in ItemManagerTransferCore (baseline declaration `constructor()V`) was corrected in the current constructor-fix ZIP; fixed declaration is `<init>()V`. Audited 151 relevant mod Smali files and 766 methods across baseline and recent ItemManager patch overlays. Register bounds, invoke word counts, 35c encoding, range spans, branch labels, duplicate classes, and constructor-reference checks: 0 remaining findings. ZIP CRC PASS for all recent reviewed patch archives. No apktool/smali executable available; no APK build or runtime validation claimed. Static analysis cannot replace verifier proof from user build. Focused TAKE ALL runtime test remains pending.
