# Hybrid Mod Research Journal

Status: first-pass archive inventory and comparison with the active project completed; feature-level call-flow tracing remains pending.
Last updated: 2026-11-17.

## Purpose

Research the Hybrid mod, which is based on the original Exiled Kingdoms version and contains multiple changes. Identify its modifications, explain them briefly, and later port only the components explicitly selected by the project owner into the active Exiled Kingdoms: Enhanced Edition Android mod.

## Confirmed context

- The project owner states that the Hero Grimoire currently used in the active mod was taken from Hybrid.
- This establishes provenance, not compatibility or correctness of any other Hybrid component.
- The owner supplied seven Hybrid archives. The conversation, music, and sound folders were not supplied; they are not required for the current first-pass inventory.
- No Hybrid code has been ported or modified during this research.

## Research rules

1. Treat each uploaded Hybrid archive as a separate evidence snapshot. Record its filename, size, SHA-256, archive structure, and relevant version markers.
2. Inspect archives read-only first. Do not modify the active project or prepare a port until the owner selects a feature.
3. Use Python for archive inspection, Smali parsing, checksums, and file-level comparison.
4. For comparisons with the active mod, use the latest Project/Library source and calculate its checksum. Do not assume an older archive or a reference repository matches the active build.
5. GitHub deobfuscation/decompiled repositories are references only. Verify classes, methods, fields, and signatures against the exact target Smali archive.
6. Classify findings as:
   - Confirmed modification: directly demonstrated by file diff or code.
   - Behavioral interpretation: supported by traced code path.
   - Hypothesis: plausible but not yet verified.
7. For each feature, record affected files/classes, entry points/hooks, dependencies, UI/resources, behavior, compatibility risks, and likely porting scope.
8. Keep this research independent from ItemManager, School XP, dungeon generation, and other subsystem documentation.
9. Do not claim a build or runtime test unless it was actually performed.
10. Publish incremental journal updates to this repository and read them back to verify publication.

## Archive intake ledger

All archives are readable ZIP files. SHA-256 values below were calculated from the exact uploaded bytes.

| Snapshot | Filename | Size (bytes) | ZIP entries | Files | SHA-256 |
|---|---|---:|---:|---:|---|
| H-001 | smali_EK_Hybrid.zip | 4,066,104 | 2,205 | 2,102 | 02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1 |
| H-002 | graphics_EK_Hybrid.zip | 23,073,302 | 241 | 233 | 3cfa163e1ac3cad7f05df9c25142ef8f9fb0a967416982046696b46d55026168 |
| H-003 | particle_EK_Hybrid.zip | 34,436 | 27 | 26 | 8b0386ce84aaa985e125271aeeb476bfecb666e064f44cf946c3461a485034d4 |
| H-004 | quests_EK_Hybrid.zip | 574,104 | 770 | 761 | 004e911e5f6106ace0f7a20ac585f3d7f926ade86964af77ef5aa40fdbbaff66 |
| H-005 | rules_EK_Hybrid.zip | 550,279 | 69 | 60 | 6e48b1dd46bbd214a593d8447ffe6a360c2786f282095db88952901874a79193 |
| H-006 | ui_EK_Hybrid.zip | 13,302,646 | 172 | 166 | a23dbced460a2a06246cf894e938712f98d9b0a59df19b8400300dba45648ff6 |
| H-007 | world_EK_Hybrid.zip | 64,612 | 41 | 39 | 902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910 |

The Smali archive contains 2,102 .smali files and 1,509 parsed class descriptors. The active archive has more classes and a different class layout; the two archives must not be treated as the same build.

## Active-project comparison bases

Latest active Smali archive found in the Project Library:
- Filename: `smali(20261117-044445).zip`
- Size: 5,625,519 bytes
- SHA-256: `ba88953d179f5b6e37980cc89bf252a437253ece5ea6bebbd8d470c8dcdbb3de`
- ZIP entries: 4,936
- Smali files: 4,719

Latest active rules archive found in the Project Library:
- Filename: `rules(8).zip`
- Size: 280,505 bytes
- SHA-256: `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`

These are comparison snapshots, not a claim that all project resources are from one exact APK build. Recheck the current uploaded source before any port.

## First-pass findings

### 1. Hero Grimoire provenance and divergence

The project owner confirms that the active Hero Grimoire originated in Hybrid.

Direct comparison of matching class descriptors:
- `GrimoireHeroV5.smali`: Hybrid 66,688 bytes; active project 67,340 bytes. Both have four methods, but the private `bar(...)` method signature differs: the active implementation has an additional String parameter.
- `GrimoireV5.smali`: Hybrid 199,663 bytes / 122 methods; active 210,289 bytes / 124 methods.
- `GrimoireSkillsV5.smali`: Hybrid 135,051 bytes / 28 methods; active 72,748 bytes / 19 methods.
- These files are not byte-identical. The current implementation is a divergent/adapted descendant, not a drop-in copy.

### 2. Large V5 skill architecture in Hybrid

Confirmed in Hybrid Smali:
- `SkillCatalogV5` (about 307 KB) contains the V5 skill catalogue.
- `SkillRuntimeV5` (about 126 KB; 60 methods) contains casting, target resolution, costs, cooldowns, combat effects, visibility, event observation, and runtime state operations.
- `SkillStateV5`, `SkillStatusV5`, `SkillTreeV5`, `SkillUseV5`, `SkillHandlerV5`, `SkillHandlersV5`, and `SkillImpactContext` provide related state, requirements, status, handler, and impact structures.
- `SkillEventV2`, `SkillHandlerRegistry`, `SkillEngineV2`, `SkillEngineV3`, and `SkillConfluenceEngineV3` provide event-driven skill/synergy processing.
- `TraitGrowth` contains a separate progression/trait-growth mechanism.
- UI classes include `ProgressionWindowV5`, `SigilTreeV5`, `SkillTreeCanvasV5`, `SkillsWindowV5`, and `GrimoireSkillsV5`.

Important active-project difference:
- The active archive contains `SkillRuntimeV5`, but it is only 411 bytes and has two methods: constructor and `enabled(CharacterSheet)`.
- The active archive does not contain the Hybrid descriptors for `SkillCatalogV5`, `SkillStateV5`, `SkillEngineV2/V3`, `SkillEventV2`, `SkillHandlerRegistry`, `SkillTreeV5`, `TraitGrowth`, `ProgressionWindowV5`, `SigilTreeV5`, or `SkillTreeCanvasV5`.
- Therefore the Hero Grimoire UI already present in the active project does not imply that this Hybrid V5 skill/progression engine is present.

### 3. Hybrid skill data files

Directly observed in `rules_EK_Hybrid.zip`:
- `skills_v5_en.tsv`: 152 data rows, stable IDs `v5_...`.
- `skills_reimagined_v3.tsv`: 48 data rows.
- `skill_hybrids_v2.tsv`: 180 data rows.
- `skill_hybrids_v3.tsv`: 528 data rows.
- `skill_confluences_v3.tsv`: 6 data rows.
- `skill_animation_profiles_v3.tsv`: 1,059 data rows.
- `skill_visual_recipes_v4.tsv`: 1,063 data rows.
- Additional data files define owner effects, randomized skill progression, gifts, item sets, and animation profiles.

The V2/V3 hybrid and confluence tables encode ordered event/operator recipes and outputs; the exact gameplay behavior of individual recipes requires tracing the matching engine and handlers. Counts are table rows, not proof that every recipe is reachable or enabled in-game.

### 4. Graphics and UI

- Graphics archive contains skill-engine V4 material/subject atlases, V5 skill icon mapping, and V5 VFX pages.
- `graphics/skill_ui_v5/README_RU.md` documents an explicit icon mapping for all 152 stable V5 IDs and says the UI reuses existing atlases and a lazy VFX cache.
- `graphics/skill_vfx_v5/README_RU.md` describes a manifest linking skill IDs to clips, events, anchors, layers, scale, and frame timing. Clips use 4×3 (12-frame) regions; five shared RGBA atlas pages are supplied, with lazy loading.
- UI archive includes book artwork/fonts, `skill_tree/tree_background.png`, `skill_tree/unlock_atlas.png`, localized UI strings, and UI skins.
- Particle archive contains 18 particle definition files (.p) and 8 PNG assets.

### 5. Quests and world

- Quest archive has 761 files, including a root/default language set, RU/DE/IT/PL/PT/CZ/TR localization folders, and 9 variation files.
- Encoding is mixed: some localized quest files are UTF-16LE with BOM, root quest files can be UTF-8 with BOM, and variation tables can be UTF-8 without BOM. Do not batch-decode as one encoding.
- The Russian folder includes `mirelle_cellar.txt` and `mirelle_letter.txt` among its quest data.
- World archive has 39 data files, including areas, events, factions, companions, regions, rumors, and spawn tables.
- The separate `conversation` archive was not supplied. Quest text and objective data can be studied, but full dialogue branching/options cannot be reconstructed from the current uploads alone.

### 6. Rules comparison with active project

Compared Hybrid `rules_EK_Hybrid.zip` against active `rules(8).zip`:
- Hybrid: 60 files; active: 27.
- 24 common relative paths; only 2 are byte-identical and 22 differ.
- Hybrid has 36 files not present in active rules; active has 3 files not present in Hybrid.
- The shared files differ substantially in size in several cases, including `items.txt`, `weapons.txt`, `bestiary.txt`, `skills.txt`, and advanced skill tables.
- This indicates different rule-data snapshots. It is not safe to copy whole Hybrid rules files without item/skill ID and schema comparison.

## Evidence status

- CONFIRMED: archive structures, checksums, class descriptors, method counts/signature difference for the compared Grimoire classes, Hybrid V5 classes/data files, active-project absence/stub findings, and rules-file path/hash comparisons.
- INTERPRETATION: Hybrid contains a broad alternative/newer V5 skill progression and event/synergy architecture, not merely a set of isolated UI improvements.
- UNRESOLVED: exact Hybrid game version/build; feature-by-feature differences against the original vanilla base; runtime reachability of all V2/V3 recipes; detailed quest dialogue behavior; audio changes; exact porting compatibility of any selected subsystem.

## Pending

1. Identify Hybrid build/version markers if available in later metadata or omitted folders.
2. Build a concise feature catalogue with priority and likely porting scope.
3. If the owner selects a feature, trace its full call-flow and resource/rules dependencies in Hybrid.
4. Compare each selected feature against the exact current active Smali/rules/resource snapshots.
5. Do not prepare patches until the owner selects the feature and the target base is revalidated.
