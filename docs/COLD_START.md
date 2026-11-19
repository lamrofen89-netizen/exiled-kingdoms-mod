# Cold-start handoff: Exiled Kingdoms Android mod

**Last updated:** 2026-11-17 (release-focus checkpoint)  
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

## Current source baseline (2026-11-17)

User-supplied archive: `smali.zip`

- Size: 5,626,181 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC: passed.
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`

Key file hashes:
- `smali/net/fdgames/mod/GroundLootBridge.smali`: `857e79cbd7caa5d6766fd7c71a314566c52100c673b35bb34daf544d97c207c2`
- `smali/net/fdgames/mod/ItemStatusManager.smali`: `5285ca0a59ee2deea6fd259cfe6bd503a6c21c712fd171569e849653df3b5f5b`
- `smali/net/fdgames/mod/GroundLootPickupBridge.smali`: `6440decf212f13d5841503ac33091431dafbcf831038625380cf571b56e640cf`

This supersedes the baseline recorded in the 2026-11-13 audit. Never use old Smali hashes as the current base.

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
