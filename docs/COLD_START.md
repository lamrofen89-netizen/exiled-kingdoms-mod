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

# CURRENT HANDOFF — 2026-11-30 (Transfer Core v4 accepted; Lifecycle Reset Core candidate)

## CURRENT HANDOFF UPDATE — 2026-11-30 (Status Mutation Core v1 candidate)

- Current user-provided baseline: `EK ENB 3.0_src.zip`, SHA-256 `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`, 5,020 ZIP entries / 4,797 Smali files; ZIP CRC PASS.
- Lifecycle Reset Core v1 with logging is **USER-CONFIRMED RUNTIME PASS**. Logs `ItemManagerLifecycle_log_1` and `_2` show New Game reset and repeated Restore reset; generation advances; v1 restore and null/legacy restore branches pass. Unknown-version restore remains deferred. Exact item A→B→A verification is not claimed from lifecycle logs alone.
- Next candidate: `ItemManagerStatusMutationCore_v1_CurrentBaseline.zip`, SHA-256 `ec4ea95b597cbe0e7eca063a3f12d2a77912137a6a5a591b538ae5d631b2bf53`. Only facade `ItemStatusManager.smali` and new `smali_classes2/.../ItemManagerStatusMutationCore.smali` plus README.
- Java-equivalent tests: 13 assertions PASS. Static checks and ZIP integrity PASS. **APK build/install/runtime pending user.**
- Audit: `audits/ITEMMANAGER_STATUS_MUTATION_CORE_V1_2026-11-30.md`.
- Do not repeat Lifecycle Reset Core tests absent regression. Continue small Java-Core migration blocks; D8 remains rejected.


**Current inspected source:** `EK ENB 3.0_src.zip`
**SHA-256:** `24cbbd727ba5fec75673833afbf0e6d0a343ea2b00daa95703c5457e9faf6075`
**Archive:** 5,018 entries; 4,795 Smali files; ZIP CRC passed.

**Second uploaded archive (not the current patch target):** `EK ENB 3.0_src(20261129-164135).zip`, SHA-256 `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`, 5,017 entries / 4,794 Smali. Compared with the current source, it removes `ItemManagerRecordCreateReplaceCore.smali` and differs in five files, including `ItemStatusManager.smali`. Lifecycle candidate is based on the first archive and preserves its RecordCreateReplace Java-Core integration; do not apply to the alternate archive without a matching overlay.

This cold-start handoff supersedes the older baseline/status statements below where explicitly noted.

**Current user source:** `EK ENB 3.0_src.zip`
**SHA-256:** `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`
**Archive:** 5,018 entries; 4,795 Smali files; ZIP integrity PASS.

**Runtime update:** User confirmed inventory UI is now fast after Quiet Default Logging v2. Keep ItemStatusDebugLog disabled by default; never re-enable global verbose logging just to collect routine coverage. Logs #5 show sampled Transfer Core V2 operations SUCCESS and Forge capture/read/upgrade/readback level 0→1. Do not repeat accepted MoveSlot, SwapSlot, Hero Equip or the previous IMJ5 five gameplay scenarios absent a new defect.

**Current audit:** Create/Replace Core static review found correct same-item reuse, create-enabled replacement/allocation, and read-only missing/mismatch behavior; no core mutation defect found. Diagnostic marker debt remains: BYPASS_EMPTY_ITEM is emitted at entry, legacy CREATE conflates create/replace, and OWNER_MAP_CREATE is emitted before map allocation. Full current audit: [ItemManager Restore Fallback and IMJ5 Review](audits/ITEMMANAGER_RESTORE_FALLBACK_AND_IMJ5_REVIEW_2026-11-30.md).

**Static risk + candidate:** Null/unknown-version persistence restore currently leaves in-memory owner records and nextInstanceId intact. This could retain stale records when loading a save without compatible sidecar data after another save in the same process. Candidate patch `ItemManager_LegacyRestore_Reset_v1.zip` (only ItemManagerPersistence.smali + README), SHA-256 `73906582185aba1a9ce1c3c4a160bdc32e671c5937c0e0080d2b12f9a81e1753`. ZIP/static content checks PASS. No Smali assembler, APK build, install, or runtime test performed. Focused runtime check is pending user-side availability of a legacy/null-sidecar save.

**Owner lifecycle follow-up audit:** OwnerRegistry bind/unbind/clear/reset and legacy record migration were statically reviewed. Ground Loot persistence is scoped by level-prefix and validates serialized owner IDs against actual Loot objects before scoped merge. No new confirmed defect. One diagnostic-only issue: load-guard `removedIndex` reports processed count, not true raw list index. See [Owner Lifecycle Follow-up](audits/ITEMMANAGER_PERSISTENCE_OWNER_LIFECYCLE_FOLLOWUP_2026-11-30.md).

**Owner-specific bridges:** Static key review: Hero `HERO:PLAYER`, Companion `COMPANION:spawn_id`, Ground Loot `GROUND_LOOT:level:uniqueID`, Map Container `MAP_CONTAINER:level:x:y`, World Container `WORLD_CONTAINER:id`, Lost Backpack/Equipment `LOST_*:PLAYER`. No key collision found. Container binding refuses cross-token reassignment (fail-closed); potential object-reuse lifecycle risk is unproven and not patched. Lost Inventory generation hooks reviewed without confirmed defect. See [Owner-specific Bridges audit](audits/ITEMMANAGER_OWNER_SPECIFIC_BRIDGES_2026-11-30.md).
**Next priority correction (2026-11-30):** current-build runtime confirmation for MapContainer TAKE and WorldContainer TAKE is still required for the one-time seed mitigation. A conditional late dynamic-quest MapContainer insertion may bypass one-time seeding if an eligible non-stackable item is added after the container has been seeded; eligibility is not established. F-022 (`alchemy_chest`) reachability was exhaustively checked against the supplied exact-version TMX, conversations, items, bestiary, quests and world resources; no caller was found. Do not repeat F-022 or patch/test without new concrete evidence. F-025 is dormant for routine ItemManager development; existing research is sufficient for Java migration unless a specific migration question or contradictory evidence requires a narrow clarification. Audit: `audits/ITEMMANAGER_CONTAINER_TAKE_LATE_SEED_FOLLOWUP_2026-11-30.md`. Container exact-membership bridge gap is separately documented in `audits/ITEMMANAGER_CONTAINER_MEMBERSHIP_BOUNDARY_FOLLOWUP_2026-11-30.md`. Keep verbose logging off. If a suitable legacy save is available, test null restore after another save's records exist. Do not repeat accepted cores. D8 remains rejected; Java migration stays in smali_classes2 and narrow facade hooks.

**Container membership boundary follow-up (2026-11-30):** static review confirms MapContainer/WorldContainer binding bridges derive owner keys and preserve fail-closed token-mismatch refusal, but do not validate exact object identity against the current live collection. Map validation must check current level + exact current map-container list membership. World validation needs a read-only current collection membership helper; `GameData.d(String)` is lookup-or-create and cannot validate. Stale-object risk is static only; no gameplay defect or patch confirmed. Ground Loot has separate list-insertion and constructor-merge exceptions, so do not apply a generic membership guard to cleanup or fresh merge construction. Audit: `audits/ITEMMANAGER_CONTAINER_MEMBERSHIP_BOUNDARY_FOLLOWUP_2026-11-30.md`.

---

# CURRENT HANDOFF UPDATE — 2026-11-29 (SwapSlot Java-Core candidate; IMJ4 validated swap rechecked)

**Hero Equip Java-Core: USER-CONFIRMED RUNTIME PASS.** Accepted tested ConstFix3 artifact SHA `9fe7c94112c6652ae628f6567c386bc7eda3d73f80ceba12b820841b59086155`.

**Current baseline:** `EK ENB 3.0_src.zip`, SHA-256 `846828400fb4e9bb4f3bc653c154461b3fd0190747306534142479844e701e49`, 5,016 ZIP entries, CRC PASS.

**ValidatedSwapCore correction:** The helper `ItemManagerValidatedSwapCore.smali` and facade call are already in the current baseline. Do not install old IMJ4 v5: its helper is identical to baseline, and its facade replacement removes diagnostic logging. Current logs `item_manager_debug_4.txt` and `item_manager_debug_6.txt` show 12 calls, all without mismatch/invalid-owner flags. Expanded Java-equivalent tests: 21 checks PASS.

**Next Type B candidate:** `IMJ4_SwapSlot_JavaCore_TypeB_v1.zip`, SHA-256 `1e8130272b89e0adbe01f38c3baba71c97c97c8342d5bbebcaa237f9222ec184`. It migrates only the same-owner slot-record swap mutation behind the existing adapter. Changed/new Smali: `ItemManagerSwapSlotAdapter.smali` delegation and `ItemManagerSwapSlotCore.smali` helper in `smali_classes2`. Java compile/test: 10 checks PASS; Python static checks PASS. Apktool M build and game runtime test are pending user.

**Migration approach:** Java logic is separately tested, with manually authored Smali integration. D8 is rejected. Transfer Core and the accepted Hero Equip implementation are no-touch boundaries.

---

# Cold-start handoff: Exiled Kingdoms Android mod

**Last updated:** 2026-11-29  
**Current source baseline:** user archive `EK ENB 3.0_src.zip` (2026-11-29; Hero Equip Java-Core runtime-confirmed checkpoint)
**Baseline SHA-256:** `846828400fb4e9bb4f3bc653c154461b3fd0190747306534142479844e701e49`
**Archive:** 5,016 ZIP entries; 4,793 Smali files (4,767 in `smali/`, 26 in `smali_classes2/`); ZIP CRC passed.

This is the first document to read when resuming work. It describes the current accepted state, not a chronological dump of every intermediate patch. Historical findings and patch details remain in their dated audit documents and ledgers.

## 1. Project scope and working rules

- Project: Exiled Kingdoms: Enhanced Edition, Android, Smali-level modding.
- Use Python for Smali extraction, analysis, editing, diffs, register checks, hashes and ZIP validation.
- Before every code change, inspect the newest user-provided `smali.zip`; never assume a historical archive is current.
- Prefer new helper classes and narrow hooks. Keep edits to original game classes minimal.
- Verify every class, field, method and invoke signature against the exact current archive. Do not invent signatures.
- Preserve vanilla logic and all previously confirmed scenarios.
- Check registers, parameter/local boundaries, invoke forms, labels and branch targets.
- Patch ZIPs contain only changed/new files plus a concise README. Do not package the full project unless explicitly requested.
- Separate static inspection, static validation, APK build, installation and user-reported runtime confirmation. Never claim a build or test that was not performed.
- Do not publish raw logs, APKs, proprietary assets, saves, credentials or signing keys.
- GitHub repository: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod (private; default branch `main`).
- Deobfuscation and decompiled references are lookup aids only: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/deobf and https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/decompiled. Verify compatibility against the current archive.

## 2. Current accepted ItemManager state

ItemManager is the identity/ownership foundation for eligible individual equipment items. It is not the Forge upgrade system.

Core invariants:
- Physical stackability and InstanceId eligibility are separate decisions.
- Not every physically non-stackable item is InstanceId-eligible. Use `ItemStatusManager.shouldSkipInstanceId(I)Z` only for the identity-eligibility decision, never as a substitute for physical merge rules.
- One eligible physical equipment item has one InstanceId. Preserve it through transfers, owner binding, reorder and save/load; do not regenerate it.
- Capture the source record before physical mutation and validate the exact destination slot afterward.
- Use exact-slot removal where identity depends on position. Removing by itemId can select the wrong duplicate.
- Keep Hero, Companion, Ground Loot and container owners distinct.
- Ground pickup remains Hero-only. Do not turn `GroundLootPickupBridge` into a universal transfer bridge.
- Do not add broad registry resets or cleanup without direct evidence.

Primary architecture/status references:
- [ItemManager architecture and current audit status](ITEM_MANAGER.md)
- [Project rules](PROJECT_RULES.md)
- [Patch change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md)
- [Finding status crosswalk](itemmanager-audit/FINDING_STATUS_CROSSWALK.md)
- [ItemManager audit archive and protocol](itemmanager-audit/README.md)

These current summaries supersede older snapshot-only status statements where newer Smali or runtime evidence is available. Historical audit documents remain historical and should not be silently rewritten.

## 3. Latest resolved regression: Hero → monster Ground Loot transfer

**User runtime confirmation on 2026-11-25:** the issue is resolved in game. Improved-item names in the loot window show the `+1` suffix. Forge upgrade data survives both single-item transfer and `TAKE ALL`.

The corrected path uses the selected physical source slot, rather than treating the itemId as a slot index. `ContainerItemIdentityTransfer` now participates in the Ground Loot destination path, validates the exact source slot/itemId, and transfers the existing identity/status record to the destination. This is a targeted correction; ItemManager's identity policy and Forge storage were not redesigned.

### Runtime log review

Latest supplied diagnostic: `item_manager_debug_7.txt` (2,408,752 bytes; 40,079 lines; SHA-256 `2a146f7789411926b28843d8760b2a73914e912def141e767515212b1b0c3ba9`). The log was inspected with Python.

Relevant evidence includes:
- `CONTAINER_IDENTITY_TRANSFER_SUCCEEDED` for Ground Loot `H10:107`, destination slot 6, itemId 592, InstanceId 14.
- `RECORD_TRANSFER_DEST_AFTER` records the same itemId/InstanceId under owner `GROUND_LOOT:H10:107`.
- The exact Hero source slot 15 is subsequently removed (`INV_REMOVE_SLOT slot=15`, itemId 592), rather than removing by itemId-as-slot.
- The final container-window event is `STORE_TO_CONTAINER_END` for the Loot destination.
- Later status snapshots and persistence snapshots retain Ground Loot records and Forge status entries, including `FORGE_UPGRADE_LEVEL=1`.

The user separately confirmed the visual `+1` suffix and successful single transfer and TAKE ALL roundtrips in game. Do not describe this as an independently built APK or as a complete proof of every possible transfer route.

## 4. ItemManager debug logging

Current source file: `smali/net/fdgames/mod/ItemStatusDebugLog.smali`.

To disable all logging routed through this class, change the static initializer:

```smali
.method static constructor <clinit>()V
    .locals 1
    const/4 v0, 0x1
    sput-boolean v0, Lnet/fdgames/mod/ItemStatusDebugLog;->enabled:Z
    return-void
.end method
```

Change only `const/4 v0, 0x1` to `const/4 v0, 0x0`. This initializes the existing `enabled` switch to false. The public `setEnabled(Z)V` method can still turn it back on when deliberately needed. This disables logging through `ItemStatusDebugLog`; it does not automatically disable unrelated diagnostics that write to other loggers/files.

## 5. Other workstreams and boundaries

- Companion Grimoire: final accepted UI checkpoint and runtime confirmations are recorded in the dated Grimoire updates. Do not reopen completed behavior without a new regression report.
- Quickbar and cooldown: user-confirmed working behavior is documented in the corresponding patch notes and checkpoint sections.
- Passive School XP: preserve the established XP rules and update `SchoolXPDescriptions.smali` when adding a passive skill description. Do not create one class per skill.
- Hybrid research and Dungeon Generator work are separate workstreams. Read their own cold-start documents before continuing them; do not mix them into ItemManager changes.

## 6. Immediate continuation protocol — current (2026-11-29)

1. Use the latest inspected baseline `EK ENB 3.0_src.zip`, SHA-256 `846828400fb4e9bb4f3bc653c154461b3fd0190747306534142479844e701e49`, CRC PASS. Re-inspect any newer user archive before edits.
2. Hero Equip Java-Core ConstFix3 is accepted user-runtime PASS. Do not modify it without a new regression report.
3. ValidatedSwapCore already exists in the baseline and was runtime-exercised in the latest IMJ4 diagnostic logs (12 calls, no mismatch/invalid-owner flags). Do not install the redundant v5 candidate because it removes diagnostic logging.
4. Current Type B candidate is `IMJ4_SwapSlot_JavaCore_TypeB_v1.zip`, SHA-256 `1e8130272b89e0adbe01f38c3baba71c97c97c8342d5bbebcaa237f9222ec184`. It replaces only the mutation body of `ItemManagerSwapSlotAdapter.swapSlotRecordsCore` with delegation to new `ItemManagerSwapSlotCore` under `smali_classes2`. Java tests: 10 PASS; static Smali checks: PASS. User Apktool M build/runtime gate pending.
5. For user reports, inspect logs with Python and correlate exact source methods. Keep Transfer Core and accepted Hero Equip as no-touch boundaries.
6. Patch ZIPs contain only changed/new files and README. Report Java test, static validation, user build, and user runtime as separate statuses.
7. After user acceptance, update cold start, status and dated audit. Never commit raw logs/APKs/saves/assets.

Historical protocol/checkpoints below are retained for chronology but superseded by this current section where they conflict.

## 7. Repository maintenance

Follow [GitHub maintenance policy](GITHUB_MAINTENANCE.md). Keep the repository private, preserve historical evidence, verify committed content after writes, and keep this handoff synchronized with the accepted source and latest user-confirmed behavior.

## 8. Forge Upgrade UI display audit (2026-11-25)

The current user-uploaded `smali.zip` was inspected for Forge UI presentation. Its SHA-256 is `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`, with 4,971 ZIP entries and 4,754 Smali files; ZIP CRC passed. This differs from the baseline hash documented above (`784e859...`) by SHA and 39 bytes, although entry/file counts match. Use the uploaded archive as the current inspected source; do not claim it is byte-identical to the documented baseline.

Initial static findings and open tasks are recorded in [Forge Upgrade UI Display Audit — 2026-11-25](audits/FORGE_UPGRADE_UI_DISPLAY_2026-11-25.md), indexed in `docs/audits/README.md`. Forge presentation bridges, CharacterWindow Tooltip modes 1/2/4, ItemPreviewTable suffix builder, Hero equipment badge resolver, and Companion card/bag/equipment/quickbar badge paths were found. Full caller/context map is incomplete. A separate custom `GrimoireExchangeV5` section was also found: icon/count-only slots, no Forge name/badge/Tooltip calls in its class or SlotListener (potential display gap; runtime not tested). Distinguish it from standard CharacterWindow exchange, which opens with `NPCBagLootable` and uses mode 1 Hero bag / mode 4 companion bag; both modes are supported by the Forge Tooltip bridge + ItemPreviewTable. Shop sale selection uses the same CharacterWindow Hero-bag mode 1 and a `ShopSaleItemRecordBridge` status-removal hook (static only). Hero Grimoire selected-card and Companion selected-card custom builders both statically append Forge suffixes and feed Forge level into stat presentation. ForgeWindow shows base name plus a separate `+N` badge/current-upgrade line. Caller scan also mapped Shop, NPCBagLootable exchange, MapContainer, Loot, Activable, scripted windows and vault containers to the CharacterWindow; mode 4 is the selected Lootable-side Tooltip path. CharacterWindow Tooltip widget `e/a/d/e/s` statically adds Forge level to positive armor/damage bonuses and to both weapon damage endpoints; level 0 leaves base values unchanged. Direct UI name-builder scan found ItemPreviewTable, ForgeWindow, Hero Grimoire card and Companion Grimoire card. Hero Quickbar badge resolver statically supports Quickbar binding source Hero bag/equipment with itemId validation. First runtime scenario: **TEST 01 Hero Grimoire selected item card — user-confirmed runtime PASS on all points**. Correct `+N` suffix, Forge-adjusted min/max damage, selected-card values match actual equipped stats, backpack reorder preserves Forge status, vanilla item remains unchanged/no suffix, and no crash/regression observed. No patch was needed. Next runtime scenario: Companion Grimoire selected bag card. No APK build performed by assistant.



### Forge UI audit runtime checkpoint (2026-11-25)

**TEST 01 — Hero Grimoire selected item card: PASS, user-confirmed.** Correct Forge suffix; min/max damage adjustment; selected-card values match actual equipped stats; Forge status preserved after backpack movement/reordering; unupgraded item remains unchanged with no suffix; no crash/regression. See the dated audit for the full checklist. Next: Companion Grimoire selected bag card.


### Forge UI audit update — runtime TEST 02/03 (2026-11-25)

- TEST 02 Companion Grimoire selected-card presentation: user-confirmed PASS.
- TEST 03: Forge names/descriptions/status remain correct in tested Hero/Companion backpack/equipment contexts; single transfer PASS. Hero → Companion mass transfer FAIL: companion receives the selected quantity while the source Hero item remains in the tested log. The log records five successful destination additions (slots 14–18) from repeated operations opId 13–17, all with Hero source slot 16 / itemId 503 / InstanceId 246 still present after removal. A stale ItemRecord is also visible at physically empty Hero slot 19 (record itemId 503, InstanceId 248).
- Reverse Companion → Hero has no quantity selector; only single-item transfer is available. This is unavailable functionality, not a failed mass-transfer test.
- Current source path: `smali/e/a/d/e/h.smali`, private `a(I)`. In the ordinary exchange branch it invokes `Lootable.b(itemId)`, then `ContainerItemIdentityTransfer.finish()`, then `Items.j(Y0)`, then `HeroToCompanionTransferBridge.finish()`. `ContainerItemIdentityTransfer.begin()` does not arm for Companion NPCBagLootable, so its finish returns true without acting. `HeroToCompanionTransferBridge` captures the physical source slot by itemId and logs that the captured source remains present.
- Root cause is NOT yet proven. Do not claim exact Y0 value/mapping or infer it from uncorrelated REMOVE_SLOT mutation events. The WorldContainer-only `ShopSaleItemRecordBridge.removeSoldItem()` / `Items.i(itemId)` branch is not the tested ordinary Companion exchange path; keep branches separate.
- Immediate next work: trace Grimoire exchange callback and X0/Y0 semantics; correlate mutation events by timestamp and snapshots, not assumed opId; localize why `Items.j(Y0)` fails to remove the captured source; investigate stale record slot 19; only then design a narrow exact-slot correction. No patch, APK build, or new runtime test performed by assistant.
- Current inspected archive SHA-256: `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147` (same as audit source).


### Log re-analysis correction (2026-11-25)

Do not treat `opId 13–17` as one continuous mass-transfer loop: op13/op14 are only 156 ms apart, but op15 starts roughly 7 seconds later after a window refresh and a fresh read of Hero slot16. Exact user batch boundaries are not logged. Current `CharacterWindow.l()` maps Hero Backpack UI indices 0..19 directly to physical `Items.e(i)`. Static `Y0` is written by callback `b(II)` (plus constructor reset), not by mass handler `a(I)`; `NPCBagLootable.b(itemId)` simply adds to Companion Items, and `Items.j(slot)` does not mutate selection. The earlier claim that adding to Companion necessarily changes Y0 within one mass loop is unsupported. The logged removal indices (2 for op13/op14; 19 for op15–17) remain evidence of removal calls at those slots, while HTC bridge independently captures source slot16/item503/InstanceId246. The root cause of the mismatch remains unresolved; next trace exact UI selection mode/callback state and batch boundaries, without assuming Y0 changes during the loop.


### Mass-transfer defect localized (2026-11-25; static source + op15–17 log)

`CharacterWindow.a(I)` repeats the same selected `Y0` slot for every requested quantity: destination add(itemId), then `Items.j(Y0)`. It does not advance to another source slot or stop if the selected source slot becomes empty. For op15–17 the log shows `REMOVE_SLOT arg1=19` each time; after op15 slot19 is empty while Hero slots16 and17 still contain item503. Later iterations add to Companion slots17/18 and call removal again on empty slot19.

`HeroToCompanionTransferBridge.begin(backpack,destination,itemId)` independently calls `Items.f(itemId)`, which scans slots0..19 and returns the first matching physical slot. In this case it captures Hero slot16/InstanceId246 even when selected removal slot is19. Therefore the bridge identity check and physical removal target different duplicate instances. This explains the source-still-present diagnostics and stale-record risk. This is localized by current source plus op15–17 evidence; no patch design/build/runtime validation has yet been performed.

Required fix direction: for each transfer iteration, resolve an available concrete physical source slot for that itemId, use that exact slot for Identity capture and physical removal, and handle failed add/remove without duplicating items. Preserve Forge status, InstanceId, Quickbar bindings. Recheck relevant bridge APIs before designing patch.


### Mass Hero → Companion transfer fix candidate prepared (2026-11-25)

A narrow candidate patch was prepared against the exact current upload `smali.zip` (SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`). Patch ZIP: `HeroToCompanion_MassTransferFix_v1.zip` (SHA-256 `f4ae881abd7d1f84052ff0dc1a4578d7b3a7f19328b3b6e5ff077fb8971f5fe0`).

Changes:
- `HeroToCompanionTransferBridge`: new exact-source-slot 4-argument `begin(items,destination,itemId,sourceSlot)`; old 3-argument method retained as compatibility wrapper; added `resolveSourceSlot(items,preferredSlot,itemId)`.
- `e/a/d/e/h.smali`, private `a(I)`: for non-stackables, each mass-transfer iteration resolves the preferred selected physical slot if it still contains the item, otherwise the first remaining matching physical slot. The resolved slot is passed to both identity bridge setup and physical removal. Stackables remain bound to the selected slot so the loop does not spill into another stack. If no source slot is available, that iteration skips the destination add.
- The selected exact source slot is saved across diagnostic register reuse before physical removal.

Static validation performed with Python: patch ZIP CRC passes; only two Smali files plus README are included; local-register bounds and method-local branch labels checked for both changed files; exact method/call signatures checked against the current archive. **No Smali assembler/APK build was available, and no runtime test has been performed.** Treat this as a candidate pending user build/runtime test. Test duplicate non-stackable itemIds with distinct InstanceIds/Forge levels, transfer quantity, stackables, and failed destination insertion; verify source/destination counts, Forge status, InstanceId and Quickbar bindings.


### TEST 03 — Forge upgrades through exchange and ground-loot transfer: CLOSED (2026-11-25)

User confirms candidate patch `HeroToCompanion_MassTransferFix_v1` works correctly for all planned test points. Hero↔Companion transfer in the Exchange window works correctly. Transfer in the ground-loot pickup window also works correctly. Forge status/InstanceId handling and the tested transfer behavior are accepted. TEST 03 is CLOSED. No further changes requested for this test.


### Forge UI audit runtime update — TEST 04 Shop Sale: CLOSED (2026-11-25)

User confirms the Shop Sale patch works correctly. Forge-level grouping is preserved, and the selected sale quantity is respected after the v2 quantity fix. TEST 04 is CLOSED.

Accepted patch: `ShopSale_ExactSlot_ForgeGroupFix_v2_quantity_patch.zip`. The v1 candidate had a quantity bug that overwrote the requested quantity with the full Forge-group count; v2 corrects this by preserving the requested quantity and clamping only when it exceeds the available group count. User runtime confirmation supersedes the prior candidate status.

Latest user-uploaded `smali.zip` SHA-256: `bc3404250f9d513a2dbfc4bf8e53c8da1861d107e20c22b96d07233db3179f8a`. ZIP integrity check passed; 4,971 entries and 4,754 Smali files. This archive is the new source baseline for future work.


## Forge UI audit checkpoint — TEST 05/06 closed; new baseline (2026-11-26)

Latest user-uploaded source: `smali.zip`, SHA-256 `7a8cdc2665f29d152de5d28b4c492154415626152e90df3763ca2882dccf4883`. ZIP integrity checked with Python: 4,971 entries; targeted files present. This supersedes the prior 2026-11-25 baseline for future work.

- **TEST 05 — Loot/Vault/map containers and ground-dropped items: PASS, CLOSED.** User runtime confirmation: Forge-upgraded names/status and tooltip display are correct in tested contexts.
- **TEST 06 — Hero Grimoire equipped Forge-upgraded item tooltip: PASS, CLOSED.** User confirms all changes are applied and the Hero Grimoire tooltip works correctly, including equipped item context.
- The v1 candidate previously crashed due to an incorrect invoke opcode for `getBackpackForForge()`; v2 corrected `invoke-direct` to `invoke-virtual`. The current uploaded source contains the corrected call. Do not reopen unless a new regression appears.
- Broken elemental/damage icons in the Hero Grimoire weapon tooltip were corrected in the current source; user confirms the tooltip now works correctly. Static inspection shows `GrimoireGearV5` calls `GrimoireIconV5.damageIcon()` and icon/markup helpers. Do not assume every other tooltip UI path has runtime verification.

### Remaining Forge UI audit tasks (next dialogue)
1. Test Hero equipment Forge badges (armor, weapon, ring/other supported slots), including correct item/slot identity and no badge on vanilla items.
2. Test Hero Quickbar Forge badges, including bindings to backpack/equipment and stale/mismatched binding handling.
3. Test Companion Grimoire Forge badges: bag, equipment, Quickbar; verify Forge level and item identity.
4. Test standard CharacterWindow tooltip contexts not yet runtime-closed: Hero↔Companion exchange, shop selection/sale display, NPC/lootable containers, vault and other mode-4 contexts as applicable. Completed TEST 03 transfer preservation and TEST 04 sale behavior stay closed; only visual tooltip/icon contexts remain to be checked.
5. Test ForgeWindow presentation (base name, +N badge, current upgrade line, parameter preview).
6. Decide whether custom `GrimoireExchangeV5` compact icon/count-only slots intentionally omit tooltip/name/badge or whether a display enhancement is desired. Treat as a potential gap, not a confirmed defect.
7. Keep a test matrix with static evidence vs runtime PASS clearly separated; patch only if a concrete defect is reproduced.

**Current status:** TEST 01 Hero selected card PASS; TEST 02 Companion selected card PASS; TEST 03 transfer preservation PASS/CLOSED; TEST 04 Shop Sale grouping/quantity PASS/CLOSED; TEST 05 containers/ground items PASS/CLOSED; TEST 06 Hero equipped tooltip + elemental icons PASS/CLOSED. No APK build or runtime testing by assistant.


## Camera subsystem checkpoint — 2026-11-26

The newly supplied source was inspected: `smali.zip`, SHA-256 `667667ee2147d11895c771d87472844435d4bf0f0ea0216c164738796c4f77ad`, 4,979 entries, 4,761 Smali files, ZIP CRC/read validation passed. The Camera Zoom Settings v4 file `smali/e/a/d/k1.smali` is an exact byte-for-byte match to the v4 patch payload. v1-v3 are superseded. Tooltip behavior after Java migration is user-reported working; no new build was performed. The right-column layout runtime acceptance is not recorded in this checkpoint. The next camera task is render/NPC visibility-boundary investigation, not tooltip work. Read [camera subsystem status](camera/README.md) and [Camera Zoom and Render Visibility Research](research/CAMERA_ZOOM_AND_RENDER_VISIBILITY_RESEARCH.md) before continuing.


### Camera zoom hook order (static audit, 2026-11-26)

`GameLevelRenderer.a(F)V` (`smali/e/a/a/a.smali`) restores the prior user zoom factor at method entry, executes the native camera-follow/zoom logic, then reads the HUD mode and calls `CameraZoomController.applyUserZoom(camera, mode)` immediately before `camera.update()`. The helper is intended to apply only in mode 0 and multiplies the native camera zoom by the current user factor. The source contains a native camera zoom initialization of `1.8f` in `a()V`. This is static evidence; no APK build/runtime test was performed in this audit. The next test should verify that the existing zoom controls actually expand viewport/tile traversal sufficiently to observe the NPC visibility boundary, then continue the supplemental NPC render research. See [camera subsystem README](camera/README.md).


### Camera zoom button test target

Static mapping: `-` → zoomOut, `+` → zoomIn, `R` → reset. Zoom-out uses 1.15 per step and clamps at 1.75, so four `-` presses are expected to reach the clamp (calculated, not runtime-confirmed). Next runtime test: capture the same location/HUD mode 0 at reset and after four zoom-out presses, compare visible world area, then use the expanded view to observe the native/supplemental NPC visibility boundary. See the camera README.


## Java migration checkpoint — ForgeUpgradeData port (2026-11-26)

- Ported the verified Smali `ForgeUpgradeData` behavior into pure Java `java-migration/src/net/fdgames/mod/forge/ForgeUpgradeData.java`.
- Added smoke test `java-migration/test/net/fdgames/mod/forge/ForgeUpgradeDataTest.java`.
- Contract preserved: status key `FORGE_UPGRADE_LEVEL`, valid levels 0..6; read-only lookup requires existing InstanceId and does not create one; write validates equipment and InstanceId eligibility then creates identity and stores permanent status; clear removes only status; armor gating prevents armor bonus for non-armor-stat items.
- Source baseline for port audit: current supplied `smali.zip` SHA-256 `667667ee2147d11895c771d87472844435d4bf0f0ea0216c164738796c4f77ad` (4,979 entries; 4,761 Smali files; CRC passed).
- Local javac source/target 8 compilation and smoke tests passed: ForgeParameterCoreTest, ForgeUpgradeStateTest, ForgeUpgradeDataTest, ModuleRegistryTest, ModuleRegistryLifecycleTest.
- No DEX conversion, Apktool build, APK packaging, installation or runtime test was performed.
- Next: implement a concrete ItemManager adapter/DEX bridge against exact APIs; validate owner binding and canonical slots (backpack 0..19, equipment 100..111); keep UI reads non-creating. Then continue remaining Forge component ports.
- Patch ZIP: `ForgeUpgradeData_JavaPort_v1.zip`, contains only the new Java source, test, and README.


## Java Forge integration candidate checkpoint — 2026-11-26

Current inspected source SHA-256: `667667ee2147d11895c771d87472844435d4bf0f0ea0216c164738796c4f77ad` (4,979 entries; 4,761 Smali files; ZIP CRC passed).

A concrete Java adapter (`ForgeItemManagerAdapter`) was added and verified against exact current `ItemStatusManager` signatures. Integration candidate v1 preserves the public Smali `ForgeUpgradeData` API and delegates all four methods to Java core. Patch ZIP: `ForgeUpgradeData_JavaIntegration_v1.zip`, SHA-256 `7e599d1d2f39c5f9bc973ebd505e41f8803b2dc1f17069de3c22db010c6358fb`.

Java compile and tests passed: `ForgeUpgradeDataTest` PASS; `ForgeIntegrationCompileTest` PASS. D8 is unavailable here; classes4.dex, APK build/injection, install, and game runtime are NOT done. Do not install the Smali delegate without its Java DEX. D8 packaging instructions/script are in the candidate patch. Next: create classes4.dex, inject without replacing existing DEX, build/install, then read-only Forge UI test followed by mutation/transfer/save tests.


### Integration candidate package correction/final verification (2026-11-26)

Final patch ZIP SHA-256: `fc7f9ea1c328731b570066526f5ea613ca1e42e65323581f8e134a698afe4ef0`. ZIP CRC/read validation passed; includes the correctly rooted `smali/net/fdgames/mod/ForgeUpgradeData.smali` delegate and `build/build_classes4.bat`. The D8 script was corrected to locate the Java source/stub folders relative to the integration candidate folder. The earlier ZIP hashes are superseded.

Java compile and linkage tests: PASS. D8 conversion remains unavailable in this environment. No APK build/injection/install/runtime test has occurred. Do not install the delegate without the generated classes4.dex.


## Forge Java expansion research checkpoint — 2026-11-27

Start from `docs/audits/FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md` on branch `forge-java-migration`. Existing Forge stat audits were reviewed first. Next, verify their exact claims against the latest user-provided Smali archive by targeted Python inspection. All new Forge extension logic should be Java-first; Smali hooks/adapters only. No implementation or gameplay design decisions are made yet.


### Forge elemental/resistance source verification (2026-11-27)
The latest mounted source was verified by targeted Python inspection; source SHA `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`, ZIP CRC/read integrity PASS. The current resistance and weapon-damage path findings are recorded in `docs/audits/FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md`. Key design caution: general Forge +N already raises the primary typed damage of elemental weapons, while secondary damage is separate. No formulas/unlocks/costs/UI contract are approved yet; next audit targets item/weapon rules parsing and display paths.


### Forge research update — current typed damage/UI data (2026-11-27)
Targeted source review verified WeaponStats primary/secondary typed damage and proc parser fields; Rules.Item typed damageBonus/resistance; GrimoireGearV5 typed-bonus/resistance presentation; and ForgeParameterCore's limited Armor/Damage preview. The rules/items table is unavailable in the mounted files, so individual weapon data rows remain unverified. No implementation or gameplay design is approved.


### Java-first architecture proposal — Forge typed elemental/resistance expansion
The research audit records provisional Java Core / ItemStatus adapter / thin Smali game adapter boundaries and candidate hooks. No formulas, unlocks, costs, selection schema, or UI decisions approved. Rules/items data archive remains unavailable, so individual weapon records are not yet reviewed.


### Forge elemental/resistance research: rules data now audited
The user-provided `rules.zip` was analyzed with Python. Counts: 114 elemental primary WeaponStats rows, 700 secondary damage rows (one blank type), 15 typed Item.damageBonus rows, and 219 resistance-bearing item rows. See the dated audit for details. This is descriptive research, not an upgrade design approval.


## Forge balance filter clarification (2026-11-27)

For the new Forge system's balance analysis, exclude legacy dialog-Forge upgraded equipment from `items.txt` (commonly named `+1/+2/+3` and similar). The user says these legacy items will no longer be used. Keep data rows untouched; this is a filtering rule for analysis. Do not classify every plus-named item as legacy without checking.


## Java migration direction — 2026-11-27

Current sequence is **ItemManager Java migration → Forge Java migration → Elemental Damage/Resistance feature**. The elemental feature is paused until the Java architecture is established; secondary damage is not a standalone migration prerequisite. Start with [ItemManager Java Migration Audit](docs/audits/ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md). The current user source baseline used for that audit is SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`, ZIP CRC passed. Static architecture/callsite audit is complete; no Java implementation, DEX, APK build or runtime test has been performed. Preserve public ItemStatusManager Smali API compatibility, identity/owner/slot invariants, read-only non-creating behavior and save/load semantics.

### IM-J1 prototype progress — 2026-11-27

A pure Java ItemManager state-core prototype and smoke test have been added to the repository under `java-migration/src/net/fdgames/mod/itemmanager/` and `java-migration/test/net/fdgames/mod/itemmanager/`. `javac -source 8 -target 8` and 30 checks PASS. This is not production integration: the Smali ItemStatusManager API remains untouched; no D8/classes4.dex, APK build, installation or runtime test. Next: extend exact-semantic tests and settle DTO/compatibility strategy for direct ItemRecord/ItemStatus field consumers before any delegate or class replacement.

**IM-J1 test correction:** 30 checks PASS after correcting the exact `getRecord` guard semantics: non-positive itemId does not clear; positive identity-ineligible itemId clears the record even in a read path. The production Smali API is unchanged.

**IM-J1 transfer semantics:** the prototype test also covers simple `transferSlot` into an occupied state destination: it displaces the destination record and moves the source record unchanged; the caller is responsible for physical destination emptiness. Complex validated transfer is not yet ported.

### IM-J1 validated transfer checkpoint

Prototype now models `transferSlotIfMatches`: source itemId must match; destination record matching expected item is treated as occupied; mismatched destination record is replaceable only when adapter-provided physical destination itemId confirms the expected item. Success preserves the source record/InstanceId/statuses. Local compile and **44 checks PASS**. Physical resolver/owner registry integration remains pending.

### IM-J1 validated swap checkpoint

Prototype now also models `swapSlotsAcrossOwnersValidated`: physical itemIds validate records independently, stale records are cleared, matching records move, and same-owner swaps are supported. Compilation and **51 checks PASS**. No production integration.

### IM-J1 compatibility boundary audit

Current archive field census: direct public-field references exist for ItemRecord.itemId (20), instanceId (9), statuses (11), ItemStatus.value (4), expiresAt (5), spread across manager/DTO, persistence, diagnostics, physical audit and LostInventoryIdentityBridge. These field descriptors are a compatibility surface. Current persistence snapshot is version 1 and includes stable OwnerToken ownerType/ownerId, slot/itemId/InstanceId/statuses and nextInstanceId. Capture has physical verification rules and is read-only; restore clears/rebuilds only version 1, skips invalid records/unknown owners and recomputes the next ID. Full detail is in the ItemManager Java Migration Audit.


**Next IM-J1/J2 boundary task:** define Java-compatible DTO/facade strategy without duplicate state. Keep Smali API stable; verify exact class descriptors, field types/modifiers and direct consumer compatibility before replacing DTO files. Persistence capture/restore is not ported yet.
## 7. ItemManager Java migration checkpoint (2026-11-27)

- IM-J1 StateCore prototype is **not a game patch**. Its Java source and standalone tests are research assets; do not insert them into `smali_classes2`.
- Compatibility census completed against the current archive: `ItemStatusManager` API signatures, nested `ItemRecord`/`ItemStatus` descriptors, constructors/fields, and external field/method reference counts.
- Decision: preserve the Smali `ItemStatusManager` façade and DTO descriptors initially. Java must operate on the existing state/record references through a compatibility adapter; do not duplicate the owner map or InstanceId counter.
- Audit: [ItemManager Java DTO/Facade Compatibility Boundary](audits/ITEMMANAGER_JAVA_DTO_COMPATIBILITY_BOUNDARY_2026-11-27.md).
- Java integration, DEX/Smali assembly, APK build, installation and runtime test are **not done**.
- Immediate task: design and test the compatibility adapter boundary; only then migrate a low-risk method behind the existing façade.

### IM-JA2 shared-state adapter prototype (2026-11-27)

- A standalone adapter prototype now directly accesses the existing `ItemStatusManager.owners` map and preserves exact `ItemRecord` references; it does not create a duplicate map or InstanceId sequence.
- Prototyped clear-slot, move-slot and swap-slot record helpers matching the current Smali map mutation semantics. Owner resolution and diagnostics remain the façade's responsibility.
- Standalone Java compile passed; adapter test: **11 checks PASS**. Test stubs are only compile scaffolding.
- Prototype archive: `ItemManager_SharedStateAdapter_IMJA2_Prototype.zip` (not installable). GitHub source: `java-migration/prototypes/IMJA2/`.
- Still not integrated: no production Smali changes, DEX assembly, APK build, install or runtime testing.
- Next: review the adapter against the exact current facade call paths, then choose one low-risk operation for a real wrapper integration patch. Keep trace/debug logging and owner resolution in Smali unless explicitly migrated and verified.

### IM-JA3 MoveSlot integration candidate (2026-11-27)

- Prepared a narrow integration candidate replacing only `ItemStatusManager.moveSlot(Object,int,int)` with a Java delegate.
- Existing Smali synchronized facade, trace begin/end, boundary logging, owner resolution, and source/destination diagnostics are retained. Java helper is in the same package as `ItemStatusManager` so it can access the existing package-visible `owners` field.
- Java adapter mutates the existing map and preserves the exact `ItemRecord` reference; no duplicate map, InstanceId counter, record creation, or status copying.
- Standalone Java compile/test: **9 checks PASS**. Static source checks: method signature, diagnostics and helper invoke verified. ZIP CRC PASS.
- **DEX slot verified from the current source archive:** only `smali/` and `smali_classes2/` exist, so the next candidate is `classes3.dex`. The APK itself was not included; verify `classes3.dex` is absent before injection.
- The earlier archive/script naming `classes4.dex` was wrong and has been corrected.
- Corrected candidate ZIP: `ItemManager_IMJA3_MoveSlot_IntegrationCandidate_classes3.zip`; SHA-256 `70e9d730716de918fde409895fe1a3f1fc5cf060d0ac83a21f9d1e5668b3a468`.
- Standalone Java compile/test: **9 checks PASS**; static checks and ZIP integrity PASS.
- **Not ready to install:** D8 unavailable here; classes3.dex not generated; no Smali assembly, APK build/injection, installation or runtime test.
- Audit: [IM-JA3 DEX slot correction](audits/ITEMMANAGER_IMJA3_MOVESLOT_DEX_SLOT_CORRECTION_2026-11-27.md).
- Next: use the corrected `build/build_classes3.bat` with Android SDK D8, inspect the target APK to confirm the slot is free, then continue with integration/build checks.


## Current checkpoint: IM-JA3 Java DEX build kit update (2026-11-27)

Latest source archive inspected: `classes.dex` has 4761 Smali files; `classes2.dex` has 18. The MoveSlot adapter is currently integrated as Smali in classes2. Java build kit v2 adds a test batch and makes the D8 batch run the 7 standalone checks before DEX output. Java compile/test PASS; D8 unavailable here, so no classes3.dex/APK integration has occurred. ZIP SHA-256: `c3c3e56a6fff9a8443c990cf8adb6a0d43175010caa43a87ec135ea3dc6191b3`.

Next: run the Java test/build kit on Windows with the Android SDK D8; confirm the actual APK's DEX inventory before injecting anything. Do not replace the working Smali adapter yet.


## Java → Smali pipeline checkpoint (2026-11-27)

The current migration workflow is clarified for Smali-based APK integration: **Java source → class files → temporary DEX (D8) → Smali (baksmali) → patch integration**. DEX is not the final artifact and does not need to be retained. A direct Java-to-Smali converter is effectively a wrapper around this conversion chain; the project should use a reproducible multi-file pipeline rather than one-file pseudo-converters.

Prepared clean source/build kit: `ItemManager_IMJA3_MoveSlot_JavaSource_SmaliPipeline.zip`, SHA-256 `2537a137a07d93e062e708472d66ebd6cb994ff41df08c2326d54ae3d43eb8b1`. It contains Windows and Termux scripts plus README. Java compile/test: **7 checks PASS**; Bash syntax validation PASS; ZIP integrity PASS. D8 and baksmali are not available in the current environment, so the conversion itself remains unverified. No Smali output, APK build/injection, installation or runtime test performed.

Immediate next step: obtain/locate a verified D8 and baksmali toolchain on the user's Windows PC or Termux, run the pipeline, inspect generated Smali against the current game baseline, and only then prepare the minimal integration patch. Do not replace the currently working Smali MoveSlot implementation before user build/runtime confirmation.


## IM-JA3 MoveSlot Type B candidate — 2026-11-27

User preference established: assistant performs Java compile/tests, Smali checks and packaging; user receives only Type B ZIP for Apktool M. Candidate patch `ItemManager_IMJA3_MoveSlot_JavaMigration_TypeB_v1.zip`, SHA-256 `5e17c6cdc348705ff4581f930435ba646447cbdff9d6b084f250110693b55f96`, based on archive SHA `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`. Contains only `ItemStatusManager.smali` (targeted moveSlot delegation) and new helper under `smali_classes2`, plus README. Java test harness: 7 checks PASS; targeted replacement unique; static helper checks; ZIP CRC PASS. D8/baksmali conversion was not available in this runtime and outbound DNS was blocked; helper Smali was carried forward from the previous candidate, not freshly generated. No Apktool M assembly, APK build, install or runtime test. Treat as candidate pending user build/test. This preserves the current two-DEX-root layout and does not introduce classes3.


## Working protocol — responsibilities locked (2026-11-27)

**Assistant (Type A work):** analyze current baseline; write/modify Java and Smali; run available Java compilation/tests; perform static Smali/API/register/descriptor/structure checks; prepare and integrity-check patch ZIPs; document exact changes, limitations, and test status. If required toolchains are unavailable, clearly state what could not be verified; do not claim successful conversion/build/runtime testing.

**User (Type B acceptance):** receives only ready patch ZIPs containing changed/new files and a concise README; applies patch to the Apktool M project; performs APK assembly; installs/runs the APK; carries out in-game testing and reports build errors, behavior, or logs. APK assembly and subsequent game testing are explicitly the user's responsibility and are not expected to be performed by the assistant.

**Patch layout:** use existing project DEX roots. For this baseline, place new mod classes in smali_classes2/ unless verified constraints require otherwise; keep hooks/targeted changes in the appropriate existing Smali tree. Do not introduce a new DEX root without a verified need. ZIPs should include only changed/new files plus a brief README, not the whole project.

**Release status labels:** assistant checks = Java compile/tests and static validation, explicitly listed; user checks = Apktool M build and in-game test. Never imply the latter are done before user reports results.


## Trait tooltip localization bugfix — candidate (2026-11-27)

User reported raw trait key displayed in item tooltip (example `+1 trait_endurance`) while confirming IM-JA3 MoveSlot works. Current uploaded baseline `EK ENB 3.0_src.zip` was inspected. `GrimoireGearV5.smali` has 3 item-trait tooltip rendering call sites that take `CharacterTraits.c(I)` raw key and append it without localization. `GameString.a(String)` exists in baseline and performs lookup. Type B patch `TraitDescriptionFix_v1_TypeB.zip`, SHA-256 `e1f9490585fa336bf357183104bfd3c802776a12f9c346a009b9eaa99392704b`, changes only `GrimoireGearV5.smali`, inserting `GameString.a(String)` at all 3 call sites, reusing existing registers. ZIP integrity verified. APK build/install/runtime not performed; user-side validation pending.


## Trait tooltip localization fix v2 (2026-11-27)

User provided extracted localization tables (`strings.zip`), confirming keys `TRAIT_STR`, `TRAIT_END`, `TRAIT_AGI`, `TRAIT_INT`, `TRAIT_AWA`, `TRAIT_PER` with Russian translations. Root cause: `CharacterTraits.c(I)` returns raw/malformed keys (`trait_endurance`, etc.); `CharacterTraits.d(I)` correctly resolves localized labels via GameString and the TRAIT_* keys. Prepared Type B patch `TraitDescriptionFix_v2_TypeB.zip`, SHA-256 `334de30583e34e158d1bec2ad444c3a2a5ea7565f99be44ede24fb3e2ac6c917`. Exactly four display-name call sites in `GrimoireGearV5.smali` changed from `c(I)` to `d(I)`. ZIP integrity verified. APK build and game test pending user.


## Trait Description Localization Fix v2 — user confirmed (2026-11-27)

User tested `TraitDescriptionFix_v2_TypeB.zip` in game and confirmed tooltip now correctly displays `+1 Выносливость`. The fix is accepted. Root cause/correction: use `CharacterTraits.d(I)` (localized trait name via TRAIT_* strings) instead of `CharacterTraits.c(I)` (raw malformed/internal key). Patch changed four call sites in `GrimoireGearV5.smali`. User runtime confirmation received; no further fix needed.


## ItemManager roadmap clarification and ClearSlot patch (2026-11-27)

User clarified: ItemManager must undergo Java migration after stabilization; the current Smali helpers are not the final migration. The agreed goal remains full Java migration behind thin Smali facade/hooks, while user receives only Type B build/test patches.

Prepared `ItemManager_ClearSlot_TypeB_v1.zip`, SHA-256 `ae49d59860916e59bcd904e640a8e36dcb96da81910aa3635d3954d9b9e8f069`. It changes `ItemStatusManager.clearSlot()` only at the record-removal operation, delegating to a new helper in `smali_classes2`. Facade keeps synchronization, boundary log, owner resolution, map lookup, and record diagnostics. Helper removes the slot key from the already-resolved HashMap; no new state/identity is created. Static target uniqueness/signature checks and ZIP integrity pass. This is explicitly a modularization/seam patch, NOT Java-compiled migration; actual Java migration is still planned after stabilization and verified Java-to-Smali toolchain. User-side APK build/game test pending.

ItemManager stabilization sequence: MoveSlot (user-confirmed) → ClearSlot (current patch) → SwapSlot → transfer/owner moves → persistence/save-load audit → regression audit across grimoire, quickbar, exchange, ground loot, companion. Then perform Java migration of stabilized ItemManager operations behind existing Smali facade, keeping shared state/DTO compatibility and no duplicated owner map or InstanceId counter.


## ClearSlot diagnostic correction (2026-11-27)

Inspection of current diagnostic files found two separate switches: `ItemManagerPhysicalAudit.enabled` (currently enabled by default, controlling physical audit scans) and `ItemStatusDebugLog.enabled` (default false, controlling actual file logging). The latter is temporarily enabled by DropIdentityDiagnostic, but there is no general UI toggle call found in the current source archive. Previous ClearSlot patch therefore could not produce useful evidence when ItemStatusDebugLog was disabled.

Prepared `ItemManager_ClearSlot_Diagnostic_TypeB_v1.zip`, SHA-256 `0b47e0168384aa904fde495501945ab5b7fe23e9cb89431d5ae0261b92e7a6c4`. It temporarily enables ItemStatusDebugLog only during clearSlot and restores the previous state. It emits `CLEAR_SLOT_DIAG|BEGIN|NEW_PATCH_FACADE`, `CLEAR_SLOT_PATH|NEW_ADAPTER_CALL`, and helper marker `CLEAR_SLOT_IMPL|NEW_HELPER|REMOVE`; it logs record-before where present and checks map containsKey afterward, expected `CLEAR_SLOT_DIAG|AFTER|ABSENT|PASS`. This distinguishes the new adapter path from old inline implementation. ZIP/static marker/structure checks passed; user APK build/game test pending.


## ClearSlot Diagnostic v1 — log analysis result (2026-11-27)

User supplied `item_manager_debug_1.txt` (1,553,311 bytes). Analysis: 656 RECORD_CLEAR_SLOT section headers; 655 occurrences each of `NEW_ADAPTER_CALL`, `NEW_HELPER|REMOVE`, and `AFTER|ABSENT|PASS`; zero `AFTER|PRESENT|FAIL`. Thus new ClearSlot adapter/helper path is confirmed for 655 calls and record removal postcondition passed each time. One section (slot 0 at timestamp 1795773932400) was incomplete/misaligned in the logger stream and cannot be classified; no evidence it ran old inline code. Log has no ERROR/FAIL/CRASH/WARN text. ClearSlot called repeatedly during initialization/rebuild-like operations across slots (especially 0,1,2,3,4,6,10,11,17); this appears diagnostic call volume, not proof of a gameplay issue. Snapshot at end includes owners HERO, COMPANIONs, WORLD_CONTAINER, MAP_CONTAINER and ItemRecord/Forge statuses. Logging formatter concatenates diagnostic marker lines without newline separators, reducing readability; note for later cleanup. ClearSlot new helper path accepted as verified by log, pending user behavioral confirmation if any specific gameplay scenario was intended.


## ItemManager Java migration checkpoint — 2026-11-28

EK ENB 3.0_src.zip — SHA-256 `76aabc415d62fedff6bd085afd68192f2b1f694719166788318d9d798d3f77fc`; 5,012 ZIP entries, 4,789 Smali files (4,764 in smali/, 25 in smali_classes2/), ZIP CRC PASS.

Transfer Core V2 is runtime-confirmed from the user's compact log: 11 ENTER operations and 11 TRANSFER_SUCCEEDED results, with no Core failures/mismatch markers. The Lite logging reduction is approximately 99.84% versus the previous 1.417 MB log. Startup/save/load/transitions look normal in the supplied init log; the repeated bounty_solliga quest errors are unrelated and not attributed to ItemManager.

Logger formatting candidate: `ItemManager_Logging_Lite_NewlineFix_v1_20261128.zip`, only ItemStatusDebugLog changed. It normalizes literal escaped newlines and appends missing line endings. Static validation only; runtime pending.

Next Java migration candidate is the mutation portion of `swapSlotsAcrossOwnersValidated`. A pure Java prototype was created and tested: 14 assertions PASS. It snapshots both records, clears prior bindings, and rebinds only itemId-validated records, preserving exact ItemRecord references and same-owner semantics. Prototype ZIP: `ItemManager_ValidatedSwapCore_JavaPrototype_v1_20261128.zip`. It is not integrated; D8/baksmali are unavailable here, and no APK build/runtime test was performed. Existing Smali remains authoritative. See the dated audit for details.

Do not apply the earlier Transfer Core v6 candidate blindly: it was based on `EK ENB 3.0_src(7).zip` SHA `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`; current inspected archive is the newer SHA above.


## Logger newline patch runtime regression — 2026-11-28

NewlineFix v1 runtime correctly separated lines but regressed Lite filtering: `item_manager_debug_3.txt` was 1,123,032 bytes / 18,149 lines and contained 4,588 STATUS_VALUE_READ, 972 PHYSICAL_AUDIT and other verbose records. Transfer Core still passed: 10 ENTER / 10 SUCCESS, no failure or mismatch markers. Init log had no crash/fatal/exception markers; recurring bounty_solliga quest initialization errors remain unrelated. Corrected candidate is `ItemManager_Logging_Lite_NewlineFix_FilterPreserved_v2_20261128.zip`, SHA `b66cf974eb8d6e24aa7522e5cbe3623c8087888eaab9ce735956fca1ce2e2aac`; static checks only, runtime pending. See audit `docs/audits/ITEMMANAGER_LOGGER_NEWLINE_REGRESSION_2026-11-28.md`.


## Hero Grimoire same-item equip regression — 2026-11-29

Current source audit confirms the Hero bridge discovers the destination using post-hoc numeric `itemId` snapshot comparison. Equal itemIds with distinct InstanceIds can therefore skip ItemManager reconciliation. Companion equip uses explicit source/destination slots and does not depend on that diff.

A Java prototype was created: `HeroEquip_InstanceId_JavaCore_Prototype_v1.zip`, SHA-256 `ee9093ecae5ce27aa6f3f431b626ba221d51c99bef3af74ab3bfdb26ee327934`; **30 assertions PASS**. It resolves destination routing (including vanilla ring rules), validates source/destination InstanceIds, calls the existing validated swap facade, and checks IID postconditions. This is prototype-only: no production Smali integration, no APK build/install/runtime test. D8 remains rejected and Java-to-Smali conversion is not yet an established pipeline.

Next: capture the exact target sheet index from the vanilla `CharacterInventory.a(I)Z` equip branches, then replace the bridge's itemId-diff gate with explicit slot transaction context. See `docs/audits/HERO_EQUIP_INSTANCEID_TRANSACTION_CORE_2026-11-29.md`.


### Hero Equip Smali candidate — 2026-11-29
Candidate `HeroEquip_InstanceId_JavaCore_Smali_Candidate_v1.zip`, SHA-256 `1bfabc871db921e933399198dfcea6eb4130f4f153344c01af32f9eb21831151`. Three Smali files only: exact target index/source itemId capture in vanilla equip method; explicit bridge transaction replacing `findChanged(itemId)`; new helper in `smali_classes2` performing IID pre/post checks around the existing validated swap. Python static checks PASS (register bounds/encoding limits/labels/descriptors/mapping). Java prototype 30 assertions PASS. No assembler, APK build/install/runtime test. Build/test is the next gate; D8 remains rejected. See dated audit.


## Smali const literal assembler correction — 2026-11-29
The first candidate failed Apktool M smali assembly because equipment sheet-index literals 8 and 9 were encoded with `const/4`, whose signed 4-bit literal range is -8..7. Corrected both to `const/16`. Corrected candidate SHA-256 `1bfabc871db921e933399198dfcea6eb4130f4f153344c01af32f9eb21831151`; ZIP CRC PASS; Python scan reports no out-of-range `const/4` literals. This is a static correction only; user rebuild/runtime remains pending.


## Mandatory diagnostic coverage rule — 2026-11-29

Every patch must immediately include a diagnostic-coverage check. Verify that diagnostic calls are actually connected to the production path, not merely that logger/helper classes exist. If coverage is missing, add markers and before/after snapshots; statically check reachability, descriptors, registers, labels and ZIP integrity before delivery. This rule was added after SwapSlot and MoveSlot facades were found to call their cores without diagnostic logging.

Current diagnostic patch: IMJ4_SwapSlot_MoveSlot_DiagnosticCoverage_v1.zip (SHA-256 e29ce30ef17a1d37912bef2bbedfe4b068b23098c7b90b37159fb5338b537265). It instruments the synchronized SwapSlot/MoveSlot facades with BEGIN, CORE_CALL/RETURN, owner/map status and before/after slot snapshots. One Smali file only; mutation cores unchanged. Static checks/ZIP CRC PASS; APK build/runtime pending. See docs/audits/DIAGNOSTIC_COVERAGE_SWAP_MOVE_2026-11-29.md.


### Diagnostic patch correction — VerifyError (2026-11-29)
The initial SwapSlot/MoveSlot diagnostic patch crashed on class verification because HashMap.get returns Object and the snapshot helper expects ItemRecord. Do NOT install the original diagnostic ZIP. Corrected archive: IMJ4_SwapSlot_MoveSlot_DiagnosticCoverage_v1_VerifierFix.zip, SHA-256 379204e3d9597d31a196516d3ff1847563d8bc411128d38688f423ebe23db33a. Explicit ItemRecord casts added after all eight v2 object reads (4 per facade). ZIP/static checks PASS; build/runtime pending. See docs/audits/DIAGNOSTIC_COVERAGE_VERIFYERROR_FIX_2026-11-29.md.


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



## CURRENT HANDOFF — Next ItemManager migration seam selected (2026-11-29)

Baseline re-verified from user upload `EK ENB 3.0_src(20261129-164135).zip`: SHA-256 `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`, 5,017 ZIP entries, 4,794 Smali files, ZIP integrity PASS. This matches the baseline hash recorded at the accepted runtime checkpoint.

MoveSlot (10 PASS), SwapSlot (8 PASS), Hero Equip (2 PASS) are accepted. Transfer Core and Hero Equip Core remain NO-TOUCH. Do not repeat their tests absent a specific defect.

Targeted source audit selected the next design seam: **ItemRecord create/replace mutation inside `ItemStatusManager.getRecord(Object,int,int,boolean)`**. This is a central production path used by create-enabled `getInstanceId` callers (16 references in 13 Smali files) and is distinct from read-only APIs. Facade must retain eligibility rules, owner resolution, map-create policy, logging, synchronized/public API compatibility and current behavior. Proposed core owns only deterministic slot-record lookup/create/replace and InstanceId allocation. No implementation has started.

Exact semantics and synthetic test matrix are in [ItemManager Record Create/Replace Seam Audit](audits/ITEMMANAGER_RECORD_CREATE_REPLACE_SEAM_2026-11-29.md). Other candidate boundaries (Forge status CRUD, owner migration, persistence restore/ground-loot merge) were compared and deferred; lifecycle/persistence remain high-risk.

Next: design counter ownership/result signaling and core contract; then implement in `smali_classes2`, Python static checks, synthetic tests and production-path diagnostic coverage. D8 remains rejected. No runtime tests or patches were performed in this audit.


## CURRENT HANDOFF — IMJ5 Record Create/Replace candidate (2026-11-29)

Baseline: `EK ENB 3.0_src(20261129-164135).zip`, SHA-256 `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`, 5,017 entries / 4,794 Smali files / CRC PASS.

Next migration seam selected and candidate prepared: `ItemStatusManager.getRecord(Object,int,int,boolean)` create/replace mutation. Patch ZIP `ItemManager_RecordCreateReplace_JavaCore_TypeB_v1.zip`, SHA-256 `812d449213d36a411ab182fae491dec63849f40198854f0c21f18629bd2ceb77`. It contains only the modified `ItemStatusManager.smali`, new `ItemManagerRecordCreateReplaceCore.smali` under `smali_classes2`, and README. The facade keeps rules/eligibility, owner resolution/map creation policy, synchronization, mismatch/create diagnostics and public descriptors. The core reuses the shared `nextInstanceId` and existing ItemRecord.

Validation: Python static scan of 52 methods across facade/helper (register and p-register bounds, branch labels, invoke word limits, method balance): PASS, 0 errors. Exact helper/logger/field/constructor descriptors verified. Java semantic models: 53 checks PASS (26 helper + 27 facade). No Smali assembly/Apktool build, install or runtime test.

Runtime gate: test only create/reuse, read-only missing/mismatch, mismatch replacement, positive ineligible clear-on-read, non-positive itemId no-clear, and owner-map read-only/create behavior. Verify actual production-path diagnostic BEGIN/RETURN and before/after snapshots with ItemStatusDebugLog enabled. Do not repeat accepted MoveSlot (10 PASS), SwapSlot (8 PASS), or Hero Equip (2 PASS). Transfer Core and Hero Equip Core remain NO-TOUCH. D8 remains rejected.

Audit: [Record Create/Replace seam audit](audits/ITEMMANAGER_RECORD_CREATE_REPLACE_SEAM_2026-11-29.md).


## IMJ5 Diagnostic Coverage Follow-up — 2026-11-29

Audit of the v1 candidate against the seven real gameplay scenarios found that scenarios 1–4 enter the Java core, but three facade guard paths did not produce explicit diagnostic evidence: empty/non-positive itemId (test 6), identity-ineligible item cleared through legacy clearSlot (test 5), and owner-map missing read-only (test 7A). These paths intentionally bypass the mutation core.

Prepared diagnostic-coverage patch v2: `ItemManager_RecordCreateReplace_JavaCore_TypeB_v2_DiagnosticCoverage.zip`, SHA-256 `267c167ac331fd4e1bee6f35a57ad78d43b95477e90d379c8a10afee72ca3a0f`. It adds facade guard markers `RECORD_CREATE_REPLACE_CORE_BYPASS_EMPTY_ITEM`, `...BYPASS_SKIP_IDENTITY_CLEAR`, `...BYPASS_OWNER_MAP_READONLY`, and `...OWNER_MAP_CREATE`. Bypass markers explicitly mean the facade observed the case but the new core was not invoked; create-path owner-map marker is followed by core BEGIN/RETURN.

Static scan of 52 methods across facade/helper: register bounds and branch labels PASS, 0 errors; ZIP CRC PASS. No assembly/build/install/runtime performed. For boundary and guard markers, enable both `ItemStatusDebugLog.enabled` and `verboseEnabled`. Patch v2 is the recommended test package; v1 remains superseded for diagnostic coverage.


## Startup Crash / GroundLoot Load Guard — 2026-11-29

Crash log: `ClassCastException: com.badlogic.gdx.utils.r cannot be cast to net.fdgames.GameEntities.Final.Loot` in `GroundLootBridge.bindLevel`, while iterating `GameLevelData.loots`. Chain audit: the typed level-loot list is later cast in GameLevelData and GroundLootPersistence restore; therefore merely guarding this bridge without sanitizing the list would leave downstream crash sites. Combined hotfix sanitizes at bindLevel: valid Loot entries bind/seed normally; non-Loot entries are removed using Iterator.remove and logged as `GROUND_LOOT_LOAD_INVALID_ENTRY removedIndex=... class=...`.

Patch: `ItemManager_IMJ5_v2_GroundLoot_LoadGuard_Combined_Hotfix.zip`, SHA-256 `f6488299912380feeb9f4cfa51f142831b8f0b6cda8849e3a379f41bb4c8fb97`. Contains IMJ5 diagnostic v2 + core + GroundLootBridge guard. Static checks: ZIP CRC PASS; instance-of precedes cast; iterator removal and logText call verified; branch targets pass; locals/register bounds pass. APK assembly/build/install/runtime NOT performed. Root cause of the unexpected serialized `com.badlogic.gdx.utils.r` remains unknown. This hotfix is recommended over separate v2 archive for next launch test.


## 2026-11-30 — F-025 working disposition clarified

F-025 is not an active routine ItemManager audit. Do not re-run its audit, gameplay scenarios, or patch work during ordinary development. For Java migration, the existing historical study is considered sufficient; only inspect a narrow detail if a concrete migration question cannot be answered from the archived research, or if new contradictory evidence appears. This refines the earlier “cancelled” wording without reopening the finding.


## Latest accepted and pending ItemManager checkpoint — 2026-11-30

### Transfer Core v4 Clean Current Baseline LoggingOnly — ACCEPTED

User confirms patch `ItemManagerTransferCore_v4_Clean_CurrentBaseline_LoggingOnly.zip` was installed, Apktool APK build succeeded, and game launch was confirmed. SHA-256: `76a6845060d8193b32903065e27ee8d5765e5eb1c440fccbbb82d8335c2b5946`. This closes build/startup acceptance. Transfer scenarios were not repeated or newly claimed.

### Lifecycle Reset Core v1 — CANDIDATE, STATIC ONLY

Candidate archive: `ItemManager_LifecycleResetCore_v1_CurrentBaseline.zip`.
SHA-256: `7099a406e5ffa02dd55069f0cc89a0f182a62b13281253e7d5235d3c6b04a1c3`.

Based on current `EK ENB 3.0_src.zip` SHA `24cbbd727ba5fec75673833afbf0e6d0a343ea2b00daa95703c5457e9faf6075`. Five changed/new entries only: ItemStatusManager facade, GameData New Game hook, ItemManagerPersistence restore entry, new `smali_classes2/net/fdgames/mod/ItemManagerLifecycleResetCore.smali`, README.

The candidate makes New Game and every persistence restore use one M-first lifecycle reset. It clears canonical records, resets IID counter, clears Registry tokens/bindings and seed cache, then advances lifecycle generation. Version-1 restore reconstructs saved records from the clean baseline; null/unknown-version restores remain clean. Static Python checks and 8-scenario/22-assertion lifecycle model PASS. No Smali assembly, Apktool build, install or runtime testing for this candidate.

See [Lifecycle Reset Core v1 audit](audits/ITEMMANAGER_LIFECYCLE_RESET_CORE_V1_2026-11-30.md). Next: user build and focused New Game / v1 save / legacy null / unsupported version / consecutive-load tests.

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


## CURRENT HANDOFF — TAKE ALL Transfer Core verifier crash (2026-11-30)

Crash file `crash_1796016692085.txt` confirms a verifier failure during ground-loot TAKE ALL:
`VerifyError: ItemManagerTransferCore.constructor() failed to verify; Expected initialization on uninitialized reference`.
Call chain: `ItemStatusManager.transferSlotIfMatches -> TakeAllIdentityTransfer.finishItem -> Items.h -> Loot.b -> CharacterWindow.touchDown`.
Root cause: helper class declares `.method private constructor()V` instead of Smali/JVM `<init>()V`. This is a verifier rejection, not a runtime transfer logic failure. Corrected candidate: `ItemManagerTransferCore_v4_ConstructorFix_WithLogging.zip`, SHA-256 `7c5d0706d57086dba3984334ec314068b4c9bcb9140af74d331c595f25b5ae63`. Only 2 files: classes2 ItemManagerTransferCore.smali + README. ZIP CRC PASS. Existing core diagnostics retained. Current base archive SHA-256: `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`. Assistant has not assembled/built APK.

Next user test: install this correction only, build and launch. Then test TAKE ALL once on a ground pile with multiple items. Collect `ItemStatusDebugLog`/ItemManager diagnostic output if available and the crash file if it still fails. Do not repeat previously accepted transfer tests unless regression evidence appears. Previous Transfer Core v4 logging-only ZIP is superseded for gameplay test by this constructor-fix archive.


## Verifier / Smali structural audit — 2026-11-30

Audited current baseline `EK ENB 3.0_src.zip`, SHA-256 `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`, plus recent ItemManager/TransferCore/StatusMutation/LifecycleReset/RecordCreateReplace/GroundLoot patch overlays.

Confirmed defect: exactly one malformed constructor declaration in baseline: `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`, `.method private constructor()V`. Corrected overlay uses `<init>()V` and retains diagnostics. Current correction ZIP SHA-256 `7c5d0706d57086dba3984334ec314068b4c9bcb9140af74d331c595f25b5ae63`.

Static audit coverage: 151 relevant mod Smali files / 766 methods across baseline+recent patch overlays. Checks: malformed constructor declarations, register references, invoke argument word counts, 35c register encoding (v0-v15), invoke/range word spans, branch label resolution, duplicate class overlays, and internal constructor-reference presence. Result: 0 remaining findings in the corrected overlay. Constructor matching scan had two false positives for external LibGDX NinePatch/ProgressBar due to invoke-direct/range and was manually verified; both are valid. Recent patch ZIPs CRC PASS. No APK assembly/build/runtime validation: apktool and smali executables are unavailable in this environment.

Audit is static and does not prove verifier/type-flow correctness; final proof requires user's Apktool build. Do not rerun previously accepted gameplay scenarios; the focused TAKE ALL test after constructor fix is pending.


## COLD-START UPDATE — 2026-12-16 (TreluzUpgrade client persistence audit)

- External reference source: `Exiled-Kingdoms-Multiplayer-3.2_src.zip`, SHA-256 `77f6dea85ec13932837fa88578c36fd4c0b3beb1a4daf3eed0e8c0e2dea9564e`.
- Continued the static audit of `treluz.mod.TreluzUpgrade`, strictly on the client/single-player side.
- Confirmed encoded Treluz item IDs remain integer values through backpack/equipment, lostBackpack/lostEquipment, recovery, ground Loot, MapContainer and WorldContainer paths. No base-ID rewrite was found in those client paths.
- Confirmed the save object contains both GameData and GameLevelData; GDX Json includes private non-static/non-transient fields, including Items arrays, Loot.items and GameData.worldContainers. Load restores GameData and passes saved leveldata through GameLevelData.E().
- Static conclusion only: actual APK save/load round-trip was not run.
- Confirmed base-game lifecycle risk: Player.N1() replaces previous lostBackpack/lostEquipment objects, so a second loss event before recovery can overwrite the earlier lost inventory.
- Cooperative server implementation, `ekup`, network snapshots and server-side restore are explicitly out of scope and must not be resumed unless the user changes that decision.
- No game patch was created. Forge core and accepted ItemManager/ForgeUpgradeData implementation were not modified.
- Detailed audit: [Кузница/TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](../%D0%9A%D1%83%D0%B7%D0%BD%D0%B8%D1%86%D0%B0/TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md).
- Forge documentation index: [Кузница/README.md](../%D0%9A%D1%83%D0%B7%D0%BD%D0%B8%D1%86%D0%B0/README.md).


## COLD-START ADDENDUM — 2026-12-16 (Treluz client trade/transfer paths)

- Дополнительно прослежены `a1/f.L()` drop, `a1/f.M()` Lootable transfer, `Items.r()` slot swap и `a1/f.P()` торговая оценка.
- Drop/transfer сохраняют исходный encoded item ID; swap переносит itemList и stackUnits напрямую.
- Торговая оценка и классификация Shop используют `Rules.f()`, следовательно, работают с виртуальным Treluz Item и его value/type.
- Server/co-op часть остаётся исключённой. APK runtime проверки не проводились; Forge core не менялся.


## COLD-START ADDENDUM — 2026-12-16 (Treluz NPC/reward/scripted item audit)

- Source archive unchanged: `Exiled-Kingdoms-Multiplayer-3.2_src.zip`, SHA-256 `77f6dea85ec13932837fa88578c36fd4c0b3beb1a4daf3eed0e8c0e2dea9564e`, ZIP CRC PASS.
- Continued client-only audit. Co-op server, `ekup`, multiplayer snapshots and server restore remain explicitly out of scope.
- NPC vendor stock is represented by `Shop`, created by `MonsterSpawn.<init>` and map parser `x0/b.n()`. Shop stores item IDs in `Items` and uses `Rules.f()` for category/type. Actual map/shop data was not included in the ZIP.
- DynamicQuest completion chain `DynamicQuest.d()` → `Rules.k()` → `RewardTable.b()`. `RewardTable.b()` ignores the boolean from backpack `Items.a()`; with a full backpack the item reward can be lost while quest completion proceeds.
- Generic scripted grants use `CharacterSheet.b(I)`, which drops the exact item as ground Loot and logs a warning if backpack insertion fails. Plant harvest also checks insertion success before consuming the plant.
- `MapContainer.F/G()` quest/loot-table seeding ignores add result; real content overflow not verified because data files are absent.
- Ground Loot merge path `z0/z.E(I)` → `Loot.<init>(x,y,ArrayList)` copies source items with unchecked `Items.a()`, then unconditionally destroys source piles. If merged contents exceed 20 independent slots, excess items can be lost. Runtime reachability/overflow not tested.
- Scripted removal uses exact IDs through `Items.q(I)` / `CharacterSheet.b0(I)`; base ID does not remove an encoded Treluz variant.
- No patch created; Forge core unchanged; APK build/runtime tests not performed.
- Full audit: [TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](../%D0%9A%D1%83%D0%B7%D0%BD%D0%B8%D1%86%D0%B0/TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md).


## COLD-START ADDENDUM — 2026-12-16 (NPC death loot table path)

- Audited `NPC.X()V` standard loot selection: `Rules.e(tableId)` returns positive item IDs; `Rules.d(tableId)` handles gold; a `Loot(x,y,itemIds,gold)` object is constructed.
- `Rules.e()` targets 1/2/3 successful non-guaranteed drops by progression threshold, but only increments its cap counter for entries with `chance < 100`. Guaranteed entries are not capped by that counter.
- `Loot.<init>(x,y,ArrayList,gold)` delegates item insertion to `Items.b(ArrayList)`. That void method returns early when its 20-slot inventory is full; caller receives no overflow result. Encoded Treluz IDs are non-stackable, so each needs its own slot.
- Real loot table data was absent from the source ZIP; overflow in stock content is unconfirmed.
- `NPC.X()` also calls `TreluzLoot.onMonsterLoot()`, which builds additional upgrade-material Loot and hands it to `EkmpLootNative.registerMonsterPile()`. That bridge and all co-op server delivery are intentionally excluded; do not infer single-player delivery from this call alone.
- Full audit: [TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](../%D0%9A%D1%83%D0%B7%D0%BD%D0%B8%D1%86%D0%B0/TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md).


## COLD-START ADDENDUM — 2026-12-16 (Treluz OnTake / Gain-Lose script audit)

- Client-only audit of `Player.A1(I)`, `ScriptedAction.a()`, `CharacterSheet.b(I)` and `CharacterSheet.b0(I)`; no co-op/server implementation inspected.
- `Player.A1(I)` resolves the acquired item through `Rules.f()`, evaluates `OnTakeconditions` and executes `OnTake`. Thus OnTake sees the virtual Treluz Item when acquisition passes an encoded ID.
- `GainItem` and `GainItems` use the safe grant helper `CharacterSheet.b(I)`; the multi form is `itemId,count` and repeats the helper.
- `LoseItem` and `LoseItems` use exact-ID `CharacterSheet.b0(I)`; multi form is `itemId,count`. No base-ID fallback, `TreluzUpgrade.base()` or `same()` is used. A base-ID removal does not match an encoded upgraded item.
- `OnUse` is populated by Rules parsing, including an auto-generated `LoseItem` action for some item types. No direct client `OnUse.a()` callsite was found in the inspected Smali; actual execution path remains unconfirmed.
- Forge implication: removals must target InstanceId/ItemRecord; grant must use an owner-aware API with a delivery result. Never redirect base-ID script actions to an arbitrary upgraded instance.
- No Forge code or patch changed. No APK build/runtime test. Co-op server and network paths remain out of scope.
- Full audit: [TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](../%D0%9A%D1%83%D0%B7%D0%BD%D0%B8%D1%86%D0%B0/TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md).
