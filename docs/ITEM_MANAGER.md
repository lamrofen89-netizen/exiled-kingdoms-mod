# ItemManager architecture, invariants and current audit status

**Last consolidated:** 2026-11-22  
**Latest inspected source baseline:** `smali.zip`, SHA-256 `123481802b6785bb90f4f85cb3bfb62dcb730df90e03dea8920a9db77ea0fa50` (5,669,427 bytes; 4,963 ZIP entries; 4,746 Smali files; ZIP CRC passed). This is the current user-supplied archive inspected for the Forge display audit; earlier baseline entries below remain historical. The HeroEquipmentItemBridge VerifyError patch is byte-integrated. Five additional ItemManager classes changed and one resolver class was added; see the source baseline matrix.  
**Latest runtime audit:** [Physical consistency and VerifyError correction](audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md)  
**Independent persistence audit:** [Restart validation, logs 16/17](audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md)

## Full audit archive

The [patch registry and Smali change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md) maps available patch ZIPs to exact source-file hashes and tracks their integration status. The [finding status crosswalk](itemmanager-audit/FINDING_STATUS_CROSSWALK.md) shows which historical findings remain proven, were corrected, or still need revalidation. It supersedes earlier snapshot-only statements when the current Smali proves a later integration, while preserving historical documents.\n\nThe complete source-document archive, including the historical CORE/appendices, numbered continuations v1.17 and v1.30-v1.47, dated 2026-11-17 updates, ADRs and roadmap snapshots, is indexed in the [ItemManager audit archive](itemmanager-audit/README.md). Read its [source-baseline matrix](itemmanager-audit/BASELINE_MATRIX.md) before using historical findings: the original Library audit set targets the older 2026-11-14/15 Smali SHA, not the current 2026-11-19 archive.\n\n## Purpose

Track individual identity for eligible non-stackable equipment using ItemRecord / InstanceId while items move between supported owners and slots. ItemManager is a universal identity and ownership foundation. Future item upgrading / smithing mechanics belong in separate systems and remain outside this audit.

## Core distinction: physical stacking vs InstanceId eligibility

These are separate rules and must never be conflated:

- Physical stackability controls whether multiple items may merge in one inventory slot.
- InstanceId eligibility controls whether an individual item receives an ItemManager identity record.
- Not every non-stackable item is eligible for an InstanceId. Deepfrost Cognac (itemId 5037) is a confirmed example: it is a non-stackable potion but is not eligible for an equipment InstanceId.
- Use the existing central eligibility method `ItemStatusManager.shouldSkipInstanceId(I)Z` where an InstanceId decision is required. Do not replace physical stackability checks with this method in code paths where the actual question is whether items can physically merge.
- Keep item category, physical stackability, and identity eligibility as independent properties.

## Owner model

Owner tokens observed in the project include:

- `HERO:PLAYER`
- `GROUND_LOOT:<level>:<loot-id>`
- `MAP_CONTAINER:<level>:<x>:<y>`
- `WORLD_CONTAINER:<id>`
- `COMPANION:<npc>` (exact owner ID format must be verified against current Smali)

## Identity and transfer invariants

- One eligible physical equipment item has one InstanceId. That ID follows the item through transfers.
- Items not eligible for individual identity are not assigned InstanceIds, even if they are physically non-stackable.
- Do not regenerate an existing valid InstanceId during owner binding, save/load, reorder or transfer.
- Capture the source record before physical mutation; confirm the exact destination slot after mutation; preserve the existing ID.
- Do not infer a destination slot from an add method's boolean return value.
- For physical stack merges, identify the pre-existing destination stack slot and preserve the vanilla merge behavior.
- `bindItems` performs owner binding/migration, not automatic record creation unless a separately verified implementation says otherwise.
- Keep companion ownership distinct from `HERO:PLAYER`.
- Use exact-slot removal when identity depends on slot position; item-ID-only removal can remove the wrong matching item.

## Latest confirmed issue: Deepfrost Cognac ground loot

- Item: Deepfrost Cognac, itemId 5037.
- Symptom: empty/unusable bag in Ground Loot.
- Root cause: ground-loot merge code used physical non-stackability as a proxy for InstanceId eligibility and attempted an ineligible identity transfer.
- Fix: separate physical merge decisions from InstanceId eligibility using `shouldSkipInstanceId(I)Z`.
- Patch: `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip`.
- Patch SHA-256: `15a6e7d923ba593f26e3a9479fc87bdd3ae2f5973e088650221ff35c8dac84e9`.
- Runtime confirmation: user loaded a save in the previously empty bags; Cognac appeared and all tested operations worked. See the [audit journal](audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md).


## Latest runtime transfer roundtrip: Log 12 + Log 13 (2026-11-17)

- Journal: [Companion ↔ Ground Loot ↔ Hero roundtrip](audits/ITEMMANAGER_LOG12_LOG13_GROUND_LOOT_ROUNDTRIP_2026-11-17.md).
- The same eligible item (`itemId=206`, `InstanceId=22`) was observed in Companion equipment slot 106, Companion backpack slot 0, Ground Loot `G10:116` slot 0, then after a subsequent load in Hero backpack slot 5 and Hero equipment slot 106.
- Both save captures included the expected record; no transfer failure, mismatch, rollback or exception was found in either log.
- This is runtime evidence for the tested route only. The exact source archive/build that produced these logs is not independently identified, and a forced process restart between save and load is not proven.
- The next complementary scenario is Hero → Ground Loot → Companion backpack/equipment → Save/Load.

## Previous source baseline (2026-11-19, historical)

- Archive: `smali.zip` (user-supplied archive, 2026-11-19).
- SHA-256: `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.
- Size: 5,629,305 bytes.
- ZIP entries: 4,936.
- Smali files: 4,719.
- ZIP CRC: passed.
- `Helpers/Serializer.smali` SHA-256: `c01dabb31e059a5f4003ebe2854c8703d51afc8c7c91a062860d5559aaea36bb`; exact match for the recorded F-012/F-017 post-restore patch payload.
- `GroundLootBridge.smali`, `ItemStatusManager.smali` and `GroundLootPickupBridge.smali` must be re-hashed from this baseline before relying on historical per-file hashes; the earlier values below belonged to the 2026-11-17 archive and are not current.

This baseline supersedes the 2026-11-17 archive SHA `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Older audits tied to earlier hashes remain historical and must not be treated as current source truth.

## Remaining audit work

The older 2026-11-13 journal listed Ankh of Life and Black Shard cleanup as open paths. Those findings must be rechecked against this 2026-11-17 source and current runtime evidence before they are treated as active defects. Do not blindly carry them forward.

Continue the broader ItemManager audit across:
- Hero and Companion inventory/equipment ownership.
- Exchange, STORE/TAKE and slot movement.
- Ground Loot drop, pickup and TAKE ALL.
- MapContainer and WorldContainer.
- Persistence, save/load and owner rebind.
- Destructive item consumption/removal and stale-record cleanup.
- Quickbar references and item-instance binding.

Armor-set auditing remains paused until ItemManager is finalized and the equipment-upgrade system is implemented. Do not spend current audit time on armor sets.

## Workflow and release rules

- Before every Smali change, inspect the exact current archive and verify every method/field signature and register constraint.
- Use Python for Smali archive analysis, edits, patch construction and validation.
- Prefer new helper classes and minimal hooks; avoid broad edits to original classes.
- Patch ZIPs contain only new/modified files.
- Keep static inspection, APK build, installation, launch and scenario-specific runtime confirmation separate.
- Never claim an APK was built or tested unless it actually was.
- Keep raw debug logs out of GitHub; publish summarized evidence and SHA-256 hashes.


## Independent full-stop restart validation — logs 16/17 (2026-11-21)

The save/restart/load lifecycle succeeds in an independent character context. The remaining issue is stale ItemRecords in physically empty Companion bag slots: log 17's final physical audit shows empty slots 2, 4, 14, 16, 18 and 19 retaining records, and the same records are included in persistence capture. See the [detailed audit](audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md). Do not treat the absence of `SLOT_ITEM_MISMATCH` markers as proof that the registry is clean.


Source inspection on 2026-11-21 confirmed that `ItemManagerPhysicalAudit.auditBag()` intentionally skips empty physical slots, while persistence capture/restore serialize registry records without physical-slot reconciliation. `Items.j(I)` is a generic physical mutation and cannot be patched with an unconditional `clearSlot`, because transfer callers may move the record with `swapSlots()`. See the detailed source-level diagnosis in [the log16/17 audit](audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md).

## Physical consistency patch — user-confirmed (2026-11-21)

The one-file `HeroEquipmentItemBridge.smali` VerifyError correction is recorded in [the 2026-11-21 runtime audit](audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md) and [patch notes](../patches/ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.md). The user reports successful build/install and scenario testing. The later supplied `smali.zip` contains the exact payload byte-for-byte, so source integration is confirmed.

The latest log confirms 25 completed operations and the physical identity recovery case. Inactive Grissenda/Amarisa records skipped by persistence capture remain unresolved; do not add blanket cleanup. This is separate from the older Log 16/17 empty Companion-slot issue.


## Current persistence capture change — previously validated cumulative patch

The 2026-11-21 current source includes `ItemManagerPhysicalResolver` and the corresponding `ItemManagerPersistence.capture()` physical-slot validation. The project owner confirms that these changes and their behavior were checked in the preceding project conversations. This is accepted current-source behavior, not an unreviewed candidate. Do not repeat the same acceptance test unless a new regression, contradictory log or changed source baseline appears.

Historical diagnostics about inactive Grissenda/Amarisa records remain part of the audit trail. They must not be converted into a new patch request or blanket-cleanup instruction without evidence from the already performed tests or a newly reproduced defect.


## Owner confirmation — current ItemManager patch stack (2026-11-21)

The project owner confirms that all patches represented in the current archive, including the changes to `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager`, `HeroEquipmentItemBridge` and the added `ItemManagerPhysicalResolver`, were validated in the current and preceding project conversations. The current source is the cumulative accepted state. No patch should be reapplied and no already-confirmed scenario should be retested merely to reconstruct its history.


## Owner confirmation — current ItemManager patch stack (2026-11-21)

The project owner confirms that all patches represented in the current archive, including the changes to `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager`, `HeroEquipmentItemBridge` and the added `ItemManagerPhysicalResolver`, were validated in the current and preceding project conversations. The current source is the cumulative accepted state. No patch should be reapplied and no already-confirmed scenario should be retested merely to reconstruct its history.


## Final physical consistency acceptance — Log 21 (2026-11-22)

The post-Log-20 load and physical scan covered the Hero and all four companions. The restored snapshot contained 60 records across five owners; all InstanceIds were positive and unique. Physical bag/equipment observations matched their records, with no invalid IDs, orphan empty-slot records, itemId mismatches or missing eligible identity records. Logs 19/20 had already established exact save-capture/restore equality for the same 60-record set.

**Disposition: F-016 CLOSED for the accepted state.** No broad ItemManager diagnostics or new patch is needed without a newly reproduced defect. See [the compact Log 21 acceptance record](audits/ITEMMANAGER_LOG21_FINAL_PHYSICAL_CONSISTENCY_2026-11-22.md).

Routine logging policy: lifecycle outcomes, meaningful transfers/equips and actionable errors only. Per-slot scans and repeated match traces are opt-in diagnostics; preserve all identity and transaction safeguards when reducing verbosity.


## Current supplied source and logging reduction — 2026-11-22

Latest supplied baseline: `smali.zip`, SHA-256 `d36ea6a35033669396bff99f53dec82f48ff2c3edb93b916d34b6601c145abf9` (4,946 ZIP entries; 4,729 Smali files; ZIP CRC passed).

The [lightweight logging patch](../patches/ItemManager_Logging_Lightweight_patch_v1.md) disables verbose ItemManager file output by default and skips expensive formatting while disabled. It preserves operation tracking used by persistence. Only the two diagnostic classes are replaced; ItemManager identity, ownership, persistence and transfer logic are untouched. Patch is prepared, not yet build/runtime-tested.

ItemManager is now the stable foundation for the planned Equipment Upgrade Module. Hybrid research is deferred. Do not modify ItemManager internals for the upgrade module unless a concrete requirement cannot be met through the existing identity/status APIs.


## 2026-11-22 source recheck: Ground Loot owner binding

The current supplied Smali archive confirms that Ground Loot already participates in the ItemManager owner model; no generic Lootable resolver should be added for this path.

- `GroundLootBridge.ownerId(Loot)` builds a stable owner key from `CurrentLevel` and `Loot.uniqueID` (`GameObject.m()I`).
- `GroundLootBridge.bindLoot(Loot)` binds the Loot's `Items` object as owner type `GROUND_LOOT`.
- `GroundLootBridge.bindLevel(GameLevelData)` binds every loaded Loot and calls `GroundLootIdentitySeed.onLootBound()`.
- `ItemManagerSaveBridge.afterLoad()` invokes `bindLevel()` after persistence restore and hero/companion binding.
- `GroundLootPickupBridge` verifies the `GROUND_LOOT` owner token, captures the exact physical source slot, and transfers the record to the exact new Hero backpack slot after physical pickup.
- `GroundLootBridge.mergeSlot()` binds both Loot objects and transfers eligible non-stackable equipment records during pile merges.
- `Loot.h()` itself does not bind. A newly created Loot object must not be assumed registered solely because its Items object was retrieved. The explicit bind lifecycle must have run.

For read-only Forge display, pass the bound `Items` object from `Loot.h()`, the selected physical slot and the itemId read from that same slot to `ForgeUpgradeData.getLevel()`. Revalidate `items.d(slot) == itemId`. If the owner is not yet bound, display level 0; do not create an owner token or InstanceId from a tooltip read.

This finding is tied to SHA-256 `123481802b6785bb90f4f85cb3bfb62dcb730df90e03dea8920a9db77ea0fa50`. Static source inspection only; no Smali edits or runtime test were performed.


## ItemManager transaction contract / Java migration preparation — 2026-11-27

Current static transaction matrix, lifecycle audit and Java migration boundaries are documented in [the 2026-11-27 transaction audit](../audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md). This pass did not modify Smali or claim APK/runtime validation.

Key findings: validated transfers preserve the existing ItemRecord and source record on failure; TAKE ALL and Container transfer lifecycle appear to reset correctly; exact destination capture in TAKE ALL still needs duplicate-itemId/call-order verification; Drop diagnostic not-found/unavailable branches may leave static active state until a later terminal reset. These are research risks, not confirmed runtime bugs.

Next: finish the physical mutation/identity ordering and operation-specific failure policies for remaining bridges, then finalize the Transaction Contract before implementing Java Transfer/Core.


## ItemManager transaction follow-up — 2026-11-27

Static follow-up completed on Companion Bag→Hero, Hero→Companion STORE, Ground Loot Pickup, Lost Inventory recovery, Hero Equip/Unequip and legacy GrimoireExchangeV5 using the same source SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
- Companion Bag→Hero validates exact source and existing InstanceId; after source removal, identity-transfer failure clears source record (potential identity/status-loss risk if destination physical item exists). Static only.
- Hero→Companion resolves exact source slot for non-stackables; adds destination first, captures exact slot, validates Container transfer, removes exact source slot, then commits identity. Failure policies preserve source or cancel before removal. Static path consistent with accepted mass-transfer fix.
- Ground Loot Pickup: source removal precedes validated transfer; source record preserved on transfer failure, cleared only when source empty and destination unavailable/mismatched.
- Lost Inventory tracked recovery uses exact destination validation and rollback; overflow uses exact Loot object rollback on failed transfer. No defect found in static flow.
- Hero Equip uses snapshot-based exact slot and validated cross-owner swap after physical mutation. Hero Unequip remains legacy `transferSlot` after physical unequip; migration debt, not confirmed defect.
- GrimoireExchangeV5 remains legacy transfer path with remembered free slot; migration debt, no reproduced failure.
- Updated full findings and operation-specific failure policies in [transaction audit](audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md).
- No source patch, APK assembly or runtime test in this pass. Next: inspect validated swap failure semantics and exact physical hooks for Unequip/legacy Exchange; finalize Transaction Contract before Java Transfer/Core implementation.


## ItemManager transaction audit update — 2026-11-27 (validated swap + legacy paths)

- Validated cross-owner swap is synchronized; it conditionally moves records by expected post-mutation itemId, removes both old bindings, and drops mismatched bindings. It does not physically resolve slots internally; caller snapshot/current-slot IDs are the trust boundary.
- Hero Equip hook: snapshot → physical equipment/backpack mutation → current-slot/snapshot comparison → validated identity swap → reconciliation; static ordering coherent.
- Hero Unequip: snapshot → physical backpack insertion → clear equipment field → hook → legacy transfer. Exact destination slot is passed by game method, but legacy `transferSlot` does not validate source itemId, physical destination or destination record occupancy; migration debt.
- GrimoireExchangeV5: `Items.b()` captures first empty; non-stackable `Items.a(itemId,units)` also inserts into first empty slot. `Items.i()` only initializes stackUnits, no compaction. Thus slot drift not indicated statically. Legacy transfer still trusts source/destination and overwrites destination record.
- Transaction Contract draft added to the detailed audit. Java Core should expose validated move/swap results, while physical rollback and clear/preserve-source policies remain caller-specific. Stackables never receive InstanceId records.
- Details: [transaction audit](audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md).
- Static-only pass: no Smali patch, APK assembly or runtime validation.


## ItemManager transaction audit update — 2026-11-27 (swap + Java Core API draft)

- Validated cross-owner swap audited: synchronized; conditional record moves based on caller-supplied expected post-mutation itemIds; mismatched records are discarded; no physical resolver inside Core method. Caller snapshot/current slot derivation is trusted boundary.
- Hero Equip order confirmed statically: snapshot → physical mutation → bridge detects changed slot → validated swap → reconcile.
- Hero Unequip uses legacy `transferSlot`; exact destination slot is passed by game caller, but legacy API does not validate source itemId/destination physical state or return result. Migration debt, not reproduced bug.
- GrimoireExchangeV5 destination slot pre-capture is statically sound: `Items.b()` first-empty; non-stackable add also first-empty; `Items.i()` only initializes units, no compaction. Stackables merge and identity is cleared.
- Added Java Transfer/Core API draft: validated move/swap result types, Adapter boundaries, Bridge responsibilities, migration order. Design only, no implementation.
- Full details: [audit](audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md).
- No Smali patch, APK build or runtime test in this pass.


## Latest checkpoint: IMJ4 strict Java Transfer Core prototype (2026-11-27)

- Prototype archive created locally: `ItemManager_TransferCore_IMJ4_Prototype.zip`; SHA-256 `f840445751b6b08da24e87dbd07c86008757b7449b077cfa722c8dec9616de70`.
- Contains StateCore v3 dependency plus `ItemManagerTransferCore`, `TransferResult`, inherited StateCore test, new transfer test.
- Strict `moveValidated`: source record/itemId exact; physical destination must exactly match expected item (0/unknown rejects); matching destination record blocks; stale mismatching destination record clears only after exact physical evidence; all failures preserve source; success moves same record, InstanceId/status preserved.
- JDK 21 compile `javac -Xlint:all` PASS; transfer checks 19 PASS; StateCore checks 51 PASS.
- Not integrated: no Smali/DEX/APK build or runtime test. Core does not handle physical mutation/rollback, stackables, Owner canonicalization, hooks.
- Audit updated with prototype design and results. Next: edge-case review, then validated swap API with structured results; integration remains deferred until static acceptance.
- Latest detailed audit: `docs/audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md`.


## IMJ4 follow-up: edge cases (2026-11-27)

- TransferCore test count updated to 25 PASS; StateCore remains 51 PASS.
- Added same-owner different-slot move test (success, InstanceId preserved, source clears) and same-owner stale-destination proof test (stale record clears only after exact physical destination confirmation).
- Updated prototype archive SHA-256: `b833f8291368a3c32c492f4e5f0db1d901b6487667eae6ab06cb66b1e6af5007`.
- Still not integrated; no DEX/Smali/APK/runtime validation.


## Latest checkpoint — IMJ5 structured Swap prototype (2026-11-27)

- Archive: `ItemManager_TransferCore_IMJ5_Prototype.zip`; SHA-256 `e099a6fbfa37d9e95e45dba854c62960a631713251b0f3aa7ef7814c224175c4`.
- Extends IMJ4 strict move with `swapValidated` and explicit results: BOTH_RECORDS_MOVED, SOURCE_RECORD_MOVED, DESTINATION_RECORD_MOVED, NO_RECORDS_MATCHED, INVALID_ARGUMENT.
- State operation synchronized/atomic; supports same-owner and cross-owner; moves same ItemRecord objects preserving InstanceId/statuses; mismatch records cleared according to existing validated-swap policy.
- JDK 21 compile PASS. Transfer tests 42 PASS; StateCore 51 PASS; total 93 PASS. ZIP integrity PASS, 33 entries.
- Research prototype only: no DEX/Smali integration, APK build, or runtime test.
- Detailed audit: `docs/audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md`.
- Next: compare swap argument derivation with exact Hero Equip callsite, clarify expected-record-ID contract, then edge-case tests before integration design.


## IMJ5 callsite contract clarification

Latest exact Hero Equip callsite was re-opened: source expected record ID is newly equipped itemId from current equipment; destination expected record ID is displaced pre-mutation equipment itemId. The Java swap parameters therefore validate/move expected identity records, not post-mutation slot physical IDs. This clarification is recorded in the detailed audit; test setup uses this contract. Prototype remains isolated research-only.


## Latest checkpoint — IMJ6 atomic strict Move refinement (2026-11-27)

- Prototype archive: `ItemManager_TransferCore_IMJ6_Prototype.zip`; SHA-256 `f5360539bfb3eeb7079a8dcde6f5756f9ffde4e3d0051576070742b3391114a6`.
- Strict Move validation+commit now lives in one synchronized StateCore method `transferSlotStrict()`; closes check/commit window between separately synchronized StateCore calls.
- Legacy `transferSlotIfMatches()` boolean semantics retained for old empty-destination callers/regression.
- Tests: TransferCore 49 PASS; StateCore 51 PASS; total 100 PASS. JDK 21 compile `-Xlint:all` PASS; ZIP integrity PASS.
- Additional invariants: repeated same-owner swap reversible; statuses follow records; Move/Swap do not allocate InstanceIds; missing source does not create Owner map.
- Research only: no DEX/Smali/APK/runtime integration.
- Audit updated: `docs/audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md`.


## Консолидированные решения и холодный старт — 2026-12-16

- [ItemManager decisions](ITEMMANAGER_DECISIONS_2026-12-16.md) — единый актуальный контракт идентичности, owner/slot, транзакций, persistence, Forge integration, принятых тестов и открытых задач.
- [Forge + ItemManager cold start](COLD_START_FORGE_ITEMMANAGER_2026-12-16.md) — короткая точка восстановления для нового диалога.
