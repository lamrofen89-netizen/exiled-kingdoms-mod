# Exiled Kingdoms Mod

Private development repository for the current **Exiled Kingdoms: Enhanced Edition Android modding project**.

This repository tracks Smali changes, helper classes, hooks, patch archives, technical audits and runtime test results. It is not a mirror of the game. Do not commit original APKs, proprietary assets, save files, secrets or raw debug logs.

## Project scope

- **Android / Smali modding** — UI, gameplay hooks, passive School XP, companion interfaces and ItemManager.
- **Patch releases** — small ZIP patches containing only new or modified files.
- **Technical documentation** — current status, cold-start handoff, audits, compatibility bases and test status.

Godot porting and unrelated experiments are outside this repository's scope.

## Current focus

The Companion Grimoire halo, equipment-slot labels, bag-label suppression, Hero/Companion Quickbar occupied-cell swap, and radial consumable cooldown are user-confirmed working. ItemManager audit/stabilization remains a separate workstream.

Latest supplied source baseline: `smali(20261121-155808).zip` (2026-11-21), 5,642,710 bytes, 4,942 ZIP entries, 4,725 Smali files, ZIP CRC passed; SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`. The user-tested ItemManager VerifyError correction is a separate overlay not yet byte-integrated into this raw archive.

See:
- [Cold-start handoff](docs/COLD_START.md)
- [Project rules](docs/PROJECT_RULES.md)
- [Current status](docs/PROJECT_STATUS.md)\n- [Source baseline matrix](docs/SOURCE_BASELINE_MATRIX.md)
- [ItemManager architecture and audit status](docs/ITEM_MANAGER.md)
- [Latest ItemManager physical consistency audit](docs/audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md)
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

Latest cooldown checkpoint: [radial consumable cooldown, user runtime-confirmed](patches/Consumable_Radial_Cooldown_patch_v1_1_register_fix.md).
