# Cold Start: Hybrid Mod Research

Last updated: 2026-11-17.
Current state: first-pass inventory and active-project comparison completed; no port has been started.

## Purpose

Continue the isolated research of the Hybrid mod for the Exiled Kingdoms Android mod project. Hybrid is based on the original Exiled Kingdoms version. The objective is to inventory its modifications, explain them briefly, and port only features explicitly selected by the project owner.

## Repository

- GitHub: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod
- Branch: main
- Research journal: [HYBRID_RESEARCH.md](HYBRID_RESEARCH.md)

## Start here

1. Read this file.
2. Read `HYBRID_RESEARCH.md` in full.
3. The seven Hybrid archives are recorded in the journal with SHA-256 and structure. If the user uploads replacements, calculate fresh hashes and treat them as new snapshots.
4. Review the first-pass findings, especially the Hybrid V5 skill engine and Hero Grimoire divergence.
5. Do not port anything until the project owner names the feature(s) to port.

## Key known context

The project owner confirms that the Hero Grimoire in the active mod originated from Hybrid. Direct comparison shows that current Grimoire classes have diverged from the Hybrid versions. Do not assume the current grimoire is a byte-identical copy.

## Active comparison bases

At the time of the first-pass comparison:
- Smali: `smali(20261117-044445).zip`, SHA-256 `ba88953d179f5b6e37980cc89bf252a437253ece5ea6bebbd8d470c8dcdbb3de`.
- Rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.

These are comparison snapshots, not a permanent compatibility guarantee. Before any code edit, inspect the latest user-provided target Smali archive and calculate its SHA-256.

## Comparison rules

- Search the current Project files for active Smali, rules, UI, graphics, quest, and world archives whenever comparison data is needed.
- Never silently substitute historical archives or GitHub reference sources for the current project source.
- The project's deobfuscation and decompiled GitHub repositories are reference material only. Verify every relevant signature against the exact target archive.
- Use Python for archive inspection and Smali analysis.
- Prefer new helper classes and narrow hooks when porting. Minimize changes to original classes.
- Keep patches limited to newly added or modified files.

## Scope separation

Hybrid research is its own workstream. Do not merge its notes into ItemManager, School XP, dungeon-generation, or other subsystem documentation. Cross-reference those systems only when a concrete dependency is found.

## Known limitations of supplied material

- Conversation, music, and sound folders were not supplied.
- Quest files are available, but complete dialogue branching cannot be studied until the conversation data is supplied.
- No APK build or runtime test has been performed as part of this research.

## Reporting

For each selected feature, record:
- What it changes and the player-visible effect.
- Relevant files/classes/resources.
- Call path and hooks, where traceable.
- Dependencies and assumptions.
- Differences from the active mod.
- Porting complexity and compatibility risks.
- Evidence level and unresolved questions.

Never claim an APK build or runtime test unless actually performed.


## Owner-selected research focus (2026-11-17)

The project owner is interested in:
- Armor sets.
- Enemy AI and companion AI.
- Dungeon events/challenges.
- Champion enemies.
- Enemy cards and enemy enhancement.
- World events such as Blood Moon.

Skill System V5 is only a reference for future Perks design. Do not replace or redesign the active Skills/Schools system.

## Confirmed first-pass feature map

Hybrid code inspected:
- Armor sets: `Rules/ItemSets`, `Rules/SetEffects`, `CharacterInventory.applySetBonuses()`, and `rules/item_sets.txt`. Data-driven sets count equipped pieces and activate tiered bonuses and optional full-set signatures.
- Companion AI: `Rules/CompanionBrain` assigns roles and handles target selection, rescue, threat evaluation, tactical spacing and skill use. Roles include Guardian, Healer, Skirmisher and Archer.
- Enemy AI: `Rules/MobTactics` contains flanking/backstab, ranged/tactical classification, safe movement, weakest-target selection, fear and threat evaluation.
- Dungeon trials: `Rules/DungeonTrials` and `UI/DungeonDialog`. A dungeon check requires a non-outdoor, non-house map and at least six hostiles. Offers are stateful, pause gameplay, and can grant boons. This does not yet prove a general random dungeon-event generator exists.
- Champions/enhancement: `Rules/MobAbilities`, `Rules/MobQuirks`, `Rules/Nemesis`. Champion, affix-elite and Nemesis are distinct concepts. Seven affix types are defined; named champions map to quirk arrays; direct champion spawn selection includes a 1-in-100 roll with source/level eligibility.
- Enemy cards: `Rules/MobIntro` and `UI/MobIntroDialog`. Cards summarize affixes, quirks, weaknesses, carried items and champion/Nemesis information, with seen-key and display gating.
- Blood Moon: `Rules/BloodMoon`. Five-day cycle; event night 21:00–05:00; outdoors only; enemy damage ×1.25; kill XP ×1.5; conditional shard drops; ambient tint and localized rise/fall announcements.
- Overworld events: `GameWorld/WorldEvents` plus `world/events.txt` and `world/event_locations.txt`. These are rarity- and level-filtered named monster sightings at mapped locations, not dungeon events.

## Active-project comparison cautions

Comparison base:
- `smali(20261117-044445).zip`, SHA-256 `ba88953d179f5b6e37980cc89bf252a437253ece5ea6bebbd8d470c8dcdbb3de`.
- `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.

Findings:
- Active `Rules/ItemSets.smali` is a placeholder (empty list / false / zero results); active `rules(8).zip` has no `rules/item_sets.txt`.
- Active `BonusSet.smali` is a separate aggregate bonus class, not Hybrid's set engine.
- Active archive contains `GameEntities/AI/CompanionAI.smali`, but no named `Rules/CompanionBrain`; the active CompanionAI is smaller, but size alone does not prove missing behavior.
- Active archive contains `GameWorld/WorldEvents.smali`; compare implementation before attributing it to Hybrid.
- No matching named descriptors for `BloodMoon`, `DungeonTrials`, `MobAbilities`, `MobQuirks`, `MobTactics`, `Nemesis`, `MobIntro`, or `MobIntroDialog` were found. This is descriptor-level evidence only, not proof that equivalent behavior is absent from obfuscated or differently named code.

## Next steps

1. Diff shared AI/world-event/monster-spawn/inventory classes.
2. Trace full call paths and dependencies for each selected feature.
3. Search for additional dungeon-specific event systems.
4. Map champion quirks and affixes to exact behavior and localization.
5. Produce porting complexity/dependency estimates. No port until explicitly selected.
