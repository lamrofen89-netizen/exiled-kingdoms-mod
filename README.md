# Exiled Kingdoms Mod

Private development repository for the current **Exiled Kingdoms: Enhanced Edition Android modding project**.

This repository tracks the active Android project: Smali changes, helper classes, hooks, patch archives, technical audits, and runtime test results. It is not a mirror of the game. Do not commit original APKs, proprietary assets, save files, secrets, or unfiltered debug logs.

## Project scope

- **Android / Smali modding** — UI, gameplay hooks, passive School XP, companion interfaces, and ItemManager.
- **Patch releases** — small ZIP patches containing only new or modified files.
- **Technical documentation** — verified behavior, audits, patch notes, compatibility bases, and test status.

Godot porting and unrelated experiments are outside this repository's scope.

## Current focus

The active workstream is ItemManager identity preservation for non-stackable items. The latest Log 73 audit found a Ground Loot creation gap: a fresh Dagger of Poison (itemId 575) reached the Hero backpack through TAKE ALL without an InstanceId because GroundLootBridge binds the owner but does not create a missing source ItemRecord.

See:
- [Cold-start handoff](docs/COLD_START.md)
- [Project rules](docs/PROJECT_RULES.md)
- [Current status and handoff](docs/PROJECT_STATUS.md)
- [ItemManager architecture and current audit status](docs/ITEM_MANAGER.md)
- [Latest ItemManager audit journal — Logs 67, 69 and 73](docs/audits/ITEMMANAGER_LOG67_69_73_2026-11-13.md)
- [Patch index](patches/README.md)
- [Stackable InstanceId guard audit](docs/audits/ITEMMANAGER_NO_STACKABLE_INSTANCEID_GUARD_v1.md)

## Compatibility and evidence

Every patch must name its exact Smali base and SHA-256. GitHub deobfuscation and decompiled repositories are research aids only; signatures and behavior must be verified against the actual target archive.

Static validation, APK build, and runtime confirmation are separate statuses. Never describe a patch as built or tested unless that work was actually performed.

## Repository layout

- `docs/` — project rules, status, audits, and design notes
- `patches/` — versioned patch ZIPs and patch-specific notes
- `verified-smali/` — individually confirmed Smali source components, with integration limitations documented
- `tools/` — project utilities and validation scripts

## Security and content policy

Keep this repository private unless the project owner explicitly decides otherwise. Never commit passwords, tokens, signing keys, personal save data, or account exports. Do not upload original game assets or APKs. The owner has explicitly authorized publication of the current Smali source tree to this private repository; this one-time scope exception does not authorize APKs, assets, saves, or credentials. Raw debug logs remain excluded; publish summarized evidence and hashes instead.
