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


## Mandatory AI preservation invariant: enemy potions

The active mod has a custom inventory-backed enemy potion system. Preserve it in every future AI integration.

Evidence in active Smali/rules:
- `mod/AIWrapper.smali`: parses per-spawn consumable stock, applies healing/mana potions, decrements stock, logs use, and enforces a 3-second cooldown.
- `NPC.smali`: `battleConsumables` and `lastConsumableUseTime`.
- `Spawn.smali` and `Rules.smali`: parse the `consumables` field from active `rules/bestiary.txt`.
- Six active bestiary entries currently have nonempty consumable definitions.
- Active `PatrollerAI.smali` calls `AIWrapper.tryUseConsumableWithCooldown(NPC)` on the combat state path.

Hybrid has no matching AIWrapper or consumable fields/data column. However, Hybrid `MobTactics.tick` has a separate generic one-time 30%-max-HP heal for humanoid tier-1+ enemies below 35% HP. This is not equivalent to the active potion inventory system and could cause duplicate healing if ported unchanged.

Before any AI port:
- Retain active AIWrapper + its callsite and all Spawn/NPC data semantics.
- Exclude or adapt Hybrid's generic potion branch to avoid double healing.
- Ensure tactical early returns do not bypass the active potion call.
- Re-check exact current source signatures before implementation.

The active `MobBrain.onCombatTick(NPC)` hook currently returns false and may be useful for future integration, but it lacks the AI/target arguments of Hybrid `MobTactics.tick`; do not assume it is a drop-in hook.


## Deeper call-flow findings

### Enemy champions, enhancement, and cards

Hybrid spawn pipeline:
1. `MonsterSpawn` may call `MobQuirks.directChampion(originalSpawnId, playerLevel)`.
2. Direct champion selection is a 1-in-100 roll, then filters static source→variant mappings by player-level bounds and destination spawn existence.
3. `MobAbilities.ensure(NPC)` creates shared enhancement state in `CharacterEffects.mob`, excluding summoned NPCs, companions, and non-hostile NPCs.
4. It determines family/tier and abilities; ordinary eligible mobs can separately receive one of seven affix values. Direct champions are excluded from that random affix path.
5. It calls `MobQuirks.setUp`, `Nemesis.setUp`, and `WorldAnswer.setUp`.
6. `MobAbilities.onFightTick` announces and pumps queued cards. `MobIntro.consider` creates unseen information keys, checks settings/display conditions, and shows or queues a card. `MobIntroDialog` renders the UI.
7. The Mob state has separate champion, affix, Nemesis, quirk, family, and tier fields. Champion, affix-elite, and Nemesis are distinct.

Hybrid enemy AI flow:
- `PatrollerAI.update`: MobAbilities.onFightTick → tactical profile logic → MobAbilities.combatTick → MobTactics.tick → original combat action if not consumed.
- MobAbilities and MobQuirks also hook damage offense/defense/on-hit/XP; Nemesis tracks hits, engagement, escape, death, player death and area transitions.
- These systems share MobAbilities$Mob state and are coupled; avoid treating them as independent class copies.

### Companion AI

Hybrid `CompanionAI` invokes `CompanionBrain` at dodge, target selection, combat/skill selection, engagement, and idle decision points. CompanionBrain is part of the decision pipeline, with role assignment, threat scoring, rescue, taunt, stuck recovery, repositioning and backstab logic. A future port should diff the active CompanionAI method-by-method, not replace it wholesale.

### Active AI integration rule

The active PatrollerAI is project-specific and significantly different from Hybrid. It contains the active potion call plus MobBrain hooks. Do not replace it with Hybrid PatrollerAI. Any future integration must preserve the active potion hook before tactical early returns and remove/adapt Hybrid's generic one-time potion-like heal to prevent duplicate healing.


## Further traced features

### Armor sets
- Hybrid `rules/item_sets.txt`: 34 sets, 162 distinct item IDs; all define 2/3-piece tiers, 19 have 5-piece tiers and 6 have 4-piece tiers; all have signature effects.
- Hybrid recalculates bonuses from `CharacterInventory.applySetBonuses()`; `ItemSets.collect()` counts worn pieces and tier tokens; `SetEffects` applies special effects to combat/stat calculations.
- Active rules have no item_sets.txt. Active ItemSets is stubbed; its nested ItemSet lacks Hybrid fields (id, bonus, fx, fxParams, tierPieces, tierTokens). Active GrimoireGearV5 already calls the stubs, so a partial UI scaffold exists. Active CharacterInventory has no set recalculation hook and SetEffects is absent.
- All 162 Hybrid set item IDs exist in active items.txt. Item 313 has a name mismatch: Hybrid "Conjurer Robes", active "Conjurer Pantaloons". Resolve before importing data.

### Dungeon trials
- Called through `Nemesis.tick()` from the player update path.
- Requires indoor non-house map and at least six living hostile NPCs; excludes summons and companions.
- Tracks per-area state and progress; normal completion is 90% of initial hostiles cleared. Has family-category and speed trial variants, failure/declined/completed states, and a paused reward dialog.
- Rewards are boons affecting max HP, armor, attack speed, crit, movement speed and outgoing damage. This is a dungeon challenge loop, not proof of a procedural random dungeon event generator.

### Blood Moon
- Five-day cycle, event night 21:00–05:00, outdoors only.
- Enemy damage ×1.25; kill XP ×1.5 rounded.
- On qualifying kills: boss 5 shards, miniboss 3, strong enemy level 10+ gives 1 or 2, ordinary enemy level 12+ has 25% chance for 1. Summoned, NPC and weak-monster cases excluded.
- Shard item is ID 8870 / 0x22A6 ("Blood Shard") in Hybrid items.txt; this ID is absent from active items.txt. Port requires item/icon/localization dependencies as well as event hooks.
- Event updates once per second; hooks player update, CharacterSheet damage, NPC XP/kill, and renderer ambient tint.

## Static porting complexity estimates
- Armor sets: medium/high; item IDs align, but runtime and effect engine are missing/stubbed.
- Champion/enemy cards: high; shared enhancement state and multiple spawn/combat/damage/persistence/UI hooks.
- Enemy AI: high; merge into active PatrollerAI and preserve AIWrapper consumables; remove/adapt Hybrid generic heal.
- CompanionBrain: high; multiple decision branches.
- DungeonTrials: high; mob family, persistence, UI, dialog and stat dependencies.
- Blood Moon: medium/high; event hooks plus new shard item and assets.


## Latest research checkpoint (2026-11-17, continuation)

Read the latest additions in `HYBRID_RESEARCH.md` before continuing. The journal now includes:

- Full catalog of 39 named Mob Quirks (IDs 1–39), localized meanings, central Smali hook routing, and several directly confirmed numerical modifiers.
- Confirmation that CompanionAI exists in both active and Hybrid. The active main update method is obfuscated `a(int)` (374 lines); Hybrid `update(int)` is 697 lines and adds explicit CompanionBrain calls for dodge, target selection, combat, skills, engagement and idle. Do not replace the active state machine wholesale.
- WorldEvents runtime comparison: both versions load `data/world/event_locations.txt` and `data/world/events.txt`, and expose matching method shapes under different names. The runtime subsystem is already present in active; compare the active world data before considering changes.
- Armor-set tier token grammar, all direct total fields, all 34 signature-effect descriptions, and SetEffects hook distribution.
- Blood Shard icon key confirmed: Hybrid item ID 8870 references `blood_shard`, and `graphics/items.pack` contains a region with the exact same key.
- Resource filename search is not sufficient to establish missing icons/cards: atlas regions and runtime texture lookup must be inspected.

Current unresolved work:
1. Complete branch-level CompanionAI comparison only if a specific tactical behavior is selected.
2. Compare active world event data with Hybrid's 17 event records and 38 location records.
3. Inspect MobIntroDialog texture/portrait selection and the purpose of `ui/intro/intro_1..11.png`.
4. Search for additional dungeon-specific triggers beyond DungeonTrials.
5. Finish active-resource comparison for Blood Shard and enemy cards when the active graphics/UI archives are available.
6. No porting or code edits are authorized yet.

Important preservation invariant remains unchanged: active enemy AI must retain AIWrapper, per-NPC consumable inventory/counts, healing/mana thresholds, 3-second cooldown, logging, bestiary data and the PatrollerAI callsite. Hybrid MobTactics' generic one-time heal must not be added unchanged.


## Latest research update (2026-11-17)

- Dungeon-specific scan found no second dedicated dungeon-room event manager in the supplied Hybrid Smali. `DungeonTrials` is the only dedicated dungeon challenge subsystem identified. General `SpawnTables` are spawn-selection infrastructure, not evidence of room events. This negative finding does not cover map scripts/quests or unprovided assets.
- Hybrid world data contains 17 `world/events.txt` records and 38 `world/event_locations.txt` records. Active Smali contains matching WorldEvents/DynamicEvent/WorldEvent/EventLocation classes and method shapes, but active world data was not present in the Smali-only comparison archive.
- MobIntro portrait source is the NPC's own `Spawn.spriteName` animation (IDLE/LD first frame), trimmed and cached as `data/sprites/<spriteName>.png`; it is not a separate champion portrait set.
- Hybrid `ui/strings/strings.txt` contains MobIntro, affix, quirk and mob-stat strings with Russian translations. The role of `ui/intro/intro_1..11.png` is still unverified.
- Active Smali lacks named DungeonTrials/MobIntro/MobIntroDialog/CardFx classes; this does not prove there are no obfuscated equivalents.
- Continue: compare active world data when supplied; inspect map/quest scripting for dungeon events; map MobIntro CardFx and intro images; compare active graphics/UI archives for required assets.


Additional verification:
- `ui/intro/intro_1.png` to `intro_11.png` are general game-intro stage images, loaded by `GameAssets.loadIntro()` with `INTRO_1`...`INTRO_11` text keys. They are not MobIntro card assets.
- Hybrid world events are 17 named monster-sighting rows, including dragons, lich, manticore, minotaur, hill giant, troll, skeleton and ursan encounters; some have secondary spawn groups. They are separate from dungeon trials.


## Scope change: armor sets paused

Do not continue auditing or porting Hybrid armor sets for now. Revisit only after ItemManager is complete/stable and the equipment-upgrade system is implemented. Keep the previously collected armor findings as historical reference, not an active workstream.

## Latest focus: Champions, Nemesis, dungeon/bounty data

- Direct champion spawn variants, random elite affixes and persistent Nemesis are three distinct layers.
- MobAbilities$Mob is the shared per-NPC runtime state for champion/affix/family/tier/quirks/abilities and combat tracking.
- Nemesis persists global variables through Settings; tracks identity, rank, adaptation, kills, escapes, flee count and learned move. Rank is capped at 5 in the inspected progression paths.
- Nemesis can schedule an area-entry ambush: inspected chance 35%, delay 4–10 game-time units, cancelled if the player leaves the area or the game is paused when it should trigger.
- Nemesis death resets the active Nemesis state, increments slain count and can reward gold plus trophy item ID 0x2288.
- Quest archive scan found no generic random dungeon-event scripts. Two quest tables merely describe dungeon sequences. Bounty variation tables contain 18 Ilmara and 55 Varsilia records, all rarity C, with named targets, spawn groups, locations and level bounds. Indoor location descriptors include cave/tomb/castle rooms.
- Map scripts and the runtime consumer of bounty variations are not included in the supplied archive; avoid claiming procedural dungeon events until those are inspected.
- Preserve active enemy potion AI (AIWrapper) exactly; do not import Hybrid's generic potion-heal branch.

Next:
1. Inspect the full MobIntro card queue/state lifecycle and CardFx dependencies.
2. Trace direct champion replacement and bounty variation consumers through the runtime call graph.
3. Search map scripts / map data for scripted dungeon triggers when those archives are available.
4. Compare active world event data when the current active world archive is supplied.
5. Armor sets remain paused until ItemManager and equipment upgrades are complete.


## Enemy card lifecycle detail

- MobIntro only considers hostile NPCs and only queues a card when at least one discovery key is new.
- Discovery keys are per champion spawn ID, affix ID, quirk key and carrier trait; seen flags are GameVariables keys GL_mobintro_*.
- The normal card queue stores NPC unique actor IDs, deduplicates them and revalidates actor existence/alive state/new keys when pumped.
- Display is gated on HUD/stage availability, no conversation, HUD mode 0, living player and no visible Window actor.
- Nemesis card has a separate pending slot and priority over the normal queue; it uses Nemesis.story().
- Opening a card pauses gameplay and records discovery keys. UI depends on MobIntroDialog plus CardFx Backdrop/AuraImage/Swarm and GameHud integration.
- Armor sets remain out of scope until ItemManager and equipment upgrades are complete.


## Latest input: Hybrid TMX map archive (2026-11-17)

Archive `tmx_EK_Hybrid.zip` inspected:
- 137 TMX maps, 82 TSX tilesets, 101 PNG assets.
- SHA-256: `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`.

Key finding: the previous assumption that Hybrid WorldEvents were only overworld encounters was incorrect. The 38 unique `event_location` IDs in TMX markers match all 38 records in `world/event_locations.txt`; the marker set includes dungeon interiors (caves, tombs, mausoleum, abbey). The 17 world event definitions can select these indoor locations. Runtime verified in GameScreen -> MonsterSpawn.setEventLocation -> DynamicEvent -> GameData.updateDynamicEvents. At event spawn points, MonsterSpawn replaces the marker's ordinary spawn with the event's primary spawn and can instantiate secondary spawn IDs.

Separate TMX triggers (99 total) handle local scripted progression/ambushes. Trigger actions include StartConversation, SetVariable, ItemActivate and four NPCSpawn actions. Verified examples: D9 crypt ambush, I3 Ark ambush, E9 outlaw encounter, H10 mine Teram spawn, tomb trap activations. This is distinct from DynamicEvent and ordinary SpawnTables.

No separate random-room event director identified. Dungeon events exist through DynamicEvent anchor points and quest/map triggers.

Armor-set research is paused per user instruction until ItemManager is complete and equipment upgrades are implemented. Do not continue armor-set audit for now.

Next research:
1. Deeply classify dungeon TMX spawn/trigger conditions and identify reusable scripted encounter patterns.
2. Compare active-map data when supplied; current active snapshot has no TMX archive.
3. Continue Champions/Nemesis/MobIntro analysis and keep AIWrapper consumable preservation invariant.
4. Do not edit active Smali or port code without a fresh target archive and explicit selection.


## TMX audit update (2026-11-17)

Archive `tmx_EK_Hybrid.zip` SHA-256: `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`; 137 TMX, 82 TSX, 101 PNG.

Map object counts: 4,856 spawn, 465 traps, 450 mapitems, 100 secret doors, 99 triggers, 196 transitions, 143 staticNPC. Spawn data: 1,093 spawntable references across 24 table IDs; 504 conditional spawns; 318 quest_spawn markers (81 value 1, 237 value 2); 333 respawn fields; 161 unique_tag fields. 40 DynamicEvent anchors use 38 unique IDs and match all 38 Hybrid world event-location records.

Trigger commands are mainly dialogue/state: 79 StartConversation, 52 SetVariable; only 4 NPCSpawn trigger actions. Examples include D9 crypt and I3 Ark ambushes, E9 outlaw group, and H10 mine Teram. Trap objects use only spikes (373) and bear (92). Interactive mapitems include 179 grates, 71 bridges, 55 energy barriers, 50 levers, and 49 barriers; conditional activation/deactivation controls environmental mechanisms.

Updated model: dungeon content uses DynamicEvent anchors, conditional map spawns/spawn tables, a small number of scripted trigger encounters, quest-controlled mapitems, and the separate DungeonTrials system. No universal random-room event director found in the supplied archive scope.

Next: inspect Hybrid Smali handlers for the TMX trigger/action/condition properties, trace SpawnTable selection and respawn lifecycle, and inspect conversation scripts for combat encounters not explicitly represented by NPCSpawn triggers. Compare active map data only when its archive is supplied. Armor-set audit remains paused until ItemManager and equipment upgrades are complete.


## Hybrid TMX runtime trace update (2026-11-17)

Verified in Hybrid Smali:
- `GameScreen` loads TMX spawn objects and resolves `spawntable` through `SpawnTables.pickEntry`.
- Optional `spawnChance` is a 1–100 roll; selected entry is converted into `MonsterSpawn`.
- Map spawn properties `conditions`, `wander`, `faction`, `facing`, `tag`, `quest_location + quest_spawn`, `event_location + event_spawn`, and `unique_tag` are passed into the spawn model.
- SpawnTableEntry selection filters by player level, rarity, and ConditionsSet; rarity falls back ULTRA_RARE → RARE → UNCOMMON → COMMON.
- Spawn-table records support secondary and tertiary spawn lists placed at random free coordinates near the primary spawn, plus optional conversation triggers.
- ActionsSet parses and executes ScriptedAction actions, including NPCSpawn; MapItem has separate conditions_activate/conditions_deactivate handling.
- The map archive has no conversation text resources, so dialogue-driven encounter creation remains unenumerated. No active TMX archive has been supplied for comparison.

Next: inspect SpawnData/MonsterSpawn lifecycle, respawn and quest-spawn handling; trace DynamicEvent's event_location/event_spawn handoff; inspect conversation resources if supplied. Preserve armor-set pause until ItemManager and equipment upgrades are complete.


Further verified MonsterSpawn behavior:
- `quest_location + quest_spawn` resolves an active DynamicQuest. Item quests create a GUARDIAN; bounty quest marker 1 selects the primary variation target and marker 2 selects its secondary spawn ID. Bounty targets use a `DQ_<id>` tag.
- DynamicEvent anchor objects are placeholders: `MonsterSpawn.spawn()` resolves the active event by location and replaces the placeholder spawn ID with the event's primary spawn ID and event name.
- `respawnForQuest()` is a separate dynamic-quest target lifecycle hook; it destroys existing NPCs tied to the spawner and sends a SPAWN message. Do not conflate it with the map object's numeric `respawn` property.


## TMX/Spawn lifecycle deep-dive (2026-11-17)

- TMX archive inventory: 137 maps, 4,856 spawn objects, 24 distinct SpawnTable names, 340 fixed spawn IDs, 80 quest-location IDs, 38 event-location IDs across 40 placements.
- SpawnTableEntry.matches() checks inclusive player-level range, exact rarity, and evaluates the entry's SpawnData conditions. Empty rarity buckets fall back ULTRA_RARE → RARE → UNCOMMON → COMMON.
- DynamicEvent update runs from GameData.advanceTime(): remove expired events, roll 1..100, require player level >=11, fewer than two events, and roll <=3; duplicate/location conflicts are retried/rejected. Duration is 4..8 × 1080 game-time units.
- Event anchor MonsterSpawn replaces its placeholder ID with the active event primary ID and instantiates secondary IDs around it (random offsets -50..+50), copying the primary faction array.
- Quest markers: item quest spawner becomes Guardian; bounty quest marker 1 is primary target, marker 2 is secondary spawn; bounty target receives DQ_<id> tag. QuestBoardWindow calls GameMap.refreshSpawns(), which invokes MonsterSpawn.respawnForQuest().
- DirectChampion call is in ordinary/default MonsterSpawn spawn path after rollRareVariant. Active DynamicEvent and active bounty branches bypass that call; item quests do not reach it either. This does not prove MobAbilities' separate elite setup is excluded.
- TMX Trigger.tryActivate() checks cooldown, evaluates ConditionsSet, then executes ActionsSet. GameMap.isOnActiveTrigger() calls it when player's 32x32 probe overlaps trigger bounds. The 99 triggers contain 79 StartConversation, 52 SetVariable, 7 ItemActivate, and only 4 NPCSpawn actions (plus minor commands).
- Numeric TMX respawn is passed to NPC.setRespawnTime(); scheduler semantics remain to be traced.
- No active map/world-data comparison, code edits, build, or runtime test performed.


- Numeric TMX `respawn` is a delayed MessageRouter message in GameLevel game-time units. On expiry, MonsterSpawn checks follower presence and the original spawn ConditionsSet, then marks the new NPC as respawned. Respawned NPCs give 1/10 XP and no normal loot.
- DynamicQuest refresh uses immediate `SPAWN` messages and is separate from numeric respawn.


### DynamicEvent / Nemesis persistence findings (2026-11-17)

- DynamicEvent list and all event fields are saved through SaveGameData -> GameData -> custom Helpers.Json. That serializer includes private fields and excludes only static/transient/synthetic fields. This is statically verified, not runtime-tested.
- DynamicEvent update runs from GameData.advanceTime() on a 45-game-time-unit hourly check. Generation: hero level >=11, active count <2, 3% roll per check. Lifetime: 4–8 game days (random 4..8 * 1080 units).
- Death of the primary event NPC removes the event by event location and awards extra XP = NPC level * 100. Secondary NPCs do not carry the primary event marker in the inspected spawn branch.
- Nemesis persistent values are stored in Settings.gameVariables, namespaced by a hash of player name + randomSkillSeed, and written to data/saves/global.sav by Settings.save(). Keys: id/rank/adapt/kills/fled/escaped/move/next/slain.
- Pending ambush fields (ambushAt, ambushArea, lastArea, lastAmbusher, lastAmbusherArea) are static runtime fields, not saved. Persisted next cooldown survives, but a pending scheduled ambush can be lost on process restart. Static-code inference only.
- CharacterEffects.mob is transient. The MobAbilities$Mob runtime object and its timers/cooldowns/pending ability/damage-by-type counters are not directly serialized. MobAbilities.ensure rebuilds it; stableRoll is deterministic from spawn/map/unique ID/position/key when those inputs are unchanged. Nemesis global state and rank-based setup are restored separately.
- No runtime save/reload test has been performed.

Next:
1. Inspect whether any lifecycle hook reschedules a lost pending Nemesis ambush after load/area entry.
2. Trace MobAbilities.ensure call timing after loading a saved map and identify which transient Mob state is intentionally reconstructed vs lost.
3. Inspect DynamicEvent loot-seed flow and whether primary/secondary group death ordering changes event cleanup.
4. Continue Champion/Nemesis behavior analysis without modifying active AI or its potion logic.


## Continuation update (2026-11-17): respawn queue and event loot

New verified findings:
- Pending timed NPC `RESPAWN` messages are saved in `SaveGameData.queue` and restored by `Serializer.loadGame()` via `MessageRouter.setList()`, except the map-recovery branch where queue restoration is skipped.
- `NPC.update()` calls `MobAbilities.ensure()` for living NPCs after load. The transient Mob model is rebuilt; stableRoll-driven affix/quirk/item setup is reproducible for unchanged identity inputs.
- `skillEagerness` is an exception: it is freshly randomized during Mob model reconstruction (0.80–1.30), and `AISkillUsage` consumes it. Runtime cooldown/pending/damage-sample fields are also reset.
- DynamicEvent `lootseed` seeds `GameData.lastRoll` only for the primary event NPC's item-loot table rolls. Gold loot follows a separate random path.
- Only eventSpawn=1 receives `eventSpawnLocation`. Primary death removes the event and awards extra XP; secondary deaths do not. If the primary dies first, surviving secondary NPCs remain without the event record/seed.
- Archive hashes for the supplied Hybrid Smali/TMX/quests/rules/world sources are recorded in the research journal.

Next:
1. Inspect the map-recovery branch to determine what happens to pending MessageRouter queue entries when level data is rejected.
2. Trace whether Nemesis encounter adaptation is applied to future NPCs and distinguish persisted adaptation from transient current-fight damage sampling.
3. Inspect WorldAnswer/loot interactions for primary event NPCs and champions, without changing active AI or potion logic.
4. Keep armor-set research deferred until ItemManager and equipment upgrades are complete.


## Porting complexity and Nemesis update (2026-11-17)

Project-specific complexity estimates (1–10; engineering judgement, not measured time):
- WorldEvents content 3/10; runtime changes 4/10. Active project already contains matching runtime class/method shapes, but active data still needs comparison.
- TMX scripted encounters 6/10.
- SpawnTables 6/10.
- Direct Champion variants 6/10.
- Elite affixes/MobAbilities foundation 8/10.
- Mob Quirks 9/10.
- Nemesis 9/10.
- Enemy Cards/MobIntro 8/10.
- CompanionBrain 9/10.
- DungeonTrials 8/10.
- Full Hybrid enemy AI replacement 10/10 and not recommended because it risks the active AIWrapper consumable system.

Nemesis findings:
- Champion damage sample accumulates only positive HP damage by type from Player/companions; the largest damage bucket becomes the persisted adaptation.
- Nemesis reduces matching damage by 40%.
- A champion can become Nemesis after death, a Desert-quirk escape, hero death with a recent champion nearby, or hero leaving an area while a sufficiently healthy champion is still engaged.
- Existing Nemesis rank rises on each recorded encounter up to 5. Rank applies learned quirks, +15 percentage points Mob HP per rank, and a bounded NPC level increase.
- kills, fled, and escaped are separate counters. On Nemesis death, reward gold is rank*400 + (kills+fled)*150, plus item ID 0x2288 if defined; slain increments.
- Nemesis therefore depends on champion registry, MobAbilities, MobQuirks, MobTactics, Player lifecycle, Settings global save, MobIntro, DungeonTrials and item/localization data. It is a late-stage, high-risk port, not a standalone boss feature.

Next:
1. Inspect exact call order around MobQuirks desert/death and MobTactics onDeath to ensure encounter counters are not double-counted.
2. Trace all MobAbilities hooks into active-equivalent damage/AI paths before assigning a safe integration design.
3. Continue WorldAnswer and MobIntro dependencies.
4. Keep armor sets deferred until ItemManager and equipment upgrades are complete.
5. Preserve active AIWrapper potion logic; no AI replacement.


Latest call-order verification:
- Desert is checked by MobQuirks.fightTick() below 25% HP but above 0 HP. For a live Nemesis, the branch is allowed only for the matching spawn ID and rank < 5.
- Desert returns stolen gold as ground loot, calls Nemesis.escaped(), dismisses minions, vanishes and marks the NPC destroyed. It does not enter normal MobTactics.onDeath(); no double rank increment was found in this call path.
- Normal MobTactics.onDeath() order: Nemesis.onDeath -> MobQuirks.avenge -> TraitGrowth.onDeath -> WorldAnswer.onDeath (deathHandled guard) -> MobQuirks.onDeath.
- remember(..., false) records fled and dominant damage adaptation; escaped() records a separate escaped counter and does not update damage adaptation.
- MobAbilities integration footprint: 42 external mob() references across at least 12 classes and 11 ensure() call sites. Its defense and combatTick paths orchestrate several other systems, confirming that a wholesale port is high risk.

Next:
1. Continue mapping WorldAnswer setup/tick/onHit/onDeath and its persistent versus transient fields.
2. Map exact MobIntro discovery state and how it exposes Nemesis rank/adaptation.
3. Compare active target hooks only after reopening the current active Smali archive; the previous active snapshot is a reference, not a substitute for the next implementation target.


WorldAnswer follow-up:
- Hybrid has a separate adaptive enemy scaling/equipment subsystem called WorldAnswer.
- It derives player power from hero level plus a gear bonus (capped at +4) calculated through ItemPowers.worn(), awake(), and factor().
- It can adjust NPC spawn levels, HP/damage, elite chance and control-effect tenacity based on difficulty and player power.
- Selected hostile NPCs can carry an ItemPowers item; its Power.rules are converted into a Mob boon and the item may drop on death.
- WorldAnswer is ~89.5 KB Smali; ItemPowers is ~602.4 KB. WorldAnswer is estimated 9/10 for faithful port because of its dependency on ItemPowers, MobAbilities, spawn/level calculation, damage/message/loot/localization and difficulty hooks.
- This is not ItemSets/armor sets. Keep implementation deferred until ItemManager and equipment-upgrade architecture are complete; research can continue without porting.

Next:
1. Trace WorldAnswer's player-power cache invalidation after equipment changes and level changes.
2. Map its enemy-level/HP/damage hooks to exact MonsterSpawn, CharacterSheet and damage call sites.
3. Inspect MobIntro display of carried items/boons and whether discovery is saved.
4. Keep AIWrapper potion logic unchanged.


Latest WorldAnswer/MobIntro findings:
- WorldAnswer.powerBonus() caches the worn-ItemPowers gear bonus for <2 game-time units while hero level is unchanged. Equipment changes are not part of the cache key. A refresh() method resets the cache, but no direct caller was found in supplied Hybrid Smali.
- MobIntro discovery flags GL_mobintro_<key> live in GameData.gameVariables and persist with the character save. Keys separately cover champion spawn IDs, affixes, quirks and generic carriers.
- MobIntro ordinary queue and pending Nemesis NPC are static runtime state, not saved. Nemesis cards have priority over the ordinary NPC queue.
- show()/showNemesis() mark discovery flags before constructing/showing the card. A process interruption/UI construction failure in that interval could mark a card seen without it being viewed (static-code risk only).
- MobIntro entries draw carried item and boon descriptions from WorldAnswer; Nemesis cards draw rank/adaptation/counters/story from Nemesis. Card UI therefore depends on MobQuirks, WorldAnswer and Nemesis data.
- Continue mapping active target hooks only against a freshly reopened active Smali archive before any implementation.

Next:
1. Inspect WorldAnswer powerBonus cache callers and the timing of item/equipment updates.
2. Map WorldAnswer level/HP/damage hooks to the exact Hybrid NPC and CharacterSheet callsites.
3. Finish MobIntroDialog/CardFx asset and state dependencies.
4. Keep implementation deferred for WorldAnswer/ItemPowers until equipment-upgrade architecture is finalized; keep armor sets deferred too.


## Hybrid UI visual research (2026-11-17)

The owner wants the newer Hybrid window style considered for the active mod. Treat visual design as a separate research/adaptation layer, not as permission to replace original UI or gameplay systems.

Source archive: `ui_EK_Hybrid.zip`, 13,302,646 bytes, 172 ZIP entries / 166 files, SHA-256 `a23dbced460a2a06246cf894e938712f98d9b0a59df19b8400300dba45648ff6`.

Confirmed asset groups:
- Shared LibGDX Scene2D skins: `uiskin.json`, `uiskin_ru.json`, desktop variants, atlas and texture. These define reusable window/dialog/button/label/scroll/list/progress styles and a restrained brown/orange/green/blue palette.
- Grimoire: `paperbg.png`, `book/book_atlas.png`, book-specific body/bold/italic/title fonts. `GrimoireArtV5.smali` also references `ruslan_display64.fnt`, which is absent from the supplied UI archive and must be located.
- Skill tree: ornate dark `skill_tree/tree_background.png` and `unlock_atlas.png`, loaded by `SkillTreeArtV5.smali`. Study as visual inspiration for Perks only; do not replace active Skills/Schools.
- Enemy cards: `MobIntroDialog` uses GameAssets animation frames from the NPC spawn sprite, plus `CardFx` Backdrop/AuraImage/Swarm effects. It is not a standalone static portrait panel.
- Dungeon Trials: dedicated `DungeonDialog` and DUNGEON_* localized strings.
- Russian strings for enemy cards, Nemesis and dungeon trials exist in `ui/strings/strings.txt`.

Important: the shared skin alone does not reproduce the full Hybrid visual style. The appearance combines generic skin styles, dedicated textures/atlases/fonts, and custom per-window drawing. Complete window adaptation also requires runtime data, localization, graphics/animation assets and lifecycle wiring.

No UI code/assets have been copied or modified. Current active UI/resource compatibility has not yet been revalidated. See the detailed section in `HYBRID_RESEARCH.md`.


## UI owner preference and next research direction (2026-11-17)

The active mod's Grimoire overall appearance is accepted. Do not redesign or replace it. The Properties tab is the only currently identified Grimoire area for a future targeted correction; its exact issues are not yet specified, so do not infer changes.

Continue researching Hybrid UI as a reusable style/toolkit for new mod windows:
- Scene2D table-based layout patterns;
- shared title/section/label/button styles;
- localized font-role mappings (Immortal vs Tahoma);
- reusable item header/details/resistance subpanels;
- scrollable faction/stats/set information windows.

Inspected examples: FactionWindow, SetsWindow, TraitsPanel, TraitPointsWindow, ItemDetailsPanel, ItemHeaderPanel, DamageResistancePanel and StatsWindow. These are composition references only. Do not port their gameplay data models without separate approval and compatibility checks. In particular, defer ItemSets gameplay integration until ItemManager and equipment-upgrade architecture are complete, and do not replace active Skills/Schools with Hybrid trait progression.


## UI research continuation: Quest Journal, Quick Slots and Stats (2026-11-17)

Read-only findings from Hybrid Smali/UI archives:
- `QuestJournalWindow`: filterable scrollable view; filters In Progress, Completed, Rumors and Town Hall quests; reads Quests, DynamicQuest, Rumors, DynamicEvent and GameData. Russian localization keys are present.
- `QuickSlotWindow`: modal, non-movable selection window with five ItemSlotImage cells. It uses InventoryWindow as the item-selection surface and delegates assignment to Player.setQuickSlot(); refresh reads Player quick-slot state. This is an important ownership-boundary precedent, not proof that Hybrid's five-slot APIs fit the active custom quickbar.
- `StatsWindow`: rebuilds a scrollable table from CharacterSheet, inventory/effects, GameStats, Quests and Fame; uses createRow helpers and embeds DamageResistancePanel.

Architecture lesson: UI should capture user intent, call the subsystem that owns state, then refresh from authoritative data. Do not create duplicate item/quickbar state inside UI. No active source comparison or code edits were performed. Detailed call-path notes are in HYBRID_RESEARCH.md.


## UI lifecycle and shared effects (2026-11-17)

Hybrid UI lifecycle findings from Smali:
- GameHud is a singleton owning a Scene2D Stage. GameScreen installs an InputMultiplexer with desktop GestureDetector first (desktop only), then HUD Stage, then GameScreen.
- GameHud.draw() calls WindowFx.tick(stage) before stage.draw(). GameScreen.render() calls GameHud.handleControllerInput().
- GameHud.uiScale is initialized as min(screenHeight/720, screenWidth/1280). applyScale() and refreshLayout() account for Settings control size/offsets, safe areas, controller presence and control visibility.
- GameScreen.resize(int,int) is empty in the inspected class; explicit refreshLayout paths are used. Do not assume a normal resize callback refreshes all UI.
- WindowFx provides shared entrance animation for newly visible top-level Window actors and button-press feedback. MobIntroDialog, DungeonDialog and TraitDialog are excluded because they own custom presentation. Animation uses System.nanoTime().
- Static analysis only: no runtime performance or stability claims.

For active adaptation, preserve the accepted Grimoire and avoid global UI hooks. Build any shared visual effects for new windows first, after checking the current active Stage/input/resize paths. Full details are in HYBRID_RESEARCH.md.


## UI component and asset-lifecycle findings (2026-11-17)

Hybrid component findings:
- `ControllerImageButton`: Scene2D ImageButton with hover listener, disabled tint, desktop keyboard hint from Settings.keyboardConfig.interact, and blink animation driven by game time.
- `ItemSlotImage`: custom Image renderer with NinePatch slot background, selected/unusable tint, item icon, quantity/price/controller hints. `setItem(itemId)` resolves Rules item and Assets icon; it is a view, not the owner of inventory identity.
- `Puppet`: creates UI animation frames from an AnimationSet and sprite sheet, crops transparent bounds using Pixmap, mirrors missing facings and caches by spriteName with a backing Texture identity check. Cached regions depend on the source animation texture lifetime.
- `GameAssets.own(Disposable)` registers common resources; `disposeAll()` disposes and clears them, unloads animation sets, intro stages, slash animation and sounds, and clears skill VFX/animation caches. `loadDrawable(path)` creates a new Texture each call, so callers should consider duplicate loads and ownership.

Important future design constraints:
- Keep item InstanceId/ownership in ItemManager, not in UI Image/Drawable objects.
- Distinguish global shared texture ownership from per-window resources.
- Document whether each animation uses game time or wall-clock time.
- These are Hybrid-only findings; active signatures/lifetimes require a fresh target archive before adaptation.
- No code or resources were ported. Full notes are in HYBRID_RESEARCH.md.


## Asset infrastructure follow-up (2026-11-17)

Hybrid-only findings:
- Assets.getIcon() searches V3 skill icons, V3 skill animation first frame, items, activables, skills, random skills, flags, UI icons, plants and projectiles in that order.
- getUiIcon() checks only UI icons; on miss it logs and creates a region from getUiTexture(). getUiTexture() checks data/ui/<key>.png in AssetManager, otherwise falls back to the first male portrait texture. Do not copy this fallback without checking active source.
- Graphics archive atlas groups: activables, flags, items, map thumbnails, map items, plants, random skill icons, skill icons V3, skills and UI icons, with secondary pages and portraits.
- AnimationSet loads sprite sheets through AssetManager; loadSpriteTexture() calls finishLoading(), which can block. AnimationSet unloads through AssetManager.unload().
- CardFx lazily creates 4x4 white, 16x16 radial dot and 128x128 vignette textures, disposes Pixmaps, and releases cached textures via disposeResources(). It also supplies Scene2D animation actions.
- Keep separate ownership paths: AssetManager textures, GameAssets.own()/disposeAll() common resources, and CardFx static textures. TextureRegion references must not outlive their texture. Avoid synchronous sprite loading from draw/update paths.

Hybrid evidence only; active resources must be checked before adaptation. Full details are in HYBRID_RESEARCH.md.


## Dungeon Trials continuation checkpoint (2026-11-19)

Current active Smali baseline: `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`. The archive contains 4,936 entries, all under `smali/`; it has no rules, world, Spawn, or other data files.

### Family classifier
- Hybrid `MobAbilities.familyOf(Spawn)` normalizes `spawn_ID`, `attributes`, and `spriteName` with English lowercase and checks them in a significant ordered sequence; `characterclass` is also used to distinguish caster/rogue cases.
- Active `Spawn` has all four required fields, and active `Rules.d(String)` provides the Spawn lookup.
- The Hybrid detailed-family-to-four-boon grouping has already been mapped in Volume 4.
- Actual active per-Spawn parity remains unverified because the current active upload contains Smali only. Hybrid's supplied rules archive also lacks the actual Spawn definitions; the world archive has spawn tables, not the complete Spawn records.

### Family damage / HIT
- Preferred insertion boundary: active central `Character` HIT receiver, not the low-level recursive damage method.
- Exact active `GameObject.a(String,int,DamageData)V` census: 15 direct callsites.
- Confirmed proc-like Player-attributed secondary events requiring suppression or a carried event marker: Mage Barrier retaliation Shock and `MyMod.stormStrike`.
- Sacred Fire sends two independent intended skill-damage packets, the second only to Undead. Do not suppress it merely because it is a second packet.
- Active `DamageData` has no Hybrid `setProc` equivalent. Do not repurpose `Damage.projectile` or `DamageData.procs`.

### UI arbitration
- Hybrid `MobIntro.canShow()` requires Stage availability, no conversation, HUD mode zero, living Player, and no visible top-level Window on the Stage.
- Active Stage path: `GameHud.getStage() -> Le/a/d/y.J() -> Le/a/d/y.a() -> Stage`.
- Active conversation window `Le/a/d/p`, `InfoDialogBase`, and `HelpDialog` all inherit Scene2D `Window` (directly or via `Dialog`), so a Stage actor scan for visible attached Window instances covers these.
- Active Player inherits `MapActor.N()Z`, which is exactly DEAD or DISABLED.
- The active equivalent of Hybrid HUD mode-zero is not yet identified. Do not substitute a generic pause check.

### Next research steps
1. Inspect active HUD mode/input state transitions to resolve the missing mode-zero condition.
2. Obtain the active rules/world data archive containing actual Spawn definitions; compare per-NPC classifier results against Hybrid.
3. Define a non-invasive event marker or narrowly scoped suppression for Mage Barrier and `stormStrike`.
4. Decide and document Sacred Fire packet scaling before implementation.
5. Keep this branch research-only until the user explicitly requests implementation. Never claim build/test success without actual build/runtime evidence.

Detailed evidence and method-level notes: `HYBRID_RESEARCH_4.md`.


## Dungeon Trials UI gate update (2026-11-19, follow-up)

The active HUD mode blocker is resolved.

- Active HUD singleton: `Le/a/d/y.J()`.
- Stage getter: `Le/a/d/y.a()Stage`.
- Current HUD mode getter: `Le/a/d/y.p()I`, which returns instance field `a`.
- HUD mode field `a` is initialized to zero; `c(I)V` changes the mode and updates actor visibility. Thus the active equivalent of Hybrid `GameHud.getMode() == 0` is `Le/a/d/y.J().p() == 0`.
- Player alive/disabled gate: `Player.N() == false`, inherited from `MapActor.N()`; true means exactly DEAD or DISABLED.
- Dialog/conversation gate: scan `Stage.getActors()` for visible attached `Window` instances. Active `ConversationWindow` and active `Dialog` classes inherit Window.

The complete Hybrid presentation gate now has active-side API equivalents. Research only; no code was changed or tested.


## Family classifier data reference update (2026-11-19)

A separate ENB reference bestiary was retrieved from `knightdx91-alt/Exiled-kingdoms` at commit `dd2c5a93dc454c0c4581137b9117e72cda4c9196`:
- ENB `recovered_mods/enb/assets/assets/data/rules/bestiary.txt`: 559 records, blob SHA `e97c3acd103769d3637d800655d98b6211146896`.
- Base counterpart: 419 records, blob SHA `a07c52bdbd9f7f0375abae53b1973f53a9c19739`.
- ENB has 140 additional IDs, none removed; 8 shared records change a classifier input, and only `stormknight_captain` changes boon category (People → Monsters) after adding `[toxic_elemental]`.

Applying the exact Hybrid classifier to those 559 reference records gives: Undead 75, Beasts 76, People 298, Monsters 110. This is reference data, not verified active-game data. The current active Smali archive contains no assets, so exact active parity still requires the active build's `assets/data/rules/bestiary.txt`.

Important order/substr behavior: `vorator` matches the earlier `rat` substring and becomes VERMIN; `dragon_priest` becomes DRAGON before its goblin tag is checked; `hellhound` becomes FIRE through the elemental tag; demonic spider/wolf IDs become DEMON. Preserve these quirks for strict Hybrid parity unless design changes are explicitly requested.

Detailed audit: `HYBRID_RESEARCH_4.md`.


## Proc tagging feasibility update (2026-11-19)

Active zero-delay HIT dispatch is synchronous:
- `GameObject.a(String,int,DamageData)` supplies delay `0.0f`.
- `MessageRouter` directly invokes the receiver for zero delay.
- The same DamageData reference is stored in `Character.receivedDamage` and consumed in the central HIT branch.

This makes a helper-owned identity marker feasible without changing the original DamageData class:
- mark the exact DamageData object before the secondary send;
- consume the marker once at the central HIT receiver and skip only the family multiplier;
- clear after send as a fallback if no receiver was found.

Mage Barrier retaliation is **not** excluded by Hybrid: its fresh DamageData does not set `setProc`, so Player-originated reflection against an NPC remains eligible for the family boon. `MyMod.stormStrike` is active-only and has no verified Hybrid counterpart; suppressing it is a user design choice. Sacred Fire's Undead-only second packet and Cleave extra hits are intentional skill damage, not to be blanket-suppressed. Trap/MapEffect are not blanket-excluded because Player-owned events can satisfy Hybrid's visible predicate.

Design is research-only, not implemented or runtime-tested. Full evidence: `HYBRID_RESEARCH_4.md`.


## Per-component family damage boundary (2026-11-19)

Hybrid `SetEffects.modifyIncoming()` calls `DungeonTrials.outgoing()` once per positive `Damage` component after checking `DamageData.setProc`. It does not multiply the aggregate HIT once.

Active equivalent: the outer loop in `Character.a(String,int,String)` that iterates `receivedDamage.damages` and calls `Character.a(Damage,senderId,...)`. Insert a family helper immediately before each per-component damage call. Do not put the multiplier inside the recursive low-level Damage method.

The proc identity marker must remain available for every component in the same DamageData and be cleared after synchronous sender dispatch returns.

Detailed method evidence: `HYBRID_RESEARCH_4.md`. Research only, not implemented or tested.


## Family eligibility / NONE fallback (2026-11-19)

Hybrid `MobAbilities.ensure()` initializes `Mob.family = NONE`, then assigns a classified family only if the NPC is not summoned, not a companion, and hostile to Player. `NPC.update()` calls ensure for living NPCs. `DungeonTrials.outgoing()` does not check `Mob.hostile`; `Family.NONE` falls through to boon index 9, whose key is `monsters`. Thus initialized summoned, companion, non-hostile, and missing-Spawn NPCs can receive the Monsters boon. This is confirmed Hybrid behavior; do not silently change it.

Active equivalents: `NPC.summoned`; full companion predicate `NPC.P()Z` (uses `AI.b()` and `Party.a(spawn_id,tag)`); `GameObject.i()Z` is hostile-to-Player using faction code 100. `NPC.I0()Z` only checks CompanionAI and is not the full companion predicate.

A possible timing difference remains: Hybrid `MobAbilities.mob(sheet)` returns null before ensure initialization; an active on-demand helper would classify immediately. No runtime validation yet.


## Register-safe family hook checkpoint (2026-11-19)

Active `Character.a(String,int,String)V` is currently `.locals 14`. In its outer `:cond_39` DamageData loop, `v0` is the current Damage, `p2` is sender ID, `v13` is already used to copy sender ID, and `v5` is unused within the component-loop region. A helper call can use `{p0, v13, v0, v5}` after loading `receivedDamage` into v5 and copying p2 into v13, before the critical/non-critical branch. All physical registers remain v0-v15; no locals increase is required. Recheck against the exact current archive before any edit.

Active `Rules.d(String)Spawn` linearly scans the Spawn array, so cache family category by normalized Spawn ID in the helper.

Research only; no code changed or built.


## Correction: DamageData proc phase (2026-11-19)

The active low-level `Character.a(Damage,...)` method is not recursively self-calling. However, the central HIT handler calls it in two separate phases:
1. Original `receivedDamage.damages` components.
2. Later `receivedDamage.procs` DamageEffect processing.

Hybrid `SetEffects.modifyIncoming()` is invoked for each original `DamageData.damages` component in `Character.receiveDamage()`; the later `DamageData.procs` effects are processed separately. Thus the family helper must stay in the active outer `:cond_39` loop over `receivedDamage.damages` only, before the critical/non-critical branch. Do not hook the shared low-level Damage method or the later proc loop.

This supersedes earlier "recursive child damage" wording. Detailed evidence: `HYBRID_RESEARCH_4.md`.


## Current active baselines (2026-11-19)

Latest available Smali:
- `smali(20261119-083834).zip`
- SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`
- 4,937 entries / 4,720 Smali files.
- Compared with the previous `smali.zip`, only one debug helper was added and three Grimoire UI files changed. Dungeon Trials audit-critical files (Character, NPC, GameObject, Spawn, Rules, HUD singleton, DamageData, MyMod) are byte-identical, so prior method-level findings remain valid.

Latest available rules archive:
- `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.
- `rules/bestiary.txt`: 607 Spawn records.
- Standalone `bestiary(2).txt` is byte-identical; SHA-256 `0f27ec1c812c6c6f0bb2c779751bdcce27aae3fd8533a2196b2ad0604a39a6e5`.
- Active Rules parser maps TSV columns 0/2/9/11 to Spawn fields `spawn_ID`, `characterclass`, `attributes`, `spriteName`.

Exact Hybrid classifier on active records: Undead 80, Beasts 84, People 322, Monsters 121.
Compared with GitHub ENB reference (559 rows), active rules have 48 additional IDs, 28 shared records with changed classifier inputs, and one four-way category change: `familiar_2`, Beasts → Monsters due corrected `[shock_elemental]`.

The GitHub ENB reference is not authoritative for current active data. `rules(8).zip` is the latest available rules archive (2026-11-16); no newer rules archive was found. If APK assets changed after that date, those changes are not represented.

Detailed method/data audit: `HYBRID_RESEARCH_4.md`.
