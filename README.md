# Exiled Kingdoms Mod

Private development repository for the current **Exiled Kingdoms: Enhanced Edition Android modding project**.

This repository tracks Smali changes, helper classes, hooks, patch archives, technical audits and runtime test results. It is not a mirror of the game. Do not commit original APKs, proprietary assets, save files, secrets or raw debug logs.

## Project scope

- **Android / Smali modding** — UI, gameplay hooks, passive School XP, companion interfaces and ItemManager.
- **Patch releases** — small ZIP patches containing only new or modified files.
- **Technical documentation** — current status, cold-start handoff, audits, compatibility bases and test status.

Godot porting and unrelated experiments are outside this repository's scope.

## Current focus

The active workstreams are Companion Grimoire interaction recovery and ItemManager audit/stabilization. The latest Grimoire source checkpoint confirms the EquipmentLongPress nested class and correct longPress(Actor, FF)Z override are already present in the current Smali archive; no replacement patch is justified by static inspection alone. The latest confirmed ItemManager fix resolved Deepfrost Cognac (itemId 5037) producing empty/unusable Ground Loot bags; the user confirmed the fix in game after loading a save in the previously empty bags.

Current source baseline: user-supplied `smali.zip` (2026-11-20), SHA-256 `ddc7e6a0e28ac76e0d50319cce9e8a3e20305bf8ae8c6a3f045fc787e30b8a9a` (4,940 ZIP entries; 4,723 Smali files; ZIP integrity passed).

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


Latest Companion Grimoire checkpoint: [EquipmentLongPress recovery audit](docs/grimoire-unification/updates/2026-11-20_equipment_long_press_recovery.md).