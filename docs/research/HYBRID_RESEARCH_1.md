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


## Owner-selected research scope (2026-11-17)

The project owner narrowed the desired Hybrid research scope:

- Skill System V5 is relevant only as a reference for designing/implementing Perks. Do not replace or redesign the active mod's existing Skills/Schools progression.
- Main feature interests:
  1. Armor sets.
  2. Enemy and companion AI.
  3. Dungeon events/challenges.
  4. Champion enemies.
  5. Enemy cards and enemy enhancement.
  6. World events such as Blood Moon.

No porting is authorized yet. Continue read-only research and compare against the current active project.

## Feature research: confirmed Hybrid implementation

### A. Armor sets

Relevant Hybrid files:
- `smali/net/fdgames/Rules/ItemSets.smali`
- `smali/net/fdgames/Rules/ItemSets$ItemSet.smali`
- `smali/net/fdgames/Rules/ItemSets$Totals.smali`
- `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali`
- `smali/net/fdgames/Rules/SetEffects.smali`
- `rules/item_sets.txt`

Confirmed behavior:
- `CharacterInventory.applySetBonuses()` recalculates set bonuses as inventory/equipment state changes.
- `ItemSets.collect(int[])` counts worn pieces for each set, records piece counts, and applies tier tokens when thresholds are met.
- Set definitions specify item IDs, piece-count tiers, tokenized bonuses, and an optional complete-set signature.
- Example data includes leather, chainmail, platemail, assassin, legion, hunter, and other sets. Tiers commonly activate at 2/3/5 pieces, with some 2/3/4 or 2/3 tiers.
- Tokens include direct stats/resistances and special effects; `SetEffects` handles the latter.
- UI-facing helpers produce set names, piece counts, tier descriptions, and signature descriptions.

Active-project comparison:
- The active Smali archive contains `ItemSets.smali`, but it is a small placeholder: `all()` returns an empty list and `isWorn/worn/piecesText/tiersText` return empty/false/zero behavior.
- Active `BonusSet.smali` is a separate custom aggregate-bonus class; it is not the Hybrid ItemSets engine.
- Active `rules(8).zip` does not contain `rules/item_sets.txt`.
- Therefore the Hybrid set system is not currently present as a working data-driven set system in the inspected active snapshot. This is a high-value candidate for future implementation, but item IDs and schemas must be reconciled before porting data.

### B. Companion AI

Relevant Hybrid file:
- `smali/net/fdgames/Rules/CompanionBrain.smali` and nested `CompanionBrain$*.smali`
- Existing lower-level AI also uses `GameEntities/AI/CompanionAI.smali`.

Confirmed behavior in `CompanionBrain`:
- Assigns roles such as Guardian, Healer, Skirmisher, Archer and other class/equipment-derived roles.
- Selects targets and evaluates nearby enemies/threats.
- Contains rescue, taunt, stuck-state and movement/spacing logic.
- Chooses companion skills based on state, cooldown/readiness, range, enemy state/type and tactical context.
- Contains special-case behavior for named companions (including Grissenda, Hirge and Adaon).

Active-project comparison:
- Active archive contains `GameEntities/AI/CompanionAI.smali` but does not contain a class descriptor named `Rules/CompanionBrain`.
- This is a descriptor-level absence only. It does not prove that every behavior is absent; some vanilla behavior may be implemented in other classes or obfuscated paths.
- The active CompanionAI is smaller than Hybrid's CompanionAI (13,324 vs 22,653 bytes), but size alone is not proof of missing functionality.

### C. Enemy AI

Relevant Hybrid files:
- `smali/net/fdgames/Rules/MobTactics.smali`
- `smali/net/fdgames/Rules/MobTactics$Tactics.smali`
- `smali/net/fdgames/Rules/MobAbilities.smali`
- `smali/net/fdgames/Rules/MobQuirks.smali`

Confirmed tactical helpers include flank/backstab behavior, ranged classification, target/attacker evaluation, safe movement, weakest-enemy selection, fear/cowardice handling, and threat estimates using damage and HP. Full trigger wiring and per-quirk behavior still need method-by-method tracing before any port.

Active-project comparison:
- No matching named `MobTactics`, `MobAbilities`, or `MobQuirks` descriptors were found in the active archive.
- Treat this as a likely architecture gap, not conclusive proof that the base game has no equivalent behavior.

### D. Dungeon events / trials

Relevant Hybrid files:
- `smali/net/fdgames/Rules/DungeonTrials.smali`
- `smali/net/fdgames/UI/DungeonDialog.smali`
- `smali/net/fdgames/Rules/Nemesis.smali` (linked failure/progression behavior)

Confirmed DungeonTrials behavior:
- A dungeon check requires a loaded map that is neither outdoor nor a house, and at least six hostile NPCs.
- The system maintains state/progress and schedules trial-card offers.
- It pauses gameplay and opens a dedicated dialog for the offer.
- It can offer boons based on the hostile NPC list.
- It tracks trial completion/failure and can persist a failure marker for a dungeon trial.
- This is a dungeon challenge/trial mechanic, not yet evidence of a broad random-room/event generator.

Other event system found:
- `GameWorld/WorldEvents.smali`, `DynamicEvent.smali`, `WorldEvent.smali`, `EventLocation.smali`.
- `world/events.txt` defines named roaming monster events with rarity, spawn IDs, location IDs, level bounds, and localized announcement text.
- `world/event_locations.txt` maps location IDs to localized descriptions.
- This is an overworld/world-event system; do not confuse it with DungeonTrials.

Active-project comparison:
- Active archive has `WorldEvents.smali`, but no matching `Rules/DungeonTrials` descriptor.
- Active `WorldEvents` should be diffed against Hybrid before deciding whether the roaming-event system is new or inherited.
- No claim is made yet that Hybrid has a general random dungeon event system.

### E. Champions and enemy enhancement

Relevant Hybrid files:
- `smali/net/fdgames/Rules/MobQuirks.smali`
- `smali/net/fdgames/Rules/MobAbilities.smali`
- `smali/net/fdgames/Rules/MobAbilities$Mob.smali`
- `smali/net/fdgames/Rules/Nemesis.smali`
- `smali/net/fdgames/GameEntities/Final/MonsterSpawn.smali`
- `rules/bestiary.txt`, `rules/bestiary_names.txt`

Confirmed architecture:
- `MobAbilities$Mob` stores a champion boolean, an affix integer, tier and other enhancement/ability state.
- `elite()` is true when affix is nonzero, so elite-by-affix and champion are distinct flags.
- `MobQuirks.CHAMPIONS` is a registry mapping named spawn IDs to arrays of quirk IDs.
- The registry includes named champions such as goblin_warchief, orc_bloodtusk, bandit_shadow_captain, wolf_alpha, spider_broodmother, troll_ancient and others.
- Seven affix constants are defined: armored, furious, swift, vampiric, frost, blazing and brutal (plus NONE).
- The spawn pipeline calls `MobQuirks.directChampion(spawnId, level)`; this method has a 1-in-100 roll and filters eligible direct-champion variants by source spawn and level range.
- `Nemesis` is a separate persistence/adaptation/encounter system that interacts with champions; do not collapse Champion, Elite, and Nemesis into one category.

Active-project comparison:
- Active archive has no matching named `MobAbilities`, `MobQuirks`, or `Nemesis` descriptors.
- Active rules archive does contain `bestiary.txt` and `bestiary_names.txt`, but Hybrid's versions are not safe to replace wholesale: the two rules archives have different file inventories and data snapshots.

### F. Enemy cards

Relevant Hybrid files:
- `smali/net/fdgames/Rules/MobIntro.smali`
- `smali/net/fdgames/Rules/MobIntro$Entry.smali`
- `smali/net/fdgames/UI/MobIntroDialog.smali`
- `smali/net/fdgames/UI/MobIntroDialog$*.smali`

Confirmed behavior:
- A settings/global-variable switch can disable cards (`GL_mod_mobcards_off`).
- Card entries are assembled from elite affixes, mob quirks, weaknesses, carried items, and champion-related metadata.
- The system tracks seen keys and controls when cards can appear, preventing unrestricted repeated interruptions.
- There is a separate Nemesis card path.
- The dialog is a substantial UI class, so porting cards means UI + rules/state + localization, not just copying a dialog class.

Active-project comparison:
- No matching named `MobIntro` or `MobIntroDialog` descriptors were found in the active archive.
- The feature is therefore a strong candidate for an independent port after the enemy enhancement model is selected.

### G. Blood Moon

Relevant Hybrid file:
- `smali/net/fdgames/Rules/BloodMoon.smali`
- Hooks/call sites include `Player.smali`, `CharacterSheet.smali`, `NPC.smali`, and `GameLevelRenderer.smali`.

Confirmed behavior from code:
- Uses game time with a 1,080-minute game-day calculation and a five-day cycle.
- Active window is 21:00 through 05:00 on the cycle's designated night.
- Only active outdoors.
- Enemy damage multiplier becomes 1.25.
- XP awarded for kills is multiplied by 1.5 and rounded.
- On qualifying kills, it may drop a special shard item (item ID 0x22A6); the number depends on race/category and level. Boss/miniboss/strong/ordinary enemy cases have different reward rules.
- Ambient color arrays are returned for different world time periods during the event.
- The event checks state once per second and announces rise/fall transitions using localized string keys `BLOOD_MOON_RISE` and `BLOOD_MOON_FALL`.

Active-project comparison:
- No matching named `Rules/BloodMoon` descriptor was found in the active archive.
- The named hooks are not present at those Hybrid descriptors; exact equivalent behavior elsewhere in the active source has not yet been exhaustively ruled out.

## Revised priority and research boundaries

Priority:
1. Armor sets.
2. Enemy AI and companion AI (separate subtracks).
3. Dungeon trials and any other dungeon-specific events.
4. Champion/elite/Nemesis enhancement architecture.
5. Enemy cards.
6. World events, starting with Blood Moon.

V5 skills:
- Research only as a design reference for the future Perks system.
- Do not port or replace the active Skills/Schools architecture.

## Next research actions

1. Diff active and Hybrid `WorldEvents.smali`, `CompanionAI.smali`, `CharacterInventory.smali`, `MonsterSpawn.smali`, and related data files to isolate inherited vs Hybrid-added behavior.
2. Trace complete hook paths for MobAbilities/MobQuirks, CompanionBrain, DungeonTrials, MobIntro, and BloodMoon.
3. Search for additional dungeon-specific event mechanisms beyond DungeonTrials.
4. Map the seven affixes and champion quirk effects to exact methods and rules/localization strings.
5. Prepare a feature dependency map and porting complexity estimate. No code changes until the owner selects a target.


## Critical active-project invariant: enemy potion AI (owner clarification, 2026-11-17)

The owner explicitly requires preserving the active mod's existing enemy potion-use mechanic. Hybrid AI must not replace this behavior or silently duplicate it.

### Active-project evidence

Source base: `smali(20261117-044445).zip`, SHA-256 `ba88953d179f5b6e37980cc89bf252a437253ece5ea6bebbd8d470c8dcdbb3de`; active rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.

- `mod/AIWrapper.smali` implements `parseConsumables`, `tryApplyPotion`, `tryUseConsumable`, and `tryUseConsumableWithCooldown`.
- `GameEntities/Final/NPC.smali` contains `battleConsumables:HashMap` and `lastConsumableUseTime:F`; NPC initialization parses the spawn's `Spawn.consumables` field through AIWrapper.
- `Rules/Spawn.smali` contains `consumables:String`; `Rules/Rules.smali` parses the final `consumables` column from the active bestiary.
- Active `rules/bestiary.txt` has 607 data rows and six nonempty consumables definitions:
  - `tamed_wolf`: `5000:2;5001:2;5016:1`
  - `white_wolf1`: `5000:2;5001:2;5016:1`
  - `goblin_firedancer_izharrak`: `5000:1;5001:1;5016:1`
  - `goblin_king`: `5000:1;5001:1;5016:1`
  - `bandit_male`: `5001:1`
  - `bandit_male_assasin`: `5000:2`
- Potion item IDs in active `rules/items.txt`: 5000 Potion of Light Healing (+30 HP), 5001 Potion of Moderate Healing (+60 HP), 5016 Potion of Greater Healing (+90 HP), 5020 Lesser Potion of Mana (+20 Mana), 5021 Potion of Mana (+35 Mana).
- AIWrapper selects healing items according to HP thresholds, selects mana items according to mana thresholds, decrements/removes the relevant count, and writes a combat log line naming the NPC and potion.
- `tryUseConsumableWithCooldown` enforces a 3.0-second game-level cooldown using `NPC.lastConsumableUseTime`.
- Confirmed call site: active `GameEntities/AI/PatrollerAI.smali` invokes `AIWrapper.tryUseConsumableWithCooldown(NPC)` on the aggressive/combat state path before ordinary combat behavior.
- Active `mod/MobBrain.smali` currently exposes `onCombatTick(NPC):Z`, but it returns false; other hooks are used for School XP. This is a possible future extension point, not yet an approved or verified integration design.

### Direct Hybrid comparison and conflict

- Hybrid `rules/bestiary.txt` has no `consumables` column and zero nonempty consumable definitions in its 412 data rows.
- Hybrid Smali contains no `AIWrapper`, `battleConsumables`, or `lastConsumableUseTime` implementation.
- Hybrid `Rules/MobTactics.tick(NPC, AI, MapActor)` has a different built-in potion-like behavior: humanoid enemies of tier >= 1, below 35% HP and not busy, may use a one-time generic heal equal to 30% max HP; it sets `potionUsed`, plays an encounter animation for one second, then applies the heal. This is not the active mod's inventory-backed potion system: it has no per-spawn item stock/decrement and no 3-second AIWrapper cooldown.
- If the Hybrid MobTactics potion branch were added unchanged alongside active AIWrapper, an enemy could receive both the configured inventory potion and the extra generic heal. This is a concrete duplicate-healing/conflict risk.

### Mandatory integration constraint

Any future enemy-AI port must:
1. Keep `AIWrapper`, `NPC.battleConsumables`, `NPC.lastConsumableUseTime`, the `Spawn.consumables` parser/data column, and the active PatrollerAI potion call.
2. Preserve per-spawn inventory counts, thresholds, mana support, combat logging, and cooldown semantics.
3. Either omit/disable Hybrid `MobTactics.tick`'s generic potion branch or explicitly redesign it to delegate to the active AIWrapper without causing a second heal. Do not simply combine both implementations.
4. Ensure tactical early returns do not prevent the active potion hook from running on combat ticks.
5. Re-verify the exact call order and signatures against the latest active archive before implementation.

This is an owner-mandated preservation invariant. It outranks any Hybrid behavior that conflicts with it.


## Feature call-flow tracing: enemy enhancement, champions, and cards (2026-11-17)

### Spawn and enhancement lifecycle

Confirmed call sequence from Hybrid source:

1. `MonsterSpawn` evaluates the current spawn. For eligible tagged/automatic-tag cases and with a player present, it calls `MobQuirks.directChampion(originalSpawnId, playerLevel)`.
2. `directChampion` rolls 1..100 and proceeds only on result 1. It filters the static DIRECT mapping by exact source spawn ID, minimum/maximum player level, and existence of the destination champion spawn in Rules. If multiple variants qualify, one is selected randomly. The spawn's ID is replaced with the champion variant before NPC creation continues.
3. On demand, `MobAbilities.ensure(NPC)` creates one `MobAbilities$Mob` state object in `CharacterEffects.mob`. It ignores summoned NPCs, companions, and actors not hostile to the hero.
4. It resolves family and tier, loads family/spawn abilities, and determines whether the spawn is already a direct champion.
5. Separately, eligible ordinary NPCs can receive an affix elite roll using `WorldAnswer.eliteChance(playerLevel)` and stable per-NPC roll keys. The seven affix values are selected deterministically from 1..7. Direct champions are excluded from this ordinary random-affix path.
6. It applies visual scale where relevant, then calls `MobQuirks.setUp`, `Nemesis.setUp`, and `WorldAnswer.setUp`.
7. The Mob state keeps separate `champion`, `affix`, `nemesis`, `quirk1`, `quirk2`, `family`, and `tier` fields. This confirms these are separate dimensions, not a single elite flag.

### Runtime behavior and event hooks

Hybrid `PatrollerAI.update(I)` combat flow, in relevant order:
- `MobAbilities.onFightTick(NPC)`: ensures enhancement state, announces a hostile mob once, and pumps the queued intro-card system.
- Patroller tactical profile logic runs.
- `MobAbilities.combatTick(NPC, target)`: runs ability/state effects and can consume the AI tick.
- `MobTactics.tick(NPC, AI, target)`: runs enemy tactical decisions and can consume the AI tick.
- The original combat action continues only if earlier handlers do not take over.

Damage/kill lifecycle:
- MobAbilities integrates offensive/defensive modifiers, ability execution, damage effects, hit reactions, and XP multipliers.
- MobQuirks contributes behavior/effects to offense, defense, tick, and on-hit processing.
- MobTactics handles AI death-related processing and tactical death callbacks.
- Nemesis records hits/engagement, escape/death, player death/area transitions, and persists progression.
- These systems are coupled through shared `MobAbilities$Mob` state and are not independent drop-in classes.

### Champion and affix data model

- `MobAbilities$Mob` exposes separate `champion:Z`, `affix:I`, `nemesis:I`, `quirk1:I`, `quirk2:I`, `family`, and `tier` state.
- `MobQuirks.CHAMPIONS` is a map of named spawn IDs to quirk arrays; `DIRECT` maps base spawn IDs to level-bounded champion variants.
- Affix values are Armored, Furious, Swift, Vampiric, Frost, Blazing, and Brutal. The seven-value selection is separate from the named champion registry.
- Quirks are a larger catalog (IDs/constants through 0x27, with `COUNT=0x28`), including defensive, offensive, movement, summon, death, theft, and group effects. The complete per-quirk behavior matrix remains to be documented.
- Nemesis is a progression/recurrence layer that can remember and adapt an enemy after encounters. It uses champion/quirk metadata, but remains separate from direct champion generation and ordinary affix elites.

### Enemy card lifecycle

- `MobAbilities.ensure` sets up the mob's enhancement state and ultimately calls `MobIntro.consider(NPC, Mob)`.
- `MobIntro.consider` computes new unseen information keys, applies display/settings gates, and either shows the card or queues it.
- `MobAbilities.onFightTick` calls `MobIntro.pump()`, allowing queued cards to appear when the UI is available.
- The intro system has separate Nemesis-card handling, persistent seen-key tracking, active/focus state, queue, panel width, and a user setting key `GL_mod_mobcards_off`.
- `MobIntroDialog` is a substantial independent UI class. Its data depends on the enhancement/quirk state; porting only the dialog would not produce functional cards.

### Active-project integration assessment

- Active Smali has no matching named Hybrid classes for MobAbilities, MobQuirks, MobTactics, Nemesis, MobIntro, or MobIntroDialog.
- Active PatrollerAI is a substantially different 558-line implementation and already contains project-specific hooks: enemy consumable use, MobBrain combat/idle/aggro/attack/target-lost hooks, and active Skills/Schools integration.
- Do not replace active PatrollerAI with Hybrid's 2,300-line PatrollerAI. Its logic is not a safe transplant.
- The active `MobBrain.onCombatTick(NPC):Z` currently returns false. It is a possible extension seam, but Hybrid MobTactics requires `NPC + AI + MapActor target`; the current hook signature does not supply all three. A future overload or a narrow PatrollerAI hook would need signature verification and a deliberate call-order design.
- The active potion hook runs before combat logic in PatrollerAI. Keep it ahead of any Hybrid tactical early-return path. Hybrid MobTactics's built-in generic heal must be removed/adapted to avoid a second heal on top of AIWrapper's actual consumable.

## Companion AI integration trace

- Hybrid `CompanionAI` calls `CompanionBrain` from multiple decision points: dodge, target selection, combat/skill choice, engagement, and idle behavior.
- `CompanionBrain` stores per-companion tactical state in its own `Brain` object and assigns roles. Its behavior includes threat selection/scoring, rescue, taunt, stuck recovery, stepping away, backstab positioning, and role-aware skill calls.
- This is not just a post-tick helper; Hybrid changes the companion decision pipeline itself.
- Active archive has the base `GameEntities/AI/CompanionAI` but no named `Rules/CompanionBrain`. A safe port must compare active CompanionAI method-by-method and add narrow calls rather than wholesale replacement.
- Enemy potion preservation is a separate invariant and does not imply changing companion consumable behavior.

## Current research status

- Enemy enhancement/champion/card lifecycle: call-flow traced statically.
- Enemy potion preservation: current implementation and Hybrid conflict identified statically.
- Companion AI: call sites and broad role established; detailed behavior/active method diff remains.
- No code changes, APK build, or runtime test performed.


## Feature call-flow tracing: armor sets, dungeon trials, Blood Moon (2026-11-17)

### Armor sets: data and runtime

Hybrid data:
- `rules/item_sets.txt` defines 34 sets and 162 distinct equipment item IDs.
- Every set defines 2-piece and 3-piece tiers; 19 sets also have a 5-piece tier and 6 sets have a 4-piece tier.
- All 34 sets define a signature effect, with optional integer parameters.
- Tier tokens cover direct stats/resistances and special mechanics. Examples include HP, armor, agility, endurance, mana, critical, attack speed, detection, resistances, stability, guard, and special signature keys.
- Examples of sets include leather, hardleather, chainmail, platemail, assassin, legion, velites, myrosian, primalice, traitor, thuramiam, ashen, conjurer, gladiator, hunter, explorer, ancients, galade, coven, druid, madmage, icemist, and spellsword.

Hybrid runtime:
- `ItemSets` parses set definitions and maps item IDs to sets.
- `CharacterInventory.applySetBonuses()` recalculates active set tiers when equipment changes.
- `ItemSets.collect(equippedItemIds)` counts worn pieces and creates a totals object with activated bonus tokens/signature data.
- `SetEffects` handles special signature effects and integrates them into offense, defense, on-hit and character-sheet calculations.
- Hybrid `Item` and gear UI classes query set membership and render set details, piece counts, tier text and signature descriptions.

Active-project comparison:
- Active `rules(8).zip` has no `rules/item_sets.txt`.
- Active `ItemSets.smali` is a stub: `all()` returns an empty list; `isWorn` returns false; name/pieces/tiers text return empty strings; worn count returns zero.
- Active `ItemSets$ItemSet` has only `items`, `itemSlots`, and `slots`. Hybrid adds `id`, `bonus`, `fx`, `fxParams`, `tierPieces`, and `tierTokens`.
- Active `GrimoireGearV5` already calls the ItemSets stub for set-list/piece/tier display. Thus a partial UI integration scaffold exists, but no actual set data or runtime bonus engine is active.
- Active `CharacterInventory` has no ItemSets runtime calls. Hybrid has an equipment-change recalculation path.
- Active archive does not contain `SetEffects.smali`.
- All 162 item IDs used by Hybrid set definitions exist in active `rules/items.txt`. One display-name mismatch exists: item ID 313 is `Conjurer Robes` in Hybrid but `Conjurer Pantaloons` in active. This must be resolved by inspecting the actual item and intended set piece before importing the row.
- Therefore item-ID compatibility looks promising, but the set engine is not a drop-in data-only addition. It requires runtime recalculation hooks, expanded ItemSet model, SetEffects, and data loading. Preserve the active gear UI and connect it to the real data rather than replacing the grimoire.

### Dungeon trials: exact trigger and progression

- `DungeonTrials.tick()` is called from `Nemesis.tick()`, which is called from the active player update path in Hybrid.
- On area change it records the area, runs leave handling, and schedules a trial offer check after a delay.
- It runs only when the intro/card UI allows display and the game is not paused.
- `isDungeon()` requires a current map with `outdoor=false`, `house=false`, and at least six living hostile NPCs. Hostile collection excludes dead/disabled NPCs, summoned NPCs, and companions, and resolves hostility through `MobAbilities.ensure`.
- The trial state is persisted through game variables keyed by area/state. Offer and progress checks are time-scheduled.
- Trial progress counts the decrease in eligible hostiles. Completion threshold is 90% of the initial hostile count (integer-rounded up). The progress UI reports cleared/required counts.
- Trial kind includes opponent-family categories VS_UNDEAD, VS_BEASTS, VS_PEOPLE, VS_MONSTERS, and a timed SPEED challenge. The system has clear/declined/active/done/failed states and a flawless status.
- Speed trial failure is based on a time limit derived from initial hostile count. A separate failure condition can be recorded for an area.
- When completed, it pauses the game and opens a reward dialog that offers boons. Boon/stat hooks affect max HP, armor, attack speed, critical, movement speed, and outgoing damage. These bonuses are connected to CharacterSheet and SetEffects.
- This is a specific dungeon challenge loop. It is not evidence of procedural room placement or a generic pool of random dungeon events.
- It is strongly coupled to MobAbilities family classification, MobIntro's UI availability, Nemesis/game-variable persistence, DungeonDialog, and CharacterSheet/SetEffects stat hooks.

### Blood Moon: exact mechanics and dependencies

- Event cycle uses game time in 1,080-minute days. The active night window is 21:00–05:00 and belongs to the cycle's fifth-day phase (one event night per five game days).
- Event is active only if the current map is outdoor.
- Player update calls `BloodMoon.tick(player, delta)`; it checks state once per second and announces rise/fall transitions with `BLOOD_MOON_RISE` and `BLOOD_MOON_FALL`.
- Active enemy damage multiplier is 1.25; kill XP is multiplied by 1.5 and rounded.
- On kill, summoned enemies are excluded. The enemy must be close enough in level to the hero (enemy level + 4 >= hero level).
- Shard rewards: boss 5, miniboss 3; strong monsters level 10+ receive 1 or 2 (60% chance of 2); ordinary eligible monsters level 12+ have a 25% chance of 1. NPC and weak-monster races are excluded.
- Shard item ID is 8870 (0x22A6), named `Blood Shard` in Hybrid `rules/items.txt`.
- Hybrid ambient color arrays are integrated into `GameLevelRenderer`; event state is read by CharacterSheet damage calculations and NPC kill/XP handling.
- Active-project comparison: no named `BloodMoon` class or its listed call sites were found in active Smali. Active `rules/items.txt` has no item ID 8870. A port must therefore include the item definition and its icon/asset/string dependencies, not only the event class. The current active graphics archive was not part of the comparison inputs, so exact icon asset presence remains unresolved.
- Blood Moon is a coherent cross-cutting event (clock, outdoor gating, damage, XP, loot, ambience, notifications), not a single timed announcement.

## Revised porting complexity notes (static estimate only)

- Armor sets: medium/high. Item IDs mostly align; runtime engine, special effect engine, data file and stat/equipment hooks are missing or stubbed in active.
- Champion/elite/card stack: high. Shared MobAbilities state and multiple damage, spawn, AI, persistence, UI and localization hooks.
- Enemy AI tactics: high. Must merge into active PatrollerAI without losing the active consumable system; Hybrid's own generic potion branch must not duplicate healing.
- CompanionBrain: high. Changes multiple branches of CompanionAI decision flow.
- DungeonTrials: high. Depends on mob family/enhancement classification, persistence, UI gating, dialog, and hero stat hooks.
- Blood Moon: medium/high. Fewer gameplay hooks, but requires clock, rendering, kill/XP/loot and new item/icon/localization data.

These are static architecture estimates, not implementation or runtime-test results.


## Mob Quirks: catalog and effect routing (2026-11-17)

Source files inspected:
- Hybrid `smali/net/fdgames/Rules/MobQuirks.smali`
- Hybrid `ui/strings/strings.txt`
- Hybrid `smali/net/fdgames/Rules/MobAbilities$Mob.smali`

The `MobQuirks.KEYS` array contains 40 entries including ID 0 = empty/none. The 39 named traits occupy IDs 1–39. The localized strings file supplies a name and player-facing description for each trait. The descriptions below summarize the source text; they are not a claim that every edge case has been runtime-tested.

| ID | Key | Localized gameplay meaning |
|---:|---|---|
| 1 | hardy | Much more health than its kin. |
| 2 | vicious | Hits harder than usual. |
| 3 | nimble | Moves faster. |
| 4 | scarred | Takes less damage from all sources. |
| 5 | limping | Moves slower. |
| 6 | old | Slower, weaker attacks, and takes more damage. |
| 7 | thief | Steals gold on hit and attempts to flee; killing it returns the gold. |
| 8 | coward | Flees when badly hurt. |
| 9 | rock | Throws stones at range. |
| 10 | rabid | Bite can poison. |
| 11 | lone | Fights harder when no kin are nearby. |
| 12 | frenzy | Attacks faster below half health. |
| 13 | thickhide | Reduces weapon damage; magic/elemental damage is not reduced by the described effect. |
| 14 | potent | Every hit poisons. |
| 15 | skittish | Very quick and difficult to pin down. |
| 16 | veteran | Reduces close-range weapon damage; ranged/magic attacks are more effective. |
| 17 | berserk | Deals more damage when wounded. |
| 18 | loose_bones | Reassembles after being killed, more than once. |
| 19 | rusty | Hits temporarily weaken the target's armor. |
| 20 | bloated | Death releases a poison cloud. |
| 21 | wailing | A wail chills and slows the target. |
| 22 | fading | Physical blows can pass through; magic is more effective. |
| 23 | fastheal | Regenerates health; fire or poison temporarily suppresses healing. |
| 24 | unstable | Explodes on death. |
| 25 | overcharged | Attacks faster and can shock on hit. |
| 26 | ancient | Very large health increase. |
| 27 | manashield | A shield absorbs incoming damage before HP. |
| 28 | brittle | Takes more damage from weapons. |
| 29 | rotten | Takes greatly increased fire damage. |
| 30 | mimic (localized name: Battle-reader) | Tracks repeated player/companion moves and can anticipate a move after repeated use. |
| 31 | deserter | Vanishes when badly wounded and may return stronger later. |
| 32 | summoner | Calls kin into the fight; the description says twice per fight. |
| 33 | avenger | Nearby ally deaths increase its anger, healing it and increasing its damage. |
| 34 | packleader | Nearby pack members deal more damage while it lives; its death briefly routs the pack. |
| 35 | banner | Plants a banner that strengthens and protects nearby allies. |
| 36 | undying | Rises after a lethal blow unless killed by fire or holy damage. |
| 37 | reflector | Reflects one quarter of incoming spell damage to the caster. |
| 38 | shell | Reduces damage from the current opponent's frontal attacks; vulnerable from side/rear. |
| 39 | fearfire | Fire makes it flee briefly. |

### Code-level routing confirmed

The implementation is centralized rather than one class per trait:
- `setUp(NPC, Mob, boolean)` assigns traits and applies eligibility/weighting rules.
- `offense(...)`, `defense(...)`, `attackSpeed(...)`, `moveSpeed(...)`, `xpMultiplier(...)`, and `weaknesses/strengths(...)` feed trait modifiers into combat/stat calculations.
- `onHit(...)` handles hit-triggered effects.
- `onDeath(NPC)` handles death-triggered effects.
- `tick(NPC, Mob, delta)` handles periodic effects.
- `fightTick(...)` handles combat-state effects such as summon/banner/desert-related logic.
- `read(...)` implements Battle-reader behavior.
- `shield(...)` implements Mana Shield absorption.
- `plantBanner(...)` and `bannerGuard(...)` implement banner placement and nearby ally protection.
- `summon(...)` creates kin NPCs; `desert(...)` returns stolen gold, notifies Nemesis of escape, dismisses minions, and removes the deserter.
- `avenge(...)` and `hostilesAround(...)` support nearby-death/group behavior.

A few numerical effects are directly visible in Smali:
- Nimble: movement multiplier 1.15.
- Skittish: additional movement multiplier 1.25.
- Limping: movement multiplier 0.75.
- Old: movement multiplier 0.90 and attack-speed penalty 0.10.
- Overcharged: attack-speed bonus 0.20.
- Frenzy: attack-speed bonus 0.30 when current HP is below half maximum.
- Champion XP multiplier: 1.5. A non-weakness quirk can also yield 1.15 XP multiplier.
- Mana Shield initializes its shield pool to 20% of max HP, with a minimum of 5, and absorbs damage before HP until depleted.

### Important implementation nuance

The localized description is the player-facing contract, while Smali determines actual behavior. Some descriptions are broader than a single helper method and rely on several hooks. For example, Thief uses hit/death/escape persistence; Banner uses fight-tick placement plus a spatial guard calculation; Summoner creates NPCs and has separate minion-dismissal paths. Any future port must preserve these multi-hook lifecycles rather than implementing the descriptions as isolated stat modifiers.

### Champion registry distinction

- `CHAMPIONS` is a named-spawn-to-quirk-array registry.
- `DIRECT` is a base-spawn-to-level-bounded-variant mapping used by `directChampion`.
- `THIRD` maps selected named champion spawn IDs to a third quirk/trait.
- These registries are separate from ordinary random trait assignment performed during setup.
- The source contains a fixed list of named champion records; direct variant generation is a separate 1% roll path. Do not infer that every named champion is generated through the random path.

## Enemy-card and Blood Moon resource inventory (2026-11-17)

Hybrid resource archives were searched by filename and the UI code was checked for explicit image-path strings.

Observed:
- `ui_EK_Hybrid.zip` contains generic `ui/intro/intro_1.png` through `intro_11.png`, UI skins, fonts, and localized strings.
- `graphics_EK_Hybrid.zip` contains general packed atlases including `graphics/items.pack` + `items.png`, `items2.png`, `items3.png`, and `items_1174.png`; no standalone file with a filename explicitly identifying a Blood Shard, mob card, champion, quirk, or Nemesis was found.
- `particle_EK_Hybrid.zip` contains `particle/blood.p` and `particle/blood.png`, but the filename alone does not establish that these assets belong to Blood Moon.
- `MobIntroDialog.smali` contains no explicit named card/champion/quirk image path. It uses UI drawing/atlas and dynamic card data; a generic `.png` string is present, but it is not enough to identify a dedicated asset.
- Hybrid localization includes `BLOOD_MOON_RISE`, `BLOOD_MOON_FALL`, all 39 quirk names/descriptions, champion/elite/Nemesis card text, and card settings strings.

What remains unverified:
- Whether Blood Shard icon is a region inside the packed item atlas, and its exact region key.
- Whether the `intro_1..11` images are used by MobIntro cards or belong to a separate introductory/tutorial UI.
- Whether card visuals are assembled entirely from existing UI skin/portrait/atlas regions.
- Exact asset equivalence against the active mod cannot be established because active graphics/UI archives were not included in the comparison snapshot.

Do not classify these assets as missing solely because a filename search did not find a descriptive filename. Atlas region names and runtime texture lookup need a separate inspection.

## Remaining research tasks after this pass

1. Finish the method-by-method comparison of active vs Hybrid `CompanionAI` and `WorldEvents`.
2. Inspect Hybrid `graphics/items.pack` and item atlas region metadata to identify Blood Shard's icon key.
3. Trace MobIntroDialog's dynamic texture/portrait selection and determine the purpose of `ui/intro/intro_1..11.png`.
4. Search all Hybrid world/rules/quest files for dungeon-only triggers beyond DungeonTrials.
5. Inspect SetEffects token parsing and enumerate exact token-to-stat/effect mappings.
6. Continue to preserve the active enemy potion AI invariant; no AI replacement or patch is authorized.


## Active-vs-Hybrid method comparison: CompanionAI and WorldEvents (2026-11-17)

Comparison bases:
- Hybrid: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Active: `smali(20261117-044445).zip`, SHA-256 `ba88953d179f5b6e37980cc89bf252a437253ece5ea6bebbd8d470c8dcdbb3de`.

### CompanionAI

Both archives contain the same class descriptor and superclass:
`net/fdgames/GameEntities/AI/CompanionAI extends AI`.
Both also retain the `targetActorID` and `trap` fields and both constructors.

Method shape:
- Hybrid has named methods for `getTargetId()`, `isCompanion()`, `isCompanionAI()`, `requestState(NPCState)`, `retarget(int)`, `setState(NPCState)`, `update(int)`, and `updateFor(int)`, in addition to constructors.
- Active Smali has the corresponding obfuscated surface with `a(int)`, `a(NPCState)`, and `b()`, plus constructors. The active implementation's main update method is `a(int)`; the method names are obfuscated, not evidence that the class is unrelated.

Main update comparison:
- Active `a(int)` is 374 Smali lines; Hybrid `update(int)` is 697 lines.
- Both retain core companion AI responsibilities such as state transitions, targetActorID handling, and trap-related logic.
- Hybrid's update method explicitly calls `CompanionBrain.dodge(NPC)`, `next(NPC, targetId)`, `combat(NPC, targetId)`, `skills(NPC, targetId)`, `engage(NPC)`, and `idle(NPC)` at different decision points.
- The active `a(int)` method contains no calls to `CompanionBrain`; the active archive also has no `Rules/CompanionBrain` descriptor.
- Hybrid therefore adds a substantial tactical decision layer to the existing companion state machine. It is not a simple renamed or isolated helper addition.
- The active companion state machine should be treated as the compatibility base. A future integration should insert narrowly selected decision hooks and retain the active trap/state behavior, rather than replacing the entire class with Hybrid's longer update method.

Status:
- CONFIRMED: the active class lacks the Hybrid CompanionBrain calls and named CompanionBrain class; Hybrid adds multiple tactical decision branches.
- NOT YET VERIFIED: every individual behavior difference inside the 374-line active state machine versus the corresponding sections of the 697-line Hybrid method. A full control-flow alignment is still needed before selecting individual hooks for a port.

### WorldEvents

Both archives contain `net/fdgames/GameWorld/WorldEvents` with the same two static list roles:
- list of `WorldEvent`
- list of `EventLocation`

The method descriptors have matching parameter/return shapes despite obfuscation in the active archive:
- Hybrid `describeLocation(String, int): String` ↔ active `a(String, int): String`
- Hybrid `pickEvent(FDUtils.Rarity): WorldEvent` ↔ active `a(FDUtils.Rarity): WorldEvent`
- Hybrid `getEvent(String): WorldEvent` ↔ active `a(String): WorldEvent`
- Hybrid `pickRandomEvent(): WorldEvent` ↔ active `a(): WorldEvent`

Both constructors load the same data paths:
- `data/world/event_locations.txt`
- `data/world/events.txt`

The Hybrid constructor parses those two files into the location and event lists. The active constructor also references both paths and retains the same broad parser/list structure. Hybrid's deobfuscated method names make the API easier to read, but this comparison does not show that WorldEvents is a new Hybrid feature missing from the active project.

Hybrid data snapshot:
- `world/events.txt`: 17 event records plus header.
- `world/event_locations.txt`: 38 location records plus header.
- Event records include rarity, name table, one or more spawn IDs, location IDs, minimum/maximum level, title and announcement text.
- Location records include localized descriptive text for the event location.
- The Hybrid world archive's location table includes entries for caves/tombs and outdoor regions; the event records can therefore describe roaming encounters at both kinds of location.

Active-data limitation:
- The active Smali snapshot proves that the runtime class loads the same two relative data paths, but the active world data archive was not among the comparison files inspected in this pass. Do not assume the active event list is byte-identical to Hybrid's.
- Preliminary conclusion: WorldEvents runtime architecture is already present in active. The remaining question is whether Hybrid adds or changes event definitions, locations, rarity, or spawn content in its world data. This is a data comparison task, not a reason to port the Hybrid WorldEvents class wholesale.

## Updated research conclusions

1. Companion AI is a real Hybrid enhancement over the active class: the core state machine exists in both, but Hybrid inserts a CompanionBrain tactical layer at multiple decision points.
2. WorldEvents is not a newly missing runtime subsystem in active. Both versions load the same event/location data paths and expose matching method shapes under different names. Compare data before considering any changes.
3. The enemy potion-use preservation rule remains specific to the enemy PatrollerAI path; it does not justify replacing or modifying companion AI consumable logic.
4. No code changes, APK build, or runtime test were performed in this comparison.


## Armor-set token grammar and signature-effect catalog (2026-11-17)

### Tier-token grammar

The Hybrid `ItemSets.parse(String)` implementation confirms the data format:
- A row is tab-separated: set ID, comma-separated item IDs, tier definitions, signature definition.
- A tier is encoded as `pieceCount:token|token|...`.
- A token is either a boolean flag (for example `guard`, `stability`, `stunimmunity`) or a key/value integer (for example `hp=10`, `rfire=10`).
- The parser applies every tier whose piece threshold is met; bonuses from multiple tiers accumulate.
- The complete-set signature is stored separately and becomes active only when the worn count reaches the set's full `slots` count.
- Signature parameters are colon-separated integers and are stored in `ItemSets$ItemSet.fxParams`.

Direct tier token fields confirmed in `ItemSets$Totals` / `ItemSets.apply`:
- Attributes: `str`, `end`, `agi`, `int`, `awa`, `per`.
- Resistances: `rfire`, `rcold`, `rshock`, `rdeath`, `rtoxic`, `rspirit`.
- Other numeric totals: `armor`, `hp`, `mana`, `detect`, `devices`, `gossip`, `crit`, `aspd`, `mspeed`, `dodge`.
- Boolean flags: `guard`, `stability`, `stunimmunity`.

### Signature-effect catalog from Hybrid localization

The UI string table documents the following 34 signature keys and their intended player-facing effects. These descriptions are localization evidence; runtime hooks are routed through `SetEffects` and must be verified against the code when implementing any particular effect.

| Signature key | Intended effect from localized description |
|---|---|
| fleet | Increased movement speed. |
| scrapper | After taking a hit, the next blow within a time window deals bonus damage. |
| rings | Chance to halve a physical hit. |
| bulwark | Bonus armor while standing still. |
| forest | Chance to evade arrows and other ranged attacks. |
| grace | Each kill restores mana and a percentage of health. |
| troll | Regenerates health during combat, faster below 30% health. |
| cryptward | Bonus damage to undead and reduced damage received from undead. |
| holywrath | Melee attackers take spirit damage. |
| shadowstrike | Bonus damage against enemies at full health. |
| unbroken | Reduces heavy blows above a health-relative threshold. |
| skirmish | A kill grants temporary attack speed. |
| thorns | Melee attackers receive a percentage of the damage they deal. |
| frostbite | Chance for a hit to slow the target. |
| execute | Bonus damage against enemies below a health threshold. |
| arcforge | Part of incoming damage returns as mana/adrenaline. |
| ashburst | Chance to burn an attacker when hit. |
| diligence | Restores mana periodically. |
| charge | Every Nth hit adds shock damage. |
| soulsip | Each kill restores a percentage of maximum mana. |
| glory | Each kill adds temporary damage stacks up to a cap. |
| forgefire | Weapon hits add fire damage. |
| beasthunter | Bonus damage against beasts. |
| lucky | Chance for an enemy hit to miss completely. |
| undying | A lethal blow leaves the wearer at 1 HP, subject to a cooldown. |
| smite | Critical hits stun the target. |
| trapsense | Reduces damage taken from traps. |
| energyshield | Periodically creates a barrier that absorbs part of the next hit. |
| storm | Chance for a hit to call lightning and deal shock damage. |
| hex | Chance to curse a target, reducing its outgoing damage temporarily. |
| wilds | Regeneration outside combat. |
| madness | Chance for a damage surge, with a separate chance of self-damage. |
| manashield | Part of incoming damage is paid from mana while mana remains. |
| bladesip | Weapon hits restore mana. |

### Runtime hook distribution

Directly observed in `SetEffects.smali`:
- `afterContactSets`: holywrath, thorns, bladesip, arcforge, scrapper, smite, frostbite, ashburst, hex.
- `afterDamageSets`: undying.
- `armorBonusSets`: bulwark.
- `attackSpeedSets`: skirmish.
- `modifyIncomingSets`: scrapper, manashield, beasthunter, unbroken, shadowstrike, trapsense, rings, execute, energyshield, madness, cryptward, beast, lucky, forest.
- `moveSpeed`: fleet.
- `onCreateDamage`: forgefire, charge, storm.
- `onKill`: skirmish, soulsip, grace, glory.
- `tickSets`: wilds, troll, diligence, bulwark.
- Other public helpers include crit bonus, damage bonus, poison/bleed checks and cleansing, state/totals access, and a general `has(sheet, key)` query.

Implementation implication:
- The signature system is not one generic callback. Effects are distributed across multiple combat and periodic hooks.
- Some keys appear in more than one hook because their behavior has both an incoming-damage and follow-up/trigger component.
- The UI descriptions and token parser are useful for data-driven design, but a port needs the full SetEffects hook surface and matching active CharacterSheet/Character damage call sites.

## Blood Shard icon: atlas key confirmed (2026-11-17)

The earlier filename-only search could not establish whether the shard icon existed. A direct atlas metadata check resolves this:
- Hybrid `graphics/items.pack` contains a region named `blood_shard`.
- Hybrid `rules/items.txt` defines item ID `8870` as `Blood Shard`, category `general`, with icon key `blood_shard`.
- The item row and atlas region therefore match by exact icon key.
- This confirms that Hybrid's supplied graphics archive includes the named icon region. It does not establish whether the active mod's graphics atlas already contains an equivalent region; the active graphics archive has not been compared.

## Research status update

- Mob Quirks: all 39 named trait keys and localized descriptions catalogued; central method routing and several numerical values confirmed statically.
- Companion AI: active-vs-Hybrid main update comparison completed at the hook-presence level; full branch-by-branch control-flow alignment remains pending.
- WorldEvents: matching runtime API/data paths confirmed; active world event data still needs direct comparison.
- Armor sets: tier token grammar, totals fields, 34 signature descriptions, and runtime hook distribution documented.
- Blood Shard: Hybrid item icon key confirmed in the packed atlas.
- No code changes, APK build, or runtime test performed.


## Dungeon-event and enemy-card asset audit (2026-11-17)

### Dungeon-specific content: scope clarified

A second archive-wide scan of Hybrid Smali for dungeon/trial/encounter/room/event references found one dedicated dungeon challenge subsystem: `Rules/DungeonTrials.smali` plus `UI/DungeonDialog.smali`. The other references are consumers/hooks, help UI, or unrelated systems. No separate room-event director, random dungeon-room encounter manager, or dungeon event table was identified in the supplied Hybrid Smali archive.

Do not confuse the following systems:
- `DungeonTrials`: challenge state machine that can offer a trial in a dungeon after its hostile-count gate; it has trial progress, failure/completion, and boon selection.
- `WorldEvents`: named roaming monster sightings tied to overworld location IDs and dynamic event scheduling.
- `GameWorld/SpawnTables`, `SpawnTable`, `SpawnTableEntry`: general spawn selection tables. Their presence alone does not establish a dungeon-room event system.

This is a bounded negative finding for the supplied Hybrid Smali archive, not proof that no dungeon events are implemented in map scripts, quests, or other unprovided content.

### World event data inventory

The supplied Hybrid `world/events.txt` contains 17 data records (excluding header); `world/event_locations.txt` contains 38 location records. The runtime classes load:
- `data/world/events.txt`
- `data/world/event_locations.txt`

The active Smali snapshot contains equivalent classes `WorldEvents`, `DynamicEvent`, `WorldEvent`, and `EventLocation`. Method counts and parameter/return shapes match Hybrid for each class, although active method names are obfuscated. This supports the conclusion that the runtime subsystem already exists in active; it does not establish that active data files match Hybrid. The active comparison archive is Smali-only and contains no world data, so the 17/38 records have not yet been compared against active.

### MobIntro portrait and localization path

The Hybrid `MobIntroDialog.picture(NPC)` and `puppet(NPC)` methods do not select a separate champion portrait catalog. Both resolve the NPC's `spawn_id` through `Rules.getSpawn`, read `Spawn.spriteName`, strip quote delimiters, take the first semicolon-separated sprite name, and resolve its animation set through `GameAssets`. The picture method uses the IDLE/LD animation's first frame, then trims/caches it under the runtime path `data/sprites/<spriteName>.png`. The dialog therefore uses the creature's existing in-game sprite/animation as its portrait source.

Hybrid `ui/strings/strings.txt` contains the `MOB_INTRO_*`, `MOB_STATS_*`, `MOB_AFFIX_*`, and `MOB_QUIRK_*` labels/descriptions, including Russian translations. The supplied graphics archive does not include a separate MobIntro portrait folder; this is consistent with the code's sprite-derived portrait path. The supplied UI archive contains `ui/intro/intro_1.png` through `intro_11.png`, but no inspected code has yet linked those files to MobIntroDialog, so their role remains unconfirmed.

### Active comparison status

The active Smali snapshot has none of the named Hybrid classes `Rules/DungeonTrials`, `Rules/MobIntro`, `UI/MobIntroDialog`, or `UI/CardFx`. It does have the four WorldEvents runtime classes with matching method shapes. This is class-presence evidence only; no feature-equivalence claim is made for differently named active classes.

No code changes, APK build, or runtime test performed.


### Intro artwork classification and WorldEvents record sample

The `ui/intro/intro_1.png` through `intro_11.png` files are not MobIntro card artwork. `GameAssets.loadIntro()` explicitly registers these 11 textures as stages of the game's general opening/tutorial intro, paired with localization keys `INTRO_1` through `INTRO_11`. MobIntroDialog instead derives its image from the NPC sprite animation as described above.

The 17 Hybrid world-event rows are named roaming-monster sightings, not dungeon-room encounters. Their records include:
- High-level entries: lich and red/white/green dragons (rarity `un`, minimum level 14–16), plus higher-level manticore/minotaur/hill giant/troll/skeleton variants.
- Mid-level entries: green dragon, hill giant, manticore, skeletons, minotaur, elder troll, and ursan chief, with level bands around 11–18/20.
- Some events include secondary spawn IDs (e.g. minotaur, troll, skeleton, ursan groups); others are single-spawn sightings.

The exact data remains in Hybrid's `world/events.txt`; the list above is a category-level summary, not a replacement for the source table.


## Scope adjustment: armor sets deferred (2026-11-17)

Per user decision, armor-set research is paused and removed from the active audit queue. Do not spend further audit time on ItemSets, SetEffects, set UI or set balancing until both prerequisites are complete:
1. ItemManager is fully implemented and stabilized.
2. Equipment upgrade system is implemented.

Previously collected Hybrid armor-set findings remain historical reference only. They are not an active porting target and must not drive implementation before those prerequisites.

## Champion and Nemesis lifecycle deep-dive (2026-11-17)

### Distinct layers

The inspected Hybrid implementation keeps three concepts separate:
- Direct champion spawn variants: MobQuirks.directChampion(spawnId, level) can replace a base spawn with a predefined champion spawn ID. The predefined CHAMPIONS mapping assigns two quirk IDs to named champion variants.
- Random elite affixes: MobAbilities.ensure(NPC) builds the runtime mob model, resolves family/tier/abilities and can roll an affix using stable NPC-based randomness and the configured elite chance. This is separate from direct champion replacement.
- Nemesis: a persistent, evolving named champion selected from the champion catalog and tracked across areas/encounters. It is not simply another random affix.

### Runtime model

MobAbilities$Mob stores the per-NPC runtime state, including:
- champion, affix, family, tier;
- quirk1, quirk2, nemesis;
- ability cooldown/readiness arrays and pending ability/target;
- combat tracking such as damage by type, engagement time, HP percentage;
- quirk-specific state for summons, banners, shields, stolen items, reassembly, desertion, regeneration and one-time effects.

This confirms that champion/elite behavior is spread across a shared runtime record and several hook families; porting only a spawn-table change or the intro dialog would be incomplete.

### Nemesis persistence and progression

Nemesis state is stored through Settings.getGlobalVariable/setGlobalVariable and persisted by Settings.save(). The inspected keys include id, rank, adapt, next, escaped, kills, fled, and move.

Confirmed behavior from the Smali:
- The Nemesis is remembered only for spawn IDs recognized by MobQuirks.isChampion and present in the configured order.
- First selection initializes ID/rank and counters; later encounters can increase rank, capped at 5.
- A recorded damaging hit by the hero or a companion contributes damage by damage type and updates engagement time. This is the input for adaptation/learning.
- A champion escaping can advance Nemesis rank and the escaped counter; the recorded move hash can be retained.
- On Nemesis death, its active ID/rank/adaptation and encounter counters are reset, the slain counter increments, and the reward path grants gold plus trophy item ID 0x2288 if that item exists in rules.
- Area entry can schedule a delayed ambush when Nemesis is active and Nemesis cards are enabled. The inspected roll is 35% (random 1–100 <= 35), with a delay of 4–10 game-time units; the ambush is cancelled if the player leaves that area or the game is paused at trigger time.
- Nemesis setup marks the runtime mob as champion, applies its mapped quirks, grants rank-dependent learned quirks, increases HP percentage, and can raise its level relative to the hero within the spawn-level/rank bounds.

### Porting implications

A safe staged implementation would need, at minimum:
1. Spawn replacement/eligibility rules for direct champions.
2. A per-NPC runtime state equivalent to the Mob record.
3. Separate affix and quirk application hooks.
4. Nemesis persistence, learning, escape/death/area-transition lifecycle.
5. Enemy card queue and display integration if cards are selected.

No one of these layers should be treated as a drop-in standalone feature. Active AI's existing AIWrapper consumable logic remains a hard preservation constraint; Hybrid MobTactics generic potion healing must not be imported unchanged.

## Dungeon content scan: quest archive findings (2026-11-17)

The supplied Hybrid quest archive contains ordinary quest narrative/state tables and bounty variation data, not map event scripts. A keyword scan found two quest descriptions that mention dungeons:
- prisoners_dilemma.txt: narrative references prisoners in Bluerock Castle dungeons.
- want_letter_back.txt: quest stages describe capture, escape, a cultist leader and leaving a dungeon through sewers.

These are quest narrative records; their presence does not establish a reusable random dungeon-event system.

The bounty variation tables add a different kind of special encounter data:
- bounty_ilmara_var.txt: 18 records, all rarity C.
- bounty_varsilia_var.txt: 55 records, all rarity C.
- Their schema includes up to three spawn IDs, named target, reward table, difficulty, location IDs, duration, faction changes and min/max levels.
- quest_locations.txt includes dungeon/cave/tomb/castle chamber location descriptors as well as outdoor locations.

This is evidence of named bounty/champion targets that can be placed in predefined indoor locations. It is not evidence of procedural room events. The supplied archive does not include map scripts or the runtime code that consumes every quest variation field, so further conclusions require those sources.

No code changes, APK build, or runtime test performed.


## Enemy card lifecycle and discovery persistence (2026-11-17)

### Discovery keys and one-time display

MobIntro.newKeys(NPC, Mob) creates discovery keys only for hostile mobs. It independently checks:
- champion identity: champ_<spawn_id>;
- elite affix: affix_<affixId>;
- each assigned quirk: quirk_<quirkKey>;
- carried item category: carrier.

Each key is checked in GameVariables under GL_mobintro_<key>. New keys are marked as seen when the card is opened, not merely when the NPC is encountered. Consequently, the system remembers which champion variants, affixes, quirks and carrier trait the player has already had explained.

### Queue and display gate

MobIntro.consider() rejects disabled/switched-off cards, null/dead NPCs and mobs with no undiscovered keys. If a card can be shown immediately, it is opened; otherwise the NPC's unique actor ID is added to a deduplicated FIFO queue.

MobIntro.canShowNow() requires:
- GameHud and Stage to exist;
- no conversation to be open;
- HUD mode 0;
- a living/active player;
- no visible Window actor currently attached to the stage.

MobIntro.pump() runs from Nemesis.tick(). It first gives priority to a pending Nemesis card, then processes the normal FIFO queue. It resolves the actor ID back to a MapActor, discards dead/disabled or non-NPC entries, rechecks the runtime Mob and undiscovered keys, and opens the next eligible card. This means queued entries are revalidated rather than blindly displayed later.

Opening a normal card marks all currently new discovery keys as seen, sets the active flag and focus actor ID, pauses the game, and constructs MobIntroDialog with a card type determined by champion/elite status. A Nemesis card has its own pending slot and uses Nemesis.story() as its entry list; it is prioritized over the normal queue.

### UI dependencies

The presentation layer is not only MobIntroDialog. It directly depends on CardFx and its nested Backdrop, AuraImage and Swarm helpers, plus GameHud/Stage, actor pause/focus handling, MobAbilities/MobQuirks data and localization keys. CardFx owns shared textures and animation helpers (pop-in, seal, swarm, vignette, shake, count-up and tap-to-skip), with an explicit disposeResources() path.

The card is therefore a model + discovery persistence + queue + modal lifecycle + animation/UI integration feature. Recreating only the dialog layout would omit most of its behavior.

### Settings and save semantics

The general card toggle is stored via GameVariables key GL_mod_mobcards_off. Per-discovery seen flags use GL_mobintro_* keys. These are separate from Nemesis' own Settings global-variable state.

No code changes, APK build, or runtime test performed.


## Hybrid TMX map audit: dungeon events and scripted triggers (2026-11-17)

### Archive integrity and scope

New input `tmx_EK_Hybrid.zip`:
- SHA-256: `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`
- 320 files: 137 `.tmx`, 82 `.tsx`, 101 `.png`.
- XML parsing completed for all 137 maps.

Object counts across maps:
- `spawn`: 4,856
- `mapeffect`: 1,267
- `container`: 578
- `trap`: 465
- `mapitem`: 450
- `light`: 439
- `entry`: 303
- `conversation`: 260
- `transition`: 196
- `staticNPC`: 143
- `secretdoor`: 100
- `trigger`: 99
- `plant`: 63
- `bed`: 21
- `restpoint`: 18
- `castle`: 13
- `waypoint`: 6

### Confirmed: DynamicEvent anchors exist inside dungeons

The map archive contains 40 TMX objects with both `event_location` and `event_spawn`. These represent 38 unique location IDs; the two extra placements are duplicates in `I12_tmp.tmx`. The 38 unique IDs match the 38 records in Hybrid `world/event_locations.txt` exactly: no missing or extra location IDs.

These are not limited to outdoor maps. Examples of indoor/dungeon anchors include:
- `D11_abbey_1`, `D11_abbey_2` in `D11_abbey.tmx`
- `D8_cave1_1` in `D8_cave1.tmx`
- `E12_cave_1`, `E12_cave_2` in `E12_cave.tmx`
- `F8_cave_1` in `F8_cave.tmx`
- `F9_mausoleum_1` in `F9_mausoleum.tmx`
- `G10_tomb_1` in `G10_tomb.tmx`
- `G7_tomb_1` in `G7_tomb.tmx`
- `H11_cave_1` in `H11_cave_1.tmx`
- `H8_tomb_1` in `H8_tomb.tmx`
- `I12_cave_1`, `I12_cave_2` in `I12_cave.tmx`
- `J8_cave_1` in `J8_cave.tmx`

Hybrid `world/events.txt` event location lists explicitly reference these cave, tomb, mausoleum and abbey IDs. For example, high-tier lich/dragon events can be assigned to several of these interior locations. Thus the prior statement that WorldEvents are only overworld sightings is incorrect: the same DynamicEvent system can select locations inside dungeons. It is still a named rare/roaming monster encounter system, not evidence of a general random-room event director.

### Runtime path verified in Smali

- `GameScreen` reads TMX `event_location` and `event_spawn` properties and calls `MonsterSpawn.setEventLocation(location, spawnIndex)`.
- `MonsterSpawn.setEventLocation` accepts a location only if `DynamicEvent.findByLocation(location)` returns a current event; empty spawn index defaults to `1`.
- During spawn construction, if `eventSpawn > 0` and a DynamicEvent exists at that location, the marker's spawn ID is replaced with the event's primary spawn ID and the NPC receives the event name.
- The created NPC stores `eventSpawnLocation`; secondary spawn IDs from the selected event are instantiated as additional NPCs.
- `GameData.updateDynamicEvents()` expires old events and attempts new generation when the hero is level 11+, fewer than two events are active, and a 1–100 roll is <=3. The constructor selects a random event by rarity and one location from that event's location list; duplicates/occupied locations are rejected. Expiration is randomized to 4–8 game days.
- Event selection filters by player level against event min/max level and falls back through rarity tiers if the requested tier has no eligible records.

Therefore, dungeon dynamic encounters are driven by the same persisted world DynamicEvent list, with fixed TMX anchor points in the relevant dungeon maps.

### Separate map-scripted encounters and triggers

The 99 TMX `trigger` objects are not a general-purpose random-event manager. Their current action vocabulary is small and explicit:
- `StartConversation` (79 uses)
- `SetVariable` (52)
- `ItemActivate` (7)
- `NPCSpawn` (4)
- `SaveGame` (2)
- `IncVariable`, `ItemDeactivate`, `StartItemConversation`, `ItemHide`, `ItemWalkable`, `LoseItem` (one each)

Conditions are mainly quest-variable comparisons, party membership, player level, NPC area/death, and item state. These triggers implement quest progression, scripted conversations, doors/traps, and ambushes.

Confirmed scripted spawn/ambush examples:
- `D9_crypt.tmx`: one-time `NPCSpawn#ambush` plus `ItemActivate#grate1` when `TMP_D9_ambush < 1`.
- `I3_ark2.tmx`: one-time `NPCSpawn#ambush` plus `ItemActivate#beam_ambush`.
- `E9.tmx`: after companion Liserpix is in party and `safe_passage == 10`, sets state, spawns `outlaws`, and starts the outlaw-chief conversation.
- `H10_mine.tmx`: spawns Teram when `goblin_hunt2 == 10` and Teram is not already in the area.
- `G7_tomb.tmx` and `F11_tomb.tmx`: quest-state triggers activate trap/grate objects.

### Dungeon-system conclusion

There are at least three distinct layers in Hybrid map content:
1. DynamicEvent monster encounters, including fixed anchors inside caves/tombs/abbey/mausoleum maps.
2. Quest/script-driven local encounters and ambushes through TMX triggers and named NPCSpawn groups.
3. Ordinary spawn points/tables, traps, map effects, secret doors and conditional map items.

No standalone random-room event director has yet been identified. This is now a narrower and more accurate finding: dungeon events do exist, but they are implemented through DynamicEvent anchors and local map scripts rather than a separate dungeon-event manager.

### Scope decision

Armor-set research is paused by explicit user decision. Preserve existing findings, but do not spend further audit time on armor sets until ItemManager is complete and equipment-upgrade implementation is finished. No armor-set porting work is authorized.

No Smali changes, APK build, or runtime test performed.


## TMX map logic audit: spawn, trigger, trap and map-item patterns (2026-11-17)

### Archive identity and scope

New map archive: `tmx_EK_Hybrid.zip`
- SHA-256: `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`
- 137 TMX maps, 82 TSX tilesets, 101 PNG assets (320 files total).

The following counts are object instances parsed from the supplied TMX files, not unique gameplay definitions:
- 4,856 `spawn`
- 1,267 `mapeffect`
- 578 `container`
- 465 `trap`
- 450 `mapitem`
- 303 `entry`
- 260 `conversation`
- 196 `transition`
- 143 `staticNPC`
- 100 `secretdoor`
- 99 `trigger`

### Spawn markers and conditional encounter composition

Across the 4,856 spawn objects:
- 1,093 specify `spawntable`; 24 distinct spawn-table IDs are referenced.
- 504 specify `conditions`; observed condition families include VariableLower (345), VariableEqual (126), VariableGreater (72), IsItemInActive (11), PlayerIsLevel (2), NPCIsDead (2), and party/area-related conditions.
- 318 specify `quest_spawn`: value 1 on 81 objects and value 2 on 237 objects.
- 333 specify `respawn`.
- 161 specify `unique_tag`.
- 40 have `event_location` and `event_spawn`; 38 unique event location IDs, matching the 38 location records in Hybrid `world/event_locations.txt`.

The most frequently referenced spawn tables include `skeletons` (250), `beasts` (146), `goblins` (113), `bandits` (86), `orcs` (64), `jungle` (61), `jabal_spider` (55), `inori` (52), and `hobgoblin_ice` (44). This demonstrates that map placement can delegate actual composition to named spawn tables instead of hardcoding one creature at each point.

### Trigger action classification

The 99 `trigger` objects contain these action command counts:
- StartConversation: 79
- SetVariable: 52
- ItemActivate: 7
- NPCSpawn: 4
- SaveGame: 2
- IncVariable, ItemDeactivate, StartItemConversation, ItemHide, ItemWalkable, LoseItem: one each.

Most triggers are therefore quest/conversation state transitions, not combat encounter generators. The four explicit NPCSpawn trigger actions are localized scenario encounters. Verified examples:
- `D9_crypt.tmx`: sets `TMP_D9_ambush`, spawns group `ambush`, activates `grate1`.
- `I3_ark2.tmx`: sets `TMP_ark_ambush`, spawns `ambush`, activates `beam_ambush`.
- `E9.tmx`: when Liserpix is in party and `safe_passage=10`, advances quest state, spawns `outlaws`, and starts conversation with `outlaw_chief`.
- `H10_mine.tmx`: a named trigger `teram` spawns Teram when `goblin_hunt2=10 and Teram is not already in the area.

Trigger condition families are dominated by VariableLower (69) and VariableEqual (44), followed by NPCIsInParty (15), NPCinArea (10), PlayerIsLevel (9), and related party/area/state checks. This reinforces that these are deterministic quest-state encounters rather than a general random-room event director.

### Trap objects

All 465 trap objects use only two trap IDs:
- `spikes`: 373 instances
- `bear`: 92 instances

Most trap instances carry `minlevel`, `maxlevel`, and sometimes `random_range` / `spawn_chance` values. The map data therefore places trap points and supplies level/range/chance parameters; it does not define dozens of independent trap classes.

### Interactive map items and dungeon mechanisms

450 mapitem objects include:
- 179 grates
- 71 bridges
- 55 energy barriers
- 50 levers
- 49 generic barriers
- remaining runes, nests and special objects.

143 mapitems have conditions; 36 define `conditions_activate` and 14 define `conditions_deactivate`. The object schema also uses `active_sprite`, `inactive_sprite`, `barrier`, `walkable`, `nonwalk`, `bridge`, `active_effect`, and `toggle_items`. These properties provide a reusable map-object state system for doors, barriers, bridges, levers and environmental mechanisms. It is distinct from NPC encounter scheduling.

### Updated conclusion

Hybrid dungeon content is assembled from several layers:
1. DynamicEvent anchor points for roaming/special monster events, including dungeon maps.
2. Conditional `spawn` objects and spawn tables for map population, respawns and quest-dependent enemies.
3. Explicit trigger actions for a small number of scripted ambushes and NPC appearances.
4. Quest-controlled mapitems for barriers, grates, bridges, levers and environmental puzzles.
5. Dedicated DungeonTrials for the separate dungeon challenge/boon loop.

No universal random-room event generator was identified in the supplied TMX/Smali scope. This does not exclude behavior driven by quest/conversation scripts outside the map archive.


## TMX runtime pipeline verified in Hybrid Smali (2026-11-17)

The map-object statistics above were cross-checked against the supplied Hybrid Smali archive.

### Spawn object loading

`Screens/GameScreen` parses TMX `spawn` objects during map setup:
1. If `spawntable` exists, it calls `GameWorld.spawnTables.pickEntry(tableId)`.
2. If the map object has `spawnChance`, it rolls an integer 1–100 and rejects the spawn when the roll exceeds the configured value.
3. It checks the NPC's persistent-death state where the spawn identifier is applicable.
4. It creates `MonsterSpawn` from the selected `SpawnTableEntry`, passing the selected spawn ID and SpawnData.
5. It applies optional wander, faction, facing, tag, and conditions fields.
6. `quest_location` and `quest_spawn` are read as a pair and stored on MonsterSpawn through `setQuestLocation(location, questSpawn)`.
7. `event_location` and `event_spawn` are read as a pair and stored through `setEventLocation(location, eventSpawn)`.
8. It also carries unique tags and may create a conversation Trigger from the SpawnTableEntry's conversation range/conditions.
9. The primary MonsterSpawn is added to GameLevelData.spawns; secondary and tertiary spawn lists from the selected table entry are placed at random free coordinates near the primary spawn.

Important distinction: the map object's `conditions` field is copied into MonsterSpawn by `setConditions`; it is not the same as a trigger action. Quest/event location metadata are also separate fields.

### SpawnTable selection

- `SpawnTables` loads its table-name list from `data/world/spawntables/list.txt`.
- Each `SpawnTable` reads `data/world/spawntables/<name>.txt`.
- `SpawnTable.pickEntry(rarity)` filters entries through `SpawnTableEntry.matches(rarity)`, then randomly chooses among matches.
- If the requested rarity has no entries, selection falls back one tier at a time: ULTRA_RARE → RARE → UNCOMMON → COMMON. If COMMON has no matching entry, it returns null.
- `SpawnTableEntry.matches` requires the player's level to be within min/max and its rarity to match; it also evaluates the entry's ConditionsSet.
- Entry records can define primary spawn ID/SpawnData, faction, min/max level, rarity, conversation range/conditions, and secondary/tertiary spawn lists, tags and placement distances.

Thus spawn-table composition is level-, rarity-, and condition-dependent, and can create multi-creature groups with optional conversation behavior. This is a reusable encounter composition layer, not a separate dungeon event system.

### Scripted trigger command path

- `ActionsSet` parses action strings into `ScriptedAction.ActionType` values and executes each action in order.
- `NPCSpawn` is a supported action type, alongside NPCDespawn and other quest/map actions.
- The four explicit NPCSpawn trigger uses counted in the supplied maps are only the visible map-trigger instances; conversations and other script sources may also issue spawn/despawn actions.
- `Condition` parses trigger condition types; `MapItem` separately reads `conditions_activate` and `conditions_deactivate`.

The earlier H10 mine example is precisely gated by `goblin_hunt2=10` and `NPCNotinArea#teram`; its trigger action is `NPCSpawn#teram`.

### Scope boundary

The uploaded map archive contains TMX/TSX/PNG only. It does not include the Hybrid conversation/script text resources or an active-mod TMX comparison archive. Therefore the current audit can prove map-side trigger wiring and Smali runtime support, but cannot yet exhaustively enumerate dialogue-driven spawns or compare active map content.


### Quest-spawn and DynamicEvent handoff verified in MonsterSpawn

Further trace of `MonsterSpawn.spawn()` clarifies that `quest_location + quest_spawn` is not a generic switch for arbitrary quest waves:
- The location is resolved through `DynamicQuest.findActiveQuestAtLocation(location)`.
- If the active dynamic quest is an item quest, the spawn is configured as a GUARDIAN and its level is based on the dynamic quest difficulty (with the implementation's -2/minimum-1 adjustment).
- If it is a bounty quest, `quest_spawn=1` selects the variation's primary `spawn_id`, assigns the target name and uses the dynamic quest difficulty as spawn level.
- `quest_spawn=2` selects the variation's secondary `spawn_id2`, uses difficulty -2/minimum 1, and assigns the bounty hostile faction.
- Bounty quest targets receive a `DQ_<dynamicQuestId>` tag.

This explains why the map archive contains only values 1 and 2 for the 318 `quest_spawn` markers: they designate the two target slots used by dynamic bounty quest variations.

The DynamicEvent path is also explicit: when `eventSpawn > 0`, `MonsterSpawn.spawn()` resolves the active DynamicEvent by `eventLocation`, replaces the map's placeholder spawn ID with the event's primary spawn ID, and assigns the event's display name. If no active event is found at that location, it falls through to ordinary spawn setup. Therefore TMX event anchors are placeholders whose actual creature is selected at runtime from the active DynamicEvent.

Quest respawn handling is separate: `MonsterSpawn.respawnForQuest()` checks whether an active dynamic quest exists at its quest location, finds NPCs created by that spawner ID, marks them destroyed, and sends a SPAWN message to the spawner. This is a quest-target lifecycle hook, not the ordinary numeric `respawn` timer.


### DynamicEvent group materialization

The final stage of the event anchor was traced in `MonsterSpawn.spawn()`:
- The primary event NPC is marked with `NPC.eventSpawnLocation` when `eventSpawn == 1`.
- The active DynamicEvent is resolved again by that location.
- Its `spawn_id2` field is split on semicolons by `DynamicEvent.getSecondarySpawnIds()`.
- Each nonempty secondary ID creates an additional NPC from a copied Rules.Spawn definition.
- Secondary NPC coordinates are randomized independently within ±50 map units of the primary NPC.

Therefore the event table's secondary spawn list is not merely descriptive: it is instantiated at runtime around the primary event creature. The TMX event anchor supplies the location and primary/secondary slot marker; the active WorldEvent record supplies the actual creature composition.


## TMX spawn lifecycle and dynamic-event execution audit (2026-11-17)

### Archive inventory (TMX object properties)

The supplied `tmx_EK_Hybrid.zip` contains 137 TMX maps. Parsed object inventory:
- 4,856 objects of type `spawn`;
- 24 distinct `spawntable` names referenced by map spawn anchors;
- 340 distinct fixed `spawn` IDs;
- 80 distinct `quest_location` IDs;
- 38 distinct `event_location` IDs (40 placements; two additional placements are in `I12_tmp.tmx`);
- 81 objects carry `quest_spawn` (1 or 2) and 237 carry `quest_spawn=2`? Correction: exact counts from the archive are 81 with marker 1 and 237 with marker 2, total 318.
- 40 event anchor placements use `event_spawn=1`.

The map's spawn objects are data anchors. `GameScreen.respawnMap()` reads their properties and constructs `MonsterSpawn` runtime objects. `GameMap.preloadSpawns()` separately collects spawn-table identifiers (including `spawn_u` and `spawn_r` variants) to preload data.

### SpawnTableEntry selection: verified exact filters

The earlier summary that SpawnTables filter by level, rarity and conditions is confirmed directly in `SpawnTableEntry.matches(Rarity)`:
1. `isLevelInRange()` compares hero level inclusively against `minLevel` and `maxLevel`.
2. Entry rarity must equal the requested rarity.
3. A new `ConditionsSet` is built from `spawnData.e` and evaluated; false rejects the entry.

`SpawnTable.pickEntry(Rarity)` gathers entries passing `matches`, chooses one randomly, then falls back down rarity tiers when no entry exists: ULTRA_RARE → RARE → UNCOMMON → COMMON. `pickRandomEntry()` first calls `FDUtils.rollRarity()`. `SpawnTables.pickEntry(name)` resolves the named table and calls its `pickRandomEntry()`.

Thus conditions are evaluated at selection time, not merely parsed as display metadata.

### DynamicEvent generation and persistence lifecycle

Direct Smali trace:
- `GameData.advanceTime(float)` calls `updateDynamicEvents()`.
- `updateDynamicEvents()` initializes the event list if null, removes expired entries whose `expirationDate` has been reached, then rolls an integer 1..100.
- Generation requires player level >= 11, fewer than two active dynamic events, and roll <= 3 (3% on each invocation).
- It constructs a random `DynamicEvent`, retries duplicate events up to 100 attempts, and accepts only if the selected location is not already occupied by a live event.
- `DynamicEvent` chooses a random `WorldEvent` and one of its configured location IDs, generates a random monster name, loot seed, and dates.
- Expiration is generation time plus a random 4..8 multiplied by 1080 game-time units.
- The event list is held in the `GameData.dynamicEvents` field and exposed by `getDynamicEvents()`. The exact save serialization path for this private field has not yet been traced; no separate event text-state file was identified in the supplied archive.

WorldEvent selection filters by hero level inclusive between minlevel/maxlevel and requested rarity, with fallback ULTRA_RARE → RARE → UNCOMMON → COMMON.

### Dynamic-event map anchors

In `MonsterSpawn.spawn()`, when an event anchor has `eventSpawn > 0` and an active event exists at its `eventLocation`, the anchor's placeholder spawn ID is replaced with the event's primary spawn ID and its name with the generated event name. The created primary NPC receives `eventSpawnLocation`. If the event has secondary IDs, each is instantiated as an additional NPC, positioned with independently randomized x/y offsets from -50 to +50 map units, given the primary NPC's faction array, and assigned its own AI.

The anchor is therefore a location/slot marker. The WorldEvent record controls the actual creature IDs.

### Quest spawn markers: precise behavior

TMX data contains 80 distinct quest-location identifiers. `MonsterSpawn.spawn()` resolves an active DynamicQuest at that location:
- Item quests use the location's spawn as a Guardian, adjust level from quest difficulty, and apply the Guardian name.
- Bounty quests use `quest_spawn=1` for the primary target and `quest_spawn=2` for the secondary spawn ID from the selected QuestVariation.
- Bounty targets receive the dynamic quest level/faction and a `DQ_<id>` tag.
- `GameMap.refreshSpawns()` iterates map spawners and calls `respawnForQuest()`; `QuestBoardWindow$4` invokes `refreshSpawns()` after a quest-board change.
- `respawnForQuest()` checks for an active quest at the spawner's questLocation, marks currently spawned NPCs tied to that spawner as destroyed, then sends the spawner a `SPAWN` message. This is the dynamic-quest target refresh path, separate from the numeric TMX `respawn` property.

### Direct Champion integration boundary

`MonsterSpawn.spawn()` invokes `MobQuirks.directChampion(baseSpawnId, playerLevel)` only in the ordinary/default spawn branch, after `rollRareVariant()`. Active DynamicEvent anchors and active bounty-quest spawns take earlier branches and bypass that directChampion call. Item quests do call `rollRareVariant()`, but do not pass through the directChampion call site.

This is a verified current Hybrid execution boundary. It should not be generalized into a rule that all champion types are excluded from events/quests; MobAbilities' separate elite/quirk setup has its own runtime path and must be analyzed independently.

### TMX trigger behavior

The 99 TMX trigger objects contain 82 distinct action strings. Command counts across actions:
- `StartConversation`: 79
- `SetVariable`: 52
- `ItemActivate`: 7
- `NPCSpawn`: 4
- `SaveGame`: 2
- one each: `IncVariable`, `ItemDeactivate`, `StartItemConversation`, `ItemHide`, `ItemWalkable`, `LoseItem`.

`Trigger.tryActivate()` checks its cooldown against GameData game time, evaluates its `ConditionsSet`, executes `ActionsSet` when true, and records the activation time. `GameMap.isOnActiveTrigger(x,y)` checks overlap with the player's 32x32 probe rectangle and calls `tryActivate()`. Thus the trigger system is spatially player-activated, condition-gated, and cooldown-limited; most current map triggers start conversations or update quest variables rather than directly spawning combat.

The four explicit TMX `NPCSpawn` trigger actions are a small subset of the map's combat creation mechanisms. Other combat groups are represented by fixed spawn objects, SpawnTables, quest spawn markers, and DynamicEvent anchors.

### Scope and caveats

All findings above are from the supplied Hybrid TMX and Smali archives. No active-mod TMX/world-data comparison has been performed. The numeric `respawn` property is passed to spawned NPCs through `NPC.setRespawnTime()`; its full timing/respawn scheduler behavior remains a separate pending trace. No code changes, APK build, or runtime test performed.


### Numeric spawn respawn: timer and reward semantics verified

The TMX `respawn` integer is copied into the spawned NPC through `MonsterSpawn.spawn() -> NPC.setRespawnTime(int)`. On NPC death, `NPC.die()` sends a delayed `RESPAWN` message to its `spawnerID`, with the stored respawn value as the delay. `GameObject.sendMessage()` routes nonzero-delay messages through `MessageRouter`, which sets `deliveryTime = GameLevel.getGameTime() + delay`; `GameLevel.update()` calls `MessageRouter.deliverPending()` to deliver due messages.

On `MonsterSpawn.handleMessage("RESPAWN")`, the spawner checks:
- the party does not currently contain a follower matching the spawn ID and tag;
- the original spawn ConditionsSet still evaluates true.

If both checks pass, the spawner sets `markRespawn=true` and calls `spawn()`. The resulting NPC is marked `respawned=true`.

Respawned NPCs have reduced rewards:
- `NPC.die()` divides their calculated XP by 10;
- `NPC.rewardsLoot()` returns false for respawned NPCs.

This prevents ordinary map respawns from repeatedly producing full XP and loot. The delay uses GameLevel game-time units; do not assume real-world seconds.

The dynamic quest refresh path is separate: `respawnForQuest()` destroys the old NPC instance for the quest spawner and sends an immediate `SPAWN` message. That message also checks follower presence and spawn conditions, but does not set `markRespawn` through the timed-respawn branch.



## DynamicEvent and Nemesis persistence audit (2026-11-17)

### DynamicEvent is part of the normal game save

Verified in the supplied Hybrid Smali:
- `Serializer.saveGame()` creates `SaveGameData`, assigns the live `GameData` instance to `SaveGameData.gamedata`, then serializes the wrapper through `Helpers.Json.toJson()`.
- Hybrid `Helpers.Json.cacheFields()` walks each class's declared fields and superclass fields. It excludes only transient, static, and synthetic fields; it calls `setAccessible(true)` for non-accessible fields.
- Consequently the private `GameData.dynamicEvents` field is included in the save JSON.
- All `DynamicEvent` instance fields are non-static/non-transient and are included: `event_id`, `location_ID`, `name`, `lootseed`, `knowledge`, `generationDate`, and `expirationDate`.

This establishes source-level save/load persistence for the event list and its data. No runtime save/reload test was performed.

### DynamicEvent generation and expiry cadence

- `GameData.advanceTime()` performs its hourly check when `gameTime - last_hour_check >= 45`; the 45-unit interval is the game's hourly step.
- At that check it calls `updateDynamicEvents()`.
- Generation requires hero level >= 11, fewer than two current events, and a 1..100 roll <= 3 (3% per hourly check).
- `DynamicEvent.initDates()` stores the current game time as `generationDate` and sets `expirationDate = now + random(4,8) * 1080`. The 1080-unit cycle is the game's day length, so event lifetime is 4–8 game days.
- Expired events are removed by `updateDynamicEvents()` and `removeExpiredEvents()`; the latter is also called by the Inn UI after the two-hour wait action.
- The primary event NPC receives `eventSpawnLocation`. In `NPC.die()`, if that field is nonempty, the event at that location is removed and the player receives an additional `NPC level * 100` experience. Secondary event NPCs do not receive that primary marker in the inspected `MonsterSpawn.spawn()` branch.

### Nemesis persistent state is stored separately from the character save

- Nemesis `get/set` access `Settings.gameVariables`, not `GameData.gameVariables`.
- `Nemesis.key(name)` namespaces values as `NEM_<hash>_<name>`; the hash is derived from the player's `randomSkillSeed` and player name. This makes the keys character-specific rather than a single shared Nemesis record.
- `Nemesis.persist()` calls `Settings.save()`.
- `Settings.save()` writes `Settings.gameVariables` to `data/saves/global.sav` as Base64-encoded JSON. Settings initialization reads that same file back into `Settings.gameVariables`.
- Persisted Nemesis keys include `id`, `rank`, `adapt`, `kills`, `fled`, `escaped`, `move`, `next`, and `slain`.
- Rank is clamped to 1..5. `Nemesis.setUp()` restores champion status, applies rank-dependent learned quirks, adds rank-dependent HP scaling, and raises NPC level within the Spawn/hero-based cap.

### Pending Nemesis ambush is runtime-only

The following are static runtime fields, not fields of `GameData` or `Settings.gameVariables`: `ambushAt`, `ambushArea`, `lastArea`, `lastAmbusher`, and `lastAmbusherArea`. They are not included in either JSON save path.

- On area entry, `onAreaEntered()` first clears `ambushAt`. If a Nemesis is active, Nemesis cards are enabled, and current time has reached persisted `next`, a 1..100 roll <= 35 schedules an ambush at `now + random(4,10)` game-time units for the current map.
- `tick()` cancels the pending ambush if the player leaves that map. Once the deadline is reached and the game is not paused, it calls `ambush()`.
- A successful ambush sets persisted `next = now + 600` game-time units and saves the global variables.
- Therefore the cooldown/eligibility timestamp survives process restarts, but an already scheduled `ambushAt/ambushArea` does not. A save/reload or process restart before the scheduled time can discard that pending ambush. This is a static-code conclusion, not a runtime-tested defect.

### Per-NPC MobAbilities state is transient

- `CharacterEffects.mob` is explicitly declared `transient`.
- The custom save JSON excludes transient fields, so the `MobAbilities$Mob` runtime object is not directly serialized with an NPC's CharacterEffects.
- `MobAbilities.ensure(NPC)` creates and attaches a new Mob model when the field is null, then derives family/tier/abilities and calls `MobQuirks.setUp`, `Nemesis.setUp`, and `WorldAnswer.setUp`.
- The Mob model contains transient runtime state such as timers, cooldown arrays, pending abilities, damage-by-type counters, and read/engagement state. Those values are not directly restored from the Mob object after load.
- Some setup rolls are deterministic: `MobAbilities.stableRoll()` hashes spawn ID, current map, NPC unique ID, spawn position, and roll key. If those inputs remain identical, the corresponding roll is repeatable. This does not restore other runtime counters/timers.
- Nemesis' long-term counters/adaptation keys are stored separately in global variables and rank-based features are re-applied by `Nemesis.setUp()`.

No code changes, APK build, or runtime save/reload test performed.


## Follow-up: respawn queue, runtime reconstruction, and event loot seed (2026-11-17)

### Timed NPC respawn messages survive a normal save/load

The previous respawn analysis is now connected to the save wrapper:
- `Serializer.saveGame()` assigns `MessageRouter.getList()` to `SaveGameData.queue`.
- `SaveGameData.queue` is an `ArrayList<Message>` and is serialized with the save wrapper.
- During `Serializer.loadGame()`, after loading `GameData` and `GameLevelData`, the saved queue is restored with `MessageRouter.setList(queue)` (unless the level-data recovery flag indicates the map had to be rebuilt).
- NPC death schedules the timed `RESPAWN` message through `NPC.sendMessage()`.

Therefore a pending timed respawn is part of the normal serialized game state. Caveat: if the map data is rejected and the loader takes the recovery/rebuild branch, the saved queue is not restored in that branch; the exact recovery consequences need separate review.

### MobAbilities reconstruction is mostly repeatable, but not fully deterministic

- `NPC.update()` calls `MobAbilities.ensure(NPC)` for living NPCs before its regular AI update path.
- `CharacterEffects.mob` is transient, so after load `ensure()` creates a new `MobAbilities$Mob` runtime model.
- `MobAbilities.stableRoll()` hashes `spawn_id`, current map, NPC unique ID, spawn position, and a named roll key. `MobQuirks.setUp()`, elite affix selection, and `WorldAnswer.setUp()` use named stable rolls for their corresponding setup choices.
- `Nemesis.setUp()` reapplies the persisted Nemesis rank, learned quirks, HP scaling, and level adjustment when the runtime model is rebuilt.
- Important exception: `ensure()` initializes `skillEagerness` using a fresh `FDUtils.random(0,50)` roll, scaled to 0.80–1.30. `AISkillUsage` reads this field. Therefore a save/load can change the NPC's skill-use eagerness even when its stable affix/quirk/item setup is reproduced.
- Other runtime-only fields such as cooldowns, pending ability state, damage-by-type counters, and engagement/read state are rebuilt/reset rather than restored. Nemesis long-term adaptation is persisted separately, but the transient per-NPC damage sample used during the current encounter is not.

### DynamicEvent lootseed controls item-loot preset rolls, not every random reward

Verified call chain:
1. `DynamicEvent` constructor creates `lootseed` in range 1..999.
2. The primary event NPC receives `eventSpawnLocation`; secondary event group NPCs do not receive this marker in the inspected spawn branch.
3. On primary NPC death, `NPC.die()` calls `GameData.rollEventLoot(location)` before its loot-table loop.
4. `rollEventLoot()` finds the DynamicEvent and copies `lootseed` into `GameData.lastRoll`.
5. Each `Rules.rollItemLoot()` call advances `lastRoll` via `GameData.nextLootRoll()` and obtains a preset value through `FDUtils.getPresetRoll()`.

This makes item-table loot rolls for the primary event NPC reproducible from the event's saved seed and the order of loot-table calls. The inspected `Rules.rollGoldLoot()` path instead uses `LootItem.rollDropChance()` and `FDUtils.rollDice()`; it does not consume `GameData.lastRoll`. Do not describe the event seed as controlling all gold or all rewards.

### Primary/secondary event death ordering

- Only the primary event spawn (`eventSpawn == 1`) is assigned `NPC.eventSpawnLocation` by the inspected `MonsterSpawn` branch.
- Therefore only its death triggers both event-seeded item loot and `GameData.removeEventsAt(location)`, followed by the additional level-based XP reward.
- Secondary NPCs have no such marker. If a secondary dies first, it uses ordinary loot-roll state and does not remove the DynamicEvent. If the primary dies first, the event is removed even if secondary NPCs remain alive; those surviving secondaries no longer have an active event record to seed their later loot.
- This is a source-level behavior finding; no runtime group-order test has been performed.

### Archive identity used for this pass

- Hybrid Smali: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Hybrid TMX: `tmx_EK_Hybrid.zip`, SHA-256 `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`.
- Hybrid quests: `quests_EK_Hybrid.zip`, SHA-256 `004e911e5f6106ace0f7a20ac585f3d7f926ade86964af77ef5aa40fdbbaff66`.
- Hybrid rules: `rules_EK_Hybrid.zip`, SHA-256 `6e48b1dd46bbd214a593d8447ffe6a360c2786f282095db88952901874a79193`.
- Hybrid world: `world_EK_Hybrid.zip`, SHA-256 `902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910`.

No code changes, APK build, or runtime save/reload or group-order test performed.


## Porting complexity assessment and Nemesis encounter lifecycle (2026-11-17)

### Complexity scale

These are project-specific engineering estimates, not measured implementation time. Scale: 1 = isolated data/config change; 5 = several verified hooks plus data adaptation; 10 = broad replacement or tightly coupled subsystem with high regression risk. They reflect the active project constraints, especially preserving existing enemy potion behavior and avoiding rewrites of current AI.

| Feature | Estimate | Main dependencies / reason |
|---|---:|---|
| WorldEvents data/content | 3/10 | Active project already has WorldEvents runtime classes with matching method shapes; remaining work is data comparison and compatibility checks. |
| WorldEvents runtime changes | 4/10 | Existing runtime likely reusable, but event spawn and map-location semantics need exact target verification. |
| TMX scripted encounters | 6/10 | Requires map object parsing, ConditionsSet/ActionsSet, NPC spawn and quest-state semantics; data and Smali must agree. |
| SpawnTables | 6/10 | Weighted/rarity selection, level filters, conditions, secondary/tertiary groups and spawn behavior; active equivalents not yet method-diffed. |
| Champion direct variants | 6/10 | Direct champion table and MonsterSpawn integration are fairly bounded, but spawn branch exclusions and ID/data dependencies matter. |
| Elite affixes / MobAbilities foundation | 8/10 | Large central runtime model; touches offense, defense, onHit, combatTick, death, movement, loot, announcement and setup. |
| Mob Quirks | 9/10 | 39 named quirks route through many lifecycle callbacks and share MobAbilities runtime state, Spawn data, localization, effects and AI. |
| Nemesis | 9/10 | Depends on champion registry, MobQuirks, MobAbilities, MobTactics, Player lifecycle, global Settings persistence, MobIntro, DungeonTrials and trophy/localization data. |
| Enemy Cards / MobIntro | 8/10 | Requires discovery state, queueing, UI lifecycle, sprite/animation extraction, localization, settings and Nemesis integration. |
| CompanionBrain | 9/10 | Changes decision-making across dodge/targeting/combat/skills/engage/idle; high regression risk against the active companion AI. |
| DungeonTrials | 8/10 | State machine, map/hostile enumeration, Nemesis persistence, UI/pause/boons and CharacterSheet effects. |
| Full Hybrid enemy AI replacement | 10/10 | Broadly incompatible strategy; would collide with active AIWrapper consumable inventory, thresholds, cooldown, logging and PatrollerAI hook. Not recommended. |

Recommended implementation order if the user later selects these features:
1. Verify active target source and data version.
2. Port only bounded Champion direct-variant selection or selected WorldEvents data, where useful.
3. Add selected MobAbilities effects only after mapping active damage/AI hooks.
4. Add individual Quirks behind verified callback hooks, not as a wholesale class replacement.
5. Treat Nemesis and MobIntro as separate later milestones after their prerequisites are stable.
6. Do not replace active AI or remove its consumable system.

Armor sets remain explicitly deferred until ItemManager and equipment-upgrade work are complete.

### Nemesis adaptation: exact encounter cycle

- MobAbilities.defense() calls Nemesis.defense(mob, damage) and adds its returned modifier to the damage multiplier. When the Mob is marked as Nemesis and the incoming DamageType ordinal matches the stored adaptation, the method returns -0.4f; the later damage multiplier is therefore reduced by 40% for that damage type.
- recordHit() counts positive HP damage by DamageType only when the target is a champion and the source is the Player or a companion NPC. Other NPC attackers do not contribute. Damage is accumulated in the transient per-NPC dmgByType[].
- remember(npc,mob,killed) scans dmgByType[] and stores the index of the largest accumulated damage bucket as adapt = ordinal + 1. The public adaptation() accessor subtracts one, allowing -1 to mean no adaptation.
- The same method updates either kills or fled, depending on its boolean argument; on an existing Nemesis encounter it increments rank up to 5. First selection sets rank 1 and resets the encounter counters.
- Because dmgByType[] belongs to transient Mob runtime state, the current encounter's damage sample is lost on save/load even though the already selected Nemesis adaptation is persisted globally.

### How an ordinary champion becomes Nemesis

- Nemesis.order() sorts the keys of MobQuirks.CHAMPIONS; the persisted integer id selects one entry in that sorted list.
- If there is no current Nemesis, remember() can select the encountered champion as the new Nemesis and initialize rank 1.
- On hero death, onHeroDeath(player,killerActorId) first checks whether the recorded killer is a champion. If not, it searches for the most recently engaged living champion within 10 game-time units and Manhattan distance <= 900 from the player; that champion is recorded as having escaped the encounter.
- On area exit, onHeroLeavesArea() searches within 8 game-time units and Manhattan distance <= 700. It only records the champion as escaped if its HP fraction is at least 25% and greater than the hero's remaining HP fraction.
- The Desert quirk uses MobQuirks.desert(), which marks the NPC deserted, handles stolen gold, calls Nemesis.escaped(), dismisses its minions and vanishes it. Nemesis.escaped() increments the separate escaped counter and sets the next eligibility timestamp to now + 300 game-time units.
- The counters kills, fled, and escaped are distinct. kills/fled contribute to the Nemesis kill reward; escaped is tracked separately for the Nemesis record/UI.
- On Nemesis death, onDeath() clears active id/rank/adaptation/kills/fled/escaped/move state, increments slain, then grants gold rank * 400 + (kills + fled) * 150 and item ID 0x2288 if that item exists. The long-term slain count survives.
- Rank setup marks the NPC as champion, applies the champion's two base quirks, applies rank-learned quirks from NEMESIS_LEARNS, adds 15 percentage points of HP per rank to the Mob model, and raises the NPC level within the Spawn max-level and hero-level caps.

### Porting implication

Nemesis is not an independent boss-spawn feature. It is a persistent campaign-state machine layered on top of ordinary champion identity and the full Mob runtime. A partial port that only adds the Nemesis spawn/ambush would omit its adaptation, encounter attribution, rank progression, learned quirks, death rewards, and UI state. A faithful port should be treated as a late-stage feature, after champion and Mob lifecycle hooks are stable.

No active Smali changes, APK build, or runtime test performed.


### Nemesis escape and death call-order audit

- The Desert quirk is checked in MobQuirks.fightTick() only when the NPC has the Desert quirk, has not already deserted, has HP > 0 and HP below 25% of max HP. It then calls Nemesis.mayDesert(); if allowed, MobQuirks.desert() executes and the fight tick returns immediately.
- For an ordinary champion when no Nemesis is active, mayDesert() permits the escape. If a Nemesis is active, only that exact Nemesis spawn ID may desert, and only while rank < 5. Other champions cannot replace/escape as the active Nemesis through this branch.
- MobQuirks.desert() marks the Mob deserted, returns any stolen gold as ground loot, calls Nemesis.escaped(), dismisses minions, calls NPC.vanish(), and sets NPC.destroy=true. This is a vanish/despawn path, not the normal NPC death path.
- MobTactics.onDeath() calls Nemesis.onDeath() first, then MobQuirks.avenge(), TraitGrowth.onDeath(), WorldAnswer.onDeath() (guarded by deathHandled), and MobQuirks.onDeath(). This is the normal death callback ordering.
- No double rank increment was found for one Desert escape: desert() calls escaped() and then vanishes the NPC; it does not route through MobTactics.onDeath(). This is a source-level call-graph conclusion, not runtime-tested.
- Escape semantics differ: remember(..., false) records fled, selects the encounter's dominant damage type for adaptation, increments rank (if already active), and updates next; escaped() increments the separate escaped counter, increments rank for an existing Nemesis, updates next, and does not save a new damage-type adaptation.

### MobAbilities integration footprint

A scan of Hybrid Smali call sites found:
- 42 external references to MobAbilities.mob() across at least 12 classes.
- 11 call sites to MobAbilities.ensure() across NPC, DungeonTrials, MobIntro, MobTactics, Nemesis and MobAbilities itself.
- MobAbilities is referenced by NPC lifecycle, PatrollerAI, Character/CharacterSheet calculations, Player tick, ItemPowers, Fame, DungeonTrials, MobIntro, MobQuirks, MobTactics, Nemesis, TraitGrowth, WorldAnswer and companion logic.
- The central defense path combines SetEffects dodge state, family/affix defenses, WorldAnswer, MobQuirks read/defense, Nemesis adaptation, damage recording, MobTactics adaptation and shield handling. It is not safe to transplant as one method without mapping each dependency and callback order.
- MobAbilities.combatTick() itself invokes MobQuirks.tick(), MobQuirks.fightTick(), phase handling, pending-ability execution and ability selection. Its runtime state is coupled to PatrollerAI's combat loop.

This call-site footprint supports the 8/10 MobAbilities and 9/10 MobQuirks/Nemesis complexity estimates.

No code changes, APK build, or runtime test performed.


## WorldAnswer: adaptive enemy scaling and carried item subsystem (2026-11-17)

### What WorldAnswer does

WorldAnswer is a distinct enemy-scaling/equipment interaction layer, not just another Champion affix:
- It reads the hero's current worn ItemPowers and derives a cached power bonus (capped at +4).
- The derived power is hero level plus that gear-based bonus.
- Spawn level selection can be adjusted against this power; depending on difficulty mode, a soft cap can raise suitable NPCs above their Spawn base level.
- Hostile NPCs receive additional HP and damage based on the gap between hero power and NPC level, with mode-dependent scaling.
- It adjusts elite chance by difficulty mode and derived player power.
- It has tenacity/steadfast handling against control effects, including tracking crowd-control windows.
- Selected enemy families can become carriers of powered items. The carried item is selected from ItemPowers' catalog based on NPC family, tier/champion/Nemesis status, NPC level/value range, and item suitability.
- Carrier item powers are converted into a Mob boon model. Boons can add elemental damage, fury, guard, hardy, leech, or slow-like effects; item-power rules can produce additional combat procs.
- The carrier announces the item/boon, and on death drops the carried item if NPC.rewardsLoot() allows loot.

### Important dependencies

- WorldAnswer is approximately 89.5 KB of Smali.
- ItemPowers is approximately 602.4 KB of Smali and contains a large rule engine, rule application/effect text, item state, triggers, cooldowns, and worn-item queries.
- WorldAnswer.setUp() calls ItemPowers.OFF, ItemPowers catalog/pool functions and ItemPowers.Power data. It selects a carrier item using MobAbilities.stableRoll() and derives its boon from the selected Power.rules.
- WorldAnswer.powerBonus() calls ItemPowers.worn(hero), ItemPowers.awake(), and ItemPowers.factor(). Therefore player equipment progression directly changes the derived enemy power.
- WorldAnswer.onHit() can apply the carrier's boon as additional damage using NPC HIT messages; WorldAnswer.onDeath() drops the carrier item.
- This is not an armor-set dependency: it is specifically coupled to ItemPowers. Do not conflate ItemSets with ItemPowers or assume they share the same data model.

### Porting complexity update

WorldAnswer: 9/10 if ported faithfully, because it depends on the ItemPowers catalog/runtime, player equipment state, MobAbilities state, NPC spawn/level calculation, damage callbacks, HIT message routing, loot, localization and difficulty modes. A limited subfeature such as enemy level scaling may be separable, but that would be a new scoped design requiring exact active hook mapping rather than a wholesale WorldAnswer port.

The ItemPowers dependency is especially relevant to the project's planned equipment-upgrade work. Keep implementation deferred until the active ItemManager/equipment upgrade architecture is finalized. Continue research only; do not port ItemPowers or WorldAnswer now.

No code changes, APK build, or runtime test performed.


## WorldAnswer cache and MobIntro discovery persistence (2026-11-17)

### WorldAnswer player-power cache

- WorldAnswer.powerBonus() caches its computed bonus using hero level and game-time timestamp.
- If hero level is unchanged and fewer than 2 game-time units have elapsed since powerAt, it returns the cached value without re-reading worn ItemPowers.
- The cache key does not include an equipment fingerprint. Therefore a gear change can leave the derived power bonus stale until the 2-unit cache window expires.
- WorldAnswer.refresh() exists and resets powerLevel to -1, but a search of the supplied Hybrid Smali found no direct call sites. Do not assume equipment changes explicitly invalidate this cache unless another reflective/external caller is established.
- The power cache is runtime static state, not a durable save field.

### MobIntro discovery state and notification queues

- Discovery flags are stored in GameData.gameVariables as GL_mobintro_<key>, so they are part of the character's normal GameData save.
- Keys are tracked separately for each champion spawn ID, each elite affix ID, each named quirk, and the generic carrier category.
- MobIntro.newKeys() compares the current hostile Mob model against those flags and returns only unseen entries.
- MobIntro.consider() shows a card immediately if the UI is available; otherwise it queues the NPC unique ID. MobIntro.pump() prioritizes a pending Nemesis card before ordinary queued NPC cards.
- The ordinary queue (NPC unique IDs), pendingNemesis NPC reference, active state and focusId are static runtime fields and are not persisted in GameData or Settings.
- Both MobIntro.show() and showNemesis() mark discovery keys as seen before constructing/showing the dialog. Thus a process interruption or UI construction failure after marking but before a visible card could leave the discovery recorded without the player having actually viewed it. This is a static-code risk, not runtime-tested.
- Closing with the disable/never-show flag writes GL_mobintro_off and clears the ordinary queue. The global setting GL_mod_mobcards_off is separate from per-character discovery flags.
- MobIntro.reset() clears runtime queues/state but does not clear saved discovery flags.

### MobIntro and WorldAnswer integration

- MobIntro.entries() includes champion identity, affix, quirk descriptions, and the carried Item/boon description from WorldAnswer when the Mob has a carried item.
- Nemesis cards use a separate kind and Nemesis.story() list; the dialog reads Nemesis rank, adaptation, kills/fled/escaped counters and other story fields.
- Enemy Cards therefore depend on both MobQuirks and WorldAnswer data in addition to MobIntro UI/localization. Porting the card UI without those data sources would produce incomplete cards.

No code changes, APK build, or runtime test performed.


## Hybrid UI visual-system research (2026-11-17)

The owner explicitly wants the visual style of Hybrid's newer windows considered for the active mod. This is a research/design direction only; no UI resources or code have been copied into the active project.

### UI archive evidence

- Source: `ui_EK_Hybrid.zip`
- Size: 13,302,646 bytes
- ZIP entries: 172; files: 166
- SHA-256: `a23dbced460a2a06246cf894e938712f98d9b0a59df19b8400300dba45648ff6`
- The archive contains the UI skin, fonts, book/grimoire artwork, skill-tree artwork, localized strings, intro art, and general interface images.
- This archive is not the whole visual dependency set. Some windows resolve character/enemy images and icons through GameAssets/graphics atlases; particles are in the separate particle archive.

### 1. General Scene2D skin

Files:
- `ui/uiskin.json`, `ui/uiskin_ru.json`
- `ui/uiskin_desktop.json`, `ui/uiskin_ru_desktop.json`
- `ui/uiskin.atlas`, `ui/uiskin.png`

Confirmed:
- Four skin configurations share the same small atlas layout; font choices differ between language and desktop variants.
- The skin defines standard LibGDX Scene2D styles for windows, dialogs, text buttons, scroll panes, select boxes, split panes, progress bars, sliders, labels, text fields, checkboxes, lists, touchpads and trees.
- Named label styles include menuLabelStyle, menuLabelSmallStyle, menuLabelStrongStyle, menuLabelStrongMidLargeStyle, menuLabelStrongLargeStyle, menuLabelStrongVeryLargeStyle, menuLabelSubStrongStyle, menuLabelBlueStrongStyle and menuLabelGreenStrongStyle.
- The palette includes white/black, green, red, orange, brown, blue and lightbrown. The main menu button styles use brown/orange pressed/up drawables.
- The atlas is a compact reusable skin, not the source of all the ornate newer-window visuals. The richer visual identity is supplied by dedicated textures, atlases and custom drawing in window classes.

### 2. Grimoire / book visual language

Exact resource references in `GrimoireArtV5.smali`:
- `data/ui/paperbg.png` (768×512)
- `data/ui/book/book_atlas.png` (1024×512)
- `data/ui/fonts/book_body32.fnt`
- `data/ui/fonts/book_bold32.fnt`
- `data/ui/fonts/book_italic30.fnt`
- `data/ui/fonts/book_title60.fnt`
- `data/ui/fonts/ruslan_display64.fnt`

The UI archive contains the paper background, book atlas and four book font families. It does **not** contain `ruslan_display64.fnt` in the supplied snapshot, although the Smali references it. This is an unresolved resource dependency; it may be supplied outside the uploaded UI archive and must be located before any exact resource port.

Related window classes include `GrimoireV5`, `GrimoireHeroV5`, `GrimoireGearV5`, `GrimoireSkillsV5`, `GrimoireMasteryV5`, `GrimoireChronicleV5`, `GrimoireTraitV5`, `GrimoirePageV5`, `GrimoireArtV5` and `PageCurlV5`. The visual system combines parchment, book-specific typography, atlas decorations and page-turn rendering. It is not just a generic Scene2D Window skin.

The active mod already has a divergent Hero Grimoire descendant. Do not replace it with Hybrid's Grimoire wholesale; reuse only verified visual elements/helpers where compatible.

### 3. Skill-tree visual assets

Files:
- `ui/skill_tree/tree_background.png` (1536×1024)
- `ui/skill_tree/unlock_atlas.png` (1254×1254)

`SkillTreeArtV5.smali` explicitly loads both textures, sets linear filtering, slices the unlock atlas into frames, and builds panel drawables. This is a separate bespoke visual layer, not a property of the generic skin.

The owner has explicitly said Skill System V5 is a design reference for Perks only; active Skills/Schools must not be replaced or redesigned. The dark framed tree background and unlock effects may be studied as visual inspiration, subject to a separate asset/license/compatibility check.

### 4. New information windows: Enemy Cards and Dungeon Trials

- `MobIntroDialog.smali`: 122,473 bytes.
- `CardFx.smali`: 29,121 bytes, with nested `Backdrop`, `AuraImage` and `Swarm` helpers.
- `DungeonDialog.smali`: 52,522 bytes.

The enemy card is not a simple static panel. It resolves the NPC's spawn ID to Rules.Spawn.spriteName, obtains the animation set from GameAssets, takes an idle frame as a TextureRegion, and uses a cache of trimmed regions. CardFx supplies layered/procedural backdrop, aura and swarm effects. Thus the portrait dependency is routed through the graphics/animation system rather than being a standalone portrait PNG in the UI archive.

The dialog reads localized keys such as MOB_INTRO_NEMESIS, MOB_INTRO_CHAMPION, MOB_INTRO_ELITE, MOB_INTRO_QUIRK, MOB_INTRO_LEVEL, MOB_INTRO_STRENGTH, MOB_INTRO_WEAKNESS, MOB_INTRO_HINT, MOB_INTRO_FIGHT, MOB_INTRO_NEVER and MOB_STATS_*.
DungeonDialog reads DUNGEON_* and MOB_INTRO_* keys. The supplied `ui/strings/strings.txt` includes Russian translations for these groups, including Nemesis history/adaptation/reward and Dungeon Trial text.

This means the complete visual port of either feature must account for:
1. window/dialog Smali and its Scene2D or custom drawing code;
2. skin/font resources;
3. localization keys;
4. graphics/animation atlas dependencies;
5. CardFx and particle dependencies where used;
6. runtime data providers (MobIntro, Nemesis, WorldAnswer or DungeonTrials).

### 5. Other newer window classes found

The Hybrid Smali archive includes dedicated windows/panels beyond the Grimoire and enemy/dungeon cards, including:
- `FactionWindow`
- `SetsWindow`
- `StatsWindow`
- `TraitsPanel`
- `TraitPointsWindow`
- `DamageResistancePanel`
- `ItemDetailsPanel`
- `ItemHeaderPanel`
- `SkillDetailsPanel`
- `QuestJournalWindow`
- `QuickSlotWindow`

Their presence is confirmed, but each class still needs an individual visual/call-flow audit before classifying its layout as new, inherited or safe to adapt. Class names alone do not prove that every window is visually novel.

### 6. Preliminary adaptation strategy (not implementation authorization)

Treat the visual style as a reusable design layer separate from gameplay systems:
- identify a small shared set of panel, title, section, button, tab, scroll and typography primitives;
- distinguish reusable assets from window-specific artwork;
- keep Android/mobile sizing and text density separate from desktop skin variants;
- add the theme to newly created mod windows first, rather than restyling original game windows globally;
- preserve the active Grimoire's custom behavior and use narrow visual adaptations only after the current target resources are inspected.

Preliminary scope distinction:
- Reusing isolated textures/fonts/style definitions is likely much smaller than porting a complete Hybrid window.
- Porting a complete information window still requires its data providers, event flow, localization, graphics and lifecycle. Enemy Cards and Dungeon Trials are therefore not "UI-only" ports.
- No active UI/resource archive was revalidated in this pass, so compatibility with the current mod's exact assets and font loading remains unproven.

### Evidence status

- CONFIRMED: UI archive inventory/checksum; skin definitions and font variants; exact GrimoireArtV5 and SkillTreeArtV5 resource references; MobIntroDialog/CardFx/DungeonDialog class sizes and observed resource/data call paths; localized key groups in strings.txt.
- INTERPRETATION: Hybrid's newer-window appearance is produced by a combination of a shared Scene2D skin, specialized textures/atlases/fonts, and per-window custom rendering. Copying only uiskin files would not reproduce the complete style.
- UNRESOLVED: source and compatibility of ruslan_display64.fnt; exact UI resource overlap with the current active mod; full asset/call-flow audit for each listed window; runtime visual behavior across Android screen sizes.


## UI follow-up: reusable information-window patterns (2026-11-17)

Owner preference clarification:
- The overall appearance of the active mod's Grimoire is considered satisfactory.
- Do not redesign or replace the Grimoire's overall visual style.
- The Grimoire Properties tab is the only currently identified area for a later targeted correction. Its exact defects and desired behavior have not yet been specified; do not infer or implement a redesign from this note.
- Hybrid UI research should focus on visual patterns that can be reused by future/new windows, not global restyling of existing windows.

### Shared construction pattern

The inspected windows are built primarily with LibGDX Scene2D tables and standard widgets, but compose them individually:
- `FactionWindow`: Window, nested Tables, ScrollPane, Labels, TextButtons, Images; reads WorldFaction/WorldFactions data.
- `SetsWindow`: Window, ScrollPane, nested Tables and item-set cards; reads CharacterInventory, ItemSets and item ownership state.
- `TraitsPanel`: compact embedded Table with many Labels and one TextButton; updates from CharacterSheet.
- `TraitPointsWindow`: Window, Labels, Images, TextButtons and five TraitDescriptionPanel instances; owns stage/window visibility and refresh flow.
- `ItemDetailsPanel`: dense embedded Table with many Labels and Images; computes item damage/armor/trait/resistance/requirement details from Item, CharacterSheet, CharacterResistances and PlayerRequirements.
- `ItemHeaderPanel`: compact Table with item icon/slot and Labels; delegates detailed content to ItemDetailsPanel.
- `DamageResistancePanel`: compact Table with damage-type icons and labels; reads CharacterSheet/CharacterEffects/CharacterInventory and DamageData.
- `StatsWindow`: Window with a large nested Table and ScrollPane; aggregates CharacterSheet, GameStats, Quests, Fame and other progression data.

This supports a practical design-system approach: reusable visual primitives can be small, while each window remains responsible for its own data and layout.

### Skin and typography details

The standard and Russian skin files are not merely aliases:
- `uiskin.json` maps menu styles to Immortal fonts (for example immortal24, immortal26bold, immortal29bold, immortal30bold, immortal36bold, immortal40 and immortal45).
- `uiskin_ru.json` maps corresponding menu roles to Tahoma fonts (for example tahoma20white, tahoma24bold, tahoma26bold, tahoma27bold, tahoma32bold and tahoma32).
- Both define the same named label hierarchy: menuLabelStyle, menuLabelSmallStyle, menuLabelStrongStyle, menuLabelStrongMidLargeStyle, menuLabelStrongLargeStyle, menuLabelStrongVeryLargeStyle, menuLabelSubStrongStyle, menuLabelBlueStrongStyle and menuLabelGreenStrongStyle.
- Button roles use brown/orange up/down drawables; label roles use brown/light-brown, with blue/green reserved for selected semantic emphasis.
- Generic WindowStyle uses the default-window drawable; the generic skin is a toolkit baseline, not the complete custom window appearance.

### Item and character information layout

ItemDetailsPanel is the most resource/data-dense of the inspected information panels. It composes many Image/Label cells and reads item and character state to calculate displayed bonuses and requirements. ItemHeaderPanel is intentionally smaller and delegates the details body to ItemDetailsPanel. DamageResistancePanel is another focused subpanel and can be embedded in larger windows.

This is a useful architectural precedent for future mod UI: separate the header, detail body, and resistance/stat subpanels rather than building every item/character screen as one monolithic window. However, exact reuse still requires active-project signature and asset checks.

### Faction / sets / stats screens

FactionWindow and StatsWindow are scrollable information windows. SetsWindow is a data-driven collection of set cards, but its runtime depends on the Hybrid ItemSets rules system, which remains deferred until ItemManager and equipment-upgrade work are complete. Its visual layout may be studied independently; its gameplay data model must not be copied prematurely.

TraitsPanel and TraitPointsWindow are tightly linked to Hybrid's trait point allocation flow. The owner has not authorized replacing the active mod's Skills/Schools system; inspect these only as UI composition references, not as a progression-system port.

### Current conclusion

A future mod UI kit can likely be built around:
1. title/header row;
2. section heading and semantic label styles;
3. item/character detail row;
4. icon + value pair;
5. scrollable content container;
6. primary/secondary action buttons;
7. localized font-role mapping.

Prefer implementing this kit for new windows first. Do not restyle the accepted Grimoire globally. Treat the Properties tab as a separate, narrowly scoped future task after its current active implementation and exact desired corrections are reviewed.

No active Smali/UI resources were changed, and no compatibility claim is made for the current active archive in this pass.


## UI research continuation: Quest Journal, Quick Slots and Stats (2026-11-17)

Source: supplied Hybrid Smali archive `smali_EK_Hybrid.zip` (SHA-256 recorded in Archive intake ledger). Read-only analysis; no active project files changed.

### QuestJournalWindow

Class: `net/fdgames/UI/Windows/QuestJournalWindow.smali` (86,657 bytes).

Confirmed construction:
- LibGDX `Window` with a `Table` inside a `ScrollPane`.
- Four CheckBox controls, TextButton, Images and Labels.
- Uses `windowbg`, `menuButton`, `menuLabelStrongLargeStyle`, and `menuLabelStrongStyle`.
- Static instance lifecycle through `getInstance()` / `resetInstance()`.
- Static `fontScale` and `uiScale`; content width is tracked as a field.

Confirmed content/data path in `show()`:
- Uses `Quests`, `DynamicQuest`, `Rumors`, `Rumor`, `DynamicEvent`, `GameData`, `GameVariables`, and `GameWorld`.
- UI filters include IN_PROGRESS, COMPLETED, RUMORS and SHOW_TOWN_HALL.
- Displays rumor expiry through RUMOR_TIME / TAVERN_RUMOR / NO_RUMORS and quest timing through QUEST_TIME.
- Scrollable content is rebuilt with `clearChildren()` and then populated from current game state.

Localization evidence:
- `ui/strings/strings.txt` contains Russian entries for IN_PROGRESS, COMPLETED, RUMORS, SHOW_TOWN_HALL, RUMOR_TIME, TAVERN_RUMOR, NO_RUMORS and QUEST_TIME.
- This means the window's language support is data-driven through GameString keys rather than hard-coded Russian text.

Interpretation:
- The window is a view over several world/quest data sources, not a standalone UI component. Reusing its layout does not imply its quest/event data model can be reused unchanged.

### QuickSlotWindow

Class: `net/fdgames/UI/Windows/QuickSlotWindow.smali` (33,324 bytes).

Confirmed construction:
- Modal, non-movable Window using `windowbg`.
- Five `ItemSlotImage` cells.
- EXIT and CLEAR buttons plus a localized instruction label.
- Uses `ControllerTextButton` for controller-compatible actions.
- Has explicit selection/reset/refresh/assign methods.

Confirmed assignment flow:
- `show(InventoryWindow)` receives the existing InventoryWindow.
- `selectSlot(int)` enters selection mode and reads the current quick-slot item/origin from Player.
- `assignSelectedSlot(int,int)` delegates assignment to `Player.setQuickSlot()`.
- `refreshSlots()` reads Player quick-slot item IDs and refreshes ItemSlotImage contents.
- Localization keys CHOOSE_SLOT_BUTTON and CHOOSE_SLOT_SLOT are present in `ui/strings/texts.txt`, including Russian translations.

Interpretation:
- The QuickSlotWindow does not create a parallel inventory model. It uses InventoryWindow as the selection surface and Player as the authoritative quick-slot state owner.
- This is a useful UI/architecture precedent for ItemManager integrations: UI should request an operation from the owner subsystem and refresh from its state, rather than owning a duplicate item binding model.
- Do not assume Hybrid's five-slot behavior or Player APIs match the active mod's custom quickbar; compare against a fresh active source before any adaptation.

### StatsWindow

Class: `net/fdgames/UI/Windows/StatsWindow.smali` (92,469 bytes).

Confirmed construction:
- Window + scrollable Table; dynamic rows are created at show time.
- Uses helper overloads `createRow(String,String)` and `createRow(String,String,boolean)`.
- Uses menuLabelStrongStyle, menuLabelSubStrongStyle and menuLabelStrongLargeStyle.
- Includes a DamageResistancePanel as a subcomponent.
- Static `fontScale` and `scaleY` are used for layout/text scaling.

Confirmed data sources used in `show(CharacterSheet)`:
- CharacterSheet, CharacterInventory, SheetEffect, Character, GameData, GameStats, Quests and Fame.
- Also reads weapon summaries, defense/block data, perception, device/trap/search/gossip values, XP bonus, play time, quest completion, secrets, enemy kills and score components.
- Rebuilds the table via `clearChildren()` and populates current values.

Localization:
- `ui/strings/strings.txt` contains Russian entries for STATS_TITLE, TIME_PLAYED, QUESTS_COMPLETED, STATS_ENEMIES and SCORE_XP, among the other stat keys.

Interpretation:
- StatsWindow is a broad aggregation view. Its layout primitives are reusable, but the data aggregation belongs to several gameplay systems and should not be copied as a monolithic feature.

### UI architecture conclusions from this pass

The three windows illustrate three distinct patterns:
1. Quest Journal: a filterable, scrollable view over several world-data providers.
2. Quick Slots: a modal command surface that delegates state changes to Player and uses InventoryWindow for selection.
3. Stats: a scrollable aggregation view with reusable row and subpanel components.

For future mod UI, prefer the QuickSlotWindow's ownership boundary: UI captures user intent, calls the subsystem that owns the state, then refreshes from authoritative data. For ItemManager specifically, do not bind a quickbar cell directly to an item object unless the active design explicitly defines that identity/slot relationship.

No active source comparison, code edits, build, or runtime test was performed in this pass.


## UI research continuation: lifecycle, scaling, input routing and window effects (2026-11-17)

Read-only trace in the supplied Hybrid Smali archive. This section describes Hybrid's observed implementation; it is not a compatibility claim for the active mod.

### GameHud stage and input lifecycle

- `GameHud` is a singleton with a `Stage` created in its private constructor.
- During GameScreen initialization, an `InputMultiplexer` is assembled. On desktop, a GestureDetector for the log gesture is added first; then the GameHud Stage; then GameScreen itself. The multiplexer is installed through `Gdx.input.setInputProcessor()`.
- This ordering means Scene2D stage input gets a chance before GameScreen's own InputProcessor. Desktop gesture processing is inserted ahead of both.
- GameHud.draw() calls `WindowFx.tick(stage)` and then `stage.draw()`.
- GameScreen.render() calls `GameHud.handleControllerInput()` as part of its update path.
- GameScreen.resize(int,int) is empty in the inspected Hybrid class. Do not assume a conventional resize callback rebuilds the UI; the inspected layout instead has explicit refresh/scaling paths.

### HUD scaling and safe-area handling

- GameHud static initialization calculates `uiScale = min(screenHeight / 720, screenWidth / 1280)`.
- `applyScale(float)` stores cameraScale, reads current screen width/height, sizes and positions HUD actors, and accounts for safe-area offsets.
- `refreshLayout()` reads controller presence, Settings.showControls, controls size, low-controls offset and side-controls offset; it updates visibility and reapplies scale/layout. It also refreshes the player portrait button style.
- `handleControllerInput()` changes quick-slot selection visibility/highlight based on controller mode and whether the HUD is in gameplay mode.
- GameHud.reset() resets UiTimer, returns to mode 0, refreshes the area label and hides/refreshes quick-slot UI.
- Calls to `refreshLayout()` exist in GameScreen, GameHud, DonationCloseListener, LicenseCloseListener and InventoryWindow. This indicates layout refresh is an explicit lifecycle operation, not just a one-time constructor step.

### WindowFx: shared entrance and button feedback

Class: `net/fdgames/UI/WindowFx.smali`.

Confirmed behavior:
- GameHud.draw() ticks WindowFx once per frame before Stage.draw().
- WindowFx scans top-level Stage actors for Window instances. When a previously invisible Window becomes visible, it starts a WindowFx animation unless that window is one of the explicitly excluded dialog types.
- `start(Window)` collects up to eight visible child actors from nested Groups into an animation row list, creates a WindowFx.Anim record and starts its step sequence.
- Animation time is measured with `System.nanoTime()`, not game time.
- WindowFx also tracks button press feedback through a separate PRESSES list and stepPresses().
- Explicit exclusions from the shared Window entrance effect are MobIntroDialog, DungeonDialog and TraitDialog; these own their presentation/animation behavior.
- Runtime exceptions in WindowFx.tick() are caught; the class prints a diagnostic and forces pending animations to their terminal step before clearing the running list.

Interpretation:
- Hybrid has a shared lightweight window entrance/button feedback layer plus bespoke animation for selected dialogs.
- This separation is a useful pattern for a future mod UI kit: ordinary windows can share one effect, while feature cards/dialogs can own richer presentation.
- No measured frame cost or runtime stability conclusion is available from static Smali alone.

### Implications for future active-mod UI

1. Keep the existing Grimoire appearance. Its Properties tab remains a separate targeted task.
2. New windows should be designed around the active project's actual Stage/InputMultiplexer lifecycle, not copied blindly from Hybrid.
3. Use a single documented scaling policy and explicitly handle safe areas, orientation and controller mode where supported.
4. Keep UI state changes delegated to the gameplay subsystem; refresh widgets from authoritative state.
5. If adding shared window effects, make the effect opt-in or limited to new windows initially. Avoid global hooks that change original dialogs.
6. Verify the active project's resize, stage, input and settings paths against the latest Smali snapshot before any implementation.

No active files were changed. No APK build or runtime test was performed.


## UI component research: ControllerImageButton, ItemSlotImage, Puppet and asset ownership (2026-11-17)

Read-only source trace in supplied Hybrid Smali archive. No active project files were changed.

### ControllerImageButton

Class: `net/fdgames/UI/ControllerImageButton.smali` (16,660 bytes), extends Scene2D `ImageButton`.

Confirmed behavior:
- `addHoverListener()` attaches a dedicated listener that updates the hovered state.
- `draw()` temporarily applies a disabled-state gray tint, calls the base ImageButton draw, restores the actor color, and can draw a keyboard interaction hint when desktop hover is active and HUD mode is gameplay.
- Keyboard hint text is built from `Settings.keyboardConfig.interact`, rather than a hard-coded key.
- `updateBlink()` drives a multi-step color transition using GameLevel game time; blink duration is 30 game-time units by default.
- It updates the embedded Image color after each blink step.

Interpretation:
- This component combines visual feedback and platform-specific input hints, but it is not a full input abstraction. It still relies on desktop flags, HUD mode and the existing keyboard configuration.
- The game-time blink clock differs from WindowFx's System.nanoTime() animation clock. Preserve the distinction if reproducing timing behavior.

### ItemSlotImage

Class: `net/fdgames/UI/Windows/ItemSlotImage.smali` (37,675 bytes), extends Scene2D `Image`.

Confirmed rendering:
- Draws a NinePatch slot background.
- Applies selected/highlight tint and can reduce opacity when the item is unusable.
- Draws the item icon through a TextureRegionDrawable.
- Draws item quantity/price/controller hints and selection-related visual overlays in the custom draw method.
- Slot scale is adjusted for desktop.
- `setItem(itemId)` resolves the item in Rules.items, obtains the icon key, calls `Assets.getIcon()`, wraps the returned TextureRegion in a TextureRegionDrawable, and calculates usability from the Player CharacterSheet.
- The component stores itemId and quickSlotIndex as UI-facing fields, plus selected/usable flags and display quantity/price.

Architecture implication:
- ItemSlotImage is a renderer/view for an item ID and its current display state. The authoritative inventory/quick-slot owner remains elsewhere.
- For active ItemManager integration, keep instance identity and ownership in ItemManager/slot state; let the view display a resolved icon/count/status. Do not let the drawable or Image actor become the identity source.
- Hybrid's exact itemId-based binding is not automatically suitable for the active mod's non-stackable InstanceId model.

### Puppet

Class: `net/fdgames/UI/Puppet.smali` (40,036 bytes).

Confirmed behavior:
- Builds a compact animation map by ActorState and Facing from an AnimationSet.
- Reads a sprite sheet from `data/sprites/<spriteName>.png`.
- Uses Pixmap scanning to determine opaque bounds of source TextureRegions, then crops regions to the relevant bounding boxes.
- Can mirror TextureRegions for missing facing variants.
- Builds an animation sequence from its internal SCRIPT table and interpolates the vertical offset; `update(delta)` advances the current frame.
- The static CACHE is keyed by spriteName. Before reuse, `sameTexture()` compares the texture backing the IDLE/LD animation frame against the cached frame texture. If the texture object differs, the sprite regions are rebuilt.
- Pixmap is disposed on the observed successful and no-bounds paths; exception cleanup is handled through catch/finally paths in the crop builder.

Interpretation and risk:
- The cache is not keyed by AnimationSet object identity alone; it uses spriteName plus a backing Texture identity check.
- Cached TextureRegions reference the underlying animation textures. They are not independent texture copies, so callers must not outlive/unload the AnimationSet texture.
- This is a compact way to produce UI puppets from existing game animations, but it introduces a lifetime dependency on the animation texture owner.

### GameAssets resource ownership

Class: `net/fdgames/assets/GameAssets.smali` (222,113 bytes).

Confirmed resource lifecycle:
- `own(Disposable)` appends a resource to the static `ownedCommonResources` list and returns it.
- Common texture creation and `loadDrawable(path)` register their Texture through `own()`.
- `disposeAll()` disposes every object in `ownedCommonResources`, clears the list, resets common-loaded state and texture references, unloads AnimationSets, disposes intro stages, unloads SlashAnimation and disposes sounds.
- It separately disposes skill VFX atlases and SkillAnimationAtlas and clears related caches/catalog references.
- `load()` is guarded by `commonLoaded` to avoid repeated common initialization while already loaded.

Architecture implication:
- A mod UI component that creates a Texture directly must define who owns and disposes it. Registering a texture in the common GameAssets owner list means it follows the global common-resource lifecycle, not the individual window lifecycle.
- A per-window texture should not be added to a global owner list without a deliberate lifetime decision.
- `loadDrawable(path)` creates a new Texture each time it is called; callers should avoid repeatedly loading the same path without considering memory/resource ownership. The common owner eventually disposes registered textures, but that does not by itself deduplicate them.

### UI design-system implications

Reusable mod components worth considering later:
1. Controller-aware image button with localized key hint.
2. Item-slot renderer that consumes a read-only display model.
3. Puppet/portrait widget backed by existing AnimationSet frames.
4. Explicit asset ownership boundary: global shared resources vs window-owned resources.
5. Shared animation clock policy documented per effect (game time vs real time).

Compatibility status:
- These findings are from Hybrid source only. The active project's corresponding classes, signatures, asset lifecycle and current ItemManager slot model have not been revalidated against a fresh active Smali archive.
- No code/resource port, build, or runtime test was performed.


## UI asset infrastructure: Assets, atlases, AnimationSet and CardFx (2026-11-17)

Hybrid-only source trace:
- Assets.getIcon() resolves icons in this order: V3 skill icon atlas; V3 skill animation first frame for SkillEngineV3 skills; items; activables; skills; random skills; flags; UI icons; plants; projectiles.
- getUiIcon() checks only the UI-icons atlas. On miss it logs and constructs a TextureRegion from getUiTexture(). getUiTexture() looks for data/ui/<key>.png in AssetManager, otherwise falls back to the first male portrait texture. This is observed behavior, not a safe fallback to copy blindly.
- graphics_EK_Hybrid.zip contains atlas/texture groups for activables, flags, items, map thumbnails, map items, plants, random skill icons, skill icons V3, skills and UI icons, plus secondary texture pages and portraits.
- AnimationSet loads data/sprites/<name>.png through AssetManager. Assets.loadSpriteTexture() queues it if needed, calls finishLoading(), then returns it. This may synchronously block. AnimationSet unloads through AssetManager.unload(), including optional ranged sheets.
- CardFx lazily creates cached 4x4 white, 16x16 radial dot and 128x128 vignette textures from Pixmaps; it disposes temporary Pixmaps and later disposes/reset textures through disposeResources(). It also supplies Scene2D actions for pop-in, stagger, shake, seal, swarm, count-up and skip-on-tap.

Three separate resource ownership paths are confirmed: AssetManager-managed textures; GameAssets.own()/disposeAll() common resources; CardFx static textures disposed by CardFx.disposeResources(). Do not merge these lifetimes casually. TextureRegion references must not outlive their underlying texture. Avoid sprite loading/finishLoading from draw or frequent interaction paths.

Compatibility caveat: these are Hybrid findings only. Active atlas contents, lookup order and resource lifetime must be checked against a fresh active archive before adaptation. No code, build or runtime test was performed.



## Enemy-card UI resource trace (2026-11-17)

Further read-only inspection of the exact supplied Hybrid Smali and graphics/UI archives:

- `MobIntroDialog.smali` is a large custom Scene2D dialog (122,473 bytes in this archive). Its visible localization contract includes `MOB_INTRO_CHAMPION`, `MOB_INTRO_ELITE`, `MOB_INTRO_NEMESIS`, `MOB_INTRO_QUIRK`, `MOB_INTRO_STRENGTH`, `MOB_INTRO_WEAKNESS`, `MOB_INTRO_LEVEL`, `MOB_INTRO_FIGHT`, `MOB_INTRO_HINT`, and `MOB_STATS_*` keys. Nemesis-specific labels include rank, kills, fled, escaped and tap-to-skip.
- The dialog references `data/sprites/` and obtains its animated portrait from the NPC's sprite/animation path. The card is therefore tied to the game's sprite/AnimationSet pipeline rather than a separate set of static enemy portrait files.
- The card's presentation combines a custom backdrop, portrait aura, particle-like swarm reveal, staged/stat-table animations, clipping and a tap-to-skip/finish path. It delegates effects to `CardFx`; it is intentionally excluded from generic `WindowFx` entrance animation.
- The card has two distinct display paths: ordinary discovery cards and a priority Nemesis card. Its UI text/data depends on the MobIntro entry builder and, for carried gear/boons, WorldAnswer; Nemesis fields/story come from Nemesis.
- The graphics archive contains the shared atlas families (items, activables, skills, random skills, flags, UI icons, plants, projectiles and map assets). The inspected card class's key portrait path is sprite-based; no evidence was found that the core animated portrait is sourced from a dedicated MobIntro portrait atlas.
- The UI archive contains shared skin assets and localized strings, but the card's custom drawing/effects are implemented in Smali. Copying only the skin or strings would not recreate the card.

Resource-lifetime implications:
- The animated portrait's TextureRegions are derived from the NPC AnimationSet texture and must not outlive that texture.
- CardFx procedural textures are a separate static cache with an explicit disposal method. They are not owned by the per-dialog portrait.
- Any adaptation should keep the card's visual model independent from enemy state ownership: MobIntro supplies discovery/display data, while NPC/WorldAnswer/Nemesis remain authoritative.

Evidence classification:
- CONFIRMED: class size, literal localization keys, sprite path reference, CardFx integration points, and the separation of ordinary/Nemesis card paths are directly visible in the supplied Smali.
- INTERPRETATION: the card is best treated as a reusable visual composition only after providing an adapter for the active project's NPC presentation and data model.
- NOT VERIFIED: active-project compatibility, exact texture lifetime behavior at runtime, and visual performance on device. No active archive was available in the current workspace for a fresh comparison; no port/build/test was performed.



## Active Smali target refresh (2026-11-17, user-supplied)

The owner supplied a fresh active-project archive `smali.zip`. This snapshot supersedes the earlier active Smali comparison base for all future compatibility checks.

- Filename: `smali.zip`
- Size: 5,626,181 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- Parsed class descriptors: 3,871
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`
- ZIP integrity: Python ZipFile.testzip() returned no corrupt member.

Initial UI presence check against this exact archive:
- No matching named descriptors/files were found for Hybrid `MobIntroDialog`, `CardFx`, `WindowFx`, `ControllerImageButton`, `ItemSlotImage`, `Puppet`, `FactionWindow`, `SetsWindow`, `TraitsPanel`, `ItemDetailsPanel`, `ItemHeaderPanel`, `DamageResistancePanel`, `StatsWindow`, `QuestJournalWindow`, `QuickSlotWindow`, or `DungeonDialog`.
- Active project does contain its own `GameAssets` (150,583 bytes), `Assets` (92,004 bytes), `AnimationSet` (34,339 bytes), and `GameHud` (2,426 bytes).
- Active Grimoire classes remain present: `GrimoireHeroV5` (67,340 bytes) and `GrimoireV5` (210,289 bytes). This confirms the prior observation that the accepted Grimoire is a distinct adapted implementation, not that the rest of Hybrid's UI toolkit is present.
- The active UI directory contains 112 Smali files. Named active components include `GrimoireArtV5`, `GrimoirePageV5`, `GrimoireTraitsV5`, `GrimoirePerksV5`, `UiBits`, `ControllerTextButton`, `InventoryWindow`, `CompanionItemDialog`, and `InfoDialogBase`.

Interpretation and limits:
- The absence of Hybrid class names is only a descriptor/name-level result. It does not establish that no equivalent behavior exists under another class or in the game's base UI framework.
- The shared resource managers and AnimationSet do exist in the active project, so later comparison should focus on their actual APIs/lifecycle rather than assuming Hybrid's versions can be copied.
- This is an initial inventory, not a full method/signature compatibility audit. No files were modified, no patch was prepared, and no APK build or runtime test was performed.


## Active UI infrastructure comparison against fresh Smali (2026-11-17)

Target archive reopened from the user's latest upload:
- Filename: `smali.zip`
- Size: 5,626,181 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`

This is the comparison target for the findings below. It supersedes the earlier active snapshot for subsequent compatibility checks.

### Assets

Both archives contain the same class descriptor `net.fdgames.assets.Assets`, but the implementations are not source-compatible by method name:
- Active: 92,004 bytes, 36 methods; many method names are obfuscated.
- Hybrid: 101,929 bytes, 38 methods; most methods are descriptively named.
- The active implementation visibly contains an AssetManager, item/UI/map/projectile atlases, portrait selection, skin loading, sprite texture loading, music, and disposal/error handling.
- Hybrid exposes named accessors including `getIcon`, `getUiIcon`, `getUiTexture`, `getMapItemRegion`, `getProjectileRegion`, `loadSpriteTexture`, and `unloadSpriteTexture`. Active has corresponding-looking obfuscated methods in several cases, but signatures and behavior must be mapped individually before calling them equivalents.
- No shared method signature was found by literal method-header comparison except three common method headers; their bodies were not identical. This is a warning against copying Hybrid call sites directly.

### GameAssets

Both archives contain `net.fdgames.assets.GameAssets`, with substantial divergence:
- Active: 150,583 bytes, 23 methods.
- Hybrid: 222,113 bytes, 41 methods.
- Active has the core animation/trap/effect/sound/style methods, but names are mostly obfuscated.
- Hybrid adds explicit resource ownership/disposal methods (`own`, `disposeAll`), common sound loading, drawable loading, and the Skill VFX/visual-catalog accessors.
- Active has its own `dispose()` and resource cleanup path, but it is not established as behaviorally equivalent to Hybrid's `disposeAll()`. In particular, do not assume that Hybrid's ownership helper can be copied or that active resources have the same ownership boundaries.
- The active GameAssets is smaller and has fewer methods; this is a structural difference, not by itself proof that a particular resource is missing.

### AnimationSet

Both archives contain `net.fdgames.assets.AnimationSet`:
- Active: 34,339 bytes, 6 methods.
- Hybrid: 37,856 bytes, 6 methods.
- Both construct sprite animation data, build directional/facing animations, and expose animation lookup.
- Active's public cleanup method clears the state/facing map and calls the active Assets texture-unload method. Hybrid's `unload()` similarly clears animation state and calls its named Assets unload method.
- The public method names differ due to obfuscation, but the overall cleanup pattern is visibly similar. Exact texture reference-count behavior and AssetManager lifecycle still require call-site tracing; do not infer runtime equivalence from this shape alone.

### GameHud

The same descriptor exists in both archives, but the active class is not a Hybrid-sized HUD implementation:
- Active: 2,426 bytes, 7 methods.
- Hybrid: 297,160 bytes, 64 methods.
- Active `GameHud` currently constructs/accesses the InventoryWindow and returns a Stage obtained through another class; two exposed methods are empty stubs (`hideWindow()`, `openCompanionInventory()`), and `updateSkillButtonsIfAvailable()` is also empty.
- Hybrid `GameHud` owns a much broader HUD/window/input/quick-slot/layout/draw lifecycle.
- Therefore the previously described Hybrid GameHud singleton, Stage ownership, InputMultiplexer integration and WindowFx tick path must not be assumed to exist in the active GameHud. The active Stage owner and actual screen/input lifecycle need to be traced through the class returned by the active `getStage()` path and its callers.

### ControllerTextButton

This is a useful low-risk comparison point:
- Both archives contain `net.fdgames.UI.ControllerTextButton`, 9 methods each, with 6 method bodies matching after whitespace normalization.
- Its controller/hover presentation is substantially shared. This class is not evidence that the larger Hybrid HUD or global window animation system is present.

### Consequences for adaptation

1. Treat active `Assets` and `GameAssets` as existing infrastructure, not as absent systems. Any new UI resource should use the active asset lifecycle after its exact API is mapped.
2. Do not transplant Hybrid `GameAssets.own/disposeAll` or `WindowFx` until active ownership/disposal and Stage lifecycle have been traced.
3. `AnimationSet` is the strongest apparent architectural match, but its load/unload call sites and cache ownership must be checked before using it for a new animated card.
4. The active `GameHud` is a small integration facade/stub in this archive. Hybrid's HUD-level hooks cannot be applied to it as-is.
5. No source files or assets were changed; no APK build or runtime test was performed.

Evidence status:
- CONFIRMED: archive hash/counts; class sizes/method counts; literal active stub behavior; method-header/body comparisons; presence of shared descriptors.
- INTERPRETATION: AnimationSet cleanup architecture is similar; ControllerTextButton is substantially shared.
- UNRESOLVED: active Stage owner/input lifecycle, exact Assets method mapping, resource reference counting under actual screen transitions, and runtime UI behavior.


## Active Stage / GameScreen lifecycle trace (2026-11-17)

Target: latest uploaded `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.

### Actual Stage owner

- The active `net/fdgames/UI/GameHud.smali` is only a small facade. Its `getStage()` delegates to `Le/a/d/y;->a()`.
- The actual HUD implementation is obfuscated descriptor `Le/a/d/y;`, whose source marker is `GameHUD.java`.
- `Le/a/d/y` owns field `b:Lcom/badlogic/gdx/scenes/scene2d/Stage;` and creates the Stage in its private constructor.
- It is a singleton accessed through static `J()`. Its constructor also creates and adds core HUD actors and controls to that Stage.
- Thus, active project already has a real persistent HUD Stage and extensive Scene2D actor composition. The small named GameHud wrapper must not be mistaken for the HUD implementation.

### GameScreen input registration

- Active `Le/a/b/b;` has source marker `GameScreen.java` and implements the LibGDX Screen and InputProcessor interfaces.
- In its constructor it creates a LibGDX `InputMultiplexer` (obfuscated descriptor `Lcom/badlogic/gdx/i;`).
- If the desktop/controller condition is enabled, a controller input processor is added first.
- It then adds the Stage returned by `Le/a/d/y;->a()`, then adds the GameScreen itself.
- Finally, it installs that multiplexer with `Gdx.input.setInputProcessor()`.
- This establishes the active processor order: optional controller processor -> HUD Stage -> GameScreen. Scene2D receives input before GameScreen's own touch/key handlers.

### Update and render path

- GameScreen `render(float)` is obfuscated as `Le/a/b/b;->a(F)V`. It updates GameLevel, calls HUD `Le/a/d/y;->z()`, and updates other game systems.
- HUD `Le/a/d/y;->z()` calls `Stage.act(Gdx.graphics.getDeltaTime())`, so Scene2D actions/listeners are advanced in the HUD update path.
- World rendering is performed by `Le/a/a/a;->a(F)V`. At the end of its draw path it calls `Le/a/d/y;->j()`, which calls `Stage.draw()`.
- The active HUD update and Stage draw are therefore split between GameScreen/HUD update and the world renderer. Do not add a second generic Stage.act/draw loop without accounting for this existing path.
- GameScreen `show()` and `hide()` currently call the project's lifecycle diagnostics. Its `resize(int,int)`, `pause()`, and `resume()` implementations are empty in this snapshot.
- The active HUD Stage constructor uses the default Stage constructor in the inspected code. No explicit active HUD viewport update was found in the GameScreen resize method; layout/viewport handling must be traced inside GameHUD before any resize integration is proposed.

### Implications for Hybrid-style effects

1. The active project does not need a new Stage or a new InputMultiplexer for ordinary HUD windows. Use the existing `Le/a/d/y` Stage through the established facade/accessor.
2. A shared window effect can likely be integrated at the existing HUD update point, but must avoid duplicate action stepping and must respect active actor/window lifecycle.
3. A draw-time effect belongs at the existing Stage draw boundary only if it needs to wrap Stage rendering; ordinary Scene2D Actions should be advanced from the existing `Stage.act` path.
4. Do not copy Hybrid's GameHud lifecycle wholesale. Its active counterpart is `Le/a/d/y`, and the active screen/renderer split differs.
5. The optional controller processor is deliberately ahead of Stage, while GameScreen is after Stage. Changing processor order can alter which touch/key events are consumed.
6. Since resize/pause/resume are empty on GameScreen, do not assume those callbacks currently rebuild Stage viewport or dispose HUD resources. Investigate the HUD's own sizing and resource management before adding lifecycle hooks.

Evidence:
- CONFIRMED: source markers, Stage field/constructor, singleton accessor, InputMultiplexer construction and processor order, HUD act path, renderer draw path, and empty GameScreen lifecycle methods are directly visible in the target Smali.
- INTERPRETATION: existing HUD is a suitable host for opt-in shared UI effects without creating a second Stage.
- UNRESOLVED: full HUD viewport/layout refresh paths, Stage disposal policy, and runtime input behavior on device. No source changes, APK build, or runtime test performed.


## Active GameHUD layout, viewport and disposal follow-up (2026-11-17)

Target archive: `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.

### Layout and scaling are explicit HUD operations

The actual active HUD is `Le/a/d/y;` (`GameHUD.java`). Its layout is not driven by a general `resize()` callback:
- Static initialization computes a base scale as min(screenHeight/720, screenWidth/1280), then derives several proportional layout constants.
- The HUD constructor creates a default `Stage()`, builds its actor tree and positions controls using current `Gdx.graphics.getWidth()/getHeight()`.
- `b(F)` is a substantial layout routine: stores a global HUD scale factor, reads current screen dimensions, resizes/repositions the touchpad and rebuilds/repositions several Tables. It also uses the configured safe-area/control offsets from ExiledKingdoms fields.
- `a(F)` updates vertical positioning for several HUD tables and the touchpad.
- `l()` reapplies device/control-mode settings, updates visibility, applies configured scale/offset values through `b(F)` and `a(F)`, refreshes player/companion button styles and calls `B()` for the companion portrait.
- `l()` is called from GameScreen construction and from settings/configuration paths (including `Settings`-related and controller/UI configuration code). This is the existing explicit relayout mechanism.

### Viewport and resize

- The Stage is created with the no-argument constructor. The HUD constructor uses current graphics dimensions to place actors.
- The active GameScreen `resize(int,int)` method is empty.
- A repository-wide scan found no `Stage.getViewport().update(...)` call for the active HUD Stage and no `Stage.dispose()` invocation in this Smali archive.
- Do not conclude from this alone that the viewport is broken or that a runtime leak occurs: the default Stage/Viewport behavior and application lifecycle may cover some cases. What is confirmed is that no explicit HUD viewport update or Stage disposal call is present in the inspected Smali.
- A separate `Stage.getViewport()` call exists in another class, not the active HUD owner.

### Shutdown path

- `ExiledKingdoms.dispose()` calls GameAssets cleanup, Assets disposal, renderer cleanup, then `GameHUD.I()`, followed by another UI cleanup.
- `GameHUD.I()` invokes cleanup methods on a list of HUD/UI helper classes, then sets the singleton field `u0` to null.
- `GameHUD.I()` does not call `Stage.dispose()`, `Stage.clear()`, or explicitly dispose the Stage's Batch in the inspected method.
- Since the singleton is nulled after helper cleanup, the Stage becomes unreachable through the GameHUD singleton; exact disposal of the Stage-created Batch/native resources is not established by the inspected code.

### Safe integration implications

1. A new mod window should be attached to the existing HUD Stage, but should own and remove only its own Actor(s).
2. Do not clear the whole Stage when closing a mod window; it contains core controls and other game windows.
3. Prefer a dedicated relayout method for new mod UI, invoked through the existing explicit HUD settings/layout path only when necessary. Do not patch the empty GameScreen.resize() blindly.
4. Before adding a Stage-level animation manager, confirm that it does not add another Stage.act()/draw() call. The current Stage lifecycle already has one act path and one draw path.
5. The active shutdown path currently has no explicit Stage disposal in the inspected Smali. If a new helper owns its own textures/actions, give that helper an explicit cleanup path and do not assume the Stage will dispose those resources.

Evidence:
- CONFIRMED: HUD scale/layout routines, their call sites, constructor sizing, GameScreen empty resize, application dispose order, helper cleanup calls and singleton reset.
- NOT CONFIRMED: actual viewport behavior across device rotation/resolution changes, whether the Stage's Batch is disposed indirectly elsewhere, and runtime resource leakage. No runtime profiling/build/test was performed.


## Active windows and item-detail composition comparison (2026-11-17)

Target: latest user-uploaded `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Hybrid reference: supplied `smali_EK_Hybrid.zip`.

### Active dialog base classes

- Active `GrimoireDialogBase` extends LibGDX `Dialog`. Its constructor applies the Grimoire board background, configures modal/movable state and dimensions, and builds title/body/button tables using `GrimoireArtV5`.
- Its overridden `show(Stage)` delegates to `Dialog.show(Stage)`, then scales/layouts the dialog and positions it relative to Stage dimensions.
- Active `InfoDialogBase` also extends `Dialog`; it stores static font/vertical scale values and a line-count field, and overrides preferred width/height. In the inspected file it does not introduce a separate resource ownership/disposal system.
- Active `CompanionItemDialog` extends `InfoDialogBase`, stores references to the companion gear UI, slot information and an Item object, and handles item actions through the owning GrimoireCompanionGearV5 methods.
- This shows two existing dialog composition patterns: Grimoire-specific modal dialogs and generic item/info dialogs. New dialogs should reuse the appropriate base rather than inventing another Stage/window manager.

### Hybrid item panels are compositional Tables, not windows

- Hybrid `ItemDetailsPanel` extends Scene2D `Table`, with a no-argument constructor and `showItem(int)` refresh method. It contains item damage/armor/HP/mana bonuses, requirements, trait bonuses and character resistance display data.
- Hybrid `ItemHeaderPanel` also extends `Table`; it composes an ItemSlotImage, labels and an ItemDetailsPanel, and refreshes through `showItem(int)`.
- Hybrid `DamageResistancePanel` extends `Table`; its `update(CharacterSheet, boolean, boolean)` method rebuilds/updates the resistance presentation.
- These are reusable embedded panels, not independent Window/Dialog subclasses. Their layout can be adapted independently of Hybrid's HUD lifecycle.

### Active item-detail equivalent is embedded in GrimoireGearV5

- No active descriptors named `ItemDetailsPanel`, `ItemHeaderPanel`, or `DamageResistancePanel` exist in the target archive.
- However, active `GrimoireGearV5` (334,610 bytes) already contains substantial item presentation logic:
  - `bonusLines(Item)` and static `bonusLinesFor(Table, GrimoireArtV5, float, Item)`;
  - item comparison and card construction (`compare(Item)`, `showCard()`, `setCard(...)`);
  - item resistance calculation (`resistance(Item, ResistanceType)`);
  - damage/bonus formatting and stat-row helpers;
  - item icon and item type helpers.
- It is therefore inaccurate to conclude that active item-detail presentation is absent. The active implementation is integrated into the Grimoire gear page rather than factored into the Hybrid panel classes.
- The active class also owns gear slots, pack/quickbar interaction, exchange/companion opening and item movement. It is a high-coupling class; extracting or rewriting its display logic would risk inventory and quickbar behavior.

### Adaptation recommendation

1. For a new independent information window, reuse active `InfoDialogBase` or `GrimoireDialogBase` only when their modal/visual semantics fit; do not alter the accepted Grimoire appearance.
2. For reusable embedded UI, create new Table-based helper panels instead of modifying the large `GrimoireGearV5`.
3. Hybrid's `ItemDetailsPanel` is a useful layout reference, but its `showItem(int)` data path must be adapted to the active Item/CharacterSheet model and active Grimoire formatting. Do not copy it as-is.
4. Reuse or carefully extract pure display helpers only after verifying that they do not depend on ItemSets/ItemPowers or alter ItemManager-owned item identity.
5. Keep InstanceId, item ownership, stack and quickbar binding in their authoritative active systems; panels should only render supplied data.

Evidence:
- CONFIRMED: active dialog inheritance/constructor/show behavior, CompanionItemDialog's ownership references, Hybrid panel inheritance/method signatures, active GrimoireGear item display/resistance helper methods and descriptor absence.
- INTERPRETATION: active GrimoireGear contains the functional equivalent of much of Hybrid's item-detail presentation, but with tighter coupling.
- UNRESOLVED: exact visual parity between the panels, all active item stat formulas, and whether any active display helper can be safely extracted without behavior changes. No code/assets modified; no build or runtime test.


## Hybrid Faction / Stats / Sets windows: active-model compatibility (2026-11-17)

Comparison source: supplied Hybrid Smali archive and latest active `smali.zip` (SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`).

### FactionWindow

Hybrid `FactionWindow`:
- Extends Scene2D `Window`, is a cached singleton with `getInstance()/resetInstance()`.
- Uses a fixed window frame, back button, flag image and scrollable table.
- Its `show()` rebuilds rows from `GameWorld.worldFactions.getFactionList()`.
- Each row reads faction name, description, flag, major/minor status and reputation text/value.
- It uses the shared Skin, GameAssets NinePatch, ControllerTextButton and GameString localization.

Active compatibility:
- The active archive has no `FactionWindow` descriptor.
- It does contain `WorldFaction` (13,471 bytes / 13 methods) and `WorldFactions` (22,195 bytes / 12 methods), so the faction data model exists.
- The active methods are obfuscated, but the model exposes the faction list, lookup by id/name, reputation mutation/query, hostility relations and flag TextureRegion access through methods/fields.
- This makes FactionWindow a comparatively clean UI candidate: the data layer is present, but method mapping and localization-key parity must be verified before implementation.
- Do not assume the active faction data methods have the same signatures as Hybrid; the descriptors match, the APIs are obfuscated.

### StatsWindow

Hybrid `StatsWindow`:
- Extends `Window`, cached singleton, uses a scrollable table and helper `createRow(label,value[,style])`.
- Its `show(CharacterSheet)` builds a broad read-only summary: armor/defense, weapon damage, perception/devices/gossip, XP bonuses, play time, completed quests, secrets, fame, enemy kill counts and score/achievement totals.
- It embeds `DamageResistancePanel` and reads from CharacterSheet, CharacterInventory, GameData/GameStats, Quests, Fame and GPGSUpdate.
- The window's refresh path clears and rebuilds its content table; it is presentation over existing game models, not an independent stats store.

Active compatibility:
- No active `StatsWindow` descriptor was found.
- The active archive contains CharacterStats, CharacterSheet, GameStats, Quests and Fame data classes, and its Grimoire already presents many character combat/item properties. Thus absence of the Hybrid window does not mean absence of the underlying data.
- No active `DamageResistancePanel` descriptor was found. Resistance rendering/calculation is currently elsewhere (including GrimoireGearV5 item display helpers); exact hero resistance UI path requires a separate trace.
- Hybrid StatsWindow should be treated as a layout/content reference, not copied wholesale. Its GPGSUpdate score/achievement section is platform-service-specific and must not be assumed to fit a mod-only stats window.

### SetsWindow

Hybrid `SetsWindow`:
- Extends `Window`, cached singleton, scrollable list of set cards.
- Each card shows set name, worn/owned piece counts, item icons and tier descriptions.
- It reads equipped item IDs from CharacterInventory, ownership from GameData.backpack, and set definitions/tiers from `Rules.ItemSets`.
- The UI is tightly coupled to the Hybrid ItemSets data model and its `all()/worn()/piecesText()/tiersText()` APIs.

Active compatibility:
- No active `SetsWindow` descriptor exists.
- Active `Rules.ItemSets` is only a placeholder (1,157 bytes): `all()` returns an empty List; `isWorn()` false; name/piece/tier helpers return empty/default values. The active archive does not include a working set catalogue.
- Therefore porting SetsWindow alone would produce an empty or misleading window. Keep it deferred until ItemManager and equipment-upgrade architecture are complete, then implement/reconcile the set model and UI as a single planned feature.
- The active `BonusSet` class is not a substitute for Hybrid ItemSets; do not connect the window to it by assumption.

### Prioritization from this comparison

- FactionWindow: low-to-medium UI adaptation candidate; active faction model exists.
- StatsWindow: medium adaptation candidate; much of the data exists, but resistance presentation and platform-specific score content need decisions.
- SetsWindow: blocked by missing active set data/runtime; defer as previously agreed.

### UI ownership note

All three Hybrid screens are ordinary Scene2D Windows with their own content tables and scroll panes. They do not require replacing the HUD Stage. Their singleton `resetInstance()` methods only clear the cached window reference; they are not general resource disposal methods. The active adaptation should follow its own Stage actor add/remove path and avoid clearing unrelated actors.

Evidence:
- CONFIRMED: Hybrid class inheritance, method signatures, model calls, active descriptor presence/absence, active WorldFaction/WorldFactions API structure, active ItemSets stub behavior.
- INTERPRETATION: FactionWindow is the cleanest of these three candidates; StatsWindow is feasible as a read-only view; SetsWindow cannot be meaningfully ported before set data exists.
- UNRESOLVED: exact active faction method mapping, full active hero resistance presentation, and visual/runtime behavior. No source files changed, no build or device test.


## Hybrid Skin/font system vs active mod BookSkin layer (2026-11-17)

Sources inspected directly:
- Hybrid `ui_EK_Hybrid.zip`, SHA-256 `a23dbced460a2a06246cf894e938712f98d9b0a59df19b8400300dba45648ff6`.
- Active `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- The active upload contains Smali only; its matching active UI resource archive was not supplied. Therefore active font/image file presence and pixel-level parity are not verified here.

### Hybrid shared Skin structure

Hybrid supplies four Skin variants:
- `uiskin.json`
- `uiskin_ru.json`
- `uiskin_desktop.json`
- `uiskin_ru_desktop.json`

They share the same named style structure and atlas region vocabulary, while font assignments differ by language and desktop/mobile profile.

Style families defined in the JSON include:
- Button and TextButton: default/toggle plus main-menu, menu and small-menu buttons.
- ScrollPane, SelectBox/List, SplitPane.
- Window default/dialog with dimmed stage background.
- ProgressBar and Slider horizontal/vertical.
- Label default plus menu small/normal/medium/large/very-large, strong/sub-strong, blue and green variants.
- TextField, CheckBox, Touchpad and Tree.

The palette defines green, white, red, orange, brown, blue, light-brown and black. The dialog dim drawable is black with alpha 0.45. Button normal/pressed states use brown/orange nine-patch regions.

The shared atlas includes reusable regions for:
- window background and select background;
- round/brown/orange button states;
- scroll track/knob;
- slider and knob;
- checkbox on/off;
- tree plus/minus;
- selection, cursor, white and pane/rect primitives.
Nine-patch split metadata is present for stretchable controls and window backgrounds.

### Hybrid font-role mapping

The Skin maps semantic roles to BitmapFont files instead of hardcoding a font in each widget. Confirmed examples:
- English mobile: Immortal family for menu labels/buttons; Tahoma used for a blue-highlight label role.
- Russian mobile: Tahoma family for menu labels/buttons.
- Desktop variants use smaller font sizes than their mobile counterparts.
- Russian desktop uses smaller Tahoma roles (for example menu-small `tahoma16white`, normal `tahoma22bold`, button `tahoma27outline`).
- Markup is enabled for the small menu-button font; the Skin styles also define semantic font colors.

This is a useful role-based design pattern, not a recommendation to replace active fonts wholesale.

### Active Skin selection and custom extension

Active `Assets.e()` lazily loads a Skin from `data/ui/<selected-skin>.json` through its AssetManager and returns the cached Skin. The selected name is assembled by the active private method `Assets.i()`:
- desktop mode appends `_desktop`;
- Russian language selects `uiskin_ru`;
- other language selects `uiskin`.
Thus the active code expects the same four naming combinations as the Hybrid resource set. This establishes a compatible naming convention, not that the active resource files are byte-identical to Hybrid.

After loading, active Assets calls `BookSkin.apply(skin)`. This is a critical mod-specific extension:
- It registers a custom `windowbg` Drawable using `bookpage_single.png` with NinePatch splits 28/28/28/28.
- It caches separate book-page textures and provides tab NinePatch drawables for gear, skills, reputation, talents and chronicle.
- Active `InfoDialogBase` obtains `windowbg` from the shared Skin and uses it as its dialog background.
- Therefore the current Skin is already customized for the accepted Grimoire visual language. Replacing its atlas/JSON or changing `windowbg` globally could alter existing dialogs and the Grimoire.

Active Assets additionally:
- sets the menu-button font scale based on screen width/1280 and height/720;
- enables markup for that font;
- adds touchpad textures/style to the Skin.
Active GameAssets also reuses the Skin's `menu-button-font` for its shared button/label setup.

### Adaptation decision

1. Preserve active `uiskin*` files and `BookSkin.apply()`; do not overwrite the Skin or global `windowbg`.
2. For new windows, prefer creating local `LabelStyle`, `TextButtonStyle`, `WindowStyle` or custom Drawable objects using existing Skin fonts/colors, without mutating shared Skin entries used by old windows.
3. If a new visual style needs new textures, register them through a dedicated helper with explicit ownership and disposal. Do not silently add long-lived raw Texture objects to the shared Skin without a matching cleanup path.
4. The Hybrid palette/semantic font-role scheme can guide new UI, but exact font assets and atlas availability in the active build must be checked against its resource archive before implementation.
5. Keep the Grimoire-specific book-page NinePatch and tab assets untouched.

Evidence:
- CONFIRMED: Hybrid Skin style names, palette, font-role mappings and atlas regions; active Skin selection logic, AssetManager load path, BookSkin extension, windowbg use, font scaling/markup and touchpad style setup.
- INTERPRETATION: the strongest reusable element is the semantic style-role approach, not wholesale replacement of the Skin.
- UNRESOLVED: exact active UI JSON/atlas/font contents and image-level visual comparison because no active UI resource archive was attached. No code/assets modified, no build or runtime test.


## FactionWindow / StatsWindow layout specification (2026-11-17)

Source: exact Hybrid Smali classes `FactionWindow.smali` (31,820 bytes) and `StatsWindow.smali` (92,469 bytes), inspected method-by-method. This section records implementation facts, not a proposed port.

### Shared construction pattern

Both classes:
- Extend Scene2D `Window` and use the active Hybrid shared `Assets.getSkin()`.
- Set `windowbg` as the window background.
- Are non-movable and modal.
- Construct one content `Table`, one `ScrollPane`, an Image backed by `GameAssets.ninePatch7`, and a `ControllerTextButton` using the `menuButton` style.
- Add the ScrollPane with `fill().expand().top().left()`.
- Place a centered Back button on a separate bottom row, width `200 * scaleY`.
- Use cached singleton accessors `getInstance()` and `resetInstance()`; reset only nulls the static reference.
- Rebuild table children when shown. The Back button text is refreshed from localization key `BACK`.

### FactionWindow geometry and content

- Initial scale: screen height / 720.
- Mobile/reference window dimensions: 950 × 620, multiplied by scale.
- Desktop override: scaleY=0.8 and fontScale=1.0; resulting window dimensions 760 × 496.
- Window is centered on screen after applying the platform-specific dimensions.
- Content table has three columns: flag, faction text, reputation. The text column is 490 * scaleY wide; reputation column 210 * scaleY; flag width comes from a separately calculated `flagWidth`.
- Row cells use top alignment, padding 5 * scaleY and spacing 10 * scaleY.
- Main faction names use `menuLabelStrongLargeStyle`; descriptions/reputation text use `menuLabelStyle`, with explicit font scaling.
- Each faction row composes the flag Image, a nested text Table and reputation presentation. The row uses the faction's current name/description/reputation/major flag state; it is refreshed from the faction model each time `show()` runs.
- ScrollPane is configured to avoid fading scroll bars in the relevant construction branch; its content table is cleared and rebuilt on show.

### StatsWindow geometry and content

- Initial scale: screen height / 720.
- Mobile/reference window dimensions: 750 × 600, multiplied by scale.
- Desktop override: scaleY=0.8 and fontScale=1.0; desktop dimensions are 780 × 660 multiplied by 0.8, i.e. 624 × 528.
- Window is centered with a small horizontal offset in the mobile formula; desktop position is recalculated after desktop dimensions are applied.
- ScrollPane uses force-scroll configuration and scrollbars-on-top. On desktop it is recreated with the Skin constructor and fade-scrollbars disabled.
- Top content begins with localized `HELP_STATS` in `menuLabelStrongLargeStyle`.
- `createRow(label,value)` creates a nested Table with padding 5 * scaleY. Main rows use `menuLabelStrongStyle`; subordinate rows use `menuLabelSubStrongStyle` and a visible `    -` prefix.
- The content is a single vertical scrollable table with grouped rows. Visible groups include armor/defense, damage, perception, devices, gossip, XP bonuses, play time, quests, secrets, fame, enemy counts and score categories.
- The constructor's Back button and ScrollPane composition mirror FactionWindow, but StatsWindow has a different width/height and row builder.

### Reusable design conclusions

- The reusable pattern is a modal Window + scrollable Table + localized title + bottom Back button. It can be used for read-only information screens without a new Stage.
- FactionWindow's three-column table is a good model for lists with icon/name/value.
- StatsWindow's nested row Table and strong/substrong label styles are a good model for grouped statistics.
- Both rely on the global `windowbg` and shared `menuButton` style. In the active project these global resources are extended by BookSkin, so a new window should not replace or mutate them globally.
- Geometry is based on screenHeight/720 and a separate desktop override, not the active project's own GameHUD scale routine. Do not copy the numeric sizing blindly; use the active layout/safe-area model when implementing.

Evidence:
- CONFIRMED: class sizes, inheritance, exact dimensions/scaling, style names, column widths, row padding/spacing, ScrollPane settings and content grouping are directly visible in Hybrid Smali.
- INTERPRETATION: the composition patterns are portable as UI design patterns, not as copy-paste classes.
- UNRESOLVED: pixel-level parity and exact active resource availability; active UI resources were not supplied. No implementation/build/runtime test performed.


## Hybrid window input, modal behavior and focus findings (2026-11-17)

Directly traced `FactionWindow`, `StatsWindow`, their inner listeners, button listeners, `GameScreen`, `GameHud` and bundled Scene2D `Dialog/Stage` implementations.

### FactionWindow and StatsWindow close behavior

- Both windows extend `Window`, set `setMovable(false)` and `setModal(true)`.
- Their Back buttons each have a custom `InputListener` inner class. The listener closes the window by calling `setVisible(false)` and returns true from `touchDown()`.
- FactionWindow's Back listener additionally calls `GameHud.updateSkillButtons()`; StatsWindow's Back listener only hides itself.
- The listeners do not call `remove()`, `hide()`, `Dialog.cancel()` or `resetInstance()`. The window actor and singleton instance are retained for reuse.
- `FactionWindow.show()` refreshes its localized Back label and rebuilds the faction table; at the end it sets the window visible. `StatsWindow.show(CharacterSheet)` sets visible immediately, stores the passed CharacterSheet and rebuilds the stats table.
- Their `getInstance()` methods lazily create and cache one instance. `resetInstance()` only nulls the static reference; it does not remove the actor from Stage or dispose resources. It must not be treated as a close operation.

### Modal semantics and limits of the evidence

- The two classes are Scene2D `Window` actors, not `Dialog` subclasses. They explicitly set the Window modal flag, which is relevant to Stage touch focus/event blocking.
- Their custom Back handlers only implement touchDown. No Escape/Back-key handler is present in either window or its inner listener.
- Hybrid `GameScreen.keyDown(int)` returns false unconditionally. Therefore no Escape handling is implemented there.
- The bundled Scene2D `Dialog` class has its own keyboard/scroll-focus setup, but that behavior must not be attributed to FactionWindow/StatsWindow because they extend Window directly.
- No direct evidence was found that these windows explicitly set keyboard focus or scroll focus when shown. ScrollPane behavior is left to its own Scene2D listener/default behavior.
- Since no custom Escape path is visible in these classes or GameScreen, do not claim that Back/Escape closes them. The confirmed close path is the on-screen Back button.

### Opening and actor registration

- Inventory's `FactionButtonListener` and `StatsButtonListener` retrieve the cached singleton and invoke `show()`.
- The listeners do not add the window to Stage at click time. The actual actor registration is done elsewhere in the HUD construction path; the windows are retained as HUD actors and toggled visible/invisible.
- Faction button path first checks whether a QuickSlot selection is active and returns false if so. It also routes to Grimoire Chronicle when `GrimoireV5.routes(player)` is true; otherwise it opens FactionWindow.
- Stats button path also blocks while QuickSlot selection is active. If the Grimoire route is active it opens the Grimoire Hero section; otherwise it opens StatsWindow with the selected character's CharacterSheet. Desktop mode additionally positions StatsWindow relative to InventoryWindow.
- This is an important modal/navigation rule: the legacy windows are not always opened; routing can send the user to Grimoire instead.

### Controller and keyboard implications

- GameScreen registers the Stage in the InputMultiplexer before GameScreen itself. GameScreen.keyDown is empty, so keyboard interaction for actors depends on Stage and actor focus/listeners.
- Hybrid's HUD separately polls controller input from GameScreen.render through GameHud.handleControllerInput(). This is not the same as Scene2D keyboard focus.
- The FactionWindow/StatsWindow Back buttons use ordinary TextButton + InputListener touchDown, not an explicit controller command in these classes.
- ControllerTextButton supplies hover/disabled/keyboard-hint presentation, but the existence of that helper does not prove that these particular Back buttons have controller-specific navigation wired here.

### Safe adaptation guidance

1. Preserve actor reuse: create/cache a window once, refresh content in `show()`, then toggle visibility. Do not allocate a new window on every open unless its disposal/removal path is explicit.
2. Distinguish close from destroy: `setVisible(false)` hides the window but leaves it in Stage; singleton reset is not a substitute for actor removal.
3. If a new mod window needs Escape/Android Back support, implement and test that behavior explicitly. Do not assume `setModal(true)` automatically closes a Window on Escape.
4. If keyboard/controller navigation is required, explicitly define focus entry, scroll focus, close action and focus restoration. The inspected Hybrid Faction/Stats windows do not establish a complete focus-restoration pattern.
5. Keep modal windows from overlapping unintentionally. The inspected code proves modal flags, but a full global modal-window coordinator was not found in these two classes.
6. Respect navigation routing through Grimoire and QuickSlot selection guards; do not bypass them when adding new buttons to inventory UI.

Evidence:
- CONFIRMED: modal/movable flags, Back touchDown listeners, hide-vs-remove behavior, singleton caching, show refresh behavior, button listener routing/guards, GameScreen keyDown return value.
- INTERPRETATION: the windows are intended as persistent Stage actors toggled visible, and their input handling is primarily touch-oriented.
- NOT VERIFIED: runtime event blocking between overlapping modal windows, controller focus behavior for Back buttons, Android system Back behavior, and exact focus state after closing. No build/device test.


## Scroll, touch gesture and controller interaction comparison (2026-11-17)

Sources:
- Active `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- Supplied Hybrid Smali archive and UI archive.

### Input processor order: active vs Hybrid

Both GameScreen implementations register the Stage before GameScreen itself in their InputMultiplexer. Both also register a GestureDetector before the Stage in the desktop/controller-enabled branch:
- Active: `Le/a/b/b` (source `GameScreen.java`) adds a GestureDetector using `GameHUD.getLogGestureTable()` when `ExiledKingdoms.h` is true, then the Stage from `Le/a/d/y`, then GameScreen.
- Hybrid: `GameScreen` adds the GestureDetector for the HUD log under its desktop branch, then HUD Stage, then GameScreen.
- Active additionally calls `Gdx.input.setCatchBackKey(true)` in the GameScreen constructor.
- Active GameScreen `scrolled(int)` returns false; its `touchDragged` handles world camera/map drag only under specific HUD modes and desktop/mobile conditions. The Stage therefore remains the primary UI event processor.

### Hybrid FactionWindow / StatsWindow ScrollPane

- Both construct a ScrollPane around a content Table.
- Both call `setForceScroll(boolean, boolean)` and `setScrollbarsOnTop(boolean)`.
- Desktop branch replaces the ScrollPane with the Skin-based constructor and sets `setFadeScrollBars(false)`.
- The code does not establish a custom per-window drag listener or a separate gesture detector for list scrolling. ScrollPane uses standard Scene2D behavior.
- Their Back button InputListener handles touchDown; it does not implement scrolling or controller focus logic.
- Do not infer the exact force-scroll axes from method presence alone; the constructor's register values are set in nearby branches and should be rechecked if exact behavior is needed for a port.

### Active Grimoire vertical scrolling

Active `GrimoirePageV5.createScrollPane(...)` builds a custom `ScrollPaneStyle` using the Grimoire art drawables:
- Vertical scroll knob is tinted from the `bar_fill` drawable.
- Horizontal scrolling is disabled; vertical scrolling remains enabled.
- Scrollbars fade.
- Overscroll is disabled horizontally and enabled vertically.
- ScrollPane receives a name, allowing the Grimoire to distinguish its scroll areas.
This is an explicit, custom visual/behavior style, not the same as Hybrid's shared Skin ScrollPane.

### Active Grimoire horizontal page-swipe arbitration

Active `GrimoireV5$2` is an InputListener attached to the Grimoire's page-level gesture surface:
- It checks OPENING/CLOSING animation state first and consumes those touches while completing/advancing the animation.
- It excludes companion bag slots via `CompanionBagSwipeGuard.isBagSlot(target)`; those touches are left to item interaction rather than page-swipe handling.
- It checks whether the touch is in the allowed page-swipe region, then excludes protected/interactive actor targets before starting a page gesture.
- It records pointer/start coordinates and companion section state for the gesture.
- The current implementation includes detailed debug logging and a freeze of the companion's starting section across the entire gesture.
This is a critical interaction boundary: new overlay panels or scrollable actors inside the Grimoire must not be indiscriminately treated as page-swipe surfaces.

Active `GrimoireV5$3` handles keyboard Back/Escape key codes 4 and 0x6f by calling `GrimoireV5.close()`. Its touchDown and scrolled callbacks return true. This listener is part of the Grimoire, not a global handler for all windows.

### Active Grimoire focus management

- Opening Grimoire adds it to Stage and calls `Stage.setKeyboardFocus(grimoire)`.
- Closing checks whether current keyboard focus and scroll focus are descendants of the Grimoire. If so, it clears those focus references before removing the Grimoire.
- This is a stronger explicit focus cleanup path than the Hybrid FactionWindow/StatsWindow close handlers inspected earlier.
- Do not globally clear Stage keyboard/scroll focus when closing another window; only clear focus owned by that window.

### Controller behavior

- Active GameHUD polls controller state separately from Stage input and has explicit HUD mode logic. Hybrid does likewise via `handleControllerInput()`.
- No evidence in the inspected FactionWindow/StatsWindow classes proves their ScrollPane has custom controller-driven scroll navigation.
- The Grimoire's focus assignment is explicit, but that alone does not prove every nested scroll pane is controller-navigable.
- New mod windows requiring controller navigation must implement/test their own focus and scroll input behavior, rather than relying on the mere presence of a ScrollPane.

### Safe integration rules for new windows

1. Use Scene2D ScrollPane's normal drag/scroll handling for ordinary information lists; do not add a global GestureDetector unless a specific gesture is required.
2. Keep horizontal Grimoire page-swipe and vertical content-scroll gestures separate. Preserve the existing page-swipe guard and interactive actor exclusions.
3. For scrollable panels inside Grimoire, use the existing GrimoirePageV5-style vertical-only configuration as a reference, but do not reuse its private style/drawables without checking lifecycle.
4. Set keyboard/scroll focus only for the new window's own controls. On close, clear focus only if the focused actor is a descendant of that window, then restore the previous valid focus if the design requires it.
5. Do not intercept Back/Escape globally for every window. Define close priority for nested modal windows explicitly.
6. Keep the active InputMultiplexer processor order unchanged; a new window should be an Actor on the existing Stage.

Evidence:
- CONFIRMED: active and Hybrid processor order, active catchBackKey, active ScrollPane flags, active Grimoire swipe exclusions/focus cleanup, and active/Hybrid controller separation.
- INTERPRETATION: ordinary new information windows can rely on Stage + ScrollPane without new global input processors.
- NOT VERIFIED: device-level touch arbitration, controller scrolling inside ScrollPane, overlapping modal event behavior, and runtime gesture conflicts. No code/build/device test.


## Window animations, button feedback and Grimoire page-curl comparison (2026-11-17)

Sources:
- Active Smali archive `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9` (5,626,181 bytes; 4,936 ZIP entries).
- Hybrid Smali archive `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1` (4,066,104 bytes; 2,205 ZIP entries).

### PageCurlV5: same implementation, not a Hybrid-exclusive feature

- `PageCurlV5.smali` is byte-identical in the two supplied Smali archives (30,247 bytes; 13 methods).
- `PageCurlV5$Capture.smali` is functionally the same six-method helper, but the Hybrid copy uses readable LibGDX class/method descriptors where the active copy uses obfuscated descriptors. The observed differences are descriptor/name substitutions for Graphics, Viewport and `Viewport.apply(boolean)`; no algorithmic change was identified in this diff.
- Both versions expose the same capture lifecycle: create/capture a Stage/actor image, test whether capture is broken, retrieve its texture, and dispose it.
- Conclusion: the page-curl renderer itself is already present in the active project. There is no basis to port the Hybrid PageCurlV5 implementation over it.

### GrimoireV5 and GrimoireArtV5: active project has diverged additions

- Active `GrimoireV5.smali` is 210,231 bytes / 124 methods; Hybrid is 199,663 bytes / 122 methods.
- The active copy contains companion-grimoire fields and constructor setup (`companion`, `pendingCompanion`), companion-specific ribbon visibility rules, and additional code absent from Hybrid. The active copy also uses active-build method names for pause state and sound loading, while Hybrid uses readable names.
- This confirms the active Grimoire is not a pristine Hybrid copy. Replacing it with Hybrid would discard active companion behavior and other local adaptations.
- Active `GrimoireArtV5.smali` is 45,013 bytes / 23 methods; Hybrid is 44,707 bytes / 22 methods. The active copy includes `traitCardBackground(float)`, and its art-name list includes the `perks` entry; Hybrid's corresponding list does not. Other visible differences include access modifier and LibGDX descriptor naming.
- The Grimoire's existing page-turn animation and capture disposal should be treated as established active functionality. New UI should integrate around it, not replace it.

### Hybrid WindowFx: global entrance and press animation helper

Hybrid-only descriptors:
- `UI/WindowFx.smali`
- `UI/WindowFx$Anim.smali`
- `UI/WindowFx$1.smali`
- `UI/WindowFx$LowHealth.smali`

No class with the exact `WindowFx` descriptor exists in the inspected active archive.

Confirmed behavior:
- `GameHud` calls `WindowFx.tick(Stage)` as part of HUD update.
- The helper hooks each Stage once. It adds a capture listener to the Stage root and adds a low-health actor at z-index 0.
- A root capture listener routes button presses to `WindowFx.press(Button)`.
- It detects visible Window actors that have just become visible and starts their entrance animation, excluding windows it does not own.
- The entrance animation lasts 0.22 seconds. It scales from 0.94 to 1.0 with an ease-out curve, fades the window in, and staggers/fades its row actors.
- Timing is based on `System.nanoTime()`, not game time. The helper catches RuntimeException, prints a diagnostic, forces active animations to their terminal state, and clears the running list.
- Button press feedback temporarily enables transform, scales the button around its center, then restores its original transform setting. Press timing also uses `System.nanoTime()`.
- Static weak tracking avoids retaining Window actors solely through the seen-state map. The Stage reference is held in a static field and replaced when a different Stage is passed to `tick()`.

Integration implications:
- This is a centralized visual enhancement, not a self-contained window class. It depends on a regular GameHud tick and Stage-root capture listener installation.
- Copying it would require deliberate insertion into the active HUD update path and validation of listener ordering, Stage replacement, nested windows, and actor transforms.
- The active project has no exact WindowFx descriptor or direct references to it. This does not prove that no local window animation exists under another implementation/name; it only establishes that this Hybrid helper is absent by descriptor and call-reference search.
- Do not add a second global capture listener or duplicate press scaling without auditing active button listeners and existing visual feedback first.

### Hybrid ControllerImageButton: controller affordance and hover/disabled presentation

- Hybrid has `ControllerImageButton.smali` and its listener; the active archive has no class with that exact descriptor.
- It extends Scene2D ImageButton and adds hover-state handling, disabled tinting, optional desktop keyboard/controller command hints, and a blink state machine.
- Blink timing reads `GameLevel.getGameTime()`, so unlike WindowFx's real-time animation it follows game-time progression and can pause with the game.
- The draw method temporarily adjusts button color for disabled/hovered states, delegates to ImageButton drawing, then may draw a command hint using a shared BitmapFont. It restores font scale/color after drawing.
- The Hybrid GameHud and HUD button classes reference this helper; it is not an isolated drop-in class.
- No active class with the exact descriptor or direct references to it were found. Before adaptation, identify the active project's corresponding button hierarchy and controller-hint rendering path; do not transplant its font/static state blindly.

### Hybrid CardFx: reusable Scene2D action effects

Hybrid-only descriptors:
- `UI/CardFx.smali` and its nested Backdrop, AuraImage, Swarm and action classes.
- No matching CardFx descriptor exists in the active archive.

Confirmed effect helpers include:
- pop-in (fade, scale and small horizontal movement, optionally followed by shake);
- staggered actor fade-in;
- shake action;
- seal/reveal sequence with backdrop and scale transitions;
- swarm action;
- count-up label animation;
- skip-on-tap listener;
- procedural white, dot and vignette textures with an explicit `disposeResources()` method.

Call-site search confirms usage in Hybrid `DungeonDialog`, `MobIntroDialog`, `TraitDialog` and `SkillsWindow`, plus related nested classes. The helper is therefore used for several card/dialog experiences, not just one screen.

Resource/lifecycle caution:
- The procedural textures are static cached resources and are disposed explicitly by `CardFx.disposeResources()`.
- Any adaptation must identify the correct application shutdown/reload hook and ensure effects cannot draw after disposal.
- Scene2D Actions operate on actor state and may conflict with other animations if attached to the same actor without coordination.

### Adaptation assessment

| Component | Active status | Value as reference | Porting risk |
|---|---|---|---|
| PageCurlV5 | Already present; renderer byte-identical | No new value in Hybrid copy | Not applicable; preserve active |
| GrimoireV5 / Art | Active has companion and Perks-specific additions | Useful only for historical comparison | Very high if replaced |
| WindowFx | Exact helper absent | Good pattern for short global window/button feedback | Medium-high; central Stage/HUD hook |
| ControllerImageButton | Exact helper absent | Useful controller/hover/disabled visual pattern | Medium; must map active button architecture |
| CardFx | Exact helper absent | High reuse potential for future cards/dialogs | Medium-high; texture lifecycle and actor-action conflicts |

Evidence:
- CONFIRMED: archive checksums, PageCurlV5 byte identity, Capture descriptor-only differences, Grimoire class size/method-count differences, active companion/Perks additions, Hybrid helper methods and their call sites.
- INTERPRETATION: WindowFx and CardFx are the strongest reusable visual patterns, but they should be adapted as independent helpers after the active HUD/actor lifecycle is mapped.
- NOT VERIFIED: visual parity, frame-time impact, behavior under pause/low frame rate, controller usability, and runtime stability. No patch, APK build, or device test was performed.


## HUD and combat-interface architecture comparison (2026-11-17)

Source snapshots:
- Active `smali.zip`: 5,626,181 bytes, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- Hybrid `smali_EK_Hybrid.zip`: 4,066,104 bytes, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

### Important correction: the active GameHud descriptor is a small mod bridge

The active archive's `net/fdgames/UI/GameHud.smali` is only 2,426 bytes and contains seven methods. It constructs the active InventoryWindow and TraitPointsWindow, provides access to the Stage through obfuscated `Le/a/d/y`, and has empty bridge methods `updateSkillButtonsIfAvailable()`, `hideWindow()`, and `openCompanionInventory()`.

Hybrid's `net/fdgames/UI/GameHud.smali` is 297,160 bytes and contains the full HUD implementation (including layout, rendering, controller input, skill buttons, quick slots, recovery, world map, dialogs, and mode changes). These are not equivalent source files. A descriptor-only comparison would be misleading.

### Active HUD is present under an obfuscated class

The active class `Le/a/d/y` is 254,416 bytes and contains the real HUD/Stage implementation. Its fields include:
- a Stage;
- arrays of `Le/a/d/m1` skill-button-like actors and `Le/a/d/e/r` quick-slot actors;
- multiple Tables, ImageButtons, Labels and a Touchpad;
- a quick-toggle ImageButton and companion quick-heal state;
- numerous HUD actor references and mode/state fields.

The class exposes a large set of public operations for HUD update, layout, interaction, quick slots, map drag, inventory, and screen mode. The active `GameHud.getStage()` bridge explicitly returns `Le/a/d/y.J().a()`. Thus the active HUD is not absent; its main class is obfuscated and extended with project-specific hooks.

Active `Le/a/d/m1` is a 107,267-byte Image actor with skill-related fields, cached max HP/mana values and a custom draw method. It is a likely active counterpart to Hybrid `SkillButton`, but exact method/field mapping requires a full method-by-method comparison; do not rename or replace it based on resemblance alone. Active `Le/a/d/e/r` is a 29,925-byte Image actor with quick-slot/item-related fields and a custom draw method.

### Hybrid HUD composition

Hybrid `GameHud` owns:
- `HudBar` instances for three primary bars and XP;
- `HudBarSmall` for companion HP and another compact bar;
- `SkillButton[]`;
- `ControllerImageButton[]` plus a primary controller image button;
- `HudCharacterButton` and `HudRecoveryButton`;
- quick-slot ItemSlotImage actors;
- world-map, settings, save, inventory, companion portrait, and other HUD controls.

It exposes explicit methods for layout refresh, selected-skill refresh, skill-button update, quick-slot selection/use, recovery, controller input, and HUD mode changes. The active obfuscated HUD exposes corresponding broad areas of behavior, but the source-level mapping is not yet complete.

### Hybrid HudBar: animated value and damage ghost

The Hybrid `HudBar` is a custom Scene2D Actor, not a standard ProgressBar.
- `setValue(float)` updates the target value.
- Its draw/update path advances a displayed value toward the target and maintains a second `ghost` value with a hold timer, using `System.nanoTime()` for timing.
- This creates a delayed trailing segment after a value reduction (a damage/consumption ghost), while the main bar moves toward the new value.
- It selects NinePatch drawables from shared GameAssets and can switch its drawable when `setAdrenaline(boolean)` changes.
- It can display text and includes a low-glow flag.
- `HudBarSmall` is a reduced companion-style bar with a simpler draw path and adrenaline state.

The active HUD's obfuscated field inventory shows multiple custom actor references, but this pass has not yet identified an exact active class equivalent to Hybrid HudBar. Therefore the delayed-ghost bar is a confirmed Hybrid feature and an unverified active-project gap, not a confirmed absence.

### Hybrid SkillButton visual and state model

Hybrid `SkillButton` is a custom Image actor. Its fields include:
- skill identifier/text and key index;
- active/ready state;
- melee/ranged requirements;
- highlighted state;
- press timing and UI scaling;
- custom drawable and color state.

Its public API includes `setSkill`, `activate`, `highlight`, `unhighlight`, `reset`, and a custom draw method. This is richer than a plain ImageButton: visual state is explicitly tied to skill readiness, weapon requirements and selection/highlight state.

The active `Le/a/d/m1` is structurally similar in that it is an Image actor with skill-related state and a custom draw method, but the exact behavioral equivalence has not yet been proven. Active Grimoire and quickbar hooks also modify skill/quick-slot behavior, so a future comparison must preserve those integrations.

### Controller and quick-slot HUD integration

Hybrid's `GameHud` directly owns `ControllerImageButton` controls and calls `updateBlink()` on controller/character buttons. It also owns quick-slot actors and routes selection/use through `useQuickSlot`, `useSelectedQuickSlot`, and `nextQuickSlot/previousQuickSlot`.

The active HUD's `Le/a/d/y` contains the quick-toggle control and quick-slot actor array, while the active project adds:
- `CompanionQuickbarHooks`;
- `CompanionQuickbarToggleListener`;
- `CooldownCounterHooks`;
- `UiLifecycleDiagnostics);
- companion exchange/grimoire quickbar integration.

This means the active HUD has project-specific companion quickbar and cooldown functionality that must not be overwritten by a Hybrid HUD copy.

### Current conclusions and next audit boundary

1. Do not replace active `Le/a/d/y`, `Le/a/d/m1`, or `Le/a/d/e/r` with Hybrid classes. The active class graph is obfuscated and includes custom companion/quickbar hooks.
2. The Hybrid delayed-ghost bar is a useful candidate visual behavior. First identify the active bar actor and its update/draw lifecycle.
3. The Hybrid SkillButton readiness/highlight model is useful as a reference, but map its states against active `Le/a/d/m1` before considering any hook.
4. ControllerImageButton and WindowFx are helper patterns, not replacements for the active HUD.
5. Next focused work should trace active `Le/a/d/y` update/draw methods and identify its health/mana/XP bar actors, then compare their interpolation and feedback behavior with Hybrid HudBar.

Evidence:
- CONFIRMED: active/Hybrid archive hashes; active GameHud bridge contents; active `Le/a/d/y`, `Le/a/d/m1`, `Le/a/d/e/r` descriptors, sizes, inheritance and fields; Hybrid HUD fields/methods; Hybrid HudBar and SkillButton state fields/methods.
- INTERPRETATION: active `Le/a/d/m1` is likely the counterpart to Hybrid SkillButton; active HUD architecture includes project-specific quickbar changes.
- NOT VERIFIED: exact obfuscated method mapping, exact active health/mana/XP bar implementation, visual parity, frame-time behavior and device runtime. No code, assets, APK or gameplay state modified/tested.


## Active HUD progress bars: obfuscated equivalents identified (2026-11-17)

This section refines the preceding HUD comparison. The active project does have custom progress-bar actors; the earlier statement that the exact active bar class was not yet identified is now resolved.

### Active classes and construction

- `smali/e/a/d/a.smali` (source label `ADTProgressBar.java`): 14,885 bytes, extends Scene2D `Actor`, five methods. It is a horizontal progress bar.
- `smali/e/a/d/b.smali` (source label `ADTVerticalProgressBar.java`): 4,769 bytes, extends Scene2D `Actor`, three methods. It is a vertical progress bar.
- Active `Le/a/d/y` constructs three horizontal bars in fields `v`, `w`, `x`, and two vertical bars in `y`, `z`. These are added directly to HUD Tables during HUD construction.
- Horizontal constructor parameter selects one of three base NinePatch/color variants; the vertical constructor selects matching base drawable variants. Both use the shared GameAssets NinePatch `I` as the fill drawable.
- The public `a(F)` setter writes the fill fraction directly. Values below 0.02 (horizontal) or 0.05 (vertical) are clamped to zero. No interpolation state, time delta, or delayed damage ghost is stored in either active bar class.
- The horizontal bar can render a centered text label. The vertical bar only draws background and fill in the inspected implementation.

### Hybrid HudBar behavior compared with active bars

Hybrid `HudBar` is not merely a renamed version of active `ADTProgressBar`; it adds a separate animation model:
- `value`: target value;
- `shown`: interpolated visible value;
- `ghost`: delayed trailing value after a decrease;
- `ghostHoldUntil`: hold deadline;
- `lastNanos`: real-time delta tracking.
- `step()` caps the elapsed time step at 0.1 seconds. On a decrease, the visible fill approaches the target at up to 2.5 fraction units per second, while the ghost is held for approximately 0.45 seconds and then decreases at 0.6 fraction units per second. On an increase, the visible fill approaches the target at 0.9 fraction units per second. These rates are directly encoded in the inspected method.
- The draw method renders the ghost with a separate tint and can add a pulsing low-health glow when the value is below 0.3.
- The Hybrid bar supports text and an adrenaline drawable state.
- `setValue` clamps NaN/out-of-range input to [0,1] and normalizes values below 0.02 to zero.

The active horizontal bar and Hybrid HudBar both use NinePatch drawing and optional centered text, but the active implementation updates the fill fraction immediately and has no delayed-damage visualization or low-health pulse in the inspected class. The active vertical bar is simpler still.

### Interpretation and adaptation boundary

- The delayed ghost, smoothing and low-health pulse are confirmed Hybrid additions relative to the identified active progress-bar actors.
- This is a bounded visual enhancement candidate: it can potentially be implemented as a new helper actor or by adding a sibling actor, avoiding changes to the active HUD layout and existing progress-bar contracts.
- Before implementation, inspect every call site of active `Le/a/d/a;->a(F)V` and `Le/a/d/b;->a(F)V`, determine which bar corresponds to HP, mana, XP and companion state, and inspect the active NinePatch assets/colors. The current pass confirms the actor types and their construction count, but does not yet map every field to a specific displayed resource.
- Do not replace the active classes wholesale: they have their own thresholds, draw/text behavior and are used by the active HUD.

Evidence:
- CONFIRMED: active bar class descriptors, source labels, inheritance, method counts, constructor selection, direct fraction setters, clamping thresholds, HUD construction count and shared fill NinePatch; Hybrid HudBar timing/interpolation/ghost/low-glow behavior.
- NOT YET MAPPED: semantic mapping of each active bar field to player HP/mana/XP/companion resource; all setter call sites outside the HUD update method; visual asset parity and runtime behavior.
- No source code, assets, APK or gameplay state modified/tested.


### Follow-up: active bar semantics mapped from update call sites

The active HUD update method `Le/a/d/y;->z()V` and its constructor now establish the following mappings:

- `v` is the player's HP bar: its fill is calculated from `CharacterSheet.q()/B()`; when numeric labels are enabled it displays the same current/max pair.
- `w` is the player's mana bar: its fill is calculated from `CharacterSheet.r()/C()`; its optional label displays the same current/max pair.
- `x` is the player's XP progress bar: it uses current XP `CharacterSheet.M()` minus the threshold for the current level, divided by the difference between the next and current level thresholds returned by `Rules.a(level)`.
- `y` and `z` are companion vertical bars. They are updated from the current party companion's CharacterSheet using the same q/B and r/C pairs. The mana bar `z` is only updated when `Character.s0()` is true.
- `A` is a separate horizontal progress bar updated from a character's XP relative to level thresholds in the companion/update branch. Its exact visibility/role is not fully established in this pass; do not label it as companion XP without tracing its visibility and surrounding UI branch.

The player HP/mana labels are only set when `Settings.j()` is true. The active bar actor itself still draws the supplied fill immediately; the HUD update method recomputes the fraction each update.

This confirms that the active project already has all three principal player bars (HP, mana and XP), plus companion vertical HP/mana bars. Hybrid's main visual difference is therefore not missing resource bars, but the interpolation/ghost/pulse treatment of their values.

Evidence:
- CONFIRMED: player HP and mana mapping by paired numeric label text; player XP formula by level-threshold calculation; companion HP/mana source object from `Party.c()`; companion mana visibility guard; update method and field references.
- UNRESOLVED: exact semantic purpose and visibility conditions of field `A`; whether any other UI bar is created dynamically outside the main HUD constructor.


## Skill-button cooldown and Quickbar feedback comparison (2026-11-17)

Exact source snapshots were rechecked before this pass:
- Active `smali.zip`: SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- Hybrid `smali_EK_Hybrid.zip`: SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

### Active skill actor is a close descendant of Hybrid SkillButton

- Hybrid: `net/fdgames/UI/SkillButton.smali`, 95,660 bytes.
- Active: `Le/a/d/m1.smali`, 107,267 bytes.
- Both extend Scene2D `Image` (the active source uses the obfuscated Actor/Image descriptors), keep a skill identifier, a cooldown fraction, a last-refresh game-time value, a NinePatch background, an icon Drawable, and a custom draw method.
- Both calculate cooldown from the player's SkillSet on a throttled update no more frequently than every 0.2 game-time units, add a 0.07 visual margin when cooldown is positive, clamp the displayed fraction to 1.0, tint the button while cooling down, and draw the cooldown overlay as a proportional section of the button background.
- Both use the same broad state priority: weapon mismatch forces the cooldown overlay to full; otherwise cooldown tint takes precedence over the highlighted/selected state; otherwise the normal background color is restored.
- Both draw the skill icon above the background and can display desktop key hints under desktop/non-paused/HUD-mode conditions.
- The active class adds explicit special handling for `blood_contract` and its HP threshold, and contains the active project's own skill listener. These paths must be preserved.
- The active actor's fields `h` and `i` correspond to the requires-melee/requires-ranged flags by their use in draw; `d` is the cooldown fraction; `c` is the last refresh time; `j` is a highlight flag. This is a behavioral mapping from method use, not a recovered source-level field naming.
- No clear Hybrid-only skill-button visual behavior was found in the inspected draw path that would justify replacing or rewriting the active actor. The main design is already present.

### Quickbar actor and the active cooldown-counter extension

- Hybrid's QuickSlotWindow is a standalone modal window used to assign/clear/select quick slots. Its `ItemSlotImage` actors render item icon, quantity/price and slot presentation.
- The active quick-slot actor is `Le/a/d/e/r.smali`, a custom Scene2D Image actor with item ID, quantity/state and drawable/font fields.
- The active quick-slot actor's `draw(Batch,float)` explicitly calls `CooldownCounterHooks.drawQuickSlotCounter(batch, this)`. This is a project-specific overlay hook; no equivalent helper call is present in the Hybrid QuickSlotWindow/ItemSlotImage architecture inspected.
- `CooldownCounterHooks.getRemaining(Player,itemId)` checks whether the item is a cooldown consumable, reads the player's `lastItemUsed` game-time marker, adds a 4.0 game-time cooldown window, subtracts current game time, and rounds remaining time upward to an integer.
- `isCooldownConsumable(itemId)` requires a valid Rules Item with a non-null OnEquip action set and excludes items for which `Item.k()` returns true. The exact game-rule meaning of that predicate should be checked against the item class before changing the filter.
- The overlay is drawn in white using the shared GameAssets bitmap font at the upper-right area of the quick-slot actor. The font's prior color is copied and restored after drawing.
- The same helper exposes `markUsed(Player)` and `canUseItem(Player)`. The former records realtime and `lastItemUsed`; the latter delegates to the Player's `d0()` check. The current remaining-time calculation is game-time based; the stored realtime fields are not read by `getRemaining` in this class.
- `CompanionCooldownCounterActor` reuses the same calculation and font rendering for a companion quickbar cell, keyed by item ID. This keeps the displayed counter logic centralized.

### Interaction with existing project features

- The active skill button cooldown overlay and the consumable Quickbar counter are separate systems: skills query SkillSet cooldown fractions; item counters query `lastItemUsed` and the item rule.
- Do not merge these into one cooldown manager. Their sources, units, eligibility rules and rendering targets differ.
- The active companion quickbar/cooldown actor and `CooldownCounterHooks` are already project-specific behavior. A Hybrid HUD/QuickSlotWindow replacement would risk removing this integration.
- No new Hybrid-only skill-button effect was found in this comparison. The most useful remaining work is validation of active item eligibility and exact hook placement, not porting Hybrid's skill button.

Evidence:
- CONFIRMED: active/Hybrid skill-button fields and draw logic, 0.2 game-time refresh throttle, 0.07 visual margin, cooldown overlay tint/draw, active `blood_contract` branch, active quick-slot actor call to `CooldownCounterHooks`, remaining-time formula, item eligibility checks, companion counter actor.
- NOT VERIFIED: in-game timing/visual correctness, exact semantic meaning of `Item.k()` without tracing its implementation, and whether all item-use paths call `markUsed`. No code, APK or device test performed.


## Combat feedback, character-effect state and floating combat text (2026-11-17)

Sources: the exact active `smali.zip` and supplied Hybrid `smali_EK_Hybrid.zip` archives. Read-only comparison with Python.

### CharacterEffects is not a safe replacement target

Both archives contain `GameEntities/CharacterSheet/CharacterEffects.smali`, but their state models differ materially.

Active-only state fields include:
- elemental/status flags and bonuses: `cold/coldBonus`, `fire/fireBonus`, `shock/shockBonus`, `spirit/spiritBonus`, `death/deathBonus`;
- additional existing combat flags including `stab`, `stealth`, `stunned`, `slowed`, `shielded`, `speed`.

Hybrid-only fields include:
- `adrenalineCombatAt`, `adrenalineTick`;
- `hardenedExpiresAt`, `hardenedStacks`;
- `ordinaryStun`;
- `secondWindReadyAt`;
- `setState`, `mob`;
- multiple `skill*Visual*`, `skill*Resistance*`, and `skillV2*` transient fields used by its skill/visual architecture.

Some common fields also differ in transient/persistence annotations. The two classes therefore represent divergent combat-state models. Replacing the active class would remove active-only fields and potentially break serialization or existing combat logic. Any future feature must use narrowly scoped hooks/new helper state and preserve the active schema.

### SheetEffects: shared timed-effect container

Both versions contain `SheetEffects` and `SheetEffect`. The container stores timed entries keyed by `SheetEffectType`; adding an effect removes an existing entry of the same type before adding the replacement. The active method names are obfuscated, but the data structure and replacement behavior match the Hybrid implementation in the inspected methods.

The active `SheetEffect$SheetEffectType` is much smaller than Hybrid's enum. Hybrid exposes a broader named type set, while active currently has a limited type set (including XP bonus). This is a potential data-model difference, not evidence of missing visible status icons. No status-icon renderer or HUD status strip was identified from this container alone.

### Hybrid CombatFx: hit flash and camera shake

Hybrid-only named class: `Render/CombatFx.smali` (15,870 bytes; 10 methods). No matching named descriptor exists in active.

Confirmed behavior:
- `onHit(target, attacker, damage, critical)` ignores disabled state, null targets and non-positive damage; records a flash for the target in a WeakHashMap.
- Critical hits use flash intensity 1.0; ordinary hits use 0.65.
- A sufficiently large hit against the player can trigger a camera shake based on damage relative to maximum HP (the inspected branch compares damage × 100 against maxHP × 12).
- `onKill(npc, qualifying)` triggers a shake with amplitude 5.0 and duration 0.35 seconds when enabled and qualifying.
- `drawFlash` applies a temporary silhouette shader/flash while preserving and restoring the Batch shader, blend functions and color.
- Camera shake offsets are applied to the OrthographicCamera and later explicitly removed by `restoreShake`; shake amplitude decays quadratically over its configured duration.
- The helper maintains hit/shake counters, allowing diagnostics/telemetry of triggered effects.

This is a bounded combat-feedback subsystem, but its actual call sites and renderer insertion points must be traced before porting. The active archive has a tiny named `Render/GameLevelRenderer` bridge and a large obfuscated renderer elsewhere; absence of the named CombatFx class does not prove there is no existing hit tint or camera shake under another implementation.

### Hybrid FloatingText

Hybrid has `UI/FloatingText.smali` (11,389 bytes; 7 methods); no exact class descriptor exists in active.

Confirmed behavior:
- Each instance is attached to a map actor ID and caches the actor reference.
- It stores text, primary/secondary colors, size, rise speed, start time and expiry time.
- Position is derived from the map actor's coordinates, then adjusted by a rising Y offset.
- Rise motion and expiration use game-time values; the actor being destroyed also expires the text.
- It computes visible text length while accounting for markup tags, then draws with the game's font/rendering path.
- Text is therefore world-anchored combat/feedback text, not a HUD Stage label.

The active archive may contain an equivalent under an obfuscated name or use a different renderer path. That mapping has not yet been established, so do not classify FloatingText as a confirmed missing feature.

### Hybrid skill visual pipeline is broader than status feedback

Hybrid contains `SkillVisualSystem` (216 KB), `SkillVisualPainter`, `OwnerSkillEffectPainter`, `OwnerSkillEffectTemplate`, and `SkillVisualCue`, plus `CombatFx`. The system queues skill visual cues and renders ground effects, projectiles, character auras, skill effects, foreground and V5 events. This is tied to Hybrid's V2/V3/V5 skill engines and visual profile/catalog assets.

The active archive does not contain these named SkillVisualSystem/Painter classes. However, this is a broad alternate skill-VFX architecture, not a simple status icon feature. It should remain a reference for future visual design rather than be ported as a whole into the active Skills/Schools system.

### Current assessment

| Feature | Finding | Decision |
|---|---|---|
| CharacterEffects model | Both versions differ materially; active has several active-only states | Never replace wholesale |
| SheetEffects timed container | Core add/replace behavior shared | Preserve active; inspect type enum only if needed |
| CombatFx hit flash | Hybrid helper confirmed; active named class absent | Trace active renderer/call sites before considering hook |
| CombatFx camera shake | Hybrid helper confirmed | Candidate only after camera lifecycle audit |
| FloatingText | Hybrid world-anchored text confirmed; active mapping unresolved | Do not call it missing yet |
| SkillVisualSystem | Large Hybrid-specific skill VFX pipeline | Reference only; no wholesale port |

Evidence:
- CONFIRMED: exact field inventories for both CharacterEffects classes; SheetEffects replacement behavior; Hybrid CombatFx hit/kill/flash/shake logic; FloatingText timing/actor anchoring; Hybrid SkillVisualSystem public render/cue APIs.
- UNRESOLVED: active obfuscated equivalents for FloatingText and CombatFx; active hit-flash/camera-shake insertion points; complete status-icon presentation; exact runtime visuals and performance.
- No Smali, assets, APK or gameplay state modified/tested.


## Active FloatingText renderer discovered under obfuscated name (2026-11-17)

This corrects the earlier unresolved classification of Hybrid `FloatingText`: the active project already contains a corresponding implementation. Its class source attribute is preserved as `FloatingText.java`, but its descriptor is obfuscated as `Le/a/d/x;`.

### Active implementation

- Class: `smali/e/a/d/x.smali`, 8,629 bytes, source attribute `FloatingText.java`.
- Constructor: `(int actorId, String text, float duration, Color color, float size, float riseSpeed)`.
- It records game time, computes expiry from duration, resolves the MapActor by actor ID, and stores a map-coordinate object.
- Draw recalculates the actor-relative anchor, applies a rising Y offset, centers text approximately using screen-height scaling and string length, then draws through the shared GameAssets BitmapFont.
- It preserves/restores font cache color and font scale around drawing.
- The active class removes the text when its expiry time is reached or its target actor is absent/destroyed.
- The active renderer manager is `Le/a/a/a;` (source mapping not independently recovered). It stores a list of `Le/a/d/x;` instances, draws them in a Batch pass, removes expired entries, and offsets new texts for the same actor to reduce overlap.
- The manager's add method checks existing texts for the same actor ID, calculates a vertical offset based on existing text positions, and then appends the new entry.
- Many active call sites in `Character.smali` and `SkillActions.smali` create these entries. This confirms FloatingText is actively integrated into damage/combat/gameplay feedback, not merely a dormant class.

### Comparison with Hybrid FloatingText

The active and Hybrid implementations share the core design: actor-ID anchoring, game-time expiry, rising world-space text, and shared BitmapFont rendering. The active implementation therefore already has the feature previously marked unresolved.

Hybrid's implementation stores a cached MapActor reference and a coordinate helper; the active class does likewise. The active renderer manager additionally shows explicit same-actor vertical offsetting to reduce overlap. No evidence from this pass justifies replacing or porting Hybrid FloatingText.

### Renderer descriptor clarification

The active named `net/fdgames/Render/GameLevelRenderer` is only a 1,264-byte stub with four methods; `playEffectOn(MapObject, EffectType, float)` is empty. It is not the main world renderer. The actual active rendering/update pipeline is implemented in obfuscated `Le/a/a/a;`, which owns the OrthographicCamera, particle arrays, world/render resources and FloatingText list.

The active `net/fdgames/Render/EffectType` is also only a stub with a single `CASTING` field. It must not be mistaken for the full Hybrid effect enum.

### CombatFx status refinement

- Active archive contains no `CombatFx` descriptor and no direct references to its methods.
- Hybrid's `GameLevelRenderer` invokes `CombatFx.restoreShake(camera)` during its render/update lifecycle; Hybrid `Character` and related combat paths invoke `CombatFx.onHit/onKill`.
- The active main renderer is obfuscated `Le/a/a/a;`, so the absence of a named `CombatFx` class is not proof that camera shake or hit tint is completely absent. No direct active equivalent was found in the focused search; a camera/render lifecycle trace is still required.
- Therefore CombatFx remains a candidate, while FloatingText is now classified as already implemented.

Evidence:
- CONFIRMED: active `Le/a/d/x` source attribute and constructor signature; actor/time/position/draw/expiry behavior; active `Le/a/a/a` list storage, drawing/removal and same-actor offset logic; active call sites in Character and SkillActions; active GameLevelRenderer stub; Hybrid CombatFx call references.
- INTERPRETATION: active `Le/a/d/x` is the direct obfuscated counterpart of Hybrid FloatingText based on source attribute and matching behavior.
- NOT VERIFIED: exact active camera shake/hit-flash behavior; whether all floating-text call sites are gameplay-reachable in every mode; runtime overlap/visual quality. No code, APK or device test performed.


## Main active renderer camera and combat-feedback audit (2026-11-18)

The exact active archive was rechecked (SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`). The main renderer is confirmed as `Le/a/a/a`, source attribute `GameLevelRenderer.java`, 86,919 bytes and 22 methods.

### Camera ownership and normal movement

Fields:
- `g`: OrthographicCamera.
- `o/p`: current/target map coordinates used by the camera-follow path.
- `f`: temporary Vector3 used by camera drag/translation.
- `m/n`: game-time markers used by renderer fade/transition handling.

The main render method `a(F)`:
- computes the target map coordinate from the selected player/party actor and current HUD mode;
- when not in the relevant free-camera mode, writes the camera position from the target coordinate;
- when free-camera mode is active, applies a HUD-provided horizontal offset and gradually changes zoom toward 0.75 using frame delta;
- clamps/adjusts zoom in separate HUD/desktop branches, then calls `OrthographicCamera.update()`;
- performs normal camera tracking and map-bound checks; no hit-triggered camera offset is present in this render method.

Public `a(int,int)` translates the camera by a relative offset after a map-bound check. Public `b(int,int)` computes and applies a drag displacement, also with a map-bound check. These are explicit navigation/drag operations, not a timed shake system.

A repository-wide case-insensitive search of active Smali for `shake`, `cameraShake`, `screenShake` and `trauma` returned no matches. The active renderer's 22 methods contain no stored shake amplitude/start/duration or restoration offset. This is strong evidence that the inspected active renderer does not implement Hybrid's CombatFx camera-shake model, though an unrelated effect could theoretically manipulate the camera through another route.

### Active renderer effects already present

The renderer owns:
- a pooled `MapParticleEffectPool.MapPooledEffect` collection;
- a pooled `SpriteEffect` collection;
- the `FloatingText` collection described in the previous section;
- the map lighting/render helper and ShapeRenderer.

The render method updates/draws particle effects and sprite effects, frees expired pooled effects, and draws map/actor content through the existing map renderer. Public helpers create particle effects by map coordinate or MapObject, create sprite effects by coordinate/name/duration, and add FloatingText.

This confirms that the active game already has a general particle/sprite effect pipeline. Hybrid CombatFx is not a replacement for that pipeline; it is an additional hit-feedback layer.

### Screen tint/fade is not the same as hit flash

The active renderer has an existing fade/transition path:
- private `g()` calculates a fade factor from game-time markers `m/n`;
- the render method applies a uniform grayscale/alpha Batch color based on this factor;
- level transition and player-death handling adjust renderer color/alpha and HUD state.

This is global scene/level fade behavior. It is not a per-character hit flash and should not be interpreted as one.

### CombatFx comparison status

- Camera shake: no equivalent found in the active main renderer or active Smali name search; Hybrid has a distinct timed shake model with explicit camera offset restoration.
- Per-character hit flash: not yet proven absent. The active renderer delegates map/actor drawing through existing helpers; a full trace of the actor sprite draw path is still required to rule out local tint/flash behavior.
- Existing particle and sprite effects: confirmed active; no need to port Hybrid's general effect pipeline.
- FloatingText: confirmed active counterpart at `Le/a/d/x`.

### Adaptation assessment

If a camera shake is selected later, implement it as a small independent helper around the active renderer's camera lifecycle. It must:
1. capture/restore camera position without accumulating offsets frame to frame;
2. run after normal camera tracking/drag and before camera matrices are consumed;
3. handle level transitions, camera replacement and early returns;
4. use a clearly defined clock (real time or game time) and stop cleanly when disabled;
5. never overwrite the active camera's normal target position.

Do not insert a Hybrid renderer or modify the existing particle/sprite effect collections for this purpose.

Evidence:
- CONFIRMED: active main renderer descriptor/source attribute/size/method count; camera fields and tracking/drag methods; render camera-follow/free-camera/zoom paths; particle and sprite effect collections and helper methods; global fade path; absence of shake-named symbols in active Smali.
- INTERPRETATION: active renderer currently lacks a dedicated camera-shake subsystem; Hybrid CombatFx would add a new visual effect rather than replace an existing active feature.
- NOT VERIFIED: per-character hit flash absence; runtime camera behavior during all HUD modes and level transitions; visual/performance impact. No source, assets, APK or gameplay state modified/tested.


## Active Character sprite draw path and HitFlash insertion-point audit (2026-11-18)

The active archive checksums were revalidated before tracing: active `smali.zip` SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`; Hybrid Smali SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

### Active sprite draw ownership

- `MapSprite` declares abstract `a(Batch)` and `a(float)` methods.
- `MapActor` remains abstract and does not implement the Batch draw method.
- The active concrete implementation is `Character.a(Batch)`, inherited by both `Final/NPC` and `Final/Player`.
- Thus NPCs and the player share one Character-level sprite drawing path. This is a narrow, common insertion point for per-character visual treatment, but it is also a high-traffic method and must be modified conservatively.

### Existing Character draw color behavior

The active `Character.a(Batch)`:
1. Draws selected/target-related markers in a separate branch.
2. Obtains the current scene tint from `Le/a/c/a.f()` and applies it to the Batch.
3. Applies global alpha from `GameAssets.b` when it is not 1.0.
4. Iterates the actor's `GameAssets.a` TextureRegion list and draws each region at the actor's calculated map position and size.
5. For the `t0()` condition, it temporarily applies a static semi-transparent black Color (RGBA 0,0,0,0.5) while drawing the sprite regions, then restores the scene tint after the loop.
6. Restores the scene tint when the method finishes.

The base `Character.t0()` returns false. `NPC.t0()` overrides it and returns `CharacterSheet.Y()`; Player does not override it in the inspected active source. This is an existing character-state tint path, not a damage flash.

### HitFlash conclusion and insertion-point caution

- The inspected active Character draw method has no damage timestamp, flash intensity, flash color, or per-hit animation state.
- Its existing Batch color operations are shared with scene tint, global alpha and the NPC-specific dark tint. A HitFlash implementation that simply overwrites Batch color would interfere with those states and could tint all subsequent actors if the prior color is not restored.
- A future implementation should compose the flash with the existing scene tint/alpha, apply it only around the target Character's sprite draw loop, and restore the exact previous Batch color/state even on exceptional or early-return paths.
- No active HitFlash helper or matching named field was found in the Character/NPC/Player draw path inspected. This supports (but does not absolutely prove globally) that Hybrid CombatFx adds a new per-hit sprite effect.

### Hybrid call-path note

Hybrid's `CombatFx.drawFlash` is a rendering helper that must be called around the target actor's sprite draw operation; it is not a standalone Stage overlay. Hybrid's hit/kill event hooks and renderer restore path coordinate the flash and camera shake. The active Character-level draw method is the most direct corresponding sprite path identified so far, but the exact safest hook point and the state-composition implementation still require a prototype-level review before any edit.

Evidence:
- CONFIRMED: active MapSprite abstract draw contract; MapActor abstract status; Character concrete draw implementation inherited by NPC/Player; existing scene tint/global alpha/NPC dark tint and color restoration; base and NPC t0 implementations.
- INTERPRETATION: active code has no per-hit flash in the inspected common Character draw path; Character draw is the narrowest shared insertion point for a future effect.
- NOT VERIFIED: every other actor class outside Character; all unusual draw exits under runtime conditions; visual compositing under all scene tint/global alpha states; runtime behavior. No source, APK or device test performed.


## Hybrid CombatFx hit-flash timing, damage hook and renderer integration audit (2026-11-18)

### Per-hit event source

Hybrid Character.smali calls CombatFx.onHit(target, attacker, damage, critical) from the SkillContactResolution processing path, only when resolved damage is positive. The call is immediately before CombatPassives.afterHitTaken(...) in the same positive-damage branch. The target is the current Character; the attacker is resolved from the source ID and may be null if it does not resolve to a Character.

onHit ignores disabled FX, null targets and non-positive damage. It increments the diagnostic hit counter and replaces the target's WeakHashMap entry with {startTime, intensity}. Ordinary hits use intensity 0.65; critical hits use 1.0. A new hit refreshes the flash rather than accumulating intensity.

### Flash duration and drawing

- The clock is elapsed wall-clock time from System.nanoTime(), normalized to seconds. It is independent of game-time scaling and pause state.
- Flash lifetime is 0.16 seconds. Intensity decays linearly to zero; expired entries are removed from the WeakHashMap when queried by the draw path.
- Character.smali calls CombatFx.drawFlash(batch, this, GameAssets.array, x, y, size, facingLeft) in the common Character sprite-rendering method. The helper redraws the same TextureRegions over the actor, rather than tinting a Stage/UI overlay.
- The helper snapshots the current Batch Shader, blend source/destination functions and Color. It attempts to obtain SkillVisualSystem.silhouetteShader(); if unavailable, it falls back to a lower-alpha blend-only treatment. It restores all three Batch properties on normal completion and in its catch-all exception path.
- With the silhouette Shader, the flash alpha multiplier is 0.85; without it, 0.45. The flash draw uses white RGB and computed alpha. Critical/ordinary distinction is represented by stored intensity.

### Camera shake integration

onHit also conditionally triggers camera shake:
- If the target is the Player, shake is triggered only when damage is at least 12% of the Player's maximum HP. Amplitude is min(7, damage * 30 / maxHP) + 3 and duration is 0.28 seconds.
- If the attacker is the Player and the hit is critical, it requests amplitude 2.5 for 0.16 seconds.
- A qualifying kill invokes CombatFx.onKill(NPC, true) from MobTactics; this requests amplitude 5 for 0.35 seconds.

The shake uses the same System.nanoTime()-based clock. Its envelope is quadratic decay ((1 - elapsed/duration)^2), with sinusoidal X and cosine Y offsets. The Y component is scaled to 0.7. The offset is also multiplied by camera zoom.

The renderer applies the offset to OrthographicCamera.position immediately before camera.update() and subtracts the same offset immediately afterward. This is designed to avoid accumulating positional drift in the camera's persistent position while retaining the shaken camera matrix for the current render pass. A larger new shake replaces a weaker remaining shake; a weaker request is ignored while a stronger envelope remains.

### Porting implications for the active mod

1. The Hybrid event hook is downstream of positive skill-contact damage resolution, not a generic animation callback. This avoids flashing on misses or zero-damage contacts.
2. The active mod's corresponding Character draw path is suitable for a narrow helper call, but its existing scene tint/global alpha/NPC dark tint must be preserved. Hybrid's draw helper snapshots Batch state; a port must additionally verify composition with the active renderer's current tint rather than blindly copying Hybrid's white RGB assignment.
3. Wall-clock timing means pause behavior will match Hybrid only if the active implementation also uses a monotonic real-time clock. Game-time timers would behave differently.
4. Camera shake and sprite flash are independent effects and should remain independently switchable/testable. Camera shake needs careful renderer placement and guaranteed offset restoration.
5. The Hybrid implementation is a reference, not a drop-in patch. Its classes, shader provider and call-site signatures must be checked against the active archive before any port.

Evidence:
- CONFIRMED: Hybrid CombatFx fields and methods; exact Character positive-damage callsite; exact common Character draw callsite; exact MobTactics kill callsite; renderer apply/update/restore sequence; numerical thresholds, intensities, durations and clock source.
- INTERPRETATION: camera matrix retains the temporary shake for the current render pass while the camera's stored position is restored; the implementation appears designed to avoid cumulative drift.
- NOT VERIFIED: whether every onKill caller/qualifying flag covers all intended kill cases; actual visual result and pause behavior on device; shader availability on all target devices; performance impact. No source, APK, assets or gameplay state modified/tested.


## Active HIT dispatch and aggregate HP-loss insertion point audit (2026-11-18)

### Active event chain

The active Character.smali has a two-stage event path:
1. `a(String;ILString;DamageData;)V` stores a non-null DamageData reference in `receivedDamage`, then delegates to `a(String;ILString;)V`.
2. The latter method dispatches the `HIT` event. It checks that `receivedDamage` exists, processes its `damages` list, and routes each Damage component through `Character.a(Damage;IZI)V`.

The per-component processing method calls `CharacterSheet.a(Damage;)I`. In CharacterSheet.smali, that method computes the damage after the applicable type/resistance/protection logic, calls `CharacterStats.a(I)V`, and returns the calculated amount. CharacterStats.a(I)V adds its argument to `missingHP`.

### Existing aggregate measurement

The HIT handler snapshots `CharacterStats.missingHP` before iterating the DamageData.damages list (Character.smali around lines 7294-7300). After the loop, it reads missingHP again and subtracts the earlier value (around lines 7358-7366). The resulting delta is passed to existing PassiveSchoolXP hooks, including onArcherySuccessfulHit, onFuryHit, onCleaveHit, onTwoHandedExpertHit and precision-related hooks.

This is an aggregate delta for the complete HIT event, rather than a per-Damage component result. It is therefore a stronger candidate for a once-per-hit visual event than inserting a call into Character.a(Damage;IZI)V, which can be invoked multiple times for one HIT.

### Candidate HitFlash hook and limits

- Candidate location: immediately after the aggregate missingHP delta is calculated at Character.smali around line 7362, before the existing PassiveSchoolXP calls.
- Candidate condition: positive aggregate delta only (`v13 > 0`). This avoids triggering on an event that did not increase missingHP.
- DamageData.critical is available in receivedDamage and is already read in the same handler for component processing. The attacker/source actor ID is the event's p2 parameter.
- The handler has an earlier invulnerability/vampire-related branch that clears receivedDamage and exits before the aggregate processing path; the candidate hook would not run on that early exit.
- This remains a candidate, not an approved implementation. Verify all paths that mutate missingHP during the HIT event, the meaning of the aggregate delta under healing/absorbs/overkill, and the source actor ID resolution before using it as the flash/shake input.

### Evidence and confidence

- CONFIRMED: overload storing DamageData and delegation; HIT event dispatch; DamageData list iteration; per-component call to Character.a(Damage;IZI)V; CharacterSheet.a(Damage;)I invoking CharacterStats.a(I)V; CharacterStats.a(I)V incrementing missingHP; before/after missingHP reads and subtraction; existing PassiveSchoolXP hooks consuming that delta.
- INTERPRETATION: the delta is the most suitable existing aggregate measure for one HIT event and is a stronger hook point than per-component damage processing.
- NOT VERIFIED: whether every mutation of missingHP during this event is exclusively damage; all special cases involving healing, overkill, shields or multi-target effects; complete source-ID resolution behavior; runtime behavior. No source, APK, assets or gameplay state modified/tested.


## Active missingHP mutation audit and HitFlash delta qualification (2026-11-18)

### Confirmed meaning of the aggregate delta

The active `CharacterStats.a(I)V` method performs `missingHP += argument` without clamping. The active `CharacterSheet.a(Damage;)I` method calculates the post-mitigation value for a Damage component and passes that value to `CharacterStats.a(I)V`. For physical damage (DamageType.b), the method applies the relevant armor/protection calculation and a minimum-damage rule; for other damage types it uses the type resistance path and projectile reduction before updating missingHP.

The HIT handler snapshots missingHP immediately before iterating `receivedDamage.damages`, processes the list, then calculates `afterMissingHP - beforeMissingHP`. Thus a positive delta is an increase in missing HP during the component-processing loop. It is not the raw incoming Damage.hp value and it already reflects the CharacterSheet mitigation calculation.

### Other missingHP mutation paths

A full active Smali reference scan found these additional mutation paths:
- `CharacterStats.d(I)V` subtracts from missingHP and clamps the result to zero. This is a recovery/healing-style operation.
- `CharacterSheet.q(I)V` directly assigns missingHP and caps it at 90% of the value returned by `CharacterSheet.B()`.
- `CharacterSheet` method `s(I)V` (verified from its body around lines 4355-4395) adds a calculated amount to missingHP when its condition is met; it is not called from the inspected HIT damage-component loop.
- Active `Character.smali` has a separate Vampire-weapon helper that reduces the attacker's missingHP by up to 5. It is called from the per-component damage-effect method, but targets the attacker resolved from the source ID, not the receiving Character in the normal attacker/target case.
- `Rules.SkillActions` directly increments missingHP for a special skill/effect path. This is outside the inspected HIT component loop.
- Constructor/load/save paths also assign or restore missingHP; these are not combat damage events.

The aggregate snapshot is taken after an earlier special branch in the HIT handler, and the delta is calculated immediately after the DamageData.damages loop, before the subsequent DamageData.procs loop. Consequently, later proc side effects are not included in this delta. The scan does not prove that every possible unusual self-damage/source-equals-target case is excluded.

### Updated recommendation

The post-loop aggregate delta remains the best current candidate for a once-per-HIT flash trigger, with a positive-delta guard. It represents the increase in missingHP caused during the normal damage-component processing, including mitigation, rather than a raw incoming damage field. However, it should not yet be described as a universal proof of successful hostile damage: source-less damage, self-damage, unusual DamageData composition and lethal-hit lifecycle still need explicit tracing. Critical state is available from `receivedDamage.critical` at this point; source ID is the HIT handler's `p2` argument and must be resolved/validated before camera-shake logic uses it.

Evidence:
- CONFIRMED: CharacterStats.a(I)V arithmetic; CharacterStats.d(I)V healing/clamp; CharacterSheet.a(Damage;)I damage mitigation and missingHP update; all active Smali references to missingHP; aggregate snapshot/delta location; proc processing occurs after the delta.
- INTERPRETATION: positive aggregate delta is a robust measure of missingHP increase during this HIT's Damage list and is preferable to raw Damage.hp.
- NOT VERIFIED: all special self-damage and source-less cases; whether all lethal-hit state transitions occur before or after the aggregate hook; device-level correlation with actual HP bars. No source, APK, assets or gameplay state modified/tested.


## Active NPC death transition, killer classification and reward lifecycle audit (2026-11-18)

### Central state transition

`MapActor.a(ActorState)` is the central state setter: it writes `state`, invokes `W()`, then checks whether the new state is `ActorState.DEAD`. The active mod already has a hook in this method: for an object that is an instance of `Final/NPC`, it calls `PassiveSchoolXP.onFuryNpcDeathObserved(NPC)` after the state field has been set to DEAD. This is a state-transition observation, not a killer attribution event.

`MapActor.E()` is the death-state transition helper. It checks `N()` and, when the actor is not already in a terminal state, calls the central state setter with DEAD and sets `movementBlocked = true`.

### Damage-to-death call chain

The active `Character.a(Damage;IZI)V` per-component damage handler calls the virtual `MapActor.E()` when its lethal-damage path determines that the receiving actor is no longer alive. For an NPC, virtual dispatch first enters `Final/NPC.E()` rather than immediately entering the base implementation.

`Final/NPC.E()` performs NPC death/reward processing. It handles regeneration/immortal/companion-spawn exceptions, updates AI state, clears conversation state, evaluates loot/reward conditions, and ultimately calls `MapActor.E()` via `invoke-super`. The base method then changes the actor state to DEAD through `MapActor.a(ActorState)`, where the existing PassiveSchoolXP death-observation hook runs.

Thus the sequence is: lethal damage component -> virtual MapActor.E() -> NPC.E() reward/death processing -> invoke-super MapActor.E() -> state setter writes DEAD -> PassiveSchoolXP death observer.

### Killer classification

The active Character class has a `killedByNPC` boolean. The per-component damage/death handling path resolves the source actor from the damage source ID (`p2`) through `GameLevel.b(sourceId)` and classifies the source. In the inspected branch, a resolved NPC whose `NPC.P()` returns true is treated as a non-NPC/party-side source for this flag; source ID 1 is also treated as the non-NPC case. Otherwise `killedByNPC` is set true. The flag is consumed by `Final/NPC.E()` when deciding whether normal NPC rewards should be processed, with `alwaysReward` as an exception.

This flag is a coarse reward-eligibility classification, not a durable record of the exact killer object. It does not preserve a killer reference or distinguish Player from companion for visual kill attribution. The source actor is available transiently during damage processing, but the death/reward handler primarily relies on the boolean.

### Consequences for HitFlash and CameraShake

- The central `MapActor.a(ActorState)` hook is already occupied by the existing Fury death observer. It is a useful exactly-once-ish state transition point for observing NPC death, but it cannot by itself decide whether Player, companion, another NPC or environment caused it.
- The per-component damage method knows the source ID and target at the time damage is applied. However, adding a kill effect there risks triggering before the full DamageData list and its aggregate missingHP delta have completed, and could be called more than once for a multi-component hit.
- The aggregate HIT delta remains the safer hit-flash trigger candidate. For kill camera shake, a robust design needs a transient source attribution captured during lethal damage and correlated with the later NPC death transition, with cleanup for nonlethal hits, repeated damage, respawn/recovery and source-less effects.
- Do not use `killedByNPC == false` as proof that the Player personally killed the NPC: the inspected classification includes a companion/party-side path and is designed for reward eligibility.

### Evidence and confidence

- CONFIRMED: MapActor state setter and existing PassiveSchoolXP hook; MapActor.E() base transition; Character per-component lethal path invoking MapActor.E(); NPC.E() override and its invoke-super ordering; `killedByNPC` field reads/writes; source ID resolution through GameLevel.b(int); NPC.P() classification check; NPC reward gate.
- INTERPRETATION: `killedByNPC` is a reward classification rather than a killer identity; the central DEAD setter is appropriate for observing death but not attributing it.
- NOT VERIFIED: exact semantic meaning of NPC.P() without deobfuscation/source cross-check; all source-less and periodic damage paths; all resurrection/respawn edge cases; whether the state setter can be entered by non-lethal scripted transitions. No source, APK, assets or gameplay state modified/tested.


## Active companion classification and non-character damage source audit (2026-11-18)

### Exact meaning of NPC.P()

The active `Final/NPC.P()` returns true only when both conditions hold:
1. The NPC has an AI object whose virtual `AI.b()` returns true.
2. `GameData.party.a(spawn_id, tag)` recognizes the NPC as a party member.

The base `AI.b()` implementation returns false. `CompanionAI.b()` overrides it and returns true. The Party lookup checks the active companion ID, hidden companion ID, and serialized follower entries (matching spawn ID and tag). Therefore `NPC.P()` is specifically a companion/party-member classification, not a generic NPC category.

This confirms the earlier reading of `killedByNPC`: when the source resolves to a companion recognized by `NPC.P()`, the death handler classifies it as party-side/non-hostile for reward eligibility. It still does not retain the exact killer identity.

### HIT producers: projectiles and traps

The active `Projectile` hit paths send the `HIT` message to the target actor using the projectile's `owner_id` as the sender ID. The projectile also tracks `AlreadyHit` to avoid repeatedly hitting the same actor in the relevant projectile path. If `owner_id == 0`, a separate delayed/ownerless branch exists; it must not be assumed to have a valid character attacker.

The active `Trap` hit path sends `HIT` with the trap's triggering actor ID (`p1`) as the sender. Its DamageData is constructed by the trap's `F()` helper. The trap may then apply a separate named effect to the triggering Character. Therefore trap damage can carry the triggering character as message source even though the damage originates from a trap; source ID alone does not necessarily mean the actor personally dealt the damage.

The message transport is generic: GameObject forwards message name, its own actor ID, target actor ID, optional data/float and DamageData to MessageRouter; MessageRouter resolves the target and dispatches the message. The receiving Character's `p2` source parameter is therefore the message sender ID.

### Implications for periodic and environmental damage

- Projectile damage usually has an owner ID, but owner ID 0 has a separate path. Source attribution must explicitly handle zero/unresolved IDs.
- Trap damage uses the triggering actor ID, so a future kill-attribution system should distinguish a trap-mediated HIT from a direct weapon/projectile hit if the visual design cares about that distinction.
- The inspected `DamageData` model contains damage components, proc effects, critical/surprised flags and weapon item ID, but no explicit origin-kind field. DamageData alone cannot distinguish trap, projectile, periodic effect or direct attack.
- This pass did not establish every periodic damage producer. MapEffect, status-effect and scripted damage callsites still need a complete producer-by-producer audit; no claim is made that all source-less or periodic cases are now covered.

### Updated design recommendation

For a future kill shake, do not persist only a boolean. Capture a short-lived attribution record at the actual lethal damage processing point, containing at minimum target NPC identity, resolved source actor ID (or explicit no-source marker), and origin category when known. Correlate it with the subsequent DEAD transition, then clear it on death completion or expiry. Trap and projectile paths demonstrate why source ID and origin category are separate concepts. Keep the existing reward flag and School XP death hook untouched.

Evidence:
- CONFIRMED: NPC.P() body; AI.b() base and CompanionAI override; Party active/hidden/follower matching; projectile HIT sender owner_id and ownerless branch; trap HIT sender p1 and DamageData factory; generic GameObject/MessageRouter sender-target forwarding; DamageData field inventory.
- INTERPRETATION: NPC.P() is a party-companion identity test; trap source ID represents the triggering actor, not necessarily the damage origin.
- NOT VERIFIED: exhaustive periodic/status-effect producer list; exact semantics of every projectile owner_id=0 path; all scripted deaths; runtime kill attribution for trap/periodic damage. No source, APK, assets or gameplay state modified/tested.


## Active MapEffect periodic damage and direct scripted damage paths (2026-11-18)

### MapEffect periodic damage

Active `Helpers/MapEffect` stores `owner_id`, damage amount/type, target list and `timeSinceLastDamage`. Its update method `a(FF)V` runs only when the effect has been drawn and is fully active. It accumulates the first float parameter into its relative state time, then checks whether `timeSinceLastDamage + 0.5 < p2` and whether configured damage is positive. It queries Characters intersecting the effect collision rectangle and filters candidates before applying damage.

For each eligible target it builds a new `DamageData` from the configured damage type and a randomized amount in the range from half the configured damage to the configured damage. Depending on global game flags, the amount can be multiplied by 1.2, multiplied by 0.6, or quartered for the glowing/undead interaction branch.

The critical source distinction is at the end of the target loop:
- If `owner_id > 0` and `GameLevel.d(owner_id)` resolves an object, the effect sends `HIT` to that owner object with target ID and DamageData. The normal message route can then deliver the HIT to the target Character.
- If the owner ID is zero/non-positive or cannot be resolved, the effect directly calls `target.Character.a(Damage;IZI)V` with the generated Damage component. This bypasses the Character HIT event's aggregate before/after missingHP measurement and its PassiveSchoolXP hit hooks.

`MapEffectEntity` supplies the caster ID to the MapEffect constructor as owner_id. A MapEffectEntity's message handler for incoming messages is empty, so the owner object is being used as the sender/relay identity for the outgoing HIT, not as a damage receiver. The static MapEffect manager `e/a/c/c.a(F)V` updates every MapEffect and supplies the current GameData time as the second argument.

### Direct scripted damage

A repository-wide search for calls to `Character.a(Damage;IZI)V` found 13 callsites. Besides the normal Character HIT handler and NPC/Player overrides, direct calls occur in MapEffect and in six consecutive ScriptedAction switch branches (around lines 4098-4280). Those ScriptedAction branches construct Damage objects of multiple DamageType enum values, obtain the current action actor from `CompanionItemUseContext.getTargetOrPlayer()`, resolve its GameObject ID, and apply the Damage directly to the selected Character. These are scripted/action damage paths, not the standard receivedDamage list dispatcher; they can therefore bypass the aggregate HIT delta and do not provide DamageData critical/proc metadata to that dispatcher.

The Character HIT handler itself also invokes `Character.a(Damage;IZI)V` for each component in its DamageData list and for certain proc-generated secondary damage components. Those are internal to the HIT handler and must not be mistaken for separate external periodic producers.

### HitFlash implications

- Hooking only after the aggregate HIT delta will cover normal message-based damage, including MapEffect instances with a resolvable positive owner ID, but it will miss ownerless/unresolved MapEffect damage and direct ScriptedAction damage.
- Hooking only `Character.a(Damage;IZI)V` would see those direct paths, but it is also called once per DamageData component and for secondary proc damage; a naïve hook can create duplicate flashes for one incoming hit.
- A robust design needs two distinct event entry strategies or a central per-target damage-application observer with deduplication/context. It must preserve the normal HIT aggregate hook for once-per-HIT metadata such as critical state and attacker attribution.
- The MapEffect interval is driven by the MapEffect manager's supplied game-time value, not by the CombatFx wall-clock timer. Repeated area damage can occur at intervals and should be treated as separate damage events.

Evidence:
- CONFIRMED: MapEffect constructor fields and caster-to-owner assignment; active/drawn gate; 0.5-second interval check; collision target query; randomized configured damage; global multipliers/quarter-damage branch; owner resolution and HIT dispatch; direct Character damage fallback; MapEffectEntity update/manager call; all 13 direct Character.a(Damage;IZI)V callsites; six ScriptedAction direct-damage branches and source actor resolution.
- INTERPRETATION: ownerless MapEffect and ScriptedAction direct damage bypass the aggregate HIT delta; central damage-method instrumentation would need deduplication to avoid component/proc duplicates.
- NOT VERIFIED: exhaustive MapEffect data row list and which live map effects are damaging in the current asset set; every possible damage producer outside the direct Character method call graph; device timing/visual behavior. No source, APK, assets or gameplay state modified/tested.
