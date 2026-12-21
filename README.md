# JAVA MIGRATION NOTICE — 2026-12-21

**The active development direction has changed.** All previous Smali feature workstreams are frozen as legacy/reference baselines. All new functional mod code must be written exclusively in Java. Smali is permitted only as a minimal, documented compatibility bridge that calls Java code; no gameplay/business logic may be added to Smali. This rule is mandatory and may be changed only by an explicit owner decision.

- Active migration branch: [`java-migration/java-only-foundation`](https://github.com/lamrofen89-netizen/exiled-kingdoms-mod/tree/java-migration/java-only-foundation)
- Mandatory contract: [JAVA_ONLY_RULES.md](JAVA_ONLY_RULES.md)
- Migration plan: [Java Migration README](docs/java-migration/README.md)
- Recovery handoff: [Java Migration Cold Start](docs/java-migration/COLD_START_JAVA_MIGRATION_2026-12-21.md)

The historical Smali documentation below is retained as a record of accepted behavior and prior work. It is not authorization to continue feature development in Smali.

---

# Exiled Kingdoms Mod

Private development repository for the current **Exiled Kingdoms: Enhanced Edition Android modding project**.

This repository tracks Smali changes, helper classes, hooks, patch archives, technical audits and runtime test results. It is not a mirror of the game. Do not commit original APKs, proprietary assets, save files, secrets or raw debug logs.

## Project scope

- **Android / Smali modding** — UI, gameplay hooks, passive School XP, companion interfaces and ItemManager.
- **Patch releases** — small ZIP patches containing only new or modified files.
- **Technical documentation** — current status, cold-start handoff, audits, compatibility bases and test status.

Godot porting and unrelated experiments are outside this repository's scope.

## Current focus

The Companion Grimoire, ItemManager and Forge accepted checkpoints remain preserved. Current WeaponFX direction (2026-12-16): Shock, Cold and Poison are owner-confirmed closed/accepted; they predate the adaptive-lighting system and must not be described as already integrated with it. Spirit's adaptive/environment-light behavior remains under refinement. Fire remains open for lighting/depth and visual refinement; a legacy green first-alpha ProceduralFireRuntime reuse was rejected and must not be reconnected. Decay is pending. The next major task is an audit and consolidation of the shared Adaptive Lighting & Depth layer, followed by Fire/Decay completion and a cleanup milestone. See the [current WeaponFX direction and status](docs/weaponfx/WEAPONFX_ADAPTIVE_LIGHTING_AND_FIRE_DIRECTION_2026-12-15.md) and [cold-start handoff](docs/COLD_START.md).

Latest supplied source baseline: `smali.zip` (2026-11-21 20:35), 5,645,526 bytes, 4,943 ZIP entries, 4,726 Smali files, ZIP CRC passed; SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`. The ItemManager VerifyError patch is integrated byte-for-byte. The other ItemManager source changes and the added physical resolver are part of the cumulative, previously validated patch sequence confirmed by the project owner; see the source baseline matrix and change ledger.

See:
- [WeaponFX Shock closure and next Toxic/Spirit/Death effects](docs/weaponfx/WEAPONFX_SHOCK_CLOSED_2026-12-08.md)
- [Cold-start handoff](docs/COLD_START.md)
- [Forge + ItemManager cold start (2026-12-16)](docs/COLD_START_FORGE_ITEMMANAGER_2026-12-16.md)
- [Project rules](docs/PROJECT_RULES.md)
- [Dedicated test location: C1_test.tmx](docs/TEST_LOCATION_C1_TEST.md)
- [H10/Marelle test-stock retirement](docs/weaponfx/WEAPONFX_H10_TEST_STOCK_REMOVAL_2026-12-08.md)
- [Current status](docs/PROJECT_STATUS.md)
- [Source baseline matrix](docs/SOURCE_BASELINE_MATRIX.md)
- [ItemManager architecture and audit status](docs/ITEM_MANAGER.md)
- [ItemManager consolidated decisions (2026-12-16)](docs/ITEMMANAGER_DECISIONS_2026-12-16.md)
- [Latest ItemManager physical consistency audit](docs/audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md)
- [Audit index](docs/audits/README.md)
- [Forge expansion roadmap (2026-11-26)](docs/audits/FORGE_ROADMAP_2026-11-26.md)
- [Complete ItemManager audit archive](docs/itemmanager-audit/README.md)
- [ItemManager patch registry and Smali change ledger](docs/itemmanager-audit/PATCH_CHANGE_LEDGER.md)
- [ItemManager audit source-baseline matrix](docs/itemmanager-audit/BASELINE_MATRIX.md)
- [Latest Cognac audit](docs/audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md)
- [Forge documentation index](Кузница/README.md)
- [Forge consolidated decisions (2026-12-16)](Кузница/README_DECISIONS_2026-12-16.md)
- [Patch index](patches/README.md)

## Compatibility and evidence

Every patch must name its exact Smali base and SHA-256. GitHub deobfuscation and decompiled repositories are research aids only; signatures and behavior must be verified against the actual target archive.

Static validation, APK build and runtime confirmation are separate statuses. Never describe a patch as built or tested unless that work was actually performed.

## Security and content policy

Keep this repository private unless the project owner explicitly decides otherwise. Never commit passwords, tokens, signing keys, personal save data, account exports, APKs or proprietary game assets. Raw debug logs remain excluded; publish summarized evidence and hashes instead.

Continuity rule: after every meaningful audit, patch, test or owner decision, update `docs/COLD_START.md` and the relevant subsystem journal/status in the same work session. The cold-start file is the recovery entry point after a truncated or lost dialogue.

Latest Companion Grimoire checkpoint: [2026-11-21 runtime confirmation and fixed Smali baseline](docs/grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md).

Latest cooldown checkpoint: [radial consumable cooldown, user runtime-confirmed](patches/Consumable_Radial_Cooldown_patch_v1_1_register_fix.md).

Current baseline confirmation (2026-11-21): the latest `smali.zip` SHA-256 is `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`. The owner confirms the patches represented in this cumulative source, including their behavior, were checked in the preceding project conversations. Do not repeat those acceptance tests absent new evidence.

Next ItemManager task: F-005 RestoreNull/Unknown-Version cleanup. The previous multi-save test is documented; a one-file patch candidate is prepared and awaits build/runtime acceptance. See [patch notes](patches/ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.md).

## Forge Badge System checkpoint — 2026-11-26

**Forge Badge System v1.2 is closed and user-confirmed working.** All tested windows work, all newly introduced badges are red, and the central equipment literal-range build error is corrected. See [Forge Badge audit](docs/audits/FORGE_BADGE_AUDIT_2026-11-26.md), [patch notes](patches/Forge_Badge_Patches_v1_2.md), and [patch index](patches/README.md).

## Latest accepted Forge checkpoint — 2026-11-27

- **ForgeUpgradeData Java Port v3 Production Clean is user-runtime-confirmed and stable.** Temporary Runtime Probe removed; Grimoire lag resolved.
- Java-backed per-instance Forge level read/write confirmed in runtime logs; level cap 6 enforced.
- [Checkpoint audit](docs/audits/FORGE_UPGRADE_DATA_JAVA_PORT_V3_2026-11-27.md)
- Next Forge task: source audit for elemental damage and resistance integration. Do not reopen the accepted core absent a regression.

## ItemManager Java migration research checkpoint — 2026-11-27

Latest transaction audit: [bridge lifecycle, transfer contract and Java migration preparation](docs/audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md). The cold-start and ItemManager status documents were updated in the same session.

## WeaponFX glow checkpoint — 2026-12-03

Stage 1 v1.4 is the user-confirmed visual rollback point; Stage 2 dual-halo is an unbuilt experiment. See [WeaponFX Glow Stage 1/2 audit](docs/audits/WEAPONFX_GLOW_STAGE1_STAGE2_2026-12-03.md).

## WeaponFX Fire v3 Visual Replacement — 2026-12-09

- Prepared static-validated candidate `WeaponFX_Fire_v3_Visual_Replacement_v0.3.zip` against source SHA-256 `4263c051bf5bbe1e53edb84967c9f1ee32a1b154536d48ede3eeb80ba349cbf5`.
- Persistent 72-slot pool becomes the only visible Fire particle renderer; old mask-bound fire_small drawing is removed. WFXM remains the spawn-coordinate source.
- Fire v2 Light is unchanged. Cold shared loop is byte-for-byte unchanged. Shock and Poison implementations are unchanged.
- No Smali assembler / Apktool build or device test was performed; candidate awaits user-side build and visual acceptance.
- [Implementation audit](docs/weaponfx/WEAPONFX_FIRE_V3_VISUAL_REPLACEMENT_2026-12-09.md)

## WeaponFX development direction — 2026-12-16

- **Primary:** shared Adaptive Lighting & Depth subsystem.
- **Spirit:** visually good; finish environment interaction inside the shared subsystem. Preserve gold weapon glow, six golden sparks and existing particles. No standalone Spirit redesign.
- **Fire:** refine the accepted ParticlePool + WFXM Surface Sheath + PointLight stack; do not reconnect rejected legacy green `ProceduralFireRuntime`.
- **Decay:** pending.
- **Poison, Shock, Cold:** closed/accepted; preserve.
