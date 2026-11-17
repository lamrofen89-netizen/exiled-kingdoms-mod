# ItemManager finding status crosswalk against supplied patch history

**Reviewed:** 2026-11-17  
**Primary historical status source:** `01_FINDINGS_REGISTER_v1_47.md`  
**Current code source:** `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`  
**Related evidence:** [Patch registry and Smali change ledger](PATCH_CHANGE_LEDGER.md)

This crosswalk does not rewrite the historical findings register. It records which findings have direct evidence of a later code change, which remain unchanged, and where the audit documents themselves disagree.

## Finding-by-finding status

| ID | Historical finding / status | Evidence from later patches and current Smali | Current interpretation |
|---|---|---|---|
| F-001 | Startup VerifyError; closed for a tested build | Current source contains the helper method, but the old register describes an overlay/build provenance problem. The current source archive alone cannot identify the APK used for the old runtime test. | Keep “closed for tested build”; do not generalize to every later APK without build provenance. |
| F-002 | GroundLootBridge merge rollback for excluded non-stackables; Open | Cognac patch changes the identity gate in `GroundLootBridge.mergeSlot` from stackability to `shouldSkipInstanceId`. Physical merge logic remains distinct. Cognac scenario runtime-confirmed. | Corrected for the equipment-only eligibility policy and Cognac case. Broader merge scenarios remain to be covered. |
| F-003 | GroundLootPickupBridge false transfer failure for excluded items; Open | Cognac patch replaces the stackability gate with `shouldSkipInstanceId`; all current file contents match the patch. | Corrected for the new eligibility scope; Cognac runtime evidence supports this specific non-equipment non-stackable case. |
| F-004 | DropIdentityDiagnostic false refusal for excluded items; Open | Cognac patch adds `DROP_NO_INSTANCE_ID_REQUIRED` and gates diagnostics through `shouldSkipInstanceId`. | Corrected for the new eligibility scope; not a blanket runtime test of all excluded categories. |
| F-005 | Null/unknown persistence restore leaves old records; Open/conditional | The combined load-lifecycle candidate adds clearing behavior, but those insertions are absent from current `ItemManagerPersistence.smali`. | Still open. Candidate not integrated. |
| F-006 | PhysicalAudit output lacks owner header / concatenates slot rows; Open | Diagnostic instrumentation was added to PhysicalAudit, and eligibility classification changed. No supplied patch evidence proves the original output-format defect is fully fixed. | Not closed by available evidence. Reinspect current output formatting separately. |
| F-007 | Helper overlay / syncCurrentHero provenance; Open | Current archive contains `HeroItemManagerBridge.syncCurrentHero` definition, but no current callsite was found in GameData or Serializer. The current source archive is not proof of the running APK overlay. | Proven only as a source/provenance concern; requires exact APK/build source to close. |
| F-008 | GroundLootCapacityGuard exists but drop paths do not call it; Open | No supplied patch in this sequence establishes new callsites. | Unchanged by the reviewed patches. |
| F-009 | Per-mutation stack traces enabled; Open | 2026-11-16 source adds `ItemManagerTraceDiagnostic` and expands trace points in swap/move/transfer, Ground Loot and container STORE paths. | Diagnostic instrumentation is present; performance/diagnostic policy remains a separate decision. |
| F-010 | Migration conflict; Open/conditional | No reviewed patch directly changes the migration conflict behavior. | Unchanged / not revalidated. |
| F-011 | Mismatched getRecordIfExists entries persist; Open/conditional | No reviewed patch directly changes this read-only mismatch behavior. | Unchanged / not revalidated. |
| F-012 | Hero backpack not rebound/synced after ordinary load; Open | Both post-restore sync candidates are absent from current Serializer; current source does not contain the proposed `syncCurrentHero` call there. | Still open. Do not count the uninstalled candidate as a fix. |
| F-013 | Ground Loot single TAKE may retain stale Hero destination record; Open/conditional | Cognac patch changes eligibility gating but does not prove stale destination cleanup on pickup. | Still open unless separate current-code analysis closes the stale-slot case. |
| F-014 | Companion single TAKE failure can lose identity; Open/conditional | Diagnostic changes exist in transfer-related code, but no reviewed patch proves failure semantics were corrected. | Still open / runtime condition not revalidated. |
| F-015 | Hero→Companion STORE failure can leave stale source record; Open/conditional | Bridge instrumentation was expanded; no supplied patch establishes a complete behavioral correction. Older patch notes show partial success and a later failure case. | Still open; older partial runtime success does not close failure branches. |
| F-016 | No reverse pass for orphan records; Open | PhysicalAudit diagnostics and eligibility classification changed, but no complete reverse reconciliation pass is established by these patches. | Still open. |
| F-017 | Ground Loot seed occurs before persistence restore; Open/conditional | `ContainerIdentitySeed.clearSeeded()` is called during ItemManager restore, but this only clears the one-time cache. It does not prove the Ground Loot contents are reseeded after valid restore. | Still open; cache reset is not equivalent to the required post-restore identity reconciliation. |
| F-018 | CharacterWindow deposit into existing Ground Loot bypasses identity transfer; Open/reachability pending | No reviewed patch proves this path is fixed. | Unchanged / reachability still needs separate verification. |
| F-019 | Generic Hero grant paths lack immediate identity registration; Open | GainItem patch adds a post-success identity bridge to ScriptedAction; four successful eligible grants are logged. The later eligibility policy classifies Green Card 2621 (GENERAL) outside InstanceId scope. Other Patching/DynamicQuest/shop grant paths are not all covered by this patch. | Partially closed: ScriptedAction GainItem tested; Green Card identity subcase removed from scope; remaining grant callers need classification. |
| F-020 | Legacy GrimoireExchange identity gap; superseded by UI reachability | Later audit register marks the old GrimoireExchange path dormant; active Companion Exchange uses a different UI route. No reviewed patch is needed to claim the old UI path active. | Keep SUPERSEDED for normal UI reachability. Do not test through dormant UI. |
| F-021 | By-ID purge doesn't clean ItemRecords; practically removed under old explicit exclusions | Equipment-only predicate no longer relies on the old item-ID exclusion helper for eligibility; current `shouldSkipInstanceId` is category-based. | Old ID-exclusion rationale is superseded by the broader non-equipment rule. Do not delete legacy helper without callsite check and runtime acceptance. |
| F-022 | Duplicate `alchemy_chest` WorldContainer owner key; Open/conditional | Current source has 15 direct `GameData.d(String):WorldContainer` callsites: 14 fixed UI literals (vaults / bag_of_holding) and one generic ScriptedAction payload path. Exact supplied `quests.zip` (373 text files) and `world.zip` (59 text files, including rumors) contain no `alchemy_chest`, `OpenWorldContainer` or `WorldContainer` strings. The supplied TMX (173 maps / 182 triggers), conversations (1,305 files), items and bestiary checks are also negative for this ID. The ScriptedAction route exists in code, but no supplied exact-version data invokes it with `alchemy_chest`. See `updates/ItemManager_Audit_Update_2026-11-17_F022_Quest_World_Completion.md`. | Deprioritized: duplicate objects and owner key remain statically confirmed, but no supplied-data reachability or runtime impact is demonstrated. Do not patch or runtime-test absent a concrete caller / log. Keep conditional rather than fully closed. |
| F-023 | MapContainer owner-key coordinate uniqueness; Open/conditional | The initial §95 note in v1.31/v1.32 says no finding is opened at that point. Later §205–§207 in those same continuations explicitly opens and tracks F-023; the final §228 register update retains it as Open/conditional. Roadmap v3 agrees. The compact v1.47 Findings Register's “ID not used” line is stale relative to those later sections. | Treat F-023 as Open/conditional. Correct the compact register in a new version; do not overwrite the historical copy. Full coordinate uniqueness still requires the target map/resource census. |
| F-024 | Container STORE rollback may leave destination record; Open/conditional | Cognac patch adds diagnostics and changes eligibility gate in ContainerItemIdentityTransfer, but does not establish that `finish_fail` clears the destination record. | Still open pending exact current-code audit and stale-record scenario test. |
| F-025 | Repeated Map/World container seed during TAKE; runtime-confirmed on older build | One-time cache appears in the 2026-11-16 18:38 archive, not the post-v3 backup. Current code skips reseeding the same Items object after first seed. | Old repeated-seed mechanism is statically guarded; late additions to an already-seeded object remain a new lifecycle risk. Current-build runtime behavior is not proven. |
| F-026 | Companion TAKE ALL finding; closed false positive because UI path is unreachable | Later register v1.47 explicitly retracts the finding: there is no TAKE ALL button in Companion Grimoire; adapter branch is dormant. Eligibility change in TakeAllIdentityTransfer does not make that UI path reachable. | Keep CLOSED — false positive / UI unreachable. Do not schedule nonexistent UI tests. |
| F-027 | Undefined finding in v1.47 register | The register itself says the definition is not present and the earlier continuations v1.31–v1.41 had not yet been examined when it was written. | Unresolved ID. Search the original continuation history before assigning meaning or reusing the number. |

## What can safely be carried forward from old audits

### Still useful as established historical facts

- The old code paths and failure mechanisms were statically observed against their explicitly stated historical Smali baseline.
- Findings with direct runtime logs remain valid evidence for those tested builds and scenarios, even when later code changes.
- The successful GainItem grant path has a later implementation and four logged successful runtime examples.
- The Cognac empty-bag failure has a current-source patch match and user runtime confirmation.
- The Companion TAKE ALL finding was explicitly retracted as a UI-reachability false positive.

### Must not be promoted to “fixed” without more evidence

- F-005, F-012, F-013–F-018, F-022 and F-024 remain open or conditional in the available evidence.
- F-025's old repeated-seed failure mechanism is guarded in current source, but the new late-add-after-seed lifecycle case needs a current-build runtime test.
- F-019 is only partially addressed; one tested grant path is not proof for all grant callers.
- F-023 is an established Open/conditional finding in later continuation sections; the compact v1.47 register needs a correction. F-027 remains undefined in the available v1.31/v1.32 documents and requires the missing intermediate history.

## Next audit actions

1. Reconcile F-023 and F-027 from the original continuation documents before using either ID.
2. Re-audit current `ContainerIdentitySeed` plus every mutation path that can add/remove/replace slots in the same WORLD/MAP Items object.
3. Test empty container → first getter/seed → later item insertion → second getter → ItemRecord/InstanceId state.
4. Re-audit F-005/F-012 directly in current Serializer and ItemManagerPersistence; keep the load-lifecycle candidate separate until its stale-record semantics and equipment-only eligibility are reconciled.
5. Re-audit F-013/F-014/F-015/F-016/F-024 with exact source/destination slots and record state before and after failure branches.
6. Classify every remaining grant caller for F-019 by actual item category and stackability; do not assume the GainItem hook covers all callers.
