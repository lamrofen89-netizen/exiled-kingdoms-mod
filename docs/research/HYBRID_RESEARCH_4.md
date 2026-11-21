# Hybrid Mod Research Journal — Volume 4

Continuation of the Hybrid-vs-active-mod audit. Volume 3 contains the recovered Hybrid archive inventory and broad feature-system research. This volume narrows the next implementation boundary: the active NPC AI extension points, consumable behavior, and the feasibility of integrating Hybrid tactical behavior without replacing the existing AI state machine.

## Scope and baselines

- Original audit Smali baseline: `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`. Latest available active Smali is `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`; only three Grimoire UI files and one debug helper changed, so this volume's AI/Nemesis/Blood Moon audit-critical files remain identical.
- Hybrid Smali: recovered Project Library `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Both archives were opened and inspected directly with Python. No source files were modified.
- This volume is a source-level integration audit only. No APK build or runtime test was performed.

## Active AI extension seam: MobBrain

The active archive contains `smali/net/fdgames/mod/MobBrain.smali`. It is already wired into the existing `PatrollerAI.update(I)V` control flow. The following methods exist:

| Method | Current implementation | Active call-site role |
|---|---|---|
| `onAggro(NPC, int)` | Calls `PassiveSchoolXP.onFuryAggro` | Invoked after the AI records a newly detected target |
| `onAttack(NPC, int)` | Empty | Invoked immediately before the NPC's attack action |
| `onCombatTick(NPC)` | Returns false | Invoked in combat; true short-circuits the normal combat AI branch |
| `onIdleTick(NPC)` | Returns false | Invoked in idle behavior; true short-circuits the normal idle AI branch |
| `onTargetLost(NPC)` | Calls `PassiveSchoolXP.onFuryTargetLost` | Invoked when the current target becomes invalid/lost |

The two-argument `onAttack` call occurs on both attack execution branches in the active PatrollerAI method. The combat and idle callbacks are boolean interception points: returning true causes the existing state-machine update to exit its ordinary branch. The current no-op false return preserves vanilla behavior.

### Integration interpretation

MobBrain is an existing extension seam, not a new discovery requiring invasive replacement of PatrollerAI. A future Hybrid-like tactical layer should first be prototyped behind these callbacks:

- Target selection, focus and tactical orders can be evaluated in `onCombatTick`.
- Non-combat regrouping, alarm propagation or retreat preparation can be evaluated in `onIdleTick`.
- Attack-triggered counters and tactical state can be updated in `onAttack`.
- Aggro and target-loss transitions can update per-NPC tactical state in the existing callbacks.

A callback should return true only when it has actually consumed the AI update and issued/maintained a valid action. Returning true without a movement/attack/state action would freeze the ordinary AI branch for that tick. This is an integration constraint inferred from the call-site control flow.

### AI subclass coverage: Patroller-only tactical scope confirmed (2026-11-20)

An archive-wide subclass census was run against both active and Hybrid Smali:

- Both versions have exactly four direct subclasses of AI: PatrollerAI, CivilianAI, IdleAI and CompanionAI.
- Active NPC.y0() selects those classes from the Spawn AI type strings; the active NPC respawn/reinitialization path also constructs PatrollerAI.
- In Hybrid, every call to MobAbilities.onFightTick, MobAbilities.combatTick and MobTactics.tick is inside PatrollerAI.update(I)V. No callsite was found in CivilianAI, IdleAI or CompanionAI.
- In active, the MobBrain combat/idle/aggro/attack/target-loss callbacks are likewise wired only through PatrollerAI.update(I)V.

**Disposition:** the fact that MobBrain callbacks do not run for CivilianAI, IdleAI and CompanionAI is not a missing Hybrid parity path. Hybrid's tactical layer is also PatrollerAI-only. Do not add the tactical callbacks to the other AI subclasses unless a separate design explicitly expands their behavior.

### AISkillUsage parity and combat action order (2026-11-20)

The active and Hybrid AISkillUsage classes are not interchangeable. The callsites and skill-ID sets were compared directly.

| Active method | Active skill IDs observed | Hybrid counterpart | Hybrid skill IDs observed |
|---|---|---|---|
| a(NPC) | flurry, rapid_fire, disintegrate, heal_wounds, reincornation, holy_shield, arbenos_might, lesser_summoning, fire_mastery, ice_mastery, earth_mastery, ice_storm, lightning_bolt, fireball, spiritualism, flash_and_bones, war_spirit, spirit_golem, bone_dance, stab | useBeforeAttack + wizardBeforeAttack | flurry, rapid_fire, heal_wounds, holy_shield, arbenos_might, stab, charge, mage_armor, lesser_summoning, fire_mastery, ice_mastery, earth_mastery, fireball, ice_storm, disintegrate, lightning_bolt |
| b(NPC) | holy_shield, kick, whirlwind, bash, resilience | useInMeleeRange | bash, kick, whirlwind, lightning_bolt, holy_shield, resilience |
| c(NPC) | heal_wounds | useWhileIdle | heal_wounds, mage_armor |

Important differences:
- Active a(NPC) includes several skills not present in the Hybrid method sets: reincornation, spiritualism, flash_and_bones, war_spirit, spirit_golem and bone_dance. Preserve these active behaviors.
- Hybrid includes charge and mage_armor in its AI skill routines; neither appears in the active AISkillUsage method string sets.
- Hybrid places lightning_bolt in useInMeleeRange; active places it in a(NPC), before MobBrain.onCombatTick.
- Hybrid has explicit helper methods canCast, chance, ready, currentTarget and wizardBeforeAttack. Active has a smaller, differently structured helper set. Similar skill IDs do not prove identical readiness/chance conditions.

Combat order also differs:
- Active PatrollerAI combat branch: AIWrapper.tryUseConsumableWithCooldown -> target validation -> conditional AISkillUsage.a(NPC) -> MobBrain.onCombatTick -> conditional AISkillUsage.b(NPC) -> normal attack/movement.
- Active CompanionAI has the corresponding a/b calls and c(NPC) during idle.
- Hybrid PatrollerAI: MobAbilities.onFightTick -> PatrollerAI.tactics -> MobAbilities.combatTick -> MobTactics.tick -> AISkillUsage.useBeforeAttack -> normal combat path -> AISkillUsage.useInMeleeRange.
- Hybrid CompanionAI calls useBeforeAttack, useInMeleeRange and useWhileIdle in its corresponding phases.

Thus active MobBrain.onCombatTick sits between two active skill-use phases, while Hybrid's tactical layer runs before both Hybrid AISkillUsage phases. A MobBrain action that returns true can stop the remainder of the active combat branch, but cannot undo a skill already activated by AISkillUsage.a(NPC).

The active AIWrapper potion call occurs before target validation and remains the sole consumable owner under the project decision to disable Hybrid's potion branch. Do not copy Hybrid AISkillUsage over the active class or silently reorder the active skills. If a future tactical action must preempt skill use, that requires a separately approved pre-skill seam/order design.

### MobTactics movement primitives: active pathfinding APIs already exist (2026-11-20)

Hybrid MobTactics.tick uses these combat movement actions after its data/tactic checks:
- flee/retreat for Coward or Coward-quirked mobs;
- ranged focus change to the weakest reachable enemy;
- kite away from a nearby target;
- sprint after a prolonged unreachable-target condition;
- flank/surround positioning for Flanker mobs;
- a WorldAnswer call-help action before the movement decisions.

The direct potion-heal/cooldown branch at the start of tick is excluded by the project decision; AIWrapper remains authoritative.

The movement plumbing is already present in active:
- Hybrid NPC.moveTowards(Coords, targetId) has an active same-descriptor counterpart NPC.a(Coords, int)V. The active method uses the current GameMap path-clear check and active AStarPathFinder/Path objects. Its implementation is not byte-identical to Hybrid, so preserve the active body and call it rather than copying Hybrid's method.
- Active AI.retarget(int), NPC.stopMoving(), NPC.isBusy(), NPC.playEncounterAnimation(float), GameMap Manhattan-distance/path-clear methods and AStarPathFinder are present.
- Hybrid MobTactics.safeMove calls moveTowards, then coordinates detectedEnemyID, AI state AGGRESSIVE and AI.retarget(targetId). Those state/target updates can be implemented in a helper without replacing the active pathfinder.

What is not a pre-existing active primitive:
- Hybrid-specific coordinate selection in awayFrom, surroundSpot, weakestEnemy, reachable and walkable.
- The tactical state/cooldown record in MobAbilities.Mob (fleeUntil, fleeReadyAt, kiteUntil, sprintReadyAt, focusCheckAt, lastMoveOrder and related flags).
- Family/tier/quirk decisions that choose which tactic is allowed.
- WorldAnswer.callHelp behavior; the active WorldAnswer class is only a presentation stub.

**Disposition:** there is no need to port a new movement/pathfinding engine. A future tactical helper can reuse active NPC.a(Coords,int) and AI.retarget(int), but the coordinate-selection algorithms and the MobAbilities/MobQuirks decision model remain missing dependencies. Do not modify active movement methods during research.

## Active consumable AI: behavior that must remain intact

The active archive contains `mod/AIWrapper.smali`, connected at two points:

1. `NPC.<init>(Spawn)` parses the Spawn's `consumables` configuration into `NPC.battleConsumables`.
2. `PatrollerAI.update(I)V` invokes `AIWrapper.tryUseConsumableWithCooldown(NPC)` at the start of the combat-target branch, before the normal target/action decisions.

The wrapper:
- uses per-NPC `lastConsumableUseTime`;
- enforces a 3-second cooldown;
- reads configured item IDs and quantities from the NPC's `battleConsumables` map;
- checks current HP/mana and selects among configured potion IDs;
- applies the corresponding heal/mana restoration;
- decrements the stored quantity and removes the entry when exhausted;
- records the use in the game log.

This is an actual item-backed consumable system. It is not equivalent to Hybrid `MobTactics.tick()` potion behavior, which uses a per-mob one-time flag and a one-second animation delay before directly healing 30% max HP without consuming a configured inventory item.

**Compatibility rule:** Hybrid's direct-heal potion branch is explicitly disabled for our port. Replace it with AIWrapper's configured, quantity-backed consumable behavior. Do not make MobBrain consume the same action opportunity twice. Any future tactical action arbitration must preserve AIWrapper's current invocation and cooldown semantics.

## Explicit design decision: disable Hybrid MobTactics potion

**USER DECISION — REQUIRED FOR IMPLEMENTATION**

- Do not port or activate the Hybrid potion behavior implemented in `MobTactics.tick()`.
- Specifically, disable/omit the Hybrid one-time potion branch that waits for its animation and then directly restores 30% of max HP without consuming a configured inventory item.
- Replace that behavior with the active mod's existing `AIWrapper` consumable mechanism: configured consumable IDs and quantities, HP/mana threshold selection, quantity decrement/removal, game-log entry, and the existing 3-second per-NPC cooldown.
- `AIWrapper` remains the authoritative owner of enemy potion use. Do not run both systems for the same NPC/action and do not grant free Hybrid healing in parallel.
- Hybrid tactical behavior may still be studied and selectively ported, but any potion-related tactical branch must defer to `AIWrapper` or be removed.

This is an explicit project requirement, not merely an integration suggestion. It supersedes any earlier proposal to preserve Hybrid's direct-heal potion branch.

## Hybrid PatrollerAI integration pattern

Hybrid `PatrollerAI.update(I)V` contains a sequence absent from the active baseline:

1. `MobAbilities.onFightTick(NPC)`.
2. Hybrid tactical-profile processing through `PatrollerAI.tactics(NPC)`.
3. `MobAbilities.combatTick(NPC, target)`.
4. `MobTactics.tick(NPC, AI, target)`.
5. Only if none of those consumes the update does the normal skill/attack/movement logic continue.

The Hybrid implementation wraps portions of this extension sequence in RuntimeException guards so a tactical helper failure does not necessarily prevent the base AI branch from continuing. This is evidence of the integration order in Hybrid, not a recommendation to copy its exception handling blindly.

The active AI has its own custom extensions already, including MobBrain and AIWrapper. The safe adaptation is to map individual behaviors to the active callbacks and preserve the original action order, not to replace the active PatrollerAI with Hybrid's version.

## Nemesis lifecycle audit: Hybrid source and active integration boundary

### Hybrid Nemesis state model

Hybrid `Rules/Nemesis.smali` stores its persistent state through `Settings.getGlobalVariable/setGlobalVariable`. The key namespace is player-specific: it hashes the player's `randomSkillSeed` together with the player name and prefixes the values with `NEM_<hash>_`. This prevents different player characters from sharing the same Nemesis progression in the same settings store.

Persistent values used by the implementation include:
- `id`: index of the selected Champion spawn ID;
- `rank`: Nemesis rank, clamped to 1..5;
- `adapt`: the damage-type ordinal learned from the previous encounter;
- `kills`, `fled`, `escaped`, `slain`: progression counters;
- `move`: hash of the learned Champion move key;
- `next`: next eligible in-game time for an ambush.

The Champion selection order is derived from `MobQuirks.CHAMPIONS.keySet()`, converted to an array and sorted lexicographically. The Nemesis stores the selected entry by its 1-based position in this sorted list, not by a direct saved string.

### Promotion and rank progression

`remember(NPC, Mob, boolean)` only accepts a valid Champion NPC whose spawn ID is present in the sorted Champion list. If there is no current Nemesis, the selected Champion becomes rank 1 and the progression counters are initialized. If a Nemesis already exists, rank increases by one up to 5.

The method records the most damaging type in the Champion's `dmgByType` array as the adaptation type, remembers the mob's `readKey` hash when present, schedules the next opportunity at current game time + 300, and persists the values. The boolean argument distinguishes the hero-killed and hero-fled counters in this routine.

`setUp(NPC, Mob)` marks the matching spawn as a Champion/Nemesis, applies the Champion's configured two quirks, assigns the current Nemesis rank, grants the first N entries from `MobQuirks.NEMESIS_LEARNS`, increases its HP percentage by 15 points per rank (with a minimum base of 25), and attempts to raise its level based on player level, spawn max level and Nemesis rank.

The adaptation defense hook returns -0.4 for the learned damage type, i.e. a 40% reduction in that type's damage in the consuming MobAbilities calculation. Hit recording only accumulates positive HP damage from the Player or a companion and updates the Champion's engagement timestamp.

### Hero death, retreat and Nemesis death

- On hero death, Hybrid first resolves the last attacker actor ID. If that actor is not a Champion, it searches for the most recently engaged living Champion within 10 in-game seconds and Manhattan distance 900. The selected Champion is passed to `remember(..., true)`.
- On leaving an area, Hybrid searches for a living Champion engaged within 8 in-game seconds and distance 700. It is only recorded as a retreat if the Champion retains at least 25% HP and its HP percentage is higher than the hero's. It is passed to `remember(..., false)`.
- The separate `escaped(NPC, Mob)` path handles Champion desertion. It can establish a new Nemesis or raise the current Nemesis rank, increments the escaped counter, stores the learned move hash, schedules another attempt after 300 game-time units, persists, and writes a log entry.
- When the selected Nemesis dies, `onDeath(NPC)` clears the active Nemesis identity/rank/adaptation/counters, increments `slain`, and persists. If the Player exists, reward gold is `rank * 400 + (kills + fled) * 150`; trophy item ID is `0x2288`. The death is announced and logged.

### Ambush scheduling

`Nemesis.tick()` is called from Hybrid Player update. It also pumps MobIntro and DungeonTrials. When the current area changes, it calls `onAreaEntered()`. If a Nemesis is active, Nemesis intros are enabled and the `next` game-time gate has elapsed, area entry has a 35% roll to schedule an ambush 4..10 in-game time units later. The pending ambush is cancelled if the player changes area before it fires; it is also deferred while the game is paused.

The ambush routine requires a live Player, valid Nemesis Spawn, at least one living hostile NPC on the current map, no living instance of the Nemesis spawn already present, and a free unblocked tile. It creates the NPC from a copy of the Spawn, tags it `nemesis`, places it, adds it to GameLevel, resets/creates its AI, makes it visible and sets the Player as its detected enemy. It then applies a 600-unit cooldown and displays a Nemesis taunt/introduction. The spawn position search tests points around the Player at radii 140..260 pixels.

### Active archive comparison

The active archive does not contain the Hybrid `Rules/Nemesis`, `MobAbilities` or `MobQuirks` implementations. The relevant active lifecycle methods are obfuscated but directly inspected:

- Active `Player.E()V` is the Player death handler corresponding to Hybrid `Player.die()V`. It performs game-over/save/achievement handling and calls the base death method, but it has no Nemesis callback and no `lastAttackerId` field.
- Active `Player.a(Damage, int, boolean, int)` receives the damage source actor ID as its second argument and delegates to Character damage handling. The active Player class has no persistent last-attacker field. A future Nemesis port would need to capture a validated source ID before the Player death handler, while treating source ID 0/environmental damage as unresolved rather than attributing it to an actor.
- Active `NPC.E()V` is the NPC death/reward handler. It first handles regeneration/immortality/companion exceptions, then enters the actual death path, requests the AI dead state, clears conversation state, and performs loot, rewards, faction changes, respawn and on-die action handling. It does not call `MobBrain` or a Nemesis/death extension.
- Active `Character.a(Damage, int, boolean, int)` invokes `MapActor.E()V` in two terminal damage branches. This is a virtual call, so an NPC victim dispatches to `NPC.E()V`, while the Player's own death override dispatches to `Player.E()V`.
- Hybrid `NPC.die()V` calls `MobTactics.onDeath(Character)` after confirming the actual death path and before its reward processing. That callback invokes `Nemesis.onDeath(NPC)` among other death effects.

### Integration interpretation

- Active `NPC.E()V` is the narrow candidate hook for an eventual `MobBrain.onNpcDeath(NPC)` or separate helper call. It must be placed only after the early regeneration/immortality/companion recovery branches, so a recoverable NPC is not treated as killed.
- Active Player damage handling is the candidate point to record the latest valid attacker ID; active `Player.E()V` is the later point to process hero death. These two hooks must be coordinated, and the stored attacker must be cleared after use/level reset to avoid stale attribution.
- The normal Character damage route guards the ordinary terminal death call with `MapActor.N()Z`, and NPC.E removes a Party member before the actual death completes; after state `e`, the normal second branch will not call it again. However, NPC.E itself has no entry guard, so any future direct/script invocation could repeat its pre-super reward side effects. Keep a new Nemesis callback idempotent even though the inspected ordinary damage path is one-shot.
- Nemesis is not a self-contained feature: its Champion eligibility, damage history, family/quirk learning and ambush presentation depend on MobQuirks, MobAbilities, MobIntro and Champion data. A staged port should first implement a reduced, active-compatible Nemesis state machine only after the MobRuntime/Champion data model is defined.

### CONFIRMED
- Hybrid Nemesis progression is stored in player-specific global settings keys.
- Champion ordering is lexicographically sorted from the Champion map's keys.
- Hero death, hero retreat, Champion desertion and Nemesis death are distinct state transitions.
- Nemesis rank is capped at 5; rank affects learned quirks, HP and level.
- Nemesis ambushes are area-entry/time-gated and use a delayed spawn.
- Active area-exit counterpart is mapped: `Player.a(F)V` is the active Player update method. Its external-area transition branch checks `tempTransition` and `TransitionTime`, then assigns `GameData.NewArea` and clears the pending transition. This is the narrow candidate hook for the Nemesis retreat callback, immediately before the area transition is committed. Same-area teleports are handled by a separate branch and should not count as leaving the area.
- Active Player death handler is `Player.E()V`; active NPC death/reward handler is `NPC.E()V`.
- Active Player damage override receives the source actor ID as its second parameter.
- Active NPC death handler has no existing MobBrain/Nemesis death callback.

### UNRESOLVED
- Runtime confirmation of the mapped lethal-damage routes and their death-handler ordering.
- Runtime validity of Projectile/Trap/MapEffect owner IDs, plus whether ScriptedAction's GameHUD-derived sender is the actual action owner in every UI context.
- Champion content is absent from active bestiary, active world spawn tables and active sprite archive. Any future roster would require reviewed Spawn/sprite/table additions; whether a reduced Champion registry can avoid the full MobAbilities/MobQuirks runtime remains an architecture question.
- Exact save/load lifecycle timing for player-specific Nemesis keys in the active mod.

## Nemesis follow-up: active lethal-damage dispatch coverage (2026-11-20)

This pass rechecks the latest active Smali archive `smali(20261119-083834).zip` (SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`) and the recovered Hybrid Smali archive. Python was used for archive-wide callsite and field-write scans. This remains source research only.

### Ordinary lethal damage path: confirmed

Active `Character.a(Damage, int, boolean, int)V` is the common damage-resolution method. It has two terminal virtual calls to `MapActor.E()V` (active Character.smali lines 11092 and 11534). The virtual dispatch means:
- Player victims reach `Player.E()V`.
- NPC victims reach `NPC.E()V`.

An archive-wide exact-reference scan found no direct call to `NPC.E()V` from another class. The only explicit `MapActor.E()V` callsites are the two in Character damage handling plus the `invoke-super` calls inside NPC and Player overrides.

The direct callsite census for `Character.a(Damage, int, boolean, int)V` found 13 references:
- NPC and Player overrides delegating to the base damage method;
- MapEffect damage;
- four internal Character damage routes;
- six ScriptedAction damage routes.

The ordinary GameObject HIT message path also reaches the same Character damage method through the target's message handler. Therefore projectile, trap and ordinary skill HIT damage do not need separate Nemesis death hooks if they use that normal message route. MapEffect and ScriptedAction damage also converge on the same damage resolver.

### NPC recovery branches and actual death ordering

Active `NPC.E()V` has explicit early exits:
- `companionSpawn == true`;
- regeneration is active and the stored received DamageData passes the method's regeneration condition;
- the `immortal` attribute is present.

Those branches set MapActor state `j`, request the AI recovery/dead state and play `RECOVER`, then return before ordinary reward processing. A future Nemesis death callback must be after these branches, not at the method entry.

For the actual death branch:
1. A Party member is removed from Party bookkeeping when `NPC.P()Z` returns true. That predicate requires an AI instance whose `AI.b()Z` is true and a matching Spawn ID + tag in Party.
2. The NPC AI is moved to its terminal state and its conversation tag is cleared.
3. Existing reward, loot, XP, quest, faction and on-die processing runs.
4. At the end, `NPC.E()` calls `MapActor.E()`; the base method changes the actor to state `e` only if `MapActor.N()Z` is false.

Hybrid's `NPC.die()` calls `MobTactics.onDeath(Character)` after its recovery/immortality checks and AI/conversation cleanup, but before the reward branch. The closest active semantic insertion point, if this feature is ever authorized, is therefore inside the actual `NPC.E()` branch after the recovery exits and before its reward/loot/XP processing. This is a mapping only; no hook was added.

### State-e setter is not a standalone Nemesis death callback

The active `MapActor.a(ActorState)V` setter has an existing project hook:
`PassiveSchoolXP.onFuryNpcDeathObserved(NPC)`, called whenever an NPC is assigned state `e`.

However, an archive-wide scan of direct state-`e` assignments found two non-standard paths outside the ordinary NPC death handler:
- `NPC.a(F)V` can set state `e` for a Party member in state `b` whose HP is zero.
- `GameScreen` transition initialization can set state `e` for the current Party companion when the Player death flag is set and the companion has zero HP.

Both are Party-companion paths, not evidence of a hostile NPC scripted-kill bypass. ScriptedAction's separate direct state assignment found in this scan uses state `j`, not `e`.

Thus the state setter is a broad actor-state observation seam, not automatically equivalent to Hybrid's confirmed actual-NPC-death callback. A future Nemesis hook must filter non-hostile/Party NPCs and avoid treating recovery state `j` as a kill.

### Blood Contract direct-HP-cost edge case checked

The active rules row for `blood_contract` is in `rules/skills_advanced2.txt`; its NPC field is `N`. The description says “Requires minimum 60 HP”, but that phrase is descriptive text, not a separate numeric rules column.

The active SkillButton code provides the actual guard:
- It computes the cost as max HP divided by 10, 6 or 4, according to skill level.
- It reads current HP and only calls `Character.c("blood_contract")` when current HP is strictly greater than that cost.
- `SkillActions.apply_blood_contract(Character, int)V` then adds exactly that max-HP-derived cost to `missingHP` and spends mana.

The method itself does not repeat the HP guard, but the archive-wide `Character.a(String,float)Z` callsite scan found only the SkillButton callers and the thin `Character.c(String)Z` wrapper. The only direct ScriptedAction assignment to `Character.spell_id` found in the archive is `detect`, not `blood_contract`. The rules row also marks the skill as unavailable to NPCs.

**Disposition:** the normal Player skill-button route cannot reduce HP to zero with Blood Contract because the precondition is current HP > cost. No known NPC/script route to Blood Contract was found. The earlier possible-lethal bypass is therefore not confirmed for the active archive. This remains a source-level conclusion, not a runtime test.

### Player-death source attribution: producer-specific limits

The active Player override `Player.a(Damage, senderId, critical, flags)` passes the same sender ID through to the shared Character damage resolver. The producer audit in Volume 2 supplies these constraints:

| Producer | Sender reaching the damage resolver | Nemesis attribution consequence |
|---|---|---|
| Projectile type b/c | Resolved projectile owner object | Owner ID can identify the attacker when resolution succeeds |
| Projectile type d | Owner ID passed to AreaEffects | Downstream explosion attribution is not fully traced |
| Trap with positive owner_id | Resolved owner object | Owner and triggering actor are distinct |
| Trap without positive owner_id | Trap object itself | Sender ID identifies the trap, not necessarily the attacker |
| MapEffect with positive, resolvable owner | Resolved owner object | Potential owner attribution; owner assignment semantics still need verification |
| Ownerless/unresolved MapEffect | Direct Damage call with sender ID 0 | No valid actor attribution; do not turn zero into an attacker |
| HIT proc-generated Damage | Original enclosing HIT sender ID | Source ID survives primary-to-proc damage dispatch |
| Six ScriptedAction direct Damage branches | Actor ID obtained from GameHUD CharacterWindow context | Not guaranteed to be Player; companion-grimoire context can make the active companion the owner |

Current active GameHUD `m()` resolves through CharacterWindow `j()`. The latter returns the active companion while the companion grimoire is open; otherwise it returns the Player when the window is hidden, or the currently represented Character when visible. Therefore the ScriptedAction source ID is context-dependent and must not be assumed to mean the Player.

A future Nemesis death handler should accept a sender as a direct attacker only after resolving it to a valid Character/NPC and checking the source category. Trap objects, non-Character MapSprite relays and source ID 0 must not be blindly treated as Champion attackers. Hybrid's fallback search for a recently engaged living Champion remains relevant when no valid Champion attacker can be established.

### AreaEffects, Trap and MapEffect owner propagation follow-up

The remaining Projectile type-d / AreaEffects path was traced in the current active archive:

- Projectile type d passes its `owner_id` into `AreaEffects.b(x, y, ownerId, explosionID)`.
- All three active `MapEffectEntity` constructor callsites were found: two in `Character.z0()` pass the casting Character's `uniqueID`; the AreaEffects helper passes its owner ID parameter.
- `MapEffectEntity` copies that value into `caster_id`, then passes it into `MapEffect.owner_id`.
- During damage, MapEffect resolves positive `owner_id` with `GameLevel.d(owner_id)`. If a MapSprite resolves, it sends HIT through that object. If the owner ID is non-positive or cannot be resolved, it calls `Character.a(Damage, 0, false, 0)` directly. Thus Projectile type d preserves its owner through the explosion when resolution succeeds; the fallback is explicitly unattributed sender ID 0.

Trap owner propagation is also mapped:
- The only non-deserialization Trap constructor callsite is the SkillButton Trap Master branch. It passes the placing Character's `GameObject.m()` ID into the Trap constructor's owner-ID parameter.
- At trigger time, Trap resolves positive owner ID and sends HIT through that owner object. If the positive ID cannot be resolved, it logs a warning and applies no damage. If owner ID is non-positive, the Trap instance itself sends HIT.
- The triggering actor ID is passed separately as the HIT target. It is not the owner ID.

ScriptedAction source context is also confirmed at the callsite level:
- Its six direct Damage branches obtain the sender ID from `GameHUD.m()`, which resolves through CharacterWindow `j()`.
- CharacterWindow `j()` returns the active companion while the companion grimoire is open; otherwise it returns the Player when the window is hidden, or the currently represented Character when the window is visible.
- Therefore this source ID is UI-context-dependent, not guaranteed to be the Player or the actual hostile attacker. Keep the resolved sender category and target separate.

For every producer, `GameLevel.d(id)` only establishes a MapSprite. A Nemesis attacker candidate must additionally resolve as a Character/NPC; a Trap, MapEffectEntity or other non-Character MapSprite is not itself a Champion.



### CONFIRMED

- Ordinary Character damage resolution has two virtual death dispatch points; NPC and Player subclasses receive their respective overrides.
- No direct external `NPC.E()` callsite was found in the active archive.
- GameObject HIT, MapEffect and ScriptedAction damage routes converge on the common Character damage resolver.
- NPC recovery/immortal/companionSpawn exits happen before ordinary rewards.
- Hybrid's MobTactics death callback is before rewards; the matching active insertion region is inside the actual NPC death branch, after early exits and before reward processing.
- Existing `MapActor.a(ActorState)V` calls `PassiveSchoolXP.onFuryNpcDeathObserved` on NPC state-`e` transitions.
- The two non-standard state-`e` writes found are Party-companion paths.
- Blood Contract's normal UI path checks current HP > calculated cost before casting; no NPC/script cast route was found.
- Projectile, Trap, MapEffect and proc source-ID behavior is constrained by the Volume 2 attribution audit; sender ID 0 is explicitly possible.

### UNRESOLVED

- Runtime validity of owner IDs for projectiles, traps and MapEffects at the moment a lethal hit is applied.
- Whether every ScriptedAction context that obtains its sender from GameHUD represents the actual actor responsible for the item action.
- Whether any external script or native path outside the enumerated code can invoke the private Blood Contract cost routine or directly mutate HP in an uninspected way.
- Whether the active save/load timing for player-specific Nemesis keys is safe at every death/area transition.
- Runtime confirmation of the above source-level paths has not been performed.

## Nemesis follow-up: Champion roster and world-data dependency (2026-11-20)

This pass compares the Hybrid `MobQuirks.CHAMPIONS` registry against the current active rules/world archives. Python parsed the Hybrid static initializer, active and Hybrid `bestiary.txt`/`bestiary_names.txt`, and both world spawn-table directories.

### Hybrid Champion registry

- `MobQuirks.CHAMPIONS` contains 29 Spawn-ID keys.
- Each map value is a pair of two quirk IDs. `MobQuirks.isChampion(spawnId)` is a direct `CHAMPIONS.containsKey(spawnId)` test.
- `MobQuirks.setUp(NPC, Mob, ...)` checks the NPC's `spawn_id`; for a registered Champion it sets `Mob.champion = true`, copies the two quirk IDs, adds 25 to the Mob's `hpPercent`, and may apply a third quirk from the separate `THIRD` map.
- The registry is therefore not just a generic Champion flag: it is bound to concrete Spawn IDs and to the Hybrid `MobAbilities.Mob` object.

### The 29 Champion Spawn IDs are absent from active content data

The 29 Hybrid Champion Spawn IDs were checked against active `rules(8).zip` and `world(6).zip`:

- All 29 IDs exist in the Hybrid bestiary.
- None of the 29 IDs exists in the active bestiary.
- All 29 IDs are referenced by one or more Hybrid `world/spawntables/*.txt` files.
- None of the 29 IDs is referenced by any active `world/spawntables/*.txt` file.
- Each Hybrid Champion bestiary row uses a custom `champ_*` sprite key; none of those sprite keys is referenced by an active bestiary row.

This is a content dependency, not merely an absent Java/Smali class. The active game cannot resolve these Hybrid Champion Spawn IDs through its current rules table, and its current world spawn tables do not request them.

Latest available active asset snapshots were materialized and checked: `sprites.zip` (SHA-256 `25fdb2a9b470210137eab3e2bf1958ecb941ac67c91402c5800da7351304e6e9`) contains no PNG for any of the 29 `champ_*` sprite keys. Active `GameAssets.b(String)` checks for `data/sprites/<name>.png`, so these custom sprite files are absent from the inspected active sprite archive. The Hybrid-side sprite archive was not supplied, so the source images themselves are not available for a direct transfer comparison.

### Random direct Champion conversion is narrowly scoped

Hybrid `MonsterSpawn` calls `MobQuirks.directChampion(spawnId, playerLevel)` only when `MobAbilities.autoTag(tag)` succeeds and a Player exists.

The `MobQuirks.DIRECT` table contains exactly two conversion rows, both for base Spawn ID `batrax`:
- `batrax` to `batrax_warlord`, Player level 6–19.
- `batrax` to `batrax_tidecaller`, Player level 7–18.

The method rolls from 1 to 100 and proceeds only on result 1, then filters the direct rows by base Spawn ID and Player level, verifies that the Champion Spawn resolves through Hybrid Rules, and chooses randomly among eligible results. This is a nominal 1% conversion path, not a general transformation for all Champion types.

The other Champion IDs are supplied through Hybrid world spawn tables, rather than this two-row direct-conversion list.

### Active-vs-Hybrid compatibility consequence

The Champion roster cannot be enabled in the active version by copying only `MobQuirks.CHAMPIONS` or adding a death callback. At minimum, a future content integration would have to account for:
- 29 missing Spawn records and their localized bestiary names;
- the custom sprite references and their actual asset availability;
- the Hybrid world spawn-table entries that place these Champions;
- the Hybrid runtime coupling between Champion setup and `MobAbilities.Mob`.

Do not replace active world spawn tables wholesale. Their contents are version-specific and were not established as interchangeable by this audit. Any eventual integration would need a separately reviewed, minimal content delta.

### CONFIRMED

- Hybrid has 29 hardcoded Champion Spawn IDs in `MobQuirks.CHAMPIONS`.
- All 29 are absent from active bestiary and active world spawn tables, but present in Hybrid bestiary and Hybrid world spawn tables.
- All 29 Hybrid Champion records reference custom `champ_*` sprite keys.
- Hybrid direct random Champion conversion is limited to two Batrax variants and a Player-level window.
- Champion setup is coupled to Hybrid `MobAbilities.Mob`, not just the Spawn ID registry.

### UNRESOLVED

- The 29 custom Champion sprite files are absent from the inspected active `sprites.zip`; whether they can be recovered from another Hybrid asset source remains open.
- Whether any active Spawn IDs or named NPCs are intended equivalents of specific Hybrid Champions. Similar display names or creature families are not sufficient evidence for a one-to-one mapping.
- Which Hybrid world spawn-table entries are safe to add individually without changing intended active encounter balance.
- Whether Nemesis can use a minimal Spawn-ID Champion registry independent of the full MobAbilities/MobQuirks runtime; this is a future architecture question, not a confirmed port design.

## Blood Moon audit: timing, effects and active port boundaries

### Hybrid schedule

Hybrid `Rules/BloodMoon.smali` defines a five-day cycle. The day length is 1080 game-time units, with 45 units per in-game hour. Blood Moon is active from 21:00 through 04:59 on the fifth day of each cycle. The 00:00..04:59 portion is attributed to the preceding in-game day, so the event is one continuous night rather than splitting at midnight.

The event is active only when the current map's `GameMap.outdoor` flag is true. Indoor maps do not receive the Blood Moon combat, XP or ambient effects.

### Gameplay effects

- Enemy damage multiplier: 1.25.
- XP multiplier: 1.5, rounded to the nearest integer by `adjustXp`.
- Kill drops: Blood Shards, item ID `0x22A6`, subject to race and level rules.
- Event announcement: checks once per accumulated second and announces rise/fall only when the active state changes.
- Ambient colors: `ambient(hour)` returns four RGBA-like float values for selected night hours; the Hybrid renderer feeds these to LibGDX `RayHandler.setAmbientLight(FFFF)`.

The damage multiplier is applied during Hybrid `CharacterSheet.createDamage(...)`. The code compares the attacking CharacterSheet against the Player's sheet and multiplies damage by 1.25 when they differ. This is not strictly a faction/hostility check: a companion's sheet also differs from the Player's, so the source code's condition can include companion attacks. This is a source-level observation, not an assumption about intended design.

XP is adjusted in Hybrid `NPC.die()` after the base XP calculation and the respawn penalty, before awarding experience to the Player.

### Blood Shard drop rules

The kill handler ignores null arguments, summoned NPCs and kills outside an active Blood Moon. It also requires the killed NPC's level + 4 to be at least the Player's level.

`shardsFor(race, level)` then applies:
- Null race, `MONSTER_WEAK`, `NPC`, and levels below 10: 0.
- `BOSS`: 5 shards.
- `MINIBOSS`: 3 shards.
- `MONSTER_STRONG` at level 10+: 2 shards on a 60% roll, otherwise 1.
- Other eligible races require level 12+ and have a 25% chance to drop 1 shard.

The shard items are created as a loot list and dropped at the NPC's coordinates.

### Active archive comparison

- Active `GameData` retains the `gameTime:D` field. Its obfuscated getters `q()D` and `s()F` return the double and float game-time values respectively. The underlying clock field therefore exists; the five-day schedule can be calculated without adding a second clock.
- Active `GameMap.outdoor` is present, so the outdoor-only condition has a direct data counterpart.
- Active `CharacterSheet.a(FIZZ)DamageData` is the current damage-construction method inspected for this comparison. It contains the active mod's current damage modifiers and hooks, but no BloodMoon multiplier.
- Active `Player.update(F)` has no BloodMoon tick/announcement call.
- Active NPC death/reward handler `NPC.E()V` has no BloodMoon XP adjustment or shard-drop call.
- The active archive has no `BloodMoon` class, but it does contain an obfuscated RayHandler and the real GameLevelRenderer. `smali/c/f.smali` has source `RayHandler.java`; its `a(FFFF)V` method writes the ambient Color field. `smali/e/a/a/a.smali` has source `GameLevelRenderer.java`; its `a(F)V` method selects ambient colors and calls that setter. The named `net/fdgames/Render/GameLevelRenderer.smali` is only a small stub, not the active renderer.

### Integration interpretation

- Blood Moon's schedule and outdoor gate are comparatively independent and can be implemented in a new helper using the existing game clock and map flag.
- Damage multiplier candidate is active `CharacterSheet.a(FIZZ)DamageData`. Base kill-XP multiplier candidate is active `NPC.E()V` after its respawn penalty and immediately before `Player.k(I)V`; do not apply it to the separate event-spawn XP bonus. Preserve existing PassiveSchoolXP and other active hooks.
- The source code's sheet-inequality check should not be copied blindly if the design goal is to buff hostile enemies only. A future implementation should decide explicitly whether companions and summons are affected.
- Blood Shard cannot be dropped as-is in the active data set: active `rules/items.txt` has no item ID `0x22A6` (decimal 8870), no `blood_shard` icon key and no `Blood Shard` name. The Hybrid item row defines it as a stackable general item with value 40 and icon key `blood_shard`. A future content port would need a reviewed item definition and icon/localization assets.
- The ambient-color effect has a verified active counterpart despite obfuscated names. A future helper could override the baseline ambient color during an active outdoor Blood Moon after the normal time-of-day/weather color is selected and before RayHandler processes the frame. Preserve the existing renderer and its baseline colors; do not port Hybrid's named renderer.

### Blood Shard item-data comparison (2026-11-20)

The item database comparison is now conclusive for the inspected rules archives:

- Hybrid `rules/items.txt` contains item ID `8870` (`0x22A6`): name `Blood Shard`, type `general`, value `40`, icon key `blood_shard`, stackable (`stack=1`).
- Active `rules/items.txt` contains 1,808 item rows and no item ID `8870`.
- A search across all active rules text files found no `8870`, `blood_shard` or `Blood Shard` reference.

The race side of the reward is compatible:
- Active `Spawn.race` is a `Rules.CharacterRace` field.
- The active rules parser maps raw race values `weak`, `strong`, `miniboss`, `boss` and `npc` to the corresponding enum values used by Hybrid `BloodMoon.shardsFor`; an empty race maps to `MONSTER`.
- The active enum contains `MONSTER_WEAK`, `MONSTER_STRONG`, `MINIBOSS`, `BOSS` and `NPC`. No new race enum is required for the Blood Shard eligibility rules.
- Active bestiary raw race counts across 607 Spawn rows: empty/default 202, `strong` 148, `miniboss` 101, `boss` 82, `weak` 63, `npc` 7, `human` 4.

The graphics comparison is also conclusive for the inspected snapshots:
- Active `graphics(1).zip` (SHA-256 `412a87c776ef963bf82c1baa93c48d7129cd7ba36ca69d374cdd9462c231683d`) has no `blood_shard` region in `graphics/items.pack`.
- Hybrid `graphics_EK_Hybrid.zip` has `blood_shard` in `graphics/items.pack`.

**Disposition:** the Blood Shard reward is not data-compatible as-is. ID 8870 is absent from the inspected active item table, but this alone does not establish that the ID is reserved or safe to allocate. The active graphics and sprite archives were materialized and checked: the Blood Shard icon region is absent from active items.pack, as detailed below. No item record or asset was added.

### Active ambient-light implementation: obfuscated counterpart found (2026-11-20)

The active archive does have the same class of ambient-light control as Hybrid; the earlier absence was caused by obfuscated class/method names.

- `smali/c/f.smali` has source name `RayHandler.java`. Its `a(FFFF)V` method writes four float components into its `Color e` field.
- That `Color e` field is read by `smali/c/c.smali` shader code. This confirms that the field is the active RayHandler ambient color, not an unrelated color value.
- `smali/e/a/a/a.smali` has source name `GameLevelRenderer.java`. Its `d:Lc/f;` field is the RayHandler instance.
- Active `GameLevelRenderer.a(F)V` is called from GameScreen every frame. It selects baseline ambient colors from the current hour and map/weather state, then invokes RayHandler's `a(FFFF)V` setter.
- Active `GameData.s()F` returns the `gameTime:D` field as float; `GameLevel.c()F` delegates to it. Active `FDUtils.b()I` converts this clock to hour with `(int)time % 1080 / 45`.
- Hybrid `BloodMoon.isBloodNight(D)` uses the same 1080-unit day and 45-unit hour constants, then checks the five-day cycle. The active clock/timebase is therefore compatible; no second clock is needed. For exact cycle arithmetic, use the double `GameData.gameTime` rather than relying only on the renderer's float hour accessor.
- The active renderer's normal hour groups include 23:00–05:59, 06:00/22:00, 07:00/21:00, 08:00/20:00 and daytime 09:00–19:00. Existing colors are not the same as Hybrid's Blood Moon tint.

Hybrid's `BloodMoon.ambient(hour)` supplies these override values while the Blood Moon is active:
| Hours | Hybrid RGBA |
|---|---|
| 23:00–02:59 | 0.78, 0.12, 0.14, 0.80 |
| 22:00 and 03:00 | 0.70, 0.20, 0.22, 0.83 |
| 21:00 and 04:00 | 0.62, 0.30, 0.32, 0.86 |

The Hybrid renderer calls this method only after confirming `GameMap.outdoor == true`; when the method returns a color, it sets RayHandler ambient color directly and skips the normal time-of-day color branch for that frame.

**Updated disposition:** ambient tint is no longer an unknown active-renderer capability. The active renderer has a verified per-frame ambient setter and a corresponding shader consumer.

A precise source-level hook candidate was identified in active `Le/a/a/a;->a(F)V` (`GameLevelRenderer.a(float)`):
- The normal ambient-color branches (fog/map state and hour-of-day groups) converge at the common `:goto_3` label, active Smali line 1359.
- Immediately there, the renderer calls `RayHandler.a(OrthographicCamera)` to set the camera, then iterates MapLights and finally calls `RayHandler.a()V`.
- A helper call immediately before the camera/RayHandler update would therefore run after baseline ambient selection and before the light processing for that frame.
- Hybrid's renderer applies BloodMoon.ambient after its other ambient selection and directly replaces the RayHandler color; it does not blend with the baseline. For exact Hybrid behavior, the active helper should likewise override the selected ambient RGBA only while Blood Moon is active and the map is outdoor, otherwise leave the active baseline untouched.

This is a source-level candidate, not a verified runtime hook. No renderer code has been modified. Runtime testing would still be needed to check flicker, map-light interactions and transitions at the Blood Moon boundaries.

### Active damage and XP hook locations (2026-11-20)

The two gameplay multipliers now have concrete active method-level counterparts.

#### Non-Player attack damage ×1.25

Hybrid CharacterSheet.createDamage(FIZZZ) applies the Blood Moon multiplier after calculating the primary Damage.hp value and before Fury/disintegrate and secondary-damage additions. The condition is BloodMoon.active(), Player exists, and the attacking CharacterSheet is not the Player's sheet. There is no hostile-faction check.

Active counterpart:
- CharacterSheet.a(FIZZ)DamageData is the active attack DamageData builder.
- Its primary Damage.hp is assigned at active CharacterSheet.smali line 1960.
- Fury processing begins immediately after, at line 1962; secondary damage is appended later.
- The method receives the attacking CharacterSheet as p0, so the Player-sheet comparison can be performed without changing the damage receiver.

For source-level parity, the 1.25 multiplier belongs after the primary Damage.hp assignment and before Fury/disintegrate/secondary damage. It should affect only the primary damage component, exactly as Hybrid does. Since the condition is “attacker sheet is not Player sheet”, companion attacks and any other non-Player Character attack are included; it is not restricted to hostile NPCs. The active BloodMoon.active() condition must also require outdoor map and the correct five-day night.

#### Player XP ×1.5

Hybrid BloodMoon.adjustXp(I) multiplies the already-computed XP by 1.5 and applies Math.round, but only when BloodMoon.active() is true (which includes outdoor map).

Active counterpart:
- In active NPC.E()V, the ordinary kill XP formula and respawn penalty are complete by line 1892.
- The first normal XP award is sent through Player.k(I)V at line 1899. This is the active Player XP distribution method and includes the companion share.
- The matching Blood Moon multiplier point is therefore after the respawned divide-by-10 adjustment and immediately before the first Player.k(I)V call.
- A second Player.k(I)V call exists at line 2783 for the separate eventSpawnLocation bonus (NPC level ×100). Hybrid does not call BloodMoon.adjustXp for that second award. Do not put the multiplier inside generic Player.k(I)V or it would affect unrelated XP sources and this event-spawn bonus.

This is a narrow source-level mapping. The active base XP formula remains authoritative; the Hybrid multiplier should be applied to the active computed result at the corresponding point, not by replacing the full NPC death method.

### CONFIRMED
- Active base NPC kill-XP award boundary is identified: `NPC.E()V` computes base XP, applies the respawned-NPC /10 penalty, then calls `Player.k(I)V`. The separate `eventSpawnLocation` bonus later calls `Player.k(level * 100)` and should not automatically inherit the Blood Moon base-kill multiplier.
- Hybrid Blood Moon uses a five-day/1080-unit day schedule, 45 units per hour, and a 21:00..04:59 night window.
- The early-morning segment belongs to the previous day in the cycle calculation.
- Hybrid effects are gated by the map's outdoor flag.
- Hybrid damage and XP multipliers are 1.25 and 1.5 respectively.
- Blood Shard race/level/drop chances are defined in `shardsFor`.
- Active game-time field and outdoor flag exist.
- Active damage construction, Player update and NPC death/reward paths lack the corresponding Blood Moon calls.
- Active obfuscated RayHandler ambient setter `Lc/f;->a(FFFF)V` exists; active `GameLevelRenderer.a(F)V` calls it from the per-frame renderer path.

### UNRESOLVED
- Whether the future design should add a new item definition and import the Hybrid `blood_shard` atlas region, or deliberately reuse an existing active icon. No current active definition or matching atlas region exists.
- Runtime validation of the common `:goto_3` ambient override point, including map-light interactions and boundary transitions.
- Intended balance policy for companion damage during Blood Moon.

## Enemy-system presence audit: exact current archive result

A full Smali reference scan found:

- Hybrid references: 242 `MobAbilities`, 200 `MobQuirks`, 63 `MobTactics`, 135 `Nemesis`, 130 `WorldAnswer`, 24 `BloodMoon`, and 153 `DungeonTrials` invoke references.
- Active archive: no `MobAbilities`, `MobQuirks`, `MobTactics`, `Nemesis`, `BloodMoon` or `DungeonTrials` classes/references.
- Active `WorldAnswer` is only a small stub with `modeName()` and `powerLine()`; its only found call references are from `GrimoireHeroV5` presentation code.
- Active `ItemPowers` is a small stub and is not the Hybrid ItemPowers engine. Volume 3 contains the detailed size/API comparison.
- Active `WorldEvents`, `WorldEvent`, `DynamicEvent` and `EventLocation` classes exist. Their method structures correspond to the Hybrid named equivalents, with obfuscated method names in the active archive. The active event engine and DynamicEvent lifecycle are already traced in Volume 3; the 2026-11-20 follow-up also closed the event catalogue data comparison. Referenced active Spawn records remain authoritative and differ from Hybrid.

The absence scan is exact for the inspected archive and class/method names. It does not rule out unrelated obfuscated code with similar behavior.

## Porting architecture decision

### CONFIRMED
- `MobBrain` is already invoked by active PatrollerAI at aggro, attack, combat-tick, idle-tick and target-loss boundaries.
- The active `onCombatTick` and `onIdleTick` methods currently return false and therefore do not consume the ordinary AI branch.
- Active `AIWrapper` owns a real configured, quantity-backed consumable map and a 3-second cooldown.
- Hybrid's tactical processing is inserted before its normal attack/movement decision.
- Active does not contain Hybrid's MobAbilities/MobQuirks/MobTactics/Nemesis/BloodMoon/DungeonTrials implementations.
- Active WorldEvents engine exists; do not port or replace the engine.

### INTERPRETATION
- MobBrain is the preferred first integration point for selective tactical AI behavior.
- A new per-NPC runtime record/helper is preferable to adding a large set of fields to NPC or replacing PatrollerAI.
- MobAbilities is a substantial missing dependency, not a class that can be copied in isolation. Its responsibilities must be split into a minimal active-compatible MobRuntime record and separately hooked feature modules if implementation is approved.
- Tactical behavior should not claim an update when it has not successfully issued a valid action.
- AIWrapper must remain the sole owner of configured consumable quantity/cooldown behavior unless a future design explicitly changes that requirement.

### UNRESOLVED
- Exact method-by-method mapping of all Hybrid MobTactics movement orders to active Character/NPC movement APIs.
- Whether all action-order differences between active MobBrain/AIWrapper and Hybrid MobAbilities/MobTactics preserve intended tactical behavior; subclass coverage itself is confirmed PatrollerAI-only in both versions.
- Whether active Spawn data has sufficient stable fields for deterministic family/tier/quirk assignment without extending its schema.
- Full active-vs-Hybrid MobAbilities/MobQuirks family, quirk and Spawn-table data comparison beyond the completed World Events and Champion roster audits.
- Runtime behavior, performance and save/load safety of any proposed MobRuntime record.

No Smali, rules, assets, APK or gameplay state modified or tested.


## Dungeon Trials research moved to Volume 5

The detailed Dungeon Trials audit has been split into [Volume 5](HYBRID_RESEARCH_5.md) to keep this volume focused on active AI/MobBrain, consumable preservation, Nemesis and Blood Moon research. Volume 5 contains the original Dungeon Trials source audit and all subsequent active compatibility, family classifier, damage and UI findings.

### Current active archive note

Latest available active Smali: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`. Compared with the initial Volume 4 baseline (`smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`), only three Grimoire UI files changed and one debug helper was added; the AI/Nemesis/Blood Moon audit-critical files were not changed.



## MobAbilities / MobQuirks: runtime state, classifier inputs and integration surface (2026-11-20)

### Source baselines and scope

This pass directly inspected the recovered Hybrid Smali and the active Smali/rules archives with Python.

- Active Smali: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- Hybrid Smali: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Active rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.

No source file was modified. This is a research-only comparison.

### MobAbilities is the owner of a per-NPC runtime record

Hybrid `MobAbilities.ensure(NPC)` is not just a family lookup. It:

1. Requires NPC, CharacterSheet and CharacterEffects to exist.
2. Returns the already cached `CharacterEffects.mob` record if present.
3. Otherwise creates a `MobAbilities$Mob` record, attaches it to CharacterEffects, and initializes its runtime state.
4. Initializes `skillEagerness` to a random value from 0.80 through 1.30.
5. Leaves the record at default `Family.NONE` / non-hostile state for summoned NPCs, companions and NPCs not hostile to the Player.
6. For eligible hostiles, resolves the active Spawn by `NPC.spawn_id`, marks it hostile, classifies family, resolves tier from CharacterRace, and builds its ability list from family plus Spawn data.
7. Applies elite selection and then calls `MobQuirks.setUp`, `Nemesis.setUp` and `WorldAnswer.setUp`.

The setup sequence is guarded by RuntimeException handling. A runtime failure can therefore leave an already attached record partially initialized; it does not necessarily roll the record back.

The `Mob` record is substantial, not a small tag. It contains family/tier/affix/quirk state, ability lists and cooldown arrays, HP modifiers, champion/Nemesis flags, combat timers, shield and resurrection state, minion tracking, damage-type counters, banner/guard state, and other per-instance fields. Its state is transient in Hybrid because `CharacterEffects.mob` is declared `transient`.

### Active version has no equivalent Mob record slot

The active `CharacterEffects.smali` was inspected directly:

- It has the ordinary active status/effect fields (Fury, Rage, Flurry, Rapid Fire, elemental/status flags, resistances, etc.).
- It does **not** declare `MobAbilities$Mob` or any equivalent Mob record field.
- Active `CharacterSheet.effects` exists, but the Hybrid cache field itself is absent.
- Active `MobBrain` is only a callback shell: `onCombatTick` and `onIdleTick` return false; `onAttack` is empty; `onAggro` and `onTargetLost` currently delegate only to PassiveSchoolXP.
- The MobBrain callbacks are wired only in active PatrollerAI, matching the Hybrid fact that its MobAbilities combat/tactics calls are also PatrollerAI-only.

**Integration consequence:** Hybrid `ensure()` cannot be copied as-is. A port would need an explicit per-NPC state ownership strategy and must not assume the active CharacterEffects schema already contains the Mob slot. An external helper-owned state store is a possible design, but lifecycle/retention behavior and cleanup still need a separate audit before selecting it.

### Spawn classification depends on several existing fields

Neither active nor Hybrid Spawn has a dedicated family field or a dedicated quirk field.

The Hybrid `familyOf(Spawn)` classifier reads four inputs:
- `spawn_ID`;
- `attributes`;
- `spriteName`;
- `characterclass` (notably CLERIC/WIZARD distinctions).

The active Spawn class contains the corresponding fields. The active bestiary has 607 unique Spawn records; 169 have an empty `attributes` cell. Therefore an attributes-only port would be incomplete. Spawn ID and sprite-name heuristics are part of the executable classifier, not optional fallback metadata.

Hybrid `abilitiesFor(family, Spawn)` also uses Spawn ID and attributes to customize ability selection (for example shield, elemental and toxic-aura cases). It is not sufficient to classify family and then attach one fixed ability list without retaining the Spawn-specific checks.

The active data-family counts previously established by applying the Hybrid classifier remain: Undead 80, Beasts 84, People 322 and Monsters 121. These are classifier results across active Spawn records, not counts of live actors or guaranteed dungeon populations.

### Quirk assignment is deterministic and usually single-trait

Hybrid `MobQuirks` defines 39 named quirks plus NONE (40 key slots including the empty entry). `setUp` behaves as follows:

- A Spawn ID in the Champion map receives its fixed pair of quirks; a small subset can receive a third trait through the separate THIRD map.
- Otherwise, ordinary assignment is skipped for forced/special cases, tier 4+, and Spawn IDs classified by `MobProfiles.plainBeast`.
- The normal path rolls a deterministic `quirk` value against the family-specific threshold, then selects one primary trait.
- If the family has weaknesses, one quarter of the selection outcomes choose from weaknesses; otherwise it chooses from strengths.
- Hardy adds 30 percentage points to mob HP, Ancient adds 25, Loose Bones initializes a tier-dependent resurrection count, and Rock adds a throw ability if the Mob does not already have one.

The deterministic roll hashes the composite `spawn_id | current area | NPC unique ID | spawn coordinates | roll key` using an FNV-style loop and returns a value in 0..9999. It is therefore stable for the same composite identity; cross-reload stability depends on whether the NPC unique ID and spawn coordinates are reproduced.

Family quirk thresholds are not uniform:
- 12% for Canine, Cat, Bigbeast, Spider, Insect, Snake and Worm;
- 10% for Construct, Robot, Fire, Ice, Shock, Acid, Dragon, Wyvern, Giant, Goblin, Goblin Caster, Bandit and Vermin;
- 20% for the remaining families (the default branch).

The Champion map contains 29 Spawn IDs. All 29 are absent from the active bestiary and active world spawn tables, as already recorded in the Nemesis content-gap audit.

### MobQuirks is integrated through multiple combat and lifecycle seams

The Hybrid MobAbilities implementation calls MobQuirks from several separate paths:

| Hybrid MobAbilities path | Quirk service used | Functional area |
|---|---|---|
| `afterDamage(Character)` | `undying`, `reassemble` | lethal damage / resurrection |
| `attackSpeed(CharacterSheet)` | `attackSpeed` | derived attack speed |
| `combatTick(NPC, target)` | `tick`, `fightTick` | periodic and combat-state behavior |
| `defense(NPC, attacker, Damage, DamageData)` | `etherealChance`, `read`, `defense`, `shield` | avoidance, learning, mitigation, shield pool |
| `ensure(NPC)` | `isChampion`, `setUp` | initialization / champion traits |
| `moveSpeed(CharacterSheet)` | `moveSpeed` | derived movement speed |
| `offense(NPC, target, Damage)` | `has`, `offense` | outgoing damage |
| `onHit(NPC, attacker, DamageData, ...)` | `onHit` | on-hit and secondary effects |
| `xpMultiplier(NPC)` | `xpMultiplier` | kill XP |

This is why MobQuirks cannot be treated as a passive list of stat modifiers. Its behavior spans the damage resolver, combat tick, movement/stat getters, hit handling, death handling and XP reward path. A selective port must map each chosen quirk to its own active seam; adding only the PatrollerAI callback would cover only part of the system.

### CONFIRMED

- Hybrid Mob state is cached per NPC through transient `CharacterEffects.mob`.
- Active CharacterEffects has no Mob slot.
- Active and Hybrid Spawn both expose the four classifier inputs; neither has a dedicated family/quirk field.
- Active bestiary has 607 records and 169 empty attributes cells.
- Hybrid family classification and ability generation use Spawn ID/attributes/sprite/class inputs.
- Hybrid has 39 named quirks plus NONE; normal quirk assignment is deterministic and ordinarily selects one primary trait.
- Hybrid MobQuirks is called from multiple independent combat/stat/death/XP paths.
- The Champion map has 29 IDs; all 29 are absent from active bestiary/world spawn tables.

### INTERPRETATION

- A full MobAbilities/MobQuirks port is a cross-system subsystem, not a narrow AI callback feature.
- The active MobBrain seam is useful for selected tactical decisions, but cannot by itself reproduce defensive quirks, on-hit effects, derived stat modifiers, resurrection, or XP modifiers.
- A safe future design should separate the Mob state model from individual effect handlers and only integrate explicitly selected mechanics after each active call path is mapped.

### UNRESOLVED

- Exact active hook locations for every individual MobQuirks behavior have not yet been exhaustively mapped.
- External per-NPC state storage and cleanup have not been selected or tested.
- Cross-reload stability of Hybrid stableRoll has not been established for active NPC unique-ID allocation.
- Which subset of the 39 quirks and family abilities is intended for eventual adoption remains a project-scope decision.



## MobAbilities/MobQuirks: first-pass active hook map (2026-11-20)

This follow-up maps the principal Hybrid call boundaries to the current active archive. It identifies candidate seams only; it does not authorize or perform edits.

| Hybrid behavior / caller | Active counterpart or candidate | Compatibility finding |
|---|---|---|
| `MobAbilities.attackSpeed(CharacterSheet)` and `MobQuirks.attackSpeed` | `CharacterSheet.H()I` -> `SheetBonus.b(CharacterSheet, weaponType)F` | Active method composes weapon speed for both hardcoded and inventory weapons. Any future modifier must compose with active Rapid Fire/Flurry behavior rather than replace it. |
| `MobAbilities.moveSpeed(CharacterSheet)` and `MobQuirks.moveSpeed` | `Character.I()F` | Active method applies actor-state overrides, slow/rooted/speed statuses, `speedModifier` and `h0()`. A Mob-specific multiplier must preserve these branches and be restricted to the intended NPC. |
| `MobAbilities.combatTick(NPC,target)` / `onFightTick(NPC)` | `PatrollerAI.update(I)V` -> active `MobBrain.onCombatTick(NPC)` | Active callback is a usable tactical seam, but it runs after AIWrapper consumables and the first AISkillUsage phase. It cannot retroactively preempt those actions. |
| `MobAbilities.defense(NPC,...)` | Hybrid caller: `SetEffects.modifyIncomingSets(...)`; active candidate: target-side Character damage processing | Active archive has no `SetEffects.smali`. Do not port that wrapper wholesale. The active Character damage resolver must be mapped component-by-component before choosing a defensive hook. |
| `MobAbilities.onHit(NPC,...)` | Hybrid caller: `SetEffects.afterContactSets(...)`; active candidate: central `Character.a(String,int,String)V` HIT receiver with `receivedDamage` | Active stores DamageData in `Character.receivedDamage` through the four-argument message overload, then enters the shared message handler. This is a candidate contact boundary, but active event ordering differs and must be preserved. |
| `MobQuirks.onDeath(NPC)` / `MobAbilities.lootRolls` / `xpMultiplier` | `NPC.E()V` | Active death method has early regeneration/immortality/companion recovery branches before the true death/reward path. Any death/loot/XP hook must not run on those recoverable branches. |
| `MobAbilities.afterDamage(Character)` -> Undying/Loose Bones | Active `Character.a(Damage,int,boolean,int)V` and virtual `MapActor.E()V` dispatch into `NPC.E()V` | The active resolver owns HP application and terminal state dispatch. A resurrection mechanic needs to intercept the correct lethal transition without bypassing existing regeneration, immortal and companion logic. |
| Hybrid Mob state cache | Active `CharacterSheet.effects` exists, but active `CharacterEffects` has no `mob` field | No drop-in cache slot. A new state owner and lifecycle policy are required before any of these hooks can safely consume per-NPC trait state. |

### Additional source-level distinctions

- Hybrid `MobAbilities.defense` is called from `SetEffects.modifyIncomingSets`, not directly from the base Character class. Hybrid `MobAbilities.onHit` is called from `SetEffects.afterContactSets`. These are distinct incoming-damage and post-contact phases.
- Active archive has neither `SetEffects.smali` nor Hybrid `CombatPassives.smali`. The active implementation has its own direct damage/status logic in Character and the existing mod hooks. Therefore matching names or method order from Hybrid cannot be assumed.
- Active `Character.a(String,int,String,DamageData)V` only stores non-null DamageData in `receivedDamage` and delegates to the three-argument handler. This establishes where the data enters, but the exact safe hook must be selected inside the relevant HIT branch, not in the generic message preamble.
- Active `NPC.E()V` begins by evaluating regeneration, immortality and companion recovery. The actual death path occurs later in the method; the full method must be re-read before any future insertion.

### CONFIRMED

- Active attack-speed and movement-speed calculation methods are `CharacterSheet.H()I` and `Character.I()F`.
- Active MobBrain combat callback is placed inside PatrollerAI and runs after AIWrapper and the first AISkillUsage phase.
- Hybrid incoming defense and post-contact quirk handling are routed through separate SetEffects methods.
- Active has no SetEffects class; active damage handling is centered in Character and NPC methods.
- Active NPC death has recovery branches before actual death/reward processing.

### UNRESOLVED

- Exact active per-component insertion points for MobQuirks defensive mitigation, Battle-reader, and on-hit effects.
- Whether all selected MobQuirks can share one state service or need separate state records.
- Exact safe placement for Undying/Loose Bones relative to active death recovery and death attribution.
- Whether the project should port any of the 39 quirks at all, or only selected Hybrid tactical abilities.



### MobAbilities/MobQuirks follow-up: audit of blank Spawn.attributes (2026-11-20)

**Baselines inspected**
- Active Smali: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- Active rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.
- Hybrid rules: `rules_EK_Hybrid.zip`, SHA-256 `6e48b1dd46bbd214a593d8447ffe6a360c2786f282095db88952901874a79193`.
- Both bestiary files were read directly from their ZIP archives using Python. No data or Smali files were modified.

**Confirmed counts and comparison**
- Active `rules/bestiary.txt`: 607 unique Spawn records; 169 have an empty `attributes` column.
- Hybrid `rules/bestiary.txt`: 412 records.
- 379 Spawn IDs are shared between active and Hybrid.
- Of the 169 active blank-attribute records, 75 have a matching Spawn ID in Hybrid. All 75 also have an empty `attributes` field in Hybrid.
- The other 94 active blank-attribute records have no matching Spawn ID in the inspected Hybrid bestiary.
- Therefore, the Hybrid bestiary supplies no non-empty replacement attribute value for any of the 169 active blank records. This comparison does not establish that every blank is semantically correct; it establishes that copying Hybrid values cannot fill them.

**Active parser contract**
- Active `NPC` construction passes `Spawn.attributes` into `CharacterSheet.a(WeaponStats, armor, minlevel, resistances, attributes)`.
- `CharacterSheet` constructs `AttributesSet(String)`, whose parser lowercases the input and searches for bracketed tokens.
- The 26 recognized tokens are: `undead`, `goblin`, `orc`, `beast`, `detector`, `outsider`, `aberration`, `nocturne`, `regeneration`, `fire_elemental`, `toxic_elemental`, `ice_elemental`, `shock_elemental`, `ghost`, `toxic_aura`, `shield`, `giant`, `shapechanger`, `immortal`, `silver`, `explosive`, `robot`, `growth`, `shadow`, `explosive_poison`, `vampire`.
- The literal token `[human]` occurs in active bestiary records but is not recognized by `AttributesSet(String)`; it does not set an AttributesSet flag. Do not assume arbitrary bracketed text becomes a runtime attribute.

**Why blanket-filling is unsafe**
The active flags are not merely descriptive classifier labels. Confirmed consumers include:
- `GameStats.a(AttributesSet)`: increments killed-beast, killed-goblin, killed-orc, killed-undead, killed-outsider and killed-aberration counters from the corresponding flags.
- `NPC.E()`: checks `undead` and `outsider` in its death/reward path.
- `NPC` initialization: checks `growth` and initializes `growthTime`.
- `CharacterSheet.S()/T()`: use `robot` and `shadow` in immunity/property checks; `CharacterSheet.U()` uses `giant`; the shield-property check reads `AttributesSet.shield`.
- `Character` combat handling: uses `vampire` in HIT processing; damage calculation reads `beast`, `shapechanger` and the target's `silver` state.
- Additional recognized flags are consumed inside `AttributesSet` methods and other active code; each proposed value must be checked against its actual consumers before changing data.

**Interpretation / disposition**
- The 169 blank fields are not a batch of proven missing values. For the 75 shared records, Hybrid confirms the same blank state. For the remaining 94, Hybrid provides no matching record.
- The MobAbilities family classifier must continue to use its combined inputs (`spawn_ID`, `attributes`, `spriteName`, `characterclass`) rather than making `attributes` mandatory. Existing evidence already shows that the classifier can classify records with blank attributes from the other inputs.
- Do not populate blanks merely to make the classifier easier. First identify a concrete MobAbilities/MobQuirks behavior that cannot be resolved from the existing Spawn fields, then determine whether an attribute addition is both semantically correct and safe for all active consumers.
- If a genuinely missing semantic tag is found, treat it as a targeted bestiary correction with a per-Spawn justification and regression review, not as a general normalization pass.

**Next research step**
Build a per-Spawn exception list only for cases where Hybrid's classifier/ability logic gives a different result or requires a tag that the active record lacks. For each candidate, inspect active Spawn data, the active `AttributesSet` consumers, and the Hybrid `familyOf()/abilitiesFor()` branch before proposing a value. No bestiary patch is authorized or prepared at this stage.


**Hybrid classifier applied to the 169 blank-attribute active rows**
A direct transcription of the inspected `MobAbilities.familyOf(Spawn)` decision branches was applied to each active blank-attribute Spawn record. The resulting family labels were:
- Soldier: 118
- Bandit: 29
- Monk: 8
- Batrax: 5
- Construct: 5
- Wyvern: 4

These are Spawn-record classifier outputs, not live NPC counts. They show that Hybrid does not require a non-empty `attributes` string to return a family for these records: Spawn ID and character class are sufficient for the branches above. The Soldier result is the classifier's fallback for records not matched by a more specific branch; it is not evidence that a missing tag should be added.

**Attribute-dependent ability construction**
Hybrid `MobAbilities.abilitiesFor(Family, Spawn)` reads `Spawn.attributes` for four direct checks:
- `[shield]`: controls whether shield-bash ability construction is enabled in the relevant family branches.
- `[fire_elemental]` and `[ice_elemental]`: select elemental damage behavior, with Spawn-ID fallbacks containing `red`/`fire` and `white`/`ice`.
- `[toxic_aura]`: affects the selected damage type in the fallback branch; specific IDs such as `zombie` and `saaldarmelar` also force the Toxic branch.

This is separate from `familyOf()`: an empty attributes field can still yield a specific family, while individual ability parameters may depend on an attribute or an ID fallback. The 169 rows must therefore be audited per ability branch, not "fixed" by filling attributes globally.


**Blank-attribute rows narrowed to likely MobAbilities runtime candidates**
A static filter of the 169 rows for `AI=patroller` and active faction names confirmed hostile to Player (`enemy`, `bandits`, `beasts`, `angrynpc`, `arenah6`) leaves 32 Spawn records. This is only a candidate list: runtime eligibility still excludes summoned NPCs and companions, and map/quest spawn conditions determine whether a record actually appears.

| Hybrid familyOf result | Candidate Spawn IDs |
|---|---|
| Soldier (14) | `fugitive_slave_male`, `fugitive_slave_female`, `varannari_hostile_rebel`, `primzar`, `jailer`, `J9_duremas`, `F6_azeran_clone`, `kultist`, `kaktus`, `arena_mage`, `arena_mage1`, `arena_war1`, `domovoy_vr`, `domovoy_vr1` |
| Construct (5) | `golem_iron_lesser`, `golem_iron`, `golem_iron_1`, `golem_steel`, `golem_03` |
| Wyvern (4) | `wyvern`, `wyvern_whelp`, `fire_drake`, `ice_drake` |
| Batrax (3) | `batrax`, `batrax_theurgist`, `batrax_kakrak` |
| Bandit (3) | `erhar_hostile`, `bandit_male1`, `arena_roga1` |
| Monk (3) | `mad_monk`, `mad_monk_healer`, `master_monk` |

This 32-record subset is the practical next audit boundary for checking whether blank attributes suppress a Hybrid ability parameter or whether the family/ability logic already falls back to Spawn ID/class. It is not evidence that any attribute should be added.


**Ability-branch check for the 32 hostile Patroller candidates**
The Hybrid `Family` enum order and `abilitiesFor()` packed-switch were inspected together; family labels alone are not enough because the switch is ordinal-based. For the 32 blank-attribute candidates, the selected branches are:
- Soldier: `palm_strike`.
- Construct: no family ability is added by the switch.
- Wyvern: `stone_fist`.
- Batrax: `tongue`.
- Monk: `curse` and `repel`.
- Bandit: conditional `shield_bash` when `[shield]` is present; otherwise `cleave`.

The three blank-attribute Bandit candidates are `erhar_hostile` (iron_shortsword), `bandit_male1` (iron_dagger) and `arena_roga1` (medium_bow2). Their current weapon IDs do not indicate a shield; this is not conclusive proof about their complete equipment, but no positive evidence currently supports adding `[shield]` to any of them.

The precomputed Fire/Cold/Toxic damage-type selection in `abilitiesFor()` is used by other family branches; it does not create a demonstrated missing-attribute requirement for these 32 candidates. No candidate in this filtered set currently has a source-backed reason to receive a new attribute tag.


**Active-only `[toxic_elemental]` differences are gameplay-critical**
The three shared Spawn records with an active-only `[toxic_elemental]` tag were inspected in both bestiaries:
- `zombie_dragon`: active familyOf result DRAGON; Hybrid result DRAGON. The earlier Spawn-ID Dragon branch wins before the elemental branch.
- `ancient_mummy`: active familyOf result ZOMBIE; Hybrid result ZOMBIE. The earlier Undead branch wins.
- `stormknight_captain`: active familyOf result ACID; Hybrid result SOLDIER. Active faction is `neutral`, so the normal hostile-to-Player MobAbilities eligibility gate excludes it. The family difference therefore does not normally activate MobAbilities for this Spawn.

The active game does consume `toxic_elemental`:
1. `AttributesSet(String)` parses it into `AttributesSet.toxic_elemental`.
2. `CharacterSheet.c(DamageType)` maps DamageType ordinal 5 (confirmed as `Toxic` in `Damage$DamageType`) to the `toxic_elemental` flag.
3. Active `Character.a(Damage,int,boolean,int)` checks that predicate before ordinary damage handling. On a match it calls `Character.l(int)` and returns.
4. `Character.l(int)` restores HP through `CharacterSheet.j(int)`, emits green `+HP` feedback and calls the healing hook.

**Confirmed effect:** Toxic damage heals a character with `[toxic_elemental]` rather than damaging it. The active-only tags on `zombie_dragon`, `stormknight_captain` and `ancient_mummy` must therefore be preserved unless a separate gameplay rebalance explicitly changes this behavior. Do not normalize these active records to Hybrid's older attribute strings.

This also confirms why the attributes audit must compare active runtime consumers, not only Hybrid's family classifier. The three active tags have no family effect for the hostile Zombie Dragon and Ancient Mummy due to earlier classifier branches; Stormknight's family result differs but it is neutral. Their active Toxic-healing behavior is a separate, real gameplay difference.


### Correction: `[human]` is a mod-defined weapon-target marker (2026-11-20)

**USER-CONFIRMED PROJECT BEHAVIOR**
- The project owner confirms that the mod has a weapon attribute named `pizdarez`.
- Weapons carrying `pizdarez` apply its effect to targets carrying the bestiary tag `[human]`.
- Therefore `[human]` is an active custom target marker and must be preserved. It is not safe to call it unused or remove it merely because vanilla `AttributesSet` does not parse it.
- This is a user-confirmed behavior, not independently verified from the currently inspected source archive.

**Data inventory**
- Active `rules(8).zip` contains 20 Spawn records with `[human]`.
- 15 of those IDs also exist in Hybrid's bestiary, where the `[human]` tag is absent.
- The other 5 active records have no Hybrid counterpart: `bandit_mage`, `bandit_mage_fire`, `bandit_mage_light`, `bandit_male_bow`, `outlaw_mag`.
- The 15 shared records are: `bandit_male`, `bandit_ranged`, `bandit_female_elite`, `bandit_male_elite`, `bandit_male_assasin`, `outlaw`, `outlaw_archer`, `outlaw_chief`, `outlaw_archer_elite`, `outlaw_king`, `male_nightblade`, `female_nightblade`, `cultist_male`, `adventurer_1`, `adventurer_2`.

**Current-source verification gap**
- In the inspected active Smali baseline `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`, the literal `pizdarez` does not occur in any Smali file.
- Active `ItemAttributes.smali` exposes the parsed item-attribute fields `orc_slayer`, `beast_slayer`, `banishing`, `holy`, and the other listed vanilla item modifiers; it has no `pizdarez` field in this archive.
- Active `CharacterSheet.c(String)` delegates to `AttributesSet.a(String)`; the latter has no `human` branch. This confirms only that the vanilla generic attribute accessor does not recognize `human`. It does **not** invalidate the project owner's report of a separate custom weapon-target mechanism.
- The inspected `rules(8).zip` has no literal `pizdarez` in `items.txt`. Thus the exact implementation and source version for the custom property are not represented in the current archive pair.

**Disposition**
- Treat `[human]` as a reserved, active mod-defined target tag.
- Preserve all 20 current `[human]` records; do not normalize them against Hybrid.
- Do not try to add `human` to vanilla `AttributesSet` as a speculative fix. The custom weapon mechanism may use a separate raw-tag or modifier path.
- When the source version containing `pizdarez` is available, trace the complete path: item text/parser -> stored weapon attribute -> damage/target check -> target Spawn attributes. Verify whether it reads raw Spawn attributes, a custom tag registry, or another helper.
- The previous statement that `[human]` was simply an unrecognized/unused token is superseded. Correct interpretation: vanilla parser-unrecognized, but user-confirmed active custom target marker.


**Hybrid family classifier cross-check for all 20 `[human]` rows**
- The inspected Hybrid `MobAbilities.familyOf(Spawn)` method contains no `human` token check. The marker is not used by Hybrid family classification.
- Applying the actual branch order to the 20 active Spawn records carrying `[human]` yields: Bandit 14, Caster 4, Soldier 2.
- The result is independent of the user-confirmed `pizdarez` weapon-target behavior. `[human]` is a separate target-category marker; Hybrid family remains determined by Spawn ID, recognized family attributes, sprite/class fallback.
- Design implication: never derive MobAbilities family from the `[human]` marker, and never remove `[human]` when preserving Hybrid family logic. A Spawn can be both a valid `pizdarez` target and a Bandit/Caster/Soldier for MobAbilities.


**Active weapon-vs-target modifier architecture (comparison point for `pizdarez`)**
- Active `Character` damage calculation already has a weapon-attribute-vs-target-attribute pattern. It reads the equipped weapon's `Item.attributes` (`ItemAttributes`) and, when `hasAttributes` is true, checks modifier levels such as `orc_slayer`, `holy`, `banishing` and `beast_slayer`.
- For these modifiers it calls target `CharacterSheet.c(String)` with `orc`, `undead`, `outsider` or `beast`. On a match, the modifier level is converted into an added HP damage amount; the code adds the modifier contribution to the current `Damage.hp`.
- Active `ItemAttributes(String)` parses fixed tokens such as `[orcslayer,1..5]`, `[holy,1..5]`, `[banishing,1..5]` and `[beastslayer,1..5]`. The inspected version has no `pizdarez` field/token.
- This is a confirmed architectural analogue only. It does not establish that `pizdarez` uses the same parser, target accessor, level scale or damage formula. The exact custom implementation remains unresolved until the Smali/rules version containing it is available.


## Correction: `pizdarez` is not implemented in the current active build (2026-11-21)

The project owner clarified that the current active build does **not** implement `pizdarez`. The earlier wording in the 2026-11-20 `[human]` section described the intended/custom behavior as present in the mod; that wording must not be interpreted as proof that the current build contains the weapon attribute or its execution path.

Correct status:
- `pizdarez` is a planned/custom mechanic, not an implemented feature in the current active build.
- The current inspected active Smali/rules baselines contain no verified implementation of its parser, stored weapon field, target check or damage effect.
- `[human]` remains present in 20 active Spawn records and should be preserved as project data, but its presence alone does not establish an active runtime effect.
- Do not count `pizdarez` among existing active mechanics or use it as evidence that `[human]` is currently consumed at runtime.
- Keep the intended design relationship (weapon marker `pizdarez` -> target marker `[human]`) as a future requirement only. Its implementation details and formula remain out of scope until the Hybrid research phase is complete and implementation is explicitly authorized.

This correction supersedes the earlier implication that `pizdarez` was already active. It does not change the separate MobAbilities finding that Hybrid `familyOf(Spawn)` does not use `[human]` for family classification.

**Status:** USER-CONFIRMED correction; no source edit, patch, APK build or runtime test.
