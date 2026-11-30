# Hermes cold-start audit — Part 3

Production wiring, memory and evolution (passes 67–95)

Split from the original cold-start on 2026-11-30. Research notes only; hypotheses are not confirmed findings or implementation decisions.

## Pass 67: production SimCore save/load wiring

Production SaveWorkflowRules → SaveLoad117. Save sequence: prepare/record roots; bounded area/faction/evolution memory (version 4 core payload, CRC/length, 64KB max, current area prioritized); adaptation; simulation metadata; personal NPC memory; encode/write. MemorySystemHooks.onSaveGame facade is a stale stub, not the production persistence path. Load: validate; install/reset HERMES; install simulation metadata; activate saved area; install level/respawn if needed; restore actors/items/tiles/presentation; load HERMES memory (v3 JSON or v4 core; malformed optional memory clears it but main save continues); adaptation; clean variables/heal/effects; duplicate NPC ID repair; then restore personal memories (or clear on migration/invalid). Personal memory stores current-map NPC records by runtime ID+spawn_id and map schema. Duplicate ID repair keeps first NPC list entry and reallocates only later duplicates; save dedup also keeps first. Source audit only; no patch/build/game test.


## Pass 68: EnemyMemory intelligence initialization gap

NPC constructor initializes enemyMemory with `new EnemyMemory(2)` for every NPC. CoreSave83 defaults also use level2 if memory missing. Spawn-specific intelligence (`EnemyIntelligence.getIntelligenceLevel`/`Hermes116.intelligence`) exists and is used for tactical decisions, but production call-site scan found no calls to legacy `NPCMemoryIntegration.attachMemoryToNPC()` or `HermesEvents.observe()`; Hermes116.observe() only creates memory if null, which normal NPC constructor prevents. Thus personal-memory intelligence/observation TTL/retention remain level2 for normal NPCs unless explicit mutation/restore changes it (none found). Tactical intelligence remains spawn-specific separately. Required synthetic test per spawn family. No patch/build/game test.


## Pass 69: real-death event wiring

NpcDeathRules50.die() invokes Hermes116.memoryDeath only in real-death branch (`!companionSpawn && !regenTriggered && !immortal`), after AI-dead/follower unlink/conversation clear and before rewards/baseDie. Recovery branch sets DISABLED and schedules RECOVER, with no Hermes death event. Production memoryDeath: HermesEncounter.casualty, group/area recordDeath, HermesCore87 evolution death record. Legacy MemorySystemHooks.recordDeath is not production callsite. Group casualty has death-ID dedup; memoryDeath itself lacks explicit top-level latch, so duplicate invocation guard still needs lifecycle verification. No patch/build/game test.


## Pass 70: evolution spawn eligibility and hook timing

MonsterSpawnCore89 completes quest/event/rare-uncommon/direct-champion selection then computes `ordinary`; direct champion replacement disables it. allowsHermes requires no conversation, marker tag empty or auto-tag, no unique_tag, no quest/event location, alwaysReward=false, and natural faction (no override or exact definition faction). Hermes116.prepareSpawn(base, ordinary) is pre-NPC-constructor and may replace copied Spawn only for ordinary eligible evolution; marker identity stays base/selected variant. applyModifiers occurs post-construction after spawn-level override, before later assembly. Secondary event children use New109.creature and skip evolution/modifiers; Party companion restore is separate. Source audit only; no patch/build/game test.


## Pass 71: load-time memory modifier provenance gap

SaveLoad117.loadMemory refreshes modifiers on every current-level NPC. HermesCore87.applyModifiers checks catalog eligibility, companion and Npc.fixed. fixed rejects non-auto tag, unique_tag, eventSpawnLocation, alwaysReward, and only checks marker eligibility when spawnerID resolves to a MonsterSpawn. spawnerID=0 therefore bypasses marker eligibility. Secondary event children created by New109.creature do not inherit primary marker spawner/tag/eventSpawnLocation/unique_tag; independent temporary summons use short hex auto-tags, spawnerID=0, and are not CompanionAI. They may receive memory-intelligence modifier during save-load refresh despite being excluded from ordinary primary spawn path. Consequence is memory-intelligence only: applyModifiers currently adjusts EnemyMemory level; evolution replacement and alert armor are pre-spawn-only. Required synthetic regression by origin class. No patch/build/game test.


## Pass 72: session actor-node retention risk

Core State54_HermesSession87 stores `deaths` and `applied` as strong HashSet<WorldNode54> under session root; only resetSession clears them, no area-unload pruning found. applyModifiers adds every eligible actor node; recordDeath adds before hostility check. Nodes removed from area can remain strongly reachable with their components, potentially growing over long sessions. Legacy DynamicSpawnSystem facade uses weak-backed sets, so this is a retention change. Required multi-area spawn/death/transition heap test; potential weak identity sets or pruning. No patch/build/game test.


## Pass 73: per-area core cache also preserves personal NPC memory

Clarification to pass 67: full save writes current-map personal memories to GameVariables, but per-area cache has its own path. Serializer.saveCurrentLevel() resets AI for non-companions (does not clear enemyMemory), then CoreSave83.encodeLevel(level) writes the level root/core component graph atomically. State54_GameEntities_Final_NPC.enemyMemory is non-transient core field and its node/observations are included in level-cache core payload. Thus per-area NPC memory can persist across area transitions via cache; current-map personal section is supplementary. Core cache decode only applies level-2 defaults when memory node is absent/null. Source audit only; no live transition test.


## Pass 74: area-cache restore misses HERMES modifier refresh

Serializer.loadLevelData() CoreSave83.decodeLevel → GameLevelData.loadInstance → fixDuplicateIds; no HERMES refresh. Source call-site scan found only SaveLoad117.loadMemory full-save-load path refreshes current NPCs. applyModifiers currently changes EnemyMemory intelligence (spawn intelligence + area alert + unlocked variant boost), not combat stats. Cached actors retain old memory level if alert/evolution changes while away; new spawns get current spawn-time modifier. Required synthetic/transition test to decide intended one-time spawn vs missing refresh. No patch/build/game test.


## Pass 75: squad groupKey collision/area-scope risk

Hermes116.groupKey is only `f<primaryFaction>_s<spawnerID>`; no map, spawn_ID, tag or origin. spawnerID0 collapses same-faction secondary event children, independent summons, reconstructed followers and unbound NPCs into one group. Positive marker IDs are area-local, so same faction + marker ID on different maps can collide while session-static SquadKnowledge survives transitions (no level-unload clear found; only load/new-game reset). Member/death sets use area-local runtime IDs, so cross-map actor ID reuse can dedup unrelated actors/casualties and corrupt counts/threat/PATROL_WIPED triggers. Propagation throttle also keyed by group. Required synthetic cases. No patch/build/game test.


## Pass 76: stale squad ID sets after same-area reset

SquadKnowledge.memberIds/deathIds are integer runtime uniqueID sets. registerMember increments only when add succeeds; recordCasualty returns false for duplicate ID. GameLevelData IDs reset to 1 on fresh area reset/reconstruction, while Hermes116.squads session table is not cleared by area unload/reset (only load/new-game reset). If same groupKey is reused, actor IDs may repeat and old membership/death IDs suppress events for new lifecycle. Marker IDs may differ by construction order, so conditional. Test same-area reset/reconstruct; generation-qualified IDs, clear/rebase group sets on reset, or lifecycle-aware membership. No patch/build/game test.


## Pass 77: personal memory restore overwrites load-time modifier refresh

Load order: SaveLoad117.loadMemory restores area/faction/evolution and refreshes current NPCs; later after heal/effects and fixDuplicateIds, restorePersonal decodes full EnemyMemory (including intelligence level) and replaces memory nodes for matched runtime ID+spawn records. Thus refresh result is overwritten for matched records; unmatched/omitted records retain refreshed/default state. Usually saved snapshot values should match if settings/catalog unchanged, but changed tuning/variant boosts between save/load won't be recalculated for matched NPCs. Source audit only; no patch/build/game test.


## Pass 78: observation event coverage

Production wired: HERO_SPOTTED/HERO_WOUNDED (witness propagation), HERO_ATTACKING/FIRE/POISON/MELEE/RANGED (damage), HERO_DEFENDING (damage/cast), HERO_CASTING, HERO_HEALING, HERO_USING_SUMMON, HERO_RETREATING (player-pattern inference), ALLY_KILLED/LEADER_KILLED/SHAMAN_KILLED (real death/group), CORPSES_FOUND. Corpse discovery requires same primary faction dead/disabled, not destroy, unseen runtime ID, Manhattan≤192 and LOS; records personal observation if memory, area alert +0.18 capped, standard doctrine→investigate, STRONG area rumor at corpse coords.

Declared but no production Hermes116 observation creation callsites found: BLOOD_TRAIL, SUSPICIOUS_NOISE, PATROL_MISSING, COMPANION_SPOTTED/CASTING/HEALING, ALLY_FLEEING, AMBUSH_FAILED, TRAP_TRIGGERED (trap skill events exist but do not create Hermes memory). Inventory, not automatically a bug. No patch/build/game test.


## Pass 79: SquadKnowledge persistence boundary

SaveLoad117 memory snapshot saves AreaMemory, FactionMemory and evolution progress only; no SquadKnowledge records/member/death IDs/shared observations/doctrine/threat/leader flags. hermesReset clears squads on full load; loadMemory restores only area/faction/evolution. CoreSave83 level cache root is level.data, not static SquadKnowledge. Thus squad memory is session-only and resets on save/load, while area/faction/evolution persist. Likely intentional tactical-session memory but should be explicit; reload resets casualty/death triggers and group knowledge. No patch/build/game test.


## Pass 80: legacy facade vs production call paths

Active `MemorySystemHooks.onNewGame()` is called from Presentation107Sink.newGameSession116; `isEnabled` state is read by core gates. No production callsites found for facade onPlayerSleep, recordDamage, recordDeath, onLevelLoaded, onLevelUnloaded, onLoadGame, onSaveGame (save hook is stub). NPCMemoryIntegration methods are only referenced by legacy HermesEvents/MemorySystemHooks; no production callsites found. DynamicSpawnSystem/MemoryPersistence/PersonalMemoryPersistence facade bodies are parallel legacy implementations; production spawn/death/modifiers/save-load use Hermes116/HermesCore87/Evolution117/SaveLoad117. Some facade enums/types remain shared; classify active/core, compatibility projection, or legacy body before modifying. Source audit only; no patch/build/game test.


## Pass 81: evolution trigger semantics

EvolutionRules.observe dedups same faction/type at identical game-time float; melee/ranged styles count only HERO_USING_MELEE/RANGED and trigger after ≥20 samples with >80% dominance. HERO_USES_FIRE/POISON increments from Hermes116.damage only when hero source and damage type exactly Fire/Toxic: witnessed successful damage/time-deduplicated, not casts/attempts. HERO_CASTING alone does not count elemental use; immune/no-damage casts won't count, same-time multi-hit/actions dedup. Melee/ranged style observations only for Normal damage type, so elemental hits are excluded despite projectile flag. Summon trigger is actual summon creation; retreat inferred from movement/distance/HP; defending from hero evasion/guard absorption or defensive cast; spotted/wounded from witness propagation. Source audit only; no patch/build/game test.


## Pass 82: PlayerPatterns vs HermesAdaptation persistence

PlayerPatterns core state (areaProfiles/witnesses/current area/range/action counts/predictability/movement samples) is reset on full load/new game and is not in SaveLoad117 memory snapshot. HermesAdaptation is a separate persisted GameVariables section; it saves bounded recent action history per family/faction (20 samples, up to128 cohorts) and restores confidence. Some tactical learning persists while detailed per-area PlayerPatterns resets. Split may be intentional; persistent PlayerPatterns would need its own schema. No patch/build/game test.


## Pass 83: HERMES save sections vs supplied cleanvariables.txt

Current prefixes: `GL_ai_mem_*`, `GL_simcore35_personal_*`, `GL_simcore34_*`. Supplied `rules(10).zip` cleanvariables.txt has gameplay/quest cleanup entries and no HERMES prefixes, so cleanup does not remove these sections in that rules version. Version/date of rules archive not established; recheck installed file on newer baseline. No patch/build/game test.


## Pass 84: persisted HermesAdaptation lastWitness runtime ID risk

HermesAdaptation saves/restores History.lastWitness (runtime uniqueID), used by History.record() to resolve prior witness and classify encounter boundary. Load restores adaptation before Ported114.fixIds(), which can reassign duplicate actor IDs. If lastWitness points to repaired actor, lookup can become null/wrong actor and `previousAlive` may be incorrect. Area mismatch normally forces new encounter, so narrow same-area duplicate-ID repair case. Test duplicate IDs with lastWitness on later duplicate; possible reset lastWitness on load or stable profile binding. No patch/build/game test.


## Pass 85: existing test coverage gaps

Current archive has AiBattleArena + README/runner, no separate unit-test suite/save-load lifecycle harness. Arena 40 scenarios/1,000 battles/invariants cover combat, tactics, evolution, corpse discovery and S39 two-room transient reset. Not covered by arena: per-spawn memory intelligence; spawn-origin load refresh; area-cache refresh; main-load refresh overwritten by personal restore; duplicate-ID repair + adaptation lastWitness; groupKey map/spawnerID0 collisions; stale squad ID sets after same-area reset; strong-set retention across many transitions; StaticNPC unique_tag/conditions/despawn; level-cache/personal-memory roundtrip. These are test gaps, not failures of existing run. Next layer: pure Java focused lifecycle/save-load contract tests, then targeted game tests. No patch/build/game test.


## Pass 86: SquadKnowledge eviction policy

Hermes116.squad caps at64 and removes `firstKey(d)` from dictionary iterator before creating another; no last-use/active-group preference. Production SquadKnowledge facade initializes StateMapView54() default HASH, while arena manually uses LINKED, so arena eviction order is not production HashMap order. Bounded count but may evict active group arbitrarily by hash iteration. Shared observations capped32; memberIds/deathIds unbounded. Test fill64 then add65th while one active, and stress integer sets. No patch/build/game test.


## Pass 87: HermesEncounter Mind bindings are map-scoped and pruned

HermesEncounter.current() replaces root when map node changes. Mind table is strong LinkedHashMap<actor node,Mind>, but maintain() every 3 game-time units removes dead/disabled actors and actors whose area-local ID lookup resolves to another node. Thus tactical Mind table has map scope + stale binding guard, unlike SquadKnowledge ID sets. No patch/build/game test.


## Pass 88: correction: GameMap node is reused across area transitions

GameMap.clearInstance() is called only on new game and app disposal in current source. GameScreen area load calls GameMap.getInstance().load(area_id, logical), mutating the same singleton node. Therefore subsystem `current()` checks comparing only GameMap node identity do NOT reset reliably on CurrentLevel transition. This affects HermesEncounter (mind prune but state/cadence carries), SquadCommander (orders/discovered corpse IDs), CompanionTactics (cooldowns keyed area-local IDs), HermesEcosystem (sector/corner/faction scan timers), HermesEcosystemExtended (battle-scar coords/scan IDs; possible cross-map false scar investigation). Correct reset key should include area/currentLevel or explicit level lifecycle event. Pass87's map-scoped conclusion is corrected: object-scoped only. Test transitions between maps using same GameMap node. No patch/build/game test.


## Pass 89: ModHooks lifecycle capability and source/Smali mismatch

Active Smali baseline has ModHooks/ModModule in smali_classes2: callbacks initialize, onFrame, onLevelLoaded, onNewGame, beforeSave, afterLoad. GameLevel.a(Transition) calls onLevelLoaded after level init; GameData new-game calls onNewGame. No onLevelUnloaded callback/call found. onLevelLoaded has no map argument; ModContext is logging/error only, so area ID needs explicit bridge/API or direct verified GameData read. Reconstructed Java source archive lacks ModHooks/ModModule classes/calls while active Smali has them. For Hermes area-reset fix, use onLevelLoaded to compare CurrentLevel if area bridge exists; port framework or narrow Smali hook, not assume source hook is active. No patch/build/game test.


## Pass 90: onLevelLoaded timing relative to area cache restore

GameScreen transition: save old area (i→Serializer.f→follower snapshot), clear GameLevelData, set CurrentLevel=transition.area_id, load through existing GameMap, construct/initialize GameLevel; ModHooks.onLevelLoaded fires at end of InitializeLevel. Only after callback does GameScreen call Serializer.e(CurrentLevel), GameLevelData.a() saved-state conditions, m() follower/active-companion reconstruction, p() map items. Thus CurrentLevel is available to callback, but it is pre-cache-restore/pre-Party-reconciliation. Good boundary for resetting area runtime roots; too early to inspect restored actors or refresh their modifiers. Need post-restore hook for that. No patch/build/game test.


## Pass 91: post-area-cache restore hook placement

Transition order: GameLevel.InitializeLevel (existing onLevelLoaded callback) → Serializer.f(area) loads level-cache `.sav` → GameLevelData.a() conditions → m() follower/companion reconstruction → p() map-item restore → Serializer.e(CurrentLevel) tile cache → UI. Existing onLevelLoaded is pre-cache restore. Proposed thin hook after p() as `onLevelRestored(areaId)` for final actor binding/modifier refresh. Optional unload hook after old-area cache save Serializer.f(area), before GameLevelData.k() clears data. No patch/build/game test.


## Pass 92: area-runtime reset contract

Area-runtime roots currently keyed by reused GameMap node: HermesEncounter, SquadCommander, CompanionTactics, HermesEcosystem, HermesEcosystemExtended. Reset on CurrentLevel change, not GameMap identity. Clear tactical Minds/cadence, squad orders/corpse IDs, companion callout cooldown state, ecosystem scan caches/scars. Preserve global/persistent AreaMemory/FactionMemory/EvolutionManager, PlayerPatterns area profiles, HermesAdaptation, NemesisTactics. SquadKnowledge requires area-qualified group identity or per-area cache; do not blindly clear all cross-area knowledge. Pre-restore onLevelLoaded can reset; post-restore hook needed for final actor binding. No patch/build/game test.


## Pass 93: ecosystem caches are not area-keyed

HermesEcosystem stores coordinate sector/corner cooldowns, factionScanAt actor-ID timestamps and nextDecayAt; map-node-only current() survives area transition. HermesEcosystemExtended stores 8 battle scars (x/y+expiry only, TTL45), scan/call/ambush timestamps keyed actor IDs, no area ID. On reused GameMap node, coordinate overlap can make patrols investigate old-area scars; sector/corner/faction scans can be suppressed in new area. Conditional on coordinate overlap and transition timing. Test map A scar/scans→map B overlapping coords/reused IDs; reset area roots. No patch/build/game test.


## Pass 94: CompanionTactics runtime-ID/reset mismatch

CompanionTactics root is map-node-bound and persists across normal transitions (pass88). VoiceState keyed by integer companionID contains nextCallAt (14), nextGuardArcAt (2.6), lastTag, lastBossPhaseAnnounced, nemesisAnnounced. IDs are area-local/reallocated. Reused IDs can inherit stale cooldowns/announcement flags and suppress/alter callouts/guard arcs; old states accumulate. Reset/key by CurrentLevel area or lifecycle generation. No patch/build/game test.


## Pass 95: SquadCommander stale orders cross area

Order stores plan/scenario, decidedAt, calloutAt, choke/rally coords, vip/interceptor/harass target IDs. orderOf returns directly without area/age check; evaluate returns old order while now<decidedAt+1.6. SquadCommander root survives transitions (pass88), and groupKey lacks area (pass75), so new map same group key can inherit old order/coordinates/target IDs; quick transition may retain for 1.6 game-time units. calloutAt 11.5 can suppress callouts. Test map A plan/IDs→quick map B colliding groupKey. Area-qualified keys/reset and current-area target validation. No patch/build/game test.
