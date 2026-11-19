# Hybrid Mod Research Journal — Volume 5

Dedicated continuation of the Dungeon Trials audit. Volume 4 retains the active AI/MobBrain, consumable, Nemesis and Blood Moon research. This volume contains the complete Dungeon Trials source audit, active compatibility mapping, family classifier/data analysis, damage integration and UI arbitration.

## Current baselines and provenance

- Latest available active Smali: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- Initial Dungeon Trials audit baseline: `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`. The latest archive differs only in three Grimoire UI files and one added debug helper; all Dungeon Trials-critical files are byte-identical.
- Latest available active rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.
- Latest available active world data: `world(6).zip`, SHA-256 `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8`.
- Latest available active maps: `tmx(4).zip`, SHA-256 `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8`.
- Hybrid maps: `tmx_EK_Hybrid.zip`, SHA-256 `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`.
- Hybrid Smali: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Hybrid world: `world_EK_Hybrid.zip`, SHA-256 `902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910`.

All archive inspections and Smali analysis use Python. Findings are source-level only. No Smali changes, APK build or runtime tests are implied.


**Chronology note:** the detailed findings below preserve the order of the audit. Later correction and active-data sections supersede earlier hypotheses or unresolved notes where they conflict. The current authoritative baseline is listed above; the current cold-start summary is in `HYBRID_COLD_START.md`.

## Dungeon Trials audit: exact Hybrid rules and active archive mapping

### Eligibility and hostile census

Hybrid `isDungeon()` requires a current `GameMap`, `outdoor == false`, `house == false`, and at least six entries in `hostiles()`.

`hostiles()` iterates the current `GameLevel.list1` actor list and retains only NPCs that are not dead/disabled, not summoned, not companions, and whose `MobAbilities.ensure(NPC)` record exists and has `hostile == true`. The count is therefore a live population census, not a record of individual NPC identities.

### Per-area state and offer flow

The five states are `UNSEEN=0`, `DECLINED=1`, `ACTIVE=2`, `DONE=3`, `FAILED=4`. The main state, trial kind, start time and original hostile count use GameVariables keys `GL_dng_<field>_<area>`. The failure marker is a separate `GL_dngfail_<area>` key read/written through `Nemesis.get/set`, which routes it into Nemesis' player-keyed Settings namespace rather than the GameVariables store.

On first eligible offer, the trial kind is selected with `FDUtils.random(0, 3) + 1` and persisted for that area. DONE and ACTIVE areas are not offered again. DECLINED and FAILED areas can be offered again; FAILED is displayed as a retry. If the UI cannot be shown, the offer is deferred by one game-time unit. The offer pauses the level and opens `DungeonDialog` with a snapshot of enemy names, average level, dominant enemy kinds and common quirks. The recommended level is integer average hostile level + 1 (minimum 1); the briefing retains up to four enemy-name entries and four quirk IDs.

Accepting changes the state to ACTIVE, records integer-truncated game time as `start`, snapshots current hostile count as `total`, clears the failure marker, and schedules the first progress check one game-time unit later. Declining changes the state to DECLINED. Leaving an area while its state is ACTIVE changes it to DECLINED; the attempt is abandoned, not marked FAILED.

### Progress, failure and completion

The progress routine computes:
- `remaining = current hostiles().size()`;
- `killed = max(0, original total - remaining)`;
- `required = ceil(original total * 0.90)`, implemented as `(total * 90 + 99) / 100`.

The displayed progress is capped at the required value. Because the threshold uses ceiling, a six-to-nine-hostile dungeon requires every original-count slot to disappear; a total of ten requires nine. This is a population-difference calculation, not per-NPC kill attribution: newly spawned hostiles can reduce apparent progress, while non-death removals can increase it.

Flawless mode records a failure marker when the Player dies; the trial is marked FAILED on the next progress check. Speed mode fails when elapsed game time is greater than `max(180, total * 30)`. The timer uses Hybrid `GameData.getGameTime2()`; the stored start value is truncated to an integer. Progress is checked at most once per accumulated game-time unit while the level is not paused.

Completion changes the area's state to DONE, increments the runtime completed counter, announces success and queues the reward dialog. Failure changes the state to FAILED, increments the runtime fail counter and announces failure.

### Reward and boon mechanics

The reward dialog gathers every current NPC in the level actor list except companions; this collection step does not itself filter dead/disabled, summoned or non-hostile NPCs. `offerBoons()` then counts only entries with a resolved MobAbilities record. It offers exactly three boons:
1. the boon associated with the most common MobAbilities family in the dungeon;
2. two distinct general boons selected from indices 1..5.

The general candidates are attack speed, max HP, critical chance, armor and movement speed. The family-specific candidates are damage bonuses against Undead, Beasts, People and Monsters. The two general choices are shuffled with a deterministic seed based on the area ID hash and the static runtime `COMPLETED` counter. That counter is initialized to zero and is not restored from GameVariables, so the general pair's seed sequence restarts after a process restart. The family choice is the most frequent resolved family; if there is a tie, the HashMap iteration order decides which family wins.

Boon levels persist as global (not area-suffixed) `GL_boon_<key>` GameVariables and are multiplied by the STEP table: attack speed +2% per level, max HP +3%, critical +1%, armor +2, movement speed +2%, and family damage +5%. The actual boon effects are exposed through separate CharacterSheet modifiers and `outgoing()`, which increases positive Player-to-NPC HP damage by the selected family percentage. Choosing a boon increments its level and calls Player inventory recalculation so derived stats refresh.

### Hidden Hybrid dependencies

The challenge loop is not fully standalone:
- `MobAbilities.ensure()` supplies the hostile filter.
- `MobAbilities` and `MobQuirks` supply the briefing and family taxonomy used by the boon selection/effects.
- `MobIntro.enabledForNemesis()` gates the global tick, but it delegates to `MobIntro.enabled()`, which reads the `mobIntro` Java system property (default true if the helper class/property lookup fails); it is not a dedicated Nemesis toggle. `MobIntro.canShow()` arbitrates dialog availability. The latter checks HUD/stage, conversation state, HUD mode, Player life and visible windows.
- `Nemesis.get/set()` stores the per-area flawless-failure marker in Nemesis' Settings key namespace.
- `DungeonDialog` provides both the challenge offer and reward UI.

For a clean standalone port, the challenge state/progress engine can be separated from the boon engine. The hostile classifier, failure marker storage and dialog arbitration should be owned by the new Trials module rather than borrowing Nemesis/MobIntro internals. The family boon layer should be deferred until an active-compatible enemy family mapping exists.

### Active archive comparison

The current active archive (`smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`) has no `DungeonTrials`, `DungeonDialog`, `MobAbilities` or `MobQuirks` implementation.

It does contain useful generic infrastructure:
- `GameData.gameVariables` exists. Active `GameVariables.b(String)I` reads a variable; `GameVariables.b(String, int)Z` writes one. Missing `GL_` keys return zero, which matches the Hybrid state defaults. The active setter has additional quest/console side effects, so its exact call behavior should be respected.
- `GameLevel.c` is the live `ArrayList<MapActor>`; `GameLevel.e()` returns that same actor list. `GameLevel.h()` returns the Player. **Correction:** `GameLevel.b(boolean)` sets pause state and `GameLevel.l()` reads it. `GameLevel.a(boolean)` is a time-advance operation that adds 540 or 270 game-time units and updates GameVariables; it is not a pause API.
- Active `NPC.summoned` is present. `NPC.I0()Z` is an exact companion-AI predicate: it returns true only when the current AI instance is `CompanionAI`. `MapActor.N()Z` returns true for actor states `e` or `j`; the NPC death handler uses state `j` for recoverable/immortal/companion-spawn handling, so this is a strong dead/disabled-filter candidate, although the complete enum semantics still need confirmation. `GameObject.i()Z` checks the actor's world-faction pair against Player faction code 100 through `WorldFactions`; this is the strongest active hostile-to-Player predicate found in this pass.
- Active `GameWorld.Area` has `id`, `outdoor`, `worldmap` and `free` fields. Its data parser recognizes `[outdoor]`, `[worldmap]` and `[free]`. There is no `house` field in this active Area metadata class; however, the separate active runtime `GameMap` has a `house` property flag (documented in the follow-up below).
- Active `GameData` has `CurrentLevel`, `gameVariables`, and the game-time field/getters. Active Player update is `Player.a(F)V`; Player death is `Player.E()V`. These are candidate global tick and flawless-failure hook locations, subject to the already documented death/area-transition ordering.
- Active `CharacterSheet` exposes derived-stat and damage-construction methods, but the Hybrid boon callbacks do not exist. Each boon would need a deliberate mapping to active stat recalculation points; do not blindly copy Hybrid method signatures.

### Integration interpretation

- The challenge core is a realistic independent feature if it uses active `GameVariables`, the active actor list and a new hostile-classification helper.
- Active `GameLevel.e()` is the likely actor census source; filter by actual active NPC type and verify hostility through active faction/AI state, not a nonexistent MobAbilities class.
- Active map-level outdoor/house flags are available through `GameMap.j` and `GameMap.m`; do not substitute `Area.free` for the map's `house` flag.
- Use the Player update hook for the periodic Trials tick, the Player death hook for flawless failure, and an area-transition hook for abandoning an active attempt. Keep these callbacks independent of Nemesis.
- Implement the challenge loop and UI first. Treat persistent boons as a later, optional stage; the family-specific damage boon is especially dependent on a missing enemy taxonomy.
- Replace the Hybrid failure marker's Nemesis Settings storage with a Trials-owned GameVariables key so trial state and failure state share the same per-area save scope.

### CONFIRMED
- Hybrid eligibility requires indoor, non-house map and at least six eligible hostiles.
- Hostiles are live NPC population records filtered for dead/disabled, summoned, companion and MobAbilities hostile status.
- State values, per-area GameVariables key scheme, three trial kinds and offer/retry flow are explicit in Smali.
- Clear target is ceiling(total × 0.90); speed limit is max(180, total × 30); flawless failure is recorded on Player death.
- Active trial is abandoned to DECLINED on area exit.
- Rewards offer one dominant-family boon and two distinct general boons.
- Active GameVariables, live actor list, pause API (`GameLevel.b(Z)V` / `l()Z`), Player update/death hooks and Area outdoor flag exist in the inspected archive.
- Active Area has no house field; active archive lacks the Hybrid Trials, MobAbilities and MobQuirks classes.

### UNRESOLVED
- Whether `GameObject.i()Z` exactly matches Hybrid `MobAbilities.ensure().hostile` for every Spawn type, including neutral, scripted and temporarily faction-switched NPCs.
- Whether every map used by the active mod, including dynamically generated maps, is loaded with valid `house`/`outdoor` root properties.
- Whether active NPCs can spawn/despawn during an accepted trial in ways that expose the population-difference progress quirk.
- Exact active derived-stat recalculation points for each general boon.
- Active enemy-family mapping for the four family-specific damage boons.
- Runtime UI arbitration and pause/resume behavior for a new Trials dialog.



## Dungeon Trials follow-up: correct active pause API

A reinspection of the active `GameLevel.smali` found that the previous Volume 4 description of `GameLevel.a(Z)V` as a pause setter was incorrect.

- `GameLevel.b(Z)V` is the actual pause-state setter. It writes the static pause flag `GameLevel.b`, records current `GameData.realTime`, and on unpause performs additional GameScreen/GPGS handling.
- `GameLevel.l()Z` returns that pause flag.
- `GameLevel.a(Z)V` delegates to `GameData.a(Z)V`. That method advances game time by 540 units when true or 270 units when false, updates GameVariables and calls the GameData follow-up routine. It is not suitable for pausing a Dungeon Trials dialog.

The source-level pause/resume candidate for Trials UI is therefore `GameLevel.b(Z)V`, not `a(Z)V`. A future dialog must preserve whether the game was already paused before it opened and must not blindly call `b(false)` on close if the pause belonged to another system. The extra unpause side effects also need to be respected. This is a verified method distinction, not a tested dialog implementation.

### CONFIRMED
- `GameLevel.b(Z)V` writes the pause flag; `GameLevel.l()Z` reads it.
- `GameLevel.a(Z)V` advances game time by 540/270 units through `GameData.a(Z)V`; it is not a pause method.
- Numerous active UI/gameplay callers use `GameLevel.b(Z)V` for pause-state changes.

### UNRESOLVED
- Whether the proposed Trials dialog should own the pause transition or use the existing global pause arbitration pattern.
- Exact unpause side effects for the specific screen/UI state in which Trials will close; this must be checked against the chosen dialog lifecycle.



## Dungeon Trials follow-up: active stat integration points for general boons

This pass inspects the exact current active archive `smali.zip` (SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`) with Python. The findings below identify real active calculation methods; they do not implement or test any boon.

### Directly identified active stat calculations

| Hybrid general boon | Active calculation path | Finding |
|---|---|---|
| Max HP +3%/level | `CharacterSheet.B()I` | Confirmed max-HP getter. It combines level/traits, `CharacterStats.f()I`, inventory HP, `BonusSet.HP`, and other bonuses. A hook at the final result can apply a percentage without mutating cached base stats. |
| Armor +2/level | `CharacterSheet.h()I` | Confirmed armor getter. It combines base/attribute armor, shield/trait effects, `BonusSet.armor`, inventory and effect bonuses. Existing flat `BonusSet.armor` is already included. |
| Critical chance +1%/level | `CharacterSheet.o()I` | Confirmed weapon critical chance getter. It reads `WeaponStats.critChance` and applies melee/ranged multiplier fields from `BonusSet` when those multipliers exceed 1.0. The `BonusSet.critChance` field is declared private but is not read in this getter; do not assume it is a working additive hook. |
| Attack speed +2%/level | `CharacterSheet.H()I` via `SheetBonus.b(CharacterSheet, weaponType)F` | Confirmed weapon-speed calculation. `H()` multiplies `WeaponStats.speed` by the SheetBonus multiplier. The multiplier currently contains Rapid Fire and Flurry branches and otherwise returns 1.0. This is a narrow candidate integration seam, but its percentage direction must be reconciled with the game's speed/delay convention before implementing. |
| Movement speed +2%/level | `Character.speedModifier` and private `Character.z0()F` | The movement calculation uses the actor's `speedModifier`, then applies slowed/rooted/speed status logic and `h0()`. Player `h0()` returns 1.0; NPC `h0()` has AI-state behavior. This is not a CharacterSheet stat and should not be implemented by altering a global speed field or NPC Spawn defaults. A player-only movement hook remains to be designed. |

### Important implementation constraints

- `CharacterSheet.B()I`, `h()I` and `o()I` are called by gameplay, UI, bestiary and other systems. A final-result hook changes all consumers consistently, but must be scoped to the intended recipient (Player only for the Hybrid boon) and must avoid recursive getter calls.
- `CharacterSheet.B()I` includes cached `CharacterStats.f()I` and an explicit `BonusSet.HP) addition. The cached base is not itself the right place to persist a percentage boon; changing `modBonusHP` or `BonusSet.HP` on every recalculation risks cumulative stacking unless the value is derived from a stable base.
- `CharacterSheet.h()I` already includes flat armor bonuses from `BonusSet.armor`. A +2-per-level armor boon could conceptually be another derived flat term, but adding it to the shared BonusSet instance may affect companion/NPC sheets or other consumers if ownership is not checked.
- `CharacterSheet.o()I` has distinct hardcoded-weapon, ranged and melee branches. Any +1% critical boon must be applied after those branches to avoid missing hardcoded weapons or applying the modifier twice through the existing ranged/melee multipliers.
- `SheetBonus.b()` currently returns multipliers for Rapid Fire/Flurry. A future boon multiplier must compose multiplicatively with those effects, not replace their return values.
- `Character.z0()F` is private and used internally by Character movement logic. No external call sites were found in the archive. It is a candidate for a narrowly scoped in-method hook, but it is not yet verified whether applying the modifier there has the intended behavior for all actor states.
- The family-damage boon is not a CharacterSheet stat. Active attack construction `CharacterSheet.a(FIZZ)DamageData` happens before the target's enemy family is known. Therefore it cannot correctly apply a target-family bonus at construction time. It needs a target-aware point in the active damage pipeline, after attacker and target are both known and before final HP damage is committed. The exact safe insertion point remains unresolved.

### Current recommendation

1. Implement general boons as derived, Player-scoped modifiers in a new helper, with small hooks at verified calculation seams.
2. Keep the base `CharacterStats` cache and existing `BonusSet` values unchanged; derive bonus levels from the Trials-owned persistent keys at read time.
3. Treat attack speed and movement speed as separate follow-up prototypes because their internal timing semantics differ from ordinary additive stats.
4. Defer family damage until the target-aware damage path is fully mapped.
5. Do not port the Hybrid reward UI's call to Player inventory recalculation until the active recalculation path is verified; the active Player methods have different responsibilities and the old method name must not be copied.

### CONFIRMED
- `CharacterSheet.B()I` is the active max HP getter and includes `BonusSet.HP`.
- `CharacterSheet.h()I` is the active armor getter and includes `BonusSet.armor`.
- `CharacterSheet.o()I` is the active weapon critical chance getter with separate melee/ranged modifier branches.
- `CharacterSheet.H()I` computes weapon speed through `SheetBonus.b()`.
- `SheetBonus.b()` currently implements Rapid Fire and Flurry speed multipliers.
- Character movement uses `speedModifier` and private `Character.z0()F`; Player and NPC override `h0()` differently.
- No active enemy-family damage bonus path equivalent to Hybrid `DungeonTrials.outgoing()` was identified in this pass.

### UNRESOLVED
- Whether Hybrid's attack-speed +2% means increasing attacks per second or reducing the game's attack-delay value; this must be resolved from Hybrid's actual call sites and UI text before choosing multiplier direction.
- Exact Player-only guard available at each proposed CharacterSheet hook without relying on a global singleton in contexts where non-Player sheets are being queried.
- Whether `Character.z0()F` is the correct movement-speed integration point for Player pathfinding, animation and all movement states.
- Exact active target-aware damage commit hook for family-specific bonuses.
- Active recalculation method to refresh current HP after a max-HP boon is chosen without healing or damaging the Player unintentionally.

No Smali, rules, assets, APK or gameplay state modified or tested.


### Follow-up: attack-speed direction and HP refresh semantics

The previous pass left the attack-speed multiplier direction unresolved. The active call chain resolves it:

- `CharacterSheet.H()I` returns the weapon speed value after multiplying `WeaponStats.speed` by `SheetBonus.b()`.
- Attack timing converts this value through `Rules.b(I)F`, whose implementation is exactly `10.0f / speed`.
- The resulting value is compared against elapsed attack time and is also used to schedule the ATTACK action duration.

Therefore a higher `CharacterSheet.H()` value means a shorter attack interval and faster attacks. The Hybrid +2% attack-speed boon should compose as an increasing multiplier on the H value, e.g. a derived `1 + 0.02 * level` factor, while preserving Rapid Fire and Flurry multipliers. The exact level cap and rounding policy should follow the Hybrid boon code, not be invented.

The movement-speed method was also identified precisely: the code previously described as private `z0()F` is actually public `Character.I()F`. It applies the actor's `speedModifier`, slowed/rooted/speed status multipliers and `h0()`. This is a much better candidate for a derived Player-only movement modifier than changing `speedModifier` or Spawn defaults. The method is used internally by Character movement code; no external callers were found in the current archive.

Max-HP refresh requires particular care:
- `CharacterStats.h()I` returns `missingHP`, not current HP.
- `CharacterSheet.R()V` reads that missing-HP value and passes it to `CharacterSheet.j(I)V`.
- `j(I)V` calls `CharacterStats.d(I)V`, which subtracts the supplied amount from `missingHP`, clamping at zero.
- `CharacterSheet.R()V` then calls `c0()V`, which resets missing mana to zero.

Thus `CharacterSheet.R()` is not a harmless cache refresh: it fully restores missing HP and clears missing mana. It must not be called simply because a max-HP boon was selected. The max-HP getter `B()I` reads the cached base plus live additions, so a derived percentage bonus can be reflected without mutating the base cache. Preserve the existing `missingHP` value so current absolute HP does not unexpectedly jump.

### Updated CONFIRMED
- Attack timing uses `Rules.b(speed) = 10.0f / speed`; larger `CharacterSheet.H()` values mean faster attacks.
- Attack-speed boon can be composed multiplicatively at the existing `SheetBonus.b()` seam, subject to Hybrid's exact level scaling and rounding.
- Effective Character movement speed is calculated by public `Character.I()F`, not private `z0()F`.
- `CharacterSheet.R()V` fully restores missing HP and clears missing mana; it is not a neutral stat-cache refresh.

### Updated UNRESOLVED
- Exact active helper integration and owner guard for Player-only bonuses, including the intended effect on companions.
- Exact Hybrid level cap/rounding for attack-speed and other boon stacks.
- Whether movement bonus should affect only the hero or also companions; Hybrid's player-side boon behavior should be checked before deciding.
- Whether max-HP boon should preserve absolute current HP or preserve the current HP percentage; the safe default for a derived getter is preserving absolute HP by leaving `missingHP` unchanged.


## Dungeon Trials follow-up: exact Hybrid boon formulas and family mapping seam

This section cross-checks the Hybrid implementation directly against the active archive. It refines the previous integration map and does not authorize implementation by itself.

### Exact Hybrid boon scaling

Hybrid `DungeonTrials.STEP` is the following table, indexed by the boon ID:

| Boon key | STEP per stack | Formula |
|---|---:|---|
| `aspd` | 2 | Attack-speed multiplier = `1 + (level × 2) / 100` |
| `hp` | 3 | Max HP = `baseMaxHp × (100 + level × 3) / 100` using integer division |
| `crit` | 1 | +1 critical chance point per stack |
| `armor` | 2 | +2 defense points per stack |
| `mspd` | 2 | Movement-speed multiplier = `1 + (level × 2) / 100` |
| `undead` | 5 | +5% outgoing HP damage per stack against Undead |
| `beasts` | 5 | +5% outgoing HP damage per stack against Beasts |
| `people` | 5 | +5% outgoing HP damage per stack against People |
| `monsters` | 5 | +5% outgoing HP damage per stack against Monsters |

The saved value is a stack count, not the final bonus amount. `boonValue(id)` multiplies that count by the corresponding STEP. Choosing a boon increments its stack count by exactly one.

Hybrid applies all general boons only when the supplied CharacterSheet is the current Player's exact sheet object. It does not grant these bonuses to companion or NPC sheets.

### Exact Hybrid integration points

Hybrid does not inject the general bonus formulas into the middle of the game's base-stat caches. It adds narrow calls through its `SetEffects` helpers:
- attack speed: `SetEffects.attackSpeed(sheet)` multiplies the existing set/item speed multipliers by `DungeonTrials.attackSpeed(sheet)`;
- defense: `SetEffects.armorBonus(sheet)` adds `DungeonTrials.armor(sheet)` to existing armor bonuses;
- critical chance: `SetEffects.critBonus(sheet)` adds `DungeonTrials.crit(sheet)`;
- movement: `SetEffects.moveSpeed(sheet)` multiplies the existing movement modifiers by `DungeonTrials.moveSpeed(sheet)`;
- max HP: Hybrid `CharacterSheet.getMaxHp()` passes its already-computed base value to `DungeonTrials.maxHp(sheet, base)`;
- family damage: `SetEffects.modifyIncomingSets(target, source, damage, data)` calls `DungeonTrials.outgoing(source, target, damage)` after confirming positive HP damage and before the remaining incoming/set-effect modifiers.

The active archive has no `Rules/SetEffects.smali`. Do not copy the entire Hybrid SetEffects class: it is also the armor-set and ItemPowers integration layer, both of which are separate systems and outside this Trials boon task. The active port should use a small Trials-specific helper and hook only the corresponding active calculations.

### Active family-classification compatibility

Hybrid `MobAbilities.familyOf(Spawn)` derives the detailed family from these Spawn fields:
- `spawn_ID`;
- `attributes` (raw bracket-tag string);
- `spriteName`;
- `characterclass`.

The current active `Spawn.smali` exposes all four fields with the same names and compatible types. The active NPC also stores `spawn_id`, and active `Rules.d(String)Spawn` resolves a Spawn by ID. This gives a concrete, verified route to a Trials-owned family classifier without needing to recreate Hybrid MobAbilities or its AI behavior.

Hybrid `DungeonTrials.kindOf(Family)` then groups detailed families into the four reward families:
- Undead: Skeleton, Zombie, Ghost, Death Knight, Lich, Vampire, Shadow.
- Beasts: Canine, Cat, Big Beast, Vermin, Spider, Insect, Snake, Worm, Werewolf.
- People: Goblin, Goblin Chief, Goblin Caster, Orc, Orc Chief, Hobgoblin, Bandit, Soldier, Caster, Monk, Batrax.
- Monsters: all remaining detailed families, including NONE/default, constructs, elementals, dragons, demons, giants, trolls and wyverns.

This grouping is the Hybrid switch-map behavior, not a proposed active game taxonomy. The active Spawn schema supports the same classifier inputs, but the active world/rules data tables were not included in the current Smali ZIP. Therefore the algorithm's field compatibility is confirmed, while exact per-spawn classification parity against the active game data remains unresolved.

### Active family-damage hook candidate

The active `Character.a(Damage, senderId, critical, itemId)V` is the receiving Character's damage-processing method. It receives the Damage object and sender actor ID, and its current body resolves the sender through GameLevel actor lookup in several branches. This is a plausible target-aware location for the Trials family-damage modifier because both the receiving NPC and the source actor can be identified there.

Do not hook attack construction `CharacterSheet.a(FIZZ)DamageData`: it runs before the target is known. The family bonus must be applied only when:
- source is the Player;
- target is an NPC;
- `Damage.hp > 0`;
- the target's Spawn resolves and its family maps to one of the four Trials categories;
- the matching family boon stack is positive.

The exact insertion point in the active damage method remains open because damage processing includes critical, item-attribute, mitigation, resistance and other modifiers. The Hybrid code applies the family bonus early in its incoming-modifier stage, before the rest of that stage; the active method's corresponding ordering must be compared carefully before a hook is selected.

### CONFIRMED
- Exact Hybrid STEP values and formulas are verified in `DungeonTrials.smali`.
- General boons are Player-sheet-only by identity comparison with the current Player sheet.
- Hybrid uses separate narrow SetEffects helper calls for attack speed, armor, crit, movement and outgoing family damage; max HP is applied to the computed base value in CharacterSheet.
- Active `Spawn` exposes `spawn_ID`, `attributes`, `spriteName` and `characterclass`, matching the Hybrid classifier inputs.
- Active `NPC.spawn_id` and `Rules.d(String)Spawn` exist.
- Active `Rules/SetEffects.smali` is absent.
- Active receiving damage method accepts Damage and sender ID; target-aware family modification is feasible in principle.

### UNRESOLVED
- Exact family parity for every active Spawn because active world/rules data tables are not in the current Smali ZIP.
- Final insertion point/order for family damage in active `Character.a(Damage, senderId, critical, itemId)V`.
- Active owner guard implementation and whether any boon should extend to companions; Hybrid general boons are Player-only.
- Whether the active inventory recalculation method is required after adding only derived getter modifiers. The active archive has no named `CharacterInventory.recalculate()` method; do not copy that Hybrid call blindly.

No Smali, rules, assets, APK or gameplay state modified or tested.


### Family damage follow-up: compare Hybrid and active incoming-damage call sites

The Hybrid call path is now exact:
- Hybrid `Character` resolves the incoming attack's source object, damage object and DamageData.
- It calls `SetEffects.modifyIncoming(target, source, damage, damageData)`.
- That wrapper calls `modifyIncomingSets`.
- `modifyIncomingSets` rejects null target/sheet, non-positive HP damage and DamageData marked `setProc`.
- It then calls `DungeonTrials.outgoing(source, target, damage)` before the remaining incoming/set-effect modifiers.
- `DungeonTrials.outgoing` further requires source `instanceof Player`, target `instanceof NPC`, positive HP damage, a resolved MobAbilities family and a positive matching boon value.

The active archive has no equivalent SetEffects wrapper. Its receiving-side entry is `Character.a(Damage, senderId, critical, itemId)V`. This method receives the target as `this`, the mutable Damage object, and sender actor ID. It resolves the source Character from the sender ID via `GameLevel.a(I)Character` in the normal-damage flank/attribute path, and resolves a MapSprite via `GameLevel.d(I)MapSprite`. Thus the active method has the required target/source identity information, but the source resolution is currently branch-local rather than a single common local available at method entry.

### Hook-placement consequence

A new helper can accept `(target Character, Damage, senderId)`, resolve the source through the active GameLevel actor lookup, and enforce Player-to-NPC-only behavior. However, do not insert it blindly at method entry:
- the method has an early immunity/dead-state path;
- some damage is halved or modified by critical defense, flank, item attributes and other effects;
- the active method does not receive Hybrid's DamageData `setProc` marker;
- sender IDs can be propagated through projectiles and MapEffects, so an owner ID does not prove that the damage is a direct weapon hit.

The next required comparison is a call-site census of active `Character.a(Damage, senderId, critical, itemId)V` callers, classified by direct melee/ranged, projectile, MapEffect, trap and scripted sources. The implementation must then decide whether Player-owned environmental damage is intended to receive family boon scaling and how to exclude secondary proc damage if Hybrid's `setProc` exclusion is to be preserved.

### Updated status
- CONFIRMED: active receiver-side damage method has target, Damage and sender ID; source actor lookup exists.
- CONFIRMED: Hybrid family scaling is applied in the incoming modifier stage after positive-damage/SetProc guards and before the remaining set-effect modifiers.
- UNRESOLVED: active per-source call-site coverage and correct insertion order; direct versus Player-owned environmental/proc behavior.


## Dungeon Trials family boon: active HIT-event audit

### Why the common damage method is not the preferred integration point

The archive-wide census still finds 13 calls to active `Character.a(Damage, int, boolean, int)`. Their distribution is:
- NPC and Player overrides: 2 `invoke-super` delegations;
- recursive component-damage calls inside Character: 4;
- ScriptedAction: 6;
- MapEffect: 1.

This is not a census of 13 independent attack sources. The six ScriptedAction branches are the environmental/script commands `LoseHPDeath`, `LoseHPCold`, `LoseHPfire`, `LoseHPToxic`, `LoseHPshock`, and `LoseHP`; they construct a Damage and call the common damage method directly. They do not enter the normal actor-to-actor `HIT` message path at those call sites. The four Character-internal calls are recursive damage components (including additional damage types), not new attacker actions.

### Active central HIT receiver

The active archive has a much better source-aware boundary:
- `Character.a(String, int, String, DamageData)V` stores a non-null incoming DamageData in `Character.receivedDamage`, then delegates to `Character.a(String, int, String)V`.
- In the latter method, the `HIT` branch begins at the `HIT` comparison around line 7153 of the current archive. At that point `p0` is the receiving/struck Character, `p2` is the sender actor ID supplied by MessageRouter, and `receivedDamage` is the associated DamageData.
- The branch checks that DamageData exists, processes the received hit and its damage components, then invokes the existing PassiveSchoolXP hit callbacks. This is the closest active equivalent to Hybrid's `SetEffects.onHit(attacker, target, DamageData)` boundary.

The event direction is important: a Character sends `HIT` to the actor ID of the target. MessageRouter resolves the receiver and passes the sender ID into that receiver's Character message handler. Thus the receiver can resolve the attacker by `p2` and can inspect the target as `this`.

### HIT-event source census and implications

- Normal Character attacks create DamageData through CharacterSheet and send `HIT` to each target. These are the ordinary actor attack path.
- Projectile collision resolves `Projectile.owner_id` to the owner GameObject and sends the stored Projectile.damageData as `HIT` from that owner to the target. Player-owned projectiles therefore retain Player attribution.
- Trap collision uses the trap's owner ID when one exists: it resolves the owner and sends the trap DamageData as `HIT` from that owner. If there is no owner, the Trap itself sends the message. Therefore a player-owned trap can appear as Player-attributed damage, while an unowned trap does not.
- MapEffect with positive `owner_id` resolves the owner and sends `HIT` with its DamageData to the target. With no resolvable owner it falls back to direct `Character.a(Damage, 0, false, 0)`, which has no Player attribution.
- Active `SkillButton` code (`e/a/d/m1.smali`, source marker `SkillButton.java`) sends two DamageData HIT events from its actor to hostile targets in one AoE path; a second, additional event is sent to Undead targets. The exact skill identity and whether the second packet should be considered a proc for Dungeon Trials bonus purposes need separate confirmation.
- Active `MyMod.stormStrike(DamageData, Character, Character, int)` is explicitly invoked from the Character attack path and creates secondary shock DamageData HIT events from the attacking Character. These are proc-like secondary damage and must not silently receive the family boon a second time if the intended Hybrid `setProc` exclusion is preserved.

### DamageData compatibility limitation

Active `DamageData` fields are `critical`, `damages`, `procs`, `surprised`, and `weapon_item_id`. There is no active `setProc` field matching Hybrid's `DamageData.setProc` guard in `SetEffects.onHit`. The active `procs` list contains DamageEffect metadata and is not proven equivalent to Hybrid's boolean source marker; do not treat a non-empty `procs` list as a drop-in replacement.

This is the remaining critical blocker for exact Hybrid parity. The active mod has at least one explicit secondary HIT-event generator (`MyMod.stormStrike`) that can be identified and marked separately. Other player-owned MapEffect/Trap events may legitimately count as outgoing Player damage under Hybrid's visible `outgoing()` predicate, which checks Player attacker, NPC target, positive HP damage and the proc flag; it does not otherwise restrict the source to melee or projectile attacks.

### Integration recommendation

For an eventual family boon:
1. Use the active Character `HIT` receiver as the source-aware entry point, not the generic damage method.
2. Resolve sender `p2` through the active actor lookup and require the resolved source to be an actual Player, matching Hybrid's `instance-of Player` rule. Do not automatically include companions.
3. Require the receiving actor to be an NPC and the relevant Damage HP component to be positive.
4. Add an explicit active-side proc marker or narrowly scoped suppression for known secondary events such as `MyMod.stormStrike`; do not infer proc status from DamageType or DamageData.procs.
5. Preserve the per-event DamageData object and apply the family multiplier once to each eligible positive HP component/event. Avoid modifying the common damage method, where recursive component calls could multiply the same logical hit more than once.

This is an architectural recommendation from static source inspection only. No code was changed and no runtime behavior was tested.

### CONFIRMED
- Active Character message handling has a central `HIT` branch with receiver Character, sender ID and `receivedDamage` available together.
- Active Projectile preserves owner attribution through `owner_id`.
- Active Trap and MapEffect preserve owner attribution when an owner actor resolves.
- Unowned MapEffect uses direct damage with sender ID zero.
- Active DamageData has no Hybrid-equivalent `setProc` boolean.
- `MyMod.stormStrike` creates secondary HIT events from the attacking Character.
- Six ScriptedAction direct-damage branches are `LoseHPDeath/Cold/fire/Toxic/shock/HP`, separate from ordinary HIT-event dispatch.

### UNRESOLVED
- Exact identity and proc semantics of the two-packet SkillButton AoE path.
- Whether every secondary HIT generator beyond `MyMod.stormStrike` is represented in the current census.
- Whether Hybrid's proc marker was set on all secondary effect types that should be excluded.
- Runtime validation of the central HIT hook ordering and whether applying the multiplier before existing passive/set-effect callbacks reproduces Hybrid ordering.

## Dungeon Trials family classifier: deeper source audit and SkillButton AoE classification

### Hybrid classifier inputs and precedence

The full Hybrid \`MobAbilities.familyOf(Spawn)\` method was inspected, rather than relying only on its method signature. It performs these operations:

1. Null Spawn returns \`Family.NONE\`.
2. It reads \`spawn_ID\`, \`attributes\`, and \`spriteName\`, replacing null strings with empty strings and lowercasing the values with \`Locale.ENGLISH\`.
3. It checks \`characterclass\` for \`CLERIC\` or \`WIZARD\`, which sets a caster-class discriminator used by later humanoid classification.
4. It evaluates ordered rules against the normalized spawn ID, sprite name and raw attribute tags. Recognized bracket tags include \`[robot]\`, \`[vampire]\`, \`[shapechanger]\`, \`[shadow]\`, \`[undead]\`, \`[ghost]\`, \`[goblin]\`, \`[orc]\`, \`[regeneration]\`, \`[giant]\`, \`[outsider]\`, \`[beast]\`, and elemental tags. It also recognizes explicit name fragments for dragons/wyverns, undead subtypes, goblin/orc variants, demons, constructs, elementals, minotaurs, Batrax, monks/casters/humanoids and animal families.
5. The order matters: earlier explicit tags/name rules win before the generic humanoid and animal fallbacks. The classifier is not a single lookup by spawn ID and must not be simplified to a race or faction check.

The Hybrid \`any(String, String[])\` helper is used for grouped name-fragment checks. The classifier uses Spawn metadata, not the runtime NPC display name. This avoids localization/display-name dependence.

### Dungeon Trials four-way grouping, verified from the switch map

The exact \`DungeonTrials.kindOf(Family)\` switch-map was inspected. Its four return values correspond to the boon keys \`undead\`, \`beasts\`, \`people\`, and \`monsters\`:

| Trials family | Detailed Hybrid families mapped to it |
|---|---|
| Undead | SKELETON, ZOMBIE, GHOST, DEATH_KNIGHT, LICH, VAMPIRE, SHADOW |
| Beasts | CANINE, CAT, BIGBEAST, VERMIN, SPIDER, INSECT, SNAKE, WORM, WEREWOLF |
| People | GOBLIN, GOBLIN_CHIEF, GOBLIN_CASTER, ORC, ORC_CHIEF, HOBGOBLIN, BANDIT, SOLDIER, CASTER, MONK, BATRAX |
| Monsters | Every other detailed family, including NONE and the remaining dragon, wyvern, troll, giant, demon, construct, robot and elemental families |

The default branch maps to \`monsters\`; it does not mean the classifier proved that an unknown Spawn is biologically or narratively a monster. This is simply Hybrid's fallback boon category.

### Active archive field and lookup audit

The current active archive exposes the same four Spawn fields and types required by \`familyOf\`:

- \`Spawn.spawn_ID: String\`
- \`Spawn.attributes: String\`
- \`Spawn.spriteName: String\`
- \`Spawn.characterclass: Rules.CharacterClass\`

It also exposes \`NPC.spawn_id: String\` and the public static resolver \`Rules.d(String): Spawn\`. The resolver iterates the active Spawn registry and compares the normalized requested ID with each \`Spawn.spawn_ID\`. A new Trials-owned helper can therefore resolve the runtime NPC's Spawn and classify its metadata without adding fields to \`Spawn\` or copying the Hybrid MobAbilities system.

The archive-wide reference census shows these four Spawn metadata fields are sparsely accessed by active code outside Spawn/Rules/NPC. That is not a compatibility problem by itself, but it means there is no existing active family classification service to reuse.

**Data limitation:** the current active upload is Smali-only. It contains the Spawn schema and resolver, but not the active world/rules Spawn records that provide the actual \`spawn_ID\`, \`attributes\`, \`spriteName\` and \`characterclass\` values. The recovered Hybrid archives include world spawn tables, but those are not a substitute for the active game's data. Therefore no claim of per-spawn parity can be made until the matching active rules/world data archive is available and compared.

### SkillButton two-packet AoE: exact identity

The previously unresolved two-packet AoE path is now identified in active \`e/a/d/m1.smali\` (\`SkillButton.java\`) as **Sacred Fire**:

- The method creates two separate \`DamageData\` objects, both using the Fire damage type.
- The first packet is sent as a \`HIT\` to every hostile target in the Sacred Fire area.
- After that first packet, the code resolves each target and checks \`MapActor.a("undead")\`.
- Only targets with the \`undead\` tag receive the second, additional Fire \`HIT\` packet.
- The two packets carry separately calculated HP values. They are separate events, not a single DamageData with two damage components.

The constructor boolean used by these packets is not a proc marker. Active \`DamageData(DamageType, int, boolean)\` forwards that boolean to \`Damage\`, where it is stored as \`Damage.projectile\`. Sacred Fire passes \`false\` for both packets. The active DamageData class has no Hybrid-equivalent \`setProc\` field.

**Integration consequence:** Sacred Fire's Undead-only second packet is an intentional skill-specific extra damage event, not evidence of a generic secondary-proc flag. Under the visible Hybrid \`DungeonTrials.outgoing()\` predicate, each positive Player-to-NPC event would qualify unless its DamageData were explicitly marked \`setProc\`; the active Sacred Fire packets have no such marker. A future active family boon should not automatically suppress the second Sacred Fire packet merely because it is the second event. Whether the family bonus should scale both Sacred Fire packets remains a design choice, but source-level Hybrid parity points toward applying the modifier to both eligible packets.

### Updated status

**CONFIRMED**
- Active Spawn schema and \`Rules.d(String)\` provide all required classifier inputs and lookup.
- Hybrid family classification is ordered and uses normalized Spawn metadata, not runtime display names.
- Hybrid four-way grouping is exactly mapped by the switch table; unknown/NONE detailed families fall into the \`monsters\` boon category.
- The two-packet SkillButton AoE is Sacred Fire.
- Sacred Fire sends a normal Fire packet to each hostile in the area and an additional independent Fire packet only to targets tagged \`undead\`.
- The constructor boolean is \`Damage.projectile\`, not a proc flag; Sacred Fire passes false for both packets.

**UNRESOLVED**
- Exact Hybrid-vs-active family classification parity for actual Spawn records; active rules/world data is missing from the current Smali-only upload.
- Whether the active implementation should preserve the Hybrid behavior of applying family boon scaling to both Sacred Fire packets, or introduce a deliberate skill-specific exception.
- A general active-side proc marker/suppression policy for secondary HIT events other than the now-classified Sacred Fire packet and the already-identified \`MyMod.stormStrike\` path.

No Smali or gameplay code was changed. No APK build or runtime test was performed.

### Secondary HIT generator follow-up: Mage Barrier and ordinary skill attacks

A second proc-like active HIT source was found by scanning every active Smali literal \`"HIT"\` and opening the surrounding call sites.

#### Mage Barrier retaliation

Active \`Character.a(Damage, int, boolean, int)V\` contains a reactive Mage Barrier branch:

- It inspects the original attacker's \`WeaponStats.ranged\`; the retaliation branch proceeds only when the original attack is not ranged.
- It reads the defender's \`mage_barrier\` skill level and performs the level-dependent chance check.
- On success, it creates a separate Shock \`DamageData\` packet and sends a \`HIT\` from the defender (\`p0\`) to the original attacker (\`v2\`).
- It marks the original attacker with \`wasJustHitByMageBarrier = true\`, preventing immediate repeat reflection in the same exchange.
- The packet constructor passes \`false\` for the Damage boolean, which means \`Damage.projectile = false\`; it does not mark the event as a proc.

This is a genuine reactive secondary damage event. If the defender is the Player and the original attacker is an NPC, the central HIT receiver sees a Player sender and NPC target, so a naive family-bonus hook would scale the Mage Barrier retaliation as though it were an ordinary outgoing hit. Hybrid's \`setProc\` exclusion is the relevant parity concern, but active DamageData has no matching marker.

#### Ordinary skill attack packets

The remaining Character-originated HIT sends in \`Character.a(String, int, String)V\` belong to the normal attack/action branch. The nearby skill/action branches include the base attack, Cleave's additional target loop, Bash, Whirlwind and Charge. These are deliberate attack/action damage packets rather than the two identified reactive/secondary effect paths. They should not be globally suppressed merely because one action sends more than one HIT event or hits multiple targets.

#### Current active HIT source classification

| Source | Sender attribution | Classification for family-boon audit |
|---|---|---|
| Base Character attack and normal attack-skill branches | Attacking Character | Ordinary attack/action events |
| Cleave extra target hits | Attacking Character | Ordinary skill-generated attack events |
| Sacred Fire first packet | Skill user | Ordinary skill damage |
| Sacred Fire Undead-only second packet | Skill user | Intentional additional skill damage; not a generic proc marker |
| Player-owned Projectile | Projectile owner | Owner-attributed attack event |
| Player-owned Trap | Trap owner | Owner-attributed trap event |
| Player-owned MapEffect | MapEffect owner | Owner-attributed effect event |
| \`MyMod.stormStrike\` secondary Shock | Original attacking Character | Proc-like secondary event; suppression candidate |
| Mage Barrier retaliation Shock | Defending Character | Reactive proc-like secondary event; suppression candidate |
| Unowned MapEffect fallback | No actor sender (direct damage) | Not Player-attributed through central HIT |
| ScriptedAction \`LoseHP*\` calls | Direct damage call | Not an actor-to-actor HIT event |

The table classifies the observed active source paths, not a guarantee that no other dynamic message producer exists. The scan is based on explicit Smali HIT literals and the known sender/receiver message route.

#### Updated proc policy implication

The minimum known active suppression set now includes both \`MyMod.stormStrike\` and Mage Barrier retaliation. A helper that only checks sender type, target type and positive HP damage would incorrectly award family scaling to both when the Player is the sender. Sacred Fire's second packet is different: it is an intentional skill damage packet and should remain eligible unless a deliberate balance rule says otherwise.

No active source marker currently distinguishes these event classes in DamageData. A narrow source-specific suppression at the two known generation points is possible, but a general marker carried with each DamageData event would be more robust if more secondary generators are discovered. Any such marker must be added without changing the meaning of the existing \`Damage.projectile\` boolean or the \`DamageData.procs\` effect list.

### Complete active DamageData message-call census

A second pass searched the exact invocation signature \`GameObject.a(String, int, DamageData)V\` across all active Smali files. It found **15 call sites**:

| Source file / line | Count | Observed role |
|---|---:|---|
| \`Character.smali\` 5733, 5845, 6344, 6560, 6807, 7072 | 6 | Base attack, Cleave, Kick, Bash, Whirlwind and Charge attack/action packets |
| \`Character.smali\` 10815 | 1 | Mage Barrier reactive Shock retaliation |
| \`e/a/d/m1.smali\` 1842, 1866 | 2 | Sacred Fire ordinary and Undead-only extra packets |
| \`Projectile.smali\` 564, 642 | 2 | Projectile collision/owner-attributed hit routes |
| \`Trap.smali\` 728, 767 | 2 | Trap owner-attributed route and unowned Trap self-sender route |
| \`MapEffect.smali\` 895 | 1 | Owner-resolved MapEffect HIT route; its no-owner branch uses direct damage instead |
| \`MyMod.smali\` 304 | 1 | \`stormStrike\` secondary Shock event |
| **Total** | **15** | All direct invokes of this exact DamageData message signature |

This is a complete static call-site census for the exact invocation signature in the current active Smali archive. It does not prove that no code constructs an indirect message through a different wrapper or dynamically supplied message name, but the explicit \`HIT\` literals and this exact invocation census agree on the observed source set.

The six ordinary Character action packets should remain eligible under the ordinary Player-to-NPC family guard. The two Sacred Fire packets should be evaluated independently. The two known proc-like exclusions are Mage Barrier retaliation and \`MyMod.stormStrike\`. Projectile, Trap and MapEffect sources retain owner attribution where their owner resolves; the Hybrid predicate itself does not impose a melee-only restriction, so these should not be excluded solely by source class.

**Result:** the known active suppression problem is now bounded to two confirmed proc-like event generators, rather than an open-ended set of all secondary-looking damage events. A robust event marker is still preferable to inferring source type from damage type or the existing projectile flag.



## Dungeon Trials: active UI arbitration audit

This section compares Hybrid's offer/reward presentation gate with the current active UI and Stage implementation. Active archive: `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.

### Hybrid gate behavior

Hybrid `MobIntro.canShow()` returns true only when its own intro-card state is not active and `canShowNow()` succeeds. `canShowNow()` requires:

1. `GameHud` and its Stage exist.
2. No conversation is open.
3. HUD mode is zero.
4. Player exists and is not dead/disabled.
5. No visible top-level Scene2D `Window` actor is attached to the HUD Stage.

The Window scan uses `Stage.getActors()`, then tests `instanceof Window`, `Actor.isVisible()`, and `Actor.getStage() != null`.

Hybrid `DungeonTrials.offer()` calls this gate before pausing or opening the dialog. If blocked, it schedules another attempt at `now() + 1` and returns. The reward path also checks the gate; when blocked, it returns before clearing `rewardPending`, leaving the reward eligible for a later retry.

### Active UI equivalents

**CONFIRMED**

- Active `GameHud.getStage()` delegates to `Le/a/d/y;->J()Le/a/d/y;` followed by `Le/a/d/y;->a()Lcom/badlogic/gdx/scenes/scene2d/Stage;`.
- Active `Le/a/d/y` is the HUD singleton and stores the Stage in instance field `b`. The same Stage receives the top-level HUD actors and the dialogs opened through `Dialog.show(Stage)`.
- Active conversation UI class `Le/a/d/p` has superclass `Scene2D Window`. Therefore the Hybrid top-level visible-Window scan naturally detects an open active conversation.
- Active `InfoDialogBase` extends Scene2D `Dialog`, and its constructor sets the dialog modal. Active `HelpDialog` also extends `Dialog`. Both are Window descendants and are covered by the same scan when shown on the HUD Stage.
- Active `GameHud` itself has no conversation-open or HUD-mode getter. Its public methods are limited; there is no active `MobIntro` class in the current archive.
- Active `MapActor.N()Z` returns true exactly for `ActorState.DEAD` or `ActorState.DISABLED`. `Player` extends `Character`, and `Character` extends `MapActor`; the inherited predicate is therefore available for the Hybrid player-alive gate.
- Active `smali.zip` contains 4,936 entries and **zero non-Smali entries**. It cannot provide the active Spawn/rules data needed for classifier parity.

### Integration implications

The strongest active-compatible arbitration primitive is a small helper that obtains the current Stage through `GameHud.getStage()` and scans `Stage.getActors()` for visible, attached `Window` instances. This reproduces the most important Hybrid collision-avoidance rule without adding a new Stage, replacing the HUD, or maintaining a parallel dialog registry.

The Player existence/alive check can use the active Player reference and inherited `MapActor.N()Z`. The conversation check is covered by the Window scan because the active `ConversationWindow` extends `Window`.

**UNRESOLVED:** Hybrid's explicit `GameHud.getMode() == 0` condition has no direct public equivalent identified in the active GameHud wrapper. The visible-Window scan covers conversations and ordinary dialogs, but it does not prove that every non-window HUD mode or transient overlay is excluded. Before implementation, inspect the remaining active HUD mode/input state transitions and determine whether another state gate is required.

Do not use a simple `GameLevel.isPaused()` check as a substitute for the Hybrid gate: the gate is evaluated before Dungeon Trials itself pauses the game, and a paused state may have other causes. The offer retry must preserve Hybrid's defer semantics; the reward path must leave `rewardPending` intact while blocked.

No Smali or gameplay code was changed. No APK build or runtime test was performed.

### Updated status

**CONFIRMED**
- Hybrid's offer/reward UI gate and retry semantics are fully mapped.
- Active Stage access path is verified.
- Active conversations and dialogs are Window descendants and can be detected through the Stage actor scan.
- Active Player inherits the exact DEAD/DISABLED predicate through `MapActor.N()`.

**UNRESOLVED**
- Active equivalent of Hybrid HUD mode-zero gate.
- Actual active Spawn data and per-NPC classifier parity.
- Active proc marker/suppression design for Mage Barrier and `MyMod.stormStrike`.
- Whether to scale Sacred Fire's two independent packets identically (source-level Hybrid predicate suggests yes).


## Dungeon Trials UI arbitration: active HUD mode resolved

A follow-up audit of the active HUD singleton resolved the remaining mode gate.

### Active mode field and API

In active `Le/a/d/y` (source label `GameHUD.java`):

- Instance field `a:I` stores the current HUD mode.
- The constructor initializes `a = 0`.
- Public `p()I` returns this field directly.
- Public `c(I)V` assigns the requested mode to `a` and updates HUD actor visibility.
- Public `f()V` switches between the normal HUD and the alternate modes; when returning from mode 2 it sets mode 0 and unpauses the game.
- The active HUD singleton is `J()Le/a/d/y;`; its Stage getter is `a()Lcom/badlogic/gdx/scenes/scene2d/Stage;`.

This provides the active equivalent of Hybrid's `GameHud.getMode() == 0`: check `Le/a/d/y.J().p() == 0`. The zero state is the constructor/default gameplay HUD mode; modes 1 and 2 are alternate HUD presentations entered through `c(I)V`. Exact user-facing labels for modes 1 and 2 are not required for the gate.

### Complete active-compatible gate

The active implementation can now reproduce the Hybrid arbitration conditions without adding a parallel manager:

1. Resolve the existing HUD singleton and Stage.
2. Require `Le/a/d/y.p() == 0`.
3. Require Player to exist and `Player.N() == false` (inherited from `MapActor`; true means DEAD or DISABLED).
4. Iterate `Stage.getActors()`; reject if any top-level actor is a visible `Window` still attached to that Stage.

The visible Window scan detects the active ConversationWindow and ordinary Dialog windows. It is still useful even with the mode gate because conversations and modal dialogs are independent blockers.

**Result:** the Hybrid `MobIntro.canShowNow()` conditions now have a verified active-side mapping for Stage, HUD mode, Player alive/disabled state, and visible Window arbitration. The active archive has no MobIntro queue/state, so only the shared presentation gate is being mapped; no claim is made that the Hybrid intro-card queue itself exists in active.

No Smali or gameplay code was changed. No APK build or runtime test was performed.


## Dungeon Trials family classifier: ENB bestiary reference-data analysis

A relevant reference data file was located in the user's decompiled reference repository. This does **not** replace the missing active APK data and is not treated as proof of compatibility with the current Smali upload.

### Reference files and provenance

- ENB reference: `knightdx91-alt/Exiled-kingdoms/recovered_mods/enb/assets/assets/data/rules/bestiary.txt`
  - repository commit: `dd2c5a93dc454c0c4581137b9117e72cda4c9196`
  - blob SHA: `e97c3acd103769d3637d800655d98b6211146896`
  - 559 Spawn records.
- Base reference counterpart: `recovered_mods/base/assets/assets/data/rules/bestiary.txt`
  - same repository commit
  - blob SHA: `a07c52bdbd9f7f0375abae53b1973f53a9c19739`
  - 419 Spawn records.

The ENB reference has 140 additional Spawn IDs and no removed IDs relative to the base reference. Among shared IDs, 8 records differ in at least one classifier input (`attributes`, `sprite`, `class`, or `spawn_ID`). Only one of those 8 changes alters the four-way Dungeon Trials category:

- `stormknight_captain`: base attributes `[shield][toxic_aura]` classify as `SOLDIER` / People; ENB adds `[toxic_elemental]`, which classifies as `ACID` / Monsters.

This is direct evidence that small Spawn-data changes can change the family boon category even when the displayed NPC identity and character class remain unchanged.

### Exact Hybrid classifier applied to the ENB reference

The audit applied the ordered `MobAbilities.familyOf(Spawn)` rules and `DungeonTrials.kindOf(Family)` grouping from the supplied Hybrid Smali to all 559 reference records.

| Boon family | ENB reference records |
|---|---:|
| Undead | 75 |
| Beasts | 76 |
| People | 298 |
| Monsters | 110 |
| **Total** | **559** |

These are counts across all Spawn definitions, not counts of hostile NPCs or Dungeon Trials populations. They are reference-data statistics only, not verified active-game totals.

### Important classifier edge cases confirmed by the code and reference records

The helper `MobAbilities.any()` uses `String.contains()`, not exact token matching. The ordered checks therefore produce several non-obvious results:

- `vorator`, `vorator_matriarch`, and `vorator_grozza` become `VERMIN`: the earlier substring check for `rat` matches the ending of `vorator`, before the later `vorator` → `CAT` check can run.
- `dragon_priest` becomes `DRAGON` before the `[goblin]` attribute branch is reached.
- `hellhound` becomes `FIRE` because `[fire_elemental]` is evaluated before the beast-family mapping.
- `demonic_spider` and `C12_demonic_wolf` become `DEMON` because the `demon` substring check precedes the beast-family branch.
- `stormknight_captain` changes from People to Monsters solely because the ENB record adds `[toxic_elemental]`; the generic elemental branch defaults to `ACID` when it is not fire, ice, or shock.

These are Hybrid source behaviors, not corrections. A port intended to preserve Hybrid parity must preserve the order and substring semantics unless the user explicitly requests a balance/design change.

### Status and compatibility boundary

**CONFIRMED**
- The reference repository contains a distinct ENB bestiary with 559 records and a base counterpart with 419 records.
- 140 Spawn IDs are added in the ENB reference; none are removed relative to the base reference.
- 8 shared records change one or more family-classifier inputs; only `stormknight_captain` changes its four-way boon category.
- The Hybrid classifier's substring/order behavior produces the edge cases listed above.

**UNRESOLVED**
- Whether this exact ENB reference bestiary matches the data packaged with the user's active `smali.zip` build. The active upload is Smali-only and contains no data entries.
- Therefore the 559-record distribution must not be used as the active game's confirmed population or as a basis for final balancing.

Next required artifact for exact parity: the active build's `assets/data/rules/bestiary.txt` (or its containing assets/data archive).


## Dungeon Trials family damage: proc-event tagging feasibility

A follow-up audit traced the active HIT dispatch path and the two known secondary event generators. This determines whether Hybrid's `DamageData.setProc` exclusion can be reproduced without adding a field to the original active `DamageData` class.

### Active dispatch is synchronous for the relevant call form

**CONFIRMED**

1. `GameObject.a(String, int, DamageData)` delegates to the five-argument overload with empty text and delay `0.0f`.
2. `GameObject.a(String, int, String, float, DamageData)` passes the same `DamageData` reference to `MessageRouter.a(...)`.
3. `MessageRouter.a(...)` checks the delay. When it is zero, it immediately resolves the receiver with `GameLevel.c(receiverId)` and directly calls `receiver.a(name, senderId, data, damageData)`. It does not enqueue a delayed Message.
4. Active `Character.a(String, int, String, DamageData)` stores the exact incoming object reference in `Character.receivedDamage`, then delegates to the ordinary message handler.
5. The central `Character.a(String, int, String)` HIT branch reads that same `receivedDamage` object and clears the field after processing.

The relevant `stormStrike` and Mage Barrier sends use the zero-delay three-argument GameObject form. Their DamageData references therefore remain identifiable through the central HIT receiver during the same call stack.

### Secondary event source semantics

**Mage Barrier retaliation**
- The reflection creates a fresh Shock `DamageData` and sends it from the defending Character to the original attacker.
- When the defending Character is the Player and the original attacker is an NPC, the reflection is Player-attributed and targets an NPC. It therefore satisfies the visible outer conditions of the family-boon hook unless explicitly marked as proc.
- When the defender is an NPC, the reflected sender is an NPC and it does not satisfy the Player-attacker predicate. Tagging every Mage Barrier reflection is still safe and simpler than branching by sender.

**MyMod.stormStrike**
- The method receives the original `DamageData`, attacker Character, target Character, and effect parameter.
- It creates a new Shock `DamageData` for each eligible nearby NPC and sends a separate `HIT` from the original attacker to that NPC.
- If the original attacker is Player, these secondary hits are Player-attributed and satisfy the family-boon outer predicate. They are secondary/proc damage and should be excluded.
- The generated DamageData objects are fresh per target; they are not the original attack DamageData and do not inherit a reliable proc marker through `procs`.

### Candidate non-invasive marker

A helper-only identity tag is technically viable for these zero-delay send paths:

- New helper class owns an `IdentityHashMap<DamageData, Boolean>` (or identity-backed set).
- Sender hooks call `markProc(data)` immediately before the existing `GameObject.a("HIT", targetId, data)` call.
- The central HIT receiver calls `consumeProc(receivedDamage)` before applying any family multiplier. A consumed marker means skip only the family bonus; continue the game's normal damage and proc processing.
- Sender hook calls `clearProc(data)` after the synchronous send as a cleanup fallback in case the receiver actor cannot be resolved. If the receiver consumed it, this cleanup is a no-op.

This avoids changing the original `DamageData` layout and avoids misusing `DamageData.procs` or the projectile boolean. It also avoids a global boolean/depth flag that could accidentally suppress nested unrelated HIT events. The identity tag must be consumed exactly once and removed on both normal delivery and sender-side cleanup.

Potential hooks are narrowly scoped:
- one Mage Barrier reflection send in active `Character.smali`;
- the secondary send inside active `MyMod.stormStrike`;
- one central consume check at the start of the active Character HIT receiver.

**UNRESOLVED:** The identity-map helper design has not been implemented or runtime-tested. Exception-safe cleanup and any non-zero-delay future callers must be handled if the design is extended beyond the two confirmed zero-delay sources.

### Important non-proc distinctions

- Sacred Fire's second Undead-only packet is a separate intended skill-damage event, not a confirmed proc. Do not mark it with this suppression helper.
- Cleave's extra target hits are ordinary skill damage events and should remain eligible.
- Player-owned Trap/MapEffect events can satisfy the visible Hybrid predicate if their DamageData is not marked proc. Do not blanket-exclude them by source type.
- Active `DamageData.procs` remains an effect list, not a source/proc boolean.

No Smali or gameplay code was changed. No APK build or runtime test was performed.


## Dungeon Trials family damage: exact per-component insertion boundary

The Hybrid call chain was rechecked to establish whether the family multiplier applies once per HIT or once per Damage component.

### Hybrid source

The exact method is `SetEffects.modifyIncoming(Character target, Object attacker, Damage damage, DamageData data)` (not a whole-event `onHit` multiplier).

Its order is:

1. Require target and target sheet.
2. Require non-null Damage with `Damage.hp > 0`.
3. If DamageData is non-null and `setProc == true`, return.
4. Call `DungeonTrials.outgoing(attacker, target, damage)`.
5. Continue the other set-effect processing.

`DungeonTrials.outgoing` then checks Player attacker, NPC target, positive HP damage, resolves the target family, reads the matching boon level, and scales that individual `Damage.hp` by integer percentage arithmetic.

Therefore the family bonus is applied **per Damage component inside DamageData.damages**, not once to the aggregate DamageData and not once to the whole HIT event.

### Active equivalent loop

In the active central `Character.a(String, int, String)` HIT branch:

- `receivedDamage` is checked for null.
- The handler iterates `receivedDamage.damages`.
- For each Damage entry, it invokes `Character.a(Damage, senderId, critical, index)`.
- The current loop has the sender ID available as the HIT method parameter and the current DamageData object available through `receivedDamage`.

This is the exact place to call a new helper once per outer DamageData component, immediately before the existing `Character.a(Damage,...)` call. The helper should receive target Character, sender ID, current Damage, and the exact received DamageData.

Do **not** put the family multiplier inside the low-level `Character.a(Damage,...)` method: that method recursively applies component damage and is below the Hybrid insertion boundary. Doing so risks multiplying recursive child damage again.

### Proc tag lifetime at this boundary

For the two confirmed zero-delay secondary senders, the helper's identity marker can remain present throughout the synchronous receiver call. The per-component helper checks whether the exact DamageData object is marked; it skips the family multiplier for every component in that event. The sender clears the marker after the existing send call returns, with exception-safe cleanup required in implementation.

This also avoids consuming the marker on the first component and accidentally allowing the second component of the same proc event to receive the bonus.

**CONFIRMED:** the correct active insertion boundary is the outer HIT DamageData component loop, before each call to `Character.a(Damage,...)`.

**UNRESOLVED:** implementation details and runtime validation remain pending. No Smali was changed.


## Dungeon Trials family classification: Hybrid eligibility and NONE fallback

A deeper check of `MobAbilities.ensure()` found a behavior that must be preserved or explicitly changed by design decision. The family classifier is not applied to every NPC.

### Hybrid initialization semantics

**CONFIRMED**

- `MobAbilities.ensure(NPC)` creates and stores a `Mob` object in `CharacterSheet.effects.mob` before its eligibility checks.
- The new `Mob` constructor initializes `family = NONE`.
- `ensure()` only loads the Spawn and assigns `familyOf(Spawn)` when all three conditions hold:
  - NPC is not summoned;
  - NPC is not a companion;
  - NPC is hostile to the Player.
- Otherwise, the Mob object remains present with family `NONE`.
- The active NPC update path in Hybrid calls `ensure()` for each living NPC, so this default object is normally available before combat.
- `DungeonTrials.outgoing()` checks that `MobAbilities.mob(target.sheet)` is non-null, but it does **not** check `Mob.hostile`.
- `DungeonTrials.kindOf(Family.NONE)` falls through to index 9, and `BOON_KEYS[9]` is `monsters`.

Consequently, after Mob initialization, Hybrid can apply the Monsters boon to Player damage against a summoned NPC, a companion NPC, or a non-hostile NPC, because those targets retain family NONE and NONE maps to the Monsters boon. This is an observed Hybrid behavior, not an inferred intended design.

If Spawn lookup returns null, `familyOf(null)` also returns NONE, producing the same Monsters fallback.

### Active equivalents for the eligibility conditions

**CONFIRMED**

- Active `NPC.summoned` exists.
- Active `NPC.P()Z` is the full companion predicate:
  - `AI.b()Z` is true for `CompanionAI` (base AI returns false);
  - `Party.a(spawn_id, tag)Z` checks active/hidden companion and follower membership.
- This matches Hybrid `NPC.isCompanion()` plus `Party.hasFollower(spawn_id, tag)`.
- Active `NPC.I0()Z` only checks whether the AI instance is `CompanionAI`; it is **not** the complete companion predicate and must not be substituted for `NPC.P()Z`.
- Active `GameObject.i()Z` checks the NPC's world-faction array against Player faction code 100. Hybrid `MobAbilities.hostileToHero()` checks the same hostility relation through its differently named API.

### Porting implication

For strict Hybrid behavior, the active family helper should:
- classify Spawn only when target NPC is not summoned, `NPC.P() == false`, and `GameObject.i() == true`;
- otherwise return the equivalent of family NONE, which maps to the Monsters boon;
- also use NONE/Monsters if the Spawn lookup or family classification returns NONE.

This behavior may be undesirable as a game-design rule. Do not silently "fix" it during a compatibility port. Record it as a design choice and ask the user before changing the behavior.

**UNRESOLVED:** Hybrid's `MobAbilities.mob(sheet)` returns null if its per-NPC Mob object has not yet been initialized. The active helper can classify on demand, which could differ in the narrow interval between NPC creation and its first update. Normal NPC update calls `ensure()` before combat, but this timing edge has not been runtime-tested.

No Smali was changed. No APK build or runtime test was performed.


## Active HIT loop: register-level insertion feasibility

The active outer DamageData loop was inspected for a minimal hook that does not increase the existing method's register count.

**CONFIRMED**

- Method: `Character.a(String, int, String)V`.
- Current declaration: `.locals 14`.
- Outer component loop label: `:cond_39`.
- Current component: `v0` (`Damage`).
- The HIT sender ID is parameter `p2`; the method already copies it to `v13` immediately before each damage application.
- The received DamageData is held in `Character.receivedDamage`.
- In the component-loop region between `:cond_39` and `:cond_3b`, local register `v5` has no existing reads or writes and is available as a temporary.
- Both critical and non-critical branches converge from the same component and then call `Character.a(Damage, senderId, ...)`.

A single helper call can therefore be inserted after the Damage type null check and before the critical/non-critical branch:

- copy `p2` into `v13`;
- load `receivedDamage` into `v5`;
- call a static helper with `{p0, v13, v0, v5}`.

All four registers are within v0–v15, including physical `p0 == v14`. This requires no `.locals` increase and avoids the previously encountered high-register build failures. The helper signature would accept target Character, sender ID, current Damage, and current DamageData.

The hook runs once per outer DamageData component, before the existing damage application, and does not enter recursive child-damage calls. The existing critical/non-critical behavior remains untouched.

**Implementation caution:** this is an insertion design, not a patch. Before editing, re-open the exact current `Character.smali` and re-run the register/liveness check; any changed archive or preceding modifications invalidate this register observation.

### Family lookup performance

Active `Rules.d(String)Spawn` linearly scans the static `Rules.b` Spawn array and compares normalized `spawn_ID`. Because the helper runs once per Damage component, a new helper should cache the resolved four-way category by normalized Spawn ID after the first lookup. Spawn definitions are static during a normal game session; cache invalidation would only be needed if the rules table can be reloaded at runtime.

No Smali was changed. No APK build or runtime test was performed.


## Correction: why the family hook belongs in the outer HIT damage-list loop

The previous section's phrase "recursive low-level Damage method" was imprecise. The active `Character.a(Damage, int, boolean, int)` method itself has no recursive self-call. The reason not to hook inside it is that the active HIT handler uses it for both the original DamageData components and the later DamageData effect-proc processing.

### Hybrid processing order

- Hybrid `Character.receiveDamage(Damage, ...)` invokes `SetEffects.modifyIncoming(target, attacker, damage, data)` once for each original Damage component.
- Hybrid `Character.handleMessage(HIT)` handles the `DamageData.damages` list through `receiveDamage`, then processes the separate `DamageData.procs` list afterward.
- Therefore the Dungeon Trials family multiplier is applied to original DamageData components, not to the subsequent DamageEffect proc damage.

### Active processing order

- Active `Character.a(String, int, String)` HIT branch first iterates `receivedDamage.damages`. Its two call branches (critical and non-critical) both invoke `Character.a(Damage, senderId, ...)`.
- After that loop, the same HIT handler iterates `receivedDamage.procs` and creates/applies additional Damage effects through two more calls to `Character.a(Damage, ...)`.
- The low-level `Character.a(Damage, ...)` method itself has no recursive self-call, but it is shared by both phases.

Therefore placing the family helper inside `Character.a(Damage, ...)` would also multiply DamageEffect proc damage. That would not match Hybrid's `SetEffects.modifyIncoming` placement.

**The correct active insertion point remains the outer `:cond_39` loop over `receivedDamage.damages` only**, immediately before the critical/non-critical branch. Do not add the helper to the later `receivedDamage.procs` loop. This is a per-component hook and preserves the separation between base damage and post-hit effect procs.

No code changed. This correction supersedes the earlier wording about recursive child damage.


## Correction: Mage Barrier is NOT excluded by Hybrid setProc

The earlier proc-tagging section incorrectly grouped Mage Barrier retaliation with proc damage. A direct Hybrid-source check disproves that assumption.

### Hybrid Mage Barrier behavior

- Hybrid `Character.receiveDamage()` creates a fresh Shock `DamageData` for Mage Barrier reflection.
- It sets `wasJustHitByMageBarrier` on the original attacker before sending the reflection.
- It does **not** write `DamageData.setProc = true` for this reflection.
- A fresh DamageData constructor leaves `setProc` false by default.
- Therefore, when the Player is the defending character and reflects Shock damage to an NPC attacker, the reflected HIT is Player-attributed and remains eligible for `DungeonTrials.outgoing()`.
- If the defender is an NPC, the reflection sender is an NPC and the normal Player-attacker predicate excludes it anyway.

**Correct behavior for a strict Hybrid port:** do not tag or suppress Mage Barrier retaliation. The family boon should apply to Player-originated Mage Barrier reflection against an NPC, matching the visible Hybrid call path.

### Active MyMod.stormStrike status

The active `MyMod.stormStrike` source is not present in the supplied Hybrid archive under `stormStrike`, `storm_strike`, or equivalent literal names. It creates a separate Player-attributed Shock HIT in the active mod, but there is no verified Hybrid counterpart to establish whether that event should be excluded.

**UNRESOLVED DESIGN CHOICE:** if the user wants all secondary mod-generated strikes excluded, mark `stormStrike` as a proc in the helper. If strict Hybrid-visible behavior is the only authority, do not invent an exclusion rule for a source that does not exist in Hybrid. This decision must be made before implementation.

The previous suggestion to add a Mage Barrier marker hook is withdrawn. The helper-only identity tag remains a possible mechanism for `stormStrike` only, if the user chooses to suppress it.


## Active data recovery: current Library rules archive and latest Smali baseline

This section supersedes earlier statements that active Spawn data was unavailable. The current Library was browsed and the latest available rules archive was recovered.

### Active Smali baseline

Latest available Library archive:
- `smali(20261119-083834).zip`
- size: 5,630,815 bytes
- SHA-256: `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`
- 4,937 ZIP entries, 4,720 Smali files, zero non-Smali entries.

Compared with the previously analyzed `smali.zip` (SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`):
- one added file: `CompanionHighlightDebug.smali`;
- three changed files, all Grimoire UI;
- no removals.

The following Dungeon Trials audit-critical files are byte-identical between the two archives: `Character.smali`, `NPC.smali`, `GameObject.smali`, `Spawn.smali`, `Rules.smali`, HUD singleton `e/a/d/y.smali`, `DamageData.smali`, and `MyMod.smali`. Therefore the earlier method-level Dungeon Trials findings remain valid against the latest Smali archive.

### Active rules data recovered

Latest available Library rules archive:
- `rules(8).zip`
- size: 280,505 bytes
- SHA-256: `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`
- 30 entries, including `rules/bestiary.txt`.

The standalone Library file `bestiary(2).txt` is byte-identical to `rules(8).zip!/rules/bestiary.txt`:
- size: 110,167 bytes
- SHA-256: `0f27ec1c812c6c6f0bb2c779751bdcce27aae3fd8533a2196b2ad0604a39a6e5`.

The active Rules parser maps the TSV columns to the exact Spawn fields used by Hybrid:
- column 0 `spawn_ID` → `Spawn.spawn_ID`;
- column 2 `class` → `Spawn.characterclass` through `Rules.a(String)CharacterClass`;
- column 9 `attributes` → `Spawn.attributes`;
- column 11 `sprite` → `Spawn.spriteName`.

Active `Rules.d(String)Spawn` resolves records by normalized Spawn ID. The current active data and the active Smali field/parser schema are therefore directly available for a compatibility audit.

### Exact active family distribution

Applying the ordered Hybrid `MobAbilities.familyOf(Spawn)` and `DungeonTrials.kindOf(Family)` rules to all 607 active Spawn records:

| Boon family | Active records |
|---|---:|
| Undead | 80 |
| Beasts | 84 |
| People | 322 |
| Monsters | 121 |
| **Total** | **607** |

These are all Spawn definitions, not just hostile NPCs or Dungeon Trials populations.

### Difference from the GitHub ENB reference

The previously used GitHub ENB reference bestiary has 559 records. Compared with the active `rules(8).zip` data:
- active data has 48 additional Spawn IDs;
- there are no IDs present only in the GitHub ENB reference;
- 28 shared records differ in one or more classifier inputs (`spawn_ID`, `attributes`, `sprite`, `class`);
- only one shared record changes the four-way boon category: `familiar_2`.

For `familiar_2`, the GitHub reference has `[outsider][shock_elementa]`, which falls through to `BIGBEAST` / Beasts. Active data has `[outsider][shock_elemental]`, which matches the elemental branch and resolves to `SHOCK` / Monsters. The other 27 shared-record input differences do not change the four-way boon category.

The earlier 559-record distribution (Undead 75, Beasts 76, People 298, Monsters 110) is superseded for the active build by the 607-record distribution above.

### Active data status

**CONFIRMED:** current Library rules data is available and matches the active Spawn parser schema. Exact active family distribution is now known. The GitHub ENB data remains a reference only and is demonstrably not byte/data-identical to the active rules archive.

**REMAINING COMPATIBILITY CAVEAT:** the latest available rules archive is dated 2026-11-16 while the latest available Smali archive is dated 2026-11-19. No newer rules archive exists in the current Library listing. The rules archive is the latest available project data baseline; if the APK assets were changed separately after 2026-11-16, that later change is not represented here.

No Smali was changed. No APK build or runtime test was performed.


## Active world data: dungeon spawn-table comparison

### Archive structure

Active `world(6).zip` contains 61 entries, including:
- `world/areas.txt`: 162 area records.
- `world/spawntables/list.txt`.
- 44 actual `world/spawntables/*.txt` spawn tables.

Hybrid `world_EK_Hybrid.zip` contains 130 area records and 27 actual spawn tables. Compared with Hybrid:
- active has 34 area IDs not present in Hybrid;
- Hybrid has 2 area IDs not present in active;
- active has 17 spawn tables not present in Hybrid;
- there are no Hybrid-only spawn-table filenames;
- of 27 common actual spawn tables, 25 differ and only `jabal_grotto_inner` and `roads_test` are byte-identical.

The active world data is therefore materially different from Hybrid. Hybrid's spawn-table composition must not be used as a proxy for current active dungeon populations.

### Dungeon-like table samples

The active bestiary classifier was applied to the Spawn IDs in these active tables:

| Active table | Rows | Family categories by row |
|---|---:|---|
| `lannegar_mine1` | 4 | People 4 |
| `jabal_grotto` | 3 | Beasts 1, People 2 |
| `jabal_grotto_inner` | 3 | People 3 |
| `troll_caves` | 3 | Monsters 3 |
| `skeletons` | 6 | Undead 6 |
| `skeletons2` | 4 | Undead 4 |
| `hobgoblin_ice` | 5 | People 3, Beasts 1, Monsters 1 |
| `jabal_spider` | 4 | Beasts 4 |
| `mirmek` | 4 | Beasts 4 |
| `ptroll_caves` | 3 | Monsters 3 |

These are Spawn-table row classifications, not actual mob counts, spawn probabilities, or confirmed DungeonTrials eligibility. Table entries can be conditional, unique, weighted, or overridden by map data. For example, `lannegar_mine1` includes `villager_male_green` with `town_lannegar` faction; it is not a hostile population member and would retain Hybrid `Family.NONE` if attacked, mapping to the Monsters boon after Mob initialization.

### Active vs Hybrid examples

| Spawn table | Active rows | Hybrid rows | Notable Hybrid-only entries |
|---|---:|---:|---|
| `lannegar_mine1` | 4 | 6 | `goblin_warchief`, `goblin_mudhex` |
| `jabal_grotto` | 3 | 4 | `spider_widow` |
| `troll_caves` | 3 | 5 | `troll_ancient`, `troll_stonehurler` |
| `skeletons` | 6 | 9 | `skeleton_dreadlord`, `rune_guardian`, `skeleton_marksman` |
| `skeletons2` | 4 | 9 | `skeleton_dreadlord`, `rune_guardian`, `zombie_plaguebearer`, `ghost_wailing`, `knight_fallen` |
| `hobgoblin_ice` | 5 | 8 | `hobgoblin_frostlord`, `sabercat_whitedeath`, `hobgoblin_rimecaller` |
| `jabal_spider` | 4 | 6 | `spider_broodmother`, `spider_widow` |

Active-only tables relevant to potential underground/dungeon content include `mirmek` and `ptroll_caves`. They do not have corresponding filenames in the supplied Hybrid world archive.

**UNRESOLVED:** the Library does not currently contain the active map/tiled-map resource archive needed to connect each interior `area_id` to its exact spawn table(s). The world data establishes the available tables and area IDs, but not the map-level assignment or actual population counts. The DungeonTrials `isDungeon()` gate still depends on runtime GameMap flags and current hostile actor count, not on table row count.



## Active-only Lightning Bolt splash: exact `MyMod.stormStrike` semantics

The active source of `MyMod.stormStrike` was traced to `Character.z0()V`, the Lightning Bolt projectile path. This is not a generic normal-attack proc.

### Confirmed behavior

- `Character.z0()` creates the Lightning Bolt projectile and invokes `MyMod.stormStrike(originalDamageData, caster, primaryTarget, skillLevel)`.
- `stormStrike` first increases the primary Damage component by 50%.
- It adds three independent chance-based DamageEffects to the original DamageData:
  - 50% chance for EffectType `b`, duration 2;
  - 30% chance for EffectType `e`, duration = supplied skill level;
  - 15% chance for EffectType `c`, duration 2.
- It has a separate 25% chance to generate the splash.
- Splash damage is half of the modified primary Damage HP value.
- It iterates active NPCs and excludes destroyed NPCs, the caster, and the primary target. It requires hostility between the candidate NPC and caster, distance at most 96 map units from the primary target, and caps the splash at five NPCs.
- For each splash target, it creates a fresh Shock DamageData with `Damage.projectile = false`, spawns the `shock` visual, and sends a separate Player/attacker-attributed `HIT` from the caster to that NPC.
- The splash is emitted in the projectile-creation path, not from the projectile collision callback; it is therefore triggered at cast/launch time rather than waiting for the primary projectile to land.

### Dungeon Trials interaction

This is an active-only secondary AoE spell packet. It is not represented by a Hybrid `stormStrike` method or literal equivalent in the supplied Hybrid archive. The active secondary DamageData has no `setProc` marker equivalent; its constructor boolean is only `Damage.projectile`.

If the family helper is inserted in the outer `receivedDamage.damages` loop, the splash HIT will be processed like any other Player-originated Shock DamageData and will receive the family boon against an NPC unless explicitly tagged.

**UNRESOLVED DESIGN CHOICE:** whether this Lightning Bolt splash should receive the family boon. Two coherent policies exist:
- *All Player-originated skill damage:* include it, as the splash is a deliberate secondary spell hit.
- *Direct-hit-only / proc exclusion:* tag the splash DamageData and skip the family multiplier, because it is a chance-based secondary AoE generated by the active mod.

Neither policy is proven by Hybrid source because Hybrid has no equivalent. Do not label suppression as a confirmed Hybrid compatibility requirement.


## Active TMX maps: exact area flags, spawn-table links and DungeonTrials candidates

The missing active map layer has now been recovered from the Project Library.

### Active and Hybrid map archives

- Active `tmx(4).zip`: 97,460,766 bytes, SHA-256 `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8`, 642 entries, 173 TMX maps.
- Hybrid `tmx_EK_Hybrid.zip`: 15,292,915 bytes, SHA-256 `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`, 489 entries, 137 TMX maps.

Map comparison:
- 131 map filenames are shared.
- 42 maps exist only in active; 6 exist only in Hybrid.
- Of the 131 shared maps, 61 are byte-identical and 70 differ.
- The active map set is therefore not a drop-in match for the Hybrid map set.

Six checked active TMX files are byte-identical to the GitHub ENB decompiled reference at commit `dd2c5a93dc454c0c4581137b9117e72cda4c9196`: `H10_mine_2`, `H10_mine_3`, `C12_cave`, `D11_abbey`, `D9_crypt`, and `C13_pits`. This validates those specific reference maps, not the entire map archive.

### Exact DungeonTrials map flags

The active TMX loader `e/a/c/b.smali` reads map-root properties:
- property `outdoor` sets `GameMap.j = true`;
- property `house` sets `GameMap.m = true`.

This is the active source for the two map flags used by the DungeonTrials indoor/non-house gate. Across the 173 active maps:
- 63 have the `outdoor` property;
- 19 have the `house` property;
- 91 have neither and are indoor/non-house candidates.

The `world/areas.txt` file has 162 area IDs. 161 match a TMX filename stem; `G9_1cave` is the one area ID without a matching TMX file in this archive. Twelve TMX filenames do not have a matching area record (including templates/test maps).

### Map-to-spawn-table consistency

Across all 173 active maps:
- 5,884 spawn objects were parsed.
- 34 distinct spawn-table names are referenced; all 34 resolve to files in active `world(6).zip`.
- 487 unique non-empty explicit Spawn IDs are referenced; all 487 exist in active `rules(8).zip!/rules/bestiary.txt`.

This confirms the active TMX, world spawn tables and bestiary form a mutually consistent data set for these references.

### Candidate indoor/non-house maps for runtime DungeonTrials testing

There are 69 indoor/non-house maps with at least six total spawn objects; after applying the active faction matrix and SpawnTable row factions, 64 have at least six potential hostile spawn objects. This is a candidate list only: spawn objects can be conditional, unique, disabled, or table-driven, and the DungeonTrials gate counts currently alive hostile NPCs rather than map objects.

Representative candidates with varied family pools:

| Map / area | Spawn objects | Explicit spawns | Table spawners | Notable family pool |
|---|---:|---:|---:|---|
| `D9_crypt` — Mercian Royal Crypt | 103 | 57 | 46 | Undead-heavy |
| `C13_pits` — Forbidden Pit | 103 | 103 | 0 | 96 Undead, 7 neutral entries |
| `H10_mine_2` — Haunted Galleries | 38 | 19 | 19 | Undead, Beasts, People |
| `H10_mine_3` — City of the Ancients | 67 | 49 | 18 | Monsters, Beasts, Undead |
| `NG_dungeon` — Unknown dungeon | 19 | 19 | 0 | People, Undead, Monsters |
| `F9_mausoleum` — Mausoleum | 82 | 25 | 57 | Undead-heavy |
| `F6_temple` — Temple of the Sleepers | 78 | 78 | 0 | Undead, People, Monsters |
| `G10_dang` — Cultist Lair | 69 | 67 | 2 | People, Undead, Beasts, Monsters |

`NG_dungeon` has 19 explicit spawn objects: 16 use the `enemy` faction, 2 use `bandits`, and 1 is `adaon` with `player` faction. The active `world/factions.txt` confirms `enemy` and `bandits` are hostile to Player, so this map has 18 potential hostile spawn objects before runtime exclusions.

The three active procedural templates `DG_Cave_Template`, `DG_Crypt_Template`, and `DG_Temple_Template` have `dungeon_template` properties but zero base spawn objects. Their generated NPC population is created at runtime; the DungeonTrials check can still qualify them after generation if at least six eligible hostiles are present.

### Remaining map-data caveat

**CONFIRMED:** map filename → area ID (where present), map-root outdoor/house flags, explicit Spawn IDs and spawn-table references are now mapped from active data.

**UNRESOLVED:** actual hostile NPC counts at runtime. TMX objects and spawn-table rows are not a direct population count; conditions, uniqueness, respawn, random selection, summoned/companion exclusions and live actor state affect the actor list. The active faction matrix is available and used for potential-hostile classification.



## Correction: active faction matrix is present in world(6).zip

The previous map-data note incorrectly stated that the active `factions.txt` was unavailable. It is present in `world(6).zip!/world/factions.txt`.

- 35 active faction records.
- File size: 1,314 bytes.
- SHA-256: `78a39dfaaa437ddfe4e5c12e2e60428e6e37f44ea146fcb3e03f54cd944e741f`.
- The active WorldFactions loader consumes this data; active `GameObject.i()Z` checks whether the actor's world-faction set is hostile to Player faction code 100.

Exact active factions whose `hostileto` list contains Player code 100:
- `enemy` = 101
- `bandits` = 102
- `beasts` = 103
- `angrynpc` = 104
- `arenah6` = 108

This replaces the earlier reference-only faction inference. The active matrix was used to resolve the faction of explicit map spawns and SpawnTable entries, including map-level `#guard#` / `#civilian#` substitutions where their map defaults are present.

### Revised potential-hostile map count

Of 91 indoor/non-house active maps, 64 have at least six potential hostile spawn objects after applying the active faction matrix and SpawnTable row factions. This remains a map-data candidate count, not a claim that six hostiles are simultaneously alive: conditions, unique flags, respawn state, summons/companions and live actor state still affect the actual DungeonTrials count.

Representative active candidates:

| Map | Potential hostile spawn objects | Explicit hostile | Hostile table spawners |
|---|---:|---:|---:|
| `D9_crypt` — Mercian Royal Crypt | 102 | 56 | 46 |
| `C13_pits` — Forbidden Pit | 96 | 96 | 0 |
| `D8_castle` — Castle Bluerock | 91 | 91 | 0 |
| `D11_abbey` — Abbey of Saint Admus | 89 | 78 | 11 |
| `F9_mausoleum` — Mausoleum | 82 | 25 | 57 |
| `J9_castle` — Imperial Fortress | 78 | 78 | 0 |
| `F6_temple` — Temple of the Sleepers | 77 | 77 | 0 |
| `E9_cave` — Jabal Grotto | 70 | 23 | 47 |
| `H4_cave` — Bappasalar Cave | 70 | 70 | 0 |
| `H9_lair` — Urzuganar Lair | 70 | 50 | 20 |
| `G6_cave` — Kurgua Cave | 69 | 25 | 44 |
| `H10_mine_3` — City of the Ancients | 66 | 48 | 18 |
| `NG_dungeon` — Unknown dungeon | 18 | 18 | 0 |

For `NG_dungeon`, active faction data confirms 16 `enemy` spawns and 2 `bandits` spawns are hostile to Player; `adaon` is the one `player`-faction spawn and is excluded from the hostile count.

The active faction file is now available, so the previous statement that the faction matrix was missing is superseded. Actual DungeonTrials eligibility still depends on the live hostile actor list and the runtime exclusions for summoned/companion/dead/disabled actors.


## Refinement: map-object conditions and stronger DungeonTrials test candidates

The 64-map count above includes potential hostile spawns even when the TMX object has a `conditions` property. A stricter pass was performed using the active faction matrix:

- 64 indoor/non-house maps have at least six potential hostile spawn objects.
- 58 have at least six hostile spawn objects with no object-level `conditions` property.
- For a SpawnTable object to count in this stricter pass, all SpawnTable rows must resolve to hostile factions. Row-level SpawnTable conditions, uniqueness, respawn and runtime actor state can still affect actual populations.

Representative maps with at least six object-level-unconditional hostile spawns:

| Map | Hostile spawn objects | Explicit hostile | Hostile table objects | Dominant family among these objects |
|---|---:|---:|---:|---|
| `C13_pits` — Forbidden Pit | 96 | 96 | 0 | Undead 96 |
| `D11_abbey` — Abbey of Saint Admus | 89 | 78 | 11 | Undead 43, Beasts 34, People 12 |
| `D8_castle` — Castle Bluerock | 89 | 89 | 0 | People 82 |
| `F9_mausoleum` — Mausoleum | 82 | 25 | 57 | Undead 78, Monsters 4 |
| `D9_crypt` — Mercian Royal Crypt | 81 | 35 | 46 | Undead 81 |
| `J9_castle` — Imperial Fortress | 78 | 78 | 0 | People 70, Beasts 8 |
| `F6_temple` — Temple of the Sleepers | 74 | 74 | 0 | Undead 39, People 28, Monsters 7 |
| `H4_cave` — Bappasalar Cave | 70 | 70 | 0 | People 55, Monsters 15 |
| `H9_lair` — Urzuganar Lair | 70 | 50 | 20 | People 68, Beasts 2 |
| `G6_cave` — Kurgua Cave | 69 | 25 | 44 | Beasts 60, People 9 |
| `E9_cave` — Jabal Grotto | 68 | 21 | 47 | Beasts 18, People 3 |
| `E10_maze_2` — Maze of Lamth, level 2 | 64 | 60 | 4 | Monsters 59, Undead 5 |
| `J9_cave` — Askatir Mine | 63 | 63 | 0 | Beasts 62, People 1 |
| `H10_mine_3` — City of the Ancients | 61 | 43 | 18 | Undead 31, Monsters 16, Beasts 14 |
| `I9_temple` — Temple of Blood | 60 | 13 | 47 | Undead 60 |

Family counts in this table are based on explicit hostile Spawn records plus one category per table object only where every table row resolves to the same hostile category. They are candidate population composition, not the live MobAbilities count used by DungeonTrials.

`NG_dungeon` is a separate conditional test candidate: 18 faction-hostile explicit spawns (16 `enemy`, 2 `bandits`) and one Player-faction Adaon, but all 19 map spawn objects have a `conditions` property. It may be useful for testing quest-state interaction, not as an unconditional baseline.

### Practical test-map selection

When DungeonTrials is implemented, the strongest map set for manual validation is:
- Undead: `C13_pits` or `D9_crypt`.
- Beasts: `J9_cave` or `G6_cave`.
- People: `D8_castle` or `J9_castle`.
- Monsters: `E10_maze_2`.
- Mixed-family: `H10_mine_3` or `D11_abbey`.

The game must still be used to confirm the actual live hostile count and the final most-common family; map-object analysis only selects robust candidate locations.


## Hybrid proc-marker taxonomy and recommendation for active Lightning Bolt splash

A complete write-site audit of Hybrid `DamageData.setProc` found eight assignments, all setting the field to `true`:

| Source | Method | Meaning of the marked HIT |
|---|---|---|
| `ItemPowers` | `strike` | Item-power secondary strike |
| `MobAbilities` | `hit` | Mob ability-generated HIT |
| `MobAbilities` | `strike` | Mob ability strike |
| `MobQuirks` | `defense` | Shell reflection: at least 4 HP or one quarter of incoming HP damage |
| `MobQuirks` | `onHit` | 20% chance Shock retaliation, at least 1 HP or one third of triggering damage |
| `SetEffects` | `strike` | Set-effect secondary strike |
| `WeaponMastery` | `strike` | Weapon-mastery secondary strike |
| `WorldAnswer` | `onHit` | WorldAnswer boon-generated damage; the same method rejects incoming events already marked as proc to prevent recursion |

All these generated HITs are excluded by the family-boon `setProc` check. This establishes that Hybrid intentionally excludes multiple kinds of secondary proc damage, not merely weapon procs.

### Mage Barrier contrast

Hybrid Mage Barrier reflection remains a distinct case:
- Mage Barrier creates a fresh Shock DamageData.
- It does not set `setProc = true`.
- Therefore Player-originated Mage Barrier reflection against an NPC remains eligible for the family boon.

By contrast, Hybrid MobQuirks Shell reflection explicitly sets `setProc = true` and is excluded. The rule is based on the marker at the source, not on whether the event looks like a reflection.

### Recommended active policy for `MyMod.stormStrike`

The active Lightning Bolt splash is a separate 25%-chance Shock HIT to up to five nearby hostile NPCs, with damage equal to half the modified primary hit. Hybrid has no exact Lightning Bolt splash counterpart, so direct compatibility cannot be proven.

**INTERPRETATION / RECOMMENDATION:** treat the active splash as a proc and exclude it from the family boon. Its structure is closer to Hybrid's marked secondary Shock/strike events than to the unmarked Mage Barrier reflection:
- the primary Lightning Bolt DamageData remains eligible;
- its DamageData.procs effects remain outside the outer `damages` loop;
- each separate `stormStrike` splash DamageData should be marked by a helper-owned identity tag before sending HIT and unmarked after synchronous dispatch returns.

This avoids double-applying the family bonus to the chance-based secondary splash while preserving the main spell and the explicitly unmarked Mage Barrier reflection. The user can still choose the alternate policy (all Player-originated skill damage gets the boon); no code should be changed until that choice is accepted.


## Active hostile-NPC eligibility: all four runtime filters confirmed

The remaining ambiguity around active actor-state and companion filtering is resolved against the latest Smali baseline.

### Exact active predicates

- `MapActor.N()Z` returns true **only** when `MapActor.state` is `ActorState.DEAD` (`e`) or `ActorState.DISABLED` (`j`). It is the exact active dead/disabled exclusion.
- `NPC.summoned:Z` is the summoned flag and must be false.
- `NPC.P()Z` is the full companion-membership predicate. It requires:
  - a non-null AI whose `AI.b()Z` returns true;
  - `Party.a(spawn_id, tag)Z` confirms that this exact spawn ID/tag pair is in the current party.
- `NPC.I0()Z` only checks whether the AI object is an instance of `CompanionAI`. It is **not** equivalent to the full companion-membership predicate and must not replace `NPC.P()`.
- `GameObject.i()Z` checks the actor's current `worldfactions[]` through `WorldFactions.a(..., WorldFaction.a)`.
- `WorldFaction.a` is initialized to integer 100, the Player faction code. The active `world/factions.txt` supplies the hostile-to-Player relationships.

### Active equivalent of Hybrid hostiles()

For an active NPC to count as a DungeonTrials hostile candidate, preserve the Hybrid conditions:
1. NPC actor exists in the current map actor list.
2. `MapActor.N() == false` (not DEAD and not DISABLED).
3. `NPC.summoned == false`.
4. `NPC.P() == false` (not an actual current party companion).
5. `GameObject.i() == true` (at least one current world faction is hostile to Player code 100).
6. A valid Spawn/MobAbilities-family record can be resolved for family classification; unresolved Spawn IDs must not be assigned an invented family.

The first five predicates are now verified directly in active Smali and active `world/factions.txt`. This closes the earlier uncertainty around `MapActor.N()` and the distinction between `NPC.P()` and `NPC.I0()`.

No code was changed. This is a source-level mapping only.


## Active Player-death and area-exit hooks: source mapping complete

### Player death

- Active `Player.E()V` is a protected override at `Player.smali:1076`.
- It calls `MapActor.E()` first. The base method sets state to `ActorState.DEAD` if the actor is not already DEAD/DISABLED, then Player-specific death handling continues through `GameData.L()` and related death/save logic.
- The central damage method `Character.a(Damage;IZI)V` begins at `Character.smali:8807` and invokes virtual `MapActor.E()V` at lines 11092 and 11534 in the lethal/death branches. For a Player instance, virtual dispatch reaches `Player.E()`.
- This is the correct narrow death hook for the DungeonTrials flawless marker. Scripted and environmental damage paths that enter the common Character damage method also reach this handler.

### Area transition / leaving an active trial

The central area loader is `e/a/b/b.smali` method `a(Transition)V`, starting at line 350:
- `p1.area_id` is the destination area ID, held in `v1`.
- The previous `GameData.CurrentLevel` is read into `v2` before any map replacement.
- The method saves the previous level state, then assigns `GameData.CurrentLevel = v1` at line 485.
- The loader is reached through the GameScreen update when `GameData.NewArea` contains a Transition. Player movement/door transitions and scripted area transitions converge here.
- `CurrentLevel` is the authoritative current area ID. `GameData.currentMapName` is initialized to an empty string and no active Smali write was found; do not use it for this comparison.

**Recommended hook:** before the old-area save/CurrentLevel assignment, call a helper with `(oldAreaId=v2, newAreaId=v1)`. If the old area has an ACTIVE DungeonTrials state and the IDs differ, transition it to DECLINED. If IDs match (same-area reload/respawn) or old ID is null/empty (initial load), do nothing. This avoids falsely declining a trial on same-area reload or save restoration.

### Lifecycle status

The active source-level hooks for all three lifecycle events are now mapped:
- Player death → mark the current area's flawless-failure marker.
- Leaving an area → DECLINED only when old and new area IDs differ.
- Same-area reload/respawn → preserve ACTIVE state; a prior Player-death marker is handled by the next progress check.

No code was changed. Hook placement is a verified proposal, not an implemented patch.


## Persistent flawless marker: active Settings/global.sav mapping

Hybrid stores the per-area flawless-failure marker through `Nemesis.set()`, not in the character's save-bound GameVariables.

### Hybrid behavior

- `Nemesis.key(key)` builds `NEM_<hash>_<key>`.
- The hash combines `Player.sheet.skillSet.randomSkillSeed` and `Player.getName().hashCode()`, then takes absolute value modulo 100,000,000.
- `Nemesis.set(key,value)` calls `Settings.setGlobalVariable(prefixedKey,value)`.
- `DungeonTrials.onHeroDeath()` sets the current area's `GL_dngfail_<area>` marker to 1.
- Accepting a new trial clears that area's marker to 0.
- The global marker survives loading an older character save, preventing a death from being erased by save reload.

### Exact active storage equivalent

The active version has a matching global Settings store:
- `Settings.a(String)I` reads from static `Settings.d:GameVariables`.
- `Settings.b(String,int)V` writes to that same global GameVariables object and sets `GameScreen.s = true`.
- `GameScreen.a(F)V` checks the dirty flag and calls `Settings.t()V`.
- `Settings.t()V` serializes the global variables to `data/saves/global.sav`; `Settings.r()V` loads them.
- This store is separate from the per-character `GameData.gameVariables` saved in the character's slot.
- The active `Settings.a(String,int)V` overload writes to a different GameVariables field; it is **not** the matching global setter. Use `Settings.b(String,int)V` for the Hybrid `setGlobalVariable` equivalent.

### Active character-key difference

The active Smali contains no `randomSkillSeed` field or references. The Hybrid Nemesis hash cannot be copied verbatim.

Active `GameData.slot:I` is available and is set from the selected slot in `GameData.a(PlayerCreation,int)V`; the Serializer uses it to select the character save directory. The singleton accessor is `GameData.O()GameData`.

**Recommended active key:** prefix the global marker with the current slot, for example `NEM_SLOT_<GameData.slot>_GL_dngfail_<area>`. This isolates characters in different save slots and survives reloads. Reusing a slot for a new character is safe for this marker because accepting a new trial clears the area marker. If a future feature needs identity that survives moving a character between slots, a persistent per-character ID would need to be added to the character save.

Keep trial state, type, start time, total and rewards in save-bound `GameData.gameVariables`. Keep only the flawless-failure marker in global Settings. This preserves Hybrid's anti-save-reload behavior without pretending the active version has the Hybrid random seed field.


## Active HIT dispatch: final direct-call census and projectile-flag semantics

A fresh archive-wide scan of the latest active Smali (smali(20261119-083834).zip, SHA-256 f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd) found 15 direct callsites of GameObject.a(String,int,DamageData). This is a complete direct-invocation census for that exact signature in the archive.

| Source | Direct callsites | Classification |
|---|---:|---|
| Character ordinary attack and Cleave | 2 | Normal attack events |
| Character Kick and Bash | 2 | Direct active-skill damage events |
| Character Whirlwind and Charge | 2 | Direct active-skill AoE damage events |
| Character Mage Barrier | 1 | Unmarked reflection; eligible under the visible Hybrid predicate |
| SkillButton / Sacred Fire | 2 | Main Fire packet and additional Undead-only Fire packet |
| Projectile | 2 | Projectile collision damage |
| Trap | 2 | Trap damage |
| MapEffect | 1 | Map-effect damage |
| MyMod.stormStrike | 1 | Separate secondary Shock HIT; policy decision remains open |
| **Total** | **15** | |

The six direct active-skill events from Kick, Bash, Whirlwind and Charge are normal skill attacks, not proc markers. Sacred Fire's Undead-only second packet is likewise an intentional skill-specific damage event. None should be suppressed merely because it is a separate HIT event. Mage Barrier remains eligible because its fresh DamageData is unmarked in Hybrid.

### Exact stormStrike construction

- The only active callsite is Character.smali:1645, in the lightning_bolt attack branch.
- MyMod.stormStrike is at MyMod.smali:14 and is invoked with the primary DamageData, attacking Character, primary target and Lightning Bolt skill level.
- It increases the primary DamageData's first Damage.hp by 50% before the projectile is dispatched.
- On a 25% roll, it creates separate Shock DamageData for each eligible nearby hostile NPC, with splash HP equal to half the modified primary HP, capped at five targets.
- The splash constructor is DamageData(Shock, splashHp, false); the final boolean is forwarded to Damage.projectile, not to a proc/source field.
- The splash is sent through the zero-delay GameObject HIT overload. GameObject delegates to MessageRouter; zero delay resolves the receiver and calls its DamageData handler synchronously. Thus an identity-tag helper can safely mark the exact DamageData for the duration of dispatch and remove the tag immediately afterward.

### Damage boolean is not a proc marker

Active DamageData(DamageType,int,boolean) forwards its boolean to Damage.projectile. The active Damage.projectile field is read by CharacterSheet damage calculations; it does not identify a secondary event or match Hybrid DamageData.setProc. It must not be repurposed as the DungeonTrials proc marker.

### Current policy status

**CONFIRMED:** direct callsite inventory, normal active-skill events, synchronous zero-delay dispatch, and the meaning of the constructor boolean.

**INTERPRETATION / UNRESOLVED:** whether active-only Lightning Bolt stormStrike splash should receive the family boon. Recommended default remains to exclude only that secondary splash via a helper-owned identity tag, while leaving the primary Lightning Bolt and all ordinary skill packets eligible. This is a design choice, not an exact Hybrid parity requirement. No implementation is authorized or performed by this research update.


### Helper-owned identity tag: implementation feasibility

A scan of the latest active mod Smali found existing WeakHashMap-based per-object metadata patterns in PassiveSchoolXP and ItemManager helpers. There is no existing IdentityHashMap implementation in the active mod.

DamageData currently does not override equals() or hashCode(), so WeakHashMap keys for DamageData use Object identity semantics in this build. This must be rechecked against the latest Smali immediately before implementation.

A separate FamilyDamageProcTag helper can own a WeakHashMap<DamageData,Boolean> and expose mark/isMarked/unmark operations. The safer dispatch boundary is a helper method that marks the exact splash DamageData, calls attacker.GameObject.a("HIT", targetId, data), and removes the tag in a finally/catchall path. Because the zero-delay MessageRouter path is synchronous, the central Character HIT loop can observe the tag while processing that exact object. This avoids modifying DamageData or reusing Damage.projectile. Keep this helper separate from PassiveSchoolXP: its WeakHashMaps track school-XP evidence and should not become a general combat-event registry.

This is a verified design analysis, not an implementation authorization. The project owner later selected Variant B as a design policy only; that decision does not authorize code changes or begin mod integration.


## Variant B selected as a research design policy (not implementation authorization)

The project owner selected Variant B for the eventual Dungeon Trials family-damage rules: exclude only the active-only secondary Shock splash generated by `MyMod.stormStrike`. The primary Lightning Bolt DamageData, normal skill hits (Kick, Bash, Whirlwind, Charge, Cleave), both Sacred Fire packets and unmarked Mage Barrier reflection remain eligible under the ordinary Player-to-NPC positive-HP predicate.

**Scope clarification:** this is a design decision recorded during the audit. It does not mean the Hybrid analysis is complete, does not authorize implementation, and does not mean that the two mods have begun to be merged. The current phase remains source/data research only.

### Exploratory artifact from the previous turn

A small infrastructure-only patch archive was generated prematurely during the research discussion:

- Artifact: `FamilyDamageProcTag_variantB_foundation_patch_v1.zip`
- SHA-256: `47ea7831df09146167fb7edb583ab83fd30d1c9dcaf0bbf3a78391778ce0c544`
- Base archive: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.

It contains a new identity-tag helper and a narrow `MyMod.smali` dispatch change. It is **not adopted as a project patch, is not part of the active source baseline, and must not be installed or treated as the start of integration**. It was not built into an APK or runtime-tested. Its presence is recorded only to preserve the audit trail and avoid confusing it with an approved implementation.

### Research status and remaining analysis

- The active outer `Character` HIT damage loop remains a mapped candidate boundary, not a modified method.
- The Variant B policy can be revisited if later source evidence changes the interpretation.
- Complete the remaining Hybrid-vs-active subsystem and data audits before discussing implementation order.
- No source Smali has been changed, no approved patch has been produced, no APK has been built and no runtime test has been performed.
