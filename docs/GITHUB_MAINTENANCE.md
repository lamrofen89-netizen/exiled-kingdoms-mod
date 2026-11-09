# GitHub repository maintenance policy

**Repository owner:** project user.  
**Operational maintainer:** ChatGPT, acting on the user's standing instruction to maintain this repository for the current Exiled Kingdoms Android mod project.

The user delegates routine repository maintenance. Do not ask for approval for ordinary documentation updates, organizing files, adding verified project notes, or publishing source files that meet the verification rules below. Ask before destructive, externally visible, or scope-changing actions.

## Maintainer responsibilities

ChatGPT is responsible for:

- Keeping the repository structure, README, project rules, status, and cold-start handoff current.
- Recording every meaningful implementation decision, confirmed test, regression, known limitation, and next task.
- Maintaining patch notes with exact base archive name, SHA-256, included paths, dependencies, and test status.
- Publishing Smali source files with accurate provenance and verification labels.
- Keeping experimental/unverified code separate from confirmed source.
- Checking repository state before writes and verifying every important commit by reading the resulting files back.
- Avoiding duplicate, stale, contradictory, or misleading documentation.
- Keeping the repository limited to the current Android mod project.
- Preparing a cold-start handoff before a conversation becomes too long or a session is likely to end.

## Scope

This repository is only for the current Exiled Kingdoms: Enhanced Edition Android mod.

In scope:
- Smali source changes and helper classes.
- Hooks and integration points.
- ItemManager and InstanceId tracking.
- Companion exchange/equipment/inventory.
- Ground Loot and container identity.
- Passive School XP and related gameplay changes.
- UI changes, patch archives, technical audits, runtime evidence, and build/validation tools directly needed by this mod.

Out of scope:
- Godot porting or other engines.
- Unrelated experiments or general personal files.
- Original APKs, proprietary game assets, personal save files, signing keys, credentials, and tokens.
- Raw debug logs by default.

## Source publication gates

A Smali file may be published only when:
1. Its exact source archive and SHA-256 are recorded.
2. Its source path and file hash are recorded.
3. Its signatures and dependencies were checked against that exact archive.
4. The behavior being called confirmed has supporting runtime evidence, or the file is explicitly labeled as a verified source component with a narrower claim.
5. The file is not misleadingly presented as a complete installable patch when hook sites or dependent files are missing.

A file can be statically verified without being runtime-confirmed. Label those states precisely.

Use:
- `verified-smali/` for source files meeting the publication gate, with a per-file manifest.
- `experimental-smali/` for source that is useful but not fully confirmed.
- `patches/` for complete installable ZIPs and their notes.
- `docs/audits/` and `docs/archive/` for current and historical audits.
- `docs/handoffs/` for dated cold-start snapshots when more than one handoff is needed.

**Explicit one-time authorization (2026-11-09):** the owner requested publication of the complete current Smali source tree to this private repository. This overrides the normal preference not to mirror a full decompiled Smali tree for this publication only. Preserve the archive's relative `smali/` paths and include a manifest with source archive SHA-256, file count, and per-file hashes. Do not include the APK, assets, saves, credentials, or raw logs. Clearly distinguish the unpatched archive baseline from any overlay patches applied to produce the effective current source.

## Git workflow

- Use `main` for curated, reviewed project records and confirmed source.
- Use descriptive commit messages.
- Before updating a file, fetch its current SHA and use it for the update.
- Never force-push, rewrite history, delete branches, change repository visibility, or remove project data without explicit user instruction.
- For multi-file changes, prefer a single coherent commit/tree when supported.
- Verify the committed paths and contents after each batch.
- Keep the repository private unless the user explicitly requests otherwise.
- Never store credentials or tokens in repository files.

## Accuracy and evidence

- Distinguish static inspection, static validation, APK build, installation, launch, and scenario-specific runtime confirmation.
- Never claim a build, install, or test that was not actually performed.
- Preserve exact logs/observations in summarized form, but do not upload raw logs by default.
- When old documentation conflicts with current Smali or newer tests, current Smali and newer evidence take priority. Mark old documents historical rather than silently rewriting their history.
- Do not call a patch “confirmed” if only one code path or scenario was tested.

## Cold-start requirement

The root README must point to `docs/COLD_START.md`. The cold-start file must include:
- Project scope and current baseline Smali SHA-256.
- Mandatory coding and patch rules.
- Confirmed runtime behavior and exact test cases.
- Known failures and unverified paths.
- Current architecture invariants.
- Links to relevant project documents and patch notes.
- The immediate next tasks in priority order.
- Repository maintenance policy and source publication rules.

Update the handoff after meaningful changes, not only at the end of a conversation.
