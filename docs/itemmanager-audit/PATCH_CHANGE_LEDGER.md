# ItemManager patch registry and change ledger

**Audit date:** 2026-11-21  
**Current supplied Smali:** `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9` (5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed). The HeroEquipmentItemBridge VerifyError patch is integrated byte-for-byte. The same archive also changes four additional ItemManager classes and adds ItemManagerPhysicalResolver.

This registry separates patch-artifact presence, code integration in source archives, user-reported installation, and runtime confirmation. These are not interchangeable.

**Latest source verification:** `Helpers/Serializer.smali` in this archive has SHA-256 `c01dabb31e059a5f4003ebe2854c8703d51afc8c7c91a062860d5559aaea36bb`, an exact match for the one-file payload recorded for `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip`. The post-restore calls to `HeroItemManagerBridge.syncCurrentHero()` and `GroundLootBridge.bindLevel()` are present. This establishes source integration, not APK build or runtime status.

## Status vocabulary

- **USER-CONFIRMED APPLIED** — the project owner explicitly stated the patch was applied.
- **INTEGRATED / EXACT MATCH** — every file in the patch ZIP is byte-for-byte identical to the corresponding file in the named Smali archive.
- **INTEGRATED / LATER EDITS** — the patch's implementation is present, but the full patched file has subsequent modifications; exact patch-file equality is false.
- **CURRENT SOURCE MATCH** — all patch files match the current Smali archive byte-for-byte. This proves code presence in the archive, not that a specific APK was built or tested.
- **CANDIDATE / NOT IN CURRENT SOURCE** — patch insertion/replacement is absent from the current archive.
- **RUNTIME-CONFIRMED** — a concrete scenario was tested in game and the evidence is attributed to the project owner/log.
- **STATIC ONLY** — code inspection supports the mechanism; no current-build runtime proof is recorded.

## Patch registry

| Patch artifact | SHA-256 | Files | Current source relation | Disposition |
|---|---|---:|---|---|
| `ItemManager_IntegrationGaps_patch_v3.zip` | `398cd991688ebb5ed82d752e89fc39802a65b4f729e3273f27896432b7c6838f` | 9 | 4/9 files still exact matches in current; 5 files have later differences | User-confirmed applied before the supplied backup. Do not reapply. See chronology below. |
| `GrimoireCompanionGearV5_VerifyError_fix_v1.zip` | `610cabd4b30e77da5b582f35d61fd1b797f69688ebf84365267e07c4e0dd0f45` | 1 | Exact file match in 2026-11-17 04:44 archive; current file contains this fix plus later edits | Integrated in source history; companion UI later runtime-confirmed as a broader feature. |
| `GainItem_CompanionGrimoire_patch_v1.zip` | `4c59a52808b281a7921a66c84b9516eafc39ebb01125bc3fe30e023042f2450e` | 2 | Both files exactly match 2026-11-17 11:11 and current archives | Integrated/current. Successful GainItem grants have runtime confirmation: four successful grants produced four distinct InstanceIds (Log 7). |
| `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip` | `9f7e52bfaa65f8e2fa796655aa920f0b0cd63a2609f3e47ada925f5482423c55` | 2 | Both files exactly match current archive | Integrated/current source. Earlier roadmap statement “prepared, not installed” is a stale snapshot; current Smali contains both exact patch files. Runtime acceptance of the eligibility rule itself is not established by this match. |
| `F019_Hero_PostRestore_Sync_patch_v1.zip` | `bf53a1400943759e98bce10ee48573b8868c1491bf13bc8ed3ac44d6809023d2` | 1 | Its post-restore sync insertion is absent from every supplied Smali snapshot, including current | Candidate only; not integrated/current. |
| `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip` | `1410d9b6f12dced2bc90ffc52d18ab31f1905a3d4354995f45070e0f16b008ac` | 1 | Exact `Helpers/Serializer.smali` match in the 2026-11-19 uploaded archive | INTEGRATED / EXACT MATCH in current source. Post-restore Hero sync and Ground Loot bind calls are present. APK build/runtime on this archive are not established. F-005 remains separate. See `updates/ItemManager_PostRestoreSync_F012_F017_patch_v1.md`. |
| `ItemManager_LoadLifecycle_F005_F012_F019_patch_v1.zip` | `cac97414597315531924bdb6a1609fc75494ec5cead91c2179b4c44388ddc1db` | 2 | The complete two-file candidate is not established as integrated. Current `Serializer.smali` contains the separately tracked F-012/F-017 post-restore payload, but this does not prove equality with the combined candidate; its `ItemManagerPersistence.smali` changes remain unverified/absent. | Candidate only as a complete patch; do not apply as-is. Its Green Card registration intent predates the equipment-only eligibility decision and conflicts with the later classification of Green Card (2621) as GENERAL/no InstanceId. F-005 still needs a separately scoped correction. |
| `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip` | `15a6e7d923ba593f26e3a9479fc87bdd3ae2f5973e088650221ff35c8dac84e9` | 7 | All 7 files exactly match current archive | Integrated/current and user runtime-confirmed: Cognac appeared in previously empty bags after save reload and tested operations worked (Log 10). |
| `ItemManager_F016_Consistency_Diagnostics_patch_v1_1.zip` | `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33` | 1 | Candidate replacement of `ItemManagerPhysicalAudit.smali`; current source has the audit disabled by default and lacks the InstanceId status check | Static-validated against current `c17d285...` base; not integrated, assembled, installed or runtime-tested. v1 is withdrawn due to an inverted InstanceId branch. Use v1.1 only. See patch notes and F-016 audit. |

Patch ZIP integrity: the seven artifacts checked in the earlier audit passed Python `testzip()`; their recorded file counts and SHA-256 values are retained above. The newly revalidated 2026-11-19 source match for the post-restore patch is based on the extracted Smali file hash, not on a fresh re-check of that patch ZIP binary. This does not establish APK build status.

## Earlier ItemManager patch history (pre-November 16)

The repository already contains documentation for earlier patches whose original ZIP binaries are not among the currently mounted attachments. They remain part of the audit trail, but their old source baselines must not be silently treated as the 2026-11-17 baseline.

| Patch | Recorded SHA-256 | Recorded status/evidence | Current interpretation |
|---|---|---|---|
| `ItemManager_NoStackable_InstanceId_guard_patch_v1.zip` | `54dffd997a005a250aebbe7e97268e49af479a543c073ec2372ff0aefd78f08e` | User-installed; runtime-confirmed for the 2026-11-09 test session. The test recorded zero CREATE events for stackable items and persistence of existing IDs. | Historical behavior is superseded by the current equipment-only eligibility predicate. The invariant “stackables get no InstanceId” remains, but current code must be judged by the new central predicate. Binary is not currently available here for byte-level comparison. |
| `ItemManager_Companion_Sale_SlotMove_patch_v2.zip` | `b8cdf323727cb75927098dbc20885fbc1bfbc5378262ec6591284fc1018c89b7` | User-installed; partial runtime confirmation on its 2026-11-09 base. Two Companion → Hero transfers preserved IDs; several other routes were explicitly unconfirmed or failed. | Historical partial evidence only. Do not infer full transfer-path correctness. Binary is not currently available here for byte-level comparison. |
| `HeroToCompanion_IdentityTransfer_patch_v1.zip` | `b46111d24758198b7b7db157a21e563a56bde66916e9c05263af8c8e28a89c9c` | Explicitly experimental / not confirmed. | Superseded by v2 in its own patch notes; not a validated fix. Binary not currently available here. |
| `HeroToCompanion_IdentityTransfer_patch_v2.zip` | `cca0d843d216c111ee93b71fa3b2a68be5da14a7bf5209851c7742a144ae06bb` | Static correction prepared; build/runtime test pending in its notes. | Do not mark fixed based only on this candidate. Binary not currently available here. |
| `TakeAll_GroundLoot_LazyIdentity_patch_v1.zip` | Not recorded in the current repository documents | Mentioned as a Library artifact in the 2026-11-13 audit journal, but its payload was not available in the current attachments for inspection. | Unverified artifact; cannot establish integration or current compatibility from the available evidence. |

The earlier notes also identify known partial failures: Ground Loot TAKE ALL bypassed the single-item pickup bridge in the observed session, and Hero → Companion STORE_TO_CONTAINER had a case where the physical item moved without its identity. These are historical test results, not proof of current behavior; compare them with the later source snapshots and runtime evidence.

## Source archive timeline

| Source archive | SHA-256 | Bytes | ZIP entries | Smali files |
|---|---|---:|---:|---:|
| `smali_бекап(1).zip` — backup after IntegrationGaps v3, per user correction | `94323c9f63aac327e83f10aa071e6314197ad8f509033914ad0036e3c46d44a7` | 5,618,282 | 4,934 | 4,717 |
| `smali(20261116-183816).zip` | `93300f1b9c051308c2d9190031a75364072ecb008f6f625371a4dd3d6c5c84b2` | 5,625,514 | 4,936 | 4,719 |
| `smali(20261117-044445).zip` | `ba88953d179f5b6e37980cc89bf252a437253ece5ea6bebbd8d470c8dcdbb3de` | 5,625,519 | 4,936 | 4,719 |
| `smali(20261117-111132).zip` | `1e169b205b5ed333bad9f783786895c4b30078685efb394f76898f40007042f5` | 5,626,163 | 4,936 | 4,719 |
| `smali.zip` — previous current (2026-11-17) | `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9` | 5,626,181 | 4,936 | 4,719 |
| `smali.zip` — latest uploaded (2026-11-19) | `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d` | 5,629,305 | 4,936 | 4,719 |

All five ZIP archives passed integrity checks. These are actual supplied archives, distinct from the additional roadmap baseline SHA `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`, whose corresponding 5,626,074-byte archive was referenced in the roadmap/ADR but is not among the currently mounted source archives. Do not fabricate a direct diff against that unavailable archive.

## Reconstructed change sequence

### A. Backup → 2026-11-16 18:38

Changed/added files in this transition (all 20 changed files plus 2 new classes):

- `e/a/d/e/h$l.smali`, `e/a/d/e/h$m.smali`, `e/a/d/e/h.smali`
- `GameLogic/ScriptedAction.smali`, `GameWorld/GameData.smali`, `Rules/Reward.smali`
- `UI/Windows/GrimoireCompanionGearV5.smali`
- `mod/CompanionBagTransferBridge.smali`, `ContainerIdentitySeed.smali`, `ContainerItemIdentityTransfer.smali`, `ContainerToHeroTransferBridge.smali`, `DropIdentityDiagnostic.smali`, `GroundLootPickupBridge.smali`, `HeroEquipmentItemBridge.smali`, `HeroToCompanionTransferBridge.smali`, `ItemManagerPersistence.smali`, `ItemManagerPhysicalAudit.smali`, `ItemStatusManager.smali`, `RewardItemIdentityBridge.smali`, `ShopSaleItemRecordBridge.smali`
- Added: `mod/ContainerSeedRegistry.smali`, `mod/ItemManagerTraceDiagnostic.smali`


Python comparison: 2 Smali files added, 20 existing files changed.

Added:
- `ContainerSeedRegistry.smali`
- `ItemManagerTraceDiagnostic.smali`

Important semantic change:
- `ContainerIdentitySeed.seed(Object,String,String)` became synchronized.
- For WORLD_CONTAINER and MAP_CONTAINER, the method checks `ContainerSeedRegistry.isSeeded(Items)` and returns early when the same Items object has already been seeded.
- After scanning 20 slots it marks the object seeded.
- `ItemManagerPersistence.restore()` clears the seed cache at restore start.

The same source transition also added diagnostic instrumentation to record swap/move/transfer, ground-loot pickup, container STORE, and physical-audit paths. Other changes in this transition include GameData, ScriptedAction, Reward, Companion Grimoire, multiple transfer bridges, ItemManager persistence and audit classes.

**Finding impact:** this is the first supplied source snapshot containing the one-time container seed cache. The cache was not in the post-v3 backup. It can suppress repeated initial seeding for an unchanged Items object, but it can also miss an item added later to that same object unless some mutation path explicitly invalidates/reseeds it. This is a statically identified lifecycle tradeoff, not by itself proof of the exact runtime regression.

### B. 18:38 → 2026-11-17 04:44

Exactly one existing file changed: `GrimoireCompanionGearV5.smali`. The `unequipSlot(I)V` method's locals/register use was adjusted from v0 to v6 for the diagnostic string/call. The resulting file is byte-for-byte identical to the supplied `GrimoireCompanionGearV5_VerifyError_fix_v1.zip` payload.

### C. 04:44 → 11:11

Four files changed:
- `GameLogic/ScriptedAction.smali`: successful GainItem insertion now captures the first free Hero backpack slot before the vanilla add; after a true result it calls `RewardItemIdentityBridge.onRewardAdded(...)`.
- `UI/Windows/GrimoireCompanionGearV5.smali`: companion inventory selection/highlight tracks the actual selected item and slot; selection is cleared after removal and follows slot swaps. The earlier register correction is retained.
- `mod/ItemStatusManager.smali`: introduces `isEquipmentItem(I)Z` using existing `Rules.c(I)` and `Item.k()Z`; `shouldSkipInstanceId(I)` now bases eligibility on equipment category plus stackability, not only known-item and explicit item-ID exclusions.
- `mod/ItemManagerPhysicalAudit.smali`: distinguishes `NON_EQUIPMENT_NO_RECORD` from missing/stale identity records.

The 2-file GainItem/Companion patch exactly matches the 11:11 and current archives. The 2-file equipment-eligibility patch also exactly matches the current archive.

### D. 11:11 → current 17 November archive

Exactly seven files changed, and all seven are byte-for-byte identical to the seven files in `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip`:
- `GrimoireGearV5.smali`
- `DropIdentityDiagnostic.smali`
- `GroundLootIdentitySeed.smali`
- `GroundLootBridge.smali`
- `GroundLootPickupBridge.smali`
- `TakeAllIdentityTransfer.smali`
- `ContainerItemIdentityTransfer.smali`

The change replaces stackability-based gates with the centralized `shouldSkipInstanceId(I)Z` gate where the code is deciding whether identity transfer/registration is required. Physical stack/merge behavior remains a separate decision. This is consistent with the Cognac fix: a non-stackable potion is not automatically an equipment identity candidate.

## IntegrationGaps v3 chronology and caveat

The project owner explicitly corrected the chronology: IntegrationGaps v3 had already been applied before `smali_бекап(1).zip` was made. Do not reapply it.

Of its 9 payload files, 5 are exact byte-for-byte matches in that backup: Player, ContainerOwnerBindingBridge, NPCBagLootable, ContainerIdentitySeed, and Items. Four differ: GameData, ItemStatusManager, ItemManagerPersistence and ItemManagerPhysicalAudit. The chronology note explains the GameData variant and calls for independent review of the other three. In current Smali, only Player, ContainerOwnerBindingBridge, NPCBagLootable and Items remain exact v3 payload matches; ContainerIdentitySeed has the later one-time cache and the other files have subsequent edits.

This evidence supports the owner's statement that v3 was part of the backup state, but does not justify saying all nine payload files were copied byte-for-byte without subsequent edits or variant integration.

## Finding disposition cross-reference

| Finding / topic | What the change history establishes | Current disposition |
|---|---|---|
| F-019 — GainItem | Post-add bridge is present in current source; Log 7 records four successful eligible grants with four distinct InstanceIds | Successful ScriptedAction GainItem subpath runtime-confirmed. Do not generalize to every CharacterSheet grant or Patching grant. |
| F-019 — Patching / Green Card 2621 | Later eligibility decision classifies GENERAL as outside InstanceId scope | Green Card InstanceId subcase is removed from scope; this does not prove every other Patching grant is covered. |
| F-005 / F-012 — restore lifecycle | F-012 post-restore Hero sync and Ground Loot bind are integrated. For F-005, the user performed the multi-save/legacy-save test across three saves in the 2026-11-17 conversation. That test confirmed normal ID issuance, but the exact numeric comparison of the same eligible itemId in the same slot across save A→legacy save B was not recorded. Current source still has `RESTORE_NULL`/`RESTORE_UNKNOWN_VERSION` early returns without clearing `ItemStatusManager.owners`. | F-012 is integrated and runtime-confirmed for the tested path. F-005 has runtime-confirmed record retention, while physical-instance misassignment remains conditional. The prior three-save test is complete; do not request a repeat. A narrow cleanup patch candidate is documented separately and requires a new build/runtime acceptance test. |
| F-017 — Ground Loot restore order | The latest uploaded `Helpers/Serializer.smali` exactly matches the F-012/F-017 candidate payload and calls `GroundLootBridge.bindLevel()` after persistence restore. Log 4 confirms existing Ground Loot records survive the tested restore; seeding of an eligible record deliberately omitted from a valid snapshot remains untested. | Post-restore bind/seed hook is INTEGRATED in current source; missing-record fallback remains UNRESOLVED for runtime acceptance. |
| F-025 — repeated container seed | User explicitly cancelled this audit item; the historical mechanism and cache are retained for context only | CANCELLED BY USER. Do not schedule further F-025 analysis, tests or patches unless explicitly reopened. |
| F-022 — duplicate alchemy_chest | Exact supplied quests/world/TMX/conversation data scans found no caller for `alchemy_chest`; generic ScriptedAction route exists but no supplied data invokes it | CONDITIONAL / DEPRIORITIZED. Do not patch or test without a concrete exact-version caller or runtime log. |
| F-024 — STORE rollback | `finish_fail` removes the physical destination item but does not clear the destination ItemRecord; no natural reachable trigger has been established and container seeding precedes transfer begin | CONDITIONAL / DEPRIORITIZED. Do not inject failures or patch cleanup absent a natural orphan destination record or reachable failure path. |
| F-023 — MapContainer owner key | Checked `tmx(4).zip` contains 173 maps and 651 containers across 113 maps; exact and integer-normalized coordinate duplicate checks found zero duplicates | CLOSED for that checked TMX archive only. Reopen only if a different map-resource build is introduced. |
| F-026 — Companion bulk TAKE | There is no TAKE ALL button in Companion Grimoire; the adapter branch is dormant. The eligibility change does not make that UI route reachable. | CLOSED — false positive / UI unreachable. Do not schedule nonexistent UI tests. |
| InstanceId scope / F-021 | Equipment-only predicate is present in current source | Static implementation present; runtime acceptance matrix still needed. |
| Deepfrost Cognac Ground Loot | Seven-file eligibility correction exactly matches current source | User runtime-confirmed resolved (Log 10). |

## Important limits

- Exact source-file equality proves code presence in a supplied Smali archive, not which APK was installed at a given time.
- A patch ZIP hash proves the identity of the artifact, not its installation.
- Runtime evidence applies only to the tested build and scenarios recorded in the project logs.
- The 2026-11-21 uploaded Smali is the latest inspected source in this checkpoint, not a claim of APK assembly or runtime testing by the assistant.
- The one-time cache is a concrete candidate in the regression chronology, not a confirmed sole root cause. Reproduce the late-add-after-seed scenario before changing it.


## Independent restart validation — logs 16/17 (2026-11-21)

- The logs cover a full save, full game stop and fresh-process load on a separate character context (Companion Amarisa).
- The persistence pipeline reports `LOAD_SUCCESS` and `SAVE_WRITTEN` in both logs; no fatal/error markers were found.
- Log 16 exposed two Companion stale-record mismatches when adding items to bag slots 1 and 2; those stale records were cleared/replaced by the corresponding slot mutations.
- Log 17 has no `SLOT_ITEM_MISMATCH` marker, but the final physical audit still shows empty bag slots 2, 4, 14, 16, 18 and 19 retaining ItemRecords. Those records are captured again for save. This is a stale empty-slot cleanup gap, not evidence of a persistence serialization failure.
- No patch was created from this test. The exact audit and line references are in [ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md](../audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md).

Historical note: the 2026-11-19 Serializer hash verification above applies to that earlier archive only; it was not re-run as part of this 2026-11-21 checkpoint.


Source follow-up (2026-11-21): `auditBag()` is diagnostic-only and skips zero physical itemIds; persistence capture/restore are registry-driven. Do not clear records globally in `Items.j(I)`, because some callers transfer InstanceIds rather than delete them. A dedicated owner-aware reconciliation pass remains a research item, not an approved patch. See [restart audit](../audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md).

## 2026-11-21 — HeroEquipmentItemBridge physical consistency / VerifyError fix

- Latest supplied source for this work: `smali.zip`, SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f` (5,642,710 bytes; 4,942 entries; 4,725 Smali files; ZIP CRC passed).
- Patch: `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`, SHA-256 `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`.
- One-file payload: `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali`, SHA-256 `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`.
- At the time this entry was first written, the 15:58 source archive contained the pre-patch file (SHA-256 `aeec913b23e9eee4703572837390db9c7964005bed10d9cff3451bee9b386677`). This historical status was superseded by the 20:35 archive verification below, which confirms an exact payload match.
- Crash report: `crash_1795279200634.txt`, SHA-256 `fdf58c903f2e9fe81030a33f866e557af2b0a8d1cd6509c0e0c4f2f3c047d34a`. Root cause: verifier saw register `v1` as Integer where Object was expected at offset `0x52` in `onEquip`.
- New runtime log: `item_manager_debug_4.txt`, 726,831 bytes, SHA-256 `29d74091054e7699ba46c844c455dce390df3e98021f66ec45d43e0892557934`. This is a new 2026-11-21 upload and is not the historical 2026-11-17 F-012/F-017 Log 4.
- The log records 25 completed ItemManager operations, no verifier/exception/crash markers in that custom log, preserved InstanceIds on the tested Hero→Hirge transfers, and successful physical-item/record recovery in operation 25. User reports successful build/install and in-game tests.
- Inactive Grissenda/Amarisa records without physical owner slots are skipped during capture. Their legitimacy remains unresolved; no cleanup patch is authorized by this evidence.
- Detailed runtime record: [physical consistency audit](../audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md). Patch notes: [ItemManager Physical Consistency Fix v1](../../patches/ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.md).


## 2026-11-21 20:35 — post-patch source integration check

- Current archive: `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`, 5,645,526 bytes, 4,943 entries, 4,726 Smali files; ZIP CRC passed.
- Previous archive: `smali.zip`, SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`, 5,642,710 bytes, 4,942 entries, 4,725 Smali files.
- Archive delta: one added file and five modified files; no files removed.
- `HeroEquipmentItemBridge.smali` SHA-256 `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f` exactly matches the one-file payload in `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip` (ZIP SHA-256 `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`). Patch integration is now **CURRENT SOURCE MATCH**; do not reapply it.
- Other modified files: `ItemManagerPersistence.smali` SHA-256 `849471d0aba10c12b9a48c4394022d7676c5eeb06a2cdb5d94312525f2aa119d`; `ItemManagerTraceDiagnostic.smali` SHA-256 `4af9248578f7d0e02c0d0375c5f942b8eaf66456701ad26ede6adb0538f800a4`; `ItemOwnerRegistry.smali` SHA-256 `852df78d7bd1669981d3c0c016f3a6b7e6eae096d39a5da39e68c286de96e31c`; `ItemStatusManager.smali` SHA-256 `8f2514b58f5836e9ce48448c0d98d01e9e4f995882898a5462ce7ec9996e339e`.
- Added `ItemManagerPhysicalResolver.smali`, SHA-256 `e91049b6a66e296c5d4caa4814546c0bd33b9558493a24984a6ba0e1a7291142`.
- The new persistence capture path checks the physical itemId for a stable owner/slot before serializing a record, unless an ItemManager operation is active. This may correctly omit stale empty/mismatched slot records, but could also omit legitimate inactive-companion inventory if no physical object is bound. Keep this as an unresolved safety question pending a save/full-stop/reload/activate test with known items on inactive companions.
- This check proves exact source integration and archive integrity, not APK build or runtime testing of the 20:35 archive.


## 2026-11-21 — owner confirmation: cumulative ItemManager patch stack accepted

The project owner clarified that the patches represented by the current archive's delta are contained in this and preceding project conversations, and that their changes and effects were already checked in those conversations. The earlier provisional wording that the non-`HeroEquipmentItemBridge` delta required a separate review is superseded.

Current source `smali.zip`:
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`
- Size: 5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed.
- `HeroEquipmentItemBridge.smali` is an exact byte-for-byte match for `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`.
- The other changed paths are the cumulative result of prior ItemManager patches: `ItemManagerPersistence.smali`, `ItemManagerTraceDiagnostic.smali`, `ItemOwnerRegistry.smali`, `ItemStatusManager.smali`, and added `ItemManagerPhysicalResolver.smali`.

Disposition:
- Treat the current six-path source delta as previously reviewed and tested by the project owner in the referenced project conversations.
- Do not repeat the acceptance tests or classify these files as unexplained changes without new contradictory evidence.
- Do not reapply historical patch ZIPs whose payloads are already integrated.
- Keep the old archive hashes as historical baselines; the current archive supersedes them for new work.
- This is not a claim that the maintainer independently assembled an APK from the current archive.


## 2026-11-21 — owner confirmation: cumulative ItemManager patch stack accepted

The project owner clarified that the patches represented by the current archive's delta are contained in this and preceding project conversations, and that their changes and effects were already checked in those conversations. The earlier provisional wording that the non-`HeroEquipmentItemBridge` delta required a separate review is superseded.

Current source `smali.zip`:
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`
- Size: 5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed.
- `HeroEquipmentItemBridge.smali` is an exact byte-for-byte match for `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`.
- The other changed paths are the cumulative result of prior ItemManager patches: `ItemManagerPersistence.smali`, `ItemManagerTraceDiagnostic.smali`, `ItemOwnerRegistry.smali`, `ItemStatusManager.smali`, and added `ItemManagerPhysicalResolver.smali`.

Disposition:
- Treat the current six-path source delta as previously reviewed and tested by the project owner in the referenced project conversations.
- Do not repeat the acceptance tests or classify these files as unexplained changes without new contradictory evidence.
- Do not reapply historical patch ZIPs whose payloads are already integrated.
- Keep the old archive hashes as historical baselines; the current archive supersedes them for new work.
- This is not a claim that the maintainer independently assembled an APK from the current archive.


## 2026-11-21 — local patch-artifact reconciliation against current source

The patch ZIPs present in the working audit folder were opened with Python, ZIP CRC-checked, and each Smali payload compared byte-for-byte with the current `smali.zip` (`c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`). Results:

| Artifact | ZIP SHA-256 | Payload match | Current disposition |
|---|---|---:|---|
| `ItemManager_Diagnostics_Audit_patch_v1.zip` | `40b5c646be05ee662fe189228b3427d09ac8988f7419333e9f1e6fa7efde6517` | 0/1 | Superseded by diagnostics v2 |
| `ItemManager_Diagnostics_Audit_patch_v2.zip` | `2bf3fae42bb9fa79bbdd30416859770e166b9430dd9afb7f193e33660ab34b46` | 3/3 | Fully integrated: `ItemManagerPhysicalAudit`, `CompanionQuickbarHooks`, `CompanionQuickbarDebugLog` |
| `ItemManager_Physical_Consistency_Fix_v1.zip` | `e35dc33481cdab80f2f41c3cd1ab99ccae9096da7c510d120bb8c34d4e6b3363` | 4/6 | Four payloads remain exact; `HeroEquipmentItemBridge` and `ItemStatusManager` were subsequently revised |
| `ItemManager_Physical_Consistency_Fix_v1_register_fix.zip` | `144b2c6c7c46c113dad70e04086318b1597ce899e2a8462690ab92f49e38d0f2` | 1/1 | Integrated exact current `ItemStatusManager` payload |
| `ItemManager_Physical_Consistency_Fix_v1_register_fix2.zip` | `9533023315eda2254c716b87e55681aa6c7f52aa851b0f8445465fae45e529c9` | 0/1 | Superseded by final VerifyError correction |
| `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip` | `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5` | 1/1 | Integrated exact current `HeroEquipmentItemBridge` payload |
| `ItemManager_CrossOwner_Equip_Fix_v1.zip` | `8c67551b3703b3ae225b0c38a059a3bdbeffff05ab77b298221ca11086f418b6` | 0/2 | Historical candidate; do not apply over current source |
| `ItemManager_CrossOwner_Equip_Fix_v2.zip` | `cdbe7d6b24cadf14d0f54661eeee504b60a6655a2a9cbb7b1cb1275806439274` | 0/2 | Historical candidate; do not apply over current source |
| `ItemManager_Log4_Baseline_Record_2026-11-21.zip` | `016ef4b30b91b95cba5ad51a98b64d43948dbf47da3cdb267c5d727625222a20` | 0 Smali files | Documentation-only record, not a code patch |

The two nonmatching payloads in the six-file Physical Consistency v1 ZIP are not missing features: the current `ItemStatusManager` matches the later `register_fix` artifact, and current `HeroEquipmentItemBridge` matches the final `verify_crash_fix` artifact. The four other v1 payloads (`ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemManagerPhysicalResolver`) remain exact matches.

The CrossOwner v1/v2 ZIPs are historical intermediate candidates. Their payloads are not byte-identical to current source and must not be reapplied. The current accepted cross-owner behavior is carried by the later `HeroEquipmentItemBridge` implementation, whose final payload is exact-matched above. The project owner confirms that the patch sequence and its behavior were tested in the preceding project conversations.


## Finding-status correction — align compact ledger with the current crosswalk (2026-11-21)

The compact rows above now follow `FINDING_STATUS_CROSSWALK.md` rather than the older provisional wording. Key dispositions: F-023 is closed for the checked `tmx(4).zip`; F-022 and F-024 are conditional/deprioritized; F-025 is cancelled by the user; F-026 is closed as a Companion TAKE ALL reachability false positive. F-005 remains a conditional static risk, but the user's three-save test from 2026-11-17 is acknowledged as completed. That test verified ID issuance but did not preserve the exact numeric A/B comparison needed to prove reuse of an old InstanceId for the same itemId and slot. Do not ask for the entire test to be repeated.


## F-005 patch candidate prepared — 2026-11-21

`ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip` changes only `ItemManagerPersistence.smali`. It adds pre-restore snapshots and clears `ItemStatusManager.owners` in `RESTORE_NULL` and `RESTORE_UNKNOWN_VERSION`. It intentionally preserves `ItemOwnerRegistry`, physical bindings and `nextInstanceId`. ZIP SHA-256: `5302159f96edcd1b785e3a0aa1a7be4ea2d152b8a4660762a4e7656b745660e6`. Payload SHA-256: `59400ea63bb8995f6b987b9e5aabeb94a283fc8784845f018a43a0ed650e6b35`. Static checks passed; not yet integrated, assembled or runtime-tested. See [audit](../audits/ITEMMANAGER_RESTORE_NULL_UNKNOWN_2026-11-21.md) and [patch notes](../../patches/ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.md).


## F-016 read-only diagnostics patch v1.1 — 2026-11-21

- Patch ZIP: `ItemManager_F016_Consistency_Diagnostics_patch_v1_1.zip`
- ZIP SHA-256: `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`
- One replacement: `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali`
- Payload SHA-256: `3d93bf3f99f9fbc763774059cabcba09c0f7c0dbe4e17995255f3226c12a194f`
- Preparation base: current `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- Current source already contains read-only bag/equipment audit methods and their Hero/Companion callsites, but `enabled=false`. v1.1 enables the scan and classifies matching records with zero/negative InstanceIds as `INVALID_INSTANCE_ID`.
- Static Python checks verified referenced methods/fields, existing callsites, method-scoped branch labels, local-register bounds, the positive/non-positive InstanceId branch and ZIP CRC.
- No Apktool assembly or APK build was performed. Not integrated or runtime-tested.
- The originally uploaded v1 ZIP SHA-256 `0d6a5b99c5d70deffff9af1daf19f02d78de51363a28b31fb690cc6b537207ec` is withdrawn because its InstanceId branch was inverted. Do not install v1; use v1.1 only.
- F-016 remains OPEN. v1.1 does not clear records, enumerate every record independently of physical objects, or automatically count cross-container duplicate IDs. Full log reconciliation remains necessary.
- [Patch notes](../../patches/ItemManager_F016_Consistency_Diagnostics_patch_v1_1.md) · [F-016 audit and test plan](../audits/ITEMMANAGER_F016_DIAGNOSTICS_PATCH_V1_1_2026-11-21.md).


## 2026-11-22 — Log 21 acceptance and diagnostic policy

- Logs 19/20: all 60 ItemRecords match exactly between save capture and restore snapshot.
- Log 21: after load, Hero and all four companions were checked. All 60 restored InstanceIds were positive and unique; physical bag/equipment observations matched; no invalid IDs, empty-slot orphan records, itemId mismatches or missing eligible records were reported.
- F-016 is CLOSED for the accepted state. Do not treat the F-016 diagnostic overlay as a permanent feature or reapply it as a new patch.
- Normal logging should be concise. Per-slot scans, repeated match traces and full snapshots are temporary opt-in diagnostics. Preserve transaction and persistence safeguards.
- Compact evidence: [Log 21 final physical consistency](../audits/ITEMMANAGER_LOG21_FINAL_PHYSICAL_CONSISTENCY_2026-11-22.md).


## 2026-11-22 — lightweight logging patch v1

- Patch: `ItemManager_Logging_Lightweight_patch_v1.zip`
- ZIP SHA-256: `28170d2f033d45bddedbe27a28abab047219b6a4c03e9076597e3afb926cf78e`
- Replacements: `ItemStatusDebugLog.smali`, `ItemManagerTraceDiagnostic.smali` only.
- Based on supplied `smali.zip` SHA-256 `d36ea6a35033669396bff99f53dec82f48ff2c3edb93b916d34b6601c145abf9`.
- Default file logging is disabled; log entry points skip string formatting. Trace operation ID/depth bookkeeping and `isOperationActive()` are preserved for persistence behavior.
- `ItemManagerPhysicalAudit.enabled` was already false and remains unchanged.
- Static Python checks and ZIP CRC passed. No Apktool assembly, APK build or runtime test. Do not mark integrated until the user builds and tests it.
- [Patch notes](../../patches/ItemManager_Logging_Lightweight_patch_v1.md).
