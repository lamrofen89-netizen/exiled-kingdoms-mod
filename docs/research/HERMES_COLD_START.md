# Hermes research cold start

Last updated: 2026-11-29.
Status: reconstructed source/test audit started; implementation and active-mod integration have NOT started.

## Start here

1. Read `HERMES_RECONSTRUCTED_AUDIT_2026-11-29.md`.
2. The local source archive audited is `EK_HERMES_OMEGA_SimCore.zip`, SHA-256:
   `66dce390b5d0b122ee9c14ea94e9d5242004fcfcece352d70d4fce49eec55817`.
3. The user reports an existing Hermes patch with accumulated results/data. That separate patch bundle is not currently mounted in this session and Hermes-specific searches did not find it in this repository. **Recover/re-upload and audit that patch before treating the reconstruction as complete.**
4. Current verified arena run: 677 invariants passed, 0 failed; 400 simulated fights, 368 wins (92.0%), 0 timeouts, 39/39 families exercised. This is headless Java testing, not APK/game testing.
5. README is stale: it describes 10 arena scenarios, but source currently has 40. The run's summary header also says “2000-BATTLE” despite TOTAL=400.
6. Candidate APK build is not self-contained in this archive: required tooling, base skeleton APK, kit script and signing materials are absent.

## Project constraints

- Use Python for Smali/archive auditing.
- Verify signatures against current active source; do not invent.
- Prefer helper classes and narrow hooks.
- Preserve existing game behavior.
- Patch archives contain only changed/new files.
- No D8 migration.
- Research-only: no Hermes implementation or APK build has been started/claimed.
- Label findings confirmed / interpretation / unresolved.

## Next actions

1. Recover and inspect the existing Hermes patch and its data/results.
2. Compare patch contents with this SimCore archive and document provenance.
3. Continue package/dependency classification and identify isolated portable modules.
4. Compare selected candidate features against current active Smali/data only after the source baseline is refreshed.

## First-pass module classification

- Green candidates: pure rule/data classes such as `HermesDoctrineRules`, `HermesTuningRules`, `MobBalanceBudget`, `MobMemoryRules`, `AreaMemoryRules`, `EvolutionRules`, `EvolutionScenariosCore87` (still require individual behavior/dependency audit).
- Yellow candidates: orchestration over SimCore contracts/adapters, e.g. `HermesCore87`, `EvolutionTactics`, `HermesSpatialGrid`, `SquadCommander`, `NemesisTactics`, `CompanionTactics`, `HermesEcosystem*`.
- Red/integration-heavy: lifecycle/event/persistence hooks and original game-facing integrations, e.g. `HermesEvents`, `MemoryPersistence`, `MemorySystemHooks`, `NPCMemoryIntegration`, `SleepPropagation`, `EnemyIntelligence`, `ThreatAssessment`, `DynamicSpawnSystem`.

These are preliminary research buckets, not approved port selections. The separate existing patch/results bundle must still be recovered and audited.

## Updated verification and corrected dependency classification (2026-11-29)

Second arena run: 40 scenarios × 25 seeds = 1,000 fights; 924 wins (92.4%); 0 timeouts; 39/39 families; 777 invariants passed, 0 failed. Raw output: local `hermes_arena_audit_25runs.txt`. This is headless testing, not in-game testing.

Correction: `HermesDoctrineRules` and `MobMemoryRules` are yellow due to dependencies; `HermesTuningRules` and generic-interface `EvolutionRules` are stronger green candidates. `AreaMemoryRules` is a green/yellow boundary. `HermesCore87`, `HermesSpatialGrid`, `SquadCommander`, `NemesisTactics`, `CompanionTactics`, and ecosystem systems are dependency-heavy, red/yellow; direct transplant is not recommended.

Arena summary heading is hard-coded as `2000-BATTLE` while actual TOTAL was 1,000. README still describes 10 scenarios/500 fights, while executable source has 40 scenarios.

**Prior patch remains missing from this session:** must recover and audit it before concluding what Hermes work was already completed.

## Test coverage map added

The arena has dedicated blocks for doctrine, family combat styles, companion AI, boss phases/counters/evolution, core regressions, spatial tactics, squad commander/corpse discovery, Nemesis 3.0, evolution tactics, companion 3.0, Hermes Omega six stages, and Hermes Omega II. This is source-level regression coverage over fake/proxy game contracts, not proof of active-game hook behavior.

Strong isolated candidates after dependency correction: `HermesTuningRules`, `EvolutionRules`, and generic-interface `AreaMemoryRules`. `HermesDoctrineRules` and `MobMemoryRules` are yellow. Large orchestration/tactics systems remain direct-port red.

## Fourth audit pass: candidate APIs

- `HermesTuningRules`: strongest parser/validator candidate. TSV/BOM/comments handling, duplicate/unknown key rejection, finite/range/integral validation, retreat cooldown-duration constraint; adapter owns legacy loading/cache timing.
- `EvolutionRules`: pure generic algorithm boundary. 128-row catalog parser validation, ordered sequential chance selection, trigger thresholds and bounded event observations. Catalog/event persistence/spawn hook remain integration.
- `AreaMemoryRules`: generic rumor/area algorithm. Casualty alert increase, observation confidence, rumor dedupe/replace weakest, decay, propagation confidence and awareness windows. Validate clock units and persistence against active game.
- `MobBalanceBudget`: stateless formula helpers are green extraction candidates; entity tier/classification inputs require an active-game adapter. Caps: HP 100/180/250%, offense .55/.95/1.25, defense remaining damage floor .35/.30/.25, attack-speed max 1.35/1.50/1.60, adapted elements 1/2.

No transplant selection is approved. Recover the old patch and results before concluding prior work.


## Fifth audit pass: target architecture and lifecycle map (2026-11-29)

**Port target confirmed by user:** Hermes implementation should be Java directly, packaged in `smali_classes2` / `classes2.dex`. Original Smali is only thin, narrow hooks calling Java entry points. D8 migration is abandoned. Earlier “red” classification means direct transplant has broad dependencies, not that implementation must be Smali: extract Java Core and adapt game-facing contracts.

Per-feature audit checklist: algorithm; EK dependency; adapter contract; Smali hook; Java entry; dex2 packaging; headless tests; in-game verification.

Source lifecycle surfaces: new game reset; load reset + separate memory restore; save snapshot; level load tick/unload transient cleanup; sleep propagation; confirmed hero damage observation; NPC death memory/evolution; spawn replacement before NPC assembly; NPC modifiers on construction and after restore; AI tick/decision seam.

Persistence source protocol: existing GameVariables; bounded JSON snapshot (areas/factions/evolution); 65,536-byte max; packed integer keys `GL_ai_mem_b_N` plus length/CRC/version; current area prioritized; v3 validation plus legacy v1/v2; invalid optional memory should not break main save; refresh loaded NPC modifiers after restore. Later SimCore save/load ordering connects these operations, but active Smali callsites are not yet verified.

**Important gap:** original game-facing `MemorySystemHooks.onSaveGame` is a placeholder/no-op; the separate MemoryPersistence implementation is not proof of wiring. Verify actual save/load hooks and order in active Smali.

Candidate hook seams: new-game/session creation; save before serialization; load after state/NPC restore; level install/unload; rest/sleep; confirmed damage; final NPC death; spawn definition before assembly; NPC construction; AI update. None have yet been matched to current active Smali.

Next: continue source flow/adapter contract audit, then match seams to refreshed active Smali. Existing Hermes patch/results bundle remains missing and must be recovered/re-uploaded.


## Sixth audit pass: existing classes2 framework

Current `EK ENB 3.0_src.zip` has confirmed lifecycle hooks through `smali_classes2` Mod framework:
- Bootstrap at ExiledKingdoms.smali:1140.
- Per-frame at e/a/b/b.smali:5246.
- Save at Serializer.smali:2089.
- Load at Serializer.smali:667.
- New game at GameData.smali:1351.
- Level loaded at GameLevel.smali:1497.

Module callbacks support initialize, new-game, before-save, after-load, level-loaded and frame. ModContext only exposes logging/error, not game state. Use this framework for lifecycle, but direct narrow Smali hooks are still needed for combat damage/death, spawn, NPC construction and AI decisions. Java-to-dex conversion pipeline remains unresolved; existing classes2 cross-dex references are precedent, not proof of compiler/toolchain. No D8 plan.


## Seventh audit pass: active AI/death/spawn seams

- Existing AI bridge: `MobBrain.smali`, called from `PatrollerAI.a(I)V` (AI update) and `PatrollerAI.a(AI$NPCState)V` (state transition). Hooks: aggro, combat tick (boolean may short-circuit vanilla), attack, target-lost, idle tick (boolean may short-circuit). Currently used partly for Fury PassiveSchoolXP; placeholder callbacks exist.
- Death candidate: `MapActor.a(ActorState)V` sets state, invokes `W()`, then has existing DEAD+NPC hook for Fury death observation. Potential Hermes event seam; ensure duplicate guard.
- Regular spawn candidate: `MonsterSpawn.y()V`, Spawn copy around line 1233 and NPC constructor at 1344.
- Separate construction path in same method at 1505 must be classified.
- Follower restore: `GameLevelData.m()V` NPC constructor at 3488, not ordinary evolution spawn.
- Summon: `SkillActions.a(Character,String,int,int)V` NPC constructor at 1318, not ordinary map spawn.

Avoid a global NPC(Spawn) replacement hook: current constructor callsites are these distinct spawn/restore/summon flows. Apply evolution only to intended ordinary spawner path. Source callsites are confirmed; no patch/build/runtime test performed.


## Eighth audit pass: damage-observation seam candidate

`Character.a(String,int,String)V` action method's ATTACK branch has a successful-hit path around line 7359 where missing-HP delta is computed and existing PassiveSchoolXP hit callbacks run around 7366-7377. Local values include a target-ID candidate and damage delta. Potential Hermes observation seam is after confirmed success, resolve target ID to NPC, and record. Must trace callers/data flow first; do not hook attack start, misses or no-damage branches as confirmed hits. Exact payload semantics remain unverified.


## Ninth audit pass: Core/Adapter architecture

Dependency inspection confirms SimCore Hermes is built on large internal world/state contracts (`WorldNode54`, state components, `WorldRoots`, `Handles97`, actor/level/skill/presentation cores). Do not port this schema graph wholesale. Extract behavior into Java Core and map active EK fields/events via adapters.

**Layer A rule candidates:** HermesTuningRules; EvolutionRules; AreaMemoryRules; stateless MobBalanceBudget formulas; DynamicSpawnRules eligibility; MobMemoryRules reset/health helpers. MobMemoryRules reset deliberately preserves leashReturning and nextDecisionAt.

**Layer B Java state:** area/faction memory, rumors/observations/squad knowledge, personal memory, evolution progress, Nemesis profile, adaptation history. Define ephemeral identity state vs save-backed stable state explicitly.

**Layer C adapters:** actor/NPC fields and identity; world/level (area/time/geometry/traps/LOS/navigation); event payloads; presentation/localization; persistence/GameVariables with version, bounds and failure handling.

Port complexity: rules/config low; evolution and area memory medium; Mob AI, encounter/squad/spatial, Nemesis, companion, ecosystem and adaptation high due to game-world adapters and event hooks.

Suggested implementation order (still research only): Java foundation/config/diagnostics; persistence lifecycle; memory; evolution + ordinary spawn; Mob policy + AI bridge initially observational; tactical spatial/encounter; Nemesis and companions. Existing SimCore classes are behavior references, not drop-in classes. Current active descriptors/payloads and recovered prior patch are prerequisites. No code/build/test performed.


## Eleventh audit pass: adapter field map (2026-11-29)

Current active Smali verifies:
- Actor identity: `GameObject.m()I` returns `uniqueID`; `GameLevel.a(I)` / `b(I)` resolve actors by ID. NPC lookup uses `GameLevelData.w()`.
- NPC collection: `GameLevelData.w()` is the NPC list, not a generic map-actor list.
- Position: `MapObject.x/y` are public ints; `q()Coords` is object coordinates. `MapActor.G()Coords` returns destination, so it is not automatically current position.
- HP: `Character.sheet.stats`; `CharacterStats.h()I` = missingHP; `f()I` = max HP plus modBonusHP. Current HP derivation (max-minus-missing) needs edge/cache validation.
- Target candidate: NPC `detectedEnemyID` is not yet confirmed universal target; `Character.lastTargetHit_id` is hit history, not target selection.
- Faction candidate: GameObject `worldfactions` and `n()[I`; semantics/order/null handling not traced yet.
- Area/clock: GameData public `CurrentLevel`, `currentMapName`, `realTime`; private `gameTime` via `q()D`. Units and timing semantics still unresolved.
- State: `MapActor.J()ActorState`, public stateRelativeTime/speedX/speedY/facing.

These are verified field/descriptors, not yet a safe adapter. Continue tracing faction, clock, current position while moving, target, and read safety before coding.


## Twelfth audit pass: active semantics confirmed (2026-11-29)

- **Faction:** primary worldfaction; worldfactions is a two-slot array. n() returns the live mutable array; adapter must copy values. a([I) checks nonzero slot intersection (membership), not hostility. b([I) copies faction slots. Hostility is separately defined by WorldFaction.hostileFactions and WorldFaction.a(int). Faction text resolver supports #civilian#, #guard#, and dual IDs; unknown maps to fallback 105. WorldFaction.g() classifies codes below 100 only.
- **Clock:** GameData.a(float) increments gameTime; hourly threshold 45 units, daily 1080 units, new game starts at 810, rest adds 270/540. Therefore 45 game-time units/hour. Hermes hours must convert ×45. realTime is separate; C() rounds realTime/60 to minutes, but accumulation source is still untraced.
- **Position:** MapObject.q() refreshes cached Coords from public x/y each call. It is current position. MapActor.G() is destination; AI compares them for arrival.
- **Target:** NPC.g(int) is guarded aggro/target acquisition and sets detectedEnemyID only if zero. PatrollerAI reconciles detected target with AI targetActorID in limited cases and validates state. Target-loss callback exists. Not yet universal across every AI class. lastTargetHit_id is separate hit-history/cleanup field.
- **Adapter safety:** copy faction slots and coordinates immediately; NPC list is live mutable, snapshot IDs or iterate defensively on main-thread hooks; avoid retaining mutable arrays/Coords/list references.

Remaining: realTime accumulation source, complete target semantics across AI types, hook timing/read safety.


## Thirteenth audit pass: realTime and target variants

- `GameLevel.a(F)V` is the active level update method. It adds frame delta p1 directly to `GameData.realTime` after sprite updates and duplicate-ID check. `GameData.C()` rounds `realTime/60` to minutes. Caller delta scale is not yet traced, so do not claim real seconds.
- Patroller AI uses inherited `AI.targetActorID` and reconciles it with NPC `detectedEnemyID` in limited branches.
- CompanionAI has its own private `targetActorID`, separate from inherited field and NPC detected target. It resolves through GameLevel lookup and state-dependent transitions. Some transitions copy detectedEnemyID into this target.
- CivilianAI reads detectedEnemyID in a state-dependent proximity/detection branch; this does not prove a universal combat target.
- Snapshot must keep detected target, AI target and last-hit target separate. A candidate resolver should carry source (NPC_DETECTED/PATROLLER_AI/COMPANION_AI), validate lookup/state/alive/relationship, and avoid direct access to CompanionAI private field absent a narrow accessor hook.

Remaining: trace frame delta scale, complete AI target variants, hook timing/read safety.


## Fourteenth audit pass: frame timing and hook order

- Active frame method `e/a/b/b.a(F)V` accepts frame delta p1 and gates update by `1/p1 >= 4` (p1 <= 0.25). It calls `GameLevel.a(F)` then `ModHooks.onFrame(F)`.
- `GameLevel.a(F)` increments `GameData.realTime` by p1. Thus realTime is frame-delta accumulated runtime elapsed; likely seconds-like under the frame delta contract, and `C()` divides by 60. The method itself doesn't label units, so keep this caveat until external caller contract or instrumentation confirms.
- Existing `ModHooks.onFrame` is after level update/realTime accumulation. This is a suitable observational snapshot seam. Guard nulls and snapshot primitive data; don't mutate live actor lists.
- No new hook needed for observational sampling; source wiring confirmed, not runtime tested.


## Fifteenth audit pass: actor identity scope

- GameObject constructor assigns uniqueID from `GameLevel.d()`. `GameObject.o()` also reallocates ID.
- `GameLevel.d()` increments current `GameLevelData.lastID`; counter is level-data scoped and loaded/restored with the area data.
- Therefore uniqueID is not a global process-wide identity. Use `(area/map ID, uniqueID)` for runtime Hermes actor keys. Persistent personal profiles should use stable spawn/definition identity and explicit respawn/rebind rules, not actor ID alone.
- GameLevel initialization performs duplicate-ID validation across NPCs and map sprites and can regenerate duplicate IDs. Runtime IDs may therefore be repaired; do not assume immutable without a lifecycle policy.


## Sixteenth audit pass: NPC lifecycle and identity (2026-11-29)

Ordinary map spawns are created by MonsterSpawn.y(). The marker's object ID is assigned to NPC spawnerID via NPC.v(int); that method resolves the marker and stores its location as NPC spawnPos. NPC.spawn_id is the Spawn definition ID, not instance-unique. Marker unique_tag is copied when non-empty. Marker tag is copied, but empty marker tags get a random generated hex tag, so don't use that as durable identity.

Ordinary NPC respawn delay is copied into NPC.respawnTime; death schedules the RESPAWN action using spawnerID, and the marker action handler checks conditions before spawning again. Candidate persistent identity: area/map + marker/spawner ID + spawn definition ID, optionally unique_tag. Runtime identity remains area/map + uniqueID. Marker-ID persistence/stability still needs verification.

Different origins must remain distinct:
- Ordinary marker spawn: MonsterSpawn.y(), spawnerID and respawn path.
- Event-location secondary NPCs: separate construction inside that spawn method, no shown primary spawnerID assignment.
- Summons: SkillActions explicitly marks summoned=true.
- Follower restoration: GameLevelData marks dismiss-time followers respawned=true and summoned=true.

No global NPC constructor hook. Use origin-specific hooks. Death observation should not replace NPC.E(); use guarded event observation at the DEAD-state path. No patch/build/runtime test.

Next: verify map marker ID serialization/stability and actor removal/despawn semantics; trace event secondary identity and death-hook timing.


## Seventeenth audit pass: removal and persistent marker IDs

GameLevelData cleanup removes NPCs from its live list when GameObject.destroy is set, clearing the flag first. This is cleanup, not a reliable death signal; dismissal/despawn can also remove actors. Use the DEAD-state event candidate for death and prune runtime actor tables on sampling/level cleanup.

GameLevel.d() increments GameLevelData.lastID; the data constructor initializes it to zero and reset sets it to one. The active archive has no direct lastID serialization reference. Marker/spawner ID is confirmed as a runtime link, but save/load stability is unconfirmed and deterministic reconstruction is only an inference.

Updated identity policy: runtime actor = area/map + uniqueID; runtime marker link = area/map + spawnerID; persistent marker profile = area/map + explicit unique_tag or a stable descriptor (spawn_ID, coordinates, relevant marker properties) with collision handling. Do not treat spawnerID or generated tags as durable without proving stability.

No patch/build/runtime test. Next: trace marker parsing/ID assignment order and distinguish death, dismissal, despawn/removal paths.

## Eighteenth audit pass: map marker construction

MonsterSpawn objects are constructed during map/game initialization and inserted into GameLevelData.spawns. Their IDs are allocated through GameObject construction and the current area's lastID counter, so the marker ID is tied to current map object construction order. No direct durable serialization of marker IDs or lastID was found. Stable load order may reproduce IDs, but this is not a contract.

Persistent identity should not depend on marker runtime ID: use explicit unique_tag where available; otherwise a deterministic descriptor using map ID, spawn definition ID, coordinates and relevant configuration, with collision detection. Keep spawnerID as a current-map runtime link.

Confirmed construction/registration and allocator source; unresolved parser order, stability after content changes and descriptor collisions. No patch/build/runtime test.

## Nineteenth audit pass: death hook ordering

MapActor.a(ActorState) writes state first, calls virtual W(), then invokes the existing PassiveSchoolXP death observer when the requested state is DEAD and the object is an NPC. This confirms a narrow observational hook after the state write and W(), before the setter returns.

Hermes must not replace this setter/W(). Deduplicate death observations by area + uniqueID and lifecycle generation; repeated DEAD assignment may produce duplicate callbacks. Re-arm only on a confirmed transition out of DEAD if actor reuse/revival exists (still untraced). Only NPCs should enter Hermes death events. Snapshot primitive fields; no tactical processing or collection mutation inside the state setter. No patch/build/runtime test.

## Twentieth audit pass: spawn gates and lifecycle distinctions

MonsterSpawn action handler handles SPAWN and RESPAWN. Both check Party spawn/unique-tag suppression and marker spawn conditions. RESPAWN sets marker markRespawn=true before calling y(). y() checks day/night cycle and may return without creating an actor. Quest/event branches and rare/uncommon selection can alter the final spawn definition; capture the final selected spawn_id, not merely the marker's initial value. The routine also has a party NPC reuse/relocation branch, which must be treated separately from a fresh ordinary spawn. Ordinary NPC construction assigns spawnerID; unique_tag copies only when nonempty; respawned is set from markRespawn.

GameLevelData.a() condition-checks marker/NPC links and marks NPC destroy when its matching marker becomes inactive. GameLevelData.i() removes DEAD-state NPCs from the live list. GameLevelData.k() bulk-clears level collections during reset/unload and resets existing mod hooks. These are distinct lifecycle paths, not equivalent death events.

Hermes lifecycle taxonomy: death, condition/marker removal, reset/unload, party-NPC reuse/relocation, summon/follower restore, and ordinary respawn must be separate. Hook spawn decision after eligibility gates and final definition selection, before NPC assembly; special party-NPC reuse needs separate policy. No patch/build/runtime test.


## Twenty-first audit pass: construction boundary

MonsterSpawn.y() selects/adjusts the Spawn definition, copies the Spawn record, applies marker overrides (conversation/wander/name/portrait and others), loads animation, then constructs the primary NPC. After construction it copies marker tag, assigns marker ID through NPC.v(int), sets coordinates, inserts into GameLevelData and initializes; further marker overrides/flags are then applied (facing, visibility, faction, unique_tag, reward, conversation trigger, skills, respawned, cycle).

Evolution should conceptually select the replacement **after eligibility/final definition selection but before NPC construction**, while preserving original downstream override order. Early replacement may be overwritten by quest/marker logic; late mutation risks bypassing constructor-derived stats. Keep MonsterSpawn.y() as owner of assembly and add narrow selection bridge plus post-construction observation hook.

Event-location secondary actors are directly constructed from separate Spawn copies, offset around primary actor, inserted/initialized and then inherit the primary actor's faction slots. They do not receive primary spawnerID/tag/unique_tag in the observed path. Treat as event children/ephemeral actors, not primary persistent spawn profiles, unless a deterministic event identity is explicitly designed.

No patch/build/runtime test.


## Twenty-second audit pass: HP=0 is not final death

Current source audit confirmed that MapActor.N() merges states e and j; only exact e is removed by GameLevelData.i(). MapActor.E() sets e only if N() is false. State assignment calls W() and the existing Fury observer when state e is assigned to an NPC, so repeated assignments need Hermes dedupe.

NPC.E() has recoverable branches: regeneration condition, immortal effect, or companionSpawn sets state j, AI state e, schedules RECOVER after 8 game-time units and returns. Ordinary branch proceeds with reward processing and superclass MapActor.E(). NPC.a(F) has a party-follower HP=0 branch that assigns e and schedules RECOVER after 1 game-time unit; this special e-state recover path is an exception that requires scheduler-order verification. RECOVER can reschedule after 5 game-time units if position is blocked, otherwise restores state b and AI b; party recovery restores half HP, another branch restores full HP.

GameLevelData.i() removes exact-e NPCs, calling Fury removal observer before iterator removal. State j survives. GameLevelData.k() bulk reset/unload is not death; marker-condition removal is also separate.

Hermes rule: never infer final death from HP=0 or MapActor.N(); distinguish e, j, recover, removal, condition cleanup, reset/unload, respawn and actor reuse. No patch/build/runtime test.


## Twenty-third audit pass: RECOVER queue ordering

GameObject delay scheduling routes through MessageRouter. The queue stores delivery times and sorts; GameLevel frame advances game time, dispatches due messages through MessageRouter.c(), then continues map-sprite updates. RECOVER is delayed: 8 game-time units for NPC.E() recoverable j-state branch, 1 for party follower HP-zero e-state branch, and 5-unit retry when blocked.

GameLevelData.i() exact-e removal was found on the screen/level save-state path before Serializer capture, not established as a per-frame cleanup. Therefore e-state+RECOVER after 1 unit might recover before removal depending on timing, but this is not yet proven across every lifecycle path.

Hermes event model should separately record e assignment, j/downed, recovery scheduling, successful recovery to b, list removal, condition cleanup, reset/unload. No patch/build/runtime test.


## Twenty-fourth audit pass: dead-NPC cleanup cadence

Archive-wide search found only one direct `GameLevelData.i()` call, in the save flow immediately before `Serializer.f()`. That method removes exact state-e NPCs, calls the Fury removal observer, and leaves state-j NPCs in the collection. NPC add path is `GameLevel.a(NPC)` -> `GameLevelData.a(NPC)` append -> `NPC.M0()` initialization. `GameLevelData.k()` is bulk reset/load/new-game collection clear and MessageRouter clear, separate from death.

`GameLevel.a(F)` advances game time and dispatches MessageRouter, then visibly updates MapSprite list, not NPC list. The frame loop then calls mod hooks and other rendering/visibility systems. The actor frame/update loop is still being traced; do not assume exact-e actors are removed immediately or per frame. Candidate death observation and registry removal must remain separate events. No patch/build/runtime test.


## Twenty-fourth audit pass: main frame ordering (partial)

Main screen frame `e/a/b/b.a(F)` invokes `GameLevel.a(F)` then `ModHooks.onFrame(F)`. Active gameplay GameLevel prepares cached lists, updates GameConsole, advances GameData game time, dispatches due messages with MessageRouter.c(), then explicitly updates the separate GameLevel.d MapSprite list via MapSprite.a(F), and later updates realTime. MessageRouter dispatches earliest messages while deliveryTime <= current game time, removing each before receiver resolution/delivery.

List preparation copies GameLevelData.npcs into GameLevel.c, appends Player, and separately obtains MapSprite list into GameLevel.d. The explicit MapSprite update loop is d, not NPC snapshot c. Hermes frame hook is after time advance, due-message dispatch, and explicit MapSprite update. NPC actor update/AI cadence/order remains unverified.

GameLevelData.i() exact-e cleanup is in screen initialization/area-transition save path before serializer capture, not proven per-frame. No patch/build/runtime test.


## Twenty-fifth audit pass: actor-cache consumers

GameLevel.c is a cached actor list containing NPCs and Player; GameLevel.d is a separate MapSprite list. Audited GameLevel.c consumers in rendering/visibility/world interaction use faction checks, state N(), position/range, visible-NPC selection, and spatial/collision queries. These findings do not establish c as a per-frame AI/update loop. NPC frame/update caller remains unverified; do not hook Hermes AI/tick to c or assume it is updated at the same point as d. No patch/build/runtime test.


## Twenty-fifth audit pass: actor render-list filtering

GameLevel.c is a MapActor list distinct from GameLevel.d, the MapSprite list updated directly in GameLevel.a(F). Renderer e/a/a/a scans GameLevel.c for NPCs, filtering actors for MapActor.N() (state e or j), invisible actors, and party NPCs (NPC.P()); eligible NPCs enter a render list. This confirms down/dead states suppress NPC rendering but does not mean registry removal or that AI/update stops. The actor update loop is still being traced. Keep visual suppression, death observation, list removal and reset/unload as separate events. No patch/build/runtime test.


## Twenty-sixth audit pass: RECOVER dispatch and removal

MessageRouter.c() resolves the receiver by GameLevel.c(receiverId) and calls generic GameObject.a(name, sender, data, DamageData) dispatch. RECOVER is thus handled through the object's action handler after queue removal, not by scheduler mutation. Exact-e NPC cleanup method GameLevelData.i() is only located in screen initialization/area-transition save flow before serializer capture; no per-frame invocation is found so far. This narrows the e-state follower RECOVER path because immediate cleanup between state assignment and delayed delivery is not established. Message delivery occurs after game-time advance and before Hermes onFrame in the main screen frame, so a due RECOVER may restore state before frame sampling. Observe state assignment and restoration separately. Source audit only, no patch/build/runtime test.


## Twenty-sixth audit pass: NPC frame tick and cleanup correction

Resolved the update loop: GameLevel.a() rebuilds GameLevel.c (NPCs + player) and GameLevel.d from GameLevelData.y() composite MapSprite list. GameLevel.a(F) advances game time, dispatches MessageRouter, then iterates d and calls virtual MapSprite.a(F). NPC overrides a(F), so NPC tick runs through d. NPC.a(F) handles down-state N() branches, then calls Character.a(F); Character.a(F) updates skills and MapActor.a(F).

GameLevelData.y() performs destroy-flag cleanup while composing the MapSprite list, including removing destroy=true NPCs from the registry. This is per-frame ordinary cleanup. State e alone is not removed by this path. GameLevelData.i() is a separate save cleanup that removes exact-e NPCs. Pass 24 was incomplete: it missed destroy-flag removal in y(); corrected here.

NPCs in state e may remain in registry and tick through frame list while rendering filters e/j. Distinguish state e death observation, state j down/recovery, destroy-flag removal, save cleanup, render filtering and reset/unload. Follower e+RECOVER is plausible before save cleanup when destroy is not set, but exact scheduler order still needs full trace/test. No patch/build/runtime test.


## Twenty-seventh audit pass: destroy-flag cause taxonomy

NPC destroy writes traced: dismiss flow `NPC.F0()` and marker/condition cleanup `GameLevelData.a()`. F0 displays DISMISSED, removes follower from Party, sets destroy=true, and schedules later dismissal action. Registry removal is performed by `GameLevelData.y()` composite-list cleanup. `GameLevelData.a()` marks an NPC destroy when its linked marker ID matches and MonsterSpawn.v() reports inactive; also conditionally removes StaticNPC when spawn conditions fail. ScriptedAction contains generic tagged MapActor and StaticNPC destroy writes; branch-specific action taxonomy remains to be audited.

Destroy cleanup resets destroy=false then removes the NPC from registry, so destroy cause must be captured before cleanup if Hermes needs it. Never treat this as a combat kill. Distinguish death e, down/recover j, dismiss, marker/condition cleanup, scripted tagged destruction, save cleanup and reset/unload. No patch/build/runtime test.


## Twenty-eighth audit pass: ScriptedAction despawn

Verified enum mapping and switch: ScriptedAction `NPCDespawn` marks matching tagged MapActor entries in GameLevel.e() destroy=true and tagged StaticNPC entries in GameLevel.k() destroy=true. Exact trimmed tag match; Player.numActivables reset. It is scripted tag-based removal, not combat death. The `Detect` branch calls MapSprite.y() on matching tags; it is not a destroy branch. NPC.F0() dismissal, marker-condition cleanup, NPCDespawn, save-time exact-e cleanup and reset/unload are separate lifecycle causes. Archive-wide destroy writes on Loot/effects/plants/player/projectiles/traps are unrelated to NPC lifecycle. No patch/build/runtime test.


## Twenty-ninth audit pass: dismiss/despawn details

NPC.F0() shows DISMISSED, calls Party follower cleanup, sets destroy=true, and schedules delayed dismissal action after 1.4 game-time units. ScriptedAction NPCDespawn (ordinal 25, verified switch branch) matches trimmed tags in MapActor and StaticNPC lists, marks destroy=true, and resets Player.numActivables; can affect multiple same-tag objects. Detect (ordinal 58) calls MapSprite.y() on matching objects without destroy. NPCTryToDespawn ordinal 59 is unresolved against its switch implementation; don't use as evidence yet. NPC destroy causes confirmed: dismiss and marker-condition cleanup; GameLevelData.y() performs destroy removal and resets flag. Save-time exact-e cleanup remains distinct. No patch/build/runtime test.


## Thirtieth audit pass: NPCTryToDespawn correction

Corrected previous ordinal mapping: enum ordinal59 maps to switch `pswitch_2b`, not `pswitch_2a` (shop UI). NPCTryToDespawn scans matching tagged MapActors and calls MapSprite.y(); scans matching StaticNPCs and calls y(), then a separate matching StaticNPC pass sets destroy=true. Exact intent of the extra static pass remains unconfirmed. MapSprite.y() checks x/y absolute differences from Player against 224 units: if either is >=224, marks destroy; if both <224, schedules TRY_TO_DESPAWN after 2 game-time units. Character TRY_TO_DESPAWN handler calls MapSprite.y() again. This is distance cleanup, not death. Detect ordinal58 was misread earlier; correct branch is detection feedback, not tag-based despawn. NPCDespawn ordinal25 remains tag destroy. No patch/build/runtime test.


## Thirty-first audit pass: scripted NPC state/movement commands

Tag commands confirmed: NPCGoTo resolves named map-object Coords and updates matching MapActor destination/route; NPCSpawn invokes matching MonsterSpawn.y() (normal spawn gates still apply); NPCHostile calls NPC.B0() (patroller AI/faction transition, skips state e); NPCFollow with tag calls NPC.z0() and teleports matching NPC coordinates to Player, sets companion AI/faction and party/candidate bookkeeping; empty-tag variant acts on current companion. NPCAttack changes current companion attackStrategy (never/defend/close/all). NPCWait/DontWait toggle companion wait. NPCStopFollowing/Disband call NPC.O0(), restoring AI type/faction from spawn definition. NPCMoveRandom saves current position as spawnPos, sets wander distance 128, calls A0(), disables AI, schedules ENABLE_AI after 4 game-time units. These are state/position/faction/party transitions, not object construction or combat death; tag matching may affect multiple actors. No patch/build/runtime test.


## Thirty-second audit pass: summons and Party lifecycle

Summon ScriptedAction delegates to SkillActions.a(Character,String,int,int), which creates a new NPC from a copied Spawn, inserts/registers/initializes it, sets summoned=true and respawned=true, dismissTime=gameTime+duration, outsider=true and UI effect. New runtime uniqueID. Depending on caster context it can use tag `player_summon` and NPC.z0() companion/faction/Party bookkeeping, or inherit caster faction slots. Temporary summon is distinct from marker spawn/follower restore.

DisbandAll calls Party.a(): active companion and every NPC where P() true are destroy-marked; activeCompanion/followers cleared. Not kills; removal happens in destroy cleanup. ResetCompanion calls GameData.F(), resets active companion sheet/skill levels and increments reset counter; no recreation/ID change observed. PlanarBinding heals current Party.g() NPC by 80 if not N(). Recall/Teleport branches are player checks/actions only. DisbandParty ordinal34 maps to return-only pswitch_0 (no-op in this dispatcher). UpgradeCompanion mutates companion skills, no lifecycle change in inspected branch. No patch/build/runtime test.


## Pass 33: transitions, follower snapshots and runtime-ID churn

Level transition saves the current level (GameLevelData.i() then Serializer.f()), records player area, updates Party follower snapshots via GameLevelData.o(), clears level collections (k()), changes CurrentLevel and loads/initializes the target. Follower records are partial snapshots: spawn_id + serialized tag/conversation/name/portrait/wander/conditions, missing HP, dismiss time and last level. o() matches live NPCs by spawn_id+tag and refreshes missingHP/dismissTime/lastLevel.

Follower restore (GameLevelData.m()) either matches an existing NPC by spawn_id+tag and removes the duplicate follower restore record, or constructs a fresh NPC from copied Spawn plus overrides, assigns tag, player coordinates, spawner ID 0, faction, registers and initializes it. Fresh runtime uniqueID. It restores missingHP/lastLevel; if dismissTime>0 it restores dismissTime and flags respawned/summoned/outsider. This is reconstruction, not object continuity.

Active Party companion is relocated during level setup, gets NPC.v(0) and GameObject.o() (new runtime ID), then faction/AI/register/init/recovery setup. Other observed o() callers: Party NPC reuse/relocation in MonsterSpawn.y(), duplicate-ID repair in GameLevelData.b(), duplicate-ID repair in GameLevel.a(F). Runtime IDs are therefore mutable and level-local, not durable identity.

Identity policy: profiles must distinguish ordinary marker spawn, Party follower reconstruction, active companion relocation, summons, event-child NPCs. Stable marker identity is map/area + marker identity/descriptor with collision handling and final definition/context. Follower requires separate persistent Party/follower identity. Runtime key remains area + uniqueID + lifecycle generation and must be rebound after restore/reallocation. Source audit only; no patch/build/game test.


## Pass 34: Party registration identity keys

NPC.z0() sets companion AI/faction and timing. If companionSpawn is true it registers in Party companions; otherwise, if NPC.P() is false, it creates a Party follower snapshot from spawn_id and NPCSerializedSpawnData (conversation/name/portrait/tag etc.). Party active-companion registry and lookups/dedup use spawn_id only. Party follower snapshot dedup uses spawn_id + tag + name (with permissive null/name handling). These are vanilla Party bookkeeping keys, not robust Hermes identity IDs.

Follower fields are reconstruction data and not guaranteed unique: tag can be empty/randomized on ordinary marker spawn; name may be localized/overridden. Several Party helper paths use tag-only matching, and summon cleanup/expiry checks tag contains "summon" then looks up by tag. Hermes must not inherit these broad lookup semantics as profile identity. Keep logical profile separate from Party membership and runtime actor binding. Source audit only; no patch/build/game test.


## Pass 35: persistence envelope and independent state layers

Serializer.SaveGame creates SaveGameData containing GameData (Party follower/companion records), GameLevelData (live NPCs/objects) and MessageRouter queue, then serializes the envelope. LoadGame restores GameData first, initiates transition to saved CurrentLevel, applies saved leveldata, then revalidates/initializes level state. Level-only Serializer.f() serializes GameLevelData separately; transition sequence saves level, updates Player remembered area and Party follower snapshots via GameLevelData.o(), then unloads/clears the level and switches CurrentLevel. Do not assume level-only save commits Party follower snapshots into the main save file. Hermes must reconcile Party records and level NPC state explicitly and idempotently; they are independent sources, and restored actors can receive new IDs. Source audit only; no patch/build/game test.


## Pass 36: correction on marker IDs and saved-level durability

Bundled LibGDX Json reflection walks class hierarchy and serializes non-static, non-synthetic, non-transient fields after making fields accessible. Thus protected GameObject.uniqueID and GameLevelData.lastID are included in level JSON. Serializer.f() writes full GameLevelData; saved-area load restores the object including allocator and object IDs. Fresh map initialization/reset calls GameLevelData.C() to set lastID=1, and construction allocates IDs in order through GameLevel.d(). Marker IDs are therefore construction-order-dependent across fresh reconstruction/reset, but preserved inside a saved-level snapshot. Correction to earlier broad wording: marker IDs are save-local durable, not globally durable. Hermes can use marker IDs for association while restoring the same saved area snapshot, but persistent profiles need area + stable marker descriptor/unique_tag with collision handling; runtime actor IDs remain separate. Source audit only; no patch/build/game test.


## Pass 37: spawn marker fingerprint and mutable fields

Map parser populates marker coordinates, tag, conditions, quest/event location/spawn, explicit unique_tag, faction, name/facing and spawn-table context. Marker unique_tag is separate from tag and copied to NPC only when non-empty; strongest optional persistent hint, collision-check in area. Empty tag is randomized to hex by MonsterSpawn.y() and written back, so not stable across fresh reset. Marker spawn_id mutates for rare/uncommon selection and dynamic quest/event variants; do not use current spawn_id alone as original definition.

Fallback profile fingerprint: area/map ID + coordinates + marker type + original/base/variant spawn descriptor + quest/event context, with collision handling. unique_tag primary when present; tag/name/faction only supporting evidence because mutable/overridden. Source audit only; no patch/build/game test.


## Pass 38: load reconciliation removals are not deaths

GameLevelData.a(savedData) installs saved level data then filters NPCs. In normal load mode it removes records matching Party followers by spawn_id+tag OR NPC.I0() (AI instanceof CompanionAI). In Serializer loading mode, active companion saved duplicate is removed by spawn_id, then current Party companion is re-IDed/rebound and initialized. These are Party restoration/reconciliation filters, not death/despawn. Hermes needs a PARTY_RESTORATION/SAVED_LEVEL_RECONCILIATION lifecycle class and must not infer death from saved NPC absence until Party reconstruction is accounted for. Source audit only; no patch/build/game test.


## Pass 39: saved-area validity and reset

Ordinary transition restoration (Serializer.e=false) checks NPC lastTick range: max lastTick must not be ahead of current gameTime; oldest positive lastTick + 1080 game-time units must not be strictly less than current gameTime (24 game-hours on verified 45 units/hour scale). Empty spawn list can also be invalid when map loader reports expected spawn markers. Invalid state sets GameLevelData.c and transition resets/reconstructs the area. Full save/load (Serializer.e=true) bypasses this age check and follows active-Party companion reconciliation. Treat area-state expiration/reset as LEVEL_RESET/AREA_SAVED_STATE_EXPIRED, not death or profile deletion. Source audit only; no patch/build/game test.


## Pass 40: downed follower snapshot ordering

Transition runs GameLevelData.i() before level serialization and later GameLevelData.o() captures Party follower snapshots. i() removes exact ActorState.e NPCs; o() resets missingHP and dismissTime to 0 before matching live NPCs by spawn_id+tag, but does not reset lastLevel. If a downed follower was removed first, snapshot fields remain zero and lastLevel may remain stale. Restore applies missingHP/dismissTime only when >0. Source suggests downed followers can be reconstructed without prior HP deficit/dismiss timer; runtime behavior not tested. Hermes should observe/capture before vanilla cleanup, not trust post-cleanup Party snapshot. No patch/build/game test.


## Pass 41: random tag / follower restore duplicate risk (unconfirmed)

Empty marker tag is randomized by MonsterSpawn.y() and written to marker/NPC. Party spawn suppression checks spawn_id+tag; follower reconstruction matches existing NPC by spawn_id+tag; follower snapshot retains old tag. Fresh marker reconstruction can generate a different random tag, so if marker activation and follower restore overlap, matching/suppression can fail and duplicate logical NPC instances may occur. Activation ordering is not yet proven. Required test: recruit empty-tag marker NPC, transition, force area reset/fresh map reconstruction, inspect NPC count/tags through marker spawn and follower restore. This is a hypothesis, not a confirmed vanilla bug. No patch/build/game test.


## Pass 42: spawnerID origin association

NPC.H0() getter and v(int) setter expose spawnerID. Positive ID resolves map object and stores marker coordinates as spawnPos; zero/nonpositive uses NPC coordinates. Ordinary MonsterSpawn.y() assigns marker uniqueID. Follower reconstruction explicitly sets spawnerID=0; active companion relocation also clears marker link. Summons/event children are independent creation paths. spawnerID is private but serialized by bundled Json reflection. Treat positive marker link as saved-area association only; lifecycle source classes: MARKER_BOUND, PARTY_RECONSTRUCTED, SUMMON, EVENT_CHILD, INDEPENDENT. No patch/build/game test.


## Pass 43: Party hidden state

Party.k() sets hiddenFollowers=true, saves activeCompanion into hiddenCompanion if present, then clears activeCompanion. Party.p() clears hiddenFollowers, restores activeCompanion from hiddenCompanion, then clears hiddenCompanion. GameLevelData.m() skips normal follower restore while hiddenFollowers=true; active companion restore also skipped because activeCompanion is blank. Both Party hide/unhide methods are ScriptedAction-driven. This is scripted suppression, not death/despawn/profile removal; retain profiles and rebind after unhide/reconstruction. No patch/build/game test.


## Pass 44: spawnPos lifecycle

NPC.v(markerID>0) resolves marker and copies marker coordinates to spawnPos. NPC.v(0) refreshes NPC coords and uses its own position. Follower reconstruction and active-companion relocation place NPC near Player then clear marker link with v(0), making spawnPos their restored/player position. Private spawnPos is JSON-persisted in level snapshots but overwritten in these reconstruction paths. It is behavioral leash/reset state, not logical profile identity. No patch/build/game test.


## Pass 45: initial spawn marker activation order is a source gap

Direct MonsterSpawn.y() paths confirmed: SPAWN/RESPAWN message handling, ScriptedAction NPCSpawn, and GameLevelData.q() on day/night transition when cycle/conditions allow and no linked NPC exists. Map parser adds markers but inspected code has no direct y() call; MapItem.E() only updates collision grids. Map assets/trigger scripts are absent from current source archive, so initial spawn activation order relative to follower reconstruction is unknown. Random-tag duplicate remains a possible test case, not a confirmed bug. No patch/build/game test.


## Pass 46: unique_tag semantics correction

NPC death appends non-empty unique_tag to GameData.deadNPCs via GameData.l(String); GameData.g(String) checks contains. Map parser and Conditions use this global GameData list to suppress/recreate static NPC and spawn markers based on persistent death flags. Append is not deduplicated. unique_tag is explicit map property but assets unavailable to assess uniqueness; duplicate tags can couple vanilla death suppression. Hermes may use it as strong supporting identity evidence after area collision-check, but not as UUID; vanilla deadNPCs and Hermes lifecycle/death must remain separate. No patch/build/game test.


## Pass 47: deadNPCs save scope

GameData constructor initializes deadNPCs. Singleton reset/new game creates a fresh GameData, resetting list. SaveGameData serializes GameData, so deadNPCs persists save/load and transitions. GameData.l(tag) appends without dedup; g(tag) contains-check. Scope is save/game-global, not map. Treat vanilla persistent death suppression as separate signal from Hermes profile lifecycle/death/revival; never delete profile solely because vanilla suppresses spawn. No patch/build/game test.


## Pass 48: follower snapshot loses marker unique_tag

NPC.z0() builds follower spawn data from conversationTag/name/portrait/tag and other fields, but NPCSerializedSpawnData contains no unique_tag or spawnerID. Follower reconstruction uses this snapshot and explicitly sets spawnerID=0; original marker unique_tag/provenance are not restored. A recruited marker NPC with explicit unique_tag may therefore reconstruct without that tag, potentially changing vanilla permanent-death flag behavior if it dies after reconstruction (source hypothesis, not runtime-tested). Hermes should preserve origin metadata in its own profile before Party conversion and rebind separately. No patch/build/game test.


## Pass 49: follower snapshot field audit

GameLevelData.m() reconstructs Spawn from Rules.Spawn, applies follower conversation_id, wander_range, optional name, portrait and tag, then places NPC near Player, sets spawnerID=0, player faction, registers/initializes, calls NPC.z0(), applies missingHP if >0, dismiss/temporary flags if dismissTime>0, and lastLevel if >0. NPC.z0() follower snapshot uses conversationTag/name/portrait/tag with fixed empty values for other data fields. Marker conditions/shop/faction overrides, unique_tag, spawnerID and original marker origin are not preserved in follower snapshot. Existing NPC reconciliation is spawn_id+tag only. Hermes should retain its own provenance/profile snapshot across Party conversion. No patch/build/game test.


## Pass 50: Party follower records are not refreshed/merged

Party.a(spawn_id, spawnData) deduplicates by spawn_id + tag + name and returns without updating existing snapshot; otherwise appends a new Follower. GameLevelData.o() refreshes only missingHP/dismissTime/lastLevel. Name changes may fail the dedup key and create another record instead of update. Party records are partial reconstruction data, not a profile DB. Hermes needs its own identity merge/version policy. No patch/build/game test.


## Pass 51: follower removal and dismiss paths

NPC.O0() restores AI/faction from Rules.Spawn and calls Party removal by spawn_id+tag+name (clears activeCompanion on spawn_id match or removes follower record). NPC.F0() shows DISMISSED, calls Party.b(), marks destroy and schedules cleanup. Party.b() removes only follower snapshots whose tag contains "summon" and dismisses matching live NPCs by tag. Party.a(tag) is a separate tag-only follower-record removal. Keep STOP_FOLLOWING/PARTY_DISBANDED, TEMP_SUMMON_DISMISSED, SCRIPTED_TAG_REMOVAL and DESTROY_CLEANUP separate from death. No patch/build/game test.


## Pass 52: DisbandAll membership vs roster

Party.a() marks current active companion destroy, clears activeCompanion, marks current live NPCs with P() true destroy, and clears Party.followers. It does NOT clear Party.companions roster. Therefore DisbandAll removes current membership/follower records/live actors but leaves registered companion roster. Hermes must separate profile, roster, active designation, follower snapshot and live actor; disband is not death/profile deletion. No patch/build/game test.


## Pass 53: companion roster object semantics

Party.a(NPC) sets activeCompanion by spawn_id and deduplicates companions roster by spawn_id only. If an entry already exists, incoming NPC is not replaced; Party.n() upkeep/UI update runs. Otherwise the full NPC object is added. SaveGameData serializes roster NPC objects; level load filters saved level duplicate by active spawn_id and relocates/re-ID/reinitializes Party roster object. Same-spawn_id logical instances cannot be represented separately and incoming instance does not refresh roster object. Hermes must not use this roster key as universal identity. No patch/build/game test.


## Pass 54: direct NPC constructor inventory

Archive-wide Python scan confirms 4 direct NPC constructors: MonsterSpawn.y() primary marker NPC, MonsterSpawn.y() secondary event child, GameLevelData.m() Party follower reconstruction, SkillActions summon. Map parser StaticNPC uses separate StaticNPC class. Saved NPCs are JSON-deserialized; active companion relocation reuses Party roster object. Lifecycle classes: MARKER_BOUND, EVENT_CHILD, PARTY_RECONSTRUCTED, SUMMON, JSON_RESTORED, ACTIVE_COMPANION_RELOCATED. Avoid global NPC constructor hook; use narrow verified lifecycle hooks. No patch/build/game test.


## Pass 55: inactive roster IDs are not live actor IDs

Party.companions stores NPC objects; nonactive roster entries can retain old area-local uniqueIDs and are not current-level actors. GameLevelData.m() active-companion relocation moves Party.c() object to Player, clears spawner link and GameObject.o() assigns fresh current-level ID before init/register. Hermes must separate persistent companion profile/roster from live actor binding; exclude inactive roster from current-level ID indexes and rebind on activation. No patch/build/game test.


## Pass 56: lifecycle identity synthesis and verification matrix

Architecture: Persistent Profile (logical identity/evolution/origin/death history) separate from Party/world membership (roster/active companion/follower snapshot/hidden/summon) separate from Runtime Actor Binding (area + runtime ID + lifecycle generation).

Origin classes: MARKER_BOUND, EVENT_CHILD, SUMMON, PARTY_RECONSTRUCTED, ACTIVE_COMPANION_RELOCATED, JSON_RESTORED; STATIC_NPC separate hierarchy. Events: SPAWNED, OBSERVED, DEATH, RECOVERED, MARKER_CONDITION_REMOVED, AREA_RESET, LEVEL_STATE_EXPIRED, PARTY_HIDDEN, PARTY_RESTORED, STOP_FOLLOWING, SUMMON_DISMISSED, PARTY_DISBANDED, RUNTIME_ID_REALLOCATED. Never collapse removal/suppression/reset/dismiss/disband/death.

Required test matrix: same-area save/load rebind; area transition; expired level reset; unique_tag death flag separate; follower conversion/reconstruction preserves Hermes origin; downed follower captured before vanilla cleanup; active companion re-ID; hide/unhide; DisbandAll membership vs roster; summon expiry; event-child; duplicate ID repair; same spawn_id roster collision; empty-tag marker reset risk; follower reconstruction loses unique_tag. These are test-plan items, not game results. Synthetic tests cover policy/invariants; random tag/marker activation/save-load behavior needs in-game verification. No patch/build/runtime test.


## Pass 57: StaticNPC lifecycle distinction

StaticNPC extends MapSprite, not MapActor/NPC; no AI/combat/ActorState death-recovery and its frame update `a(F)` is empty. It stores display/shop/conversation/script-tag/spawnConditions. Map parser creates it only when conditions pass and a separate persistent-death-tag check (GameData.deadNPCs) does not suppress it; permanent-death tag is checked before construction and not retained on instance. The instance tag is script matching, distinct from death tag. GameLevelData.a() checks saved staticNPC conditions and destroy-marks failures; only one caller found, in saved-area restore, so not per-frame reevaluation. Scripted NPCDespawn calls StaticNPC.y() (no-op override) then explicitly destroy-marks tagged instances; composite-list rebuild removes them. GameLevelData.k() clears staticNPCs on reset/unload. IDs allocated by GameObject constructor are area-local. Keep static residents separate from mobile NPC profiles/tactics/death/recovery. Source audit only; no patch/build/game test.


## Pass 58: StaticNPC renderer visibility and activation

Renderer grid assigns MapSprite.visibleToPlayer and draws StaticNPC via a(Batch). Activable UI includes StaticNPC only when visibleToPlayer=true. StaticNPC.z() returns 18; interaction scan uses axis-wise abs(X/Y) <= z()+2 (20), square threshold, not a proven Euclidean radius. Dialogue panel resolves StaticNPC by script tag and uses runtime ID/name/portrait/Coords. These are UI target handles and renderer/interaction state, not tactical AI or combat observation. Hermes should separate dialogue/resident interaction from mobile tactical behavior. Source audit only; no patch/build/game test.


## Pass 59: StaticNPC profile identity metadata gap

Map parser reads StaticNPC unique_tag and checks GameData.deadNPCs before construction, but unique_tag is not passed to StaticNPC constructor or stored on instance. Constructed object stores coordinates, region/sprite, facing, conversationTag, portrait/gender/name, shop, script tag, ConditionsSet. Instance hook cannot recover unique_tag without parser-boundary capture/map descriptor. Profile identity: area + explicit unique_tag when available with collision checks; fallback descriptor coordinates+region/sprite/facing+conversation+script tag+name+portrait/gender. Runtime uniqueID is area-local only. Map assets unavailable to check uniqueness. No patch/build/game test.


## Pass 60: StaticNPC condition evaluation cadence

Parser evaluates conditions before creating StaticNPC. Saved-area restore invokes GameLevelData.a(), which reevaluates each saved StaticNPC.spawnConditions and destroy-marks false results; only one caller found in GameScreen saved-area restore. StaticNPC frame update is empty and no other condition evaluation references found. Conditions therefore are not continuously reevaluated during active area from observed source. Distinguish CONDITION_FALSE_AT_PARSE, CONDITION_FALSE_ON_SAVED_RESTORE, SCRIPT_REMOVED and AREA_RESET; Hermes should not continuously reevaluate/mutate vanilla presence. Cleanup deferred via composite-list rebuild. No patch/build/game test.


## Pass 61: possible StaticNPC unique_tag suppression gap on saved-area restore (hypothesis)

Fresh map parser checks StaticNPC unique_tag against GameData.deadNPCs before construction. Saved-area restore GameLevelData.a(savedData) rechecks only ConditionsSet; instance does not retain unique_tag. If tag becomes dead after area snapshot, saved restore may retain StaticNPC while fresh parse would suppress it, provided Conditions still pass. Map data and scenario not available; unconfirmed. Required test: save resident area, add tag to deadNPCs, restore area and compare fresh parse/restore. No patch/build/game test.


## Pass 62: StaticNPC script-tag removal scope

NPCDespawn trims requested and StaticNPC MapObject.tag then exact case-sensitive compares; invokes StaticNPC.y() (no-op override), then explicitly destroy-marks every matching instance. No unique_tag/runtime ID/name/coordinates used; duplicate script tags can remove multiple StaticNPCs in current area. Cleanup deferred to composite-list rebuild. Classify as SCRIPT_TAG_REMOVAL, not individual death/profile deletion. No patch/build/game test.


## Pass 63: StaticNPC runtime IDs and persistence

StaticNPC inherits GameObject; constructor allocates area-local uniqueID through GameLevel.d(). ID is used by activable/dialogue UI. Bundled Json reflection serializes non-static/non-synthetic/non-transient inherited fields, so StaticNPC uniqueID and fields are in saved GameLevelData. Saved-area snapshot can preserve old IDs; fresh map parse allocates in construction order. Do not treat ID as profile identity; binding is area+ID+generation and rebind after fresh parse/repair. Profile key: parser-captured unique_tag (if available, collision checked), else descriptor. No patch/build/game test.


## Pass 64: deadNPCs writer call-site inventory

Python archive scan found one GameData.l(String) writer call: NPC.E() death/reward method. ScriptedAction/map object branches inspected do not write deadNPCs. StaticNPC unique_tag parser gate is thus driven by a prior mobile NPC death tag (or external/save data, not found). Pass 61 hypothesis refined: saved StaticNPC snapshot may survive restore after a mobile NPC death adds a matching global tag because restore rechecks ConditionsSet only. Actual map-data coupling unknown; test affected map only, no patch/build/game test.


## Pass 65: StaticNPC destroy cleanup timing

GameLevelData.y() composite sprite-list builder removes destroy=true StaticNPC entries from staticNPCs before appending remaining entries. GameLevel frame rebuild uses this composite list. StaticNPC.a(F) and StaticNPC.y() are no-ops; removal is by list cleanup. GameLevelData.a() condition prune only marks destroy; restore sequence p() only processes mapItems, so resident removal waits until composite rebuild. A save before rebuild may serialize destroy=true; restored rebuild should remove it. Source audit only; no patch/build/game test.


## Pass 66: NPCTryToDespawn StaticNPC behavior

Ordinal 59 NPCTryToDespawn maps pswitch_2b (verified in pass 30). MapActors receive MapSprite.y() distance logic. StaticNPC.y() is a no-op, then a second exact trimmed tag scan marks every matching StaticNPC destroy=true unconditionally. Thus NPCTryToDespawn's distance behavior does not apply to StaticNPCs; duplicate tags are group removed. Source-confirmed, runtime untested. Classify SCRIPT_TAG_REMOVAL, not death/profile deletion. No patch/build/game test.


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
