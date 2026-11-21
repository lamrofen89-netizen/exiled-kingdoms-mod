# Exiled Kingdoms Mod

Private development repository for the current **Exiled Kingdoms: Enhanced Edition Android modding project**.

This repository tracks Smali changes, helper classes, hooks, patch archives, technical audits and runtime test results. It is not a mirror of the game. Do not commit original APKs, proprietary assets, save files, secrets or raw debug logs.

## Project scope

- **Android / Smali modding** — UI, gameplay hooks, passive School XP, companion interfaces and ItemManager.
- **Patch releases** — small ZIP patches containing only new or modified files.
- **Technical documentation** — current status, cold-start handoff, audits, compatibility bases and test status.

Godot porting and unrelated experiments are outside this repository's scope.

## Current focus

The active workstreams are Companion Grimoire final regression closure and ItemManager audit/stabilization. The Companion Grimoire halo, equipment-slot labels, bag-label suppression, and Hero/Companion Quickbar occupied-cell swap are now user-confirmed working. The latest user-supplied Smali archive contains the final tested source payload for these changes.

Current source baseline: user-supplied `smali.zip` (2026-11-21, post Grimoire fixes), 5,642,114 bytes, 4,941 ZIP entries, 4,724 Smali files, ZIP CRC passed; SHA-256 `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`.

See:
- [Cold-start handoff](docs/COLD_START.md)
- [Project rules](docs/PROJECT_RULES.md)
- [Current status](docs/PROJECT_STATUS.md)
- [ItemManager architecture and audit status](docs/ITEM_MANAGER.md)
- [Audit index](docs/audits/README.md)\n- [Complete ItemManager audit archive](docs/itemmanager-audit/README.md)
- [ItemManager patch registry and Smali change ledger](docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md)\n- [ItemManager audit source-baseline matrix](docs/itemmanager-audit/BASELINE_MATRIX.md)
- [Latest Cognac audit](docs/audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md)
- [Patch index](patches/README.md)

## Compatibility and evidence

Every patch must name its exact Smali base and SHA-256. GitHub deobfuscation and decompiled repositories are research aids only; signatures and behavior must be verified against the actual target archive.

Static validation, APK build and runtime confirmation are separate statuses. Never describe a patch as built or tested unless that work was actually performed.

## Security and content policy

Keep this repository private unless the project owner explicitly decides otherwise. Never commit passwords, tokens, signing keys, personal save data, account exports, APKs or proprietary game assets. Raw debug logs remain excluded; publish summarized evidence and hashes instead.


Continuity rule: after every meaningful audit, patch, test or owner decision, update `docs/COLD_START.md` and the relevant subsystem journal/status in the same work session. The cold-start file is the recovery entry point after a truncated or lost dialogue.


Latest Companion Grimoire checkpoint: [2026-11-21 runtime confirmation and fixed Smali baseline](docs/grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md).