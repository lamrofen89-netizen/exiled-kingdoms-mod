# Exiled Kingdoms Mod

Private development repository for the current **Exiled Kingdoms: Enhanced Edition Android modding project**.

This repository tracks only the active Android project: Smali changes, helper classes, hooks, patch archives, technical audits, and runtime test results. It is not a mirror of the game. Do not commit original APKs, full decompiled game trees, proprietary assets, save files, secrets, or unfiltered debug logs.

## Project scope

- **Android / Smali modding** — UI, gameplay hooks, passive School XP, companion interfaces, and ItemManager.
- **Patch releases** — small ZIP patches containing only new or modified files.
- **Technical documentation** — verified behavior, audits, patch notes, compatibility bases, and test status.

Godot porting and unrelated experiments are outside this repository's scope.

## Current focus

The active workstream is ItemManager identity preservation for non-stackable items. Current investigation includes companion exchange, companion equipment, ground-loot pickup, container ownership, and persistence/rebind.

See:
- [Cold-start handoff](docs/COLD_START.md)
- [Project rules](docs/PROJECT_RULES.md)
- [Current status and handoff](docs/PROJECT_STATUS.md)
- [ItemManager architecture](docs/ITEM_MANAGER.md)
- [Patch index](patches/README.md)

## Compatibility and evidence

Every patch must name its exact Smali base and SHA-256. GitHub deobfuscation and decompiled repositories are research aids only; signatures and behavior must be verified against the actual target archive.

Static validation, APK build, and runtime confirmation are separate statuses. Never describe a patch as built or tested unless that work was actually performed.

## Repository layout

- `docs/` — project rules, status, audits, and design notes
- `patches/` — versioned patch ZIPs and patch-specific notes
- `verified-smali/` — individually confirmed Smali source components, with integration limitations documented
- `tools/` — project utilities and validation scripts

## Security and content policy

Keep this repository private unless the project owner explicitly decides otherwise. Never commit passwords, tokens, signing keys, personal save data, or account exports. Do not upload the complete decompiled game archive or original game assets. Prefer patch ZIPs and authored documentation over full source dumps.
