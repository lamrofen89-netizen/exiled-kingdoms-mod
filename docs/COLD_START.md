# Cold-start handoff: Exiled Kingdoms Android mod

**Last updated:** 2026-11-21 (latest Smali archive and ItemManager physical consistency patch runtime confirmation)  
**Current authoritative status:** this file and the linked current documents. Historical notes must not override the latest source archive or newer runtime evidence.

This is the entry point for a new ChatGPT conversation after an unexpected loss of the active dialogue. Read this file first, then the linked documents. The repository is for the Exiled Kingdoms: Enhanced Edition Android/Smali mod only.

## Project identity and repository

- Game: Exiled Kingdoms: Enhanced Edition, Android.
- Work level: Smali patching, audits, helper classes, hooks and in-game validation.
- GitHub repository: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod
- Default branch: `main`; repository is private.
- Repository maintenance is delegated to ChatGPT under `GITHUB_MAINTENANCE.md`.
- Deobfuscation reference: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/deobf
- Decompiled logic reference: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/decompiled
- Both reference repositories are lookup aids only. Verify every signature and behavior against the exact current Smali archive.

## Current working source baseline — 2026-11-21 20:35

User-supplied archive: `smali.zip`

- Size: **5,645,526 bytes**
- ZIP entries: **4,943**
- Smali files: **4,726**
- ZIP CRC: passed.
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`

This archive supersedes the earlier 2026-11-21 source SHA `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`. The one-file ItemManager VerifyError correction is now byte-integrated. Five other ItemManager classes changed and `ItemManagerPhysicalResolver.smali` was added in the same archive; those additional changes are tracked separately and need review. See the [source baseline matrix](SOURCE_BASELINE_MATRIX.md) and [ItemManager patch ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md).

## Mandatory working rules

1. Inspect the latest user-provided Smali archive before any code change; calculate SHA-256 and ZIP CRC.
2. Use Python for Smali extraction, analysis, edits, diffs, register checks, hashes and ZIP validation.
3. Prefer new helper classes and narrow hooks; minimize changes to original game classes.
4. Verify every class, field, method, constructor and invoke signature against the exact current archive. Do not invent signatures.
5. Preserve vanilla game logic and all previously confirmed scenarios.
6. Recalculate register usage when changing `.locals` or parameters; check register bounds, labels, branch targets and invoke forms.
7. Patch ZIPs contain only new or modified files. Do not package the full project unless explicitly requested.
8. Distinguish static inspection, static validation, APK build, installation, launch and scenario-specific runtime confirmation.
9. Never claim an APK was built or tested unless actually done.
10. Do not upload raw debug logs, APKs, proprietary assets, saves, credentials or signing keys.

## ItemManager invariants

- ItemManager is an identity/ownership foundation, not the future forge/upgrading system.
- Physical stackability and InstanceId eligibility are separate properties.
- Physical stackability controls whether items merge in a slot.
- InstanceId eligibility controls whether an item receives an individual identity record.
- Not every non-stackable item is eligible for InstanceId. Deepfrost Cognac (itemId 5037) is a confirmed non-stackable potion that must not be treated as an equipment identity candidate.
- Use the existing `ItemStatusManager.shouldSkipInstanceId(I)Z` guard when the question is InstanceId eligibility. Do not substitute it for physical stackability checks.
- One eligible equipment item = one InstanceId; preserve that ID through transfers.
- Never regenerate a valid ID during bind, save/load, reorder or transfer.
- Keep Hero and Companion owners distinct.
- Ground pickup is Hero-only. Do not broaden `GroundLootPickupBridge` into a universal transfer bridge.
- Use exact slots for identity-sensitive removal and transfer.
- Do not casually use overwrite-capable transfer helpers or global removal hooks.

## Latest confirmed fix: Deepfrost Cognac Ground Loot

- Patch: `DeepfrostCognac_GroundLoot_InstanceEligibility_patch_v1.zip`
- Patch SHA-256: `15a6e7d923ba593f26e3a9479fc87bdd3ae2f5973e088650221ff35c8dac84e9`
- Seven modified Smali files; see [audit journal](audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md).
- Root cause: a physical non-stackable check was incorrectly used as an InstanceId eligibility check. The attempted ineligible identity transfer caused the ground-loot merge to fail and left an empty/unusable bag.
- Fix: preserve physical merge behavior, but use the separate eligibility guard for identity operations.
- User runtime result (Log 10): loaded a save in the previously empty bags; Cognac appeared and all tested operations worked. The issue is confirmed resolved.
- APK build is not claimed.

## Other audit history and current caution

- [Historical journal: Logs 67, 69 and 73 (2026-11-13)](audits/ITEMMANAGER_LOG67_69_73_2026-11-13.md) records the earlier Dagger of Poison TAKE ALL identity-creation issue. It belongs to an older source baseline.
- [Historical Ground Loot audit v4](archive/GROUND_LOOT_ITEMMANAGER_AUDIT_v4_HISTORICAL.md) is reference only.
- Earlier Ankh of Life and Black Shard cleanup concerns are not automatically confirmed against the current baseline. Recheck the exact 2026-11-17 Smali before treating them as active defects.
- Armor-set audit is paused until ItemManager is complete and equipment upgrades are implemented.
- Hybrid mod map/asset research remains a separate workstream. Do not merge it into ItemManager documentation.
- Dungeon generator documentation also remains separate.

## Complete ItemManager audit archive (GitHub)

The [patch registry and Smali change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md) records exact patch hashes and file-level source matches. The [finding status crosswalk](itemmanager-audit/FINDING_STATUS_CROSSWALK.md) maps historical findings to later changes and identifies still-open items and stale register entries. Use it before treating an old finding as current or reapplying any patch.

The [latest release-focus checkpoint](itemmanager-audit/updates/ItemManager_Release_Focus_2026-11-17.md) narrows current work to demonstrated ItemManager identity defects and persistence/rebind; it explicitly excludes unrelated quest/loot-generation research.\n\nThe full audit source archive is now stored at [docs/itemmanager-audit/](itemmanager-audit/README.md). Start with its [AI-agent audit protocol](itemmanager-audit/protocol/README_ItemManager_Audit_Protocol_AI_Agents.md) and [source-baseline matrix](itemmanager-audit/BASELINE_MATRIX.md). The archive includes all 19 documents from the Library folder, the separate v1.31/v1.32 continuation files, both InstanceId eligibility ADRs, dated finding updates, LoadLifecycle notes, all three roadmap snapshots, and the chronology correction handoff. Duplicate unversioned copies of roadmap v1 were content-matched and stored once.

**Compatibility warning:** the original Library audit set is tied to historical Smali SHA-256 `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0` (2026-11-14/15), not the current 2026-11-17 source SHA `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Historical audit text is preserved unchanged. Recheck every code-level observation against the current archive before implementation.

## Read these documents next

1. [Current project status](PROJECT_STATUS.md)
2. [Source baseline matrix](SOURCE_BASELINE_MATRIX.md)
2. [ItemManager architecture and audit status](ITEM_MANAGER.md)
3. [Project rules](PROJECT_RULES.md)
4. [GitHub maintenance policy](GITHUB_MAINTENANCE.md)
5. [Audit index](audits/README.md)\n6. [Complete ItemManager audit archive](itemmanager-audit/README.md)\n7. [ItemManager source-baseline matrix](itemmanager-audit/BASELINE_MATRIX.md)
6. [Latest Cognac audit](audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md)
7. [Historical Logs 67/69/73 audit](audits/ITEMMANAGER_LOG67_69_73_2026-11-13.md)
8. [Patch index](../patches/README.md)
9. [Hybrid research cold start](research/HYBRID_COLD_START.md) only when explicitly continuing Hybrid research

## Immediate next tasks

1. Continue ItemManager audit against the exact 2026-11-17 archive, not old source snapshots.
2. Re-audit identity-sensitive transfer/removal, persistence/rebind and quickbar paths.
3. Recheck the historical Ankh of Life and Black Shard cleanup hypotheses before proposing changes.
4. Record every new runtime scenario and update the audit journal.
5. Do not resume armor-set audit until ItemManager is stable and the equipment-upgrade system exists.

## Repository maintenance

Follow [GITHUB_MAINTENANCE.md](GITHUB_MAINTENANCE.md). Keep the repository private. Preserve historical audits as historical; update current status and cold-start documents when new evidence arrives. Publish summarized evidence and hashes, not raw logs.


---

## Continuity addendum — 2026-11-19 (DoubleTap patch and listener topology recovery)

### Exact historical patch state

- Materialized and compared `Companion_Grimoire_DoubleTap_Unequip_patch_v1.zip` with the current `f3bb...` Smali source.
- Patch SHA-256: `9b7d018d7d39dfb79865a83330546ed752bbb48a8826872ca253726756545604`; two files only: `GrimoireCompanionGearV5.smali`, `GrimoireCompanionGearV5$SlotTap.smali`; ZIP CRC passed.
- It is not integrated in the current archive. It is static-only; no independent Apktool build, install or runtime confirmation.
- It replaces immediate same-slot unequip in `showSlotTooltip` with selection-only behavior, adds `handleEquipmentSlotDoubleTap(I)V`, and uses per-`SlotTap` `SystemClock.uptimeMillis()` to recognize a repeat within 450 ms. The handler rechecks selected slot and physical item ID before moving the item to the bag.

### Newly verified Scene2D listener topology

- Current `makeSlot(...)` attaches `SlotTap` and then `BagDrag` to every equipment Table. The same Table has a userObject target code 200..211.
- `BagDrag.touchDown` accepts an occupied equipment slot as a drag source. `touchDragged` starts the drag after squared pointer movement exceeds 50.0 (about 7.1 stage units).
- Occupied equipment cells therefore have overlapping selection and drag listeners. This is a concrete source fact and a plausible explanation for inconsistent tap selection, but it is not yet proven that one listener suppresses the other. Next inspect/diagnose actual Scene2D event delivery and listener arbitration. Do not remove equipment drag support.
- Empty cells have SlotTap but no BagDrag touch focus because the physical equipment item is zero. Their failure to become selected remains directly explained by `showSlotTooltip` returning early on empty itemId.

### Quickbar correction

- The current source proves Companion Quickbar assignment is limited to eligible consumables (ItemType `j` and non-null `OnEquip`). It is not a weapon/armor quickbar. Therefore Companion weapon/equipment→Quickbar rejection is not an active defect under the existing design.
- The “Привязать” command exists conditionally: select an eligible consumable from the companion bag, then select a Quickbar cell; only then can the card show the action. Verify the actual user flow rather than marking the command absent globally.
- Preserve independent Quickbar cell bindings; `setSlotIndex` clears another cell's duplicate reference to the same bag index.
- Hero equipment → Quickbar remains user-confirmed working and out of scope.

### Immediate continuation

1. Resolve event delivery/arbitration for `SlotTap` + `BagDrag` on occupied equipment cells.
2. Keep the historical DoubleTap patch as an uninstalled/static candidate until listener behavior and current user test expectations are resolved.
3. Do not spend further time trying to bind weapons/armor to the Companion consumable Quickbar unless the project owner explicitly changes its design.
4. Keep ItemManager and unequip transaction logic untouched while diagnosing UI input.

See [the detailed 2026-11-19 source audit](grimoire-unification/updates/2026-11-19_companion_selection_quickbar_source_audit.md).

---

## Continuity addendum — 2026-11-19 (Companion Grimoire source audit)

This is the newest source checkpoint and supersedes the older main-mod baseline for Grimoire work.

### Newest user-uploaded Smali archive inspected

- File: `smali(20261119-083834).zip` (uploaded as `smali.zip` in the current conversation).
- Size: 5,630,815 bytes.
- ZIP entries: 4,937.
- Smali files: 4,720.
- ZIP CRC: passed.
- SHA-256: `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- This supersedes `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d` as the newest uploaded source for current Grimoire investigation. The old SHA remains historical; do not edit against it.
- No Smali files were changed in the audit; no APK build/install/runtime test was performed.

### Recovered Companion Grimoire findings

See [2026-11-19 Companion selection and Quickbar source audit](grimoire-unification/updates/2026-11-19_companion_selection_quickbar_source_audit.md).

- Log 19 user report: tests 3–6 failed; equipment tap only selected; same-slot double tap did not move item to bag; another occupied equipment slot did not become selected; empty equipment slots did not highlight.
- `showSlotTooltip(I)V` has an immediate return for an empty equipment slot, directly explaining why empty slots cannot be selected by this path.
- `showSlotTooltip(I)V` immediately calls `unequipSlot(I)V` on repeated same-slot/same-item selection. No 450 ms threshold exists in current Companion source.
- `SlotTap.tap(...)` calls `tapEquipmentSlot(I)V` then `showSlotTooltip(I)V`, except after successful bag→equipment equip. It ignores tap-count/button arguments and contains no double-tap timing.
- `tapEquipmentSlot(I)V` only equips a selected backpack item into an empty compatible slot. It does not implement equipment selection switching.
- For a different occupied equipment slot, `showSlotTooltip`'s normal branch should set the new selected slot and render. The Log 19 report that it did not switch is therefore not fully explained by the method body; inspect Scene2D listener delivery/arbitration before editing.
- `makeSlot` attaches `SlotTap` to equipment Tables, including empty ones. Current empty-slot highlight is only the accepted-target state for an eligible selected backpack item, not generic empty-slot selection.
- Historical `Companion_Grimoire_DoubleTap_Unequip_patch_v1.zip` is static-validated only; build/install/application after Log 19 is not confirmed. The current archive does not contain its 450 ms logic.
- The Companion Quickbar “Привязать” action exists in source. It is conditional: selected backpack item must pass `canSelectedBind()` (ItemType `j` and non-null `OnEquip`) and a Quickbar cell must have been selected (`targetQuickbarSlot >= 0`). Quickbar is for eligible consumables, not weapons/armor.
- `CompanionQuickbarHooks.setSlotIndex` prevents one bag index from being assigned to multiple Quickbar cells. The five assignments are bag indices, not stable item identities. Notifications across all bag mutation paths remain an open audit item.
- Hero equipment → Quickbar works. Do not modify it.

### Next step

Resolve why another occupied equipment slot fails to become selected at runtime by inspecting Scene2D listener registration/arbitration against this exact archive. Then compare the historical DoubleTap patch payload to this baseline. Do not change ItemManager/unequip transaction logic. Only after the event-path contradiction is resolved should a narrow UI patch be prepared. Preserve the prior test matrix and update this file immediately after each result.

---

## Continuity addendum — 2026-11-19 (GitHub recovery checkpoint)

This is the newest repository handoff update. It supersedes stale status wording above where they conflict. GitHub connector access was rechecked in this session: private repository reads, search, recent commit history and file updates are available. Latest observed repository commit before this update: `7effd9d85ad08c844e2cf961ecaaf7cfaff2995b` (2026-11-19 15:43:39 UTC). The cold-start must be updated at each meaningful checkpoint, not left until a long investigation ends.

### Recovery and continuity status

- The prior dialogue “Аудит холодного старта” ended unexpectedly at the context limit. Its latest context was partially recovered through conversation history, and the GitHub records were re-opened. Do not treat a short memory summary as a replacement for source logs or exact Smali findings.
- The canonical continuation is this file. At the start of every resumed session, read this file, `PROJECT_STATUS.md`, and the relevant subsystem journal. Reconcile them against the newest user corrections and current source archives.
- The latest recovered Grimoire correction remains binding: **Hero equipment → Quickbar works**. Do not report it as broken or modify it.
- Grimoire work still requiring continuation is Companion weapon/equipment → Quickbar, Companion equipment selection/double-tap behavior, empty equipment-slot highlighting, and verification of the reported missing “Привязать” command. These are reported/open, not all independently revalidated in this session.
- Companion accessor crash fix remains user-confirmed resolved. Log 16 and Log 19 support ItemManager/slot integrity for their tested operations; they do not prove UI parity.
- The v2 Companion equipment drag patch is static-validated only, not independently built or runtime-tested against the 2026-11-19 source. The unified bag movement v1 patch remains abandoned.
- Keep the previous Hero interaction audit intact. The Grimoire README correctly records that the prior audit exists but is not fully reproduced in the repository; do not restart that research from zero.

### Hybrid research latest checkpoint

- Hybrid research is split into `HYBRID_RESEARCH.md` plus numbered volumes 1–5. Volume 5 is the current detailed source for Dungeon Trials, active family classification, map/world data, damage integration and UI arbitration. The cold-start index is `research/HYBRID_COLD_START.md`.
- The Hybrid cold-start records the latest available active archives as `smali(20261119-083834).zip` SHA `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`, `rules(8).zip` SHA `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`, `world(6).zip` SHA `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8`, and `tmx(4).zip` SHA `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8`. These are the latest *available in the Hybrid research Library snapshot*, not an assertion that they are newer than every later upload. Recheck before implementation.
- Volume 5 reports no active `DungeonTrials`, `DungeonDialog`, `MobAbilities` or `MobQuirks` implementation in the active source. It maps the candidate active integration points, active data and unresolved runtime checks. This is research only.
- Project-owner decision remains: disable Hybrid potion use in `MobTactics` and replace it with the mod's own potion-use mechanics. Do not port Hybrid's free direct-heal branch or overwrite active `AIWrapper` consumable behavior.
- Hybrid GameHud/UI base research is already documented in Volume 1 and earlier reports. Do not repeat it without a specific unresolved dependency.
- No Hybrid implementation, patch, APK build or runtime test is implied by these research findings.

### Current active Smali baseline for the main mod

- The authoritative project baseline remains the user-supplied 2026-11-19 `smali.zip`: 5,629,305 bytes; 4,936 ZIP entries; 4,719 Smali files; ZIP CRC passed; SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.
- Before any Smali edit, verify that exact archive is mounted in the current Project/files and recompute SHA-256 + ZIP CRC. Do not substitute the separate Hybrid research snapshot above.

### Next actions after this checkpoint

1. Continue from the recovered “Аудит холодного старта” findings and existing Grimoire notes. Recover exact prior observations where available; do not repeat completed Hero/GameHud research.
2. Reconcile Companion Quickbar/selection findings with the current 2026-11-19 Smali source before editing.
3. Keep a patch lineage ledger: source SHA → verified methods/signatures → patch files/SHA → static checks → Apktool status → installation/launch → user scenario results.
4. Update this file and the relevant subsystem journal immediately after each meaningful finding, patch, or test. Update `PROJECT_STATUS.md` when the overall active work/status changes.

---

## Continuity addendum — 2026-11-19 (supersedes stale sections above)

This addendum is the newest handoff state. Where older text in this file conflicts with this section or the linked current status, this section and `PROJECT_STATUS.md` take precedence. Keep this file current after every meaningful audit, patch, test, or decision so a new conversation can resume without reconstructing the chain from chat history.

### Current authoritative Smali baseline

- User-supplied `smali.zip`, latest upload 2026-11-19.
- Size: 5,629,305 bytes; 4,936 ZIP entries; 4,719 Smali files.
- ZIP CRC: passed.
- SHA-256: `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.
- This supersedes both the 2026-11-17 baseline above and the historical Grimoire patch-preparation base `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`.
- Before any code edit, verify that this exact archive is available in the current Project/files and recompute SHA-256 and ZIP CRC. Do not assume the GitHub-recorded archive is mounted in a new conversation.

### Grimoire / Quickbar continuity

- Overall design remains: one shared interaction model for selection, drag state, hit testing, accepted targets, drag ghost and movement intent, with separate Hero and Companion destination adapters. UI must not own ItemManager InstanceIds or persistence records.
- Preserve Companion-specific ring selection, offhand/two-handed rules and class eligibility. Do not redesign the accepted overall Grimoire appearance.
- Prior work already investigated Hero Grimoire event handling in the conversation “Аудит холодного старта”. Do not restart that audit from zero. Recover its latest findings and compare them with the linked implementation notes before extending the investigation.
- **Confirmed correction from the user:** Hero equipment → Quickbar works. It is not a defect and must not be listed as broken or modified.
- Outstanding Companion Quickbar investigation: Companion weapon → Quickbar and Companion equipment → Quickbar were reported not working in the earlier audit; verify exact current path/results before changing code. The “Привязать” command was reported absent on Hero and Companion; verify the last observed state before treating it as an active defect.
- Quickbar cells must have independent bindings. A prior bug allowed one item/slot to appear assigned to all cells; do not regress this.
- Existing patch history: `Grimoire_Companion_Equipment_Drag_patch_v2.zip` (SHA-256 `8f9e742a1c386b7d5f1c1399cd4979f83071e66f0554ac3ac50433af4945d540`) passed static checks, but was not independently assembled with Apktool or runtime-tested against the 2026-11-19 baseline. It changes only `GrimoireCompanionGearV5.smali` and `GrimoireCompanionGearV5$BagDrag.smali`. Do not describe it as runtime-confirmed.
- `Grimoire_Unified_Bag_Movement_patch_v1.zip` is superseded/abandoned. Do not install or combine it.
- Companion selected-item accessor fix resolved the reported `IllegalAccessError`; user confirmed the crash was gone. Log 16 showed correct unequip commits and InstanceId preservation when removing equipment to the bag. Log 19 showed physical Companion equipment/bag slots matched ItemManager records and InstanceIds. These do not establish that all tap/selection/Quickbar UI scenarios work.
- Known Companion UI symptoms from the latest reported tests: tests 3–6 failed; double tap did not remove the selected item; tapping another equipment slot did not change selection; empty equipment slots did not highlight. Analysis attributed these to UI event/selection logic, not demonstrated ItemManager record corruption. Do not conflate “снять предмет” with a separate operation from “снять предмет в сумку”.
- The previous audit found Hero double-tap behavior uses the same slot plus a 0.45-second threshold; Companion `showSlotTooltip()` had different behavior and could unequip on repeated same-slot selection without a time threshold. Treat this as a prior source finding to revalidate against the 2026-11-19 archive before editing.
- `docs/grimoire-unification/README.md` previously said no complete prior Hero/Companion audit was found. That statement is incomplete in light of the prior “Аудит холодного старта” work. The README must not erase or misrepresent that earlier research; distinguish prior audit evidence from the later unification design and implementation stages.

### Hybrid research continuity

- Hybrid is a separate research workstream. Its cold-start is `research/HYBRID_COLD_START.md`, and its main journal is `research/HYBRID_RESEARCH.md`. Keep it separate from ItemManager, Grimoire and dungeon-generator documentation.
- Hybrid UI/GameHud infrastructure was already researched in depth in the previous dialogue and reports were uploaded to GitHub. Do not repeat the base GameHud audit unless a specific unresolved dependency requires it.
- Owner decision: disable Hybrid potion use in `MobTactics` and replace it with the active mod's own potion-use mechanics. This is a porting constraint, not permission to alter the active AIWrapper/potion implementation during research.
- The Hybrid research journal is large; use numbered continuation volumes when needed rather than endlessly growing one file. Keep `HYBRID_COLD_START.md` as a concise index to the current volume(s), active findings and next steps.
- No Hybrid feature port or runtime test is implied by the research documents unless separately recorded as completed.

### Recovery protocol after a lost or truncated dialogue

1. Read this file, then `PROJECT_STATUS.md` and the relevant subsystem cold-start/journal before acting.
2. Inspect the latest user messages from the prior dialogue when the user references earlier work; do not substitute a summary for exact source findings when the conversation can be recovered.
3. Reconcile the repository journal with the latest user corrections and runtime logs. User-confirmed corrections override mistaken assistant summaries.
4. Maintain an explicit chain for each patch: source archive + SHA → inspected methods/signatures → intended change → changed-file list → patch ZIP + SHA → static checks → Apktool build status → installation/launch status → scenario-by-scenario user runtime results.
5. Mark each statement as confirmed by source, static-only, built, or user-runtime-confirmed. Keep hypotheses and untested scenarios separate.
6. After every meaningful stage, update this cold-start file and the relevant subsystem journal/status in the same work session. Do not wait until the end of a long investigation.
7. Never infer that a patch was applied or tested merely because a later Smali archive contains similar code; establish file-level correspondence and record the evidence.

### Immediate continuation point

Resume by reconciling the latest “Аудит холодного старта” findings with the current GitHub Grimoire notes and the 2026-11-19 source baseline. Do not edit Smali until the exact archive is present and the relevant event paths/signatures are verified. Keep Hero equipment → Quickbar untouched. Then continue only the unresolved Companion Quickbar and Companion selection/highlighting cases, preserving the prior test matrix and patch lineage.


---

## Continuity addendum — 2026-11-20 (Companion equipment tap/drag arbitration patch)

### New authoritative Smali baseline

- User-uploaded `smali.zip`: 5,631,101 bytes; 4,937 ZIP entries; 4,720 Smali files; ZIP CRC passed.
- SHA-256: `593a6bd44d472214b820ccfc2bcee827e85e19c2a46080824206ed0101d7543f`.
- This supersedes the previous Grimoire baseline `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.

### New exact Scene2D finding

- `Actor.notify` iterates listeners in registration order.
- `Stage.addTouchFocus` appends focus entries; `Stage.touchUp` snapshots and processes them in array order.
- Equipment cells previously registered `SlotTap` before `BagDrag`. Consequently SlotTap's GestureDetector could process tap before BagDrag marked an equipment-origin drag as ended.
- The patch reverses registration order for equipment only, marks equipment-origin drag completion before drop resolution, clears stale suppression at the next SlotTap touchDown, and clears it after normal SlotTap touchUp even if GestureDetector did not emit tap.
- Synthetic touch-focus cancellation is excluded from setting the suppression flag.
- Exact method signatures and callback dispatch were checked against the same archive.

### Patch

- `Companion_Equipment_DragTap_Order_patch_v1.zip`
- SHA-256: `057f84f3d4c5a6da727d0bc37e6f30f3d7adae6797493301855cb71edf704b0a`
- Three modified Smali files only: `GrimoireCompanionGearV5.smali`, `GrimoireCompanionGearV5$BagDrag.smali`, `GrimoireCompanionGearV5$SlotTap.smali`.
- ZIP CRC and static label/register checks passed.
- No Smali assembler/Apktool build, APK installation, launch, or runtime test was performed.
- DoubleTap remains unresolved because per-listener timestamp state is destroyed by render. Empty-slot selection remains a separate UX behavior. The Log 19 failure to switch between occupied slots is not yet explained by the source and must be tested separately.
- Full evidence and runtime matrix: [2026-11-20 patch audit](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).

### Immediate next step

Have the user apply this three-file patch to the exact `593a6bd4...` baseline, build/install it, and run the focused drag/tap matrix in the linked journal. Do not claim success before runtime results. Keep ItemManager, InstanceId, Hero Grimoire, Backpack and Quickbar behavior out of scope except for regression checks.


## Build correction — Companion DragTap patch v1.1 (2026-11-20)

- User's Apktool M 2.4.0-261111 build of patch v1 failed with `Invalid register count: 6. Must be between 0 and 5`.
- Root cause: two `invoke-super` instructions in `GrimoireCompanionGearV5$SlotTap.smali` used six registers in the non-range form.
- Corrected both to `invoke-super/range {p0 .. p5}`; exact parent callback signatures were verified in the active source archive.
- Replacement: `Companion_Equipment_DragTap_Order_patch_v1_1.zip`, SHA-256 `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`. Same three-file payload as v1; replace all three files. ZIP CRC passed.
- v1 is superseded. v1.1 has not yet been built or runtime-tested; await the user's next Apktool result.
- Detailed correction appended to [the 2026-11-20 patch journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).

---

## Continuity addendum — 2026-11-20 (DragTap v1.1 runtime results and scope correction)

### Current user Smali archive

- `smali(20261120-042606).zip`
- Size: 5,631,491 bytes; 4,937 ZIP entries; 4,720 Smali files.
- ZIP CRC passed.
- SHA-256: `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`.
- The three v1.1 patch files were verified byte-for-byte against this archive.

### DragTap v1.1 runtime results

- Patch SHA-256: `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`.
- User reports cases 1–6 passed.
- Case 7 is confirmed from Log 20: Adaon's equipment item `itemId=101`, `instanceId=85`, moved from equipment slot 105 to backpack slot 5 retaining `instanceId=85`; slot 105 was cleared and `COMPANION_UNEQUIP_COMMITTED` was logged.
- This is evidence for the specific tested item and transaction, not a blanket guarantee for every equipment type.
- No APK build status is inferred beyond what the user explicitly reports.

### Critical scope correction

DragTap v1.1 is a narrow event-order fix. It does **not** fix the main Companion Grimoire problems and must not be described as completing Companion Grimoire or Hero parity.

Keep these as separate open issues:
1. DoubleTap behavior and durable timing state across render/recreation.
2. Empty equipment-slot selection/highlighting.
3. Remaining Companion equipment selection behavior and broader interaction consistency.
4. Any unverified differences from Hero Grimoire interaction behavior.

The user's statement that cases 1–6 passed applies to the DragTap test matrix; do not silently reinterpret it as proof that every historical Companion Grimoire defect is fixed.

### Next work

Continue a separate Companion Grimoire UI audit against the exact `smali(20261120-042606).zip` archive. Keep ItemManager, InstanceId creation/transfer rules, and existing unequip transactions unchanged. Use narrow UI hooks or helper code where possible, and update the Grimoire journal after each verified stage.

---

## Continuity addendum — 2026-11-20 (Companion Grimoire follow-up source audit)

Against the latest user archive `smali(20261120-042606).zip`, SHA-256 `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107` (4,937 ZIP entries; 4,720 Smali files; ZIP CRC passed):

### Confirmed findings

- Companion DoubleTap is not missing: `SlotTap` contains a 450 ms timer and calls `handleEquipmentSlotDoubleTap(I)V`. The defect is timer lifetime. First-tap selection calls `showSlotTooltip()` → `render()`, which clears/rebuilds the equipment tables and creates new `SlotTap` objects. Listener-owned `hasLastTap/lastTapTime` is lost before the second tap. Hero stores equivalent state on its persistent `GrimoireGearV5` controller.
- Companion empty equipment slot taps return early in `showSlotTooltip()`. Hero handles empty-slot taps: equip a compatible selected bag item, otherwise clear selection and show localized empty-slot feedback.
- Companion already highlights compatible empty equipment targets for a selected bag item. Preserve its companion-specific class eligibility, slot mapping, ring handling, and two-handed/offhand restriction. Do not add a permanent generic empty-slot selection highlight: Hero does not do that.
- Occupied equipment-slot switching passed in the user's DragTap test matrix (cases 1–6). Treat it as runtime-confirmed for those tested scenarios, not an active unresolved defect.

### Next implementation stage

1. Move DoubleTap pending slot/time state to the persistent Companion Grimoire controller or a stable helper. Route taps through a parent method so render-created listeners share one state.
2. Reset pending state on long press, drag suppression, invalid/stale selection, and successful double-tap unequip.
3. Preserve the existing selected-slot + physical-item-ID revalidation before invoking the existing unequip transaction.
4. Make empty-slot taps follow Hero's selection clearing and localized empty-slot feedback, without disturbing valid bag→equipment equip or current accepted-target highlighting.
5. Keep ItemManager, InstanceId, unequip transactions, Hero Grimoire and Quickbar unchanged.

This is source audit only. No code patch, Apktool build, installation, or runtime result is claimed. See [the detailed Companion Grimoire journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).



## Continuity addendum — 2026-11-20 (new dialogue handoff: register-crash baseline)

### New authoritative Smali archive

- User uploaded the current archive as `smali.zip` for the new dialogue.
- Size: 5,632,848 bytes.
- ZIP entries: 4,938.
- Smali files: 4,721.
- ZIP CRC: passed.
- SHA-256: `647aeaec9eef2320a6ab81f28b0a63a1de89131b090536177987dee2c515a86b`.
- This archive supersedes all earlier source baselines, including `smali(20261120-042606).zip` SHA `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`. Use the newly uploaded archive for all further source inspection and edits.
- Relevant Companion Grimoire files are present: `GrimoireCompanionGearV5.smali` (175,957 bytes), `GrimoireCompanionGearV5$SlotTap.smali` (5,933 bytes), and `GrimoireCompanionGearV5$BagDrag.smali` (15,645 bytes).

### Immediate active issue: crash when opening Companion Grimoire

- The cause was already established in the preceding dialogue: **Smali register handling/count/indexing is the problem**. Do not restart the diagnosis by treating logging, Scene2D listener arbitration, DoubleTap lifetime, or empty-slot behavior as the cause of this startup crash.
- The previous assistant response incorrectly pivoted to missing Grimoire-specific logging. That was a diagnostic detour, not a new finding. General UI lifecycle logging being active does not change the already-established register diagnosis.
- Continue from the known register failure. Re-open the exact affected method(s) in this newest archive, verify `.locals`/parameter register mapping and every affected instruction, and apply the smallest register-only correction needed. Do not invent or assume the exact offending register/method from this handoff; recover it from the preceding dialogue or the concrete build/crash evidence before editing.
- Keep the already working DragTap v1.1 behavior intact. Do not alter ItemManager, InstanceId, equipment transfer transactions, Hero Grimoire, or Quickbar as part of the register fix.
- No code has been changed in this checkpoint. No APK build, installation, launch, or runtime test is claimed for this new archive.

### New-dialogue startup protocol

1. Treat the archive SHA above as the only current source baseline.
2. Recover the exact previously identified register failure from the preceding dialogue/build error, then verify the affected code against this archive.
3. Use Python for extraction, register analysis, edits, diffing and ZIP validation.
4. Before changing `.locals` or parameter usage, recalculate physical register mapping and validate invoke formats and register bounds.
5. Produce a patch ZIP containing only changed/new Smali files; do not package the full project.
6. Update this handoff and the Grimoire journal after the fix and each meaningful test result.


---

## Continuity addendum — 2026-11-20 (EquipmentLongPress recovery)

The newest user-uploaded source archive for this continuation is `smali.zip`: 5,637,419 bytes, 4,940 ZIP entries, 4,723 Smali files, ZIP integrity passed, SHA-256 `ddc7e6a0e28ac76e0d50319cce9e8a3e20305bf8ae8c6a3f045fc787e30b8a9a`. This supersedes earlier November 20 archive hashes for new Companion Grimoire work.

The user explicitly confirmed that hotfix v6 was **not applied**. Do not ask for rollback and do not recommend v6.

The current archive already contains `GrimoireCompanionGearV5$EquipmentLongPress.smali` with the correct override descriptor `longPress(Actor, FF)Z`, matching `ActorGestureListener.longPress(Actor, FF)Z`. It also contains `BagDrag.startLongDrag()V` and registers the listener on each equipment Table with the same BagDrag instance. The current equipment listener order is BagDrag → EquipmentLongPress → SlotTap.

The default ActorGestureListener GestureDetector uses a 1.1-second long-press duration. Both EquipmentLongPress and SlotTap have independent GestureDetectors and both implement longPress returning true. EquipmentLongPress starts the drag; SlotTap marks its own longPressed flag, clears pending double-tap state, and shows the slot tooltip.

A suspected render-during-drag cancellation was checked against Scene2D source. `render()` clears Table children; `Group.clearChildren()` detaches children by setting Stage/parent to null but does not call Stage.unfocus/cancelTouchFocus. Stage retains registered touch-focus records for subsequent touchUp. Therefore drag cancellation by this render is not established. No code change or patch is justified from this static audit alone.

Detailed evidence and next runtime checks: [EquipmentLongPress recovery audit](grimoire-unification/updates/2026-11-20_equipment_long_press_recovery.md). No Apktool build, APK install, launch or in-game long-press test is claimed.


## Companion Grimoire drag feedback checkpoint — 2026-11-21

- New user source baseline: `smali.zip`, 5,637,752 bytes, 4,940 ZIP entries, 4,723 Smali files, ZIP CRC passed, SHA-256 `ad57b3770d7b3c7839e0bfa9f47e1e4dc77fbae949832e5f2effed24c6426145`. This supersedes the 2026-11-20 baseline `ddc7e6a0...` for this workstream.
- User confirms equipment→backpack drag unequip works. User reports no accepted equipment-slot highlighting and no Ghost icon.
- Confirmed Ghost root cause: `Stage.touchDown()` obtains `InputEvent` from the pool, dispatches it, then returns it to the pool before returning. `BagDrag.touchDown()` stores that object in `lastEvent`; `startLongDrag()` later passes the stale pooled object to `beginGhost()`. Replace saved event with Stage + scalar stage coordinates.
- Confirmed highlight gap: `makeSlot()` selects `slot_lit` from normal selection fields only; there is no parent-owned drag item/source state available to target slot frame selection.
- Preserve `dragUnequipToBag()`, `unequipSlot()`, `moveBagSlot()`, Quickbar transaction paths and ItemManager InstanceId behavior. Implement visual feedback only.
- Detailed audit: [2026-11-21 Companion drag feedback audit](grimoire-unification/updates/2026-11-21_companion_drag_feedback_audit.md).
- Candidate visual-only patch prepared locally: `Companion_Grimoire_Drag_Feedback_patch_v1.zip`, SHA-256 `7cc0f2d78152ccd1a665a8f5568704bf16981133e1404e34f5208b358169d05a`; static checks passed, but no Apktool build or runtime test. Patch notes: `patches/Companion_Grimoire_Drag_Feedback_patch_v1.md`.
- `item_manager_debug_10.txt` only contains session start/UI lifecycle and is not useful drag evidence; raw log remains unpublished.


## Companion Grimoire drag regression review — 2026-11-21

- User tested `Companion_Grimoire_Drag_Feedback_patch_v1`: bag→equipment drag feedback, long-press Ghost, Ghost movement, and cancellation work. Equipment→backpack drop does not unequip; highlight is too faint versus hero Grimoire; bag→bag movement by drag or tap fails.
- Exact current `smali.zip` inspected as `smali(20261120-214248).zip`, size 5,638,229 bytes, 4,940 entries, CRC passed, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`. This corrects prior mistaken hash for this upload.
- Confirmed likely release defect: `BagDrag.touchUp()` calls `endDragFeedback()` → `render()` → `clearChildren()` and rebuilds slot tables before `Stage.hit()`/`findSlot()`. Resolve target before render/rebuild.
- Confirmed tap-to-move is absent: `BagTap.tap()` only opens tooltip; unlike hero `GrimoireGearV5.tap()`, it never routes a selected source to `moveBagSlot()`.
- Drag-to-move branch exists but shares the target-detection ordering issue.
- User's video `734282.mp4` is reference for stronger hero-style accepted target highlight. Companion currently only switches to `slot_lit`; hero uses explicit hover/accept feedback.
- Detailed findings and patch plan: [regression review](grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md).
- No regression-fix patch created yet. Preserve ItemManager transfer logic and working Ghost behavior.

 
## Companion Grimoire drag/drop continuation — 2026-11-21 (v2 static candidate)

- Exact active source remains `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133` (5,638,229 bytes, 4,940 ZIP entries, CRC passed). This supersedes stale Grimoire hashes in earlier paragraphs; historical entries are retained as history.
- The two files from `Companion_Grimoire_Drag_Feedback_patch_v1` are already byte-identical to this source. v1 is integrated in this source snapshot; do not reapply it. Its user test exposed three remaining issues: equipment→bag release no-op, bag→bag drag/tap no-op, and weak target highlight.
- Prepared `Companion_Grimoire_DragTap_Regression_patch_v2.zip`, SHA-256 `593cf13d09344c381a82db03821c60a0959439178c3a3d1f6815ad85685da309`, exactly two files: `GrimoireCompanionGearV5$BagDrag.smali` and `GrimoireCompanionGearV5$BagTap.smali`. It resolves target hit-test before feedback render/rebuild and adds selected-source tap-to-move via existing `moveBagSlot()`. Static checks passed; no Apktool/build/runtime test.
- v2 does **not** implement Hero-style halo rendering. Hero `GearSlot.draw()` explicitly draws the `halo` atlas region for `accept` / `hover`; Companion currently uses `slot_lit`. Keep visual parity as a separate open task; do not call v2 complete for all reported regressions.
- Patch notes: [v2 notes](../patches/Companion_Grimoire_DragTap_Regression_patch_v2.md). Regression evidence: [2026-11-21 review](grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md).


## Companion Grimoire BagTap access crash — 2026-11-21

- User reported that v2 is functionally improved but crashes. Retrieved crash report `crash_1795253490762.txt`: `IllegalAccessError` because `BagTap` directly reads private fields `selectedFromSlot`, `selectedItemId`, and `selectedSlot` from `GrimoireCompanionGearV5`.
- Prepared v3 access-fix candidate `Companion_Grimoire_DragTap_AccessFix_patch_v3.zip`, SHA-256 `efd127d1806526e12ea1f6cbb9a66881903348d1710c774f64b722dbd01e8b7d`. It adds owner method `handleBagTapTarget(I)V` to the main class and routes BagTap through it; no direct private selection-field reads remain in BagTap.
- Static ZIP/CRC and reference checks passed. No Apktool build or runtime test.
- A second report `crash_1795202745052.txt` shows a separate NPE: `cancelEquipmentSlotTap()` writes to a null receiver, called by `SlotTap.tap()`. This is not changed by v3 and needs separate verification against the exact installed source/patch stack.
- v3 notes: [patch documentation](../patches/Companion_Grimoire_DragTap_AccessFix_patch_v3.md). v2 is superseded for installation because it contains the confirmed access violation.


## Companion Grimoire tap selection correction — 2026-11-21

- Latest user source: `smali(20261121-094209).zip`, 5,638,458 bytes, SHA-256 `2cb1dd8857aa91bc80ba36c729aea4ec0e8c895f86e263617d7c9d94c0860a53`, ZIP CRC passed.
- Log 13 contains no crash. It repeatedly records `BagTap → handleBagTapTarget → moveBagSlot → Items.swapSlots` when an occupied second slot is tapped.
- Root cause: `handleBagTapTarget(I)V` did not distinguish occupied and empty destination slots.
- Patch v1 changes only `GrimoireCompanionGearV5.smali`: occupied target calls `showBagTooltip(I)V` to switch selection; empty target calls existing `moveBagSlot(II)V`. Existing ItemManager/Quickbar movement transaction is unchanged.
- Patch ZIP SHA-256: `e427b3c2d0882b070b6ea7ed84d6c097c78670ca28b6822efec0aa324f3acd76`. Static checks only; no Apktool build/runtime test.
- [Patch notes](../patches/Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.md).


## Companion Grimoire labels and Hero-style halo — 2026-11-21

- Current source baseline is the 2026-11-21 `smali.zip`, SHA-256 `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`.
- Companion already had a `slotLabel(I)` rendering path. Candidate v1 aligns its localized labels with Hero `SLOT_NAMES` terminology and adds a `GearSlotHaloDrawable` using the shared `halo` region and Hero's `sin(clock * 6)` pulse (accepted alpha 0.25–0.35; hovered alpha 0.85).
- The halo is drawn for accepted compatible equipment targets with the Hero's clock-driven alpha pulse (0.25–0.35); the hovered target uses stronger alpha (0.85). `BagDrag.touchDragged()` updates hover state through Stage hit-testing without rebuilding the Grimoire during a drag.
- Candidate ZIP SHA-256: `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`; three-file payload. Static checks only; no Smali assembly, Apktool build or runtime test.
- [Patch notes](../patches/Companion_Grimoire_Labels_Halo_patch_v1.md) and [implementation audit](../docs/grimoire-unification/updates/2026-11-21_companion_labels_halo_patch_v1.md).

## Independent ItemManager restart test — logs 16/17

- Log 16 is the first load/companion operations/save; the user confirms a full game stop. It contains two `SAVE_WRITTEN` events and one `LOAD_SUCCESS` event.
- Log 17 is the fresh-process load and further operations; it contains one `LOAD_SUCCESS` and one later `SAVE_WRITTEN` event. No `ERROR`, `EXCEPTION`, `CRASH`, `FAIL`, or `DUPLICATE` markers were found.
- Log 16 contains two Companion stale-record mismatches at Amarisa bag slots 1 and 2; the operations that touched those slots cleared/replaced them. Log 17 has no `SLOT_ITEM_MISMATCH` marker, but its physical audits still show empty slots 2, 4, 14, 16, 18 and 19 retaining ItemRecords; those records are included in the next persistence capture. Persistence survives restart, but stale empty-slot cleanup remains open.
- [Detailed restart audit](../docs/audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md).


### ItemManager empty-slot reconciliation source finding

`ItemManagerPhysicalAudit.auditBag()` deliberately skips empty physical slots and is read-only; persistence capture/restore serialize valid registry records without comparing physical inventory. Generic `Items.j(I)` cannot receive a global `clearSlot` hook because some callers transfer the record via `swapSlots()`. The stale-record issue therefore needs a separate owner-aware reconciliation design after owner binding, not a blind global clear. Details and exact source hashes are in [the log16/17 audit](audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md).


---

## Final Companion Grimoire checkpoint — 2026-11-21

**Runtime status: user-confirmed working.** The owner installed the final patch and confirmed that all reported issues are resolved.

- Hero and Companion halo rendering works.
- Companion equipment-slot captions are visible in white.
- Backpack cells do not show equipment-slot captions over item icons.
- Hero Quickbar occupied-cell tap → another occupied cell performs a binding swap.
- Companion Quickbar occupied-cell swap also works.
- No change to ItemManager transfer/identity logic is part of this checkpoint.

### Exact current Smali base

- User upload: `smali.zip`
- Size: 5,642,114 bytes; 4,941 ZIP entries; 4,724 Smali files.
- ZIP CRC: passed.
- SHA-256: `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`.

### Payload verification

- The current archive contains the exact one-file payload from `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip` (ZIP SHA-256 `cc7ced894dad3ee71c02eab8eea4485f9e34af2f145fdfeb38a9cc3d12ff9af0`).
- Three unaffected files from `Companion_Hero_Quickbar_Swap_and_Slot_Labels_patch_v3.zip` match byte-for-byte. The Drawable from v3 was later revised; do not treat the original v3 Drawable as the final version.
- The intermediate `Companion_Grimoire_White_Slot_Labels_patch_v2.zip` did not produce a visible change according to the user and is superseded by the final bag-label fix.
- The final patch ZIP is a one-file replacement. It suppresses caption rendering for backpack slot codes 300–319 while retaining equipment captions for codes 200–211.

### Current Grimoire source file hashes

- `GrimoireGearV5.smali`: `708312a85cd45441bd05f81bebafc5445a1ff6d7452132824d7814a1148c41c0`
- `GrimoireCompanionGearV5.smali`: `080322e280d99de8c2c44e03bbac61e1fc6c2f75ba3865073a35b07e4d250af6`
- `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`: `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b`
- `CompanionQuickbarHooks.smali`: `616c56a93ec59576823cb977c8a5871180260a035126080566eb921a498fcf00`

Archive CRC and byte-for-byte patch/source comparisons passed. User runtime confirmation is recorded; no APK build is claimed.

Detailed evidence: [Companion Grimoire runtime checkpoint](grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md).


---

## Consumable radial cooldown — runtime-confirmed (2026-11-21)

The owner reports that the feature works in game. The four-file patch payload is integrated byte-for-byte in the frozen source baseline above.

- Patch: `Consumable_Radial_Cooldown_patch_v1_1_register_fix.zip`
- Patch SHA-256: `d6234866dbef2c3cf7e5bddcd92e7acb9814ec7a90d6c0e2b84f25f39c242293`
- Preparation base: `smali(20261121-132513).zip`, SHA-256 `2c987ccee0a5768fd604d28e33da7802f3ac0c40777305bd096f8850a0f6d3bf`
- The v1.1 correction fixed the v1 assembler error `Invalid register: v18`.
- Payload paths: `smali/e/a/a/CooldownRadialRenderer.smali`, `smali/net/fdgames/mod/CooldownCounterHooks.smali`, `smali/net/fdgames/mod/CompanionCooldownCounterActor.smali`, `smali/net/fdgames/UI/Windows/GrimoireGearV5$GearSlot.smali`.
- Runtime-confirmed behavior: independent Hero/Companion consumable cooldowns; four in-game seconds; radial dark overlay progressively reveals the icon; no numeric counters; Grimoire slots and Quickbar; pause follows game time while Grimoire is open.
- The visual overlay preserves item-use logic and does not capture touch input.
- Exact payload-to-current-source comparisons passed for all four files. ZIP CRC passed for the frozen source archive and patch ZIP.
- User reports successful in-game operation. Do not claim an independently performed Apktool build or APK test by the maintainer.

Patch details: [radial cooldown patch notes](../patches/Consumable_Radial_Cooldown_patch_v1_1_register_fix.md).



---

## ItemManager physical consistency correction — 2026-11-21

- Latest user-supplied raw source: `smali.zip`, 5,642,710 bytes, 4,942 ZIP entries, 4,725 Smali files, ZIP CRC passed, SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`.
- User-tested overlay: `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`, SHA-256 `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`. One replacement: `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali`, payload SHA-256 `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`.
- The crash report showed `VerifyError` in `HeroEquipmentItemBridge.onEquip`: at offset `0x52`, `v1` was Integer where Object was expected. The correction fixes typed register staging and the physical/identity swap transaction.
- The user supplied a new `item_manager_debug_4.txt` (726,831 bytes, SHA-256 `29d74091054e7699ba46c844c455dce390df3e98021f66ec45d43e0892557934`). It is **not** the historical 2026-11-17 F-012/F-017 Log 4 despite the reused filename.
- The new log contains 25 completed operations and no verifier/exception/crash markers in the custom diagnostic log. Operation 25 confirms a physical-item/ItemRecord mismatch was reconciled and committed. User reports the corrected patch built/installed and tested successfully. Do not claim an independent maintainer build.
- **Integration status:** the new 20:35 archive contains the exact patch payload byte-for-byte. Integration is confirmed. The archive also contains five other changed ItemManager classes and one new resolver, which require separate review.
- Inactive Grissenda/Amarisa ItemRecords are skipped by persistence capture when no physical slot is available. Whether these are stale orphan records or legitimate unloaded companion state is unresolved. Do not clear them globally. Test by saving with inactive companions, restarting, activating each companion, and comparing physical slots/InstanceIds.
- Detailed record: [ItemManager physical consistency audit](audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md). Patch notes: [ItemManager Physical Consistency Fix v1](../patches/ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.md).


### Current ItemManager priority after 20:35 source update

The new source adds physical-slot validation to persistence capture. It skips records when the physical slot is empty or its itemId differs from the ItemRecord, except during an in-flight ItemManager operation. The resolver maps stable owner tokens back to currently bound physical objects.

**Critical unresolved risk:** an inactive companion may have legitimate ItemRecords while its physical inventory object is not bound. Such records can be skipped from the save snapshot. Before changing code, test with known items in inactive Grissenda/Amarisa bags and equipment: save, fully stop the app, reload, activate each companion, and compare every physical item and InstanceId. Preserve a backup save. Do not globally clear or rewrite these records until the test distinguishes unloaded valid state from stale orphans.



## Cold-start correction — current accepted source and patch history (2026-11-21)

### Current source

- User archive: `smali.zip`
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`
- Size: 5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed.

### ItemManager patch state

The `HeroEquipmentItemBridge` VerifyError fix is integrated byte-for-byte. The other ItemManager source changes (`ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager`) and added `ItemManagerPhysicalResolver` are cumulative results of patches documented in this and preceding project conversations. The project owner confirms that the changes and their effects were already checked in those conversations. Treat them as accepted, previously tested source state. Do not repeat their acceptance tests or reapply their patch ZIPs absent new regression evidence.

Any older paragraphs in this handoff that label the additional ItemManager source delta as awaiting a separate review, or describe the current archive as pre-patch, are superseded by this correction. Historical archive hashes remain valid for their original snapshots and must not be overwritten.

No independent APK build from this exact current archive is claimed by the maintainer. The next work should target genuinely open findings or newly reported regressions, not replay completed tests.


## Companion Grimoire final accepted checkpoint — status correction (2026-11-21)

The final user-confirmed checkpoint supersedes older pending-status paragraphs for Companion Drag/Tap, selection, Halo and labels. Confirmed: Hero/Companion Halo; white Companion equipment labels; no equipment captions over backpack icons; occupied Quickbar cell-to-cell swap for both Hero and Companion. Do not reopen the intermediate Drag Feedback v1, DragTap v2/v3, TapSelection v1 or Labels/Halo v1 acceptance tests without a new regression report. The final current source hashes are in `patches/README.md`; older snapshot hashes remain historical only.

Detailed evidence: `docs/grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md`.


## Current next task — F-005 RestoreNull cleanup candidate (2026-11-21)

Do not repeat the user's earlier multi-save test. The exact `item_manager_debug_1(5).txt` evidence is reconciled in the F-005 audit. The next acceptance step is to build and test `ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip`, checking: pre-snapshot contains old records; `RESTORE_NULL`/unknown-version clears ItemStatusManager records; post-load Hero sync and Ground Loot bind rebuild valid records; `nextInstanceId` remains monotonic; valid version-1 import is unchanged. The patch is a one-file overlay only and is not part of current `smali.zip` until the user integrates it.


## F-016 diagnostics handoff — 2026-11-21

- Continue from current Smali SHA `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- The user is preparing tests with `ItemManager_F016_Consistency_Diagnostics_patch_v1_1.zip` (SHA-256 `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`). It replaces only `ItemManagerPhysicalAudit.smali`. Patch notes and full test protocol: [F-016 diagnostics audit](audits/ITEMMANAGER_F016_DIAGNOSTICS_PATCH_V1_1_2026-11-21.md).
- **Do not install the original v1 artifact** (ZIP SHA-256 `0d6a5b99c5d70deffff9af1daf19f02d78de51363a28b31fb690cc6b537207ec`). It had inverted InstanceId status branching. v1.1 is corrected and statically checked; no Apktool build/APK runtime test by the maintainer.
- F-016 remains OPEN. The patch only enables read-only scans and corrects InstanceId classification. It does not clean records or perform a global duplicate-ID count.
- After the user's test, inspect the complete `item_manager_debug.txt` with Python. Reconcile by owner token + physical object identity + slot role; distinguish multiple `Items` objects sharing one OwnerToken. Keep stackable-without-record as expected.
