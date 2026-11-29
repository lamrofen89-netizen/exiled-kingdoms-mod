# Hermes SimCore reconstructed audit — 2026-11-29

## Scope and recovered artifacts

This audit reconstructs the Hermes research after a lost conversation. It is based only on the artifacts currently available in the working environment and repository search.

Available local archive:
- `EK_HERMES_OMEGA_SimCore.zip`
- Size: 3,340,213 bytes
- SHA-256: `66dce390b5d0b122ee9c14ea94e9d5242004fcfcece352d70d4fce49eec55817`
- 1,542 archive entries; 1,525 Java files; 0 Smali files.
- Main source tree: `source/`; tools: `tools/`; includes `ASSET_MANIFEST.json`, `build.sh`.

**Important limitation:** the separate previously-created Hermes patch/artifact bundle referred to by the project owner is not currently mounted in this session and was not found by the Hermes-specific repository searches. Do not treat this audit as a replacement for auditing that patch. When it is re-uploaded, compare its files, data, changes, test claims and outputs against this source archive before making decisions.

## Reproducible test performed in this session

The included headless arena was compiled and run directly:
1. Extracted all `source/net/fdgames/SimCore/*.java` and `tools/ai_arena/AiBattleArena.java`.
2. Compiled SimCore using `javac --release 8 -encoding UTF-8`.
3. Compiled the arena against the SimCore classes.
4. Executed `AiBattleArena 10`.

Environment: OpenJDK 21.0.12.1, using Java 8 target compatibility.

Results:
- Part A invariants: **677 passed, 0 failed**.
- Part B: **400 simulated battles**, **368 wins (92.0%)**, **0 timeouts**.
- **39/39 enemy families** exercised.
- Compilation and execution completed successfully.
- Full raw output was saved locally as `hermes_arena_audit_10runs.txt` during this session.

This is a headless SimCore test, not an APK build or in-game runtime test.

## Scenario signals from 10 seeds per scenario

The arena is currently 40 scenarios, not 10. Selected lower win-rate scenarios in this run:
- RobotOverload + Golems: 30%.
- GoblinWarchief champion: 40%.
- NightWerewolves: 40%.
- WolfPack: 70%.
- 4 Elementals (Chaos): 70%.
- Soldiers (DoorChoke): 80%.
- VampireLord + Ghosts: 80%.
- Archlich Phase 4: 90%.
- Sewer Horror (Traps): 90%.
- Stealth Rogue solo vs Paranoid Bandits: 90%.

These percentages are test-scenario outcomes, not direct difficulty/balance ratings: party composition, scenario assumptions, seeded behavior and test adapters affect them. Treat low rates as targets for further investigation, not automatic balance defects.

## Stale or inconsistent test documentation

The current `tools/ai_arena/README.md` describes 10 scenarios and 500 battles for 50 runs. The actual included `AiBattleArena.java` runs 40 scenarios, and with 10 runs the output reports 400 battles. The README is stale relative to the executable source.

The runner's final summary label also prints `2000-BATTLE BALANCE SUMMARY` for a 400-battle run. The numeric TOTAL is correct for the executed run, but this heading is misleading/hard-coded and should be corrected in a later test-tooling cleanup.

## Archive/build packaging caveats

The archive's `build.sh` delegates to `tools/build_simcore_candidate.py`. That script references files not present in this archive:
- `tooling/javac`
- `tooling/javap`
- `base/base_skeleton_1159.apk`
- `kit/ekmod.py`
- signing keystore material

Therefore the included candidate APK build is not reproducible from this archive alone. The standalone arena test is reproducible from the included SimCore Java sources and test harness, and was verified here.

## Architecture inventory (first pass)

Java source count by package:
- `net/fdgames/SimCore`: 881
- `net/fdgames/UI`: 93
- `net/fdgames/GameBridge`: 80
- `net/fdgames/Rules`: 78
- `net/fdgames/UI/Windows`: 60
- `net/fdgames/GameWorld`: 39
- `net/fdgames/Helpers`: 35
- `net/fdgames/UI/MainMenu`: 32
- `net/fdgames/assets`: 27
- `net/fdgames/AI/memory`: 19
- Remaining packages are smaller.

Import counts across Java files (counted per import statement):
- Internal `net.fdgames`: 2,608
- LibGDX: 1,633
- Java/JDK: 1,116
- Other: 54
- Android: 48

This confirms that the archive is a large hybridized SimCore tree, not a small standalone Hermes library. A later portability audit must distinguish isolated SimCore rules from game-facing adapters and Android/LibGDX-bound code.

## Initial research priorities

1. Audit the existing patch and prior test/data artifacts (pending re-upload or recovery).
2. Establish source-to-active-mod provenance: which classes are genuinely new, copied, generated, or adapted.
3. Map pure-Java SimCore modules versus LibGDX/Android/game dependencies.
4. Identify Hermes entry points, bootstrap/service-provider mechanics, persistence boundaries, and hook/adapters.
5. Reconcile the 40-scenario arena and README/test report.
6. Build a compatibility matrix against the current active Smali and data archive before proposing porting.
7. No integration, APK patch, or code migration is authorized by this research report.

## Confidence labels

- **Confirmed:** archive inventory, test compilation, 677 invariant results, 400-battle run, scenario outputs, packaging gaps, stale README mismatch.
- **Interpretation:** scenario win rates can help identify candidate cases for investigation but are not by themselves balance verdicts.
- **Unresolved:** the separate existing Hermes patch and its accumulated results/data; exact patch provenance and prior selection/rejection decisions; active-mod compatibility of individual Hermes systems.

## Raw run

The session's raw console output is preserved locally as `hermes_arena_audit_10runs.txt` (not yet committed as a repository artifact).


## First-pass portability classification (source-level, not integration-ready)

The standalone Java 8 compile proves the complete `SimCore` package can be compiled without Android or LibGDX classpath dependencies. It does **not** prove individual features are isolated from the active game's APIs: the SimCore tree contains a large internal facade/state/contract layer.

### Green candidate: rule/data logic to isolate first
Examples:
- `HermesDoctrineRules`
- `HermesTuningRules`
- `MobBalanceBudget`
- `MobMemoryRules`
- `AreaMemoryRules`
- `EvolutionRules`
- `EvolutionScenariosCore87`
- state/data records and evolution trigger/variant data classes

These are initial candidates for dependency and behavioral review. “Green” means likely easiest to understand as pure rule/data code; it does not mean ready to transplant.

### Yellow candidate: core logic with adapter contracts
Examples:
- `HermesCore87` (evolution/spawn orchestration over `Evo` and `Npc` contracts)
- `EvolutionTactics`
- `HermesSpatialGrid` (uses SimCore map/tile/trap abstractions)
- `SquadCommander`
- `NemesisTactics`
- `CompanionTactics`
- `HermesEcosystem` / `HermesEcosystemExtended`

These are Java-only in the SimCore build but operate on internal world/node/component abstractions. Porting requires mapping those contracts to the active game, not copying classes blindly.

### Red / integration-heavy: game lifecycle, persistence, event plumbing
Examples in the original package layer:
- `HermesEvents`
- `MemoryPersistence`
- `MemorySystemHooks`
- `NPCMemoryIntegration`
- `SleepPropagation`
- `EnemyIntelligence`
- `ThreatAssessment`
- `DynamicSpawnSystem`

These touch active game entities/world/level or platform-facing lifecycle. They should be studied for behavior and hook points, not treated as drop-in portable classes.

### Architecture observation
The archive includes both original game-facing AI/memory classes and a large `SimCore` representation of their rules/state/operations. That dual-layer design is the central porting opportunity: isolate the pure behavior and preserve active game state, with adapters/hooks only at boundaries. Exact active-mod mapping remains unverified until the patch and current active Smali/data baselines are available.


## Second audit pass: dependency correction and 25-run stability test

### Correction to first-pass portability buckets
The initial green list was too broad. Dependency inspection shows:
- `HermesDoctrineRules` is not a standalone rules island: it references `Hermes116`, `HermesEncounter`, `HermesSkillChoice`, `SkillCore101`, persisted memory-state types, `WorldNode54`, and `SwallowedErrors`. Reclassify as **yellow**.
- `MobMemoryRules` references `MobMemory`, `MobWorld`, and `SwallowedErrors`; it is **yellow**, not green.
- `HermesTuningRules` has only Java standard-library imports and typed validation logic; it remains a strong **green candidate**.
- `EvolutionRules` uses generic interfaces and Java collections. It is a strong green candidate at the API boundary, but behavior/data integration still needs review.
- `AreaMemoryRules` uses generic rule/state/squad interfaces and Java collections. It is a green/yellow boundary candidate: its algorithms are relatively isolated, but must be adapted to active memory records.
- `HermesCore87` depends on `Catalog107`, `Evolution117`, `EvolutionRules`, `Hermes111`, `HermesSession87`, `Ported109`, state/schema classes and `WorldNode54`; it is **red/yellow integration core**, not a simple portable module.
- `HermesSpatialGrid`, `SquadCommander`, `NemesisTactics`, `CompanionTactics`, `HermesEcosystem`, and `HermesEcosystemExtended` have broad internal SimCore dependencies. Keep them red for direct transplant; investigate extracting smaller algorithms behind adapters.

### Dependency evidence
- SimCore compiles with Java 8 target and no Android/LibGDX classpath, but most classes reference many other SimCore abstractions. The absence of platform imports is a compile boundary, not proof of game-independent behavior.
- Hermes tactics are embedded in a large SimCore package (881 Java source files). The relevant tactical classes reference world, actor, state, level, skill, presentation, faction, companion and memory abstractions.
- The original game-facing Hermes/memory integration package also exists in the archive; it is not equivalent to the isolated SimCore implementation.

### Expanded arena validation
A second run was executed with 25 seeds per scenario:
- 40 scenarios × 25 = **1,000 simulated battles**.
- **924 wins (92.4%)**, **0 timeouts**.
- **39/39 enemy families** exercised.
- **777 invariants passed, 0 failed**.
- Java 8-target compilation passed; run used OpenJDK 21.
- Raw console output saved locally as `hermes_arena_audit_25runs.txt`.

Lower win-rate scenario signals in this 25-run sample:
- NightWerewolves: 52%.
- GoblinWarchief champion: 40%.
- RobotOverload + Golems: 40%.
- WolfPack: 68%.
- VampireLord + Ghosts: 76%.
- 4 Elementals (Chaos): 80%.
- SewerHorror (Traps): 84%.
- Soldiers (DoorChoke): 88%.
- BossChamp+Guards: 88%.
- Archlich Phase4: 96%.
- BloodMoonGap10: 96%.

These are simulator outputs only; not direct balance conclusions. The lower-rate scenarios should be prioritized for examining scenario assumptions, hero/companion matchup, AI behavior, and simulator fidelity before adjusting mechanics.

The runner's summary label remains hard-coded as `2000-BATTLE BALANCE SUMMARY` even for this 1,000-battle run; TOTAL=1000 is correct. This is a confirmed reporting defect.

### Next audit direction
1. Obtain and audit the previously created Hermes patch/results/data bundle (still absent from this session's mounted files).
2. Compare its content and test outputs against this source archive; identify what the patch already implemented and what prior results establish.
3. Continue a feature-by-feature dependency and hook map. Do not choose a transplant solely based on the green/yellow/red labels.


## Third audit pass: test coverage map

The headless arena is not a single opaque test. The source contains dedicated regression blocks:
- `testBlock1Doctrines`: doctrine/profile inference, faction/area memory synchronization, coordinated flank and guard behavior.
- `testBlock2FamilyCombatStyles`: family combat styles and tactical behavior (Phalanx rotation, ally prioritization, backline healing, ambusher web/leap, skirmisher disengage).
- `testBlock3Companions2`: skill windup detection, companion responses, Griss taunt, Hirge skill selection, hazard movement/dodge.
- `testBlock4BossPhasesCombosAndEvolution`: boss phases/cooldowns/logging, counter anti-duplication, squad synergy, evolution triggers.
- `testCoreRegressions`: boss caps, null safety, enemy/companion relationship regressions, counter throttle, state initialization, damage edge cases.
- `testApexPillar1Spatial`: actual line-of-fire-breaking cover, trap avoidance, doorway geometry, spread spots.
- `testApexPillar2CommanderAndCorpses`: HOLD_CHOKE, SCATTER_AOE, split/press, feigned retreat, honest corpse discovery.
- `testApexPillar3Nemesis3`: persistent combat styles, counters, archetype selection, escort scaling, localization.
- `testApexPillar4Evolution2`: mutation flags, stealth detection radii, faction propagation, anti-summon counter.
- `testApexPillar5Companions3`: shield arc, cover, flank warning, anti-spam and Nemesis warning.
- `testHermesOmegaAll6Stages`: family registry, mutations, champions, boss phase scripts, 210 tactical scenarios, companion tandem matrices, room-noise ecosystem relay.
- `testHermesOmegaII`: expanded family archetypes, mutation branches/synergies, elite-boss registry/scripts, phase IV, tactical scenario categories, crisis tandems and summon profiles.

This is meaningful **source-level regression coverage**. However, the test harness uses proxy/fake actor, map, state and game contracts. Its assertions validate SimCore behavior against those contracts; they do not establish that the same hook/state conditions occur in the active EK runtime.

## Current strongest isolated candidates (refined)
- `HermesTuningRules`: typed configuration validation; Java-only.
- `EvolutionRules`: generic catalog/selection/variant interfaces and ordered replacement/observation algorithms; Java-only.
- `AreaMemoryRules`: generic rumor/state/squad interfaces and aggregation/decay/propagation logic; Java-only algorithmic boundary.
- `MobBalanceBudget`: inspect separately for exact dependencies and behavior before green classification.
- `HermesDoctrineRules`: yellow due to persisted memory and encounter/skill dependencies.
- `MobMemoryRules`: yellow due to MobMemory/MobWorld dependencies.
- Large orchestration/tactics modules: direct-port red; investigate extraction/adaptation of specific algorithms only.

## Scenario test interpretation
The 1,000-battle run produced the following notable lower win-rate signals: NightWerewolves 52%, GoblinWarchief champion 40%, RobotOverload+Golems 40%, WolfPack 68%, VampireLord+Ghosts 76%, 4 Elementals 80%, SewerHorror 84%, DoorChoke Soldiers 88%, BossChamp+Guards 88%, Archlich Phase4 96%, BloodMoonGap10 96%. These rates are simulator-specific and must not be treated as live-game balance outcomes.


## Fourth audit pass: exact candidate contracts and algorithm behavior

### HermesTuningRules — strongest isolated parser/validator candidate
Observed API:
- `defaults(schema)`: creates ordered key/value defaults from schema first elements.
- `parse(text, schema)`: BOM removal; blank/comment skip; tab-delimited two-column rows; unknown/duplicate keys rejected; float parse; NaN/infinity/range rejected; designated integral settings reject fractional values; validates retreat cooldown >= retreat duration.
- Legacy file loading and cache timing are deliberately outside this class (adapter responsibility).
Dependency: Java collections only. This is the clearest green candidate for a small Java helper if selected.

### EvolutionRules — isolated rule boundary, not a complete evolution feature
Observed API:
- `parse(text, catalog)`: max 128 rows; five TSV columns; unique base:variant pair; catalog existence; same-faction restriction; disallows self-variant, boss/miniboss variant and variants with conversation; chance 0..1; boost 0..2.
- `select(faction, base, rng, world)`: iterates available unlocked variants in list order, tests each with chance × scale capped at 1, returns first passing variant; otherwise null. This is ordered sequential probability, not a normalized weighted roll.
- `required(trigger)`: maps trigger names to thresholds.
- `observe(...)`: suppresses duplicate same-time observations; bounds last-observed map; counts melee/ranged styles and emits dominant-style trigger at 20+ observations and >80%.
Dependency: Java standard collections and generic interfaces. Green for the algorithm/API; active catalog, event persistence and spawn hooks remain adapter/integration work.

### AreaMemoryRules — generic state/rumor algorithm
Observed API:
- `update`: expires rumors, adds casualty delta to area casualties and alert (+0.1 per casualty capped 1), updates sighting, adds observations at confidence >=0.3, sets doctrine when squad threat >0.7.
- `add`: merges similar rumors by confidence upgrade; otherwise bounded retention and replaces the weakest rumor when full.
- `tick`: alert decay after 12 game-hours since sighting; rumor expiration/decay; resets doctrine to standard below alert 0.2.
- `propagation`: creates degraded copies of rumors at confidence >=0.4 and marked propagatable.
- `aware`: alert >=0.2 and sighting less than 24 game-hours old.
- `validDoctrine`: defensive/cautious/investigate/aggressive; fallback standard.
The algorithms are generic, but their semantics and time units must be validated against active game clock and memory records before porting.

### MobBalanceBudget — extractable formulas, entity adapter required
Stateless formulas:
- difficulty mapping; threat HP and damage bonuses; hero-power/creature-level gap steps; WorldAnswer HP/damage additions.
Entity-dependent cap helpers read mob tier/champion/nemesis/affix:
- HP additive caps: ordinary 100%, veteran/elite 180%, champion/nemesis/boss 250%.
- offense additive caps: 0.55 / 0.95 / 1.25.
- defense floors: 0.35 / 0.30 / 0.25 remaining damage fraction.
- attack-speed bounds: 0.50 minimum; maximum 1.35 / 1.50 / 1.60.
- adapted-element cap: 1 ordinary/veteran; 2 champion/nemesis/boss.
The stateless formulas are a strong green extraction candidate. Entity classification methods are yellow and should be implemented through an adapter over active mob fields, not by copying SimCore state classes.

### Porting caution
A green helper is only a candidate when its exact active inputs, time units, persistence behavior and caller semantics are established. Source-level isolation is not approval to transplant.


## Fifth audit pass: Java + dex2 target and lifecycle seams

### Confirmed target architecture (user clarification)
Port Hermes directly into Java classes packaged in `smali_classes2` / `classes2.dex`. Original Smali is only a thin integration layer of narrow hooks. D8 migration is abandoned. This supersedes any reading of earlier “red” labels as “must implement in Smali”: red means direct transplant has broad dependencies, so extract behavior into Java Core and provide EK adapters.

Feature audit checklist: pure algorithm; active EK dependencies; adapter contract; hook point; Java entry; dex2 packaging; standalone tests; in-game verification.

### Source lifecycle and integration seams
The source archive exposes the following intended lifecycle surfaces:
- New game: `MemorySystemHooks.onNewGame()` resets runtime state; the SimCore session flow documents it alongside simulation initialization.
- Load: `onLoadGame()` resets old runtime tables. The later SimCore workflow separately restores Hermes memory and adaptation.
- Save: original game-facing `onSaveGame()` is a placeholder/no-op. A separate `MemoryPersistence.saveAreaMemory` exists; later SimCore's save workflow calls its equivalent `SaveLoad117.saveMemory` before adaptation, simulation and personal-memory metadata/main serialization.
- Level lifecycle: `onLevelLoaded(areaId, gameData)` ticks area memory; `onLevelUnloaded(areaId)` leaves area memory persistent and transient squad knowledge to runtime cleanup.
- Sleep/rest: `onPlayerSleep(gameData, hoursSlept)` is the propagation seam.
- Confirmed damage: `recordDamage(observer, attackerId, amount)` validates hero identity/actor resolution and records observation.
- Death: `recordDeath(npc)` routes memory and evolution records. The SimCore death flow invokes memory/evolution before the normal reward/loot flow continues.
- Spawn: evolved replacement is chosen before creature assembly. The replacement copy preserves original faction, loot table, death actions/conditions and conversation; modifiers are applied on ordinary NPC construction and refreshed after memory restoration.

### Memory persistence protocol (source-level)
- Existing GameVariables, no separate save file.
- Bounded snapshot: area memory, faction memory, evolution progress.
- JSON maximum 65,536 bytes; packed into integer variables `GL_ai_mem_b_N`, with length, CRC and version metadata.
- Current area prioritized, remaining area/faction records sorted and bounded.
- Restore clears runtime memory first; v3 validates length/CRC/version, legacy v1/v2 paths exist. Invalid optional memory must not abort main-save loading.
- Loaded NPC dynamic modifiers are refreshed after restore.

The later SimCore save/load workflow establishes ordering: save memory before adaptation/simulation/personal metadata and main encoding; restore memory after actors/items/tiles/queue/presentation, then adaptation and cleanup/effects/personal memory. Active Smali callsites and exact current-game ordering remain unverified.

### Hook map (candidate seams; not yet matched to active Smali)
| Event | Java entry candidate | Active Smali seam to find |
|---|---|---|
| New game | reset Hermes session | game/session creation |
| Save | snapshot memory | save transaction before serialization |
| Load | clear + restore memory | after game variables/session/NPC restoration |
| Area load/unload | tick area memory / cleanup transient squad | level install/unload |
| Rest | sleep propagation | rest/sleep action |
| Hero damage | observation record | confirmed damage result |
| NPC death | memory/evolution record | final death path |
| Spawn | evolved spawn selection | spawn definition selection before assembly |
| NPC construction | attach memory/apply modifiers | NPC assembly/constructor |
| AI tick | memory/tactics decisions | brain update/decision loop |

### Persistence wiring warning
Do not infer that the original `MemoryPersistence` is wired simply because the class exists. Its old `onSaveGame` hook is explicitly empty; the later SimCore save/load workflow is what connects the snapshot operations. Verify real save/load callsites in active Smali before porting.

### Next
Continue source event-flow tracing and adapter contracts, then map candidate seams against a refreshed active Smali archive. The previously created Hermes patch/results bundle remains missing and must be recovered for comparison.


## Sixth audit pass: active classes2 lifecycle framework

The active `EK ENB 3.0_src.zip` confirms existing classes2 framework lifecycle hooks. Exact callsites:
- Bootstrap `ExiledKingdoms.smali:1140` → `ModBootstrap.initialize()` before main menu.
- Frame `e/a/b/b.smali:5246` → `ModHooks.onFrame(F)` after level frame update.
- Save `Serializer.smali:2089` → `beforeSave()` after ItemManager capture, before further serialization.
- Load `Serializer.smali:667` → `afterLoad()` after level data and ItemManager restore.
- New game `GameData.smali:1351` → `onNewGame()`.
- Level init `GameLevel.smali:1497` → `onLevelLoaded()`.

`ModModule` offers initialize, new-game, before-save, after-load, level-loaded, frame and id callbacks. `ModContext` currently only provides log/error, no direct GameData/actor/combat/spawn API. Registry dispatches only initialized modules and isolates callback exceptions by marking the module failed.

**Integration conclusion:** use this framework for lifecycle/bootstrap and periodic maintenance; additional narrow Smali hooks remain necessary for damage, death, spawn replacement, NPC assembly and AI decision/update seams.

Java-to-dex toolchain is still unresolved: cross-dex helper calls are proven in current source, but conversion commands/tool versions are not established. Do not infer D8 availability or reintroduce D8 migration.


## Seventh audit pass: active Smali hook candidates for AI, death and spawn

### AI hook bridge already present
The current active baseline has `net/fdgames/mod/MobBrain.smali`, called from `PatrollerAI`'s main update/state-transition method (`a(I)V` and `a(AI$NPCState)V`). Existing callbacks:
- `onAggro(NPC,int)` at PatrollerAI state transition.
- `onCombatTick(NPC)` in combat loop, boolean can short-circuit vanilla AI.
- `onAttack(NPC,int)` immediately before attack/attack action branches.
- `onTargetLost(NPC)` at target-loss transitions.
- `onIdleTick(NPC)` in idle branch, boolean can short-circuit.

The existing bridge currently routes aggro/target-loss to PassiveSchoolXP (Fury); other methods are placeholders or return false. This is an existing integration seam, but callbacks must not casually return true because that suppresses the original AI flow.

### Death-state hook candidate
`MapActor.smali`, method `a(ActorState)V`, writes actor state and calls `W()`. The current mod already checks for state `DEAD` and NPC type, then calls `PassiveSchoolXP.onFuryNpcDeathObserved(NPC)`. Hermes memory/evolution death observation can be attached at this confirmed final-state seam, with duplicate-death protection in Java. Active behavior semantics and timing should be rechecked before implementation.

### Spawn/NPC assembly candidates
- Regular map spawn path: `MonsterSpawn.smali`, method `y()V`, constructs a copied `Rules.Spawn` around line 1233, then NPC at 1344. This is a candidate replacement seam before NPC constructor, after map-spawner-specific fields are applied to the spawn copy.
- Another NPC construction in the same `MonsterSpawn.y()V` at 1505 is a separate path; must classify before enabling evolution replacement.
- Saved follower restoration: `GameLevelData.m()V` constructs NPC at 3488 from follower serialized data; should not be treated as ordinary spawn replacement.
- Summon/skill creation: `Rules/SkillActions.a(Character,String,int,int)V` constructs NPC at 1318; should not automatically enter ordinary evolved-spawn selection.

All constructor callsites in the inspected baseline: MonsterSpawn.y() (2), GameLevelData.m() (follower restore), SkillActions.a(...) (summon). This suggests spawn replacement should be applied only to the intended ordinary map-spawner path, not globally to `NPC(Spawn)`.

### Integration design implication
The existing classes2 module framework handles lifecycle. Existing `MobBrain` bridge handles AI decision points. `MapActor` death-state seam and `MonsterSpawn` ordinary spawn seam are separate narrow hooks. Java Hermes can expose static entry points, with Smali forwarding only validated event payloads; use adapters for game objects and keep per-NPC state in Java-owned weak/identity structures unless persistence requires stable IDs.

### Status
Source-level candidate callsites confirmed in the active archive; no code changed, no build or runtime test performed. Exact signatures/data available at each seam still need focused extraction and validation before any patch.


## Eighth audit pass: confirmed-hit observation candidate

In the current active Smali baseline, `Character.a(String,int,String)V` is the action-processing method. The `ATTACK` branch starts after actor/dead/destroy checks, and its successful-hit path around 7359-7377 computes missing-HP delta and invokes existing PassiveSchoolXP successful-hit callbacks. Local variables include a target ID (`v0` sourced from the int argument) and the computed hit/damage delta (`v13`), plus `receivedDamage` data when present.

This is a strong candidate for Hermes confirmed-hit observation: resolve target ID to actor/NPC and record only after the success/damage branch, not at attack initiation. Exact target-ID/damage semantics and call flow still need validation by tracing the method's callers and data-flow; do not implement from this candidate alone. Avoid treating misses, blocked/no-damage attacks or unrelated skill branches as confirmed observations.


## Ninth audit pass: Java Core / Adapter boundary map

Dependency inspection of the candidate Hermes classes clarifies that the SimCore implementation is not a collection of independent AI classes: much of it is built over `WorldNode54`, state components, `WorldRoots`, `Handles97`, `LevelCore100`, `ActorCore102`, `SkillCore101`, `Presentation107`, and session roots. The port should not transplant the SimCore world/schema machinery into the mod unless a specific feature needs it.

### Recommended Java port layers

**Layer A — rules/data Java (first extraction candidates):**
- `HermesTuningRules`: configuration defaults/parser/range validation.
- `EvolutionRules`: catalog validation, sequential variant selection, observation thresholds.
- `AreaMemoryRules`: rumor aggregation/decay/propagation and alert/doctrine calculations.
- `MobBalanceBudget`: stateless formulas and cap calculations; mob-tier classification via adapter.
- `DynamicSpawnRules`: eligibility policy (hostility, boss/miniboss exclusion, conversation/actions/conditions).
- `MobMemoryRules`: reset/health-fraction helpers over a compact interface; health calculation catches runtime uncertainty and defaults to 1.0. Its reset contract intentionally preserves `leashReturning` and `nextDecisionAt`.

**Layer B — Java state models:**
- Area/faction memory, rumors, observations, squad knowledge, personal memory, evolution progress, Nemesis profile, adaptation history.
- Explicitly choose storage: ephemeral per-session/per-NPC identity state versus save-backed stable data. Avoid porting SimCore `WorldNode54` component graph as a requirement.
- Existing game variables and current mod persistence hooks are the preferred save boundary; establish size/version/CRC and load-failure behavior before coding.

**Layer C — adapter contracts to active EK:**
1. Actor/NPC adapter: IDs, alive/dead/disabled, faction, position, HP, combat state, target, equipped range/skills, companion identity, stable definition IDs.
2. World/level adapter: current area ID, clock units, tile size/coordinates, collision/solid/walkable, traps, line-of-fire, path/navigation, spawn list and loaded actor queries.
3. Event adapter: confirmed hit/damage, death exactly once, aggro, attack intent/action, target loss, AI tick, spawn and construction.
4. Presentation adapter: localized tactical callouts, sound/voice only if appropriate; rate limits and RU/EN keys.
5. Persistence adapter: GameVariables read/write, versioning, byte/size limit, reset/restore and post-restore NPC refresh.

### Feature dependency matrix (port boundary, not implementation estimate)
| Feature | Java Core | Active-game adapter | Hooks | Risk |
|---|---|---|---|---|
| Tuning/config | parser + validation | file/legacy load | initialize | Low |
| Evolution rule engine | trigger counts, eligibility, selection | faction/catalog IDs, RNG, persistence | damage/death/observation + spawn | Medium |
| Area memory | alert, sightings, rumor, decay, doctrine | area ID, clock, actor/rumor records | damage/death/rest/level | Medium |
| Mob policy/brain | policy thresholds + decision rules | actor/world/navigation/combat | AI bridge/tick | High |
| Encounter coordination | group plans, roles, expiry | positions, threat, map geometry | AI tick/aggro/attack | High |
| Spatial tactics | cover/choke/trap/AoE algorithms | tile/trap/collision/LOS | AI decision | High |
| Nemesis | style memory/archetype/counter selection | hero combat profile, area graph, faction | hit/death/world events | High |
| Companion tactics | guard/cover/tandem/callouts | hero/companion state + map | companion AI/AI tick | High |
| Ecosystem relay | alert/noise/corpse/battle scar logic | level/map/area connectivity | death, level, patrol | High |
| Adaptation | behavior history & habit inference | combat event classifications | confirmed events + save/load | High |

### Direct transplant caution
- `Hermes116` is an event/orchestration layer with roughly 68 SimCore dependencies, including state schemas, game cores, roots, handles, actors, levels, skill, presentation, adaptation, evolution and ecosystem. Treat it as a behavior reference; split into event handlers + Java state/rules + adapters.
- `HermesEncounter` is tied to NPC AI, state/sequence, world, navigation, family/elite registries, skills/projectiles, spatial tactics, squad/nemesis/companion systems. Extract individual decisions, not the class wholesale.
- `SquadCommander` (~35 SimCore class references), `NemesisTactics` (~24), `CompanionTactics` (~15), `HermesSpatialGrid` (~8) have differing dependency sizes but still reference SimCore state/world/roots. Their algorithms are Java candidates; their existing state/contract plumbing is not.
- `MobMemory`/`MobWorld` are valuable contract templates, but the active EK adapter must be authored against exact current Smali descriptors/fields. Their source contracts are not proof of active runtime API.

### Recommended implementation order after hook/payload validation
1. Java foundation: module registration/bootstrap + configuration parser + bounded state registry + diagnostics.
2. Persistence adapter: save/load/NewGame/reset with explicit schema and safe optional-state failure.
3. Area/Faction memory rules and confirmed observations.
4. Evolution progress/rules and narrowly scoped ordinary-spawn replacement.
5. Mob policy adapter and AI bridge; initially non-suppressing observation/decision logging, then individual actions.
6. Encounter/squad spatial tactics after world geometry/navigation adapter validation.
7. Nemesis and companion systems after event/state/persistence foundation.

This is a proposed port sequence, not authorization to start patching. Active field/signature/payload audit and recovered prior patch comparison remain prerequisites.


## Tenth audit pass: active game object API surface (descriptor inventory)

The current active archive confirms adapter access points at class/signature level:
- `GameData` has a static singleton getter `O()Lnet/fdgames/GameWorld/GameData;`, a static setter `a(GameData)V`, public `CurrentLevel`, `currentMapName`, `gameVariables`, `player`, `party`, and public `realTime`; its `gameTime` field is private.
- `GameLevel` exposes static actor lookup `a(I)Character`, map-actor lookup `b(I)MapActor`, NPC lookup `b(String)NPC`, player getter `h()Player`, and several ArrayList accessors. Obfuscated accessor semantics must be traced before use.
- `MapActor` exposes state getter `J()ActorState`, coordinate getter `G()Coords`, public facing, state-relative time, speed and destination fields, plus abstract `W()`.
- `Character` has public `sheet`, `receivedDamage`, `lastTargetHit_id`, `SkillUseData_consecutive_hits`, and multiple action/damage methods; many semantic accessors remain obfuscated and must be resolved from callsites.
- `NPC` has public `ai_type`, `attackStrategy`, `detectedEnemyID`, `spawn_id`, `summoned`, `unique_tag`, `wait`, bag, companion quickbar indices and other fields. AI object is private. `NPC(Spawn)` exists but is not a universal spawn hook.
- `PatrollerAI` exposes only constructor and obfuscated update/state-transition methods in this descriptor inventory; `MobBrain` bridge methods have explicit descriptors for aggro/attack/combat/idle/target loss.

This is a descriptor inventory only. Do not map obfuscated method names to semantics without tracing their bodies and callsites. It supports adapter design (GameData/Level/Actor/NPC) but not yet an implementation-ready adapter. Next pass: trace ID, position, HP, faction, target, game-clock and actor-collection semantics from active bytecode, and verify which calls are safe in hooks.


## Eleventh audit pass: active adapter fields and identity semantics

Verified directly against current `EK ENB 3.0_src.zip` bytecode:

- **Actor ID:** `GameObject.m()I` returns `uniqueID`. This is the ID used by active `GameLevel.a(I)Character` and `GameLevel.b(I)MapActor` lookup loops; NPCs are iterated through `GameLevelData.w()`.
- **NPC collection:** `GameLevelData.w()` returns the active NPC ArrayList (confirmed from lookup callsites). Do not treat all map actors as NPCs or use collection index as identity.
- **Position:** `MapObject` has public integer `x` and `y`, and `q()Coords` returns its private coordinate object. `MapActor.G()Coords` returns `destination`, not necessarily the actor's current position; do not use it as current coordinates without state-specific validation.
- **Current/max HP:** `Character.sheet.stats` is public. `CharacterStats.h()I` returns `missingHP`; `f()I` returns cached/calculated max HP plus `modBonusHP`. Current HP can be derived as max HP minus missing HP, subject to validation of edge states and cache timing. 
- **Target:** NPC public `detectedEnemyID` is a target candidate, but it is not yet proven to be the universal current-combat target field. `Character.lastTargetHit_id` is a hit-history field and must not be confused with target selection.
- **Faction:** `GameObject` has public `worldfactions` array and accessor `n()[I`; faction semantics, ordering, and null/default behavior still need callsite tracing. NPC also has public `spawn_id`, `ai_type`, and `attackStrategy`.
- **Clock/area:** `GameData.CurrentLevel` and `currentMapName` are public; `q()D` returns private `gameTime`; `realTime` is public. Their units/relationship (game hours vs elapsed real time) still need callsite tracing before memory decay/cooldowns use them.
- **Actor state:** `MapActor.J()ActorState` returns the private state enum. Public `stateRelativeTime`, `speedX`, `speedY`, and `facing` are available. The current coordinate pair and movement state should be read in a consistent state-aware way.

This narrows the Java adapter contract, but does not yet authorize implementation: faction meaning/order, clock units, position correctness during movement, target semantics, and hook-time safety remain unresolved. Next pass will trace those semantics and test candidate read paths against caller/callee bytecode before any hook is added.


## Twelfth audit pass: faction, clock, position, target semantics

### Factions — confirmed behavior
- GameObject.worldfaction is the primary single faction field; worldfactions is a two-slot array (lazy-initialized).
- GameObject.n() returns the mutable two-slot array; it is not a defensive copy. Treat it as read-only in Hermes adapters.
- GameObject.a([I)Z checks whether the object's two faction slots intersect the provided two-slot input, with nonzero entries. This is a membership/intersection helper, not hostility.
- GameObject.b([I)V copies the first slot and copies second slot only when input length >1.
- WorldFaction.hostileFactions is a set of faction codes; WorldFaction.a(int) checks hostility. WorldFactions.c(String) resolves faction text to code(s), supports #civilian#, #guard#, and comma-separated dual factions. Unknown faction IDs map to fallback code 105 (0x69).
- WorldFaction.g() returns true for codes below 100; code >=100 is excluded from that classification. This is a specific category predicate, not a universal NPC faction test.

### Game clock — confirmed units from thresholds/rest
- GameData.a(float) advances gameTime by the supplied float. It checks elapsed gameTime thresholds of 45.0 for hourly processing and 1080.0 for daily processing. Thus active game-time scale is 45 units per game hour (1080 per 24-hour day), confirmed by the threshold relationship.
- New-game initialization sets gameTime=810.0 (18 game-hours on this scale) and realTime=0.0.
- Rest/sleep advances gameTime by 270 units (6 hours) or 540 units (12 hours), matching the 45-unit/hour scale.
- GameData.q()D exposes gameTime; s()F converts it to float. Hermes time-based rules should use gameTime in this scale and convert hours as ×45, not raw hours.
- realTime is a separate clock; GameData.C()J rounds realTime/60 to minutes. The exact frame accumulation/update source is not yet traced, so do not assume it is monotonic across load or suitable for gameplay cooldowns without further verification.

### Position — confirmed current coordinate path
- MapObject.q() synchronizes its cached Coords.x/y from the object's public x/y on every call and returns that cache. This is the current object position coordinate path.
- MapActor.G() returns destination. Current position is MapObject.q(), not destination.
- Active AI itself compares G() and q() to determine arrival, confirming they are distinct while moving.

### Target — partial semantics confirmed
- NPC.g(int) is an aggro/target acquisition path: validates state, actor ID/self, strategy and other conditions; if detectedEnemyID is zero, sets it to the passed ID, then proceeds into AI state transition logic. It is not a general setter that blindly replaces the target.
- PatrollerAI.a(int) reconciles detectedEnemyID with AI.targetActorID in a limited branch and validates the target state. Target-lost callback occurs on the no-target path. Thus detectedEnemyID is a combat/detection target candidate with lifecycle semantics, but still requires checking other AI types (civilian/companion) before treating as universal.
- Character.lastTargetHit_id is used separately for hit-history/target cleanup; keep it distinct from detected target and AI targetActorID.

### Adapter safety notes
- worldfactions array returned by n() is mutable; adapter should copy two values into an immutable/small snapshot.
- q() returns a mutable cached Coords object synchronized from x/y; adapter should read x and y immediately and copy primitives.
- Actor collection GameLevelData.w() is live mutable ArrayList. Do not retain it across callbacks; iterate defensively or snapshot IDs on the main-thread hook.
- Clock unit is now known; realTime accumulation and all target variants remain open audit items.


## Thirteenth audit pass: real-time accumulation and AI target variants

### realTime accumulation — confirmed
- `GameLevel.a(F)V` is the active level update method. At its tail it adds the supplied frame delta `p1` directly to `GameData.realTime` (`realTime += p1`).
- The update path advances map sprites and performs a one-time duplicate-ID check, then accumulates realTime. This shows `realTime` is frame-delta accumulated, distinct from gameTime. `GameData.C()` rounds `realTime/60` to minutes; the exact frame-delta unit remains dependent on caller's `F` argument and must be traced at the game frame callsite.
- `GameLevel.a(F)` is called from the game frame update. Do not infer real seconds until the caller's delta scaling is confirmed.

### Target variants — confirmed distinctions
- `PatrollerAI` uses inherited `AI.targetActorID` as its active AI target and reconciles it with `NPC.detectedEnemyID` when both are positive and differ.
- `CompanionAI` has its own private `targetActorID`, distinct from inherited AI target field and NPC `detectedEnemyID`. In combat/target states it resolves this private target through `GameLevel.b(id)` and transitions away when unresolved/invalid. In some state transitions it copies NPC detected target into the companion AI's target.
- Companion AI may use detectedEnemyID to reacquire, but this is state/attackStrategy dependent. A universal snapshot target should therefore be represented as a candidate with source/type, not blindly taken from one field. For non-companions, Patroller AI target is the primary candidate; for companions, inspect AI class/state or use detectedEnemyID only as fallback.
- `CivilianAI` reads `detectedEnemyID` in a state branch and performs proximity/detection behavior, but this is not evidence that all civilian states have a stable combat target. Target meaning remains state-dependent.

### Snapshot design implications
- Keep separate snapshot fields: `detectedEnemyId`, `aiTargetId` (when accessible), and `lastHitTargetId`; do not collapse them.
- A target resolver may return `targetCandidateId` plus a source enum (NPC_DETECTED, PATROLLER_AI, COMPANION_AI), then adapter validates ID lookup, actor alive/state and relationship.
- Companion private AI target is not directly available via ordinary public fields; narrow accessor hook or existing AI callback data may be needed. Do not reflection-copy or modify private field without explicit design.
- Confirmed target resolution across additional AI subclasses and the frame delta scaling remains open.


## Fourteenth audit pass: frame delta source and ModHooks ordering

- `e/a/b/b.a(F)V` is the game frame update. It performs a reciprocal-delta check (`1/p1 >= 4`, equivalent to p1 <= 0.25) before advancing the active level.
- Within the accepted frame path it calls `GameLevel.a(F)` first, then `ModHooks.onFrame(F)`. `GameLevel.a(F)` adds p1 to `GameData.realTime` at its tail.
- This establishes `realTime` as frame-delta accumulated runtime time. Given the standard frame-delta contract and the reciprocal threshold, p1 is seconds-like (with accepted update frames <=0.25s); `realTime/60` is minutes. The source doesn't explicitly label p1 as seconds, so retain a small semantic caveat, but this is strong confirmation.
- Hermes `onFrame` runs after level update and after realTime accumulation. It is a main game frame integration seam; snapshotting primitive actor data there is preferable to retaining live objects. Still guard level/player/NPC/list references and avoid mutating game collections.
- `ModHooks.onFrame(F)` is already installed in active source. No new hook is required for observational Hermes sampling. This is confirmed source wiring, not a runtime test.


## Fourteenth audit pass: frame delta source and ModHooks ordering

- `e/a/b/b.a(F)V` is the game frame update. It performs a reciprocal-delta check (`1/p1 >= 4`, equivalent to p1 <= 0.25) before advancing the active level.
- Within the accepted frame path it calls `GameLevel.a(F)` first, then `ModHooks.onFrame(F)`. `GameLevel.a(F)` adds p1 to `GameData.realTime` at its tail.
- This establishes `realTime` as frame-delta accumulated runtime time. Given the standard frame-delta contract and the reciprocal threshold, p1 is seconds-like (with accepted update frames <=0.25s); `realTime/60` is minutes. The source doesn't explicitly label p1 as seconds, so retain a small semantic caveat, but this is strong confirmation.
- Hermes `onFrame` runs after level update and after realTime accumulation. It is a main game frame integration seam; snapshotting primitive actor data there is preferable to retaining live objects. Still guard level/player/NPC/list references and avoid mutating game collections.
- `ModHooks.onFrame(F)` is already installed in active source. No new hook is required for observational Hermes sampling. This is confirmed source wiring, not a runtime test.


## Fifteenth audit pass: actor ID allocation and scope

- `GameObject.<init>()` assigns `uniqueID` by calling `GameLevel.d()I`; `GameObject.o()` also refreshes it from that allocator.
- `GameLevel.d()` obtains the current `GameLevelData` and increments its `lastID`, then returns the incremented value. Thus IDs are allocated from the current level-data counter, not a process-global counter.
- `GameLevelData.lastID` is initialized in its constructor and restored/set during GameLevelData loading. Therefore the stable Hermes key must be area/map identity + actor uniqueID; uniqueID alone is not global across areas or guaranteed across transient reconstruction.
- Active `GameLevel` performs a one-time duplicate-ID validation after initialization, iterating NPCs and map sprites; duplicate IDs trigger object ID regeneration/cleanup. This is a safety repair, not proof of IDs being immutable forever.
- Hermes should not persist NPC memory keyed solely by actor ID. Use area + ID for runtime identity; use spawn/definition/faction and other stable descriptors for long-term entity profiles, with explicit rebind/reset policy when actors respawn.


## Sixteenth audit pass: NPC lifecycle and persistent spawn identity (2026-11-29)

### Ordinary MonsterSpawn lifecycle and identity
- MonsterSpawn.y() is the ordinary spawn routine. It copies the selected Rules.Spawn definition, constructs the NPC, transfers the marker's map-object ID through NPC.v(int), copies marker tag/coordinates, adds NPC to GameLevelData, and initializes its AI.
- NPC.v(int) stores that integer as spawnerID. For a positive value it resolves the marker MapObject and copies its position to spawnPos. This is a link to the concrete map spawner object, not the spawn definition ID.
- NPC.spawn_id is copied from Rules.Spawn.spawn_ID in the NPC constructor. This is a definition identifier and can repeat across map placements.
- MonsterSpawn.unique_tag is copied to NPC only when the marker unique_tag is non-empty. It is a useful additional identity descriptor, but uniqueness rules are data-defined and not proven globally.
- MonsterSpawn.tag is copied to NPC. If the marker tag is empty, the spawn routine generates a random hexadecimal tag. This is not dependable as a persistent key when generated at runtime.
- Respawn configuration is copied via MonsterSpawn.respawn -> NPC.respawnTime. On NPC death, NPC.E() schedules a RESPAWN action using spawnerID and configured delay. The marker's MonsterSpawn action handler checks party/spawn conditions and calls the spawn routine. The flow links the dead instance back to its originating marker.

### Identity recommendation (confirmed fields, policy still to design)
- Runtime identity: (area/map ID, uniqueID).
- Ordinary map-spawn persistent profile candidate: (area/map ID, spawnerID, spawn_id); enrich with unique_tag when present. spawnerID is the map marker object ID and is area-scoped. Verify save/load stability before treating it as a permanent key.
- Do not use spawn_id alone: the same definition can be placed multiple times.
- Do not use random MapObject.tag as durable identity when empty tags are generated.
- For profile binding, handle multiple NPC instances from a single spawn marker and respawn replacement explicitly; actor IDs are new instance identities.

### Separate NPC origins
- Ordinary map spawn: MonsterSpawn.y(); spawnerID assigned, respawn delay may be configured, and marker path can respawn.
- Event-location secondary NPCs: another construction path inside MonsterSpawn.y() creates NPCs around the primary spawn, using separate Spawn definitions and offset coordinates. This path does not show the primary marker's spawnerID assignment. Treat as event/secondary actors unless further tracing proves their own origin/respawn semantics.
- Summons: SkillActions construction path explicitly sets NPC.summoned=true; do not merge into ordinary map-spawn profiles.
- Follower restoration: GameLevelData restores NPCs from follower records and marks dismiss-time followers respawned=true and summoned=true; this is a distinct restore path, not an ordinary spawn marker.
- Constructors initialize summoned=false and respawned=false; explicit callsites above alter these flags.

### Hook and snapshot implications
- Avoid global NPC(Spawn) hooks: they conflate ordinary spawns, event secondary actors, follower restore and summons.
- Spawn/evolution hook candidate remains ordinary MonsterSpawn.y(), preferably after spawn definition selection but before NPC construction/assembly. A separate marker-instance context should carry area, marker ID, spawn definition, unique tag and location.
- Death observation can use the already traced MapActor DEAD-state path, but duplicate/event timing guards are mandatory. NPC.E() is game-side death/reward/quest/respawn handling and should not be replaced.
- Runtime snapshots should sample primitive identity/position/faction/HP/target/state fields on the main thread and avoid retaining live NPC/Coords/faction arrays.

### Confidence and unresolved
- Confirmed source: NPC.spawn_id, spawnerID, respawnTime, summoned, respawned; MonsterSpawn.y() ordinary construction and marker ID assignment; NPC death respawn action scheduling; follower restore and summon flag assignments; secondary event-location construction.
- Interpretation: (area, spawnerID, spawn_id[, unique_tag]) is the strongest persistent identity candidate for ordinary map-spawned actors.
- Unresolved: map marker ID stability across save/load/reconstruction and maps; whether a marker can spawn multiple concurrent instances; full despawn/removal semantics; event-secondary actor identity/respawn; precise timing of death observation relative to rewards and onDie actions. No patch/build/runtime test performed.

Next audit: trace map marker ID serialization/stability, actor removal/despawn paths and spawn conditions, and confirm whether ordinary spawn marker object identity survives save/load. Continue distinguishing confirmed source from inference.


## Seventeenth audit pass: actor removal and map-marker ID persistence

GameLevelData cleanup removes NPCs from the live list when GameObject.destroy is true (clearing the flag first). This is cleanup, not a reliable death signal: dismissal/despawn can also remove actors. Use the DEAD-state observation candidate for death and prune runtime actor tables during sampling/level cleanup.

GameLevel.d() allocates IDs by incrementing GameLevelData.lastID. GameLevelData constructor initializes it to zero and reset sets it to one. The active archive has no direct lastID serialization reference. Marker/spawner ID is confirmed as a runtime link, but save/load stability is unconfirmed; deterministic reconstruction is inference only.

Updated identity policy:
- Runtime actor: area/map + uniqueID.
- Runtime marker link: area/map + spawnerID.
- Persistent marker profile: area/map + explicit unique_tag when available; otherwise stable descriptor (spawn_ID, coordinates and relevant marker fields) with collision detection/versioning. Do not treat spawnerID or random generated tag as durable without proof.

No patch/build/runtime test. Next: trace marker parsing/ID assignment order and distinguish death, dismissal, despawn/removal paths.

## Eighteenth audit pass: map marker construction and ID assignment

MonsterSpawn construction callsites are concentrated in the active map/game initialization flow (e/a/b/b.smali). The constructor receives map coordinates and marker configuration; the ordinary map parser adds constructed MonsterSpawn objects to GameLevelData.spawns. This confirms the marker objects are created during map setup, not restored as persistent actor instances from an observed ID record.

Combined with the earlier allocator trace: marker IDs are assigned by GameObject construction through the level-data counter. The marker runtime ID is therefore tied to map object construction order in the current load. No direct save serialization of marker IDs or lastID was found. Repeated identical load order could yield repeatable IDs, but it is not a persistence contract.

Persistent identity must therefore be decoupled from marker runtime ID. Prefer an explicit marker unique_tag where data provides one. For untagged markers, form a deterministic descriptor from map ID, spawn definition ID, marker coordinates and relevant marker configuration, and detect collisions. Keep spawnerID only as a current-map lookup/link.

Confirmed: constructor callsites, coordinate/config arguments, insertion into level spawns list, ID allocator source. Unresolved: exact parser ordering across all map object types, whether load order remains stable after content/mod changes, and collision rates of fallback descriptors. No patch/build/runtime test.

## Nineteenth audit pass: death-state hook ordering and duplicate guard

MapActor.a(ActorState) writes the new state first, then calls virtual W(), then executes the existing PassiveSchoolXP death-observation callback when the new state is DEAD and the object is NPC. Thus the current observation seam is after state assignment and W(), but before the setter returns. This source ordering is confirmed.

Hermes should observe, not replace, this setter or W(). The callback may be reached more than once for an already-DEAD NPC or through repeated state assignments; deduplicate by runtime actor key and lifecycle generation (area + uniqueID, with respawn/reconstruction treated as a new instance). Ensure no event is emitted for non-NPC MapActors. If an actor can be revived/reused, clear/rearm the guard only on a confirmed transition out of DEAD; that reuse path remains untraced.

Candidate payload at this seam: actor runtime key, source state, area, primitive current position, definition/spawner descriptors, and a bounded copied death context. Do not invoke tactical logic or modify NPC lists from the state setter. No patch/build/runtime test.

## Twentieth audit pass: spawn eligibility, lifecycle gates and removal semantics

### Spawn gates (source-confirmed)
- MonsterSpawn action handler consumes SPAWN and RESPAWN messages. Both check Party's spawn/unique-tag suppression and the marker ConditionsSet before calling y(). RESPAWN sets markRespawn=true before y().
- y() first applies day/night cycle eligibility. If cycle excludes the current period, it returns without constructing an NPC. This can defer/skip the action; Hermes must not assume every scheduled respawn produces an actor.
- y() then handles quest/event-specific branches and chooses the Spawn definition. The selected definition may be mutated by rare/uncommon selection (the helper A() updates spawn_id), so the adapter should capture the final selected definition ID after selection, not the marker's initial spawn_id.
- Later, ordinary NPC construction sets spawnerID from the marker object ID; spawn marker unique_tag is copied only when non-empty. Respawn flag is propagated as NPC.respawned when markRespawn is true.
- There is a Party companion/follower reuse branch in y(): an existing party NPC may be relocated/reinitialized instead of creating a normal fresh instance. Evolution hooks must explicitly exclude or handle this branch; constructor-only assumptions fail here.

### Removal and condition-driven cleanup
- GameLevelData.a() scans live NPCs against spawn markers. When an NPC's spawnerID matches a marker and marker v() indicates the marker is inactive/invalid, it marks that NPC destroy=true. This is marker-condition cleanup, not death.
- GameLevelData.i() removes NPCs whose actor state is DEAD from the live NPC list and invokes the existing Fury removal callback. This is a separate cleanup pass and appears state-based rather than destroy-flag based.
- GameLevelData.k() clears all level lists during reset/unload and invokes current mod reset hooks. This is area lifecycle cleanup, not NPC death/despawn events.
- Therefore Hermes lifecycle taxonomy must distinguish: combat death (DEAD state observer), marker/condition removal (destroy flag then cleanup), level reset/unload (bulk clear), party NPC relocation/reuse, summons/follower restore, and ordinary respawn. Do not infer a death from list removal.

### Integration implications
- Spawn observation/evolution decision should be placed in the ordinary marker path after all eligibility gates and after final definition selection, but before NPC assembly. If the party-NPC reuse branch is selected, route through a separate policy and do not count it as a new ordinary spawn.
- For respawn/evolution memory, `markRespawn` is a game-local flag and is reset/used in the marker flow. Do not persist it as a Hermes lifecycle token.
- Candidate hook should capture marker key/descriptor, selected definition ID, cycle/quest/event gate result, and whether this is respawn or initial spawn. Keep original conditions, message handling, and marker logic intact.
- No patch/build/runtime test.


## Twenty-first audit pass: construction boundary and event-secondary actors

### Primary ordinary NPC assembly boundary
- MonsterSpawn.y() selects/adjusts the Spawn definition and creates a copy of the Spawn record, applies marker overrides (conversation, wander, name/portrait and related parameters), loads the animation, then constructs the primary NPC.
- After construction it copies marker tag, binds marker object ID through NPC.v(int), sets marker coordinates, inserts the NPC into GameLevelData, and runs NPC initialization methods before applying remaining marker overrides/flags (facing, visibility, faction, unique_tag, alwaysReward, conversation trigger, skills, respawned and cycle).
- Therefore the safest conceptual evolution seam is **after eligibility and final Spawn selection, before NPC construction**, with a bounded context for marker overrides; but the implementation must preserve all downstream original override/initialization order. Replacing the Spawn definition too early could be overwritten by quest/name/portrait/skill logic; replacing too late would require mutating an assembled NPC and could bypass constructor-derived stats.
- No global constructor hook. The ordinary marker path is the only presently confirmed seam for ordinary map-spawn evolution.

### Event-location secondary actors
- The event-location branch parses secondary spawn IDs and constructs additional NPCs directly from Rules.Spawn copies. It offsets their coordinates around the primary actor, adds them to level NPCs and initializes them, then copies the primary actor's faction slots. This is a separate actor creation path inside the same marker routine.
- Secondary actors do not receive the primary marker spawnerID assignment in the observed branch and don't receive the primary marker unique_tag/tag binding. Their persistent identity should be derived from event identity + secondary spawn definition + deterministic ordinal/position if a persistent profile is required. Otherwise keep them ephemeral event actors and do not create long-lived personal profiles.
- If primary actor evolution changes faction or event composition, the secondary actors' faction copy occurs after their construction, so adapter logic should account for final faction values rather than constructor defaults.

### Hook architecture refinement
- Use a spawn-selection hook/bridge that receives marker context and original selected Spawn ID, returns either unchanged or replacement Spawn ID/selection descriptor. It should be pure or bounded and must not alter game collections.
- The original MonsterSpawn.y() must continue to own all construction, insertion, initialization and marker overrides. A separate post-construction observational hook can register actor runtime key and actual final data.
- Track secondary event actors as child/ephemeral instances under a spawn-event context; avoid attaching them to the primary persistent spawn identity.
- Confirmed source analysis only; no patch/build/runtime test.


## Twenty-second audit pass: lethal HP, downed states, recovery, and removal

Source baseline: current `EK ENB 3.0_src.zip` (2026-11-29). Source inspection only.

### State semantics confirmed
- `MapActor.N()` is true for exactly states `ActorState.e` and `ActorState.j`. It is a generic down/dead/recovering predicate, not final-death predicate.
- `ActorState.e` is used by `GameLevelData.i()` for NPC removal from the live NPC collection. `ActorState.j` is not removed by that method.
- `MapActor.E()` sets `e` only when `N()` is false, then sets movementBlocked. Repeated calls while in either e/j do not transition through this method.
- State setter writes state first, calls `W()`, then the existing Fury death observer when state e is assigned to an NPC. Hermes hooks should dedupe repeated state assignments and distinguish transition from assignment.

### NPC recoverable branches
- `NPC.E()` checks regeneration (when receivedDamage is not the qualifying damage case), immortal, and companionSpawn. If applicable, assigns state j, sets AI state e, schedules `RECOVER` after 8 game-time units, and returns before ordinary reward/death processing.
- Otherwise, it may register a party follower through `NPC.P()`, then ordinary death/reward logic invokes superclass `MapActor.E()` in the ordinary branch.
- In `NPC.a(F)`, an NPC in state b with HP 0 and `P()` true is assigned state e and receives `RECOVER` after 1 game-time unit. This special follower pathway uses the removal state, so verify scheduler ordering before assuming recovery precedes removal.
- `RECOVER`: when `N()` is true and AI.b() is true, it checks blocked position against NPC and player. If blocked, reschedules after 5 game-time units. If unblocked, restores state b, AI state b, calls `MapActor.U()`, and restores HP to half in the party branch; another branch restores full HP. Skill actions are reapplied.
- `Character.l(I)` does not heal while state e or destroy=true. This is a guard, not a universal death definition.

### Removal/lifecycle boundary
- `GameLevelData.i()` removes NPCs whose state is exactly e, calling Fury removed observer immediately before iterator removal. State j survives.
- `GameLevelData.k()` bulk reset/unload clears collections; not a death signal.
- Marker/condition cleanup marks linked NPC destroy when marker becomes inactive. Separate from combat death and dead-list cleanup.

### Hermes implications
- Do not infer death from HP=0, `N()`, or state j. `N()` merges e+j and is unsuitable as a death predicate.
- Candidate final-death observation is exact state e assignment, with dedupe/revival lifecycle handling and area-scoped actor identity. Party-follower e+RECOVER is a special exception; verify scheduler order before treating it as durable death/removal.
- State j should be a separate downed/recovering event, not death/evolution/nemesis kill.
- Reset/unload, condition removal, respawn and actor reuse remain separate. Snapshotting only final-state NPC lists loses transient lifecycle distinctions.
- No patch/build/runtime test.


## Twenty-third audit pass: deferred RECOVER delivery order

Source baseline: current `EK ENB 3.0_src.zip`; inspection only.

- `GameObject.a(name, receiver, delay)` forwards to `MessageRouter` with a delivery delay. MessageRouter stores delivery time and sorts its queue.
- `GameLevel` frame update advances GameData game time first, then calls `MessageRouter.c()` before subsequent map-sprite updates in the frame. Due messages are dispatched to the receiver object by ID. Therefore RECOVER is a delayed game-time message, not a synchronous state restoration.
- RECOVER delays seen in the NPC paths: 8 units for regeneration/immortal/companionSpawn down-state j; 1 unit for party follower HP-zero e-state; blocked recovery reschedules at 5 units.
- `GameLevelData.i()` exact-e NPC cleanup is confirmed at a screen/level save-state path (before Serializer capture), not yet proven to run every frame. This is relevant to the special e-state + 1-unit RECOVER branch: it may be recoverable before cleanup depending on gameplay/update/transition timing, but must not be assumed safe without testing the complete call order.
- Confirmed source facts do not establish units beyond game-time scheduling semantics or exact cleanup cadence across all paths.

Hermes must observe distinct events: state assignment e, state j/downed, scheduled recovery, successful recovery to b, live-list removal, condition removal, reset/unload. Treat exact-e as candidate death signal only with dedupe and an exception policy for the party follower recovery path. No patch/build/runtime test.


## Twenty-fourth audit pass: cleanup cadence and list-removal boundary

Current Smali source inspected with Python from `EK ENB 3.0_src.zip`; no patch/build/runtime test.

- Full archive search found only one direct call to `GameLevelData.i()`: save path in `e/a/b/b.smali`, immediately before `Serializer.f()`.
- `GameLevelData.i()` iterates the NPC collection and removes only actors whose exact state is `ActorState.e`; it calls existing Fury removal observer immediately before iterator removal. State j remains in the collection.
- `GameLevelData.a(NPC)` simply appends the NPC to its NPC list. `GameLevel.a(NPC)` calls that add then `NPC.M0()` (the spawn/registration initialization method in this path). This confirms NPC collection is the live registry used by lookups, but does not prove every frame-update/render loop has been fully mapped yet.
- `GameLevelData.k()` is called from three reset/load/new-game paths in `e/a/b/b.smali` and `GameData.smali`; it clears collections and MessageRouter. Separate bulk lifecycle, not per-NPC death cleanup.
- `GameLevel.a(F)` advances game time and dispatches MessageRouter, then updates MapSprite collection `GameLevel.d`; it does not visibly iterate NPC collection in this method. Frame loop in `e/a/b/b.a(F)` calls this level update, then ModHooks.onFrame, then tile/visibility and map rendering helpers. Actor update loop remains a separate tracing target.

### Hermes implication
Do not assume dead NPCs are immediately removed from GameLevelData.npcs at death or every frame. The only direct cleanup call found is the save path; exact e actors may remain in the live registry between death and save/other lifecycle operations. Candidate final-death observation must be separated from registry removal. The e+RECOVER follower path may therefore be less endangered by immediate cleanup than previously assumed, but scheduler and other indirect cleanup paths still require tracing. No runtime conclusion.


## Twenty-fourth audit pass: main frame ordering (partial)

Source baseline: active `EK ENB 3.0_src.zip`; Smali source inspection.

- Main screen frame `e/a/b/b.a(F)` calls `GameLevel.a(F)` then `ModHooks.onFrame(F)`.
- Active gameplay `GameLevel.a(F)` prepares cached lists, updates GameConsole, advances GameData game time by frame delta, dispatches due messages through `MessageRouter.c()`, then explicitly iterates `GameLevel.d` and invokes `MapSprite.a(F)` on each. It later updates realTime.
- `MessageRouter.c()` repeatedly dispatches earliest queued messages while deliveryTime <= current game time; each message is removed before receiver resolution/delivery.
- List preparation clears cached lists, copies GameLevelData.npcs into `GameLevel.c`, appends Player, and separately obtains the MapSprite list into `GameLevel.d`. Thus the explicit MapSprite update loop operates on d, not the NPC snapshot c.
- Hermes onFrame is after game-time advance, due-message dispatch and explicit MapSprite update. The NPC actor update/AI iteration is not yet completely traced; do not infer it from the d loop.
- `GameLevelData.i()` exact-e cleanup is located in the screen initialization/area-transition save path before serializer capture, not established as per-frame cleanup.

No patch/build/runtime test. Next trace NPC list c consumers and actor update call sites, including whether recoverable e-state can persist until RECOVER delivery.


## Twenty-fifth audit pass: GameLevel.c consumers (partial)

- The cached `GameLevel.c` actor list contains GameLevelData NPCs plus Player, while `GameLevel.d` is a separate MapSprite list.
- Audited consumers of `GameLevel.c` in the rendering/visibility/world interaction code include faction-intersection checks, actor-state `N()` checks, position/range checks, visible NPC selection, and actor spatial/collision queries.
- These consumers establish `c` as an actor snapshot/cache used by visibility and interaction systems, but do not establish that it is a per-frame AI/update loop.
- No full caller of NPC's frame/update method has yet been established. Do not hook Hermes AI/tick to the `c` list or assume its contents are updated at the same point as `GameLevel.d` MapSprites.

Source inspection only. Continue tracing NPC update call sites and lifecycle timing. No patch/build/runtime test.


## Twenty-fifth audit pass: actor render-list semantics

Current source inspected with Python. No patch/build/runtime test.

- `GameLevel.c` and `GameLevel.d` are initialized as distinct ArrayLists. Getter `GameLevel.e()` exposes c typed `MapActor`; frame method `GameLevel.a(F)` updates d typed `MapSprite`.
- Renderer in `e/a/a/a.smali` scans `GameLevel.c` for NPCs and excludes NPCs when `MapActor.N()` is true (states e or j), `visibleToPlayer` is false, or `NPC.P()` indicates party member. Eligible actors are collected in a render list. This confirms state e/j actors are omitted from this NPC rendering collection, even though they can remain in GameLevelData.npcs.
- This render filtering is not registry removal and is not evidence of actor update cessation. The actor update loop still requires tracing through rendering/AI manager paths.
- `GameLevelData.i()` remains a save-path exact-e cleanup, the only direct invocation found. Keep death observation, visual/render suppression, registry removal, and reset/unload separate in Hermes lifecycle model.


## Twenty-sixth audit pass: delayed action receiver path and cleanup cadence

- `MessageRouter.c()` resolves message receiver through `GameLevel.c(receiverId)` and, when found, calls the generic `GameObject.a(name, sender, data, DamageData)` dispatch method. Thus RECOVER reaches the receiver's normal action handler after queue removal; it is not a direct scheduler-side state mutation.
- The only exact-e NPC removal call located so far is `GameLevelData.i()` from screen initialization/area transition save flow, before serialization. The method itself removes exact-e entries and invokes Fury removed callback before iterator removal. No per-frame invocation has been found in current archive.
- This narrows the e-state follower RECOVER exception: the state can remain in the NPC registry between assignment and delayed message dispatch, because immediate frame cleanup is not established. This is source-path evidence, not proof that no indirect removal path exists; other cleanup and reset paths still need audit.
- Message queue is processed in `GameLevel.a(F)` after game-time advance, and the main screen calls Hermes `ModHooks.onFrame(F)` afterward. A due RECOVER can therefore be delivered before Hermes frame observation in that frame. Hermes event bridge should separately observe state assignment and state restoration, rather than only sampling the post-message state.

No patch/build/runtime test.


## Twenty-sixth audit pass: NPC frame update path and registry cleanup correction

Current archive source inspected via Python. No patch/build/runtime test.

### Confirmed frame update path
- `GameLevel.a()` rebuilds `GameLevel.c` from GameLevelData.npcs plus Player, and obtains `GameLevel.d` from `GameLevelData.y()`.
- `GameLevelData.y()` returns the composite MapSprite list `GameLevelData.b`: loots, NPCs, plants, map items/effects, traps, static NPCs, projectiles, plus player. It performs destroy-flag cleanup while composing the list.
- `GameLevel.a(F)` advances game time, dispatches MessageRouter, then iterates `GameLevel.d` as MapSprite and calls virtual `MapSprite.a(F)`. Since NPC derives through MapSprite and overrides `a(F)`, NPC frame updates occur through this list. Earlier statement that actor frame-update loop remained untraced is now resolved.
- NPC.a(F) checks/initializes AI, handles HP-zero party follower branch, then when MapActor.N() is true (states e/j) sets AI state e and calls Character.a(F); otherwise runs NPC-specific normal tick logic and eventually Character.a(F). Character.a(F) updates SkillSet then MapActor.a(F).
- MapActor.a(F) performs movement/state-time update; its main logic excludes exact e and k, but j is not excluded by that exact state gate. NPC down-state branch is separate from ordinary alive AI tick.

### Cleanup correction and cadence
- `GameLevel.a()` is called before every level frame update; it clears/rebuilds c/d from current registries.
- `GameLevelData.y()` removes destroy-flagged NPCs from `npcs` (resetting destroy flag before removal) during composite MapSprite-list construction. This is the ordinary per-frame registry cleanup path, distinct from exact-e `GameLevelData.i()` save cleanup.
- `GameLevelData.i()` remains a second cleanup path, exact state e removal during save flow. Thus earlier audit pass 24 statement that only save path removal was found was incomplete: the destroy-flag cleanup in y() was overlooked. Correct interpretation: state e alone does not cause per-frame removal; destroy=true does.
- NPC state e can remain in registry and update through the frame list, but rendering filters e/j. It is not immediately removed solely because state e.

### Hermes lifecycle implications
- Separate final-death observation (state e), recoverable down (j), destroy-flag registry removal, save-time exact-e cleanup, render suppression, and reset/unload.
- The party follower e+RECOVER after 1 unit is not automatically removed by per-frame cleanup unless destroy is set; this makes recovery plausible before save cleanup, but scheduler/recovery execution ordering still requires full trace/test.
- No patch/build/runtime test.


## Twenty-seventh audit pass: NPC destroy-flag origins

Source inspected with Python from active archive; no patch/build/runtime test.

- Direct NPC `destroy=true` writes found: (1) `NPC.F0()` dismiss flow; (2) `GameLevelData.a()` spawn-condition cleanup, where NPC.H0() spawner marker ID matches MonsterSpawn ID and that marker's `v()` reports inactive. `GameLevelData.a()` is called from level/frame initialization path `e/a/b/b.smali`.
- `NPC.F0()` displays DISMISSED, calls Party follower cleanup, sets destroy=true, and schedules a later dismissal action. Registry removal occurs in GameLevelData.y() destroy cleanup on the next composite-list rebuild, not at state assignment.
- ScriptedAction has generic tagged-object destruction branches: tagged MapActor objects in GameLevel.e() and StaticNPC entries are marked destroy=true. This may affect NPCs through actor list, but the precise actions/targets should be classified by opcode/dispatch branch before treating as universal NPC removal.
- `GameLevelData.a()` also marks StaticNPC destroy when its spawnConditions fail. It marks ordinary NPC destroy when linked marker ID is found and `MonsterSpawn.v()` is false; this is marker/condition cleanup, not combat death.
- `GameLevelData.y()` clears destroy flag before removing NPC from `npcs` list, which prevents stale destroy state from being reused if object references survive elsewhere. Composite map-sprite list is rebuilt every level frame.

### Lifecycle classification
Combat state e, down state j, dismiss timeout, marker-condition removal, scripted tag destruction, save-time exact-e cleanup, and reset/unload are distinct causes. Hermes should avoid counting destroy-flag removals as kills and should capture cause when available. No runtime validation.


## Twenty-eighth audit pass: ScriptedAction destroy branches and NPC removal causes

Source inspected from active archive using Python. No patch/build/runtime test.

- ScriptedAction enum ordinal-to-switch mapping was verified from the enum and packed-switch payload.
- `NPCDespawn` (ordinal 25) is the branch that marks tagged objects in `GameLevel.e()` (MapActor list) destroy=true, and also tagged StaticNPC objects in the `GameLevel.k()` list. It resets Player.numActivables afterward. The branch uses exact trimmed tag equality. This is scripted tag-based despawn, not a kill.
- The other destroy write in ScriptedAction is in the `Detect` (ordinal 58) branch, but inspection shows this branch calls `MapSprite.y()` on matching tagged actors and StaticNPCs rather than setting destroy. Earlier generic destroy-write scan had attributed surrounding lines too broadly; this is corrected.
- `NPC.F0()` is the direct NPC dismiss path: Party cleanup, destroy=true, and delayed dismissal action. This is separate from ScriptedAction NPCDespawn.
- `GameLevelData.a()` marker-condition cleanup is another NPC destroy cause: matching spawnerID + marker inactive.
- Archive-wide GameObject.destroy=true writes show other entities (Loot, effects, plants, player, projectile, traps) and are not NPC lifecycle signals. NPC-specific confirmed causes currently: dismiss, scripted NPCDespawn by tag, marker-condition removal, plus reset/unload bulk clear and save exact-e cleanup.
- Exact-e save cleanup does not set destroy; it directly removes NPCs. Capture death observation separately.

### Hermes event categories
Kill/death state e; down/recover j; dismiss; scripted tag NPCDespawn; marker-condition removal; save-time dead cleanup; reset/unload; ordinary respawn; party relocation/reuse; summons/follower restoration. Do not collapse these into a generic actor-removal event or award kill/evolution credit for scripted/condition removal.


## Twenty-ninth audit pass: direct despawn and dismiss behavior

Source inspected from current archive with Python; no patch/build/runtime test.

- `NPC.F0()` direct dismiss method emits DISMISSED feedback, invokes Party follower cleanup, sets `destroy=true`, and queues a later dismissal action after 1.4 game-time units. This is a dismissal/party-management event, not combat death. The registry destroy cleanup may occur on next `GameLevelData.y()` composite list rebuild.
- `ScriptedAction.NPCDespawn` is confirmed by enum ordinal 25/switch branch: exact trimmed tag match over `GameLevel.e()` MapActor list and `GameLevel.k()` StaticNPC list, marking matching entries destroy=true. The branch also resets `Player.numActivables`. It can remove NPCs without death, and matches potentially multiple objects sharing the tag.
- `Detect` action branch (ordinal 58) calls `MapSprite.y()` on matching tagged actor/static entries; this does not set destroy. Avoid conflating with NPCDespawn.
- `NPCTryToDespawn` ordinal 59 was not semantically reconciled with its switch branch during this pass; branch behavior appears UI/shop related. Treat its source label as unresolved until mapping audit, do not use as lifecycle evidence.
- NPC destroy=true writes elsewhere are limited to dismiss and marker-condition cleanup in confirmed NPC paths; GameLevelData.y() removes destroy flagged NPCs, resetting the flag before registry removal. Save cleanup `GameLevelData.i()` directly removes exact-e actors separately.

### Hermes event design
Capture a cause-specific removal event before destroy cleanup: dismiss; scripted tag despawn; marker/condition cleanup; plus bulk reset/unload. Death/e and down/j are state observations, not removal causes. Do not grant kill/evolution/nemesis credit for any scripted or condition removal. No runtime validation.


## Thirtieth audit pass: NPCTryToDespawn is distance-based, not shop UI

Correction to pass 29: enum ordinal mapping was rechecked against constructor ordinals and the actual packed-switch table. `NPCTryToDespawn` ordinal 59 maps to `:pswitch_2b`, not `:pswitch_2a`; `:pswitch_2a` is a shop-opening branch. The correct branch is confirmed below.

- `NPCTryToDespawn` scans GameLevel.e() MapActors and exact trimmed tag matches; calls `MapSprite.y()` on each.
- It scans GameLevel.k() StaticNPCs and calls `StaticNPC.y()` on exact trimmed tag matches, then performs a separate pass over matching StaticNPCs setting destroy=true. This duplicate/extra behavior is present in source and should be preserved/treated cautiously; its exact intent is not inferred.
- `MapSprite.y()` checks absolute x/y separation from Player against 0xE0 (224 map units) on both axes. If either coordinate difference is >=224, it sets destroy=true. If both are <224, it schedules `TRY_TO_DESPAWN` on itself after 2 game-time units.
- Character message handler for `TRY_TO_DESPAWN` calls MapSprite.y() again. Thus nearby tagged actors defer the destroy decision and re-check later; distant actors are marked destroy. This is an area-distance cleanup mechanism, not death.
- `Detect` ordinal 58 maps to a different branch: it emits DETECTION player feedback, with no matching-tag despawn logic. Earlier pass 28/29 interpretation of Detect tag-based y() calls was wrong due to packed-switch ordinal misalignment; corrected.
- `NPCDespawn` ordinal25 maps correctly to tag destroy branch. `NPCTryToDespawn` is ordinal59 and `Detect` ordinal58. Packed-switch mapping has a nontrivial exception around ordinal34, so names must be verified against enum ordinal and switch table, not label arithmetic.

Hermes must classify NPCTryToDespawn and `MapSprite.y()` destroy as proximity/area cleanup; no kill credit. No patch/build/runtime test.


## Thirty-first audit pass: scripted NPC movement, faction, AI and follower transitions

Source inspected from current archive using Python; no patch/build/runtime test.

### Tag-directed commands (exact trimmed tag matching)
- `NPCGoTo`: split payload tag + map-object name; for every matching MapActor tag, resolves destination Coords and calls MapActor.d(Coords) and MapActor.b(Coords). This changes movement destination/route; no destroy or spawn identity write observed.
- `NPCSpawn`: iterates MonsterSpawn markers and calls y() for every matching marker tag; existing spawn gates/selection/creation logic remains authoritative.
- `NPCHostile`: casts matching MapActors to NPC and calls B0(); B0 refuses exact state e and sets patroller AI/faction, creates PatrollerAI and initializes it. Scripted AI/faction transition, not death/removal.
- `NPCFollow`: if payload tag nonempty, all matching MapActors cast NPC, call z0(), then x/y set to player coordinates. z0() sets companion AI type and faction, initializes AI/spot-check timing; companionSpawn NPC is added to Party, otherwise if P() false a companion candidate record is added to Party using spawn_ID and NPC details. This is conversion/party bookkeeping and relocation, not object replacement or death. If payload is empty, command acts on current companion ID in UI context and also copies player coordinates.
- `NPCAttack`: only when Party.h() indicates companion context; updates current companion attackStrategy for strings never/defend/close/all. No NPC creation/removal.
- `NPCWait`/`NPCDontWait`: set wait boolean on current Party companion.
- `NPCStopFollowing` and `Disband` resolve target companion/current NPC and call O0(), restoring AI_type/faction from spawn definition and reinitializing; no direct destroy write in method.
- `NPCMoveRandom`: current companion NPC K0() saves its current coordinates to spawnPos, sets wanderDistanceMapPoints=128, calls A0(), disables AI and queues ENABLE_AI after 4 game-time units. Temporary AI/movement state change.

### Identity and event implications
These commands can mutate AI type, faction, position, target destination, wait/attack strategy and Party companion/candidate status without constructing a new NPC. Runtime actor key remains area+uniqueID unless actor is later reset/reallocated. Hermes must observe these as state transitions/commands, not spawn/death; stable persistent profile may need spawn identity plus explicit actor rebind. Tag matches can affect multiple NPCs; command payload/tag is not guaranteed unique.


## Thirty-second audit pass: summon and Party-wide dismissal/reset

Source inspected from current archive with Python; no patch/build/runtime test.

- `Summon` ScriptedAction calls `SkillActions.a(Character,String,int,int)` using the selected spawn definition and duration/range parameters.
- SkillActions summon path constructs a fresh NPC from copied Spawn, adds it to GameLevelData, calls M0()/y0(), sets visibility, then assigns summoned=true and respawned=true, dismissTime based on game time + payload duration, outsider=true, and emits SUMMONED UI/effect. Runtime uniqueID is new from GameObject construction. Depending on caller actor context, summon can be tagged `player_summon` and converted through NPC.z0() (companion AI/faction and Party candidate/follower bookkeeping); otherwise inherits caster faction slots. Summons are temporary instances, distinct from ordinary marker-spawn profiles and follower restore.
- `DisbandAll` (ordinal92) calls Party.a(). Party.a() marks active companion destroy=true via GameObject.l(), then iterates GameLevelData.npcs and marks each NPC where P() true destroy=true, clears activeCompanion and followers list. This is Party-wide dismissal/removal, not kill; destroy cleanup later removes objects from registry.
- `ResetCompanion` calls GameData.F(); if active companion exists, resets companion sheet/skill levels and increments times_reset_companion, emits effect/music. It does not remove/recreate the NPC or change uniqueID in observed method.
- `PlanarBinding` finds Party.g() NPC and, if not down (`MapActor.N()` false), calls Character.l(80) healing. No creation/removal.
- `Recall` and `Teleport` ScriptedActions only invoke player skill checks and schedule player messages/actions; no direct NPC lifecycle manipulation in these branches.
- `DisbandParty` ordinal34 maps to `pswitch_0`, which returns immediately. In this dispatcher implementation it is a no-op; do not infer from action name.
- `UpgradeCompanion` changes current companion skills/perks via NPC.k(...) and companion-specific skill additions. No actor creation/removal in the inspected branch.

### Hermes event model additions
Summon creation, temporary expiry/dismissal, player-summon tagging/faction setup, Party disband destroy marking, companion skill reset, and healing are separate from combat death. Capture summon origin/context and lifecycle flags; persistent spawn-profile evolution should not apply to summons unless explicitly intended. No runtime validation.


### 33. Level transitions, follower persistence, reconstruction and runtime-ID reallocation

- Transition handler saves current level before changing CurrentLevel: runs GameLevelData.i() cleanup, Serializer.f() save, stores player's remembered area, then GameLevelData.o() updates Party follower records from matching live NPCs. After asset/level teardown, GameLevelData.k() clears per-level collections, CurrentLevel changes, and the target level is loaded/initialized.
- Follower persistence is a partial snapshot, not a full NPC serialization: Follower stores spawn_id, NPCSerializedSpawnData (tag, conversation, name, portrait, wander and conditions), missingHP, dismissTime, lastLevel. GameLevelData.o() matches live NPCs by spawn_id+tag and updates missingHP, dismissTime and lastLevel. It resets missingHP/dismissTime before scanning, so if no live match these fields are cleared; lastLevel is not explicitly reset in the observed code.
- Follower reconstruction path in GameLevelData.m(): compares existing NPCs by spawn_id+tag and removes a matching follower record from the restore iterator; otherwise constructs a copied Spawn and new NPC. Restores serialized spawn overrides, tag, player position, spawner ID 0, faction, registration/init. New runtime uniqueID is assigned by constructor. missingHP and lastLevel are restored; when dismissTime>0, dismissTime, respawned=true, summoned=true and outsider=true are restored. This is object reconstruction, not ID continuity.
- Active companion special path: relocates current Party companion to player, calls NPC.v(0), GameObject.o() to allocate a new uniqueID, then companion initialization/faction/registration and recovery scheduling if down. Logical companion can therefore keep its identity/profile while runtime ID is explicitly replaced during level setup.
- GameObject.o() is a simple ID reallocator (GameLevel.d() increments current level data lastID). Observed call sites: party companion relocation in GameLevelData.m(); party NPC reuse/relocation in MonsterSpawn.y(); duplicate-ID repair in GameLevelData.b(); runtime duplicate-ID repair in GameLevel.a(F). These are ID reallocation/repair, not evidence of new logical actors.
- Duplicate-ID repair: GameLevelData.b() checks NPC IDs within the NPC list and reallocates collisions. GameLevel.a(F) checks broader sprite/NPC collisions after initialization delay, excludes Party NPCs (P()), reallocates NPC ID and calls y0(). Identity systems must observe ID changes or avoid treating uniqueID as persistent identity.
- Transition/loading uses level-local GameLevelData. lastID is per-level, constructor initializes it to 0 and reset sets it to 1 (earlier audit). IDs can collide across area changes and can be reallocated within an area.
- Identity implications: persistent ordinary-spawn profiles should key by stable spawn-marker identity + map/area + final spawn definition/context, with tag/unique_tag only as supporting disambiguation. Follower profiles need a separate stable Party/follower identity policy. Runtime actor keys remain area + uniqueID + lifecycle generation, and should be rebound after restore/reallocation. Do not merge ordinary marker NPCs, restored followers, active companion relocations, summons or event-child NPCs just because spawn_id/tag match.
- Source evidence: current archive EK ENB 3.0_src.zip, GameScreen transition method, GameLevelData.m()/o()/b(), GameLevel.a(F), MonsterSpawn.y(), GameObject.o(), Follower.smali. Source audit only; no patch, build or in-game test.


### 34. Party companion/follower registration and persistent identity keys

- NPC.z0() sets AI type to companion, player faction, initializes timing. If companionSpawn=true, registers through Party.a(NPC); otherwise, if NPC.P() is false, creates an Follower record from spawn_id plus NPCSerializedSpawnData populated from conversationTag, name, portrait, tag and other serialized spawn fields, then calls Party.a(spawn_id, followerData).
- Party.a(NPC) sets activeCompanion to NPC.spawn_id and deduplicates companions list by spawn_id only. A matching existing spawn_id triggers the existing-companion branch rather than adding a second object. Active companion lookup (Party.c()), companion existence (Party.c(String)), and companion retrieval by spawn (Party.b(String)) are also spawn_id-based. This is a source-level Party identity constraint; Hermes should not use it as a universal identity key.
- Party.a(spawn_id, followerData) deduplicates follower snapshots using spawn_id, non-null tag equality and name equality (when serialized name exists; null/name handling branch is permissive). New Follower stores spawn_id and snapshot data. This key is distinct from active-companion registry key.
- Follower identity fields are game-level reconstruction fields, not guaranteed unique persistent IDs. tag may be empty/randomized on ordinary spawn, and name may be localized/overridden. Treat them as matching evidence only, with collision policy.
- Follower helper operations use tag-only lookup in several paths; summon cleanup/expiry checks tag containing the literal substring "summon" and then finds the live NPC by tag. Do not reuse these broad game checks as Hermes identity policy.
- Party follower/companion records are mutable and may be cleared/dismissed, hidden, relocated, or reconstructed. Hermes profiles should separate logical identity from membership in Party and current runtime actor instance.
- Source evidence: NPC.z0(), Party.a(NPC), Party.a(String,FollowerData), Party.b(String), Party.c(), Party.c(String), Party helpers for tag/summon handling. Source audit only; no patch/build/in-game test.


### 35. SaveGameData confirms two-layer persistence (GameData/Party and level objects)

- Serializer.SaveGame constructs SaveGameData with gamedata=GameData singleton, leveldata=GameLevelData singleton, queue=MessageRouter queue, and version. JSON serialization writes the combined envelope. Therefore Party.followers/companions live in the GameData layer while live NPC objects live in leveldata; they are distinct persisted structures in one save envelope.
- Serializer.LoadGame parses SaveGameData, restores GameData first, then initializes a transition to saved CurrentLevel and applies saved leveldata via GameLevelData.a(leveldata). It subsequently calls level-data revalidation/initialization methods and world faction restoration. Loading can therefore encounter follower snapshot plus matching NPC object and performs reconciliation through existing GameLevelData logic.
- Level-only save (`Serializer.f()`) serializes GameLevelData separately to per-area save path. Transition handler saves the current level, updates Player remembered area, updates Party follower snapshots through GameLevelData.o(), then unloads/clears and changes CurrentLevel. Full GameData/Party save is a separate SaveGame operation; do not assume level-only serialization commits Party follower snapshots into the main save envelope.
- Persistence model for Hermes: level NPC state and Party follower/companion state are independent sources. Reconciliation must be explicit and idempotent, with precedence/source metadata and no blind duplicate-profile creation. Save/load restoration may produce new runtime objects and IDs.
- Source evidence: Serializer.d(II) SaveGame, Serializer.a(II) LoadGame, Serializer.f() save-level, transition handler, SaveGameData fields. Source audit only; no patch/build/in-game test.


### 36. JSON reflection confirms level-local IDs are persisted, but only within saved-level state

- Verified current bundled LibGDX Json reflection implementation (`com.badlogic.gdx.utils.Json.getFields()` plus Field wrapper): it walks the class hierarchy, attempts accessibility, and filters static, synthetic and transient fields; it does not restrict serialization to public fields. Therefore GameObject.uniqueID (protected, non-static/non-transient) and GameLevelData.lastID (public, non-static/non-transient) are included by ordinary Json serialization.
- Serializer.f() prettyPrints GameLevelData to the per-level save. Saved level data therefore includes lastID and object uniqueID fields, as well as serialized spawns and NPCs. Load path replaces the singleton with the saved GameLevelData object, retaining saved ID state, then performs reconciliation/initialization.
- Map reset/new-map initialization calls GameLevelData.C() to set lastID=1, and map construction allocates IDs through GameObject constructor/GameLevel.d(). Thus newly constructed marker IDs depend on construction order for a fresh map/reset, while IDs and allocator state are preserved in a saved-level JSON snapshot. This corrects the earlier broad statement that marker IDs are not durable: they are save-local durable, not globally durable/stable across fresh map reconstruction, new game/reset, or map changes.
- Hermes candidate policy refined: saved-level marker/spawner IDs may be used as a local association while restoring that exact saved area snapshot, but must not be promoted to global persistent profile identity. Use area/map identity plus stable marker descriptor/unique_tag with collision handling for cross-reset profile identity; keep runtime actor IDs separately.
- Source evidence: GameObject fields/constructor/o(), GameLevelData.lastID and C(), GameLevel.d(), bundled Json reflection, Serializer.f() and load path. Source audit only; no patch/build/in-game test.


### 37. Spawn-marker descriptor mutation and identity fingerprint cautions

- MonsterSpawn map parser populates marker tag, conditions, quest_location/quest_spawn, event_location/event_spawn, unique_tag, faction, name, facing and other SpawnTable/marker parameters. Marker coordinates are converted into game-world MapObject x/y.
- Explicit marker unique_tag is a separate field set by map parser and copied to NPC.unique_tag only when non-empty. It is the strongest map-data identity hint, but must be collision-checked within area and treated as optional.
- Empty marker tag is not a stable identity: during ordinary spawn, MonsterSpawn.y() generates a random hex tag and writes it back to marker before copying to NPC. Fresh map/reset can regenerate a different tag.
- Marker spawn_id is mutable. Rare/uncommon selection writes selected variant into spawn_id; dynamic quest variation can replace spawn_id/name/spawnLevel/faction; dynamic event branch can replace spawn_id/name. Keep variant fields and quest/event context in descriptor; do not assume current spawn_id is original marker definition.
- Descriptor fingerprint fallback should include area/map ID, marker coordinates, explicit unique_tag if present, marker type, base/variant spawn fields, quest/event location/spawn context, and collision-resolution ordinal only if deterministic ordering is proven. Tag/name/faction are mutable or overrideable and should be supporting fields rather than sole identity.
- NPC.unique_tag and runtime tag are copied differently: explicit marker unique_tag is persistent-data property; tag is matching/despawn/party-facing map field and may be randomized. Do not conflate them.
- Source evidence: GameScreen map parser property branches, MonsterSpawn constructor/setter/dynamic quest/event/rare selection/y() spawn. Source audit only; no patch/build/in-game test.


### 38. Saved-level NPC reconciliation filters are Party restoration, not death

- GameLevelData.a(savedData) validates saved level/spawn state, installs the saved leveldata singleton, then filters NPC collection before normal initialization. In ordinary save/load mode (Serializer.e=false), it removes saved NPCs if Party recognizes them by spawn_id+tag OR NPC.I0() returns true. NPC.I0() is specifically AI instanceof CompanionAI. These removals prevent Party follower/companion representations from duplicating level NPCs; they are not combat death/despawn evidence.
- During loading mode (Serializer.e=true), if Party has active companion, it removes saved NPC records whose spawn_id matches active companion spawn_id, then resets/rebinds current companion runtime ID and runs companion/faction/AI/register/init/recovery setup. Matching is spawn_id-only in this branch.
- Hermes lifecycle classification must include SAVED_LEVEL_RECONCILIATION / PARTY_RESTORATION. A saved NPC absent after load may have been intentionally filtered for reconstruction from Party; do not mark its persistent profile dead or absent without following the corresponding Party restore/rebind path.
- Source evidence: GameLevelData.a(savedData) complete method, NPC.I0(), Party matching helpers and Serializer load flag. Source audit only; no patch/build/in-game test.


### 39. Saved-level validity window and map-reset lifecycle

- GameLevelData.a(savedData) checks saved NPC lastTick values during ordinary level transition/load (Serializer.e=false). It tracks max lastTick (initial 0) and minimum positive lastTick (initial current game time). If max lastTick is ahead of current game time, saved data is invalid; if minimum positive lastTick + 1080 game-time units is strictly less than current game time, saved data is stale. This corresponds to 24 game-hours on the previously verified 45 units/hour clock. Invalidity sets GameLevelData.c=true and returns without installing the saved object.
- Empty spawn list can also trigger invalidity when map loader reports the map has spawn markers (map-loader predicate verified in this branch). The flag is handled by transition flow, which respawns/reinitializes map rather than using the saved level data.
- Full save-game load (`Serializer.e=true`) skips the lastTick validity window; this makes full save/load semantics differ from ordinary area transitions. It then performs Party active-companion reconciliation.
- Lifecycle classification add: AREA_SAVED_STATE_EXPIRED / LEVEL_RESET. A reset caused by save-age validation is not a combat-death signal and should not delete persistent Hermes profile; it merely invalidates/reconstructs live area state.
- Source evidence: GameLevelData.a(savedData) lines 610-778, GameScreen transition reset branch, GameData game-time scale previously verified. Source audit only; no patch/build/in-game test.


### 40. Transition ordering: downed follower removal precedes follower snapshot capture

- Transition sequence calls GameLevelData.i() before Serializer.f() and later GameLevelData.o() updates Party followers. GameLevelData.i() removes NPCs with exact ActorState.e from the live NPC list; state j is not removed by this method.
- GameLevelData.o() loops Party.followers and resets missingHP=0 and dismissTime=0 for each record before scanning live NPCs for matching spawn_id+tag. If a follower in state e was removed by i(), it will not be found; missingHP/dismissTime remain zero. lastLevel is not reset before scan, so it may retain a previous snapshot value if no live match.
- Follower restore applies missingHP only when >0; dismissTime is applied only when >0 (and then marks respawned/summoned/outsider). Thus source suggests downed followers removed during transition can reconstruct without preserved HP deficit/dismiss timer, while lastLevel may be stale. This is a source-derived behavior hypothesis, not runtime-confirmed.
- Hermes should capture lifecycle and HP/level/dismiss fields before vanilla cleanup or use a carefully timed observational hook; do not rely on Party follower snapshot after state-e removal to represent the last NPC state.
- Source evidence: GameLevelData.i(), transition handler ordering, GameLevelData.o(), follower reconstruction in m(). No patch/build/in-game test.


### 41. Random marker tag versus follower restore: unresolved duplicate scenario

- Source confirms ordinary spawn suppression checks Party by spawn_id+marker tag, and follower reconstruction in GameLevelData.m() matches existing NPC by spawn_id+tag. Empty marker tag is randomized by MonsterSpawn.y() and written to marker/NPC. Follower snapshots retain the prior tag.
- On a fresh map/reset, an originally empty marker can generate a different random tag than a follower snapshot from an earlier instance. If a marker NPC is activated before/after follower restoration with that new tag, the Party suppression/matching checks may fail to recognize the same logical NPC and duplicate instances are possible.
- Exact initial marker activation order relative to follower restore is not yet proven for fresh map/reset. Treat as a high-priority synthetic/runtime test case, not a confirmed vanilla bug. Test: recruited NPC from empty-tag marker; transition; force area saved-state reset/fresh reconstruction; verify count and tags before/after follower restore and spawn activation.
- Source evidence: MonsterSpawn.y() random-tag write, MonsterSpawn SPAWN action Party spawn_id+tag check, GameLevelData.m() existing-NPC match, Party follower snapshot tag. Source audit only; no patch/build/game test.


### 42. spawnerID provenance and marker-bound versus independent NPCs

- NPC.H0() reads spawnerID; NPC.v(int) writes it. Positive spawnerID resolves a MapObject by ID and copies its coordinates into NPC.spawnPos; zero/nonpositive spawnerID copies NPC's own coordinates to spawnPos.
- Ordinary MonsterSpawn.y() assigns marker uniqueID through NPC.v(markerID), establishing marker-bound origin. Follower reconstruction explicitly calls NPC.v(0), so restored follower has no ordinary marker link. Active companion relocation also calls v(0). Summons/event children are separate construction paths and observed default/no ordinary marker link.
- spawnerID is a private non-transient field and is included by bundled Json reflection. Saved NPC/marker IDs and their link are retained inside the same level snapshot; fresh map/reset creates new marker IDs and fresh marker-bound NPC links.
- Lifecycle/source classification: MARKER_BOUND (positive spawnerID) vs PARTY_RECONSTRUCTED / SUMMON / EVENT_CHILD / INDEPENDENT (zero/no marker link). Do not infer profile identity solely from spawnerID; it is a saved-level association and can be area-local.
- Source evidence: NPC.H0()/v(I), MonsterSpawn.y(), GameLevelData.m() follower restore, GameScreen companion relocation, JSON reflection. Source audit only; no patch/build/in-game test.


### 43. Party hiddenFollowers / hiddenCompanion is scripted suppression

- Party.k() sets hiddenFollowers=true, copies activeCompanion to hiddenCompanion when active companion exists, then clears activeCompanion. If no active companion it clears hiddenCompanion.
- Party.p() clears hiddenFollowers, restores activeCompanion from hiddenCompanion when non-empty, then clears hiddenCompanion. Party.l() returns hiddenFollowers.
- GameLevelData.m() normal follower restore is skipped when hiddenFollowers=true; active-companion restore only runs if Party.h() is true, but hidden flow clears activeCompanion. Thus Party-hidden actors are not restored into live level collection by this method during hidden state.
- Party.k()/p() are called from ScriptedAction dispatcher. Treat as scripted Party suppression/visibility lifecycle, not death, despawn, or profile deletion. Rebind/re-observe when hidden state clears and actors are reconstructed/relocated.
- Source evidence: Party.k()/p()/l(), GameLevelData.m(), ScriptedAction call sites. Source audit only; no patch/build/in-game test.


### 44. spawnPos is mutable behavioral state, not profile identity

- NPC.v(markerID>0) resolves marker and copies marker coordinates into private spawnPos. NPC.v(0) refreshes own MapObject coords and copies them into spawnPos, while clearing marker association.
- Follower reconstruction sets NPC coordinates to Player, then NPC.v(0), so spawnPos is the follower's restored position near Player, not original marker. Active companion relocation similarly moves to Player and clears marker association before reinitialization. Ordinary marker spawn sets positive markerID and retains marker origin.
- spawnPos is private, non-transient and JSON-serialized in saved-level state, but explicitly overwritten in follower/active-companion reconstruction. It is behavioral leash/reset state, not a stable profile key. Hermes may capture it as a snapshot feature but must not identify logical NPC from it.
- Source evidence: NPC.v(I), GameLevelData.m(), active-companion relocation branch, MonsterSpawn.y(). Source audit only; no patch/build/in-game test.


### 45. Initial marker spawn activation order remains unproven (map assets absent)

- Static call tracing confirms direct MonsterSpawn.y() activation paths: marker SPAWN/RESPAWN message handling, ScriptedAction NPCSpawn, and GameLevelData.q() during day/night transition when marker cycle/conditions permit and no NPC is linked to that marker ID.
- Current source archive's map parser constructs/adds MonsterSpawn markers but has no direct y() call in the inspected parsing path. MapItem.E() only updates collision/visibility grids. Map/Tiled assets and trigger scripts are not present in this source archive, so the exact initial activation path/order relative to GameLevelData.m() follower reconstruction cannot be proven here.
- Random-tag/follower duplicate scenario remains a source-supported possibility but not confirmed. Require map-trigger or runtime trace before treating it as a bug.
- Source evidence: MonsterSpawn.a(message), MonsterSpawn.y(), GameLevelData.q(), ScriptedAction NPCSpawn, map parser, MapItem.E(). No patch/build/game test.


### 46. unique_tag is a vanilla persistent-death flag, not a guaranteed UUID

- NPC death path checks NPC.unique_tag; if non-null/non-empty, calls GameData.l(unique_tag), which appends to GameData.deadNPCs. No dedup in the append method.
- GameData.g(unique_tag) checks deadNPCs.contains(). Map parser and Condition logic use this to suppress/create static NPC and spawn marker objects based on persistent death flags. deadNPCs is GameData-level, so this check is not area-scoped.
- unique_tag is an explicit map-data property copied to NPC, but current map assets are unavailable, so uniqueness/collision frequency cannot be verified. Duplicate values could couple multiple markers/NPCs to the same persistent death flag in vanilla.
- Hermes identity design: unique_tag is a strong supporting key when present and collision-checked within source map/area, but never treat it as guaranteed UUID or merge profile state with vanilla deadNPCs. Keep vanilla death flag and Hermes lifecycle/death state separate.
- Source evidence: NPC.E(), GameData.l(String)/g(String), GameScreen parser branches for static NPC/spawn marker suppression, Condition checks. Source audit only; no patch/build/in-game test.


### 47. deadNPCs scope and reset boundary

- GameData constructor initializes deadNPCs as a new ArrayList. GameData singleton reset clears the singleton; subsequent new-game setup constructs a fresh GameData/Party and therefore fresh deadNPCs. New-game flow does not explicitly clear deadNPCs on an existing instance; reset/new singleton boundary is what clears it.
- SaveGameData serializes GameData, so deadNPCs persists across ordinary save/load and area transitions. GameData.g(tag) is contains-based; GameData.l(tag) appends without dedup.
- Scope is current save/game globally, not area. Vanilla permanent-death suppression state is distinct from Hermes profile lifecycle, evolution history, death/revival and map absence. Hermes may read the vanilla flag as a source signal, but must not delete profile solely because vanilla suppresses marker creation.
- Source evidence: GameData constructor, singleton N()/O(), new-game setup, SaveGameData serialization, g()/l(). Source audit only; no patch/build/in-game test.


### 48. Follower snapshot omits marker unique_tag / provenance metadata

- NPC.z0() builds follower SpawnData from conversationTag, name, portrait, tag and fixed empty fields, then registers Party follower by spawn_id. It does not include NPC.unique_tag or marker/spawner identity.
- NPCSerializedSpawnData fields are conditions, conversation_id, name, name_ES, portrait, shop, tag and wander_range; no unique_tag or spawnerID. Follower reconstruction uses this snapshot and explicitly sets spawnerID=0, so original marker unique_tag and marker association are not restored.
- If an NPC recruited from a marker with explicit unique_tag later becomes reconstructed follower, its restored instance may lack unique_tag. Vanilla death path then cannot append that original marker tag to deadNPCs, potentially changing permanent-death suppression. Runtime behavior not tested; source-derived.
- Hermes should capture original source metadata (stable profile key, explicit marker unique_tag, source class, spawner marker descriptor) before conversion to Party follower and preserve it in its own profile across PARTY_RECONSTRUCTED transitions. Do not rely on vanilla Follower snapshot for complete identity/origin.
- Source evidence: NPC.z0(), NPCSerializedSpawnData field declarations/constructors, GameLevelData.m(), NPC.E(). Source audit only; no patch/build/in-game test.


### 49. Follower snapshot is intentionally partial; reconstruction field audit

- GameLevelData.m() rebuilds Spawn from Rules.Spawn and applies follower snapshot conversation_id, wander_range, name (if non-empty), portrait, and tag. It places NPC at Player coordinates, sets spawnerID=0, player faction, registers/initializes, calls NPC.z0(), then applies missingHP if >0, dismissTime/respawned/summoned/outsider if >0, and lastLevel if >0.
- NPC.z0() follower snapshot construction uses conversationTag, getName(), portraitIndex, tag; fixed empty values are supplied for other serialized SpawnData fields. NPCSerializedSpawnData has conditions/name_ES/shop fields, but this follower creation path does not preserve marker conditions/shop/faction override, unique_tag or spawnerID. Reconstruction restores player faction and base Rules.Spawn definition, not full marker-derived state.
- Existing NPC reconciliation by spawn_id+tag removes follower record before constructing a duplicate, but matching does not compare unique_tag, marker descriptor, faction or level.
- Hermes needs an independent origin/profile snapshot to preserve marker provenance, unique_tag, marker descriptor, and relevant override context across Party conversion/reconstruction. Source audit only; no patch/build/in-game test.


### 50. Party follower snapshot dedup is not an update/merge

- Party.a(spawn_id, spawnData) scans followers and matches spawn_id + serialized tag + serialized name. If an exact match exists it returns without refreshing the existing follower record. Otherwise it creates a new Follower snapshot.
- GameLevelData.o() refreshes only missingHP, dismissTime and lastLevel for matching live NPCs. Other snapshot fields (name, conversation, portrait, tag, wander etc.) are not refreshed by this transition capture method.
- Because name participates in follower dedup key, a changed name can fail exact dedup and potentially create another follower record instead of updating the prior record. Source behavior; no runtime test.
- Hermes should maintain its own identity/profile merge policy and treat Party snapshots as partial, versioned reconstruction records, not authoritative profile database. Source audit only; no patch/build/in-game test.


### 51. Party follower removal, stop-following and temporary dismiss are separate paths

- NPC.O0() restores ai_type and faction from Rules.Spawn, resets AI/tick timing, then calls Party.a(spawn_id, tag, name). Party overload clears activeCompanion if spawn_id matches or removes follower records matching spawn_id+tag+name. This is stop-following/disband bookkeeping.
- NPC.F0() displays DISMISSED, calls Party.b() (no args), marks destroy=true and schedules delayed cleanup. Party.b() removes only follower records whose tag contains substring "summon"; it also resolves matching live NPC by tag and calls F0(). It is summon-specific cleanup, not generic follower removal.
- Party.a(tag) removes follower records by tag alone. Observed call sites include map-level special follower handling and version patching; no spawn_id/name scope in this removal method.
- Hermes lifecycle taxonomy: PARTY_DISBANDED/STOP_FOLLOWING, TEMP_SUMMON_DISMISSED, SCRIPTED_TAG_REMOVAL, DESTROY_CLEANUP distinct from combat death. Preserve profile and origin unless explicit policy says otherwise.
- Source evidence: NPC.O0(), NPC.F0(), Party.a(spawn_id,tag,name), Party.a(tag), Party.b(), GameLevelData.m(), Patching. Source audit only; no patch/build/in-game test.


### 52. DisbandAll clears membership/live actors but retains companions roster

- Party.a() (ScriptedAction DisbandAll) marks current active companion destroy if Party.h() is true, clears activeCompanion, scans current GameLevelData.npcs and marks each NPC with P() true destroy, then clears Party.followers. It does not clear Party.companions ArrayList.
- Thus current membership/live actors and follower reconstruction records are removed, but registered companion roster remains. Roster objects can persist in GameData even when not active/currently following. This is a separate state layer, not profile deletion.
- Hermes data model should separate known profile, companion roster membership, active-companion designation, Party follower snapshot, and live actor instance. DisbandAll should be observed as membership/destroy transition, not permanent death.
- Source evidence: Party.a() no-arg, Party.a(NPC), ScriptedAction DisbandAll. Source audit only; no patch/build/in-game test.


### 53. Companion roster stores full NPC objects and deduplicates spawn_id only

- Party.a(NPC) sets activeCompanion=NPC.spawn_id. It scans companions roster and compares spawn_id only. If a roster entry matches, it does not replace that existing NPC object with the incoming instance; it calls Party.n() (existing companion upkeep) and UI update, then returns. Otherwise it adds the incoming full NPC object to roster.
- GameData/Party serializes roster NPC objects. During level restoration, saved level NPC duplicates matching active companion spawn_id are filtered, and Party.c() roster object is relocated/re-IDed/reinitialized for current area.
- This is a vanilla roster constraint: different logical NPC instances sharing spawn_id cannot be independently represented in companion roster, and a new incoming instance with same ID does not refresh/replace roster object. Hermes profiles should not inherit this spawn_id-only identity restriction.
- Source evidence: Party.a(NPC), Party.c(), GameLevelData.a(savedData) active companion filter and GameLevelData.m() relocation. Source audit only; no patch/build/in-game test.


### 54. Exhaustive direct NPC construction inventory in current archive

- Python scan of current Smali archive confirms four direct NPC constructor call sites: MonsterSpawn.y() primary actor; MonsterSpawn.y() secondary event child; GameLevelData.m() follower reconstruction; SkillActions.a(Character,String,int,int) summon.
- Map parser's StaticNPC construction is a separate StaticNPC class, not an NPC constructor. Saved-level NPC restoration is JSON deserialization, not direct constructor. Active companion relocation reuses Party roster NPC object, not constructor.
- Lifecycle source classes: MARKER_BOUND, EVENT_CHILD, PARTY_RECONSTRUCTED, SUMMON, JSON_RESTORED, ACTIVE_COMPANION_RELOCATED. Do not install a global NPC constructor hook; use narrow verified source hooks and origin-specific adapters.
- Source evidence: Python archive-wide constructor search; current archive EK ENB 3.0_src.zip. Source audit only; no patch/build/in-game test.


### 55. Inactive companion roster object may carry stale area-local runtime ID

- Party.companions roster stores NPC objects. Current active companion is designated by activeCompanion string and can be present in current level. Nonactive roster entries are not live level actors and may retain old area-local uniqueID.
- During GameLevelData.m() active companion relocation, current Party.c() roster object is moved to Player, spawnerID reset, and GameObject.o() assigns a fresh current-level ID before reinitialization/registration. This rebind is the runtime activation boundary.
- Hermes must separate persistent companion profile/roster object from live actor binding. Never include inactive roster objects in current-level actor ID index; update binding only at active relocation/reconstruction.
- Source evidence: Party.companions, Party.activeCompanion/c(), GameLevelData.m() active companion branch, GameObject.o(). Source audit only; no patch/build/in-game test.


### 56. Lifecycle identity architecture synthesis and test matrix

#### Profile/runtime/Party separation

Hermes identity must use three independent layers: (1) Persistent Profile (logical identity, evolution, memory, source/origin metadata, death/recovery history); (2) Party/world membership (companion roster, active companion, follower snapshot, hidden state, temporary summon); (3) Runtime Actor Binding (area/map + runtime uniqueID + lifecycle generation). Runtime ID and Party key are not profile identity.

#### Origin classes

MARKER_BOUND primary; EVENT_CHILD; SUMMON; PARTY_RECONSTRUCTED; ACTIVE_COMPANION_RELOCATED; JSON_RESTORED; STATIC_NPC separate hierarchy. Source classes determine provenance and persistence/rebind policy.

#### Lifecycle event taxonomy

SPAWNED, OBSERVED, DEATH, RECOVERED, MARKER_CONDITION_REMOVED, AREA_RESET, LEVEL_STATE_EXPIRED, PARTY_HIDDEN, PARTY_RESTORED, STOP_FOLLOWING, SUMMON_DISMISSED, PARTY_DISBANDED, RUNTIME_ID_REALLOCATED. Do not collapse removals, suppression, reset, dismiss, disband and death into one event.

#### Required verification matrix (design/test plan; not yet in-game-tested)

1. Same-area save/load: rebind profile; runtime IDs only retain if exact saved snapshot and actor generation are valid.
2. Area transition: current actor binding updates, profile persists.
3. Saved level expired/reset: recreate runtime actors without deleting persistent profile/evolution.
4. Vanilla unique_tag death flag: read separately from Hermes death/profile state.
5. Follower conversion/reconstruction: retain origin/profile identity despite vanilla snapshot loss.
6. Downed follower transition: capture before GameLevelData.i() cleanup.
7. Active companion relocation: fresh runtime binding.
8. Party hidden/unhidden: suppression then rebind.
9. DisbandAll: membership cleared, roster/profile not deleted.
10. Summon expiry/dismiss: temporary source lifecycle, no marker-profile merge.
11. Event-child: separate source, no marker identity assumptions.
12. Duplicate runtime ID repair: rebind after ID allocation.
13. Same spawn_id roster collision: profiles remain distinct in Hermes.
14. Empty-tag marker reset: investigate duplicate/reconciliation risk.
15. unique_tag loss after follower restore: Hermes metadata survives.

Synthetic SimCore tests can cover identity/rebind policy and state-machine invariants. Random tag, marker activation ordering, follower cleanup and save/load reconciliation require separate in-game validation. Source audit only; no patch/build/runtime test.


### 57. StaticNPC lifecycle is conditional map-object presence, not mobile-NPC lifecycle

- StaticNPC is `MapSprite` (not `MapActor`/NPC), with no AI, combat state, actor-state death/recovery, or frame update (`a(F)` is empty). It renders from region/sprite/facing and holds name, portrait, gender, shop, conversationTag, script tag, and `spawnConditions`.
- Map parser constructs StaticNPC only when its ConditionsSet evaluates true and the parser's separate persistent-death-tag gate (GameData.deadNPCs contains check) does not suppress it. The persistent-death tag is checked before construction; it is not stored on StaticNPC instance. The constructor's tag field is the script-matching tag, not the permanent-death tag.
- `GameLevelData.a()` checks saved StaticNPC spawnConditions and marks `destroy=true` when false. The method is called from the area-restoration branch after loading saved GameLevelData. It is not a per-frame conditions reevaluation; direct source search finds one caller in GameScreen initialization. Fresh map parse evaluates conditions at construction.
- Scripted NPCDespawn path first invokes StaticNPC.y(), which is an override no-op, then explicitly marks matching tagged StaticNPCs destroy=true. `GameLevelData.y()` composite-list rebuild clears destroy and removes marked StaticNPCs from staticNPCs. Thus script removal is explicit cleanup, not death.
- `GameLevelData.k()` bulk-clears staticNPCs during level-data reset/unload. JSON reflection includes the list in saved level data. StaticNPC runtime uniqueID is allocated by GameObject constructor from current GameLevel ID allocator; area-local only and not persistent profile identity.
- Hermes should not apply mobile NPC tactics/evolution/HP/death recovery to StaticNPC. If tracking static residents, use separate profile/lifecycle class (conditional presence, permanent-death suppression gate, script removal, area reset) and a separate identity descriptor from mobile Spawn profiles.
- Source evidence: StaticNPC.smali, GameObject/MapObject/MapSprite constructors and lifecycle, map parser StaticNPC branch, GameLevelData.a()/y()/k(), ScriptedAction NPCDespawn. Source audit only; no patch/build/game test.


### 58. StaticNPC visibility and interaction are renderer/activable-list state, not AI updates

- Map rendering spatial grid places MapSprite objects and resets/sets `visibleToPlayer`; StaticNPC is included in the activable UI list only when visibleToPlayer=true. Renderer calls StaticNPC.a(Batch) to draw its static region sprite; no actor tick or AI update is involved.
- StaticNPC.z() returns 18. The interaction/activable scan compares runtime uniqueID against the current selected/excluded ID and applies axis-wise absolute coordinate checks using `z()+2` (20 units) for X and Y. This is a square threshold, not a documented Euclidean radius. StaticNPCs remain display/interaction objects; visibility and nearby activation do not imply NPC AI or combat participation.
- Dialogue UI resolves matching StaticNPC by script tag, uses its runtime object ID, name, portrait, and cached Coords to build the interaction panel. Runtime ID is a UI target handle only; it is area-local and may be reallocated after reconstruction.
- Hermes should not treat renderer visibility or activation-list inclusion as observation of tactical combat behavior. If desired, StaticNPC resident-memory module can observe interaction/dialogue events separately from mobile NPC AI.
- Source evidence: e/a/c/a spatial grid/visibility assignment and drawing, e/a/a/a activable list, e/a/c/b interaction scan, e/a/d/p dialogue panel setup, StaticNPC.z(). Source audit only; no patch/build/game test.


### 59. StaticNPC identity metadata is split between parser gate and constructed object

- Map object parser reads `unique_tag` for StaticNPC objects and checks GameData.deadNPCs suppression before construction. That value is not passed into StaticNPC constructor and is not stored on the constructed object. Constructor stores map coordinates, region/sprite descriptor, facing, conversationTag, portrait/gender/name, shop, script tag, and ConditionsSet.
- Therefore an instance-level observation hook cannot recover its persistent-death unique_tag from StaticNPC object fields. If Hermes wants resident profiles keyed by this stronger map-data hint, metadata must be captured at parser boundary (before/around constructor) or reconstructed from map object descriptor; do not invent a getter.
- Identity candidate policy for StaticNPC profiles: area/map identity + explicit parser unique_tag when available (collision-check and keep distinct from vanilla deadNPCs), otherwise map coords + region/sprite/facing + conversationTag + script tag + name + portrait/gender. Shop/conditions are mutable contextual fields, not sole identity. Runtime GameObject.uniqueID is area-local binding only.
- Map assets are absent, so actual tag uniqueness/collision rates cannot be measured. Source audit only; no patch/build/game test.


### 60. StaticNPC condition lifecycle is creation/restoration-time only

- Parser constructs StaticNPC only if ConditionsSet evaluates true at parse time. Saved-area restoration calls GameLevelData.a(), which reevaluates each restored StaticNPC.spawnConditions and destroy-marks false results. That method has a single observed call from GameScreen saved-area initialization.
- StaticNPC.a(F) is empty and no other source references evaluate its spawnConditions. Thus source indicates no continuous per-frame condition reevaluation. Condition changes during active area are not automatically reflected unless a script removes/recreates the object or area is reconstructed/restored through these gates.
- destroy-marked StaticNPCs are removed by GameLevelData composite-list cleanup (same cleanup machinery as other map sprites); this is deferred collection cleanup, not an immediate profile/death event.
- Hermes resident-profile lifecycle should distinguish CONDITION_FALSE_AT_PARSE, CONDITION_FALSE_ON_SAVED_RESTORE, SCRIPT_REMOVED and AREA_RESET. Do not continuously re-evaluate conditions from Hermes and mutate vanilla StaticNPC presence.
- Source evidence: map parser ConditionsSet construction/evaluation, GameLevelData.a(), GameScreen restore caller, StaticNPC.a(F), GameLevelData composite-list cleanup. Source audit only; no patch/build/game test.


### 61. Possible saved StaticNPC stale-presence gap after global unique_tag changes (unconfirmed map-data case)

- Fresh map parser checks StaticNPC unique_tag against GameData.deadNPCs before constructing the object. However, the saved-area restoration reconciliation method GameLevelData.a(savedData) checks only StaticNPC ConditionsSet and does not carry/recheck the parser unique_tag because StaticNPC instance does not store it.
- Source-derived possibility: if a StaticNPC with a parser unique_tag is already present in saved level data and that tag is added to GameData.deadNPCs after the area snapshot, restoring the saved area may retain the StaticNPC when its ConditionsSet still passes, bypassing the fresh-parser permanent-death gate. Map assets/data and triggering sequence unavailable, so this is not a confirmed vanilla bug.
- Test case required: area with StaticNPC unique_tag; save area snapshot while resident present; cause tag to enter deadNPCs while away/through event; restore saved area; compare fresh map parse vs saved-area restore. Track whether conditions independently suppress it.
- Hermes must not fix or alter vanilla gate behavior without confirming affected data; its own resident profile should record suppression source separately.


### 62. StaticNPC script removal is tag-scoped and can affect multiple residents

- ScriptedAction NPCDespawn trims the requested tag and compares against trimmed MapObject.tag for matching StaticNPCs. Matching is exact and case-sensitive. The branch invokes StaticNPC.y() (no-op override) and then explicitly sets destroy=true for matching static residents; collection removal is deferred to composite-list cleanup.
- No unique_tag, runtime ID, name or coordinates are used in this removal match. A repeated script tag can remove multiple StaticNPCs in the current map. This is scripted tag-group removal, not individual identity/death.
- Hermes source event should record SCRIPT_TAG_REMOVAL with map/area and matched profile bindings, not permanently mark every matching profile dead. If map-data tags are not unique, preserve group semantics but do not merge profiles.
- Source evidence: ScriptedAction NPCDespawn branch, StaticNPC.y() override, GameLevelData destroy cleanup. Source audit only; no patch/build/game test.


### 63. StaticNPC runtime ID and saved snapshot behavior

- StaticNPC inherits GameObject through MapObject; constructor allocates uniqueID through GameLevel.d(). That ID is used by activable/dialogue UI to address the resident. It is map/level allocator scoped, not a persistent identity key.
- Bundled Json reflection serializes non-static/non-synthetic/non-transient fields through the class hierarchy, so StaticNPC uniqueID and instance fields are included in saved GameLevelData. Saved-area snapshot can preserve the old StaticNPC runtime ID, while fresh map parse allocates IDs in construction order. Reconciliation/load path is responsible for installing snapshot data; do not assume fresh-parse ID equivalence.
- StaticNPC identity profile should be independent of runtime ID and serialized instance. Prefer parser-captured unique_tag if available (collision-checked); otherwise descriptor fallback. Runtime binding is `(area/map ID, uniqueID, lifecycle generation)` and should be refreshed after fresh map construction/ID repair.
- Source evidence: GameObject constructor/m(), GameLevel allocator d(), StaticNPC inheritance, bundled Json reflection, GameLevelData serialization/load. Source audit only; no patch/build/game test.


### 64. StaticNPC permanent-death gate can only be changed by mobile NPC death in observed source

- Archive-wide Python call-site scan of GameData.l(String) found a single caller: NPC death/reward method NPC.E(). ScriptedAction/map-object paths inspected do not append to deadNPCs directly.
- StaticNPC parser's unique_tag suppression gate is therefore driven by a tag previously recorded by a mobile NPC death (or other external/save data source, not found in current source), not by StaticNPC's own lifecycle. StaticNPC has no death method/event.
- Combined with pass 61, this sharpens the unconfirmed saved-area hypothesis: a mobile NPC death may append a global tag while a saved area snapshot still contains a StaticNPC whose parser unique_tag matches; saved restore only rechecks ConditionsSet. Whether actual map data uses such cross-object tag coupling is unknown because assets are absent.
- Required test remains data-specific: verify an affected map object/tag, save area snapshot, trigger mobile NPC death that records matching tag, then restore saved area. Do not generalize or patch without map-data/runtime confirmation.


### 65. StaticNPC destroy cleanup occurs in the composite MapSprite-list rebuild

- GameLevelData.y() (composite MapSprite list builder) first iterates staticNPCs and removes entries whose GameObject.destroy flag is true, then appends remaining StaticNPCs to the composite list. It does not clear the destroy flag before removal.
- The active GameLevel frame rebuilds its MapSprite list from GameLevelData.y(), so script/condition destroy-marked StaticNPCs are excluded and removed at the next composite-list rebuild, not by StaticNPC.a(F) (empty) and not by StaticNPC.y() (no-op override).
- `GameLevelData.a()` condition pruning marks destroy but does not directly remove staticNPCs; the subsequent composite rebuild performs removal. The saved-level restoration sequence calls a(), m(), p(); p() only processes mapItems, so static resident cleanup waits for the list rebuild.
- If a save/transition occurs before that rebuild, destroy=true may still be present in serialized staticNPC list; restored composite rebuild will remove it. Source-derived ordering; no runtime test.
- Source evidence: GameLevelData.y() staticNPC cleanup/append, GameLevel frame list rebuild, GameLevelData.a()/p(), StaticNPC.a(F)/y(). Source audit only; no patch/build/game test.


### 66. NPCTryToDespawn removes matching StaticNPCs unconditionally (source-confirmed behavior)

- Verified ordinal mapping from prior pass 30: NPCTryToDespawn dispatches to `pswitch_2b`. It first scans tagged MapActors and invokes MapSprite.y() (distance-aware for normal MapSprite/MapActor). Then scans matching StaticNPCs and invokes StaticNPC.y(), but StaticNPC overrides y() as no-op. A second StaticNPC scan explicitly sets destroy=true for every exact trimmed tag match.
- Consequently, the distance-based "try" behavior applies to MapActors but matching StaticNPC residents are destroy-marked unconditionally, regardless of distance. This is source-confirmed, though runtime effect is straightforward and still not in-game tested. Duplicate tags are group affected.
- Hermes classification: SCRIPT_TAG_REMOVAL / VANILLA_STATICNPC_DESPAWN_ACTION, not death. Do not infer resident permanent death/profile deletion. If documenting vanilla behavior, note possible inconsistency in NPCTryToDespawn semantics for StaticNPC.
- Source evidence: ScriptedAction pswitch_2b, StaticNPC.y() no-op override, MapSprite.y() distance logic, exact ordinal mapping pass 30. Source audit only; no patch/build/game test.


### 67. Current SimCore save/load workflow actually wires memory persistence; legacy hook facade is stale

- Current production path is SaveWorkflowRules → SaveLoad117. Save order: prepare/record save roots; bounded HERMES area/faction/evolution memory snapshot; adaptation state; simulation metadata; personal NPC memory; encode/write save generation. `MemorySystemHooks.onSaveGame()` remains a facade stub/comment saying transient only, but it is not the production persistence implementation used by the current SaveWorkflowRules path.
- SaveLoad117 memory snapshot writes version 4 core payload (CRC, length, packed words) under GL_ai_mem_*; bounded to MAX_BYTES=65536 and trims optional areas/factions/progress while keeping current area first. Load supports memory versions 3 (JSON) and 4 (core), validates length/CRC/version/IDs, and on malformed optional memory clears HERMES memory/evolution without failing main save.
- Load order: validate pending save; install/reset session and HERMES runtime tables; install simulation metadata; activate saved area/map; install level; respawn map if migrated/invalid; restore actors; restore items; load tiles/presentation; restore HERMES area/faction/evolution memory and refresh dynamic modifiers on current level NPCs; load adaptation; clean variables/heal/effects; fix duplicate NPC IDs; then restore personal memory (or clear on migration/invalid records).
- Personal memory section stores current-map NPC records keyed by runtime uniqueID + spawn_id, bounded by record count/packed section size. `fixDuplicateIds()` runs before personal-memory restore and keeps the first NPC in level-list order, reassigning only duplicate later IDs; save-side duplicate ID filter keeps first sorted/stable source entry. Decode checks map/schema and identity. This ordering is designed to allow ID repair before binding personal memories; source logic, no runtime test.
- The older facade classes MemoryPersistence and PersonalMemoryPersistence contain parallel methods, but current production workflow uses the core SaveLoad117 implementation; avoid auditing comments/stubs as if they were live call sites.
- Source evidence: SimCore117 SaveLoad117, SaveWorkflowRules, LoadWorkflowRules, PersonalMemorySaveRules, GameLevelDataCore91.fixDuplicateIds, MemorySystemHooks. Source audit only; no patch/build/game test.


### 68. Personal EnemyMemory intelligence level is initialized to 2 for all NPCs in current production path

- Archive-wide call-site scan found NPC constructor initializes `enemyMemory = new EnemyMemory(2)`. CoreSave83 JSON/core restore defaults also create `EnemyMemory(2)` when memory node is null.
- Spawn-based `EnemyIntelligence.getIntelligenceLevel` / `Hermes116.intelligence(spawn_id)` rules exist and are used by tactical decisions, but the legacy `NPCMemoryIntegration.attachMemoryToNPC()` and `HermesEvents.observe()` null-only initialization are not called by production source call sites. `Hermes116.observe()` only creates memory if memoryOf(npc)==null; normal NPC constructor makes it non-null already.
- Consequence: normal production NPC personal memory starts with intelligence 2, regardless of spawn classification. Observation TTL and PersonalMemory retention behavior use that memory level; high-intelligence and low-intelligence NPCs therefore do not receive their intended differentiated memory level unless another explicit mutation/restore path changes it (no such setter path found in current scan).
- Distinguish tactical intelligence: Hermes116.intelligence(spawn_id) still computes spawn-specific intelligence for encounter/tactics checks; this does not update EnemyMemory's stored intelligence.
- Synthetic arena tests may not detect this unless they assert memory intelligence levels per spawn family. Required test: construct NPCs from representative beast/undead/rogue/shaman/leader/boss spawn IDs; inspect EnemyMemory intelligence and TTL/retention; verify expected level or document intentional uniform level 2. Source audit only; no patch/build/game test.


### 69. HERMES real-death event is wired only through NPC final-death branch

- NpcDeathRules50.die() calls Hermes116.memoryDeath() only inside the real death branch: `!companionSpawn && !regenTriggered && !immortal`. That branch marks AI dead, unlinks dead follower when applicable, clears conversation, then calls memoryDeath before vanilla rewards/baseDie.
- The alternate branch sets DISABLED, calls AI death handling and schedules RECOVER; it does not call Hermes memoryDeath. Thus companionSpawn/recovery, regeneration and immortal outcomes are not recorded as HERMES permanent death events.
- Hermes116.memoryDeath() checks system enabled, then calls HermesEncounter.casualty(npc), group/area recordDeath(npc,time), and HermesCore87.recordDeath(npc). This is the production integration, not the uncalled facade MemorySystemHooks.recordDeath.
- `recordDeath` group casualty uses group death-ID set to deduplicate group casualty; the overall memoryDeath call has no explicit top-level event latch in this method. Caller lifecycle/transition should be checked for duplicate death invocations before changing behavior.
- Source evidence: NpcDeathRules50.die(), Hermes116.memoryDeath()/recordDeath(), Evolution117/HermesCore87, NPC death lifecycle. Source audit only; no patch/build/game test.


### 70. Hermes evolution is integrated only at the verified ordinary marker-spawn boundary

- MonsterSpawnCore89 completes quest/event/rare-uncommon/direct-champion selection before computing `ordinary`. Direct champion replacement uses restoreId and therefore ordinary=false.
- `allowsHermes()` gate requires: no conversation ID; marker tag empty or recognized auto-tag; no unique_tag; no questLocation; no eventLocation; alwaysReward=false; natural faction (no override, or exact faction array matches spawn definition). This prevents Hermes evolution/modifiers from replacing scripted/quest/event/unique/rewarded/explicitly tagged/faction-overridden actors.
- `Hermes116.prepareSpawn(baseSpawnId, ordinary)` is called before NPC constructor and returns a copied spawn, possibly evolution replacement, only when ordinary=true and core evolution is active/eligible. Marker `s.spawn_id` remains the marker's selected base/variant ID unless direct champion restore logic applies; evolved replacement is applied to the constructed NPC definition, not marker identity.
- Dynamic modifiers `Hermes116.applyModifiers(npc)` are applied after initial spawn-level override and before later spawn flags/faction/unique/event-secondary assembly. Secondary event children use `New109.creature(spawnId)` and do not pass through prepareSpawn/applyModifiers. Party companion restore path is separate and re-IDs/repositions roster NPC.
- Source-derived integration boundary: ordinary primary marker actor only. Evolution selection is pre-construction; modifiers post-construction. Keep this order when adapting to smali hooks. No patch/build/game test.


### 71. Load-time refresh can bypass ordinary-spawn provenance for event children and independent summons

- SaveLoad117.loadMemory() calls Hermes116.refreshModifiers() for every current-level NPC after restoring area/faction/evolution memory. `refreshModifiers` clears session `applied` membership then runs `applyModifiers`.
- HermesCore87.applyModifiers only checks active, one-time applied node, catalog eligibility, `npc.companion()`, and `npc.fixed()`. Npc.fixed checks non-auto tag, unique_tag, eventSpawnLocation, alwaysReward, and only consults marker eligibility if a positive spawner object resolves. With spawnerID=0, no marker gate is available and fixed() returns false after the earlier checks.
- Secondary event children in MonsterSpawnCore89.secondarySpawn are created via New109.creature, placed/added, faction-inherited and AI-initialized, but do not receive primary spawnerID, tag, eventSpawnLocation, or unique_tag in this path. Thus if catalog-eligible, they may pass load-time refresh and receive memory-intelligence modifier despite being excluded from ordinary primary spawn evolution/modifier path.
- Independent temporary summons created by SkillSummonRules50 can use a random short hex tag (autoTag=true), spawnerID defaults to 0, and non-companion summons are not CompanionAI; `summoned` flag is not checked by fixed(). They may also pass refresh if their spawn ID is catalog-eligible. Companion-bound summons are skipped by companion() but independent summons are not.
- Scope of consequence: `applyModifiers` currently changes EnemyMemory intelligence (alert/variant boost), not combat stats; pre-construction evolution replacement and alert armor bonus are not reapplied by this refresh. So this is a memory-intelligence/provenance leak, not proof of combat-stat boosting.
- Required synthetic regression: ordinary marker primary, scripted/event child, independent summon, companion summon, Party-reconstructed follower, spawnerID=0 auto-tag NPC; invoke load refresh and assert only intended provenance classes receive memory-intelligence changes. Source audit only; no patch/build/game test.


### 72. Hermes session tracking sets changed from weak to strong actor-node retention

- Current core State54_HermesSession87 uses `HashSet<WorldNode54>` for `deaths` and `applied`, retained under `simulation.hermes87` for the whole current WorldState session. `resetSession()` clears only on session reset/load/new game or DynamicSpawnSystem clear; no area-unload pruning was found in the call-site scan.
- `applied` receives every eligible NPC node when `HermesCore87.applyModifiers` runs. `deaths` receives nodes at `recordDeath` before the hostile-to-hero check (subject to active/evolution/companion checks). These strong references can retain NPC nodes and their component graph after area actors leave level lists, potentially accumulating across long multi-area sessions.
- Legacy DynamicSpawnSystem facade uses weak-backed sets (`StateWeakMapView54`) for deaths/applied, unlike the core session HashSets. This is a source-observed ownership/retention change. Whether WorldNode54 graph memory is large enough to cause measurable pressure needs heap/runtime testing.
- Required test: repeated transitions/spawns/deaths across many areas; inspect session set size and heap retention after actor nodes are removed and GC. Possible future fix: weak identity-backed tracking or area/session pruning while preserving one-time semantics. Source audit only; no patch/build/game test.


### 73. Personal NPC memory is also preserved in per-area core cache, not only main-save GameVariables

- Correction/clarification to pass 67 scope: `PersonalMemorySaveRules` packs the current map's NPC memories into `GL_simcore35_personal_` during full game save and restores after duplicate-ID repair, but per-area cache has a separate direct path.
- Serializer.saveCurrentLevel() calls GameLevelData.resetNpcAi() (resets AI for non-companions only), then `CoreSave83.encodeLevel(GameLevelData)` and atomically writes `<map>.sav`. CoreSave83 encodes the level root with CoreSave80 policy and traverses its core node/component graph; State54_GameEntities_Final_NPC.enemyMemory is a non-transient WorldNode field, so its memory node/observations are included in the level-cache core payload. resetNpcAi does not clear enemyMemory.
- Thus personal memory for NPCs in an area can persist through that area's level cache across transitions. Main-save current-map personal-memory section is an additional snapshot/restore path, not the only persistence route. Core cache decode applies runtime defaults only when memory node is absent/null, so retained memory is not replaced by level-2 defaults.
- Legacy/fallback data lacking the core memory component may receive default level-2 memory. Current core cache uses CoreSave83 encode/decode; actual cache tests/source are available, but no live-game transition test has been performed here.
- Source evidence: Serializer.saveCurrentLevel(), GameLevelData.resetNpcAi(), GameLevelDataCore91.resetNpcAi(), CoreSave83.encodeLevel/decodeLevel/applyRuntimeDefaults, State54_GameEntities_Final_NPC.enemyMemory. Source audit only; no patch/build/game test.


### 74. Per-area core-cache restore does not refresh HERMES memory modifiers

- Serializer.loadLevelData() reads a CoreSave83 level payload, CoreSave83.decodeLevel(), installs the level data, then GameLevelData.fixDuplicateIds(). No Hermes refresh call occurs in this method/path.
- The only current production call to Hermes116.refreshModifiers across the source archive is SaveLoad117.loadMemory() on full save-game load. That path refreshes NPCs in the currently restored level after area/faction/evolution memory load. Per-area transition/cache restoration bypasses it.
- `applyModifiers` currently adjusts EnemyMemory intelligence from spawn intelligence + area alert + unlocked variant boost, not combat stats. Because per-area core cache preserves the NPC's EnemyMemory node, returning to an area retains the previous memory level, while newly spawned actors receive current spawn-time modifier. If area alert/evolution state changed while away, existing cached actors can remain stale until full game load or another refresh.
- Required test: save area cache with existing NPC memory level; change area alert/evolution progress while elsewhere; return via cached level; compare old actor memory level to new ordinary spawn and full-load refreshed actor. Determine whether stale-on-return is intentional one-time spawn semantics or missing refresh. Source audit only; no patch/build/game test.


### 75. Squad groupKey is not area-scoped and collapses all spawnerID=0 NPCs by faction

- Hermes116.groupKey(npc) returns `f<primaryFaction>_s<spawnerID>`; it does not include current map/area, spawn_ID, tag or origin class. The current-level actor/spawner IDs are area-local (previous source passes).
- For spawnerID=0 (secondary event children, independent summons, Party-reconstructed followers and other unbound actors), every NPC with the same primary faction maps to the same `fX_s0` squad key. This can merge unrelated actors even within one area.
- For positive spawner IDs, same faction + same area-local marker ID in different maps can reuse the same key across transitions. Hermes116.squads() is session-static and no level-unload call clears squads; only load/new-game reset clears the table. AreaMemory is map-keyed, but SquadKnowledge is not.
- Squad member/death sets store runtime uniqueIDs, also area-local. A cross-map key collision with reused actor IDs can make `registerMember`/`recordCasualty` treat distinct actors as the same member/death. This can corrupt casualty counts, leader/shaman observations, group threat, and PATROL_WIPED evolution triggers. `squadAt` propagation throttle also uses groupKey and can suppress unrelated group updates.
- Required synthetic regression: same faction, spawnerID0 actors from two origins; same faction positive marker IDs reused across maps; actor IDs reused across areas. Expected separate groups or documented intentional area-wide faction groups. Source audit only; no patch/build/game test.


### 76. Squad member/death ID sets can become stale across same-area reset/reconstruction

- `SquadKnowledge.memberIds` and `deathIds` are sets of integer runtime uniqueIDs. `registerMember` only increments membership when `memberIds.add(id)` succeeds; `recordCasualty` returns false when `deathIds.add(id)` fails and the caller exits group death processing.
- Runtime IDs are allocated from GameLevelData.lastID and reset to 1 on fresh area initialization/reset. SquadKnowledge is held in session-static Hermes116.squads and is not cleared by area reset/unload; only session load/new-game reset clears it.
- If a fresh reconstruction in the same area reuses the same groupKey (same faction + marker/spawner ID) and actor uniqueIDs are reused, prior member/death IDs can suppress registration/casualty events for the new actor lifecycle. Marker construction order may alter spawner IDs, so this is conditional; same-area actor ID reuse is verified and the group table reset boundary is not area-scoped.
- This is a separate lifecycle-generation issue even after adding map/area to groupKey. Required synthetic/runtime test: populate group member/death IDs, reset/reconstruct same map with IDs starting again, verify fresh actor membership/casualty. Potential fix: generation-qualified actor keys, area-reset clearing, or rebase group sets on lifecycle reset while retaining intended area knowledge.
- Source evidence: Hermes116.squad/registerMember/recordCasualty, State54_AI_memory_SquadKnowledge sets, GameLevelData ID reset/area reset, HermesSession87 reset boundary. Source audit only; no patch/build/game test.


### 77. Full-save personal-memory restore runs after modifier refresh and can replace refreshed intelligence

- LoadWorkflowRules order is: SaveLoad117.loadMemory (restores area/faction/evolution and refreshes current NPC modifiers) → adaptation → clean variables/heal/effects → fixDuplicateIds → SaveLoad117.restorePersonal.
- `restorePersonal()` decodes current-map records, matches NPC by runtime ID+spawn, decodes full EnemyMemory state (including stored intelligence level), and replaces `NPC.enemyMemory` node for matched actors. Therefore the earlier `refreshModifiers()` result is overwritten for every matched personal-memory record; unmatched/omitted records retain refreshed/default memory.
- Save-side PersonalMemorySaveRules normally records all current NPCs because NPC constructor gives each a memory, but limits are 4096 records and PackedState budget; some records can be omitted. Saved memory level is part of payload. The restore ordering makes saved personal memory authoritative over load-time recalculation for matched NPCs.
- This is source-confirmed order, not automatically a bug: if area/evolution/tuning snapshot is unchanged, saved memory level should match refresh. If current tuning/catalog differs or recalculation is intended to be authoritative, the order means it will not be. Required test: change memory tuning/variant boost between save and load, compare matched vs omitted NPCs; decide whether saved level or recalculated level should win.
- Source evidence: LoadWorkflowRules.load, SaveLoad117.loadMemory/restorePersonal, PersonalMemorySaveRules save/decode/restore, EnemyMemory state encoding. Source audit only; no patch/build/game test.


### 78. Observation enum coverage: production-wired versus declared-but-unwired event types

- Production core observation paths are wired for hero: HERO_SPOTTED/HERO_WOUNDED (propagation/witness), HERO_ATTACKING/HERO_USING_FIRE/HERO_USING_POISON/HERO_USING_MELEE/HERO_USING_RANGED (damage), HERO_DEFENDING (damage resolution and cast), HERO_CASTING (committed cast), HERO_HEALING (healing), HERO_USING_SUMMON (summon), HERO_RETREATING (player-pattern inference). Combat memory also records ALLY_KILLED/LEADER_KILLED/SHAMAN_KILLED through real death/group logic.
- CORPSES_FOUND is wired in SquadCommander corpse discovery: only same-primary-faction dead/disabled NPC, not destroy-marked, undiscovered runtime ID, within Manhattan 192 and LOS; records personal observation when memory exists, raises area alert +0.18 (cap1), changes standard doctrine to investigate, and adds STRONG area rumor at corpse coordinates. Discovery state is runtime-ID based; see lifecycle/group identity passes.
- Source scan found declared observation enum types without production Hermes116 creation callsites: BLOOD_TRAIL, SUSPICIOUS_NOISE, PATROL_MISSING, COMPANION_SPOTTED, COMPANION_CASTING, COMPANION_HEALING, ALLY_FLEEING, AMBUSH_FAILED, TRAP_TRIGGERED. Some similarly named systems exist elsewhere (e.g. trap skill-event handling) but do not create these Hermes observations in current core event wiring.
- This is event-coverage inventory, not necessarily a bug: those event types may be planned, legacy-only or intentionally unused. Required synthetic coverage should assert wired event provenance and avoid treating declared enum presence as implementation.
- Source evidence: EnemyObservation.Type enum, Hermes116 observation creation/call sites, ComponentExecution67, CharacterRecoveryRules, AbilityTransactionRules/CharacterCore95, SkillSummonRules50, NpcLifecycleRules50, SquadCommander corpse discovery. Source audit only; no patch/build/game test.


### 79. SquadKnowledge is runtime-session state and is not saved in the main/level-cache persistence payloads

- SaveLoad117.saveMemory() serializes AreaMemory snapshots, FactionMemory snapshots, and EvolutionManager progress. It does not include Hermes116.squads()/SquadKnowledge records, member/death IDs, shared observations, doctrine, group threat or leader/shaman flags.
- Full save load's hermesReset() clears squads before installing the new session; loadMemory restores only area/faction/evolution. CoreSave83 level-cache roots are level.data only and do not include static SquadKnowledge roots. Therefore squad shared knowledge resets on full save/load and is not persisted in per-area level cache.
- This may be intentional tactical/session memory rather than persistent world memory, but it must be explicit in design: area/faction rumor/alert and evolution persist; squad-local shared observations, casualties, member IDs and tactical knowledge do not. Repeated reload can reset group casualty/death triggers and learned group state.
- Source evidence: SaveLoad117 saveMemory/loadMemory/ hermesReset, MemoryState schema, CoreSave83 session/level roots, Hermes116.squads static root. Source audit only; no patch/build/game test.


### 80. Legacy memory facades versus production core call-site inventory

- `MemorySystemHooks.onNewGame()` is an active integration call: Presentation107Sink.newGameSession116 calls it after simulation new-game setup. Its reset path clears legacy facade views, but those adapters bind to current core state roots. `MemorySystemHooks.isEnabled()` state is read by Hermes116/Evolution117 core gates.
- Source scan found no production callsites for `MemorySystemHooks.onPlayerSleep`, recordDamage, recordDeath, onLevelLoaded, onLevelUnloaded, onLoadGame or onSaveGame. The latter is also a stub comment, not actual persistence. Current production sleep/death/damage/load/save paths are direct SimCore methods/workflows documented in passes 67/69/78.
- `NPCMemoryIntegration` is referenced only by legacy HermesEvents and MemorySystemHooks facades; no production callsite for its attachMemoryToNPC/processMemoryDecisions/shouldAlert/getLastKnownHeroPosition methods was found. Current core uses Hermes116/Tactics112 directly.
- Legacy `AI.memory.evolution.DynamicSpawnSystem` wrappers are referenced by old MemoryPersistence/MemorySystemHooks and session-reset adapter; production spawn/death/modifier logic uses Hermes116/HermesCore87/Evolution117. Legacy `MemoryPersistence` and `PersonalMemoryPersistence` are parallel implementations; production SaveWorkflowRules invokes SaveLoad117.
- Facade enums/types may remain shared with current core (e.g. ThreatAssessment types, EnemyObservation), so this is not a blanket deletion recommendation. Before future edits, classify code as active call path, compatibility projection, or unused legacy body to avoid fixing the wrong implementation.
- Source evidence: archive-wide Python direct-call-site scan across source Java; Presentation107Sink.newGameSession116; GameDataCore91; SaveWorkflowRules/LoadWorkflowRules; Hermes116. Source audit only; no patch/build/game test.


### 81. Evolution observation triggers count witnessed damage/event timestamps, not generic action intent

- EvolutionRules.observe deduplicates by `faction:type` when the same game-time float is seen; styles accumulate only HERO_USING_MELEE/RANGED, capped at 100000 samples and trigger dominance after 20 samples (>80% one style).
- HERO_USES_FIRE_10 and HERO_USES_POISON_10 are incremented from observations created by Hermes116.damage only when the hero is the source and damage type is exactly Fire/Toxic. A cast transaction records HERO_CASTING but does not directly record elemental use. Therefore these counters represent witnessed successful fire/toxic damage events (time-deduplicated), not casts or attempted uses; no-damage/immune casts do not count, and multiple hits/actions of same faction/type at same game-time timestamp deduplicate.
- HERO_USING_MELEE/RANGED style observations are only emitted for `damageType == Normal`; elemental melee/projectile hits can be excluded from style totals even when projectile flag is true. Thus melee/ranged dominance is based on normal-damage hits, not all weapon attack actions.
- HERO_USES_SUMMON_5 is wired from actual summon creation. HERO_RETREATING is inferred by PlayerPatterns movement/distance/HP logic, not a direct retreat command. HERO_DEFENDING is emitted only when hero evades or guard absorbs damage (receive-damage finally branch) or defensive cast. HERO_SPOTTED/HERO_WOUNDED are propagation witness events.
- This is source-confirmed trigger semantics. If catalog descriptions intend action-use counts/style counts, tests/design should state this distinction. Source audit only; no patch/build/game test.


### 82. PlayerPatterns session profile is not persisted; HermesAdaptation has a separate persistence channel

- Hermes116 PlayerPatterns core state contains areaProfiles, witnesses, currentProfile/currentArea, lastUpdate, previousDistance/HP and sampleArea. It is reset by hermesReset/playerPatternsReset on full load and on new-game reset; SaveLoad117 memory snapshot does not serialize it. Thus per-area hero profile counts/range samples/predictability reset across save/load.
- HermesAdaptation is separate: SaveLoad117.saveAdaptation/loadAdaptation stores its binary cohort histories in a GameVariables section. It records up to 20 recent action samples per family/faction cohort (max 128 cohorts; bounded save bytes) and restores confidence scores. This persistence channel survives load independently of PlayerPatterns.
- Therefore some learned tactical adaptation is persistent while PlayerPatterns' detailed per-area counters are session-only. Whether that split is intentional should be explicit; if persistent PlayerPatterns are required, they need a schema/persistence section rather than relying on legacy facade save hooks.
- Source evidence: Hermes116 PlayerPatterns root/profile methods, SaveLoad117.playerPatternsReset/hermesReset, SaveLoad117.saveAdaptation/loadAdaptation, HermesAdaptation save/load, SaveLoad117 memory snapshot. Source audit only; no patch/build/game test.


### 83. HERMES persistence variable prefixes are not removed by supplied cleanvariables rules

- Current HERMES save sections use `GL_ai_mem_*` (area/faction/evolution memory), `GL_simcore35_personal_*` (current-map personal memories), and `GL_simcore34_*` (HermesAdaptation).
- The supplied `rules(10).zip` `rules/cleanvariables.txt` contains quest/gameplay cleanup rows only; no HERMES/GL_simcore34/GL_simcore35/GL_ai_mem prefix appears. `Ported114.cleanVariables()` therefore does not remove these HERMES sections using the supplied rules file.
- Evidence is limited to the supplied rules archive, whose version/date is not established in this turn. Recheck the installed rules file if the user later supplies a newer APK/rules baseline. Source/rules audit only; no patch/build/game test.


### 84. HermesAdaptation persists lastWitness runtime actor ID across load/duplicate-ID repair

- HermesAdaptation.save() serializes each cohort History.lastWitness integer. load() restores it unchanged. The value is used in History.record() to look up `LevelCore100.characterNode(lastWitness)` and determine whether the prior witness is still alive when classifying a new encounter.
- Full load order restores adaptation before `Ported114.fixIds()`. Duplicate-ID repair can reassign a later NPC's runtime ID after the persisted lastWitness has been restored. If lastWitness referenced that repaired actor, subsequent lookup can resolve null or a different actor; the `previousAlive` input to encounter-boundary logic can be wrong.
- Map change normally forces new encounter by area mismatch and updates lastWitness, so cross-area stale IDs are less impactful; same-area load with ID repair is the narrow risk. `lastWitness` is a runtime handle, not persistent identity. Potential fix/test: reset lastWitness on adaptation load or persist a stable witness descriptor/profile binding instead; synthetic save with duplicate IDs, adaptation lastWitness on later duplicate, load/repair, then record action.
- Source evidence: HermesAdaptation.History.record(), save/load, SaveLoad117.loadAdaptation order, LoadWorkflowRules and Ported114.fixIds. Source audit only; no patch/build/game test.


### 85. Existing synthetic arena coverage does not exercise the newly identified lifecycle/persistence edges

- Current archive contains the AiBattleArena harness and README/runner, but no separate Java unit-test suite or save/load lifecycle harness files. The arena's 40 scenarios / 1,000 battle run and invariant checks cover combat, tactics, evolution triggers, corpse discovery and the S39 two-room transient reset.
- Source scan of arena test blocks shows no assertions for: per-spawn EnemyMemory intelligence levels; ordinary-spawn provenance versus event-child/summon load refresh; area-cache load modifier refresh; main-save load order refresh overwritten by personal-memory restore; duplicate runtime ID repair with adaptation lastWitness; squad groupKey area/spawnerID0 collisions; stale SquadKnowledge member/death IDs after same-area reset; strong-set heap retention across many area transitions; StaticNPC parser unique_tag/conditions/script removal; or full level-cache/personal-memory persistence roundtrip.
- These are test gaps, not failures in the existing 1,000-battle run. Existing arena results remain valid for scenarios/invariants actually covered; they do not establish APK lifecycle/persistence behavior.
- Suggested next test layer: pure Java focused lifecycle/persistence contract tests (no game UI), then targeted in-game validation for marker/tag/area reconstruction paths. Source audit only; no patch/build/game test.


### 86. Squad table capacity eviction is first-iteration-key, not least-recently-used

- Hermes116.squad() caps SquadKnowledge at 64 entries and, before creating a new key, removes `firstKey(d)` (first entry yielded by the dictionary iterator). It does not track last-use time or prefer inactive/old groups.
- Production legacy SquadKnowledge static view is initialized with StateMapView54() default `HASH`; the arena manually uses `LINKED`, so arena eviction order is not the production map iteration policy. `firstKey` therefore removes the first HashMap iteration key in production, not necessarily oldest or least active. The table is bounded, but active group memory can be discarded when a new group appears.
- Shared observations per group are capped at 32; memberIds/deathIds are not capped. This is bounded-group-count but potentially unbounded integer-set growth within a retained group, compounded by pass75/76 identity collisions.
- Required synthetic test: fill 64 groups, keep one actively updated, insert 65th and inspect eviction; separately stress member/death ID sets. Design options: explicit LRU/lastObserved eviction, map-scoped identity, bounded member/death tracking. Source audit only; no patch/build/game test.


### 87. HermesEncounter tactical Mind bindings have map scope and stale-actor pruning

- HermesEncounter.current() compares its stored map node with the current map node; on map change a new session root replaces the old one. Mind bindings are held in a strong LinkedHashMap keyed by actor WorldNode.
- `maintain(now)` runs pruning at `now+3` cadence, removes entries whose actor is dead/disabled or whose area-local ID lookup resolves to a different WorldNode, and resets on map change. This is a verified stale actor binding safeguard for tactical Minds, unlike persistent SquadKnowledge member/death ID sets (passes 75/76).
- Thus HermesEncounter strong actor references are map-scoped and periodically pruned; no cross-area accumulation from this table. Tactical Mind identity uses node binding plus ID-resolution check, not only integer IDs.
- Source evidence: HermesEncounter.current/open/mind/maintain, LevelCore100.characterNode, map-node identity. Source audit only; no patch/build/game test.


### 88. Correction to pass 87: GameMap node is reused across area transitions, so map-node identity is not area identity

- GameMap.clearInstance() call-site scan found it only in GameDataCore91.newGame() and application disposal. Area loading in GameScreen calls `GameMap.getInstance().load(area_id, logical)`; getInstance returns the existing singleton unless null. GameMap.load mutates the existing GameMap core node and binds the new TMX resource. Thus the GameMap WorldNode identity is reused across normal area transitions.
- Correction: HermesEncounter, SquadCommander, CompanionTactics, HermesEcosystem and HermesEcosystemExtended `current()` methods compare only stored map node identity. They therefore do not reliably reset on CurrentLevel/map-name transition when the same singleton GameMap node is reused. Pass 87's "map-scoped" wording is only object-scoped, not area-scoped.
- Effects/risk: HermesEncounter's periodic actor prune removes stale/dead minds but leaves session-level cadence/order state and is not an area reset. SquadCommander orders and discoveredCorpses runtime-ID set can carry into a new map; group keys/IDs are area-local (passes 75/76). CompanionTactics cooldown/announcement states keyed by runtime companion ID can bind to reused IDs. HermesEcosystem sector/corner/faction scan timestamps keyed by coordinates/IDs can suppress new-area behavior. HermesEcosystemExtended battle-scar ring coordinates and scan IDs can carry across maps, potentially making new-area patrols investigate old-area scars when coordinates overlap.
- Required test: transition between two maps with same GameMap node; inspect current root identities, orders/corpse set, companion voice IDs, ecosystem scan timestamps/scars; then return. Correct lifecycle boundary should compare CurrentLevel area string or use explicit level-loaded/unloaded event, not GameMap object identity alone.
- Source evidence: GameMap.clearInstance call sites, GameScreen map load, GameMap.getInstance()/load(), each subsystem current() implementation and area-local ID/coordinate state. Source audit only; no patch/build/game test.


### 89. Existing ModHooks can signal level-loaded/new-game/save/load, but no unload or area payload

- Current Smali baseline contains `ModHooks`/`ModModule` in smali_classes2. `GameLevel.a(Transition)` calls `ModHooks.onLevelLoaded()` at line1497 after level initialization; `GameData` new-game path calls `ModHooks.onNewGame()` at line1351. `ModHooks.beforeSave/afterLoad` also dispatch to ModRuntime. No `onLevelUnloaded` callback or callsite found.
- ModModule callback API: initialize(context), onFrame(context,float), onLevelLoaded(context), onNewGame(context), beforeSave(context), afterLoad(context). onLevelLoaded carries no area/map argument. ModContext documented/current contract is logging/error only, so area ID must be read through an explicit bridge/API or added to lifecycle context; avoid guessing from module callback.
- Current reconstructed Java source archive has no ModHooks/ModModule framework classes or callsites, while the active Smali baseline does. Hermes Java integration must either port the framework surface to the Java/classes2 module or use narrow verified Smali hooks; source-only direct hooks cannot be assumed active in APK.
- Pass88 fix can use onLevelLoaded as a boundary to compare GameData.CurrentLevel and reset area-bound roots, but transition hook must obtain area ID. No unload callback means cleanup can happen at the next level-loaded event or explicit hook.
- Source evidence: active EK ENB 3.0_src.zip ModHooks/ModModule/ModBootstrap and callsites, GameLevel.a(Transition), GameData new-game, source archive call-site scan. Source audit only; no patch/build/game test.


### 90. ModHooks.onLevelLoaded is area-aware by CurrentLevel, but fires before saved-level restore/reconciliation

- GameScreen transition sequence: captures old CurrentLevel and saves old area (GameLevelData.i → Serializer.f → follower snapshot), clears GameLevelData, then sets GameData.CurrentLevel to transition.area_id, loads the map through existing GameMap singleton, constructs GameLevel and calls GameLevel.InitializeLevel. The ModHooks.onLevelLoaded callback is at the end of GameLevel.InitializeLevel.
- After that callback returns, GameScreen calls Serializer.e(CurrentLevel) to install saved level cache, then GameLevelData.a() saved-data conditions reconciliation, m() follower reconstruction/companion restore, and p() map-item processing. Therefore the callback is before saved-level cache restoration and Party/follower reconciliation, despite its name.
- CurrentLevel is set before map load and callback, so a module can obtain the area ID via an explicit GameData bridge/static read. For resetting area-bound runtime caches, this is a usable pre-restore boundary. For observing final restored actor collection or refreshing modifiers against restored actors, it is too early; a second post-restore hook is required.
- Source evidence: GameScreen transition method (CurrentLevel set, GameMap.load, GameLevel ctor/initialize, Serializer.e, GameLevelData.a/m/p), GameLevel.InitializeLevel callback location. Source audit only; no patch/build/game test.


### 91. Post-cache-restore hook insertion point is after GameLevelData.p(), before tile restoration

- Exact GameScreen transition order confirmed: GameLevel.InitializeLevel (current ModHooks.onLevelLoaded fires here) → Serializer.f(area) loads saved level-data `.sav` → GameLevelData.a() conditions reconciliation → GameLevelData.m() follower/active-companion reconstruction → GameLevelData.p() map-item restore → Serializer.e(CurrentLevel) loads `_tiles.txt` → later UI/activation setup.
- A narrow `onLevelRestored(areaId)` callback after GameLevelData.p() is the first reliable boundary for Hermes to inspect final NPC/StaticNPC/Party-restored level collections and apply post-restore actor binding/modifier refresh. The existing onLevelLoaded callback is pre-restore and should only reset area-bound state or record current area, not assume actor list is final.
- A separate area-unload callback could be inserted after old-area cache save (Serializer.f(area)) and before GameLevelData.k() clears collections, but no existing ModHooks callback is wired there. Current area transition has clear old-data/save/clear boundary in GameScreen.
- Source evidence: GameScreen transition sequence lines 475-610, Serializer.f(String)/e(String) definitions, GameLevelData.a/m/p/k, GameLevel.InitializeLevel ModHooks call. Source audit only; no patch/build/game test.


### 92. Area-reset contract for map-node-bound HERMES runtime roots

- Confirmed area-scoped runtime roots currently use the reused GameMap node as their reset identity: HermesEncounter, SquadCommander, CompanionTactics, HermesEcosystem and HermesEcosystemExtended. Pass 88 shows this is insufficient across normal CurrentLevel transitions.
- Correct reset policy: compare/store `CurrentLevel` (area/map ID) alongside map node or invoke an explicit area-loaded reset after GameScreen changes CurrentLevel. Clear only area-runtime roots: tactical Mind bindings/cadence, SquadCommander orders/corpse IDs, CompanionTactics callout/cooldown state, ecosystem sector/corner/faction scan caches, ecosystem scar/rally/ambush cache.
- Preserve world/session/persistent roots across areas: AreaMemory/FactionMemory/EvolutionManager, PlayerPatterns per-area profiles, HermesAdaptation cohorts, NemesisTactics world tracking. SquadKnowledge needs area-qualified group identity or an explicit per-area cache; clearing all squads at every transition would erase intended cross-area group memory and should not be the default fix.
- Existing onLevelLoaded callback runs pre-area-cache restore (pass 90/91), making it a viable reset boundary if it reads currentLevel. Post-restore callback is separately required for final actor binding/refresh.
- Source audit/design contract only; no patch/build/game test.


### 93. Living-ecosystem caches carry coordinates/runtime IDs across map transitions

- HermesEcosystem stores sectorPulseAt/cornerCheckAt keyed by coordinate sector and factionScanAt keyed by actor runtime ID, plus nextDecayAt. Its current() reset uses GameMap node identity only (pass88); the reused singleton therefore keeps these caches when CurrentLevel changes. Same sector coordinates can suppress vigilance/corner checks in a new area, reused NPC IDs can suppress faction scans, and nextDecayAt can delay new-area decay processing.
- HermesEcosystemExtended stores an 8-slot battle-scar ring (x/y/expiry only), scarScanAt keyed by actor ID, rallyCallAt and ambushStageAt. It does not store area ID. The ring expires after 45 game-time units and is reset only when map node changes/session reset. New-area patrols can investigate an old-area scar if coordinates overlap and TTL remains; reused actor IDs can inherit cooldown suppression.
- Scar records are triggered by death/combat paths and scan checks current map LOS/geometry, so this is cross-area coordinate/cache contamination, not live-coordinate wall-hack. Source-confirmed state keys; runtime effect conditional on map coordinate overlap/transition timing.
- Required test: create scar/sector/faction scan on map A, transition quickly to map B with overlapping coordinates and reused IDs, verify all area runtime caches reset. No patch/build/game test.


### 94. CompanionTactics VoiceState is keyed by area-local companion runtime ID and survives map transitions

- CompanionTactics session root stores `VoiceState` by integer companionID. Fields are nextCallAt (14-unit callout cooldown), nextGuardArcAt (2.6-unit guard arc cooldown), lastTag, lastBossPhaseAnnounced, nemesisAnnounced. The root resets only when GameMap node changes, which normal area transitions do not do (pass88).
- GameLevelData IDs are area-local and active companion relocation/reconstruction assigns new IDs. If a new area reuses a companion ID, it inherits old VoiceState: callouts/guard arc can be suppressed by stale timestamps; lastTag/boss-phase/nemesis flags can suppress or misclassify new-area announcements. Even without ID reuse, stale entries accumulate in map-root states.
- This is source-confirmed state-key/reset mismatch. Required test: active companion ID in area A, transition to B with same ID assigned to active companion/actor, assert new VoiceState; transition without reuse and check old entry cleanup. Fix area-root reset/key with CurrentLevel or stable companion identity + area generation. No patch/build/game test.


### 95. SquadCommander orders have no area/freshness check and can leak briefly through group-key collisions

- SquadCommander.Order stores plan/scenario, decidedAt, calloutAt, choke/rally coordinates, vipId/interceptorId/harassTargetId. `orderOf(group)` returns stored order directly without area or age validation. `evaluate()` reuses the order and returns it unchanged while `now < decidedAt + REPLAN_INTERVAL` (1.6 game-time units); otherwise replans.
- Since SquadCommander root survives area transition (pass88) and groupKey is area-local/colliding (pass75), a same-faction/spawnerID group in the new area can inherit an old order. A quick transition within 1.6 game-time units can make evaluate return the prior order, including old coordinates/runtime target IDs. `calloutAt` also persists in order and can suppress group callouts for 11.5 units.
- Source-confirmed stale-order window; effect depends on key collision and transition timing. Required synthetic test: set PINCER/SPLIT_AND_PRESS with target/rally IDs in map A, transition immediately to map B with colliding groupKey, check orderOf/evaluate before replan. Reset or area-qualify order keys and validate target IDs against current area.


### 96. Required runtime identity tuple: area + level generation + local ID

- GameMap singleton object identity is stable across area transitions, and GameLevelData uniqueID allocator resets on area initialization. CurrentLevel string identifies area but same-area reset/reconstruction can reuse local IDs.
- Recommended runtime identity/binding tuple is `(area/map ID, level-load generation, runtime uniqueID)`. Increment generation on each verified GameLevel initialization/onLevelLoaded event, including same-area reload. Store it in the mod-side runtime registry, not in original game fields.
- Persistent profile identity remains separate: marker descriptor/unique_tag/definition context or companion profile; never use the runtime tuple as cross-area identity. Squad member/death dedup should use generation-qualified actor keys or reset/rebase sets when generation changes.
- Area runtime roots reset on each generation; area/faction/evolution/player/adaptation persistent roots remain. The post-restore hook can bind actor nodes to the generation after cache/follower reconstruction.
- Source audit/design contract only; no patch/build/game test.


### 97. Additional map-node-bound roots: MutationEngine cache and SummonTactics cooldowns

- Archive-wide scan of SimCore root classes with `final WorldNode54 map` found MutationEngine and SummonTactics in addition to roots listed in passes 88/92. Both current() methods compare only GameMap node identity and are therefore not reset by normal area transition while GameMap singleton is reused.
- MutationEngine.cache is keyed by `groupKey|family|rankBucket` and caches ActivePack for 8 game-time units. ActivePack selection depends on area alert, faction evolution triggers, HermesAdaptation history, nemesis/champion/tier, family and stableSalt actor ID. On map change, groupKey collision plus reused map root can return a mutation pack selected under the previous area's alert/evolution context for up to 8 units; it also has no area in cache key. Cache clears only at size128 or root reset.
- SummonTactics.nextDoorStep is keyed by integer summon runtime ID and stores cooldown until now+1.6. Same map root persists and level IDs are area-local; a new summon in a new area reusing the ID can inherit a stale doorway-clear cooldown. It clears only when size>128 or root reset.
- Area-reset inventory correction: reset MutationEngine cache and SummonTactics runtime-ID cooldown state alongside HermesEncounter, SquadCommander, CompanionTactics, HermesEcosystem and HermesEcosystemExtended. Mutation cache can alternatively area-qualify keys and use current alert/evolution inputs. Source audit only; no patch/build/game test.


### 98. Exhaustive area-runtime root inventory and reset call surface

- Source scan of SimCore roots with a stored `WorldNode54 map` plus `current()` identity comparison confirms seven area-runtime roots: HermesEncounter, SquadCommander, CompanionTactics, HermesEcosystem, HermesEcosystemExtended, MutationEngine, SummonTactics. All expose `reset()` methods; none compares CurrentLevel area string in current() implementations.
- Normal GameScreen transitions reuse the GameMap node, so these roots need explicit area-generation reset. Proposed single helper `AreaRuntimeState.reset(areaId,generation)` can call all seven reset methods. Invoke from pre-cache onLevelLoaded boundary after CurrentLevel changes; optionally record area/generation. Post-cache restore hook remains separate for actor binding.
- Keep non-area roots untouched: Hermes116 AreaMemory/FactionMemory/Evolution state, PlayerPatterns, HermesAdaptation, NemesisTactics and persistent profile state. SquadKnowledge should be area/generation-qualified or retained in separate area keyed state rather than globally reset blindly.
- This is an implementation-ready reset inventory, not a patch. No build/game test.


### 99. Full-save load reset does not clear all map-node-bound HERMES roots

- SaveLoad117.hermesReset() explicitly resets HermesEncounter, clears AreaMemory/SquadKnowledge/FactionMemory, Tactics112 packs, PlayerPatterns and DynamicSpawnSystem/HermesSession87. It does not call reset() for SquadCommander, CompanionTactics, HermesEcosystem, HermesEcosystemExtended, MutationEngine or SummonTactics.
- SessionStatics80.reset() also does not reset these seven area roots. SimulationPersistenceRules.load() starts/restores the kernel clock but does not clear WorldState54 root registry. GameMap.clearInstance() is not called on full save load (call-site scan: new game and application disposal only), so GameMap node identity can remain the same.
- Therefore loading a different save/current area in the same process can inherit stale state from these omitted roots: commander orders/corpse IDs; companion callout flags/cooldowns; ecosystem sector/scar/faction scan caches; mutation cache; summon doorway cooldowns. New-game path is safer because GameDataCore91.newGame explicitly clears GameMap singleton, causing map-node-bound roots to recreate.
- This is source-confirmed reset coverage gap, subject to runtime test of the exact save-load process. Required test: populate omitted roots in save/session A, load save B without process restart, verify all area-runtime state empty/current-area. Fix: include all area-runtime root reset methods in hermesReset/AreaRuntimeState reset.


### 100. Correction to pass 99: HermesEncounter.reset() cascades through all area-runtime roots

- Direct reset-call scan found `HermesEncounter.reset()` in SaveLoad117.hermesReset(). The reset method itself is a cascade: clears HermesEncounter root and calls SquadCommander.reset(), CompanionTactics.reset(), SummonTactics.reset(), MutationEngine.reset(), BossPhaseRules.reset(), NemesisTactics.resetLive(), HermesEcosystem.reset(), HermesEcosystemExtended.reset().
- Therefore pass99's conclusion that full-save load omits the other map-runtime roots was incorrect. They are all reset during full-load via HermesEncounter.reset() cascade. SaveLoad117.hermesReset callsite is sufficient; no separate calls in SaveLoad117 are required.
- The confirmed defect remains normal area transitions: GameMap node is reused and no HermesEncounter.reset()/area-runtime reset cascade is invoked there. Full-load/new-game reset coverage is verified.
- Source evidence: HermesEncounter.reset() exact cascade, SaveLoad117.hermesReset() call at line110, GameScreen area transition call-site scan. Source audit only; no patch/build/game test.


### 101. Existing HermesEncounter.reset() is a reusable area-runtime reset cascade for the transition hook

- After pass100 correction, `HermesEncounter.reset()` is verified to clear all seven area-bound roots plus BossPhaseRules and Nemesis live tracking, while preserving saved Nemesis progression. It is already used by full-load reset.
- This same cascade is the narrowest existing reset surface for normal area transitions: invoke it from a Java module's onLevelLoaded callback (after CurrentLevel is set, pre-area-cache restore) on every level-load generation. This resets actor-ID/coordinate/cooldown caches without clearing AreaMemory/FactionMemory/Evolution/PlayerPatterns/HermesAdaptation.
- Do not clear SquadKnowledge globally at transition: group memory is session state, but its key/member/death identity must be area/generation-qualified (passes75/76). Avoid resetting persistent area/faction/profile roots.
- Actor binding/recalculation should occur in a separate post-restore callback after GameLevelData.a/m/p, not during the existing pre-restore onLevelLoaded callback (passes90/91).
- Design/source audit only; no patch/build/game test.


### 102. HERMES system/evolution enable flags have no production setter callsites or save persistence

- `MemorySystemHooks.setEnabled(boolean)` and legacy `DynamicSpawnSystem.setEnabled(boolean)` are declared, but archive-wide direct call-site scan found no production setter calls or UI/console integration. Core gates read their respective flags; defaults are true.
- The flags are state-root/static projections, not serialized in SaveLoad117 memory/adaptation sections or GameVariables. In current source they cannot be changed through a discovered user-facing path and are not durable across process restart. In-process full load may preserve them because hermesReset does not change the flag, while a new WorldState/default projection may restore true.
- This is capability/configuration inventory, not a runtime bug unless a user toggle is intended. If a toggle is required, add an explicit setting surface and persistence key, and define whether disabling memory also disables evolution or only memory observations (currently the gates are separate).
- Source evidence: archive-wide Python setter callsite scan, MemorySystemHooks/DynamicSpawnSystem fields/setters, Hermes116.enabled/Evolution117.systemOn, SaveLoad117 persistence schemas. Source audit only; no patch/build/game test.


### 103. AreaRuntime reset module contract is now source-validated

- Existing `ModHooks.onLevelLoaded()` runs every GameLevel.InitializeLevel, after GameScreen sets GameData.CurrentLevel and loads the map, but before saved level cache/follower restore (passes 89–91). It is therefore suitable for unconditional area-runtime root reset at each level-load generation.
- The reset call can be `HermesEncounter.reset()` (verified cascade to all map-runtime roots). This is idempotent and already used by full-save reset. Do not reset global AreaMemory/FactionMemory/Evolution/PlayerPatterns/HermesAdaptation or SquadKnowledge in this callback.
- A small Java module can track `lastAreaId`/`generation` for diagnostics and actor-binding registry, but current callback has no args; read GameData.CurrentLevel through a verified bridge or add area to ModContext. Because callback occurs on each load, reset should happen even when area ID is unchanged (same-area reload/reset).
- Post-restore actor refresh is separate and should be hooked after GameLevelData.p() (pass91). No implementation patch yet.


### 104. HermesAdaptation is reset on full-load but not on new-game path; possible cross-character learning leak

- HermesAdaptation is a world-rooted state (ROOT `ai.hermes.adaptation`) keyed by family/faction cohorts and saved per GameVariables slot. Full load explicitly calls HermesAdaptation.load(null) in LoadWorkflowRules, then SaveLoad117.loadAdaptation restores the slot section. New-game call-site scan found no HermesAdaptation.reset/load(null) call.
- GameDataCore91.newGame → Presentation107Sink.newGameSession116 → SimulationPersistence.newGame + MemorySystemHooks.onNewGame. The latter resetRuntimeState clears CombatHistory, AreaMemory, SquadKnowledge, FactionMemory, GroupCoordination, PlayerPatterns and DynamicSpawnSystem/HermesSession87, but not HermesAdaptation. SimulationPersistence.newGame starts the kernel; WorldExtensions58.install does not clear WorldRoots, and StateBindings54.node allocates in current WorldState54. GameMap.clearInstance is area-runtime only and does not clear adaptation root.
- Consequence: starting a new game in the same process may retain HermesAdaptation histories from the prior save/character, so the new game's adaptive tactics can begin with old player's behavior. This is source-confirmed reset omission; runtime test needed to verify exact new-game sequence/WorldState retention.
- Required test: record several adaptation actions in save A, start new game (not load), query HermesAdaptation history/confidence before any new action; expect empty/reset. Fix: call HermesAdaptation.load(null) or explicit reset in onNewGame after session/world installation. Full-load path remains correctly slot-restored.


### 105. New-game reset coverage matrix: core learning state is reset except HermesAdaptation

- Active MemorySystemHooks.onNewGame resetRuntimeState clears CombatHistory; AreaMemory; SquadKnowledge; FactionMemory; GroupCoordination (which calls Tactics112.resetPacks); PlayerPatterns; DynamicSpawnSystem clearAll (EvolutionManager triggers/variants/styles, deaths/applied, HermesSession87). GameDataCore91.newGame also clears GameMap singleton, causing map-node-bound roots to recreate.
- `HermesAdaptation` remains the verified omission from pass104: its root is not reset by this new-game path. It is correctly reset/load-restored in full-load workflow.
- Other area-bound roots reset indirectly through GameMap.clearInstance/new map-node identity; NemesisTactics uses weak actor-node runtime tracking and does not retain old actor nodes after roots/actors are released. Full-load reset cascade covers it explicitly.
- Thus cross-character leak priority is HermesAdaptation. Regression test should verify all listed state empty and adaptation histories empty after new game, while user settings/toggle policy is separately defined.


### 107. HermesAdaptation lastWitness can also misclassify same-area reset when runtime ID is reused

- Pass84 covers full-save duplicate-ID repair. Additional same-area lifecycle case: History.record() compares `area` and time, then resolves `lastWitness` through current area-local ID lookup. If the same map is reconstructed/reset while area string is unchanged, GameLevelData IDs may restart/reuse. If reset occurs within the encounter gap (<9 game-time units), lookup can resolve the old lastWitness ID to a new live actor, making `previousAlive=true` and suppressing newEncounter despite a new level generation.
- New-game reset omission of HermesAdaptation (pass104) can make this worse if old adaptation history and lastWitness survive into a new game with same area IDs/time reset; the new game's gameTime begins at 810 and old lastAt may be similar, and IDs may reuse.
- This is conditional identity-generation risk. Required test: same-area reset/reconstruction within 9 game-time units with lastWitness actor ID reused; separately new game after adaptation history. Fix should reset lastWitness/encounter runtime binding on level generation/new game, or use generation-qualified/stable actor identity.


### 106. Non-active Party followers lose personal EnemyMemory on area-cache transitions

- Normal level-cache load first runs GameLevelData.a(savedData), which removes saved NPC records matching Party followers by spawn_id+tag or CompanionAI to prevent duplicates. GameLevelData.m() then iterates Party.followers; if no matching live NPC remains, it constructs a fresh NPC from Rules.Spawn + NPCSerializedSpawnData fields (conversation, wander, name, portrait, tag), positions it near Player, sets spawnerID=0/faction/AI and registers it. The snapshot schema has no EnemyMemory node/data (passes 48/49).
- The reconstructed NPC constructor initializes EnemyMemory(2). No source call in normal area-transition follower restore attaches prior personal memory. The saved level cache's NPC memory node is discarded when reconciliation removes the saved follower NPC; the new follower gets default memory.
- Full main-save load has a later PersonalMemorySaveRules/SaveLoad117.restorePersonal pass for the current map, so it can restore current-map follower memory by ID+spawn. Ordinary area transition/cache restore does not invoke that personal-memory restore path. Active companion is separate: Party.companions roster stores full NPC object and its memory node, so active companion relocation retains memory.
- Consequence: non-active Party followers reconstructed from snapshots may lose individual memory on area transitions, while active companion memory survives; area/faction memory remains persistent. Source-confirmed schema/order gap; runtime impact needs test.
- Required test: follower NPC with distinct EnemyMemory observations, transition to another map and back through level cache; compare reconstructed memory. Fix options: add Hermes personal memory/provenance to follower snapshot, stable profile registry keyed follower identity, or capture/restore via area/Party bridge before reconciliation. No patch/build/game test.


### 108. Full-save personal-memory ID binding also fails for reconstructed non-active followers

- SaveLoad117 personal-memory section stores current-map NPC records keyed by old runtime uniqueID + spawn_id. restorePersonal builds current NPC lookup after fixIds and requires matching ID+spawn; no fallback to follower profile/tag.
- On full save load, GameLevelData.a(savedData) filters Party follower NPC records before GameLevelData.m() reconstruction. The saved GameLevelData.lastID is retained from the level snapshot; reconstructed followers are new NPC objects and allocate fresh IDs after existing allocator state. Therefore their old personal-memory record IDs are not guaranteed to match (and commonly will differ). restorePersonal cannot bind those records, so normal follower memory remains default/reconstructed memory.
- Active companion relocation explicitly calls GameObject.o() to allocate a new runtime ID, but its full Party roster NPC object carries the existing EnemyMemory node, so its memory survives independently of personal-memory ID restore. This separates active companion from non-active follower behavior.
- Source-confirmed identity-key limitation; runtime should verify exact ID allocation order, but no fallback stable follower key exists. Required test: normal follower with observations, save full game, load; compare new follower ID and memory. Fix: personal memory record include stable follower identity (spawn_id+tag+profile key) and restore before/after ID repair, or preserve memory node in follower snapshot/profile registry. No patch/build/game test.


### 109. Follower personal-memory repair requires profile identity, not runtime ID or vanilla follower key alone

- Vanilla follower snapshot key is limited to spawn_id/tag/name and omits unique_tag/spawnerID/EnemyMemory; duplicate/dedup behavior is name-sensitive (passes48–51). Runtime ID changes during reconstruction and active companion relocation (passes42/55/108).
- Proposed Hermes memory/profile contract: persistent profile key is origin-specific (marker: area + explicit unique_tag collision check or marker descriptor fingerprint; recruited follower: mod-side stable recruitment/profile ID stored in Party sidecar/snapshot; active companion: same profile ID carried by roster object). unique_tag remains a supporting source signal, not universal UUID.
- PersonalMemory snapshot should store profileKey + memory schema + memory bytes; runtime binding stores `(area, levelGeneration, uniqueID)` separately. Restore profile memory after follower/companion reconstruction and ID repair by profile key, then bind the current actor. If no stable origin/profile key exists, treat memory as ephemeral actor-generation memory rather than merging by spawn_ID/tag guess.
- This design closes both area-transition follower memory loss and full-save runtime-ID mismatch without modifying original NPC identity fields broadly. Design audit only; no patch/build/game test.


### 110. Personal-memory intelligence assignment matrix by NPC origin

- Ordinary primary marker spawn: pre-construction evolution selection and post-construction `applyModifiers` can assign spawn-derived memory intelligence plus alert/variant boost (subject to fixed/companion/catalog eligibility).
- Scripted/quest/event/unique/rewarded/tagged/faction-overridden primary spawn: ordinary gate excludes it; constructor default is level2 unless another explicit memory assignment occurs. No source call to attachMemoryToNPC.
- Secondary event child and independent summon: constructor default level2; direct ordinary spawn modifier path excluded. Full-load refresh can bypass origin eligibility (pass71) and apply memory intelligence if catalog/fixed checks pass.
- Non-active Party follower reconstruction: new constructor level2; snapshot has no memory/intelligence; may be overwritten by default/refresh depending tag/fixed, but prior profile memory is lost (passes106/108). Active companion: roster object retains memory and is skipped by companion guard.
- JSON/level-cache restored actor: memory node preserved; full main load refreshes before personal memory restore (pass77), while per-area cache restore has no refresh (pass74). Thus different restore paths produce different intelligence recalculation semantics.
- Required contract: assign intelligence once by origin class at construction/reconstruction, refresh only explicitly eligible origins, and keep saved profile memory authoritative or define recalculation order. Test matrix must assert memory level/cap/TTL across all origin/restore classes. Source audit only; no patch/build/game test.


### 111. Real NPC death integration callsite and duplicate-processing protection

- Production damage/death path: ComponentRules49.resolve() calls ComponentExecution67.Services.die() in its death branches; ComponentExecution67.die() delegates to Ported114.die(actor); Ported114.die() emits actor.death and calls NpcDeathRules50.die() for NPC. This is the active source integration.
- NPC.java has a direct `die()` facade method that also emits actor.death and calls NpcDeathRules50.die(), but archive-wide source callsite scan found no direct `npc.die()` invocation. Treat it as a legacy duplicate entry surface unless another external caller exists.
- NpcDeathRules50 real-death branch calls Hermes116.memoryDeath. Evolution/HermesCore death node set and SquadKnowledge deathIds provide dedup at their own layers; HermesEncounter.casualty() and HermesEcosystemExtended.recordBattleScar() do not have a top-level actor-death latch. Normal active call path appears single-entry, but synthetic duplicate-die invocation could double morale/loss and scar events. Required test: invoke death service twice for same actor; define whether caller state guard or a central lifecycle latch should suppress second event.
- Source evidence: ComponentRules49 resolve death branches, ComponentExecution67.die, Ported114.die, NPC.java direct die callsite scan, NpcDeathRules50 and Hermes116.memoryDeath. Source audit only; no patch/build/game test.


### 112. Vanilla companionSpawn flag is not equivalent to Party follower membership

- Smali write inventory: companionSpawn is initialized false in NPC constructors; only observed true write is the special Adaon constructor branch when Party has not recruited Adaon. No write in NPC.z0() follower conversion, GameLevelData.m() follower reconstruction, Party or other classes.
- NPC.z0() sets ai_type=companion and faction/AI setup, but does not set companionSpawn. Normal follower reconstruction uses Spawn + NPCSerializedSpawnData and does not restore this flag.
- NPC.E() recovery branch checks companionSpawn OR regeneration OR immortal; otherwise it takes ordinary death path. If P() identifies Party membership, that path removes follower record by spawn_id+tag+name, then proceeds to DEAD/reward handling. Thus Party follower status alone is not a recover/revive flag; normal followers can be permanently killed by vanilla logic.
- Hermes116.memoryDeath is called for non-companionSpawn/non-regen/non-immortal real deaths, so normal follower deaths are included as permanent-death events. This is source-confirmed semantics, not an assumed bug. Runtime tests should distinguish active companion/follower/special Adaon/regen/immortal.
- Source evidence: NPC constructors, NPC.z0(), NPC.E() death branches, GameLevelData.m(), archive-wide companionSpawn write scan. Source audit only; no patch/build/game test.


### 96. SquadCommander corpse discovery IDs and tactical target IDs are area-local, while the root survives transitions

- SquadCommander `discoveredCorpses` is a set of integer runtime IDs and the root persists because its reset compares reused GameMap node identity (pass88). Corpse discovery also resolves current-level actor IDs. After transition, reused IDs can suppress corpse discovery for a new corpse or cause an old discovery ID to appear already processed; exact outcome depends on ID reuse and corpse scan.
- Commander orders (pass95) retain VIP/interceptor/harass target IDs and coordinates. The tactical plan’s `targetId` is likewise an integer runtime actor handle. These are not stable across area transitions; stale IDs must be validated against CurrentLevel and current actor-node binding before use.
- Current code has a `validateTarget`-style path in encounter Mind pruning, but no equivalent area validation on SquadCommander order retrieval/target resolution was found. This is an area-lifecycle validation gap, not evidence of cross-map targeting always occurring.
- Required synthetic test: map A corpse ID and order target IDs; transition to B with reused IDs and overlapping coords; verify corpse dedup, order lookup, and target resolution. Area reset/qualification and current-area validation are the likely fixes. Source audit only; no patch/build/game test.


### 97. Additional area-local runtime ID/group-key caches share the GameMap-reuse reset flaw

- **SummonTactics:** `nextDoorStep` cooldown map keyed by summon runtime ID, root tied to GameMap node. Area-local IDs can be reused after transition; old cooldown suppresses a doorway-clear step for a new summon during the 1.6 game-time window. Map node is reused; reset is only explicit through HermesEncounter.reset (full session reset), not transition.
- **MutationEngine:** ActivePack cache key is `groupKey|family|rankBucket`, refresh window 8 game-time units. groupKey lacks area (pass75); root's map identity is reused. A new-area same-faction/spawnerID/family/rank actor can receive cached mutation selection built for old area/habits/alert until refresh. Selection also reads current area alert/adaptation on rebuild, so stale window is bounded to cache lifetime/key collision.
- **BossPhaseRules:** Weak actor-node phase map is actor-bound (no direct cross-ID alias), but `squadCounterAt` uses group string keys and root persists until full session reset. Same group key in another area can inherit squad counter-combo cooldown and suppress an otherwise available tactical combo. Phase map weak retention is not the issue; group cooldown scope is.
- **MobSkillCombat:** Root is map-node-bound and keeps acting/airborne/lingering strikes. `registered(owner)` verifies !destroy and `characterNode(id)==owner`, so stale strike actor references normally fail when removed. With area-local ID reuse, validation still requires exact node equality, reducing false application; however transient lists are not explicitly cleared at area transition and may retain nodes until tick. This is a bounded stale-reference/cleanup risk rather than confirmed cross-map damage.
- Required regression: transition quickly A→B with reused summon ID/groupKey and test cooldown, mutation cache, boss squad counter, and transient strike cleanup. Reset or qualify caches by CurrentLevel/lifecycle generation. Source audit only; no patch/build/game test.


### 98. Correction: legacy SquadKnowledge.clearAll is a live core-dictionary projection and clears core squad knowledge on level entry

- GameLevel.InitializeLevel invokes `resetSquad()` in WorldEntryRules50.initialize. The reconstructed GameLevel.EntryPort50 implementation maps this to legacy `AI.memory.SquadKnowledge.clearAll()`.
- SquadKnowledge.squads is initialized as a StateMapView54 projection over its generated static State54 dictionary. Hermes116.squads() returns that same static core dictionary. StateMapAdapter54.clear() calls core.clear(). Therefore `SquadKnowledge.clearAll()` clears the production Hermes116 SquadKnowledge dictionary, not an unrelated legacy copy.
- Correction to passes 75/76/79 scope: core SquadKnowledge group records, memberIds/deathIds and shared observations are cleared on every GameLevel.InitializeLevel entry/area transition as well as full-load/new-game reset. This prevents cross-area retained SquadKnowledge key/member/death-set collisions across normal transition boundaries. Same-area groupKey collisions (notably faction + spawnerID0 actors) remain; same-area ID reuse without another InitializeLevel reset remains a narrower lifecycle risk.
- This does NOT reset SquadCommander orders/discoveredCorpses, CompanionTactics voice state, ecosystem caches, HermesEncounter minds, MutationEngine cache, BossPhaseRules squadCounterAt or SummonTactics cooldowns, because those are separate WorldRoots and are not cleared by legacy SquadKnowledge.clearAll. Passes 88/93/94/95/96/97 remain relevant for those roots.
- Evidence: GameLevel.EntryPort50.resetSquad, WorldEntryRules50.initialize order, AI.memory.SquadKnowledge.squads StateMapView54 construction, StateMapAdapter54.clear, Hermes116.squads() static dictionary accessor. Source audit only; no patch/build/game test.


### 99. Level-entry reset inventory: several legacy projections clear shared core state, but not Hermes-specific WorldRoots

- `WorldEntryRules50.initialize()` sequence calls resetIntro, resetCompanion, resetPack, resetGroups, resetSquad, resetHistory before clearing NewArea, creating pathfinder, resetting actor IDs and placing hero. GameLevel.EntryPort50 maps these callbacks to MobIntro.reset, CompanionBrain.reset, PackBoard.clear, GroupCoordination.reset, SquadKnowledge.clearAll, CombatHistory.reset.
- `GroupCoordination.reset()` delegates to Tactics112.resetPacks(), clearing generated core `activePacks` dictionary and `lastUpdate`; CombatHistory.reset clears history and lastTime. SquadKnowledge.clearAll clears the shared core squad dictionary (pass98). These are real area-entry resets, not isolated legacy copies.
- These reset callbacks do not clear Hermes-specific WorldRoots: HermesEncounter, SquadCommander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, HermesEcosystem, HermesEcosystemExtended, NemesisTactics live state, MobSkillCombat. Their separate root/session lifetimes therefore remain as documented in passes 88/93/94/95/96/97.
- NewArea is cleared and GameLevelData lastID resets at entry. Runtime ID reuse is therefore expected across area transitions; all unreset caches keyed by actor ID/group string need area qualification, lifecycle generation, or explicit validation.
- Source evidence: WorldEntryRules50.initialize order, GameLevel.EntryPort50 callback mapping, GroupCoordination.reset/Tactics112.resetPacks, CombatHistory.reset, SquadKnowledge.clearAll, WorldRoots-based Hermes classes. Source audit only; no patch/build/game test.


### 100. Hermes116 PropThrottle retains unqualified squad propagation cooldown across level entry

- PropThrottle is a separate WorldRoots session root with WeakHashMap `npcAt` (actor-node identity), HashMap `squadAt` keyed by `groupKey`, and HashMap `factionAt` keyed by `faction@areaId`. It has no area-reset callback.
- Level entry clears the shared SquadKnowledge dictionary (pass98/99), but does not clear PropThrottle. `propagate()` checks squadAt and skips `squadTick`/`updateFromSquad` for the same group key until `time-lastSq >= 2` (or immediate/backward-time path). Since groupKey is faction+area-local spawnerID and game-time is not reset on normal transition, a new-area group that reuses a key can briefly inherit the previous area's propagation cooldown, even though its SquadKnowledge record is fresh.
- Faction throttle is area-qualified (`faction@areaId`) and avoids this specific cross-area collision; npcAt uses weak actor-node identity. The identified scope is the squad throttle only, a short 2-time-unit suppression window, not persistent group knowledge leakage.
- Required regression: trigger propagate for group key in area A, transition to area B with same key within 2 game-time units, assert new squad propagation occurs immediately or is intentionally delayed. Fix by keying squadAt with areaId+groupKey or clearing it at area entry. Source audit only; no patch/build/game test.


### 101. HermesEncounter stale actor Mind entries have a 3-game-time prune cadence, but exact node validation prevents ID aliasing

- Frame114.updateActors runs MobSkillCombat.tick(delta) then HermesEncounter.maintain(gameTime) every active level frame. maintain only prunes every 3 game-time units; it removes Mind entries if actor is dead/disabled or `characterNode(actor.uniqueID) != actor`.
- On normal area transition, GameLevelData actor registry is cleared/rebuilt and IDs reset. The same GameMap node means HermesEncounter root does not reset (pass88), so old actor-node keys can remain until the next prune cadence. Current actors cannot resolve an old Mind merely by reusing an integer ID because Mind lookup is keyed by exact WorldNode identity; maintain's ID lookup also requires exact node equality.
- Consequence: bounded strong-reference retention of old actor nodes (up to prune cadence under normal ticking), and old entries may participate in group-role iteration until removed, but no source evidence that a new actor inherits an old actor's Mind through ID collision. If an area-cache restore reuses the exact actor node, preserving its Mind is actor-node continuity and should be tested against intended behavior.
- Required regression: transition and immediately inspect Mind table, then tick through 3-unit prune; reused IDs with distinct node must not alias; cached exact node restore should be explicitly classified. Source audit only; no patch/build/game test.


### 102. SquadCommander is the notable area-runtime cache without an internal capacity/expiry policy

- SquadCommander.orders is a HashMap keyed by group string and discoveredCorpses is a HashSet<Integer>; source scan found no size cap, age expiry or periodic cleanup in the class. The root is retained across normal area transitions because GameMap node is reused (pass88) and level-entry reset inventory does not clear it (pass99).
- `orders` can accumulate distinct faction/spawner group keys across visited areas; group keys are area-local but omit area. Same key can also return an old order/coordinates/target IDs (pass95/96). Growth depends on distinct keys encountered; not proven unbounded in practical gameplay, but no source-level bound exists.
- `discoveredCorpses` uses area-local runtime IDs and persists. Since IDs reset on level entry, old IDs can suppress new corpse discovery after transition (pass96); set size may remain bounded by ID range/cardinality but it has no explicit cap/expiry.
- Other surveyed cache tables have explicit caps/clears: HermesEcosystem sector/corner/faction maps, HermesEcosystemExtended actor maps, MutationEngine cache, BossPhaseRules squadCounterAt, SummonTactics nextDoorStep. SquadCommander is missing both area reset and table bounds.
- Suggested regression: many area transitions with unique group keys; inspect orders size and stale target IDs; corpse IDs 1..N in successive areas. Source audit only; no patch/build/game test.


### 103. Production session fork carries non-session HERMES roots; full-load reset misses PropThrottle and MobSkillCombat

- ProductionSession80.fork creates a fresh WorldState54/kernel but carries every prior root not classified as sessionRoot. `sessionRoot()` includes game.data, level.data, world.messages, and simulation.* only; `ai.hermes.*` roots are therefore carried by reference into the new session.
- Full-load installation calls SaveLoad117.hermesReset → HermesEncounter.reset, which resets Encounter, SquadCommander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, Nemesis live, Ecosystem and EcosystemExtended. It does **not** reset Hermes116.PropThrottle (`ai.hermes.propThrottle`) or MobSkillCombat (`ai.hermes.mobSkillCombat`).
- MobSkillCombat is map-node-bound. Its next `session(false)`/tick detects old map node mismatch and drops the root; exact registered-owner checks also prevent stale strike hits. This is self-clearing on first active frame/use, but stale actor references may be held until then.
- PropThrottle is not map-node-bound and remains carried. npcAt is weak-node keyed; squadAt is unqualified group key; factionAt is area-qualified. Backward game-time after new-game/load bypasses old cooldown via `time < last`, but loading a save whose game time is equal/later than the previous session can retain 2-unit squad and 4-unit faction propagation cooldowns for colliding keys. This is a small cross-session suppression risk, not memory/actor aliasing.
- New-game path: SessionWorld80.fork carries roots; MemorySystemHooks.onNewGame resetRuntimeState clears legacy/core memory and DynamicSpawnSystem session sets but does not call HermesEncounter.reset. First HermesEncounter.maintain after area start sees map-node mismatch and invokes reset(), clearing listed area roots; PropThrottle and MobSkillCombat remain outside that reset. MobSkillCombat clears on map mismatch at first tick/use; PropThrottle's time guards are the remaining cross-session throttle risk.
- Required test: load same/later game-time save after a previous session with active PropThrottle; immediate propagation should not be unexpectedly throttled. Explicitly reset PropThrottle on new-game/load or make throttle keys area/session-qualified. Source audit only; no patch/build/game test.


### 104. HermesAdaptation explicitly resets its carried root before restore, preventing prior-session profile leakage

- ProductionSession80.fork carries non-session roots such as `ai.hermes.adaptation` into the new session (pass103), but SaveLoad117.loadAdaptation always invokes HermesAdaptation.load, including when the saved section is null/empty.
- HermesAdaptation.load begins by `WorldRoots.set(ROOT, null)`, then decodes/validates and only installs a restored root when records exist. Therefore missing/empty/invalid optional adaptation section leaves adaptation empty rather than retaining profiles from the previous session.
- This closes a possible root-carryover concern for HermesAdaptation. PlayerPatterns is separately reset by hermesReset. PropThrottle remains the notable carried root not explicitly reset; MobSkillCombat self-clears on map mismatch.
- Required regression: load with absent, empty, malformed, and valid adaptation section after a session containing profiles; absent/empty/malformed must leave zero profiles, valid restores only saved cohorts. Source audit only; no patch/build/game test.


### 105. Arena S39 is a tactical-root reset simulation, not a full GameScreen/GameLevel area-transition contract test

- S39 triggers when room-1 enemies are cleared. It calls `HermesEncounter.reset()` (which resets Encounter, SquadCommander, CompanionTactics, SummonTactics, MutationEngine, BossPhaseRules, Nemesis live and Ecosystem roots), then separately resets BossPhaseRules/MutationEngine/Nemesis live redundantly, changes `CurrentLevel` to `arena_zone_room2`, and inserts room-2 actors into the same arena world.
- S39 does not execute production `GameScreen` transition ordering, `GameLevel.InitializeLevel`/WorldEntryRules50 level-entry resets, `GameLevelData.clearAll`, actor ID reset, per-area cache save/restore, follower reconstruction, map-node reuse/load, or `ModHooks.onLevelLoaded`/post-restore boundary. It also does not explicitly clear SquadKnowledge core dictionary through the production resetSquad callback or Hermes116.PropThrottle.
- Thus existing S39 validates combat continuity with selected tactical roots reset and persistent memory retained; it does not validate the lifecycle defects documented passes 88–103. Its result remains valid for its modeled scenario.
- Required next test layer: add a production-transition adapter/harness that invokes the exact level-entry reset contract, changes area ID while reusing GameMap node, resets area-local actor IDs, clears SquadKnowledge, restores cached actors, and checks every Hermes root's area/session policy. Source audit only; no patch/build/game test.


### 106. MobSkillCombat transient attacks can survive a production area transition and interact with Room-2 actors

- `MobSkillCombat` root is map-node-bound, but normal GameMap transitions reuse the same node (pass88). GameLevel entry does not reset this root, and `HermesEncounter.reset()` does not include MobSkillCombat. Therefore its session() check sees the same map node and does not discard old strike lists on transition.
- `tick()` owner-registration guards remove old `acting` and `airborne` strikes; exact `characterNode(id)==owner` identity protects against ID reuse. This mitigation does **not** cover all lingering types:
  - `Shape.TRIPLINE` continues calling `tripline()` while `now < release`, scanning current controller actors and applying slow to opponents in old coordinates.
  - `hazardElement` lingering zones remain until release and then `burst()` scans current actors; `burst()` does not require owner registration. `deathBurst()` creates a .75-game-time zone, so a transition during that interval can potentially apply elemental damage/slow/shred to actors in the new area if coordinates overlap and current map LOS/shape conditions pass.
  - `Shape.WOLF_WAVE` calls `HermesEncounter.wolfCall()` each tick before expiry. The caller node is old, but listener scan uses current level NPCs/current map geometry; eligible new-area listeners can potentially hear the stale wave at old coordinates.
  - Other lingering visuals/counters are mostly owner/target-bound and harmless, but list entries can retain old actor nodes until their release.
- This is a source-confirmed stale transient list plus conditional gameplay cross-area effects. `registered()` mitigation only applies to acting/airborne and selected WOLF_VOICE/Aegis paths, not generic lingering hazards/tripline/wave. Priority: add explicit area-generation/CurrentLevel binding to MobSkillCombat and clear all transient lists at transition, or validate every lingering effect's owner against current actor registry before it can affect actors.
- Required regression: start a TRIPLINE, deathBurst zone, and WOLF_WAVE near area-A coordinates; transition with overlapping coordinates before release; ensure no Room-B slow/damage/wolf listener effects. Source audit only; no patch/build/game test.


### 107. Ecosystem alert-decay cadence is session-rooted and not area-qualified

- HermesEcosystem stores one `nextDecayAt` float for the active runtime root. `tickAreaDecay(now)` returns while `now < nextDecayAt`; otherwise advances it by `DECAY_INTERVAL=30.0` and decays only the current area’s AreaMemory.
- Since the root survives normal transitions (pass88/99), the cadence is global to the current HERMES session/root, not per-area. Leaving a high-alert area shortly after a decay tick and entering another area can delay that area's first natural decay until the prior 30-unit window expires. Area alert itself is area-persistent; this is a cooldown scheduling effect, not alert data contamination.
- WorldSleep has a separate `onWorldSleep(hours,now)` path that iterates all stored areas and cools quiet distant areas; this does not reset nextDecayAt.
- Whether global cadence is intended for GC/performance throttling or decay fairness is unclear from source. Required test: area A tick at t=0, transition to B with alert and at t=10/29/30; verify desired decay cadence. If per-area semantics intended, store next-decay timestamp per area or reset timer on CurrentLevel change. Source audit only; no patch/build/game test.


### 108. Exact actor-ID cooldown durations in HermesEcosystemExtended

- `scarScanAt`: 4 game-time units before a scan; after discovering a scar, the actor gets 18 units. Key is observer runtime ID. Reused ID in a new area can suppress scar scan for the remainder of that cooldown; old scars themselves are fixed-ring entries with 45-unit expiry.
- `rallyCallAt`: 10 units keyed by survivor runtime ID. Reused ID can suppress a new area's survivor rally call.
- `ambushStageAt`: 14 units keyed by guard runtime ID. Reused ID can suppress doorway-ambush staging in a new area.
- All three tables are capped by clearing wholesale once size >128, but this is not an area reset. Game time is continuous, so cooldowns do not automatically invalidate on transition. Source audit only; no patch/build/game test.


### 109. SquadCommander stale order fields are consumed directly by live tactical branches

- Cross-area stale Order risk from pass95 is not limited to callouts: live consumers read `interceptorId`, `harassTargetId`, `vipId`, `rallyX/Y`, and `chokeX/Y` without an order-area/generation field.
- HermesEncounter branches use interceptor/harass IDs to decide whether this NPC is the interceptor, resolve healer via `LevelCore100.characterNode(harassTargetId)`, and use rally/choke coordinates in navigation (`NpcNavigation.follow`) after range/inside checks. CompanionTactics and CompanionTandemMatrix also compare self/enemy IDs against stale interceptor/harass/VIP IDs; SummonTactics consumes interceptor ID.
- Therefore, if a group-key collision reuses an order in a new area before its 1.6-unit replan deadline, runtime actor-ID reuse can make unrelated new actors satisfy role comparisons or resolve as healer, while stale rally/choke coordinates may be navigated if they pass current-map `inside` checks. These checks mitigate out-of-map coordinates but do not establish order provenance.
- Required regression: area A creates SCREEN_AND_KITE/SPLIT_AND_PRESS/HOLD_CHOKE order with IDs/coords; transition to B reusing group key and IDs; verify no new actor adopts old roles and no old coordinate is used. Source audit only; no patch/build/game test.


### 110. Same-area spawnerID=0 group collapse can contaminate casualty/evolution accounting

- Pass98 corrects cross-area SquadKnowledge persistence, but groupKey remains `f<primaryFaction>_s<spawnerID>`. Within one area, all unbound NPCs with the same primary faction and spawnerID=0 share one SquadKnowledge/SquadCommander group.
- Unbound origin classes include secondary event children, independent summons, reconstructed followers/other NPCs without marker link. They may have different spawn definitions, tactical intent and lifecycle, but shared observations/doctrine/threat/member/death sets.
- `registerMember` and `recordCasualty` aggregate integer runtime IDs in this shared group; death processing uses totalMembers/casualties to detect PATROL_WIPED. Unrelated same-faction actors can therefore inflate membership/casualties or produce group-level wipe/evolution accounting that does not correspond to a single patrol. Exact trigger requires observed death flow; this is a structural key collision.
- Required regression: two distinct same-faction spawnerID=0 origins in same area; register/death events independently; verify group knowledge and PATROL_WIPED do not merge unless intentionally designed. Suggested identity: origin class + stable spawn/definition identity or explicit group token, while preserving intentional event-child group relationships. Source audit only; no patch/build/game test.


### 111. MobSkillCombat contacts are actor-ID deduplicated, so stale tripline/wolf-wave contacts can also suppress new-area actors

- TRIPLINE and WOLF_WAVE carry `contacts` sets of integer runtime actor IDs. Normal level entry resets actor IDs (pass99), while the strike root remains because map node is reused (pass106). New-area actors can therefore reuse an ID already present in the old strike's contacts.
- `tripline()` checks current actors and current hostility/shape, then `contacts.add(id)`; if the ID is already present from area A, a new-area actor in area B can be skipped even if it physically crosses the stale wire. Conversely, actors with new IDs can still be slowed by old tripline.
- `wolfCall()` similarly uses the old wave contacts set while scanning current-area NPCs; reused IDs can suppress hearing, while non-colliding IDs can receive the stale call. Both effects are short-lived but have two-sided behavioral contamination.
- This is secondary to pass106's stale effect leak and supports a full area-generation reset of the MobSkillCombat root/lists, not merely filtering damage by owner. Source audit only; no patch/build/game test.


### 112. Consolidated area/session-root reset matrix after exact GameLevel entry audit

- **No production area-entry reset found** for these HERMES roots: HermesEncounter (Mind map prune every3), SquadCommander (orders/corpse IDs, no cap), CompanionTactics (VoiceState actor-ID map, no cap), SummonTactics (actor-ID cooldown map cap128), MutationEngine (group/family/rank cache cap128, 8-unit refresh), BossPhaseRules (weak actor phase map + group cooldown map cap128), HermesEcosystem (sector/corner/faction scan caches capped/cleared; global 30-unit decay timer), HermesEcosystemExtended (fixed 8-scar ring; actor-ID cooldown maps cap128), NemesisTactics live weak actor-node style map, MobSkillCombat transient strike lists, Hermes116 PropThrottle (weak actor map + group/faction throttle maps capped128).
- **Level-entry reset does occur** for shared legacy/core projections: MobIntro, CompanionBrain, PackBoard, Tactics112 GroupCoordination activePacks/lastUpdate, SquadKnowledge shared dictionary, CombatHistory; NewArea cleared and IDs reset. These resets are not a general WorldRoots reset.
- **Full load/new-game boundaries:** ProductionSession80 forks a fresh world/kernel but carries non-session roots; full-load Hermes reset explicitly clears most listed roots, but PropThrottle and MobSkillCombat are omitted (pass103). New-game reset uses session fork + MemorySystemHooks reset; first HermesEncounter maintain detects map-node mismatch and resets the listed roots, again omitting PropThrottle/MobSkillCombat.
- This matrix is the verified basis for a future narrow lifecycle fix: add area-generation/CurrentLevel-aware reset at the existing level-entry boundary, clearing area-runtime roots only; do not clear persistent AreaMemory/FactionMemory/Evolution/PlayerPatterns/HermesAdaptation. Source audit only; no patch/build/game test.
