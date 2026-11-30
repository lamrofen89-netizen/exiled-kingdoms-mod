# Hermes cold-start audit — Part 4

Area/session lifecycle risks and corrections (passes 96–112)

Split from the original cold-start on 2026-11-30. Research notes only; hypotheses are not confirmed findings or implementation decisions.

## Pass 96: runtime binding tuple

GameMap singleton persists across transitions; GameLevelData local IDs reset on level init and can reuse within same area reset. Use mod-side runtime tuple `(area/map ID, level-load generation, uniqueID)`; increment generation each verified GameLevel init/onLevelLoaded including same-map reload. Persistent profile identity remains marker descriptor/unique_tag/companion profile. Squad member/death dedup should use generation-qualified actor keys or reset/rebase on generation. Reset area-runtime roots each generation; preserve area/faction/evolution/player/adaptation. Bind after post-restore reconstruction. No patch/build/game test.


## Pass 97: MutationEngine and SummonTactics also area-reset roots

Map-node-bound root inventory expands to MutationEngine and SummonTactics. MutationEngine.cache key `groupKey|family|rankBucket`, 8-unit TTL, ActivePack depends on area alert/evolution/adaptation/rank; same GameMap node + groupKey collision can reuse old-area mutation pack up to8 units. SummonTactics.nextDoorStep keyed area-local summon ID, cooldown1.6, can carry across maps and suppress new summon doorway clear. Reset both on CurrentLevel generation alongside other area runtime roots, or area-key cache. No patch/build/game test.


## Pass 98: exhaustive area-runtime root reset inventory

Seven SimCore roots store GameMap node and reset only on node identity: HermesEncounter, SquadCommander, CompanionTactics, HermesEcosystem, HermesEcosystemExtended, MutationEngine, SummonTactics. All have static reset() methods but none compare CurrentLevel area. Normal transitions reuse GameMap node. Proposed AreaRuntimeState.reset(areaId,generation) invokes all seven at pre-cache onLevelLoaded boundary. Preserve global Area/Faction/Evolution, PlayerPatterns, HermesAdaptation, NemesisTactics; area-qualify SquadKnowledge rather than clearing blindly. No patch/build/game test.


## Pass 99: full save-load misses several area runtime root resets

SaveLoad117.hermesReset resets HermesEncounter, area/faction/squad memory, Tactics packs, PlayerPatterns and DynamicSpawn/HermesSession, but omits reset() for SquadCommander, CompanionTactics, HermesEcosystem, HermesEcosystemExtended, MutationEngine, SummonTactics. SessionStatics80 also omits them. SimulationPersistenceRules.load restores kernel clock but doesn't clear WorldRoots. GameMap.clearInstance isn't called on full load (new game/dispose only), so same map node can keep omitted roots across load. Risk: stale orders/corpse IDs/callout flags/scars/scan cooldowns/mutation pack/summon cooldown. New game clears GameMap singleton. Test populate session A→load save B in same process; reset all area-runtime roots. No patch/build/game test.


## Pass 100: correction to pass 99, full-load reset cascade is complete

Pass99 was a false positive. SaveLoad117.hermesReset calls HermesEncounter.reset(); this method cascades reset to SquadCommander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, NemesisTactics.resetLive, HermesEcosystem and HermesEcosystemExtended. Thus full-load runtime roots are reset. Confirmed unresolved boundary is ordinary area transition, where GameMap node reused and reset cascade is not called. No patch/build/game test.


## Pass 101: area transition reset implementation surface

HermesEncounter.reset() cascade clears HermesEncounter, SquadCommander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, Nemesis live, HermesEcosystem and Extended. Reuse it from onLevelLoaded after CurrentLevel set (pre-cache restore) for every area/load generation. It preserves Area/Faction/Evolution/PlayerPatterns/HermesAdaptation. Do not clear SquadKnowledge globally; fix area/generation-qualified group identity. Actor binding/refresh requires post-restore callback after GameLevelData.a/m/p. No patch/build/game test.


## Pass 102: enable flags are not user-wired or persisted

MemorySystemHooks.setEnabled and DynamicSpawnSystem.setEnabled have no production callsites/UI/console path found. Core gates read flags; defaults true. Flags are static/root state and absent from SaveLoad117/ GameVariables persistence. In-process load may preserve because hermesReset doesn't change toggles; process restart defaults. Configuration gap only if user toggle is required; separate gates mean define whether disabling memory also disables evolution. No patch/build/game test.


## Pass 103: AreaRuntime reset module contract

Existing ModHooks.onLevelLoaded fires each GameLevel.InitializeLevel after CurrentLevel set/map load but before saved cache/follower restore. It can reset area-runtime roots every load using HermesEncounter.reset() cascade; this is idempotent and already full-load reset. Preserve global Area/Faction/Evolution/PlayerPatterns/HermesAdaptation and SquadKnowledge. Module may track area/generation, but callback has no args; read CurrentLevel via verified bridge or add ModContext field. Reset on same-area reload too. Post-restore refresh hook after GameLevelData.p() separate. No patch/build/game test.


## Pass 104: HermesAdaptation not reset on new game

HermesAdaptation is world-rooted, saved per slot. Full load calls HermesAdaptation.load(null) then restores current slot. NewGame path calls SimulationPersistence.newGame + MemorySystemHooks.onNewGame; resetRuntimeState clears area/faction/squad/player/evolution memory but does not reset HermesAdaptation. WorldExtensions58.install doesn't clear WorldRoots; StateBindings54 uses current WorldState. GameMap.clearInstance only resets map-bound roots. Thus starting a new game in same process may carry previous character's adaptation history. Test save A with adaptation→new game→check empty before actions; likely fix call load(null)/reset in onNewGame. No patch/build/game test.


## Pass 105: new-game reset coverage matrix

MemorySystemHooks.onNewGame resets CombatHistory, AreaMemory, SquadKnowledge, FactionMemory, GroupCoordination→Tactics112 packs, PlayerPatterns, DynamicSpawnSystem→Evolution/HermesSession. GameDataCore91.newGame clears GameMap singleton, so map-node roots recreate. HermesAdaptation is the sole confirmed omitted persistent learning root (pass104). NemesisTactics live tracking weak actor nodes releases after actors/roots; full-load cascade resets explicitly. Test new game empties all learning including adaptation, settings policy separately. No patch/build/game test.


## Pass 107: lastWitness generation risk

History.record uses area + time gap + lastWitness runtime ID to classify new encounter. Same-area reset/reconstruction can reuse actor IDs; within <9 game-time units, lookup may resolve old ID to a new live actor and `previousAlive` suppresses newEncounter. New-game adaptation leak (pass104) can also retain lastWitness into same area/time/ID namespace. Conditional. Test same-area reset within gap and new game after history; reset runtime witness/encounter on generation/new game or stable binding. No patch/build/game test.


## Pass 106: normal Party follower reconstruction drops personal memory

Area cache load reconciliation removes saved NPC records matching Party followers (spawn_id+tag/CompanionAI), then GameLevelData.m() reconstructs non-active followers from Spawn + NPCSerializedSpawnData (conversation/wander/name/portrait/tag) and new NPC constructor default EnemyMemory(2). Snapshot has no EnemyMemory; no attach/restore call in normal transition. Saved follower memory node is discarded. Full save load later restores current-map personal memory by ID+spawn; ordinary area transition does not call restorePersonal. Active companion is different: Party.companions roster full NPC object retains memory through relocation. Test follower with observations→transition→return. Fix via follower profile registry or snapshot memory bridge. No patch/build/game test.


## Pass 108: full-save follower personal-memory ID mismatch

Personal-memory save records current NPCs by old runtime ID+spawn_id; restore matches only ID+spawn after fixIds. Full load reconciliation removes Party follower NPC records, then GameLevelData.m() reconstructs non-active followers as new NPCs with IDs allocated from retained saved-level lastID. IDs can differ, so personal-memory record won't bind and follower memory defaults/reconstructs. Active companion differs: roster NPC object retains EnemyMemory through relocation despite new ID. Test normal follower observations→full save/load. Fix stable follower key/profile bridge, not runtime ID-only. No patch/build/game test.


## Pass 109: follower memory identity design

Vanilla follower snapshot only spawn_id/tag/name, omits unique_tag/spawnerID/EnemyMemory; runtime IDs change on reconstruction/active relocation. Hermes profile key should be origin-specific: marker (area+explicit unique_tag collision-check or descriptor fingerprint), recruited follower (mod-side stable recruitment/profile ID in Party sidecar), active companion (same profile carried by roster object). unique_tag is supporting signal, not UUID. PersonalMemory records profileKey+schema+bytes; actor binding separate `(area,generation,ID)`. Restore by profile key after reconstruction/ID repair. Unknown-origin actors remain generation-ephemeral. No patch/build/game test.


## Pass 110: memory intelligence by origin matrix

Ordinary primary marker: evolution pre-construction + applyModifiers post-construction, spawn-derived level + alert/variant. Scripted/quest/event/unique/reward/tag/faction override: excluded, constructor default2 absent explicit assignment. Secondary event child/independent summon: default2; load refresh can bypass origin filter (pass71). Non-active follower reconstruction: default2, snapshot no memory; personal memory lost (passes106/108), possible load refresh depends tag/fixed. Active companion: roster object retains memory and companion guard skips. JSON/core restored: memory node preserved; full load refresh before personal restore (pass77), area cache no refresh (pass74). Required test and explicit origin assignment/refresh policy. No patch/build/game test.


## Pass 111: NPC death entrypoint

Active path: ComponentRules49.resolve death branch → ComponentExecution67.die → Ported114.die → NpcDeathRules50.die for NPC. NPC.java direct die() facade also emits death and calls NpcDeathRules50, but source callsite scan found no direct npc.die() use. Core evolution and squad casualty have their own dedup sets; HermesEncounter.casualty and battle-scar record have no top-level death latch. Duplicate service call could double morale/scar. Test double invocation. No patch/build/game test.


## Pass 112: companionSpawn ≠ Party follower

Smali writes companionSpawn false in NPC constructors; only true write found is special Adaon constructor when Party has not recruited him. NPC.z0() sets ai_type companion/faction but does not set companionSpawn; follower reconstruction does not restore it. NPC.E() recovery checks companionSpawn OR regen OR immortal; otherwise normal death path removes Party follower record by spawn_id+tag+name and proceeds DEAD/reward. Party follower status alone is not recover flag; normal followers can die permanently. Hermes memoryDeath records nonrecovering follower deaths. No patch/build/game test.


## Pass 96: SquadCommander corpse and target IDs cross-area risk

`discoveredCorpses` stores area-local runtime IDs and root persists across transitions due GameMap node reuse. Reused IDs may suppress discovery for a new corpse or alias old discovery state. Orders retain VIP/interceptor/harass IDs and tactical targetId, all area-local; no order retrieval/target validation equivalent to Encounter Mind prune found. Risk conditional on ID reuse, not guaranteed cross-map targeting. Test map A IDs/corpse→map B reused IDs/overlap. Reset area root and validate targets in CurrentLevel. No patch/build/game test.


## Pass 97: other area-local cache/reset risks

SummonTactics `nextDoorStep` keyed by summon runtime ID, root map-node-bound; reused IDs can suppress doorway-clear for 1.6 units. MutationEngine cache key `groupKey|family|rankBucket`, refresh 8 units; groupKey lacks area, root survives transitions, so same group/family/rank may reuse old mutations until refresh. BossPhaseRules phases are weak actor-node keyed, but `squadCounterAt` group-string cooldown persists and can suppress combos across areas. MobSkillCombat transient strike lists are map-node-rooted and not transition-cleared; exact owner registration checks `characterNode(id)==owner` mitigate stale hits, but nodes may be retained until tick. Test fast transition with reused IDs/groupKey; reset/area-qualify. No patch/build/game test.


## Pass 98: correction to SquadKnowledge cross-area persistence

GameLevel.InitializeLevel calls resetSquad → legacy `SquadKnowledge.clearAll()`. Its `squads` field is StateMapView54 over generated static State54 dictionary; Hermes116.squads() returns that same dictionary; adapter.clear() clears core dictionary. Therefore core SquadKnowledge (shared observations/memberIds/deathIds) is cleared on level entry/area transition. Correct passes75/76/79: cross-area SquadKnowledge key/member/death collisions are prevented at normal transition; same-area spawnerID0 faction-group collisions remain, and same-area reset/re-ID without InitializeLevel reset is narrower. Separate WorldRoots (Commander orders/corpses, Companion voice, Ecosystem caches, Encounter Minds, MutationEngine cache, BossPhaseRules squadCounterAt, SummonTactics cooldown) are NOT cleared by SquadKnowledge.clearAll and remain lifecycle issues. No patch/build/game test.


## Pass 99: exact level-entry reset inventory

WorldEntryRules50.initialize calls resetIntro, resetCompanion, resetPack, resetGroups, resetSquad, resetHistory before clearNewArea/pathfinder/ID reset/hero placement. EntryPort maps to MobIntro.reset, CompanionBrain.reset, PackBoard.clear, GroupCoordination.reset (delegates Tactics112.resetPacks clearing activePacks + lastUpdate), SquadKnowledge.clearAll (shared core dictionary), CombatHistory.reset. These shared core caches do reset. Separate Hermes WorldRoots do NOT: HermesEncounter, SquadCommander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, HermesEcosystem/Extended, NemesisTactics live, MobSkillCombat. CurrentLevel IDs reset at entry, so unreset ID/group-key caches need area/lifecycle qualification. No patch/build/game test.


## Pass 100: PropThrottle squad cooldown cross-area

Hermes116.PropThrottle is a separate WorldRoots root: weak npcAt by actor node, squadAt by unqualified groupKey, factionAt by `faction@areaId`. Level entry clears core SquadKnowledge dictionary but not PropThrottle. Same groupKey reused in another area can suppress squadTick/updateFromSquad for up to 2 game-time units; game-time remains continuous. Faction cooldown is area-qualified and NPC throttle weak node-keyed, so only squadAt has this issue. Test propagate group A→transition→same key B within 2; qualify key with area or clear at area entry. No patch/build/game test.


## Pass 101: Encounter Mind pruning window and identity safety

Frame114.updateActors calls MobSkillCombat.tick then HermesEncounter.maintain every frame. maintain prunes at 3 game-time cadence; removes dead/disabled or actor whose current `characterNode(uniqueID)` is not the exact same WorldNode. Map-node reuse keeps Encounter root after transition, so old node keys can remain until prune (bounded strong-reference retention). Exact node identity prevents new actor from inheriting Mind merely through reused ID. If area-cache restore returns exact actor node, its Mind may persist and needs design/test. No patch/build/game test.


## Pass 102: SquadCommander cache capacity/expiry gap

SquadCommander.orders HashMap and discoveredCorpses HashSet have no cap, age expiry or cleanup. Root survives area transitions (pass88/99). Orders may accumulate distinct area marker group keys; stale order/coords/targets already noted pass95/96. Corpse runtime IDs reset each level, but set persists and suppresses discovery in later areas with reused IDs. Other surveyed caches have caps (Ecosystem, EcosystemExtended, MutationEngine, BossPhaseRules, SummonTactics). Test many unique area group keys + corpse ID reuse. No patch/build/game test.


## Pass 103: session fork carries non-session HERMES roots

ProductionSession80.fork creates fresh WorldState/kernel but carries roots not classified as session (`game.data`, `level.data`, `world.messages`, `simulation.*` only). Thus ai.hermes roots are carried by reference. Full-load hermesReset/HermesEncounter.reset clears Encounter, Commander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, Nemesis live, Ecosystem/Extended, but misses Hermes116.PropThrottle and MobSkillCombat. MobSkillCombat is map-node-bound and drops old root on first mismatch tick/use; stale refs can survive until then. PropThrottle has no map binding: weak NPC timestamps, unqualified squad cooldown, area-qualified faction cooldown. Backward game-time bypasses stale cooldown, but same/later-time load may retain 2-unit squad/4-unit faction throttles. New game fork + onNewGame doesn't directly reset HermesEncounter; first maintain detects map mismatch and resets listed roots, again not PropThrottle/MobSkillCombat. Test same/later-time load with PropThrottle active; explicit reset or session/area qualification. No patch/build/game test.


## Pass 104: adaptation root carryover is explicitly cleared on load

ProductionSession80.fork carries ai.hermes roots, but SaveLoad117.loadAdaptation always calls HermesAdaptation.load; load starts `WorldRoots.set(ROOT,null)` and only installs a restored state if validated records exist. Missing/empty/invalid section therefore does not retain previous-session profiles. PlayerPatterns reset separately. PropThrottle remains the notable carried root without explicit reset; MobSkillCombat self-clears on map mismatch. Test absent/empty/malformed/valid adaptation sections after populated session. No patch/build/game test.


## Pass 105: Arena S39 reset scope

S39 room1-clear branch calls HermesEncounter.reset (resets Encounter, Commander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, Nemesis live, Ecosystem/Extended), then redundantly resets BossPhaseRules/MutationEngine/Nemesis and changes CurrentLevel to room2, adding actors in same arena world. It does NOT execute GameScreen transition, GameLevel.InitializeLevel/WorldEntryRules50, GameLevelData.clearAll, runtime ID reset, area cache save/restore, follower restore, map-node reuse/load, lifecycle callbacks, SquadKnowledge.clearAll callback or PropThrottle reset. S39 is tactical continuity with selected roots reset, not production area-transition test; valid for modeled scenario. No patch/build/game test.


## Pass 106: MobSkillCombat lingering effects cross-area risk

MobSkillCombat root is map-node-bound; normal transitions reuse same GameMap node (pass88), and neither GameLevel entry nor HermesEncounter.reset clears it. Acting/airborne strikes are removed by exact registered-owner check, but lingering effects are not uniformly validated: TRIPLINE continues scanning current actors and applying slow; hazardElement zone remains until release then burst scans current actors without owner registration (deathBurst duration .75); WOLF_WAVE calls wolfCall on current-area NPCs using old caller/coordinates. Conditional on transition during effect + overlapping coordinates/LOS. Add area generation/currentLevel binding and clear transient lists at transition, or owner-current-area validation for every lingering effect. Regression: A tripline/deathBurst/wolf wave → transition before release → no Room-B effects. No patch/build/game test.


## Pass 107: global ecosystem decay cadence

HermesEcosystem has one root-level `nextDecayAt`, not per-area. `tickAreaDecay` returns until timestamp, then sets `now+30` and decays only current AreaMemory. Root survives normal transitions, so entering a second alert area within the 30-game-time window can delay its natural decay until prior timer expires. WorldSleep separately iterates all stored areas and does not reset timer. Intended global performance cadence vs per-area semantics unclear. Test A tick→B alert at t10/29/30. No patch/build/game test.


## Pass 108: EcosystemExtended exact cross-area cooldowns

scarScanAt actor ID: 4-unit scan cooldown, 18 after finding scar; scars themselves expire at45. rallyCallAt survivor ID:10. ambushStageAt guard ID:14. Reused IDs across area entry can suppress new-area scans/rallies/ambush stages for remaining duration. Tables cap by wholesale clear >128 but are not area-reset; game time continuous. No patch/build/game test.


## Pass 109: stale Commander orders have live consumers

Order fields are directly consumed: HermesEncounter uses interceptor/harass IDs to assign roles, resolves healer by characterNode(harassTargetId), and navigates rally/choke coordinates; CompanionTactics/CompanionTandemMatrix compare self/enemy against stale interceptor/harass/VIP IDs; SummonTactics reads interceptor ID. Same group key + transition within 1.6 replan window + runtime-ID reuse can make unrelated actors adopt roles or resolve as healer; stale coords are guarded by current-map `inside` but provenance absent. Test area-A order→area-B same group/IDs before replan. No patch/build/game test.


## Pass 110: same-area spawnerID0 group collision

After pass98, normal area transition clears core SquadKnowledge, so cross-area group persistence is corrected. But groupKey remains `f<primaryFaction>_s<spawnerID>`; within one area, all same-faction spawnerID0 actors (secondary event children, independent summons, followers/unbound NPCs) merge into one group. Shared doctrine/observations/threat/member/death IDs; totalMembers/casualties may aggregate unrelated actors and structurally misrepresent PATROL_WIPED evolution. Test distinct origins with same faction/spawner0; group by origin/stable definition or explicit group token. No patch/build/game test.


## Pass 111: stale transient strike contact-ID suppression

TRIPLINE and WOLF_WAVE contacts sets store runtime integer IDs. Level entry resets IDs, but MobSkillCombat root remains because map node reused. New-area actor may reuse ID already in old strike contacts: TRIPLINE/wolf-wave skips it, while actors with other IDs may still be affected by stale effect. Secondary to pass106; reset whole MobSkillCombat transient root/lists at area boundary, not just owner-validation. No patch/build/game test.


## Pass 112: consolidated area/session root matrix

No area-entry reset found for HermesEncounter (Mind prune3), SquadCommander (orders/corpse IDs no cap), CompanionTactics (actor-ID state no cap), SummonTactics (ID cooldown cap128), MutationEngine (group/family/rank cache cap128, refresh8), BossPhaseRules (weak actor phases + group cooldown cap128), Ecosystem (cache caps + decay30), EcosystemExtended (8 scars + ID cooldown caps128), Nemesis live (weak actor map), MobSkillCombat transient lists, PropThrottle (weak NPC map + squad/faction maps cap128). Level-entry resets MobIntro, CompanionBrain, PackBoard, GroupCoordination activePacks/lastUpdate, SquadKnowledge, CombatHistory; clears NewArea and resets IDs. Full load/new game fork carries non-session roots; explicit Hermes reset misses PropThrottle/MobSkillCombat. Future fix should area-generation reset only transient roots, preserve persistent memory/adaptation/evolution. No patch/build/game test.


## Pass 113: Framework fault-test module is intentionally registered in production baseline

Inspected current uploaded `EK ENB 3.0_src(6).zip` (SHA-256 `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`). `ModBootstrap.initialize()` registers both `FrameworkDiagnosticModule` and `FrameworkFaultTestModule`. The latter throws `RuntimeException("Framework diagnostic isolation test")` on its first `onFrame()` callback. `ModuleRegistry.dispatch()` catches the exception, marks the module `FAILED`, and reports callback-failed/isolation through `ModContext.error`. Therefore the recurring Framework error is an intentionally retained fault-injection test, not a Hermes SimCore failure. It is registered again on each process launch, so the one-shot-per-module failure repeats on every game startup. Surgical proposed patch: remove only the `FrameworkFaultTestModule` construction/registration block from `ModBootstrap`; leave diagnostic module and registry fault-isolation code intact. Patch archive generated locally with only `smali_classes2/net/fdgames/mod/forge/ModBootstrap.smali`. Not APK-built or in-game tested. Baseline archive verified; exact patch is available in the current conversation.


## Pass 114: correction — active Smali onLevelLoaded hook is post area-cache/follower restoration

Cross-checked the current uploaded ENB Smali baseline (SHA-256 `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`) rather than relying on the source-level lifecycle description. In `smali/e/a/b/b.smali`, the remembered-area branch invokes `GameLevelData.a()`, then `m()`, then `p()` before it constructs `GameLevel` with the transition. The `GameLevel` constructor calls `a(Transition)`, whose end invokes `ModHooks.onLevelLoaded()` after player placement and `DungeonSpawnDiagnostics.logAfterPlayerPlacement()`. Thus the active hook is post cache restore and post follower reconstruction for remembered areas, not pre-cache restore as Pass 103 stated. For non-remembered areas, the restore methods are skipped but the hook still fires after level construction/player placement. Correct reset timing: this hook can reset transient area roots after reconstruction, but if reset invalidates actor-bound memory/modifiers, a separate post-hook rebind/refresh may be needed; the previous claimed pre-cache hook ordering is withdrawn. No patch/build/game test.


## Pass 115: Hermes implementation absent from active ENB Smali

Scanned all 5,018 archive entries and searched active Smali for `HermesEncounter`, `MemorySystemHooks`, `MemoryPersistence`, `MobSkillCombat`, `HermesAdaptation`, `HermesEcosystem`, and `DynamicSpawnSystem`: zero class files and zero textual references. Current `smali_classes2/net/fdgames/mod/forge/` contains the Mod framework, Forge cores/adapters, diagnostic module and fault-test module, but no Hermes module/core. The SimCore ZIP is research/prototype source only and is not ported/wired in this baseline. Verified for this archive only.

## Pass 116: verified active lifecycle seam matrix

Baseline SHA-256: `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`.

- `onFrame(F)`: `e/a/b/b.smali` calls it after `GameLevel.a(F)`; frame callback is post-game-level update. It receives delta only.
- `onLevelLoaded()`: end of `GameLevel.a(Transition)`, after initialization, player placement and diagnostics. Remembered-area path executes `GameLevelData.a()`, `m()`, `p()` before GameLevel entry. Therefore hook is post-cache/follower reconstruction, correcting Pass 103's pre-restore claim.
- `onNewGame()`: after GameData new-game setup (gameTime 810, realTime 0, level-data clear/setup, slot/serializer setup, tutorial flags), before later world/level initialization.
- `afterLoad()`: Serializer success path after level-data restore/cleanup, ItemManager post-load and ground-loot restore; not proof GameLevel/player placement is complete.
- `beforeSave()`: after SaveGameData setup and ItemManager pre-save snapshot preparation, before vanilla serialization.

Integration implication: reset area-transient roots at post-restore `onLevelLoaded`, not before cache restore. Persistent save state may load in `afterLoad`, but actor binding should wait for reconstructed actor identities; a separate rebind/refresh step may be needed. `ModContext` currently exposes only log/error, so game-state adapters must be new and narrow. No Hermes implementation/build/game test.


## Pass 117: current vanilla lifecycle candidates for first Hermes adapters

Confirmed in the same ENB Smali baseline; candidates, not implementation decisions:

- **Damage observation:** `Character.a(String,int,String)` handles `ATTACK` and resolves the target ID. The successful-hit section computes missing-HP delta and already calls passive hit observers (`onArcherySuccessfulHit`, Fury/Cleave/TwoHandedExpert/Precision callbacks). A Hermes damage observer could share this successful-hit seam, but attacker/target semantics and exact delta must be kept explicit and verified against callers; don't hook the generic command entry, which also handles non-hit outcomes.
- **Death observation:** `MapActor.a(ActorState)` sets state and calls `W()`; existing Fury death callback is placed after that for DEAD state and NPC. A Hermes death observer belongs at this seam, with mod-side actor-generation/death dedup because state assignment/callback can be repeated.
- **Ordinary marker spawn:** `MonsterSpawn.y()` constructs the primary NPC from Spawn, assigns marker/tag identity, ID/spawner binding, position, adds it to GameLevelData, initializes it, then applies later marker metadata including unique_tag, alwaysReward, skills, markRespawn and daycycle. It also has a separate secondary-child NPC construction path. A spawn observer must distinguish primary ordinary-marker actor from secondary child and other origins, and should fire after metadata assignment. Do not use a global NPC constructor hook.

No Hermes hooks/classes are present in this baseline. Proposed first implementation should add Java core + adapter module in classes2, then only narrow Smali calls at the verified seams. No build/game test.


## Pass 118: first Java-port tranche boundary

Source inspection of the candidate rules files in `EK_HERMES_OMEGA_SimCore.zip` shows small, Java-only rule surfaces: `HermesTuningRules` (24 lines), `DynamicSpawnRules` (11), `MobMemoryRules` (29), `AreaMemoryRules` (107), `EvolutionRules` (121), `MobBalanceBudget` (111), and `HermesDoctrineRules` (238). They import only Java standard-library types or no imports, but some depend on SimCore state interfaces/contracts, so source files are not drop-in ports. Port with adapter-facing interfaces retained, and do not copy State54/world-contract classes wholesale. Priority for an isolated first tranche: config validation + dynamic-spawn eligibility + memory reset/health helpers; then area aggregation and evolution rules after their state adapters. Doctrine is later because it consumes multiple persistent memory layers and combat policy. This is a source-level portability assessment only; no implementation or build.


## Pass 119: hook callback contract tightened from active Smali

Reopened the exact current ENB archive in Python and inspected caller context, not only the hook definitions. The actual callsites are in DEX1 Smali while framework/module classes are in classes2:

- `ModHooks.onFrame(F)`: `smali/e/a/b/b.smali`, inside the branch that first calls `GameLevel.a(F)`; therefore callback is post-level-update for that branch and only receives frame delta. The callback is not a guaranteed simulation-tick/event source; do not use it to infer individual attacks, deaths, or spawn events.
- `ModHooks.onLevelLoaded()`: `smali/net/fdgames/GameLevel/GameLevel.smali`, at the tail of the transition initializer after initialization-time logging and `DungeonSpawnDiagnostics.logAfterPlayerPlacement()`. It is post-player-placement and post-cache/follower reconstruction for the remembered-area path.
- `ModHooks.beforeSave()`: Serializer after ItemManager pre-save snapshot bridge and SaveGameData setup, before vanilla serialization.
- `ModHooks.afterLoad()`: Serializer success path after level-data restore/cleanup, GroundLoot restore, and ItemManager post-load bridge. This does not prove actor binding/player placement is complete.
- `ModHooks.onNewGame()`: GameData new-game method tail, after GameData/level setup and tutorial flags, before later world/level construction.

The current `ModContext` API remains only log/error. Hermes adapters must not expand it into a broad game API; prefer a dedicated narrow bridge.

Baseline SHA-256: `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`. No build or in-game test.

## Pass 120: first tranche event contracts and acceptance gates

Before behavior integration, define event contracts with explicit actor-origin and generation identity:

1. `AreaGeneration`: monotonically increasing mod-side generation for every `onLevelLoaded`, including same-area reload; area key from verified CurrentLevel, never inferred from runtime NPC IDs.
2. `ActorKey`: ephemeral tuple `areaKey + generation + uniqueID`; never persistent profile identity.
3. `SpawnObservation`: only ordinary primary marker spawn after all marker metadata; origin enum distinguishes ordinary marker, secondary child, summon, follower reconstruction, scripted/quest/unique. Initial implementation observes and logs only; no spawn replacement/modifiers.
4. `DamageObservation`: emitted only from confirmed successful ATTACK/hit section, with source/target keys and explicit HP delta semantics. Must not fire for attack command entry, miss, cancelled attack, or non-hit commands.
5. `DeathObservation`: emitted from NPC DEAD state seam, deduped by ActorKey + death latch; test duplicate state callbacks and recoverable/dead distinctions before any evolution/casualty mutation.
6. `NewGame`: clear persistent learning roots including HermesAdaptation; policy/settings are separate and must be explicitly defined.
7. `Save/Load`: save core state before serializer; deserialize/validate after load, but actor binding is delayed until reconstructed identities are available. No runtime actor IDs in durable profile keys.

Acceptance gates for observational tranche: (a) no gameplay mutation; (b) bounded diagnostics; (c) no duplicate events in controlled repeated calls; (d) actor IDs reused across area generations do not collide; (e) followers and active companion classified separately; (f) malformed/absent optional save payload cannot break vanilla save/load; (g) only new Java-core/adapter files plus minimal hooks are changed.

This is an implementation contract, not completed code. No patch/build/game test.


## Pass 121: exact successful-hit observer position in Character ATTACK

Current baseline `Character.a(String,int,String)V` contains a successful-hit path after the attack/damage resolution branches. In the confirmed section it reads the attacker's `CharacterStats.missingHP`, derives a damage value from the post-resolution calculation, and then invokes the existing PassiveSchoolXP successful-hit callbacks: Archery (with DamageData when available), Fury, Cleave, TwoHandedExpert, PrecisionShots, and PrecisionStrikes. This is a stronger seam than ATTACK command entry and avoids misses/cancelled paths. However, the exact meaning of the local derived integer must be traced against the called damage method and callback implementations before Hermes records it as actual damage; preserve the same argument semantics rather than naming it HP delta prematurely. Target ID is the ATTACK argument `p2`; source is `p0`. Candidate insertion should be adjacent to the established successful-hit observer block, and must be observational only in tranche 1. No code/build/game test.

## Pass 122: first observational module must not rely on frame callbacks for event truth

The ModModule framework is suitable for lifecycle initialization/reset/save/load diagnostics, but `onFrame(F)` is not a substitute for discrete combat/spawn seams. The active callsite invokes `GameLevel.a(F)` before ModHooks.onFrame and only on the game loop branch. Use direct narrow event observer hooks for damage/death/spawn; module frame callback may only service bounded periodic diagnostics/maintenance. ModContext has only `log` and `error`; adding broad game access is rejected. Proposed shape: dedicated HermesRuntime static entrypoints for area-generation/lifecycle, plus a small origin-aware event recorder; adapters resolve game objects at event sites and pass copied scalar/string data. Do not retain NPC/Character references in durable core state. No code/build/game test.


## Pass 123: standalone observation core candidate implemented and tested

Prepared a Java 8-compatible, game-independent candidate under `net.fdgames.mod.hermes.core`: `ActorKey`, `HermesEvent`, `EventDeduplicator`, and `HermesEventCore`, plus standalone test. Actor identity is `areaId + areaGeneration + actorId`; generation increments on every verified `onLevelLoaded`, including same-area reloads. Every generation clears bounded event journal and bounded dedup FIFO. Event records retain only immutable scalar/key data, not game actor references. Origins are explicit enum values; UNKNOWN remains non-eligible for any future evolution adapter. This is observation-only core: no gameplay decisions, persistence, Android API, or game integration.

Verification: compiled with Java 8 source/target compatibility on OpenJDK 21; `HermesEventCoreTest PASS`. Test covers same-area generation increment, actor-ID reuse isolation, duplicate rejection, bounded journal, area reset, and New Game reset. No DEX conversion, APK assembly, Smali hook, or in-game test. Candidate archive `Hermes_EventCore_Tranche1_candidate.zip` is attached in the conversation.

Implementation note: generation is per onLevelLoaded callback, not only area-ID changes, correcting the first draft's weaker semantics to match Pass 120 acceptance contract. Next gate is adapter/hook signature and register review; do not wire this core to gameplay yet.


## Pass 124: successful-hit source/target and damage metric clarified

Re-opened active `Character.a(String,int,String)V` and its call into `Character.a(Damage, int, boolean, int)V`. The receiver `p0` is the damaged target; `p2` is the attacker/source actor ID (confirmed by damage resolution using GameLevel lookup for `p2` and `SchoolHooks.onPlayerDealtDamage(p2)`). The successful-hit section snapshots target `missingHP` into `v12` before damage processing; at the observer block, it reads post-processing `missingHP` and calculates `v13 = postMissingHP - v12`, then invokes existing passive successful-hit observers. This is a confirmed successful-hit seam and the integer is a **missing-HP increase**, not necessarily raw weapon damage. It can be zero/negative if non-HP effects or edge cases affect the stat; observer should report the signed delta as such, and not reinterpret it as damage dealt without validation. Target/source actor keys should be resolved/copied at the seam; do not retain Character references. No patch/build/game test.


## Pass 125: primary marker spawn adapter boundary and conservative eligibility

Full method `MonsterSpawn.y()V` reviewed. The primary marker NPC is local `v3`; the separate event-location secondary child is local `v6` and is constructed/added earlier. The primary actor is initialized, then marker-derived data is applied: event metadata, shop, `unique_tag`, `alwaysReward`, conversation trigger, skills, `respawned`, and day-cycle. The method returns early for Party follower restoration and does not reach the ordinary primary construction tail. Candidate observer seam is after primary NPC day-cycle assignment and before the Serializer/bestiary branch, where `v3` is available and metadata is complete. Candidate adapter inputs should include `NPC v3`, source `Spawn v2`, and `MonsterSpawn p0` so classification can use spawn conversation/actions/conditions and marker quest/event descriptors. Do not observe secondary child `v6` as primary marker spawn; do not globally hook NPC constructor.

Origin classification must be conservative: quest/event marker fields, eventSpawnLocation, spawn conversation/action/condition fields, unique/reward metadata, follower/summon/respawn flags, and tag/unique-tag signals are exclusion or UNKNOWN evidence. A nonempty tag is ambiguous because the method generates a random tag when marker tag is empty; do not assume generated-vs-authored tag from final value alone. Only explicitly verified ordinary primary marker actors may become MARKER_PRIMARY; all ambiguous actors remain UNKNOWN and are excluded from evolution. This seam is a source-level candidate only; no Smali insertion/build/game test.


## Pass 126: DEAD state observer is a transition callback, not a one-shot death latch

Verified `MapActor$ActorState.e` is enum value/name `DEAD`. `MapActor.a(ActorState)` assigns state, calls `W()`, then invokes the existing Fury NPC death observer if the requested state is DEAD. There is no prior-state comparison or Hermes-style latch in this method; repeated DEAD setter calls can reach observers. Existing Fury observer is separately deduplicated by participant removal from its tracked HashSet, so that protection cannot be reused as Hermes death dedup. Hermes should dedup `(ActorKey, DEATH_OBSERVED)` for the current area generation and record recovery/respawn classification separately; DEAD-state observation alone is not proof that the actor is permanently removed or evolution-eligible. No patch/build/game test.
