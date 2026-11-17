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
