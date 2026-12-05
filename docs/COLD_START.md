# Cold-start handoff: Exiled Kingdoms Android mod

**Last updated:** 2026-11-30  
**Current audit source:** `EK ENB 3.0_src(5).zip` (2026-11-27; ItemManager Java migration research)
**Source SHA-256:** `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
**Archive:** 5,004 ZIP entries; 4,781 Smali files; ZIP CRC passed. This is the exact source inspected for the latest transfer/lock/lifecycle audits; it should not be described as byte-identical to the prior `smali.zip` baseline.

This is the first document to read when resuming work. It describes the current accepted state, not a chronological dump of every intermediate patch. Historical findings and patch details remain in their dated audit documents and ledgers.

## Current side task: Solliga bounty candidate (2026-11-30)

- Native bounty mechanism confirmed: variations choose location IDs; `quests/variations/quest_locations.txt` supplies localized `#LOCATION#`; TMX `quest_spawn=1` is primary and `quest_spawn=2` uses secondary spawn. This is native bounty behavior, not the separate dynamic-event rumor system.
- Current local candidate v1.3: `Solliga_Bounty_v1_3_candidate.zip`, SHA-256 `ed56394d7d140119db1b56f2484c2204951eeb41485b092143c9aea2840e92e2`. v1.1 is superseded due to an incorrect spawn-table reading; v1.2 is superseded due to geographic probability skew.
- Native variation selection is uniform and location selection is uniform within each variation. v1.3 has exactly 2 rows for each of 7 locations, yielding equal 14.3% location probability.
- Static checks PASS: 14 variations / 19 columns, unique IDs, all primary/secondary IDs exist, all locations resolve, RU target fields populated, TMX XML parses and only marker properties are added. `QuestVariation.smali` register/label audit PASS.
- Not performed: Smali assembly, APK build/install, or runtime test. Candidate is not accepted/release-ready.
- Detailed audit and source hashes: [Solliga bounty audit 2026-11-30](audits/SOLLIGA_BOUNTY_AUDIT_2026-11-30.md).
- Reward/difficulty/selection parameter audit is complete: gold, duration 8, faction profile 70/3/0, difficulty 0–2, min/max match target Bestiary ranges; variation selection is uniform and rarity is not weighted.
- Next: user-side build and runtime tests (contract acceptance, primary/secondary spawns, localization, kill/reward, repeat generation and transitions).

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

## 6. Immediate continuation protocol

1. Start from the exact latest user-provided archive. The 2026-11-25 SHA above is the latest inspected baseline at the time of this handoff; replace it only after inspecting a newer upload.
2. For new ItemManager reports, read the latest relevant log with Python and correlate runtime evidence with the current Smali call path.
3. Check the ItemManager ledger and finding crosswalk before proposing a patch. Do not reapply old candidates blindly.
4. Keep fixes narrow, reuse existing bridges where appropriate, and preserve exact-slot semantics.
5. If a patch is needed, include only changed/new files and a README with base SHA, file list, validation and unperformed tests.
6. After user runtime confirmation, update this handoff and the relevant dated audit. Summarize evidence and hashes; do not commit raw logs.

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


## ForgeUpgradeData Java Port v3 — Production Clean accepted (2026-11-27)

- **Status: closed/stable; user built, installed, and runtime-confirmed.** User reports: “Все работает.”
- Production patch: `ForgeUpgradeData_JavaPort_v3_PRODUCTION_CLEAN.zip`. It removes temporary Runtime Probe logging while preserving the tested Java-backed Forge upgrade facade and adapter.
- Probe v2 was runtime-tested first: reducing per-call diagnostic writes eliminated Grimoire lag. Probe logging is not part of the accepted production patch.
- Runtime log `forge_debag_3.txt` confirmed item capture/InstanceId, level reads and writes: item InstanceId 117 upgraded 0→1; InstanceId 204 upgraded 2→3→4→5→6, then correctly stopped at max level 6. Readback confirmed each write.
- Source baseline supplied 2026-11-27: `EK ENB 3.0_src.zip`, 5,707,203 bytes; 5,001 ZIP entries; 4,778 Smali files; ZIP CRC passed; SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`.
- Production patch payload is exact in this source for `ForgeUpgradeData.smali` and `ForgeItemStatusAdapter.smali`; Java Core `ForgeUpgradeState` and its nested `ItemStatusAccess` are already present and probe-free in the source.
- Patch ZIP SHA-256: `b5a64a180734ba806cb41f9c477e4cbd138a2a0547863b7be5b20f7f9fb1050b`.
- Runtime confirmation is user-reported. Maintainer static inspection and archive validation are recorded separately; no independent Apktool assembly is claimed.
- See [ForgeUpgradeData Java Port v3 audit](audits/FORGE_UPGRADE_DATA_JAVA_PORT_V3_2026-11-27.md).
## ItemManager transaction audit / Java migration preparation — 2026-11-27- Latest current-dialogue source: `EK ENB 3.0_src.zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`; ZIP CRC passed, 5,004 entries, roots `smali/` and `smali_classes2/`. This is the archive used for the current static transaction research.- MoveSlot, ClearSlot and SwapSlot quiet behavior are user-confirmed runtime checkpoints carried forward; not independently reproduced in this pass.- Validated transfer contract statically reviewed: same ItemRecord reference, source validation, destination occupancy/physical stale validation, no InstanceId regeneration, source preservation on failure.- TAKE ALL lifecycle appears to reset state on begin/item/end and terminal failures. Potential exact-destination risk remains because destination capture uses an itemId scan; verify duplicates and call order.- Container transfer lifecycle is statically sound in the inspected paths: begin/reset, exact destination capture, physical validation, transfer, exact-slot rollback, cancel/reset.- Drop diagnostic not-found/unavailable branches may leave active state until finish or next begin/reset; static risk only. Verify hook order before any patch.- Transaction matrix and Java boundary are documented in [the audit](${auditLink}).- Prototype validation carried forward: StateCore 51 checks, SharedStateAdapter 11, validated transfer 44, validated swap 51; these are prototypes/static checks, not a completed Java-to-DEX integration. MoveSlot behavior was runtime-tested, but its accepted helper integration was Smali-injected; do not label full Java migration.
- Next: complete exact physical ordering and failure-policy audits for Companion Bag transfer, Hero→Companion, Ground Loot Pickup, Lost Inventory, Hero Equip/Unequip and legacy Exchange; then finalize Transaction Contract before Java Transfer/Core implementation.
- No source patch, APK assembly or runtime test was performed during this audit pass.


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


## IMJ7 checkpoint — concurrency tests (2026-11-27)

- Archive: `ItemManager_TransferCore_IMJ7_Prototype.zip`; SHA-256 `4ac126c02458309a0525bacc973a47122b5c248b8973220d4624e7a32c2f66f9`.
- 50 concurrent same-source/two-destination Move races: exactly one commit and one NO_SOURCE_RECORD each time; InstanceId preserved at one destination only.
- Added no-match Swap absent-owner/no-InstanceId-allocation regression.
- TransferCore 102 PASS, StateCore 51 PASS, total 153; JDK 21 compile lint PASS; ZIP PASS.
- Research-only. No DEX, Smali integration, APK build, or runtime test.
- Next focus: Android/DEX/toolchain compatibility and reliable Java-to-DEX conversion path.


## IMJ8 — integration architecture corrected (2026-11-27)
- Prototype: `ItemManager_TransactionCore_IMJ8_Prototype.zip`; SHA-256 `858370c9d8cce649ea2921da437e10d121ee867f6f32edce262441a1474abdb4`.
- Key finding: StateCore prototypes IMJ1–IMJ7 own a second ItemRecord/map/InstanceId counter and cannot be directly integrated. Production canonical state is ItemStatusManager.owners + ItemStatusManager$ItemRecord + ItemOwnerRegistry OwnerToken.
- IMJ8 is stateless over canonical owners map and record references, synchronizes on ItemStatusManager.class, and never allocates ItemRecord/InstanceId/status objects.
- Tests 55 PASS (25 functional + 30 concurrency races), JDK21 lint PASS, ZIP PASS.
- Test stub is compile-only and must not be included in APK.
- Research only: no DEX/Smali/APK/runtime test. Next: verify exact facade API/callsites and Java-to-DEX route.


## Toolchain checkpoint
- This environment has JDK21 only; D8/dx/Apktool/smali/baksmali unavailable locally. Java-to-DEX conversion remains unverified.
- Official D8 route: Android SDK Build Tools 28.0.1+; https://developer.android.com/tools/d8
- Java2Dex on-device is a candidate, not tested: https://github.com/ModderTools/Java2Dex
- Latest static scan: 11 old transfer API callsites across 9 files. Next integration focus is central ItemStatusManager facade, preserving diagnostics and passing exact physical destination evidence to IMJ8 helper.


## ItemManager IMJ8 exact API follow-up — 2026-11-27
- Revalidated control archive: `EK ENB 3.0_src(5).zip` and `(4)` hash exactly `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`; 5,004 entries, CRC PASS. Un-suffixed archive is a different source (5,000 entries, SHA `61e23223bccf8ad7e82493d6fdf3856c92e7e623cbbb69cdb8d5e17e57c3e15e`) and must not be used.
- Exact API verified: `owners` WeakHashMap; `nextInstanceId:J`; `transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z`; ItemRecord fields and constructor; OwnerToken fields/constructor; OwnerRegistry resolver; PhysicalResolver descriptor.
- Newly found: current transfer creates destination owner map before commit, so failed paths may leave empty map. IMJ8 should avoid this.
- Newly found potential lock inversion: transfer holds ItemStatusManager monitor then OwnerRegistry monitor, while OwnerRegistry clear/unbind/type-clear hold registry monitor then ItemStatusManager monitor. Runtime deadlock not reproduced. IMJ7 Java model tests do not cover production monitor graph.
- IMJ8 source exact compatibility remains pending because prototype archive could not be materialized; attach source/ZIP again. No integration patch, DEX, APK or runtime tests.
- Next: resolve lock-order design, then facade contract while preserving 11 callsites, diagnostic boundaries and caller-specific failure policies.


## Additional physical-evidence and lock-order findings — 2026-11-27
- Current PhysicalResolver generic path uses ItemOwnerRegistry.findBoundObject, which scans a WeakHashMap and returns the first bound physical object matching OwnerToken and slot-domain type. If multiple live physical objects are bound to the same token, evidence may be nondeterministic/stale (conditional static risk, no runtime reproduction).
- All 11 transfer callers provide a physical destination object plus exact destination slot to the existing method. Prefer direct raw-object evidence over OwnerToken-to-object lookup. Proposed adapter reads exact Items slot via existing Items.d(I)I or equivalent slot itemID; unsupported/unavailable remains -1, never empty.
- Lock-normalization proposal only: shared ItemStatusManager.class monitor for both Manager and Registry maps, with a full audit of all Registry synchronized methods and diagnostics. A facade-only hook cannot eliminate the current Manager→Registry / Registry→Manager inversion.
- No code patch or runtime test. Exact IMJ8 Java source remains unavailable for API review.


## 9. ItemManager Java migration — exact source resumed (2026-11-27)

Current user-uploaded source: `EK ENB 3.0_src(5).zip`.

- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP CRC: passed; 5,004 entries; 4,781 Smali files; roots `smali/` and `smali_classes2/`.
- Exact ItemStatusManager/ItemOwnerRegistry API and adapter files have now been inspected.
- Structural lock-order inversion confirmed: ItemStatusManager synchronized paths call ItemOwnerRegistry synchronized `resolveOwner` (M→R), while Registry synchronized `clearOwner`, `unbindItems`, and `clearOwnerType` call ItemStatusManager synchronized `clearOwner` (R→M). This is a potential deadlock if these paths overlap on separate threads; runtime deadlock is **not reproduced**, and thread context still needs inspection.
- Existing transaction adapters in `smali_classes2` mutate the canonical live map and rely on the caller's ItemStatusManager monitor; they are not independent locking boundaries.
- IMJ8 v2 swap safety was independently reproduced: compilation succeeds when the baseline compile-only ItemStatusManager stub is supplied; test output is **307 checks PASS**. A corrected verified ZIP now includes that stub under test-only paths. Never include it in APK/DEX output.
- New audit: [exact API and lock inversion](audits/ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md). Swap review: [IMJ8 Swap Safety](audits/ITEMMANAGER_IMJ8_SWAP_SAFETY_2026-11-27.md).

**Next:** inspect thread context of GroundLoot reset/destruction, LostInventory cleanup/unbind and Player cleanup; design a two-phase Registry cleanup to avoid R→M nesting; add concurrency tests. No production Smali changes, DEX conversion, APK build, install or runtime test were performed.


## 10. Two-phase Registry cleanup model — 2026-11-27

- Research model ZIP: `ItemOwnerRegistry_TwoPhaseCleanup_Model_2026-11-27.zip`, SHA-256 `46d3e01f235ee3e3d1a1329f21724e06ac188d16e8b96359dafe063dd2467547`.
- Java compile with `javac -Xlint:all`: PASS. Model tests: **16 checks PASS**.
- Tested canonical token reuse, shared-binding record retention, last-unbind cleanup, same-key rebind with delayed old-token cleanup, stale unbind after rebind, simultaneous last-unbind race, `clearOwnerType`, and concurrent bind/resolve/unbind/clear stress.
- This is a model only, not production code and not proof of real-game threading/deadlock behavior.
- Detailed audit: [two-phase cleanup model](audits/ITEMMANAGER_TWO_PHASE_CLEANUP_MODEL_2026-11-27.md).
- Verified source hash: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`. A wrong hash appended in the earlier checkpoint has been corrected.
- Next: strengthen race tests and inspect exact lifecycle/reset ordering before implementing Registry changes in Smali. No production edits/build/runtime tests.


## 11. Shared ItemManager map-lock audit — additional finding

The exact source review found more than the Registry cleanup inversion:

- `ItemOwnerMigration.migrate` is synchronized on its own class and directly mutates `ItemStatusManager.owners`; called while Registry monitor is held by `bindItems`.
- `ItemManagerPersistence.capture/restore` uses its own class monitor while directly reading/clearing/rebuilding the shared owners map and nextInstanceId.
- Lifecycle/migration diagnostic methods read shared maps/records without a common lock.
- Move/Swap adapters are direct map mutators but their production callsites are within synchronized ItemStatusManager methods.

Candidate global contract: canonical state under M (`ItemStatusManager.class`); any dual-lock operation uses M→R; cleanup detaches under R then releases R before clearing under M; persistence/migration use M; diagnostics snapshot under locks without nested R→M. **Not implemented.**

Model ZIP now reflects bind M→R and cleanup R-detach→M-clear; compilation PASS, 22 checks PASS. Current ZIP SHA-256: `d5d857e5b78f7011c196b787da0b6d02175a9ba212e011c2aca4f9c8f74d840d`. See lock/API audit.


## 12. Shared-map lifecycle/callsite review — 2026-11-27

- `ItemManagerSaveBridge.beforeSave`: binds Hero/Companion then Persistence.capture. `afterLoad`: Persistence.restore, then party binding, Hero sync, Ground Loot binding.
- Serializer load method `a(II)V` is not synchronized; its actual thread context is not established.
- New Game sequentially calls ItemStatusManager reset then Registry reset, without nesting their monitors.
- Ground Loot reset uses Registry `clearOwnerType`; loot destruction uses `unbindItems`.
- Candidate bind contract: wrapper acquires M (`ItemStatusManager.class`) first, performs migration under M, then enters a Registry helper under R and binds; never R→M.
- Persistence capture/restore should protect shared state with M, and restore may then enter R (M→R). Diagnostics should snapshot manager and registry state separately, under their own locks, with no simultaneous R→M nesting.
- No production change. Thread context, weak map races, reset/restore interleavings and exact Smali/register implementation remain unverified.


## 13. Expanded ItemManager lock graph — Trace monitor cycle

Exact-source review found a three-lock cycle: M (ItemStatusManager)→T (ItemManagerTraceDiagnostic) from synchronized moveSlot/transferSlotIfMatches logging; T→R (ItemOwnerRegistry) because synchronized logSlot calls resolveOwner; R→M from synchronized Registry cleanup calling ItemStatusManager.clearOwner. This is a confirmed monitor graph cycle, but runtime deadlock has not been reproduced. Direct M↔R inversion also remains.

Additional state-lock domains: ItemOwnerMigration writes owners under its own class monitor; ItemManagerPersistence capture/restore reads/writes owners and nextInstanceId under Persistence monitor P; Trace logSlot reads owners under T. These do not protect canonical shared state with M.

New detailed audit: [expanded lock graph](audits/ITEMMANAGER_EXPANDED_LOCK_GRAPH_2026-11-27.md). Next: audit R→T callsites, complete M/R/T/P lock graph, test model with T/P, then propose implementation. No production Smali changes, DEX/APK/runtime testing.


## 14. Trace lock redesign candidate and broader monitor scan
A scan of synchronized classes in the mod package found ItemStatusManager, ItemOwnerRegistry, Persistence, Migration, VerifyDiagnostic, ContainerIdentitySeed, ItemManagerTraceDiagnostic, ForgeDebugLog, ForgeTooltipDiagnostic, ModRuntime and ModuleRegistry. In the ItemManager graph, no reverse cycle involving ContainerIdentitySeed/VerifyDiagnostic was identified in this pass.
Candidate Trace refactor: make public logSlot a non-synchronized snapshot wrapper using canonical M→R discipline, gather physical slot data outside locks, then call a short synchronized Trace append helper that never resolves Owners or reads canonical maps. Avoid file/log I/O under M/R. This is design only; transaction callers may already hold M, so exact callsite boundaries and reentrancy need careful implementation.
Detailed report: [expanded lock graph](audits/ITEMMANAGER_EXPANDED_LOCK_GRAPH_2026-11-27.md). Production Smali remains unchanged.

## 15. Static monitor graph model — 2026-11-27
Python static graph test ZIP: `ItemManager_LockGraph_Model_2026-11-27.zip`; **12 checks PASS**. It confirms current monitor edges/cycle and candidate acyclic order. SHA-256: `a236c5be9c5af12a47bd25e22a7e84ae6d4acfe2fbfd9d898448e8d7dc361dbb`. Static only, no runtime simulation.
## Trace lock correction
A non-synchronized Trace wrapper does not itself release M when invoked from current synchronized ItemStatusManager callers. Narrow deadlock fix: canonical snapshot under M→R, then no T→R or live-map reads; logging/file I/O may still occur while caller M is held. Moving I/O outside M requires splitting transaction mutation and post-lock diagnostics, a broader change. Do not conflate cycle removal with lock-duration/performance improvement.
## Lifecycle reset and container seeding review
- New Game sequence is currently M reset → separate R reset → S seed-registry clear; caller is not synchronized, so the sequence is not atomic across the monitor domains. A concurrent bind/transaction interleaving is a potential race (not reproduced).
- Candidate: one reset helper acquires M→R and clears canonical ItemManager + Registry state atomically, then handles ContainerSeedRegistry under a documented order. Do not merely add M acquisition to the existing R reset without addressing the gap/repeated reset semantics.- `ContainerIdentitySeed.seed` currently holds S and calls R resolution then M instance-ID operations sequentially; it does not nest R→M, but under a standardized M→R policy should validate/seeding atomically or define stale-owner race handling.
- Detailed findings in expanded lock graph audit. No production change.


## 16. Migration / persistence interleaving audit — 2026-11-27

Exact source confirms migration moves nonconflicting ItemRecord references, but canonical slot-key conflicts always keep canonical record without comparing itemId/InstanceId or physical contents; legacy conflicting Record is discarded after logging. This is a review risk, not yet a bug claim.

Persistence restore holds P, not M, while clearing owners and rebuilding maps/counter. A deterministic model interleaving (restore clear → concurrent transaction writes owner map → restore puts same owner map) loses the concurrent write. Source-supported race window, not runtime reproduction. Capture also aliases Record.statuses HashMap rather than copying; save timing impact remains unverified.

Model ZIP: `ItemManager_Migration_Persistence_Interleaving_Model_2026-11-27.zip`; 24 tests PASS; SHA-256 `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`. Audit: [Migration/Persistence Interleavings](audits/ITEMMANAGER_MIGRATION_PERSISTENCE_INTERLEAVINGS_2026-11-27.md).

Next: serializer timing, legacy-owner provenance/physical evidence, and deterministic restore/bind/transaction/reset tests. No production Smali changes or APK/runtime tests.


## 17. Save timing and bind caller provenance — 2026-11-27

Serializer save path: `beforeSave` immediately precedes `Json.prettyPrint(SaveGameData)` and file write; capture is not queued. Capture aliases each Record.statuses HashMap, so concurrent mutation before/during prettyPrint remains a possible snapshot race (not observed). Load deserializes, performs level setup, then calls afterLoad synchronously in the inspected method; thread context unknown.

Bind caller audit (partial): Hero Player.y0 binds backpack and CharacterInventory to HERO:PLAYER; companion bridge binds equipment Inventory and bag to COMPANION:spawn_id; also NPCBagLootable constructor, Items.ekPurge, GrimoireCompanionGearV5, identity-transfer and reward paths. Legacy migration receives the physical Items/Inventory object and canonical OwnerToken. Full caller timing/physical evidence audit remains open.


## 18. Direct bind rebind semantics — additional risk

Direct bindItems does not guard owner-token mismatch. It migrates only records keyed by the physical object, not records keyed by the previous OwnerToken. If a bound object is rebound to a different canonical key, old-token records may remain orphaned and the object resolves to the new token. Current stable IDs are intended to prevent this; actual caller rebind not observed. Model added coverage, final **24 tests PASS**, ZIP SHA `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`. Detailed audit updated.


## 19. Physical reconciliation / seed audit — 2026-11-27

Capture physical decision matrix confirmed: stackable skip; active transaction bypasses physical filter; resolver -1 includes unverified; physical <=0 skips; physical itemId mismatch skips; match includes. Seed only correctly bound positive nonstackable equipment. Matching record preserves original object/InstanceId; missing or mismatched itemId creates/replaces record with next ID and does not merge old statuses. Physical audit diagnostic statuses: EMPTY_NO_RECORD, MISSING_IDENTITY_RECORD, ORPHAN_RECORD_EMPTY_SLOT, RECORD_ITEM_MISMATCH, INVALID_INSTANCE_ID, RECORD_MATCH.

Caller audit: Hero Player.y0 binds backpack and current CharacterInventory, clears the resolved inventory owner map, replaces CharacterInventory and resets state; this looks like a reset path but exact intent/call contexts remain to be reviewed. Companion bag and equipment are bound/seeding/audited through their lifecycle/UI bridges. Ground loot binds by stable owner id and unbinds on destruction. Map/world containers derive stable IDs and reject owner mismatch via bindIfNeeded, then seed. Hero transfer/reward/sale/lost-inventory paths bind operation-specific owners.

Model ZIP ItemManager_PhysicalReconciliation_Model_2026-11-27.zip; 29 tests PASS; SHA-256 14b4deba2d1d409f2d6153b08680cd596f1b65da041578bee9948e484d8b2361. Audit: [Physical Reconciliation](audits/ITEMMANAGER_PHYSICAL_RECONCILIATION_2026-11-27.md). No production changes or APK/runtime tests.


## 20. GroundLoot owner lifecycle audit — 2026-11-27

GroundLoot owner key: `CurrentLevel:Loot.uniqueID`. GameObject uniqueID is assigned by GameLevel.d(), which increments GameLevelData.lastID. GroundLoot binds on creation and level bind/load; level bind runs fallback identity seed. Destroy cleanup unbinds; level reset clears GROUND_LOOT owners. Merge binds both endpoints, transfers eligible identity, and marks source destroyed on complete merge; unbind is deferred to cleanup.

Model ZIP `ItemManager_GroundLoot_Lifecycle_Model_2026-11-27.zip`; **13 tests PASS**; SHA-256 `2f9b756159efd6d50fca190068243348e9459f033c2974428542033c15a63adc`. Save/load stability of inherited uniqueID and lastID is still unverified; do not assume owner-key stability across reconstruction. Detailed audit updated.


GroundLoot serializer follow-up: custom Json field cache walks inherited classes, uses declared fields, and excludes transient/static/synthetic; GameObject.uniqueID is protected but eligible, and GameLevelData.lastID public/eligible. Prototype/default-value omission and reconstruction order are still not checked against an actual save. GroundLoot save/load owner-key stability is therefore source-supported but not empirically confirmed.


## 21. ItemManager transfer primitive/caller audit — 2026-11-27

- Exact primitive policies mapped: strict `transferSlotIfMatches`, legacy unconditional `transferSlot`, validated cross-owner swap, overwrite-style `moveSlot`, and reference `swapSlots`.
- Caller contracts statically checked for Hero Grimoire empty-slot move/three-step swap, Companion bag swap, Hero Equip validated swap, Companion equipment/quickbar swaps, Hero Unequip, and GrimoireExchangeV5.
- Potential migration debt: direct legacy `transferSlot` does not validate source itemId and overwrites destination record. Both inspected production callers use first-free physical destination, but stale destination records can be silently overwritten. This is static risk, not reproduced runtime bug.
- Companion equipment/quickbar occupied-slot swaps use unvalidated record swaps; stale/mismatched records may follow the wrong physical item. Not reproduced.
- Python model: **15 tests PASS**. ZIP `ItemManager_TransferPolicy_Model_2026-11-27.zip`, SHA `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`.
- Details: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes, DEX/APK/runtime tests.
- Next: route-by-route matrix of strict transfer bridges, then direct swap caller reconciliation policy.


## 22. Strict bridge transfer failure-path audit — 2026-11-27

- Route-by-route static matrix completed for GroundLoot merge/pickup, Companion→Hero, Hero→Companion, Hero→container, container→Hero TAKE, TAKE ALL, and Lost Inventory recovery/overflow.
- Strong rollback/source gating found in merge, Hero→container, container→Hero TAKE, TAKE ALL, and recovery copy/overflow paths.
- Weak post-removal failure paths: Ground Loot pickup and Hero→Companion preserve source ItemRecord but leave destination physical item after failed identity transfer; Companion→Hero clears source record and also leaves destination physical item. These are static failure-edge risks, not reproduced runtime bugs.
- Detailed matrix and policy conclusion: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md).
- No production edits or APK/runtime tests. Next: direct swap/equipment caller validation matrix and decide route-specific failure actions for Java Core adapters.


## 23. Companion direct swap validation audit — 2026-11-27

- Static caller review completed for Companion bag movement, equip/equip-at-slot, quickbar equip, unequip and drag-unequip.
- Physical source/target validation exists, and empty equipment/bag destinations explicitly clear orphan records. Occupied Companion equipment/quickbar and bag swaps use pure Record-reference swaps without comparing Record.itemId to the physical pre-state. Stale records can therefore move incorrectly; risk not reproduced.
- Hero Equip's validated cross-owner swap is stricter. Candidate Java Core contract: structured validated swap with expected itemIds, including expected-empty clearing policy.
- Detailed audit: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production edits/runtime tests.


## 24. ItemRecord clear/removal caller audit — 2026-11-27

- Direct `clearSlot` cleanup paths classified: identity-ineligible item cleanup, exact Hero backpack/equipment pre-removal hooks, post-removal Shop Sale, Ground Loot merge source/destination rollback, transfer bridge source/destination cleanup, Lost Inventory old-owner bulk cleanup and reconciliation.
- Most cleanup is exact-slot and physically conditioned or lifecycle-discard cleanup. Hero backpack/equipment removal hooks clear before the vanilla mutation but statically mirror its first-match/backpack-first field order; no rollback is present if original removal fails.
- `ItemTransferEngine.clearSlot` has no discovered production callsite.
- Details: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes/runtime tests.


## 25. Ground Drop strict identity transfer audit — 2026-11-27

- Drop identity route traced statically: source capture → Loot creation/owner bind → identity transfer into new Loot → fallback seed → original source removal → finish diagnostic.
- If strict transfer fails, the new Ground Loot item is not rolled back; source physical item is removed afterward. Source Record remains stale until reconciliation/cleanup, and fallback seed may create/reconcile destination identity. Failure outcome is not runtime-reproduced.
- Add Ground Drop to route-specific failure policy review. Details: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production edits/runtime tests.


## 26. Java Core structured-result contract review — 2026-11-27

- Verified IMJ8 v2 prototype recompiled/reran: **307 checks PASS**, JDK21 `javac -Xlint:all`; ZIP CRC PASS. Structured Move/Swap results and strict partial-swap no-commit policy confirmed.
- Migration mapping reviewed: Core commit result must remain separate from bridge physical rollback/reconciliation policy. Existing production validated-swap mismatch semantics differ from IMJ8 strict partial-preservation; empty-slot stale cleanup and mismatch policy must be explicitly decided before integration.
- Proposed adapter boundary documented in [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No DEX/Smali/APK/runtime integration.


## 27. Lost Inventory copy identity-failure risk — 2026-11-27

- Exact Player.F0() caller re-opened. It ignores boolean returns from backpack/equipment copy helpers, then replaces Hero backpack/inventory and clears old source maps.
- In tracked non-stackable identity-transfer failure, helper rolls back destination physical copy, clears source records and returns false; caller has no fallback retry. The old physical source is discarded when inventory is replaced. Static risk: item may be lost from Lost Inventory if transfer failure occurs. No runtime reproduction.
- No-slot and untracked/stale-source branches physically add items; risk is isolated to the strict-transfer failure branch.
- Detailed audit and candidate recovery behavior: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production edits/runtime tests.


## 28. Transfer policy model update — Lost Inventory copy failure — 2026-11-27

- Python transfer-policy model expanded to **15 tests PASS**. It now explicitly models the current Lost Inventory copy identity-failure path (physical destination rollback, false return, source lifecycle replacement) and candidate retain-untracked fallback.
- ZIP `ItemManager_TransferPolicy_Model_2026-11-27.zip`, SHA `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`; ZIP integrity PASS.
- This is a policy model only, not a game reproduction. No production changes or runtime tests.


## 29. ItemManager Owner Binding/rebind audit — 2026-11-27

- Exact source Registry semantics verified: `bindItems` migrates RAW records to the requested canonical OwnerToken, then unconditionally overwrites the object binding. Existing canonical records under a previous token are not migrated. Rebind can orphan old records; no production caller demonstrably changes a live object owner in this audit.
- Caller families reviewed: Hero, Companion, map/world containers, Ground Loot, Lost Inventory, Hero purge, New Game lifecycle. Map/world containers have explicit mismatch guard. Ground Loot unbinds on destroy. Lost Inventory helper avoids rebinding already canonical objects.
- Owner Binding Python model: **12 tests PASS**, ZIP integrity PASS, SHA `ec9103df5bf0d2dfb661de7a945f6b95274d5c8c21e80392d341f5e0e0ee6c8a`. Model-only.
- Details: [Owner Binding and Rebind Audit](audits/ITEMMANAGER_OWNER_BINDING_REBIND_2026-11-27.md). No production changes/runtime tests.


## 30. ItemManager legacy-save load stale-state risk — 2026-11-27

- Serializer load replaces global GameData, completes game/level load, then ItemManagerSaveBridge.afterLoad calls restore before binding Party/Hero/Ground Loot.
- Exact restore(null) and unknown-version branches return without clearing ItemStatusManager owners or resetting nextInstanceId. Valid v1 restore does clear/reconstruct state.
- Static risk: loading a legacy save after a modded save in the same process can retain previous canonical records. Same owner/slot/itemId may reuse old InstanceId/statuses; previous companions may remain in static owners. Runtime reproduction not performed.
- Python model: **10 PASS**, ZIP integrity PASS, SHA `2a6e6a8cb6cae5025bb46ec9bf2ea5f9f661894c539bb857fd6af4c8560ae8f3`. Detailed audit: [Legacy Load Stale State](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md). No production edits/runtime tests.


## 31. ItemManager save snapshot lifecycle follow-up — 2026-11-27

- Save path exact order: SaveGameData construction/field assignment → beforeSave (Hero sync, Party bind, capture, itemManagerData assignment) → Json.prettyPrint. Load path: restore snapshot → bind Party → Hero sync → Ground Loot level bind.
- Capture stores live statuses HashMap references. Synchronous Serializer prettyPrint immediately follows capture and no intervening ItemManager mutation call was found; concurrent mutation remains unverified, not a demonstrated defect.
- Added to [Legacy Load Stale State Audit](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md). No production edits/runtime tests.


## 32. ItemManager Lifecycle State Matrix — 2026-11-27

- Exact Save/Load/New Game order reviewed. Valid restore clears/rebuilds canonical owners and counter but retains Registry token cache/object bindings. Null/legacy and unknown-version restore preserve owners and counter while clearing seed cache.
- New Game performs separate M, R, S resets, then Hero sync, then GameLevelData.k() GroundLoot reset. Static interleaving between M reset and R reset can leave a record after bindings are cleared; no runtime concurrency reproduction.
- Valid restore can retain weak bindings from old physical objects; stable OwnerToken cache is reused. Potential stale old-object access to newly restored owner records if old objects remain reachable; no runtime reproduction.
- Lifecycle model: **12 PASS**, ZIP integrity PASS, SHA `8cd83b5af32aafdd373923e2bf182634e1e95f1141cc1d1c244e386682cefad`.
- Detailed audit: [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/runtime tests.


## 33. Same-process save-slot load caller confirmation — 2026-11-27

- Serializer load has multiple UI callers: main Load menu callback, confirmation dialog callback, and Save/Load UI direct branches. Inspected caller branches do not reset ItemStatusManager/Registry before load.
- Same-process loading a legacy/null ItemManagerData save after modded ItemManager state is populated is therefore source-supported by UI flow. Conditional stale record reuse remains static/unreproduced.
- Caller note added to [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/runtime tests.


## 34. Ground Loot and location reset lifecycle follow-up — 2026-11-27

Exact source re-opened in `EK ENB 3.0_src(5).zip` (SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`):

- `GroundLootBridge.resetAll()` delegates to `ItemOwnerRegistry.clearOwnerType("GROUND_LOOT")`. That method clears matching canonical ItemStatusManager owner records, Registry token entries and all weak object bindings of the type; other owner types remain intact.
- `GameLevelData.C()` resets Ground Loot identity then sets level-local `lastID=1`. Callers: GameLevel initialization and map respawn.
- `GameLevelData.k()` resets Ground Loot before clearing level entity/container lists. It is called by New Game and level reset/cleanup paths. It does not reset `lastID` or global `nextInstanceId`.
- New Game performs M→R→S resets separately, then later invokes `k()`; the latter Ground Loot cleanup is redundant after the full Registry reset but preserves level lifecycle behavior.
- Ground Loot ID reuse after reset is protected by owner-type cleanup: rebinding the reused key creates a new token with no previous record.

Model archive: `ItemManager_LifecycleReset_Model_2026-11-27.zip`, SHA `108a087e53a6f671d65cecc9a3eaa8025bc949958403aaa578212d58713717cc`; ZIP integrity PASS; **13 checks PASS**. Model only, no Android runtime reproduction.

Detailed audit: [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production patch, DEX conversion, APK build or runtime test.

**Next:** continue auditing object lifecycle boundaries (NPC/companion replacement and container recreation), then finalize a lifecycle reset contract for Java Core. Do not implement a combined reset until the R→M lock inversion is resolved.


## 35. Companion owner object lifecycle follow-up — 2026-11-27

- `Party.a(NPC)` rejects duplicate roster entries by `spawn_id`; a newly appended NPC is bound to ItemManager. Duplicate-ID candidate is not appended/bound.
- `CompanionOwnerBindingBridge.bindNpc` binds existing inventory and bag only; `bindParty` rebinds current roster during save/load preparation.
- `NPC.bag()` lazily creates an Items object. `NPCBagLootable` constructor binds and seeds the actual bag under COMPANION:<spawn_id>. Companion Grimoire `buildBag` binds before physical audit/slot traversal. Quickbar use binds the resolved live companion before use; `setSlotIndex` relies on its Grimoire UI caller path having already bound the bag.
- Party source review found add/lookup/active-companion operations, no direct companion-list removal operation. Removal outside Party was not exhaustively ruled out. No live rebind or bag replacement path demonstrated.
- Old object weak bindings can coexist with replacement objects sharing spawn_id; physical companion resolver searches the live Party roster. No runtime stale-object scenario reproduced.
- Details appended to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). Static-only, no production edits/build/runtime tests.


## 36. Lifecycle lock contract refinement — 2026-11-27

- Newly re-opened exact `ContainerIdentitySeed.seed`: static synchronized on S and holds S while calling Registry resolveOwner (R), then Manager getInstanceId (M). R and M are sequential, but S spans both. `clearSeeded` also uses S.- Therefore combined reset M→R→S would create S→M/M→S inversion if seed remains unchanged. Candidate contract refined: canonical M first; Registry M→R; seed M→R/state seeding then brief S cache bookkeeping; never S→M/R. Trace, Persistence and Migration must not hold independent monitors over canonical-state operations.
- Lock graph model: `ItemManager_LifecycleLockContract_Model_2026-11-27.zip`, SHA `82e758692d0f205d45f7ddf428d911746851ff7c9d4a35c3d31346bfc5732d46`; integrity PASS, **12 checks PASS**. Graph-only model, not runtime proof.
- Details: [Exact lock/API audit](audits/ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md) and [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes.
**Next:** model the combined M/R/S reset and seed-once behavior together with two-phase Registry cleanup before proposing code.

## 37. Main-menu transition ItemManager reset gap — 2026-11-27
- MainMenuScreen show calls `GameLevelData.E()` then `GameData.N()`. These clear static game/level pointers but do not call ItemStatusManager reset, Registry reset, GroundLoot reset or ContainerSeed clear. Scan of the MainMenuScreen class found no direct ItemManager reset references.
- Canonical ItemStatusManager records/counter, Registry OwnerToken cache and seed cache therefore survive until another lifecycle path resets/restores them. Weak physical object bindings may GC; canonical owner records/tokens do not automatically disappear with the physical objects.
- Main-menu Load is a source-supported same-process path. Valid ItemManager v1 restore clears/rebuilds canonical state; New Game resets; legacy/null/unknown restore leaves prior canonical state, strengthening the previously identified conditional stale-state reuse risk.- Exact detail appended to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). Static-only; no runtime stale reuse reproduced, no production changes.

## 38. Candidate clean ItemManager state before every Load — 2026-11-27

- Proposed policy: before any ItemManagerData version/null branch, clear canonical records/counter, Registry OwnerToken cache/object bindings and ContainerSeed cache. Valid current-version snapshot then rebuilds state/counter; null/legacy and unknown leave clean baseline rather than prior static data.- Main Menu transition does not reset ItemManager; Load UI is same-process, so legacy/null contamination is reachable by source-supported UI flow.
- Candidate policy model: `ItemManager_LoadResetPolicy_Model_2026-11-27.zip`, SHA `22a902d723284c83da94f9df566091857cf7d75bae880713b01c08e16681846d`; ZIP PASS, **17 checks PASS**.
- Residual: retained old physical object can be passed to direct bind after reset and rebind to the same stable owner key/current token; generation rejection is not present. Reset-only policy is not a complete stale-object guard. Static model only; no runtime reproduction or production change.- Details: [Legacy Load audit](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md) and [Lifecycle Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md).

## 39. Owner-specific stale-object binding coverage — 2026-11-27

- Binding guard matrix added to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md): Hero/Companion/MapContainer/WorldContainer/GroundLoot/Lost Inventory stable-key paths and whether current-object membership is checked.- Ground Loot risk: `ownerId` derives current CurrentLevel + old Loot.uniqueID. `GameLevelData.C()` clears Ground Loot owner type and resets level-local ID to 1. `bindLoot` has no current-loot-list membership check. A retained old Loot passed after reset could share token with a new Loot using a reused ID; physical resolution is generic Registry lookup. Conditional static risk; no runtime reproduction.
- Normal inspected callers bind after current-list insertion, current-level bind, or current destination transfer/merge. No stale old Loot caller demonstrated.
- Candidate guard: owner-specific live membership validation at bridge boundaries, not generic Registry; validate Hero current GameData, Companion current roster, map/world current containers, Ground Loot current list, Lost Inventory current fields/captured recovery objects.- No production changes/build/runtime tests.


## 40. Ground Loot stale-binding collision model — 2026-11-27

- Model ZIP: `ItemManager_GroundLootStaleBind_Model_2026-11-27.zip`, SHA `01962de980725f94058926d71ec40627cc20a8cfdad48d0d8e6d8667d54bf2ac`; ZIP PASS; **8 checks PASS**.
- Simulates Ground Loot owner key `CurrentLevel:uniqueID`, `GameLevelData.C()` owner cleanup + lastID reset, then new Loot and conditional stale old Loot binding. Both physical objects can share token; generic Registry bound-object resolution can be ambiguous. Current-list membership guard rejects stale object in model.
- No source callsite passing old Loot after reset was demonstrated. Conditional static risk, not runtime reproduced. Details in [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md).


## 41. Live-membership validator API availability — 2026-11-27

- Exact existing read-only APIs: `GameData.O()` current global GameData; `Party.b(String)` NPC by spawn_id; `GameLevelData.r()` current MapContainer list; `GameLevelData.t()` current Loot list. These can validate object identity without creating state.
- `GameData.d(String)` WorldContainer is lookup-or-create and creates/inserts on miss. It is not a safe validator. The backing `worldContainers` list is private; a read-only helper is needed for stale-object validation.
- Lost Inventory current fields are `GameData.lostBackpack` and `lostEquipment`; recovery bridges capture old objects, so guard must allow explicitly captured recovery transaction objects.
- Detailed API matrix appended to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/runtime tests.


## 42. Integrated lifecycle coordinator candidate model — 2026-11-27

- Model ZIP: `ItemManager_LifecycleCoordinator_Model_2026-11-27.zip`, SHA `cb49dfddc7ee6bb27a1b3410149e67ce135e89ef417b3b9d92ad60513ab439b0`; ZIP PASS; **24 checks PASS**.
- Combines candidate M-first reset, clean load/New Game baseline, generation/token freshness, owner-specific live membership validation, Map/World/Companion seed semantics, Ground Loot reset/ID reuse, stackable skip and shared-owner cleanup.
- Model assumes bridges supply current-membership evidence; WorldContainer requires a read-only helper. Does not model Java monitor/Android scheduling, WeakHashMap, DEX/Smali or runtime.
- Details in [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes.


## 43. Java-to-DEX integration readiness — 2026-11-27

- Current source already has Java-backed helpers under `smali_classes2`: ForgeUpgradeState/ItemStatusAccess/ForgeItemStatusAdapter and ItemManager Move/Clear/Swap adapters; root Smali calls them. Cross-dex integration precedent is source-confirmed.
- Verified IMJ8 v2 ZIP `ItemManager_TransactionCore_IMJ8_Prototype_v2_SwapSafety_verified.zip`, SHA `b9088ba31dec1b8bbffc1706ac96e48d174177ad35c469a054748ff5655079fa`; compile/lint PASS with compile-only stub; **307 checks PASS**, including 250 deterministic swap scenarios. Stub must not enter APK.
- Container has JDK21 but no D8/DX/Smali/Baksmali/Apktool. Java-to-DEX/disassembly cannot be performed here. Exact user toolchain used for existing Forge port is not documented/recovered.
- Production integration remains deferred until lifecycle M-first contract, clean Load reset, owner membership guards, cleanup/seed races and swap semantics are accepted.
- Details: [Java-to-DEX readiness audit](audits/ITEMMANAGER_JAVA_TO_DEX_READINESS_2026-11-27.md). No production changes/build/runtime tests.


## 44. Cold-start package generated — 2026-11-27

- Local handoff archive: `ItemManager_ColdStart_2026-11-27.zip`, SHA-256 `2073ee73e93ff9105c2febbb9c9908ec9fa57f28ff8f1fee045d36a7d4472bba`; ZIP integrity PASS; 5.6 MB.
- Contains README_START, exact current source archive, verified IMJ8 v2 prototype, and the lifecycle/lock/legacy-load/owner-binding/physical-reconciliation/transfer policy model archives needed to resume without relying on this dialogue.
- It is a research handoff archive, not a production patch. No APK or proprietary game assets beyond the user-supplied Smali source archive.



## 45. Lifecycle lock contract + concurrency model — 2026-11-27

- Exact-source lock/API contract audit created: [Lifecycle Lock Contract](audits/ITEMMANAGER_LIFECYCLE_LOCK_CONTRACT_2026-11-27.md). It maps M/R/T/Mi/P/S monitors, source-supported cycles, proposed M-first order, cleanup detachment, seed/cache synchronization, persistence, reset and owner-membership requirements.
- New model ZIP: `ItemManager_LifecycleConcurrency_Model_2026-11-27.zip`; SHA-256 `ae5e7eea73263ec2aaf89b937c01718cb8eb866b222f2c9b3baf7cbd3febac28`; ZIP integrity PASS.
- Java compile/lint PASS. **28 deterministic assertions PASS**; 6-worker stress ran 3,000 operations plus invariant PASS. Delayed cleanup race confirmed old-token cleanup does not erase new same-key token. Repeated five runs PASS.
- Model only. No production code, DEX/APK build or runtime testing.
- Next: map exact production caller families to the candidate coordinator/owner-validation contract; identify hooks that can enforce membership without rejecting valid creation/load/transfer paths; then prepare implementation files only after this matrix is complete.


## Refreshed cold-start package — 2026-11-27

- Archive rebuilt to include lifecycle lock/concurrency model and updated README_START.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`.
- ZIP integrity PASS.



## 46. Owner membership caller matrix — 2026-11-27

- Exact source caller-family matrix created: [Owner Membership Caller Matrix](audits/ITEMMANAGER_OWNER_MEMBERSHIP_CALLER_MATRIX_2026-11-27.md), covering Hero, Companion, MapContainer, WorldContainer, GroundLoot and Lost Inventory direct bindings/transaction callers.
- Newly important Ground Loot exception: `GameLevelData.D()` constructs a fresh merge destination Loot and merges source loots through `GroundLootBridge.mergeSlot` before destination is inserted into current `loots`. A current-list guard would reject it. `GameObject` constructor allocates uniqueID before insertion. Proposed explicit constructor-scoped fresh-destination binding exception; ordinary binding remains current-list validated. Cleanup/unbind must not require list membership.
- Owner membership model: `ItemManager_OwnerMembershipGuard_Model_2026-11-27.zip`, SHA `b7a8022a64b507f9f3cc41fb6a25dd76fd0965c40607db63146f41164acb8797`, integrity PASS, **32 deterministic checks PASS**.
- No production edits/build/runtime tests. Next: decide bridge API shape, then draft patch plan with exact callsite hooks and regressions.


## Cold-start package refreshed with owner-membership model — 2026-11-27

- Added `ItemManager_OwnerMembershipGuard_Model_2026-11-27.zip` (32 checks) and refreshed lifecycle concurrency model archive.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.



## 47. Lifecycle/owner bridge implementation plan — 2026-11-27

- Plan created: [Lifecycle Bridge Implementation Plan](audits/ITEMMANAGER_LIFECYCLE_BRIDGE_IMPLEMENTATION_PLAN_2026-11-27.md). It stages lock contract, Registry cleanup/migration, lifecycle coordinator, owner-specific validators, exact caller groups, snapshot/load semantics and regression tests.
- Notable owner-validation APIs needed: safe current GameData identity check (avoid lazy getter side effect); current Party identity lookup; MapContainer and GroundLoot list identity; read-only WorldContainer membership helper; bounded Lost Inventory capture context.
- Ground Loot merge constructor remains an explicit exception: freshly constructed destination has uniqueID before insertion and merges current-list sources before list insertion. Ordinary bind must still require current list; cleanup is membership-exempt.
- No production changes. Next: hook-by-hook patch checklist with exact methods and guard contracts, then decide targeted read-only helpers in GameData/GameLevelData.


## Cold-start archive refreshed with offline docs — 2026-11-27

- Added offline copies of the Lifecycle Bridge Implementation Plan and Owner Membership Caller Matrix.
- Archive SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; ZIP integrity PASS.



## 48. Exact lifecycle patch hook checklist — 2026-11-27

- Created [Lifecycle Patch Hook Checklist](audits/ITEMMANAGER_LIFECYCLE_PATCH_HOOK_CHECKLIST_2026-11-27.md): exact current methods for reset/load/save, Registry cleanup, Migration, Seed, Trace, owner binding and transfer families.
- Hook order verified for New Game: GameData resets M/R/S separately, then constructs current Hero and later calls GameLevelData.k() Ground Loot cleanup. Keep latter semantics; coordinator reset can make it idempotent but do not remove without caller review.
- Load: Serializer installs loaded GameData/Level, then afterLoad restores ItemManager and binds Party/Hero/GroundLoot. Candidate clean reset belongs inside restore before version branch; separate pre-JSON reset is not needed and could discard save state.
- Next: turn checklist into patch sequence, starting with lock-safe Registry cleanup and lifecycle coordinator. No production edits/build/runtime tests.


## Cold-start archive refreshed with lock contract and hook checklist — 2026-11-27

- Added offline copies of exact-source Lifecycle Lock Contract and Patch Hook Checklist.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.



## 49. Atomic implementation bundle sequence — 2026-11-27

- Created [Implementation Bundle Sequence](audits/ITEMMANAGER_IMPLEMENTATION_BUNDLE_SEQUENCE_2026-11-27.md): Bundle A lock-safe canonical foundation (all-or-nothing); Bundle B clean lifecycle boundary; Bundle C owner membership validators; Bundle D IMJ8 Core integration after A–C and Swap semantics.
- Bundle A cannot be partially deployed because Registry, Migration, Seed, Persistence and Trace lock domains interact. Diagnostics reading canonical state also require snapshot review.
- Bundle D is blocked by missing D8/DX/Smali/Baksmali/Apktool in this environment. No production changes/build/runtime tests.


## Cold-start package refreshed with implementation bundle sequence — 2026-11-27

- Added offline bundle sequence document (A–D, all-or-nothing lock foundation and toolchain gate).
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.



## 50. Canonical diagnostic reader audit — 2026-11-27

- New audit: [Canonical Diagnostic Readers](audits/ITEMMANAGER_CANONICAL_DIAGNOSTIC_READERS_2026-11-27.md). Direct readers enumerated: Persistence, Migration, LifecycleDiagnostic, MigrationDiagnostic, TraceDiagnostic, classes2 Move/Swap adapters and ForgeTooltipDiagnostic.
- New precise issue: `ItemManagerLifecycleDiagnostic.dump` is unsynchronized and reads nextInstanceId, Registry maps, canonical owners/records/statuses and physical Items; callers include Main Menu, LoadGame and restore. It can observe mixed state or race map iteration.
- `ItemOwnerMigrationDiagnostic.dump` runs under Mi but Mi does not protect canonical Manager writers. `Trace.logSlot` holds T while resolving Registry; called from synchronized and non-synchronized paths. Move/Swap adapters are safe under current synchronized Manager callers.
- Candidate: deep detached canonical snapshot under M; Registry snapshot M→R; physical evidence after locks; diagnostic logging/file I/O after release. No production changes/build/runtime tests.


## Cold-start archive refreshed with diagnostic reader audit — 2026-11-27

- Added offline canonical diagnostic reader audit.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.


## 51. Bundle A exact lock patch design — 2026-11-27

- New audit: `audits/ITEMMANAGER_BUNDLE_A_EXACT_LOCK_PATCH_DESIGN_2026-11-27.md`.
- File-by-file design: Registry bind under M→R; two-phase exact-token cleanup; Migration under M without Mi; seed cache under M; Persistence detached capture/deep-copy statuses and clean baseline restore; Trace no T→R; diagnostic snapshots/logging after lock release.
- Bundle A acceptance gates enumerated. No production changes/build/runtime tests. Partial Bundle A is explicitly unsafe.
- GitHub commits: audit `0bd3b1c33f1beecae8914d8916cdecd161db5d03`, audit index `5ff307f5ce613491966b625e25ca2e8e915651c8`, status `903f39d047f81dce5efa872f2e574455c4270135`.


## 53. Bundle A facade/monitor mechanics — 2026-11-27

- Exact source baseline re-inspected: `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
- New audit `audits/ITEMMANAGER_BUNDLE_A_FACADE_MONITOR_MECHANICS_2026-11-27.md` documents practical Manager facade strategy, exact public descriptors and caller counts: Registry bindItems 26, migration 1, persistence capture/restore 1 each, seed 3, trace logSlot 86.
- Candidate Manager synchronized facade establishes M→R without hand-written monitor-enter/exit. Registry internals bind/detach only; migration under M after R release. Persistence and Seed use M wrappers. Trace snapshot under M then output after all locks.
- No production Smali changes/build/runtime tests. Bundle A still atomic.


## 54. Cleanup API semantics correction — 2026-11-27

- Exact source/caller re-read corrected Bundle A cleanup plan. `clearOwner` removes owner map + canonical records but preserves `Items→OwnerToken` bindings; LostInventory onLoseBegin retains old Items references after calling it.
- `unbindItems` removes only requested binding; canonical records and owner map are removed only if no other binding to exact Token remains. `clearOwnerType` clears owner-map tokens of the type and removes all matching-type bindings, including binding tokens absent from owners map.
- New audit `audits/ITEMMANAGER_CLEANUP_SOURCE_SEMANTICS_CORRECTION_2026-11-27.md`. Do not unify cleanup APIs into one identical detach behavior. Source-derived correction; no production patch/build/runtime test.


## 55. Cleanup semantics model — 2026-11-27

- Model archive: `ItemManager_CleanupSemantics_Model_2026-11-27.zip`; SHA-256 `fba3d015e77ef33ba2d9ad3a02fd430180d0c55868def1b7c266587bb06d98ee`; ZIP integrity PASS; 43 deterministic checks PASS.
- Tested source-preserving semantics: clearOwner leaves Items bindings; shared unbind preserves canonical state; last unbind clears exact owner; clearOwnerType clears canonical owner-map tokens and detaches all type bindings; delayed old token cleanup preserves fresh same-key owner.
- Model only. No production Smali/build/runtime tests.


## 56. TraceDiagnostic concurrency audit — 2026-11-27

- Audit `audits/ITEMMANAGER_TRACE_DIAGNOSTIC_CONCURRENCY_2026-11-27.md`: Trace uses global active operation state; synchronized but not thread-owned, so concurrent operations could be misgrouped. Actual parallel caller behavior unproven.
- `logSlot` holds T while resolving Registry and reading canonical/physical state, then performs file output; `snapshotItems` loops 20 slots; writer is unsynchronized. Candidate detached snapshot/state-only T and output after lock release.
- No production changes/build/runtime tests.

## 57. ForgeTooltipDiagnostic caller verification — 2026-11-27

- Exact descriptor scan: zero direct current-baseline callsites for `ForgeTooltipDiagnostic.logSelection`. Method internally has F→R/M access but is dormant; not an active source-supported lock edge. Low-priority diagnostic review.

## 58. Direct canonical reader caller verification — 2026-11-27

- Source-wide scan: 19 methods reference canonical owners; 6 reference nextInstanceId. External readers are Persistence, Migration, LifecycleDiagnostic, MigrationDiagnostic, TraceDiagnostic, and classes2 Move/Swap adapters.- `getRecord` has 9 callers, all synchronized ItemStatusManager methods. Move/Swap adapters each have one callsite from synchronized Manager transaction methods; already under M. No extra adapter lock injection planned.


## 59. Diagnostic I/O lock scope — 2026-11-27
- VerifyDiagnostic.probe runs under Registry R in bindItems; one-time reflection + file logging. Candidate move outside M/R.
- Source scan: ItemStatusManager 12 synchronized methods log, Registry 4, Seed 1, Persistence 2, Trace 4. Bundle A focuses lock inversion/live canonical traversal; boundary marker I/O under M may remain as temporary latency risk, not lock-order edge.

## 60. Bundle A facade API map — 2026-11-27

- New audit `audits/ITEMMANAGER_BUNDLE_A_FACADE_API_MAP_2026-11-27.md`: proposed static synchronized Manager facade methods and Registry internal locked API; preserves existing public descriptors. Cleanup semantics correction incorporated. New Game atomicity remains Bundle B. Design-only.
## ItemManager Bundle A facade caller review — 2026-11-27

- Exact caller scan against `EK ENB 3.0_src(5).zip` (SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`): direct `bindItems`, `clearOwner`, `unbindItems`, `clearOwnerType` callsites have no synchronized declaration and no explicit `monitor-enter` before these API calls. Runtime thread context remains unknown.- Reentrant API paths reviewed: bind/migration; clearOwner preserving Items binding; shared-token unbind; clearOwnerType including orphan bindings; reset.
- Deterministic model ZIP: `ItemManager_BundleA_Facade_Model_2026-11-27.zip`, SHA `4c1c70e33cdff41ba5adaffb1dd4feba6566b5d6ca5e1447f1d85c191e7f0ff5`; ZIP PASS; `PASS checks=21`. Model only.
- Audit: [Facade Caller Review](audits/ITEMMANAGER_BUNDLE_A_FACADE_CALLER_REVIEW_V2_2026-11-27.md). Proposed order refined: Manager M facade first; Registry internal methods R-only and return detached data; Migration/Seed canonical work under M; Persistence canonical capture/restore under M; Trace/diagnostics snapshot then output.
- No production Smali changes, DEX/APK build, or runtime test.
## ItemManager Bundle A register budget and diagnostic scope — 2026-11-27

- Source-derived inventory of existing locals/method sizes and proposed facade register budgets: [Register Budget Review](audits/ITEMMANAGER_BUNDLE_A_REGISTER_BUDGET_REVIEW_2026-11-27.md). Budgets are planning estimates, not assembled code.- Bind path scope refined: current bind runs Verify probe, owner resolution, Migration diagnostics and binding insertion under R; candidate M facade enters, R binds, R releases, M-only migration then detached diagnostics after M release.
- Register rules: invoke >5 words requires `/range` or smaller descriptor; high literals not `const/4`; preserve p-register values; wide pairs counted; Python verify descriptors/labels/branches/registers.
- Design only. No production changes, Smali assembly, DEX/APK build or runtime tests.
## ItemManager Bundle A exception/commit-order review — 2026-11-27

- Exact source ordering preserved in facade design: bind migration before Items binding install; clearOwner canonical clear before owner-key removal and preserves bindings; unbind detaches requested binding before last-token clear; clearOwnerType clears canonical and removes owner key per token, then detaches all type bindings including orphan tokens.
- Injected-failure model: `ItemManager_BundleA_ExceptionSemantics_Model_2026-11-27.zip`, SHA `e7bca8972859bda37602fa8d5a6df9eee0828d692d97d894323b311868190944`; ZIP PASS; `PASS checks=9`. Abstract model only.- Audit: [Exception Semantics Review](audits/ITEMMANAGER_BUNDLE_A_EXCEPTION_SEMANTICS_REVIEW_2026-11-27.md). Bulk detach before canonical clear would change exception/failure states and is rejected.
- No production changes, Smali assembly, DEX/APK build or runtime test.

## ItemManager bindItems return contract — 2026-11-27

- 26 direct callsites; five consume OwnerToken/null return and 21 ignore it. Consuming callsites: GrimoireGearV5.refresh, ShopSaleItemRecordBridge.removeSoldItem, ContainerToHeroTransferBridge.begin, TakeAllIdentityTransfer.onBackpackNewSlot, RewardItemIdentityBridge.onRewardAdded.
- Public descriptor, exact returned token and null gating are mandatory; all 26 callsites must remain valid after facade conversion. See [Facade Caller Review](audits/ITEMMANAGER_BUNDLE_A_FACADE_CALLER_REVIEW_V2_2026-11-27.md).
- No production changes/build/runtime tests.

## ItemManager Bundle A Facade Implementation Blueprint #1 — 2026-11-27

- Added source-specific implementation blueprint: [Facade Implementation Blueprint #1](audits/ITEMMANAGER_BUNDLE_A_FACADE_IMPLEMENTATION_BLUEPRINT_1_2026-11-27.md).
- Public Registry methods become unsynchronized forwarding wrappers; Manager M facade owns orchestration. Registry internal methods are R-only and never call Manager while R is held.
- Bind order is mandatory: resolve under R → release R → migrate under M → install Items binding under R. This preserves failure behavior and token/null return contract.
- Cleanup order is source-semantics preserving: clearOwner canonical clear before exact-key removal while retaining bindings; unbind detaches requested binding before shared-token test and last-token clear; clearOwnerType clears/removes per token, then detaches all type bindings including orphan tokens.
- Migration canonical mutation is M-only; Seed uses M→S; Persistence canonical capture/restore moves to M; Trace snapshots canonical data before short T state access and writes outside locks.
- Verify probe/reflection, migration dumps, canonical diagnostics and Trace output move outside M/R/T where feasible. Existing public descriptors preserved.
- Acceptance gate: Python source checker for descriptors/registers/invoke words/labels/branches/wide pairs; user Apktool build; then runtime tests. No production changes/build/runtime tests yet.

## ItemManager Bundle A public read facade correction — 2026-11-27

- Exact source caller scan: `getOwner` 2 calls; `resolveOwner` 26; `findBoundObject` 1.
- Two-phase cleanup creates observable intermediate states for R-only readers. Public read APIs must also route M-first: proposed Manager `getRegistryOwner`, `resolveRegistryOwner`, `findRegistryBoundObject` facades. Registry public read descriptors remain but become unsynchronized forwarding wrappers; internals remain R-only.
- Model: `ItemManager_BundleA_ReadFacade_Model_2026-11-27.zip`, SHA-256 `0f4b8e66c2e6b0a933e8aa467e82b9b9709d0c3f92596702aa14f340d962ea13`; ZIP PASS; `PASS checks=14`. Model-only.
- Dormant caveat: ForgeTooltipDiagnostic has zero direct callsites but is synchronized and will create a potential F→M edge if activated; redesign its broad monitor before adding a caller. Trace is planned non-synchronized before M reads.
- Audit: [Public Read Facade Audit](audits/ITEMMANAGER_BUNDLE_A_PUBLIC_READ_FACADE_AUDIT_2026-11-27.md). No production changes/build/runtime tests.

## Public Registry read facade semantics correction — 2026-11-27

- `getOwner(String,String)` is lookup-or-create, not a pure read. M-first facade must preserve stable OwnerToken creation/reuse. The read facade model includes this identity assertion; current result `PASS checks=14`.

## ItemManager Bundle A Trace detached snapshot API — 2026-11-27

- Exact `logSlot` field schema documented: operation ID/stage/time, owner identity/type/id or RAW/NULL, object identity/class, slot/caller physical ID, bag physical ID/units, canonical record itemId/instanceId or NONE.
- Proposed Manager detached snapshot under M→R; no live token/Items/ItemRecord/status refs. Short T-only operation-state snapshot, physical read/format/output after locks. `logSlot` non-synchronized.
- Remaining caveat: caller may already hold M across diagnostic output; this does not remove caller's lock. Global Trace operation grouping remains not thread-owned.
- Audit: [Trace Snapshot API](audits/ITEMMANAGER_BUNDLE_A_TRACE_SNAPSHOT_API_2026-11-27.md). No production changes/build/runtime tests.

## Public Registry read caller monitor-context scan — 2026-11-27

- `getOwner`: 2/2 direct callers are synchronized wrappers (bindItems and Persistence.restore); both become non-synchronized wrappers routing to M.
- `resolveOwner`: 26 direct callers; 12 synchronized ItemStatusManager M callers (reentrant), 14 with no explicit monitor. No `monitor-enter` in direct callers.
- Seed `seed` (S) and Trace `logSlot` (T) synchronized callers will become non-synchronized wrappers; ForgeTooltipDiagnostic (F) is dormant, zero callsites, and must be redesigned before activation.
- `findBoundObject`: 1 caller, PhysicalResolver, no monitor.
- Source scan confirms caller monitor conversion is feasible; runtime thread ownership remains unknown.

## ItemManager Bundle A Registry API split v2 — 2026-11-27

- Public Registry descriptors preserved; public methods become unsynchronized wrappers to static synchronized M facades. Registry internal methods are R-only and never call M.
- Exact internal descriptor map added in audit `ITEMMANAGER_BUNDLE_A_REGISTRY_API_SPLIT_V2_2026-11-27.md`.
- `getOwner` lookup-or-create; `clearOwner` uses lookup-only helper. Bind order: token lookup/create under R, M-only migration, then binding install under R. Public reads also M-first.
- Cleanup partial/failure semantics retained. `unbindItems` internal returns token only when valid and last exact-token binding; `clearOwnerType` snapshots tokens and clears/removes each before final type-binding detach.
- No production changes/build/runtime tests.

## ItemManager Bundle A LifecycleDiagnostic detached snapshot — 2026-11-27

- Direct Registry field scan: external direct traversal of owners/itemsOwners is only ItemManagerLifecycleDiagnostic.dump; unsynchronized. Registry methods otherwise own map access.
- Diagnostic schema: counts/counter, owner token key/identity, Items binding identity/class/token, physical bag slots, canonical owner/record/status data.
- Proposed detached M→R snapshot deep-copies record/status values and uses temporary strong Items worklist for post-lock physical sampling. No ItemRecord/ItemStatus/OwnerToken references retained. Existing caller may hold M across output; diagnostic I/O-under-M latency risk.
- Model: `ItemManager_BundleA_LifecycleDiagnosticSnapshot_Model_2026-11-27.zip`, SHA-256 `e6a6409c74eedeca2f5de7e40959ff0d34f539422be9f55ca2ef1dd81aca95a1`; ZIP PASS; `PASS checks=12`, model-only.
- Audit: [LifecycleDiagnostic Snapshot](audits/ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_SNAPSHOT_2026-11-27.md). No production changes/build/runtime tests.

## ItemManager Bundle A final lock coverage matrix — 2026-11-27

- Exact direct scan: ItemStatusManager.owners 19 methods; nextInstanceId 6. External canonical domains: Persistence (P), Migration (Mi), LifecycleDiagnostic (unsynchronized), MigrationDiagnostic (called under Mi), TraceDiagnostic (T); classes2 Move/Swap adapters already execute under M.
- Registry owners/itemsOwners direct external access only LifecycleDiagnostic. After conversion, Registry class must own all direct Registry field accesses.
- Acceptance: canonical direct accesses M-owned except initialization; Registry public wrappers non-sync M-first; internals R-only; no P/Mi/S/T→M/R reverse edge. Audit: [Lock Coverage Matrix](audits/ITEMMANAGER_BUNDLE_A_LOCK_COVERAGE_MATRIX_2026-11-27.md).
- No production changes/build/runtime tests.


## Bundle A implementation checkpoint — 2026-11-27

**Implementation has begun; this is no longer audit-only.** Local checkpoint changed seven Smali files:
- ItemStatusManager
- ItemOwnerRegistry
- ItemOwnerMigration
- ContainerIdentitySeed
- ItemManagerPersistence
- ItemManagerLifecycleDiagnostic
- ItemManagerTraceDiagnostic

Public Registry read/bind/cleanup/reset facades are M-first. Migration no longer uses a separate Mi monitor; cleanup semantics are preserved with exact-token guards and shared-binding behavior. Seed and Persistence public APIs route through M. LifecycleDiagnostic and Trace logSlot are M-first wrappers. Persistence capture copies status HashMaps into detached RecordData snapshots.

Static checker v2: 85 targeted methods, 0 errors (registers, p-register bounds, invoke word counts, labels/branches, duplicate methods). Facade acceptance 32 checks PASS; cleanup model 12 checks PASS; ZIP integrity PASS. The earlier migration/persistence interleaving suite has 24 tests, but its capture-alias expectation needs updating for the new detached-copy behavior before rerunning as a full suite.

Checkpoint ZIP SHA-256: `28f9a84fdb3b5a77c68a670f3045666e3ffa6833a8e801e0f8e2afceb2a17160`. **Not installable and not a final Bundle A patch.** No Smali assembly, Apktool build, installation, or runtime tests have occurred.

Next: finish remaining Bundle A diagnostics/concurrency review and caller scan, then produce one final patch ZIP containing only changed Smali files. Do not revert to broad exploratory audits unless a concrete implementation blocker is found.


## Bundle A implementation checkpoint revision 2 — 2026-11-27

Checkpoint now contains eight changed Smali files, including removal of the dormant ForgeTooltipDiagnostic synchronized monitor. Static checker v2: 87 targeted methods, 0 errors. Facade acceptance 32 PASS; cleanup model 12 PASS; migration/persistence interleaving suite 24 tests PASS after updating the capture-status alias expectation to detached-copy behavior; internal helper caller matrix 16 entries / 0 mismatches; ZIP integrity PASS.

Checkpoint ZIP SHA-256: `19b83f22553ca8d0b12ec4cd6ed8f3e5b006eac453b9702f2d6eb1c95ed610c2`. This remains local implementation checkpoint, not installable/final Bundle A. No Smali assembly, APK build, install, or runtime test.


## Bundle A implementation checkpoint revision 3 — 2026-11-27

Correction: `clearOwner` now uses lookup-only Registry helper, preserving source semantics and preventing token creation for a missing owner. Static checker v3: 88 targeted methods, 0 errors (register bounds, p-registers, literal ranges, wide pairs, invoke word counts, labels/branches, duplicate methods). Facade acceptance 32 PASS; cleanup model 13 PASS; migration/persistence interleaving suite 24 PASS; internal helper caller matrix 17 entries / 0 mismatches; ZIP integrity PASS.

Checkpoint ZIP SHA-256: `00c8db808f3beeffcb3e4d9d3ba7ef0be06b135480f28ca54a74edc699d53e8c`. Still not installable/final Bundle A. No Smali assembly, APK build, installation, or runtime test.


## Bundle A implementation checkpoint revision 4 — 2026-11-27

Added M-gated OwnerMigrationDiagnostic, bringing the local patch checkpoint to nine changed Smali files. Static checker v3: 92 targeted methods, 0 errors. Facade acceptance 32 PASS; cleanup model 13 PASS; migration/persistence interleaving 24 PASS; internal helper caller matrix 18 entries / 0 mismatches. Public diagnostic callsite scan: LifecycleDiagnostic 8, Trace logSlot 86, OwnerMigrationDiagnostic 4 occurrences, all M-first. ZIP integrity PASS.

Checkpoint ZIP SHA-256: `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c`. Still not installable/final Bundle A. No Smali assembly, APK build, installation, or runtime tests.


## Bundle A candidate patch ready — 2026-11-27

The nine-file candidate patch is prepared for the user's Apktool build. ZIP SHA-256: `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c`. Static checker v3: 92 methods / 0 errors; candidate acceptance 31 PASS; cleanup model 13 PASS; migration/persistence model 24 PASS; internal helper caller matrix 18 / 0 mismatches; ZIP integrity PASS. Diagnostic file I/O/physical reads under M/T are accepted as a latency limitation for this candidate, not a reverse lock edge.

No Smali assembly, Apktool build, installation, or runtime test has been performed. Next is the user's build, then focused smoke tests; fix concrete build/runtime failures rather than reopening broad audits.


## Continuity correction — Bundle A reconstruction and combined scratch progress (2026-11-28)

**Important correction to the 2026-11-27 “candidate patch ready” entry above:** the referenced nine-file ZIP with SHA-256 `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c` was not available in the current working session or repository when resumed. Its existence/content was not verified; do not treat it as a recovered installable patch. The exact baseline archive `EK ENB 3.0_src(5).zip` (SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`) remains available and was used to reconstruct scratch prototypes from source.

Combined scratch v5 is now available locally: `ItemManager_BundleA_COMBINED_scratch_v5_20261128.zip`, 14 changed-only Smali entries, SHA-256 `93ffe5f65791f7fb7a519f997ea71a032c6bf2d8da324c88737e8740555e632e`. It combines Registry/Seed/Trace/Forge facades, Migration Manager routing, Persistence deep-copy and canonical Manager gate, LifecycleDiagnostic Manager gate, and classes2 Move/Swap adapter Manager gates. Static preflight: 185 changed-file methods; zero structural errors; zero internal invoke-resolution warnings; ZIP CRC passed. The scratch is **not installable/release-ready**. No Apktool assembly, APK build, installation or runtime test was performed. Persistence physical sampling/logging and LifecycleDiagnostic traversal/output remain inside M and still require detached snapshot/phase separation. OwnerMigrationDiagnostic and remaining canonical-field access paths require further review.

Recent audit checkpoints (2026-11-28):
- `ITEMMANAGER_BUNDLE_A_COMBINED_FACADE_PREFLIGHT_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_COMBINED_LOCK_ROUTE_MATRIX_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_PERSISTENCE_CANONICAL_MANAGER_GATE_PROTOTYPE_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_LIFECYCLE_MANAGER_GATE_PROTOTYPE_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_ADAPTER_CANONICAL_GATE_PROTOTYPE_2026-11-28.md`

Immediate continuation: audit every remaining direct read/write of Manager/Registry canonical fields against the combined overlay, finish detached Persistence/Lifecycle diagnostics, validate all call routes and exception semantics, then produce one integrated patch only after structural and lock-route checks. Keep historical candidate entries above as chronology; this correction supersedes their “patch available” assumption.


## Combined scratch v5 correction and v9 checkpoint — 2026-11-28

**Correction:** a source-backed internal invoke scan found a missing helper in combined v5: Persistence invoked `copyStatuses(HashMap)` but the helper body was not present. The earlier v5 “0 internal invoke warnings” claim was therefore incomplete; v5 is not a structurally complete integration.

Corrected combined scratch v9:
- Archive: `ItemManager_BundleA_COMBINED_scratch_v9_20261128.zip`
- 15 changed-only Smali files.
- SHA-256: `ab036365fbfaac0e2ff6ccd3ec385e52f361c4385b67a9528142cc256a2a0e39`.
- Restored verified deep-copy helper `copyStatuses(HashMap)`.
- Added M-gated `ItemOwnerMigrationDiagnostic.dump` compatibility route; core is package-private.
- Targeted checker: 94 methods / 0 errors, 1 expected missing target warning.
- Expanded overlay structural checker: 190 methods / 0 errors.
- Internal mod invoke resolution: 0 unresolved.
- ZIP CRC: PASS.
- No Apktool assembly/build/install/runtime test.

New audit: `audits/ITEMMANAGER_BUNDLE_A_COMBINED_V5_CORRECTION_V9_CHECKPOINT_2026-11-28.md`.

Remaining: detached Persistence physical validation/output; detached Lifecycle and OwnerMigration diagnostic snapshots; direct canonical-field and lock-route review. v9 remains scratch only.


## Canonical field coverage v9 — 2026-11-28

A direct field-reference scan of combined baseline+v9 overlay found: Manager owners 24 references; nextInstanceId 8; Registry owners 8; Registry itemsOwners 9. Runtime external paths are M-first through the reviewed facades; Manager private getRecord's nine callers are synchronized Manager methods. Registry/Seed/Migration/Persistence/Lifecycle/OwnerMigrationDiagnostic/adapter Core paths are facade-gated. Trace logSlotCore route is M->T; Trace begin/end/isOperationActive do not acquire M or traverse canonical maps in the audited methods.

Audit: `ITEMMANAGER_BUNDLE_A_CANONICAL_FIELD_ACCESS_COVERAGE_V9_2026-11-28.md`.

Remaining debt is explicit: Persistence physical sampling/logging and Lifecycle/OwnerMigrationDiagnostic live traversal/output still happen under M. These are interim gate-coherent routes, not detached snapshots. No build/runtime validation.


## Persistence two-phase capture model — 2026-11-28

A Python model compared old capture filtering with proposed Phase A detached-copy + Phase B physical validation. 500 random generated cases passed: identical include/skip decisions, output records and owner preservation, assuming physical resolver results remain stable between phases. This is model-only; no Smali split is implemented yet. Audit: `ITEMMANAGER_BUNDLE_A_PERSISTENCE_TWO_PHASE_CAPTURE_MODEL_2026-11-28.md`. Next: implement transient Work/Candidate DTOs in Smali and validate statically; keep live ItemRecord/ItemStatus/maps out of detached state.


## Persistence capture v11 three-phase scratch — 2026-11-28

Implemented a new scratch capture split in combined v11: Phase A detached canonical copy under M; Phase B physical validation outside M; Phase C synchronized canonical owner/record identity revalidation plus current status/counter refresh; Phase D diagnostic output outside M. Added transient CaptureWork/CaptureCandidate DTO classes. Removed OwnerData for tokens no longer canonical and rejects removed/replaced records. Physical state remains best-effort/non-atomic between B and C.

Artifact: `ItemManager_BundleA_COMBINED_scratch_v11_20261128.zip`, 17 changed-only Smali files, SHA-256 `c0428c1eca9551ce72aff6eaa0f36eac606badfba0b5fd98088417e780324eda`. Targeted checker 99 methods / 0 errors (one expected missing-file warning); expanded checker 197 methods / 0 errors; internal invoke resolution 0 unresolved; ZIP CRC PASS. Model tests: stable-state equivalence 500/500, canonical mutation revalidation 300/300. No Apktool assembly/build/install/runtime test. Audit: `ITEMMANAGER_BUNDLE_A_PERSISTENCE_THREE_PHASE_CAPTURE_V11_2026-11-28.md`.


## v11 Capture route/semantics audit — 2026-11-28

Verified direct routes: captureWorkCore only through M-synchronized captureWork facade; finalizeCaptureWorkCore only through M-synchronized finalization facade; finishCaptureWork only from Persistence capture after Phase A returns; logCaptureCandidate only inside finish after finalization. Model: stable 500/500, canonical mutation 300/300, owner removal/empty-owner 100/100. Phase B physical resolver fallback may briefly reacquire M through Registry; HERO/COMPANION bridge paths bypass fallback. Physical remains best-effort and can change between B and C. Audit: `ITEMMANAGER_BUNDLE_A_CAPTURE_V11_CALLSITE_SEMANTICS_2026-11-28.md`.


## LifecycleDiagnostic v11 overlay correction and next implementation target — 2026-11-28

The prior audit/model notes describe the intended detached snapshot API, but inspection of the actual combined v11 overlay shows that `ItemManagerLifecycleDiagnostic.dumpCore(String)` still traverses Registry and Manager live maps, reads physical Items slots, formats strings and writes diagnostics inside the synchronized Manager facade. This is coherent under M but can create substantial global lock latency. It is not yet a detached snapshot implementation. The detailed source-backed audit and implementation/validation plan are recorded in `docs/audits/ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_V11_IMPLEMENTATION_AUDIT_2026-11-28.md`. v11 remains scratch-only; no production edit/build/runtime test has been made for this lifecycle split.


## LifecycleDiagnostic output-detached scratch v12 — 2026-11-28

Implemented a conservative first split: `dump()` obtains detached diagnostic lines through synchronized Manager capture and performs `ItemStatusDebugLog.logText()` output after M is released. Record/status/owner identity data is formatted into strings; no live ItemRecord/ItemStatus references escape capture. Physical `Items.e(slot)` sampling and formatting still occur under M, so this is an interim reduction of lock-held I/O, not the fully detached physical snapshot. Artifact `ItemManager_BundleA_COMBINED_scratch_v12_20261128.zip`, SHA-256 `4fbe78df93a3c6ec7daa8203748381f37544b351959e5b89afac6a8603118d5e`; 2 Smali files + README; ZIP CRC PASS; Lifecycle 4 methods/0 register-label errors, Manager 49 methods/0 targeted register-label errors, Lifecycle invoke check 0 errors. No Smali assembly/APK build/install/runtime test. Audit: `ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_OUTPUT_DETACHED_V12_2026-11-28.md`.


## Lifecycle v12 final overlay preflight and patch-candidate gate — 2026-11-28

The exact v12 Lifecycle delta has now been overlaid onto the full baseline archive and passed Bundle A checker v2: 86 targeted methods, 0 errors, 0 warnings. Baseline and patch ZIP CRC passed; changed classes have no duplicate method descriptors; direct dump/capture/Manager route reviewed. Changed-only patch candidate: `ItemManager_BundleA_Lifecycle_v12_patch_candidate_20261128.zip` (README + exactly 2 changed Smali files). This is patch-candidate-ready for assembly/build, not a tested APK and not the full Bundle A release integration. No Smali assembly, Apktool build, installation or runtime test performed. Detailed audit: `ITEMMANAGER_BUNDLE_A_LIFECYCLE_V12_FINAL_OVERLAY_PREFLIGHT_2026-11-28.md`. Optional v13: move physical slot sampling outside M using transient worklist; not a blocker for v12 candidate.


## Integrated Bundle A patch candidate v12 — 2026-11-28

The integrated candidate now combines the 17 changed Smali files from combined v11 with LifecycleDiagnostic v12 replacements. Archive: `ItemManager_BundleA_COMBINED_PATCH_CANDIDATE_v12_20261128.zip`; SHA-256 `565b413485bfe70c2b042111243a309ee29a05074b86c13ab964e1968a069adf`. Contents: README + 17 Smali files. Applied to the exact baseline overlay: Bundle A checker v2 reports 101 targeted methods / 0 errors / 1 expected missing optional target warning; expanded checker reports 199 methods, 0 duplicate class/method, 0 register errors, 0 branch errors, 0 duplicate labels, 0 unresolved internal mod invokes; ZIP CRC PASS. This is a static patch candidate, not an APK. Apktool is not available in the current analysis environment and no decoded build project/APK was supplied, so Smali assembly/APK build/install/runtime testing remains unperformed. Next: user applies to exact baseline and builds with Apktool M; fix concrete build errors only. No more broad audits planned before this build gate. Audit: `ITEMMANAGER_BUNDLE_A_INTEGRATED_PATCH_CANDIDATE_V12_STATIC_GATE_2026-11-28.md`.


## Bundle A v12 runtime regression — missing CaptureWork field (2026-11-28)

User-built APK assembled and launched, but location transition/save crashes during ItemManager persistence capture with `NoSuchFieldError: CaptureWork.traceActive:Z`. Exact cause: Persistence accesses `traceActive:Z`, but the v12 DTO declared only data/candidates/ownerTokens. Hotfix ZIP `ItemManager_BundleA_v12_traceActive_FIELD_FIX_20261128.zip`, SHA-256 `271514739a5cb27bd40afb47ed9baea3ab0ae0edbc76e74ec017ca109eb85186`, replaces only `smali/net/fdgames/mod/ItemManagerPersistence$CaptureWork.smali` and adds `.field public traceActive:Z`. ZIP CRC PASS; all CaptureWork field references now declared. User must apply hotfix, rebuild, and retest location transition/save. No hotfix APK build/runtime confirmation yet. Audit: `audits/ITEMMANAGER_BUNDLE_A_V12_TRACEACTIVE_FIELD_RUNTIME_HOTFIX_2026-11-28.md`.

Process gate added: future static candidate checks must cross-validate field references against declarations for changed/new DTO classes, in addition to registers, labels, invoke resolution and duplicate methods. The prior v12 static gate missed this runtime field mismatch.


## Ground Loot level persistence candidate v1 — 2026-11-28

Concrete regression: upgraded equipment dropped into Ground Loot loses its upgrade/status after leaving and returning to the location. Exact current source upload `EK ENB 3.0_src.zip`: SHA-256 `6c867ae6d95747346aa01798785e96d91b4603cfb6eed4decef8a340395ad237`; 5,010 ZIP entries; CRC passed. Bundle A v12 and traceActive hotfix are present.

Static source confirms Ground Loot owner IDs are `CurrentLevel:Loot.uniqueID`; level JSON is serialized separately by `Serializer.f()`; global SaveGame captures ItemManager data in `ItemManagerSaveBridge.beforeSave()`; global LoadGame restores/binds through `afterLoad()`. Existing Persistence DTOs already carry identity/status fields.

Candidate prepared: `GroundLoot_LevelPersistence_PATCH_candidate_v1.zip`, SHA-256 `a17fbef89261e73ee970744b672781bdfdb2627e9af2263759c77a7c1b204776`, README + 5 Smali files (new `GroundLootPersistence`, modified `GameLevelData`, `ItemStatusManager`, `ItemManagerSaveBridge`, `Serializer`). Design: location-local authoritative Ground Loot snapshot embedded in GameLevelData; scoped physical validation/merge only for current location; empty snapshot clears only current-location Ground Loot records; null field in old saves skips local restore for compatibility; nextInstanceId never decreases.

Static checks: ZIP CRC PASS; register bounds PASS; duplicate labels 0; branch-target errors 0; exact net/fdgames method/field references 0 unresolved. No assembler/Apktool available and no APK build/install/runtime tests. This remains a candidate, not an accepted fix. User runtime tests are required for transitions, Save/Load, multiple Loot containers, pickup/no-resurrection, and Hero/Companion preservation.

Audit: [Ground Loot Level Persistence Candidate v1](audits/GROUND_LOOT_LEVEL_PERSISTENCE_CANDIDATE_V1_2026-11-28.md).


## Ground Loot persistence candidate v2 correction — 2026-11-28

Review of candidate v1 against exact Serializer method boundaries found the per-location restore hook was missing from `Serializer.f(String)`; candidate v1 only restored through global LoadGame paths and therefore was incomplete for the leave/return location regression. Candidate v2 adds the scoped restore call immediately after `GameLevelData.b()` in `Serializer.f(String)`, using existing v0 and no new registers. Candidate v2 ZIP: `GroundLoot_LevelPersistence_PATCH_candidate_v2_transition_restore_FIX.zip`, SHA-256 `c95494e6ecfb186e8c1104b7d7d45c0a8c5aa730dea36ee9a0f935ed0ed7f091`, 6 entries (5 Smali + README), CRC PASS, no duplicate entries. No APK build/runtime test. Candidate v1 is superseded for the transition regression test. Audit: [v2 transition restore fix](audits/GROUND_LOOT_LEVEL_PERSISTENCE_CANDIDATE_V2_TRANSITION_FIX_2026-11-28.md).


### Candidate v1 status correction
Candidate v1 is **superseded**: the restore hook was absent from `Serializer.f(String)`, the per-location load path. Do not use v1 for the location-transition regression test. Candidate v2 is the current patch candidate.


### Ground Loot level persistence v2 — primary runtime scenario PASS (2026-11-28)

**User-confirmed:** upgraded equipment dropped on the ground retains its upgrade/status after travelling to another location and returning. Candidate v2's per-location restore hook in Serializer.f(String) is validated for this primary scenario. Patch: GroundLoot_LevelPersistence_PATCH_candidate_v2_transition_restore_FIX.zip, SHA-256 c95494e6ecfb186e8c1104b7d7d45c0a8c5aa730dea36ee9a0f935ed0ed7f091. Candidate v1 remains superseded. This runtime confirmation does not yet cover broader Save/Load, multiple containers, pickup/no-resurrection, or preservation of Hero/Companion records in separate scenarios. Audit: [v2 transition restore fix](audits/GROUND_LOOT_LEVEL_PERSISTENCE_CANDIDATE_V2_TRANSITION_FIX_2026-11-28.md).


# COLD START UPDATE — 2026-11-28: ItemManager Java Transfer Core

## Current exact Smali baseline
User supplied `EK ENB 3.0_src.zip` for this continuation. SHA-256: `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`. ZIP has 5,011 entries; CRC passed; `smali_classes2/` exists with 24 entries. This exact archive is now the current baseline for further migration work. Do not silently reuse older source hashes.

## Ground Loot Persistence workstream — CLOSED
User confirmed tests 1–4 work without restarting the game: location transitions, multiple piles, pickup, and no resurrection scenarios were reported as correct. Full game restart makes Ground Loot piles disappear, which is original game behavior. Decision: do not implement persistent Ground Loot pile recreation. Ground Loot status persistence across location transitions remains accepted and closed.

## Migration work started: strict transfer primitive
Current source method selected: `ItemStatusManager.transferSlotIfMatches(Object,int,int,Object,int):boolean`. Python source scan found direct callers in GroundLootBridge, GroundLootPickupBridge, CompanionBagTransferBridge, HeroToCompanionTransferBridge, ContainerItemIdentityTransfer, ContainerToHeroTransferBridge, TakeAllIdentityTransfer, LostInventoryIdentityBridge (4 call sites), and DropIdentityDiagnostic.

Java source-only prototype:
- `ItemManagerTransferCore_JavaPrototype_20261128.zip`
- SHA-256: `b6ab94e5a0b209638e35900619880aa90e66b341427199055bbef39854ec9228`
- 13 assertions PASS.
- Preserves source/destination null checks, source map/record/itemId validation, destination occupied policy, physical proof for stale destination replacement, source-preservation on failure, and same-record-reference transfer on success.
- Owner resolution, physical probe, diagnostics, and Manager synchronization are intentionally left to Smali.
- Prototype uses a minimal ItemStatusManager test stub. No D8 integration, Smali hook, APK build, install, or runtime test yet.

Audit committed: `docs/audits/ITEMMANAGER_TRANSFER_CORE_JAVA_PROTOTYPE_2026-11-28.md`.

## Immediate next task
Prepare a bounded D8 integration candidate for `transferSlotIfMatches` only: compile the Java core against verified descriptors, add its DEX class in classes2, replace only the mutation logic in the existing synchronized Smali facade with a Java-core call, retain Owner resolution and diagnostics, and verify exact success/failure semantics plus static structural checks. Do not migrate other transaction primitives or broad caller behavior yet. User must build the APK and run focused runtime tests after the candidate is prepared.

## Ground Loot runtime checkpoint
User confirmed upgraded item/status persists after dropping Ground Loot, leaving the location, and returning. Candidate v2 is runtime-confirmed for that primary scenario. Full restart pile disappearance is expected game behavior, not a mod regression.


## D8 integration preflight — 2026-11-28 (current session)

The exact uploaded baseline and prototype were re-opened and verified by SHA-256. Baseline: 709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12; 5,011 entries; CRC PASS; smali/ 4,982 entries; smali_classes2/ 29 entries. Prototype SHA remains b6ab94e5a0b209638e35900619880aa90e66b341427199055bbef39854ec9228; its Java source was extracted and compiled with javac, and its test rerun: PASS 13 assertions.

Verified descriptors from this baseline:
- ItemStatusManager.owners: WeakHashMap (package-visible static field).
- ItemStatusManager$ItemRecord.itemId: I; instanceId: J; statuses: HashMap.
- ItemManagerPhysicalResolver.getPhysicalItemId(Object,int): I.
- transferSlotIfMatches remains public static synchronized with descriptor (Object; I; I; Object; I)Z. The existing monitor boundary can be retained while invoking the Java core.

Integration preflight remains incomplete: D8/dx/r8 is not installed or discoverable in this analysis environment, and no Android build toolchain is present. No DEX integration or Smali edit was made. Do not treat a source-only candidate as installable. Next action: obtain/use D8, compile the core against exact descriptor stubs or game classes, then continue the single-method candidate and structural checks.


## Transfer Core Smali candidate v1 — 2026-11-28

Prepared changed-only patch candidate from the exact current baseline, translating the Java prototype semantics directly into Smali text (no D8/Java-to-DEX pipeline). Candidate: `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v1_20261128.zip`, SHA-256 `7dcc71251189be704c5657b4e8e899e386f7eb9f1264eefefea75f4740c8053b`. Files: new `ItemManagerTransferCore.smali`, replacement of only synchronized `ItemStatusManager.transferSlotIfMatches`, README.

Static gate: exact field/method descriptors verified against baseline; ZIP CRC PASS; changed/new labels, branch targets, register bounds and facade Core invoke descriptor/range checked; independent Python comparison of original transfer behavior vs Core model 20,000 randomized cases PASS (outcome/state/metadata/reference move). Existing physical resolver remains unchanged and is called by Core only after source checks and only for stale-destination proof, preserving conditional call order. Existing synchronized facade/monitor remains unchanged. No Smali assembler/Apktool build, APK install or runtime test performed. Candidate is static-only and awaits user Apktool M build + focused transfer tests. Detailed audit: `docs/audits/ITEMMANAGER_TRANSFER_CORE_SMALI_CANDIDATE_V1_2026-11-28.md`.


## Transfer Core Smali candidate v1 build failure and v2 correction — 2026-11-28

User attempted Apktool M build of v1 and reported:
`Invalid register: v16. Must be between v0 and v15, inclusive.` in `ItemStatusManager.smali`.

Root cause: facade declared `.locals 12`; with five parameter registers, p4 mapped to v16, which is not encodable in the affected instruction/register format. This was a static candidate defect; v1 is superseded.

Candidate v2:
- `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v2_20261128.zip`
- SHA-256: `78456c42d07629209a7c28bef9d103c241fbd8307ef2562adb41d2933e50c3a8`
- Changed-only entries: `smali/net/fdgames/mod/ItemStatusManager.smali`, `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`, `README.md`.
- Facade locals reduced to 11, so p4 maps to v15. Source-record snapshot is retained in v0 only after Core invocation, when the owners map register is no longer needed.
- New Core is deliberately placed in classes2.dex.
- Added unique execution markers directly inside Core through existing ItemStatusDebugLog: `[IM_TRANSFER_CORE_V2] ENTER`, `SUCCESS`, and categorized `FAIL_*`. Seeing ENTER in the runtime log proves the new Core entry point executed for that transfer attempt.

Python static validation: ZIP CRC PASS; exactly 3 entries/no duplicates; method-only overlay check PASS; register/local boundary check PASS; Core markers present. No Smali assembler, Apktool assembly, APK build/install, or runtime test has been performed for v2. User should build this candidate and run focused transfer checks. v1 must not be used.


## Transfer Core v2 VerifyError and v3 correction — 2026-11-28

User runtime report for candidate v2: game startup crashed with `java.lang.VerifyError` in `ItemStatusManager.transferSlotIfMatches`, verifier message `copy-reference v0<-v2 type=Integer`. Exact defect: v2 reused v2 as the integer source-slot argument in the Core invoke, then attempted `move-object v0, v2` to restore the source-record snapshot. v2 was therefore an integer at that point, not the ItemRecord reference.

Candidate v3 prepared:
- `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v3_VerifyErrorFix_20261128.zip`
- SHA-256: `92b477c2cbe5a7425aaa02ab35da060154327e35dfc90c56baa1fe82cb52bac3`
- Exactly 3 entries: replacement `ItemStatusManager.smali`, Core in `smali_classes2`, README.
- Saves the diagnostic source-record snapshot in v6 before contiguous Core argument setup, and restores it from v6 after Core invocation. v6 is subsequently reused for diagnostic strings.

Static checks: ZIP CRC PASS; 3 entries/no duplicates; method locals=11; explicit registers remain v0..v10; branch targets resolved; snapshot save occurs before Core invoke; restoration reads v6; erroneous `move-object v0,v2` removed; Core remains in DEX2; unique runtime markers remain present. No assembler, Apktool build, APK install, or runtime validation performed. v2 is superseded; use v3 only.


## Transfer Core candidate v3 runtime VerifyError and v4 correction — 2026-11-28

User built and launched candidate v3, but runtime still crashed during class verification. Crash report:

`java.lang.VerifyError` in `ItemStatusManager.transferSlotIfMatches`, verifier: at bytecode offset `0x56`, register `v8` has type `ItemRecord` but expected `String`.

Root cause confirmed by inspecting the exact v3 method: `v8` stores the destination-slot ItemRecord snapshot, but six failure branches subsequently pass `v8` to `ItemStatusDebugLog.logText(String)`. The register type is incompatible.

Candidate v4 prepared:
- Archive: `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v4_RegisterTypeFix_20261128.zip`
- SHA-256: `1a72f3e6a23f12d1002e37522ca6d29e7d8bfb7807a568c97b0b89b5f5aa1335`
- Changed-only archive entries: `smali/net/fdgames/mod/ItemStatusManager.smali`, `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`, `README.md`.
- Corrects all six failure-branch `logText` calls to use `v6`, which each branch assigns a String diagnostic before the call. Destination snapshot remains in `v8` for record-object diagnostics.
- Source snapshot restoration to `v0` after Core remains intact.

Static checks: ZIP CRC PASS; exactly 3 entries/no duplicates; `.locals 11`; no `logText` call uses `v8`; eight `logText` calls use `v6`; Core still in DEX2. This candidate has **not** been assembled, built, installed, or runtime-tested. v3 is superseded; use v4 for the next test.


## Side research: Procedural Weapon FX (2026-12-01)

- Research continues on branch `weapon-enchantment-fx`; do not disturb confirmed WeaponEnchantmentFX v1.6.2.
- Offline Python sprite analysis has inventoried 193 composite mainhand/offhand atlases from the user-provided sprites archive and generated contact sheets plus alpha/component metadata.
- Priority was simplified by the user: separate the weapon pixels from shadow/other composite pixels; blade-vs-handle segmentation is unnecessary for the first pass.
- Experimental candidate-mask analyzer: `WeaponEnchantmentFX/python/analyze_weapon_shadow.py`. Alpha/luminance/chroma/adaptive masks are alternatives and are not yet validated. Dark materials make brightness-only segmentation unsafe.
- Next: atlas frame-grid inference, per-frame crops, high-contrast alpha/RGB/shadow diagnostics, cross-frame mask comparison, and silhouette extraction. No Smali/Java/runtime changes in this research tranche.
- Detailed handoff: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## WeaponEnchantmentFX procedural sprite-analysis checkpoint (2026-12-01)
- Work is on branch `weapon-enchantment-fx`; preserve confirmed v1.6.2.
- User-provided `sprites.zip`: inventory of 193 composite mainhand/offhand atlases. Stage 0 contact sheets/alpha metadata generated; Stage 1 candidate shadow masks are exploratory and unvalidated.
- Stage 2 Python tool `WeaponEnchantmentFX/python/analyze_weapon_atlas_grid.py` detects/crops an empirical 140×140 grid (representative large atlases: 9×11; small: 4×5), emits threshold masks and cell diagnostics. Grid is a hypothesis for this archive, not a universal asset-format claim.
- Priority: full weapon silhouette separated from shadow and other composite pixels. Blade/handle semantics are not required at this stage. Next: cross-frame comparison, alignment/overlay, and validated silhouette-vs-shadow candidates. No runtime, Smali or Java change made in this sprite-analysis tranche.
- Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## WeaponEnchantmentFX procedural sprite-analysis Stage 3 (2026-12-01)
- Python component/color diagnostic batch processed all 193 composite mainhand/offhand atlases: 11,873 occupied 140×140 frames, 33,246 connected components.
- 73.23% of occupied frames show a near-black and a non-near-black component under an exploratory feature test. This suggests shadow components may often be separable, but dark weapon material is a known counterexample; classifier not accepted.
- Tool: `WeaponEnchantmentFX/python/analyze_weapon_components.py`; report: `WeaponEnchantmentFX/STAGE3_COMPONENT_DIAGNOSTICS_2026-12-01.md`. Original sprites remain local.
- Next: component overlays and cross-frame comparison; no runtime/Smali/Java changes, v1.6.2 preserved.


## Weapon FX Stage 4 overlay diagnostics (2026-12-01)
- Added `WeaponEnchantmentFX/python/make_weapon_component_overlays.py`, creating boosted/colorized connected-component contact sheets for manual review.
- Colors are arbitrary component IDs, not semantic classifications. Visual samples show separated dark/bright components often, but merges/splits and single-component frames prohibit a simple component-count rule.
- Report: `WeaponEnchantmentFX/STAGE4_COMPONENT_OVERLAYS_2026-12-01.md`; local package includes six sample sheets and script. No original sprites committed. Next: geometry and cross-frame positional consistency; v1.6.2 untouched.


## Side research checkpoint — Procedural Weapon FX Stage 6 (2026-12-01)

Branch `weapon-enchantment-fx`. Stage 6 added `WeaponEnchantmentFX/python/stage6_temporal_review.py`: component descriptors and Hungarian-assignment matching across adjacent occupied atlas cells using centroid, area, aspect and luminance; heuristic dark/bright pair ranking; tightly cropped zoom sheets (neutral composite, alpha, RGB enhancement, overlay). Six sample counts: dagger 68 cells/14 tracks; crossbow ranged 20/17; axe 69/20; hammer 68/16; greatstaff 69/35; wand 68/12. Row-major occupied-cell sequence is only a diagnostic hypothesis; tracks are not semantic labels and scores are not confidence. Tiny sparse sprite pixels require tight crops. Package `ProceduralWeaponFX_Stage6_TemporalReview.zip` (190 entries, CRC PASS) contains tool, descriptors and review sheets, no original sprites. Report `WeaponEnchantmentFX/STAGE6_TEMPORAL_REVIEW_2026-12-01.md`. No runtime/Java/Smali changes; v1.6.2 untouched. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 7 (2026-12-01)

Full alpha-distribution diagnostics on 193 mainhand/offhand atlases and 11,873 occupied cells: alpha bins 1–63 39.84%, 64–127 19.44%, 128–191 16.00%, 192–255 24.72%; median low-alpha share per frame 40.60%. Alpha is broadly distributed; low-alpha may be shadow, anti-aliasing, or translucent weapon material. No alpha-threshold silhouette accepted. Tool `WeaponEnchantmentFX/python/analyze_weapon_alpha_distribution.py`; report `WeaponEnchantmentFX/STAGE7_ALPHA_DISTRIBUTION_2026-12-01.md`; package `ProceduralWeaponFX_Stage7_AlphaDistribution.zip` includes analyzer/CSV/JSON, no sprites. Next: tightly cropped visual comparisons of alpha-threshold candidates and spatial stability. No runtime/Java/Smali changes; v1.6.2 untouched. Detailed cold start remains `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 8 (2026-12-01)

Full alpha threshold comparison on 193 atlases / 11,873 cells (thresholds 1/32/64/96/128/192). Median mask pixels/bbox/components: 136/25×31/3; 96/23×29/3; 77/22×29/4; 62/20×28/5; 49/19×26/5; 28/13×14/4. Adjacent median IoU: 0.722, 0.823, 0.813, 0.804, 0.574. Thresholding can split faint bridges and later remove fragments; alpha threshold stability does not validate semantic masks. No alpha-only shadow classifier accepted. Report `WeaponEnchantmentFX/STAGE8_ALPHA_THRESHOLD_REVIEW_2026-12-01.md`; package `ProceduralWeaponFX_Stage8_AlphaThresholdReview.zip`, no sprites. Next: temporal persistence and spatial offset; runtime/Java/Smali untouched, v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 9 (2026-12-01)

Batch component-track and dark/bright pair-offset diagnostics: 193 weapon atlases / 11,873 occupied cells. Hungarian tracks are heuristic associations. Candidate pairs are independently selected each frame, not identity-aware. 192/193 atlases had at least three retained pair frames; median 61 frames/atlas. Median component tracks persisting ≥3 cells: 14; dark tracks (<30 mean luminance) persisting ≥3: 7. Median offset-consistency ratio 0.913 (mainhand 0.891, offhand 0.956), median vector about (-7,-15) px (bright minus dark centroid). This repeated vector is a hypothesis generator, not shadow proof: atlas geometry/ranking bias, merges/splits, and false matches remain. Crossbow-like outliers ~0.27 with positive offsets. Report `WeaponEnchantmentFX/STAGE9_TEMPORAL_OFFSET_REVIEW_2026-12-01.md`; package `ProceduralWeaponFX_Stage9_TemporalOffsetReview.zip`, no sprites. Next: track-aware pair validation/outlier review. Runtime/Java/Smali unchanged, v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 10 (2026-12-01)

Track-aware recurrence diagnostics: 193 weapon atlases / 11,873 occupied cells. 192/193 atlases contain recurring selected dark/bright track-pair candidates. Summary top-3 pair records/atlas: 521 recur ≥4 frames; median recurrence 8 frames; median recurring pairs/atlas 9. Example female mainhand dagger tracks 3:1 recur 36 frames, median offset (-6.33,-14.74), gap 8.60 px, dark mean luminance 0 and bright 78.7; buckler pairs recur 41 female / 29 male frames around (-7,-16). This is recurrence evidence, not semantic shadow proof: candidate selection is per-frame, track matching can fail at merges/splits, atlas chronology is unverified, and dark pixels may be weapon material/outline/other composite content. No accepted mask/classifier. Report `WeaponEnchantmentFX/STAGE10_TRACK_PAIR_VALIDATION_2026-12-01.md`; package `ProceduralWeaponFX_Stage10_TrackPairValidation.zip`, no sprites. Next: manual review persistent pair overlays/outliers and test dark-track subtraction. Runtime/Java/Smali unchanged; v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 11 (2026-12-01)

Visual review of four selected cells each from six recurring track pairs (dagger, female/male bucklers, axe, hammer, crossbow) compared tight composite crops, dark/bright candidate masks and diagnostic dark-track removal. In several examples the selected components do not align with apparent weapon pixels; removing the dark candidate leaves the apparent weapon unchanged. Recurrence/offset metrics do not establish shadow identity. Crossbow remains an outlier with short recurrence/different geometry. Current track-pair-to-shadow interpretation is rejected for implementation; tracking remains diagnostic. Next: weapon-object silhouette/shape continuity, actual visible alignment, frame registration; candidate scoring needs a weapon anchor. Report `WeaponEnchantmentFX/STAGE11_VISUAL_TRACK_REVIEW_2026-12-01.md`; package `ProceduralWeaponFX_Stage11_VisualTrackReview.zip`, no sprites. Runtime/Java/Smali unchanged; v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Stage 11 correction / Stage 12 (2026-12-01)

Corrected Stage 11 full-frame visualization (first tight-crop view was misleading and is superseded) confirms the recurring dagger dark/bright candidate pair is separate from apparent weapon pixels; removing dark candidate leaves the apparent weapon. This is one reviewed sample, not a universal conclusion. Pair recurrence is not semantic shadow proof. Report `WeaponEnchantmentFX/STAGE11_CORRECTED_REVIEW_2026-12-01.md`; package `ProceduralWeaponFX_Stage11_CorrectedReview.zip`.

Stage 12 exploratory track ranking on 193 atlases / 11,873 cells: top-ranked track median persistence 0.5797 (p90 0.90, min 0.1884), median area 68 px (p90 119), median luminance 48.25 (range 0–137.8). Persistence/area/luminance do not classify weapon object. Report `WeaponEnchantmentFX/STAGE12_TRACK_OBJECT_CANDIDATES_2026-12-01.md`; package `ProceduralWeaponFX_Stage12_TrackCandidates.zip`. Next: silhouette/axis/shape cues and validated temporal matching. Runtime/Java/Smali unchanged; v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 13 (2026-12-01)

Offline shape diagnostics: 193 atlases / 11,873 occupied cells / 4,664 component tracks. Added exploratory shape descriptors (PCA elongation/axis, convex-hull pixel solidity, contour perimeter/compactness, bbox aspect, area, luminance, persistence). Per-atlas top-track median persistence 0.1594 (p90 0.5319), area 46.5 px, elongation 3.512, solidity 1.0 (small components may trivially score 1), compactness 0.406 (pixel-scale sensitive), bbox aspect 1.0075, luminance 20.62. Visual review shows top-ranked tracks may be sparse/tiny/disappearing; no weapon-object classifier accepted. Tracking IDs may drift/split/merge; chronology unverified. Report `WeaponEnchantmentFX/STAGE13_SHAPE_ANALYSIS_2026-12-01.md`; package `ProceduralWeaponFX_Stage13_ShapeDiagnostics.zip`. Next: manual object anchors and validated mask/temporal correspondence. Runtime/Java/Smali unchanged; v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 14 (2026-12-01)

Manual candidate anchors selected in six weapon atlases and highlighted blue. Persistence dagger .6522, female buckler 1.0, male buckler .8841, axe .6957, hammer .4265, crossbow .9 (20 occupied cells). IDs are local matcher IDs, not semantic. Nearest dark-component offsets median dagger (+6.124,+14.373), female buckler (+5.593,+14.825), male buckler (+6.691,+16.295), axe (+5.851,+14.640), hammer (+4.330,+13.798); crossbow only 5 paired frames and weak/outlier geometry. Similar below/right offsets are exploratory; nearest dark components may be unrelated, tracks drift/split, row-major chronology unverified. No classifier/subtraction accepted. Report `WeaponEnchantmentFX/STAGE14_MANUAL_ANCHOR_TRACK_VALIDATION_2026-12-01.md`; package `ProceduralWeaponFX_Stage14_ManualAnchorValidation.zip`. Next: object-relative mask alignment/shape validation with manual visual truth. Runtime/Java/Smali unchanged; v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Side research checkpoint — Procedural Weapon FX Stage 15 (2026-12-01)

Normalized Stage 14 nearest-dark centroid offsets by manually selected anchor bbox width/height/diagonal. Median normalized distance: axe .7579 (46 frames), crossbow .4097 (5 only), dagger 1.5019 (45), female buckler 1.0120 (66), hammer 1.0923 (29), male buckler .9995 (60). IQR varies widely; no stable universal object-relative offset. Dagger's anchor is very small, magnifying ratios; crossbow sparse. Nearest-dark may be unrelated, tracks drift/split, atlas chronology unverified. Report `WeaponEnchantmentFX/STAGE15_OBJECT_RELATIVE_VALIDATION_2026-12-01.md`; package `ProceduralWeaponFX_Stage15_ObjectRelativeValidation.zip`. Conclusion: no classifier/subtraction accepted. Next: larger object masks/silhouette anchors and validate against visible weapon geometry. Runtime/Java/Smali unchanged; v1.6.2 preserved. Detailed cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.


## Procedural Weapon FX Stage 16 — In-Game Flame Texture Test (2026-12-01)
User approved testing procedural flame in-game while delaying shadow separation. Native strip mapping verified from prior Smali audit: GameAssets.s index 12 = fire_small, index 14 = fire_medium; 12 frames at 140×140 and 0.1s/frame. v1.6.2 uses these for core/glow. Generator v3 and report are in WeaponEnchantmentFX. Experimental texture-only patch replaces the two native PNGs; global effects may change too. ZIP CRC PASS, dimensions verified; SHA-256 `786c3fdcc33d5a5e735afd98ad98afb6fb3d8310b4fa2c25019d0491017627a1`. No APK build/install/game test, no Java/Smali changes, v1.6.2 preserved. Next: user tests patch and feedback drives visual tuning; only afterward resume shadow/silhouette research.

### Stage 16 current candidate update — v4
v3 visual review found excessive background alpha. v4 gates texture noise to the flame shape, compacts the body, and slightly strengthens glow. Preferred test package: `ProceduralWeaponFX_Stage16_InGameFlameTest_v4.zip`, CRC PASS, 1680×140 strips, 12 frames; SHA-256 `da29e82deeaead2731de70b55e3242a66b8e3051b4afbce9bcaa5f950a21790e`. v3 is preserved. No APK/game test yet.

## Weapon FX Stage 16 v4 Asset Integration Patch
Prepared texture-only package for the existing v1.6.2 runtime. Replaces native `fire_small.png` and `fire_medium.png` (1680×140 RGBA, 12 frames). ZIP CRC PASS; SHA-256 `5502233e64543412849b7cc640e0a3fa7a9710a7d0041190576b76ebf47800bb`. Requires current v1.6.2 runtime plus v1.5 Character hook/settings. Global texture replacement can alter other game uses. No Java/Smali, APK build, install or in-game test. Report: `WeaponEnchantmentFX/STAGE16_PROCEDURAL_FIRE_V4_INTEGRATION_PATCH_2026-12-01.md`.


## Stage 17 — Mask-Driven Weapon Fire Prototype (2026-12-01)

**Important correction:** do NOT install the Stage16 native fire texture-replacement integration patch for this weapon-fire goal. It globally replaces native fire textures and does not make weapon sprites burn. Keep `fire_small`/`fire_medium` unchanged. The Stage16 replacement patch is discarded for this task.

Stage17 prototype added: `WeaponEnchantmentFX/weapon_fire_mask_generator_stage17.py`. It accepts a weapon RGBA sprite or mask and produces a separate 12-frame RGBA fire overlay, GIF preview, and extracted mask. Synthetic sample only; not an actual EK weapon. The visual proof shows attached screen-up flame tongues but remains stylized/rough. No shadow separation, weapon-axis orientation, runtime hook, Smali/Java changes, APK build, install, or game test.

Local package: `ProceduralWeaponFX_Stage17_MaskDrivenPrototype.zip`, SHA-256 `41302a044b5b3b4129aa24a01401405195fe75762dfa24f2e7e8e15b5e0fdb85`, ZIP CRC PASS. Report: `STAGE17_MASK_DRIVEN_FIRE_PROTOTYPE_2026-12-01.md`.

Next: use a real extracted weapon frame; verify or manually correct weapon-only mask; generate overlay and review on original sprite; tune tongues/halo/core; only then design runtime overlay hook. Native fire assets remain untouched.


## Stage 17B — Real weapon sprite fire proof (2026-12-01)

Stage17B supersedes the synthetic-only visual test with a real frame from the provided `sprites.zip`: `sprites/composite/female_mainhand_axe.png`, row 2 / col 3 (140x140). Mask used alpha threshold 8 and largest connected component (77 pixels, bbox x=76..101, y=101..106). Other disconnected components were excluded in this controlled sample, not universally classified.

Added `weapon_fire_mask_generator_stage17_v2.py`: alpha-only mask extraction, largest-component/keep-components option, wider flame envelope, tapered tongues and separate glow. Generated 12-frame overlay strip/GIF and zoomed composited preview. Flame is visibly attached and flickers, but is stylized and screen-up, not weapon-axis aware. No runtime, Smali/Java, APK build/install/game test.

Package: `ProceduralWeaponFX_Stage17B_RealWeaponFireTest.zip`, ZIP CRC PASS, SHA-256 `f9018f065a5819917a83f4dd6afa72bf3e25bf3a6ee6d4f15f3c0edf7c073284`. Report: `STAGE17B_REAL_WEAPON_FIRE_TEST_2026-12-01.md`.

Next: test multiple actual weapons/frames; develop weapon-axis orientation and more robust mask selection; then review overlay behavior in runtime. Stage16 native fire replacement patch remains NOT to be installed for this goal.


## Stage 18 — multi-type real weapon mask test (2026-12-01)

- Tested eight actual atlas samples: dagger, hammer, greatstaff, longsword, crossbow, maul, wand, battleaxe. Selected cells by highest alpha>8 pixel count; this is diagnostic only and does not prove chronology.
- v2 diffuse pink/purple halo was judged too broad. v3 reduced glow/dilation and sampling, warmed the palette, and retained screen-up tongues.
- v3 is visibly more localized; still not runtime-ready. Sparse dagger/wand masks and disconnected atlas fragments expose mask-selection limitations. No universal shadow/component classifier is established.
- Generator: `WeaponEnchantmentFX/fire_generator_stage18_v3.py`; report: `WeaponEnchantmentFX/STAGE18_REAL_WEAPON_MULTI_TYPE_TEST_2026-12-01.md`; README: `WeaponEnchantmentFX/README_STAGE18.md`.
- Native `fire_small.png`/`fire_medium.png` remain unchanged. No Java/Smali/runtime hook, APK build/install, or in-game test.
- Local diagnostic package: `ProceduralWeaponFX_Stage18_MultiTypeTest.zip`; CRC PASS; SHA-256 `cedc9170d829f1268daf4d41de74771ee236e50d473a0a3d5b4d0f0bdc1e54b8`.

Next: improve mask selection and inspect component-preserving masks on more weapon orientations, then prototype axis/pose-aware direction. Do not integrate runtime yet.


## Stage 19 — component-mask/PCA audit (2026-12-01)

- Audited 759 occupied cells across 12 weapon atlases with alpha threshold >8. Largest connected component had median 54.3% of alpha pixels (quartiles 48.3%–64.7%), meaning largest-only frequently drops disconnected sprite parts.
- Controlled comparisons on dagger, greatstaff, crossbow, battleaxe suggest min component size 3 pixels preserves meaningful separated pieces better than largest-only for these samples; it is only a heuristic, not a universal classifier.
- Added `weapon_fire_mask_generator_stage19_v4.py`: min-component filtering, largest-only comparison mode, PCA axis/elongation diagnostics, and optional anchor spread along PCA axis. Flame tongues still rise screen-up; axis is not used as flame direction.
- Report and README added. Local package `ProceduralWeaponFX_Stage19_ComponentAxisAudit.zip`: CRC PASS, 30 entries, SHA-256 `72e5f120e7ea5aecb227ef3fed1145fc442cbbf2782c965757cf23c8c1c40c8e`.
- No Java/Smali/runtime hooks, APK build/install, or in-game test. Native `fire_small.png`/`fire_medium.png` unchanged.

Next: review component masks across more frames; assess temporal PCA stability; only then consider compact runtime metadata.


## Procedural Weapon FX — Stage20 temporal-mask audit (2026-12-01)
- Four atlases (dagger, greatstaff, crossbow, battleaxe) audited using alpha threshold >8 and min-component size 3.
- Occupied cells traversed row-major **provisionally; animation chronology is not verified**.
- Adjacent-mask overlap is low (median IoU: dagger 0.000, staff 0.099, crossbow 0.139, battleaxe 0.062). PCA orientation can swing widely; do not use PCA as universal flame direction.
- Direction remains screen-up. PCA is diagnostic or cautiously useful for anchor spread only. Re-extract per-frame alpha masks; keep component filter configurable, avoid largest-only universal mode.
- No Java/Smali hooks, APK build/install, or runtime test. Native fire textures remain unchanged.
- Stage20 ZIP: `ProceduralWeaponFX_Stage20_TemporalMaskStabilityAudit.zip`; SHA-256 `5082bf30b17fde505fe99a9445dab486ddd4f6a1d90514a33cba2cd40eac14d0`.
- Next gate: verify animation frame chronology from metadata/runtime capture, then rerun temporal stability before any runtime overlay prototype.


## Procedural Weapon FX — Stage21 composite-grid correspondence (2026-12-01)
- Audited 402 PNGs under `sprites/composite/` in `sprites.zip`, using alpha occupancy per 140×140 cell.
- 281 composites use standard 11×9 layout; 257 exactly match the actor atlas occupied-cell pattern (69 cells). 23 standard-grid composites have 68 occupied cells, one has 71 and differs. 118 use 5×4/20-cell grids; 2 slash assets use 5×5/15 cells; one anomalous file is 1460×1540.
- Standard mainhand sprites commonly share occupied-slot layout with actor atlases; ranged composites commonly use 5×4 grids. This supports slot correspondence but does not prove chronology, runtime current frame, draw transform, or render order.
- Stage21 package: `ProceduralWeaponFX_Stage21_CompositeGridAudit.zip`; SHA-256 `e7535e26213f8d4a5365db94c05acd7991eded08537eee5e74f4af9644500d33`.
- No Smali baseline archive was present in Stage21 workspace. Do not invent signatures. Next: inspect actual actor and weapon rendering/frame-selection code from current Smali baseline or runtime capture, then define narrow Java overlay hook. No runtime patch/build/install/test.


## Procedural Weapon FX — Stage22 all-slot preview (2026-12-01)
- Applied Stage19 v4 generator to all occupied slots in female dagger (69), female greatstaff (69), female crossbow (20), male battleaxe (69) composite atlases.
- Threshold alpha >8; min component 3; PCA axis spreads anchors only; flames screen-up.
- Mask retained-pixel medians/min/max: dagger 30/11/44; staff 252/69/390; crossbow 163.5/75/254; battleaxe 143/6/261. No empty masks in selected samples.
- Dagger's sparse silhouette yields small flames; next tune weapon-scale-aware intensity/anchor strategy without RGB fallback. Broad generator coverage is demonstrated, but runtime attachment is not.
- Package: `ProceduralWeaponFX_Stage22_AllSlotFirePreview.zip`; SHA-256 `b3fdb9e5eadd82db222053e67424d25251362abdd578625bff556ab6add46fe5`.
- Runtime frame index/chronology, draw coordinates, and actor-to-weapon transform remain unknown; current Smali archive was not available. No Java/Smali hook, APK build/install, or game test.


## Procedural Weapon FX — Stage23 adaptive flame scale (2026-12-01)
- Tested mask-area adaptive parameters against Stage22 fixed flame settings across 227 occupied cells: dagger 69, staff 69, crossbow 20, battleaxe 69.
- Formula candidate: height clamp(8+1.25√A,8,30); spread clamp(1+0.35√A,2,8); intensity clamp(0.72+0.18√(A/250),0.72,0.90), where A is retained alpha mask pixels (>8 threshold, component min 3).
- Area min/median/max: dagger 11/30/44; staff 69/252/390; crossbow 75/167/254; battleaxe 6/143/261.
- Adaptive effect scales down sparse dagger/small poses and up for large masks. Candidate only: dagger may become too small; large staff/axe can be dense. Need semantic-region tuning, no acceptance yet.
- Package: `ProceduralWeaponFX_Stage23_AdaptiveFireScale.zip`; SHA-256 `13781759f4cb6551dc7d52384eda29dee4450e7f94d43c0f161790b855af8e2c`.
- Offline only; no runtime chronology/frame index/draw transform, Java/Smali hook, APK build/install, or in-game test. Native textures unchanged.


## Stage26 — rendered anchor comparison (2026-12-01)
- Compared four real-weapon anchor strategies across 224 cells: Uniform, Broad-zone, Endpoint, Hybrid. Alpha-only mask threshold >8, components <3 pixels removed; Stage23 adaptive scale retained.
- Mean per-cell overlay alpha/pixels alpha>8: Uniform 37,268 / 592; Broad 31,552 / 521; Endpoint 32,103 / 528; Hybrid 36,941 / 589. Density proxies only, not perceived quality.
- Visual result: no universal winner. Dagger masks too sparse for robust differences; Broad may omit tiny parts. Staff broad-zone focuses wide areas but can miss narrow portions. Crossbow/battleaxe vary by pose. Uniform baseline; Hybrid candidate only.
- Stage26 ZIP CRC PASS; SHA-256 `76ab354966873147e3a037aa6a059be32251033771aed435e3f71e3e9b5a58e1`.
- No runtime/Java/Smali/APK/in-game changes or tests. Next: test lower-density hybrid ratios and sparse-mask glow-only fallback.


## Stage27 — hybrid density and sparse glow (2026-12-01)
- Tested uniform anchor density 8% vs 12%, Hybrid broad-zone ratio 50/65/80, and sparse glow-only on 224 cells.
- Mean alpha sum / pixels alpha>8: U8 31,354/520; U12 37,268/592; H50 36,696/586; H65 36,941/589; H80 35,926/574; glow-only 10,071/302.
- U8 reduces density ~16%; H50/H65 almost identical; H80 modestly lowers density. Glow-only too weak as standalone fallback at current settings, possible underlay only. No strategy accepted.
- ZIP CRC PASS; SHA-256 `d8caa5e88022f35b15f19019423b00e3446e84c762bc1fbc0e4377bef50097db`.
- No runtime/Java/Smali/APK/in-game changes or tests. Next: tune flame amplitude and minimum anchors for sparse masks.


## WeaponEnchantmentFX Stage28 checkpoint (2026-12-01)
- Amplitude/min-anchor sweep: 227 cells, 2,043 renders. Corrected atlas slicing to verified 140px grid (9x11 standard; crossbow 4x5); Stage27 dimensions were reversed, so no strict cross-stage metric comparison.
- Amplitude mean alpha/pixels>8: 0.75 28,989/596; 1.00 38,805/612; 1.25 48,600/644. Minimum-anchor 3/5/8: 38,347/611; 38,730/616; 39,316/625.
- No winner. High anchor floor modestly increases aggregate output. Visual review of sparse dagger/crossbow masks next. Research only; no runtime/Java/Smali/APK/game changes. Report `WeaponEnchantmentFX/STAGE28_AMPLITUDE_MIN_ANCHORS_2026-12-01.md`; ZIP CRC PASS, SHA-256 61d55fb705ccc1088567de06bbe5e084149c948131f8baba87bb957d06b431b1.


## WeaponEnchantmentFX Stage29 checkpoint
Small dagger model sweep: 69 occupied cells, 25 variants, 1,725 renders. Min anchors 5/8/12/16, height 1.25/1.5/1.75, glow 1/1.5. Baseline 5,712 alpha/113 pixels>8; strongest 18,562/321 (+225%/+183%). Density only; visuals remain narrow strokes/glow, no winner. Stage30 should improve flame geometry. Report `WeaponEnchantmentFX/STAGE29_SMALL_WEAPON_MODEL_2026-12-01.md`; source script committed; ZIP CRC PASS SHA-256 9ddc41fc03536bf4148de98dbdc9fa0ef789d49455d80aeb8edb21fe305b266. Offline research only.


## WeaponFX continuation — 2026-12-05

The latest WeaponFX source audit and subsystem cold-start are maintained separately at [WeaponFX Stage25 cold-start and audit](weaponfx/WEAPONFX_COLD_START_2026-12-05.md). Read it before continuing WeaponFX work.

Key status:
- Stage25 archive SHA-256: `1bf2978b39799d3b510a758dad143f5c44dbb976aa7517954f420dbc045424b0`.
- Stage25 R1 VerifyError correction SHA-256: `11653fb459914e42a4e7fd0a90d568dda275d1b8d44ffa6534767cbbcd49e818`.
- R1 source correction initializes generic renderer register v17 before its first reachable use. Source inspection only; no Smali assembly, APK build or device confirmation is recorded.
- The 2026-12-05 runtime log shows FXGENERIC Stage22, FXDIAG Stage61 and FXBOW Stage18B, but no Procedural Motion diagnostic. It does not prove Stage25/R1 installation.
- Stage25 currently varies parameters of the existing mask-bound sinusoidal spiral (about 0.85–1.15 multipliers). It is not yet an independent particle-life/turbulence simulation.
- Next: verify installed file set, add low-volume motion diagnostics, cache per-weapon profiles to avoid repeated hashing in the render loop, then design a separate ember layer.
- Preserve the working Shortbow and Zweihander paths; do not merge them into the generic renderer.

Raw logs, APKs and proprietary game assets remain excluded from GitHub.


### WeaponFX diagnostic candidate — Stage25 R2 (2026-12-05)

- Patch ZIP: `WeaponFX_Stage25_R2_MotionProfileDiagnostics_2026-12-05.zip`, SHA-256 `4ad20882104dc774b7148bf9377b1ff0e5be098e7836f6c5f5ee66ccde6c4f74`.
- One-file replacement: `WeaponFXMotionProfile.smali`, applied on top of Stage25 R1 only.
- Adds low-volume `WFXMOTION_PROFILE` records for channel -1 and channel families 0–3, including weapon key, channel, multiplier and session seed.
- Static inspection/ZIP CRC passed. No Smali assembly, APK build or device test. Runtime confirmation pending.
- Detailed subsystem handoff: [WeaponFX cold start](weaponfx/WEAPONFX_COLD_START_2026-12-05.md); [R2 patch notes](weaponfx/WEAPONFX_STAGE25_R2_MOTION_DIAGNOSTICS_2026-12-05.md).
