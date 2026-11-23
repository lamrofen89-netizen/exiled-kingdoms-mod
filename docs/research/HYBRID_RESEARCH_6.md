# Hybrid Mod Research Journal — Volume 6

Continuation of the read-only MobAbilities/MobQuirks audit. This volume begins the defensive-mechanics comparison and records the corrected status of the planned `pizdarez` mechanic. It does not authorize implementation.

## Scope and baselines

- Research date: 2026-11-21.
- Correct repository: `lamrofen89-netizen/exiled-kingdoms-mod`.
- Active Smali baseline used by the preceding source audit: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- Active rules baseline: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.
- Hybrid Smali reference: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Hybrid behavior below is taken from the exact-archive inspections already recorded in Volumes 3 and 4. Where the present pass has not re-opened the underlying archive bytes, that provenance is stated rather than presented as a fresh extraction.
- No Smali, rules, APK or gameplay state was modified. No APK build or runtime test was performed.

## 1. Corrected status of `pizdarez`

The project owner clarified on 2026-11-21 that `pizdarez` is **not implemented in the current active build**.

- It is a future custom weapon-target mechanic requirement, not an existing feature.
- The current inspected active Smali/rules pair contains no verified parser, stored weapon field, target check or damage implementation for `pizdarez`.
- Twenty active Spawn records contain the literal `[human]`; preserve these data values, but do not infer from their presence that a runtime consumer currently exists.
- The intended future relationship (weapon marker `pizdarez` -> target marker `[human]`) is a design note only.
- Do not count this mechanic as part of the active feature set or as evidence of a completed Hybrid integration.

This correction supersedes the earlier implication in Volume 4 that `pizdarez` was already active. It does not alter the independent finding that Hybrid `MobAbilities.familyOf(Spawn)` does not use `[human]` for family classification.

## 2. Hybrid defensive call structure

The inspected Hybrid architecture routes incoming defense and post-contact effects through separate phases:

1. `MobAbilities.defense(NPC, attacker, Damage, DamageData)` is the incoming-damage phase. It calls the quirk handlers `etherealChance`, `read`, `defense` and `shield`.
2. `MobAbilities.onHit(NPC, attacker, DamageData, ...)` is a separate post-contact phase. It calls `MobQuirks.onHit()`.
3. Periodic/combat state is handled separately through `combatTick()`, `tick()` and `fightTick()`.
4. Lethal/resurrection behavior is handled separately through `afterDamage()`, `undying()` and `reassemble()`.

Hybrid's callers are `SetEffects.modifyIncomingSets(...)` for incoming defense and `SetEffects.afterContactSets(...)` for post-contact effects. These wrappers are not present in the active archive and must not be copied by name or assumed to have active equivalents.

**Confirmed architectural consequence:** a single hook at the active AI callback or at a generic post-HIT event cannot reproduce all defensive quirks. Some need to alter or absorb an individual incoming Damage component before HP is applied; others need the complete DamageData context; others trigger only after contact or on later combat ticks.

## 3. Defensive trait matrix

| Trait / behavior | Hybrid behavior established so far | Required phase/context | Active-side status |
|---|---|---|---|
| Fading | Chance-based evasion/ethereal behavior; player-facing text says some attacks pass through and magic is more effective | Incoming damage; damage type and per-mob state likely matter | Exact active insertion point and Hybrid eligibility/chance details remain open |
| Battle-reader / Mimic | Reads Player or companion DamageData, ignores proc-generated DamageData, tracks repeated move keys and can trigger “Saw it coming!” | Incoming defense with attacker identity and complete DamageData | Active HIT path has DamageData, but no confirmed equivalent learning state or exact safe hook |
| Shell | Reduces damage from the current attacker; vulnerable from sides/rear | Incoming damage plus attacker/target positions and current target identity | Active damage resolver exists, but no verified equivalent directional defense |
| Mana Shield | Separate shield-HP pool starts at 20% of max HP, minimum 5; incoming damage is absorbed before normal HP damage; shield breaks at zero | Incoming component damage plus persistent per-NPC shield pool | No Mob record/shield slot in active CharacterEffects; storage/lifecycle and exact resolver seam unresolved |
| Reflector | Returns one quarter of spell damage to the caster | Incoming spell damage, attacker resolution and a secondary damage event | No confirmed active equivalent; reflection source attribution and recursion prevention need research |
| Scarred / Old / Thick Hide / Veteran / Brittle / Rotten | Family/trait damage mitigation or vulnerability is described in Hybrid trait catalogue; exact per-type formulas are not reproduced in this volume | Incoming component damage, DamageType, attacker distance/weapon context for some traits | Active resolver already has armor/protection/resistance/projectile reduction; exact Hybrid-to-active formula comparison remains open |

The player-facing descriptions are not executable specifications. Exact percentages, chance rolls, direction geometry, exclusions and ordering must be extracted from the Hybrid methods before any implementation decision.

## 4. Active damage pipeline constraints

The active archive audit establishes the following sequence for ordinary HIT:

1. `Character.a(String,int,String,DamageData)` stores non-null DamageData in `receivedDamage` and delegates to the three-argument message handler.
2. The HIT branch iterates `receivedDamage.damages`.
3. Each component enters `Character.a(Damage,int,boolean,int)`.
4. The component resolver calls `CharacterSheet.a(Damage)`, which calculates post-mitigation damage using the active armor/protection or damage-type resistance/projectile-reduction rules.
5. `CharacterStats.a(int)` adds the result to `missingHP`.
6. After the primary Damage list, the HIT handler calculates an aggregate missingHP delta and calls existing PassiveSchoolXP hooks.
7. Only afterward does it check target state and process `DamageData.procs`. CRUSADER and EMP can apply additional direct Damage components during this later phase.

Consequences for a future defensive port:

- A defensive mitigation/absorption effect must run before the corresponding component's final HP mutation. A post-loop observer is too late to prevent damage already applied.
- A per-component hook must not accidentally execute once for the primary component and again for its derived proc component unless that behavior is explicitly intended.
- Battle-reader requires the enclosing DamageData and must distinguish primary skill/move identity from generated proc entries. The Hybrid behavior explicitly ignores proc-generated DamageData.
- Reflector must be treated as a secondary damage producer, not as a simple increase to the incoming Damage component. Its returned damage can have its own lethal transition and source attribution.
- Mana Shield needs a per-NPC pool that survives across incoming hits but resets according to a verified lifecycle rule. It cannot be represented as a flat armor bonus.
- Direct damage producers also call the shared `Character.a(Damage,int,boolean,int)` method: MapEffect fallback and ScriptedAction branches. Static environmental MapEffects use owner ID zero. Any selected defense must define whether and how it applies to these routes; do not assume all damage originates from ordinary HIT messages.

## 5. Candidate active seams, not approved insertion points

| Active method/path | What it exposes | Why it may matter | Remaining blocker |
|---|---|---|---|
| `Character.a(Damage,int,boolean,int)` | One Damage component, sender/source ID, critical flag and per-component arguments | Shared path for primary, proc and several direct damage producers; close to lethal transition | Does not by itself guarantee complete DamageData/move context; recursion and duplicate-phase handling |
| `CharacterSheet.a(Damage)` | Damage component and target sheet; active mitigation calculation | Central place where armor/resistance/projectile reduction is applied | No attacker/position/complete DamageData context; adding shield logic here may be too context-poor |
| HIT handler `Character.a(String,int,String)` | Sender ID, target, stored `receivedDamage`, ordered primary/proc phases | Best context for Battle-reader and once-per-HIT state observation | Too late for primary component mitigation if inserted after the component loop; exact in-loop location must be mapped |
| `NPC.E()` | NPC death/reward lifecycle | Death-triggered quirks and resurrection interactions | Early recovery/immortality/companion branches must be preserved; not an incoming-defense seam |
| `PatrollerAI.update()` / `MobBrain` | Tactical combat tick | Periodic decisions, not direct damage mitigation | Cannot implement damage absorption, evasion or reflection by itself |

No row above is a final hook selection. Exact placement must be based on a per-trait Hybrid method trace and active Smali reinspection.

## 6. Cross-trait interaction risks

These interactions must be audited before declaring a defense mechanic portable:

- **Fading + Mana Shield:** determine whether an evaded hit consumes shield HP. The order of evasion and shield absorption matters.
- **Shell + Reflector:** determine whether reflected damage uses raw incoming damage, post-Shell damage, or post-armor damage, and whether the reflection can trigger another reflection.
- **Battle-reader + procs:** Hybrid explicitly ignores proc-generated DamageData. Verify how it recognizes a move key and whether repeated component entries in one DamageData count once or multiple times.
- **Mana Shield + lethal damage:** determine whether damage beyond remaining shield HP spills into HP in the same component and how shield break is reported/reset.
- **Undying / Loose Bones + reflected or environmental damage:** lethal transition must preserve the original damage type (especially Fire/Spirit exclusions), source attribution and active NPC recovery/reward path.
- **Shell + position updates:** establish whether side/rear vulnerability uses current map coordinates at impact time or the attack's stored direction/animation state.
- **Reflector + source ID zero:** static environmental effects can use owner ID zero; no caster should be invented when no valid attacker resolves.

These are open questions, not confirmed bugs.

## 7. Current confidence and unresolved work

### Confirmed
- Hybrid has separate incoming-defense and post-contact phases.
- Hybrid defensive dispatch includes evasion, Battle-reader, defense modifiers and Mana Shield.
- Mana Shield is a separate shield HP pool with 20% max HP / minimum 5 initial capacity, depleted by absorbed damage.
- Battle-reader operates on Player/companion DamageData, ignores proc-generated DamageData and tracks repeated move keys.
- Active has no Hybrid SetEffects wrapper and no Mob record slot in CharacterEffects.
- Active ordinary HIT processes primary Damage components and their aggregate delta before secondary proc entries.
- Active direct Damage producers include MapEffect and ScriptedAction paths that converge on the shared Damage method.
- `pizdarez` is not implemented in the current active build; `[human]` records are data to preserve, not proof of an active effect.

### Interpretation
- The active shared Damage method is the broadest candidate for component-level mitigation, but it may not expose enough context for every quirk.
- Battle-reader likely belongs in the HIT/DamageData layer rather than the low-level Damage resolver.
- Mana Shield requires explicit transient per-NPC state and a pre-HP-application absorption stage.
- Reflector needs a guarded secondary-damage path with explicit source and recursion semantics.

### Unresolved
- Exact Hybrid method bodies and formulas for Fading, Shell, Reflector and the individual defense modifiers.
- Exact Shell angle/position calculation and whether it uses attacker coordinates or attack direction.
- Mana Shield reset/recharge behavior, overflow handling, and ordering relative to evasion and other defense.
- Battle-reader move-key construction, repetition threshold, response duration/cooldown and exact evasion result.
- Which active damage routes should trigger each defense trait, including traps, static MapEffects, ScriptedAction and proc-generated damage.
- Exact active insertion points after a full current-archive reinspection.
- Per-NPC state lifecycle and cleanup across death, respawn, map unload/reload and NPC object reuse.

## 8. Next audit sequence

1. Re-open the Hybrid MobQuirks method bodies for `etherealChance`, `read`, `defense` and `shield`; record exact branch conditions, formulas, state fields, cooldowns and call ordering.
2. Trace Shell and Reflector separately, including all helper methods and secondary Damage construction.
3. Re-open active `Character.a(Damage,int,boolean,int)`, `CharacterSheet.a(Damage)` and the full HIT branch against the latest available archive; record exact instruction-level insertion boundaries without editing.
4. Build a route coverage matrix for ordinary HIT, projectile, trap, MapEffect, static environment and ScriptedAction.
5. Only then close the defensive audit and proceed to on-hit, resurrection and death-triggered quirks.

## Phase gate

Research only. No Smali changes, patch archives, APK builds, runtime tests or integration work until the complete Hybrid research is finished and the project owner explicitly authorizes implementation.


## 9. Additional confirmed behavior: damage-type adaptation and trait-state structure

The detailed MobQuirks catalogue in Volume 3 and the MobAbilities state audit in Volume 4 add several important distinctions to the first defensive pass.

### MobTactics damage adaptation (separate from MobQuirks)

Hybrid `MobTactics.adapt()` tracks positive damage of non-Normal DamageTypes for mobs of tier 2 or higher:

- It counts hits by DamageType in per-mob state.
- After four hits of the same type, that type becomes adapted.
- Subsequent damage of that type is reduced to 75% of its prior value.
- Adaptation state belongs to the separate `MobTactics$Tactics` record inside `MobAbilities$Mob`.

This is not the same as a permanent trait such as Scarred, Thick Hide or Veteran. It is a learned, per-instance combat response. Do not implement it as an AttributesSet flag or fold it into the MobQuirks defense formula. Its exact counting semantics (per Damage component versus per HIT event, repeated components in one DamageData, and reset/expiry behavior) still need direct method-body verification.

### Quirk storage: two primary slots plus extra bitmask

Hybrid `MobQuirks` does not store all traits in a flat list. Its Mob record has:
- `quirk1` and `quirk2` primary slots;
- an `extra` bitmask for trait IDs 30–39;
- `all()` to produce the combined trait list;
- `has()` to test either primary slots or the extra bitmask;
- `give()` to add traits in the extra-bitmask range.

Ordinary assignment usually chooses one primary trait. Champion Spawn IDs can receive a fixed pair and a subset can receive a third trait. This qualifies the earlier shorthand that normal mobs have a single trait: it is true for the ordinary random path, not a universal limit on champions or scripted exceptions.

### Deterministic assignment and family thresholds

Trait assignment is stable for a composite spawn identity rather than rerolled freely on every load:

- The stable roll hashes Spawn ID, current area, NPC unique ID, spawn coordinates and a named roll key using an FNV-style loop, producing 0..9999.
- Ordinary assignment is skipped for forced/special cases, tier 4+, and Spawn IDs classified as plain beasts.
- Family thresholds: 12% for Canine, Cat, Bigbeast, Spider, Insect, Snake and Worm; 10% for Construct, Robot, Fire, Ice, Shock, Acid, Dragon, Wyvern, Giant, Goblin, Goblin Caster, Bandit and Vermin; 20% for the remaining families.
- When the family has weaknesses, one quarter of selection outcomes choose from the weakness list; otherwise selection is from the strength list.
- Explicit Champion IDs use fixed trait pairs, with a separate map for selected third traits.

The hash is deterministic for the same composite input. Cross-reload stability in the active project remains unresolved until its NPC unique-ID allocation and coordinate restoration are audited.

### Additional exact trait facts established by the inspected Hybrid methods

- `Fast Heal`: `tick()` checks once per second and heals 2% max HP when allowed. It checks `noRegenUntil`; damage/fire paths can suppress healing.
- `Hardy`: adds 30 percentage points to the Mob HP-percent modifier during setup.
- `Ancient`: adds 25 percentage points to the Mob HP-percent modifier during setup.
- `Loose Bones`: initializes a tier-dependent number of reassemblies.
- `Rock`: setup adds a ranged `rock` ability if the mob does not already have a throw ability.
- `Mana Shield`: initial shield pool is 20% max HP, minimum 5; absorbed damage is subtracted before ordinary HP damage and the shield breaks when depleted.
- `Undying`: permits one resurrection unless the last hit type is Fire or Spirit.
- `Battle-reader`: processes Player/companion DamageData, ignores proc-generated DamageData and tracks repeated move keys before its response.
- `Deserter` and `Summoner`: their transitions are handled by `fightTick()`; `summon()` creates one or two temporary NPCs depending on Champion/Nemesis status.

The exact method-level formulas for Fading, Shell, Reflector, the ordinary defense modifiers and Battle-reader's move-key threshold are still not documented here. Player-facing trait text is not treated as sufficient executable evidence.

### Implications for the active architecture

The active project currently has no Hybrid Mob record slot. If a future design selects these behaviors, their state categories should remain distinct:

1. **Persistent per-NPC trait identity:** selected quirks and champion/scripted exceptions.
2. **Derived combat modifiers:** offense, defense, attack speed and movement speed.
3. **Combat learning/tactical state:** per-DamageType adaptation counters, Battle-reader history, flee/kite/summon timers.
4. **Resource pools and lifecycle counters:** Mana Shield HP, Loose Bones reassemblies, Fast Heal suppression timer.
5. **Transient action tracking:** reflection recursion guard, current attacker/target and temporary summoned-minion references.

This is a conceptual separation inferred from the Hybrid state fields and call graph, not a proposed implementation architecture. The active storage strategy remains unselected.

## 10. Updated findings and remaining work

### Confirmed
- Hybrid damage adaptation is a MobTactics behavior: tier 2+, four hits of one positive non-Normal damage type, then 25% reduction to subsequent damage of that type.
- Adaptation is stored per MobTactics instance and is separate from MobQuirks trait modifiers.
- MobQuirks uses two primary trait slots plus an extra bitmask for trait IDs 30–39.
- Ordinary trait assignment usually yields one trait; Champion mappings can assign two and sometimes three.
- Assignment uses stable rolls based on Spawn ID, area, NPC unique ID, spawn coordinates and roll key; family thresholds are 10%, 12% or 20%.
- Fast Heal heals 2% max HP once per second when not suppressed; Hardy and Ancient add 30 and 25 HP-percentage points respectively; Loose Bones initializes tier-dependent resurrection count; Rock can add a ranged ability.
- Mana Shield, Battle-reader and Undying behavior summaries remain as recorded above.

### Unresolved
- Whether adaptation counts each Damage component or each HIT event, and whether four repeated components in one event can complete the threshold.
- Whether adaptation counters reset, decay, or persist for the full mob lifetime.
- Exact order between adaptation and MobQuirks defense, Mana Shield, Shell, Fading and Reflector.
- Exact formulas/conditions for Fading, Shell, Reflector, Scarred, Thick Hide, Veteran, Brittle and Rotten.
- Exact Battle-reader move-key generation, repeat count, cooldown and response effect.
- Active equivalent coverage for non-HIT damage sources and proc-generated damage.
- Active per-NPC state lifecycle, cleanup and object reuse semantics.

No implementation or patch work has been performed.


## 11. Active damage-source coverage matrix

The prior active source-attribution audit in Volume 2 supplies a concrete producer map. Its direct-call census was performed on an earlier active archive snapshot (`smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`). The later Cold Start comparison reports that the critical Character/NPC/GameObject/Spawn/DamageData files remained byte-identical in the 2026-11-19 active snapshot, but before any future implementation the exact producer files and signatures must still be rechecked in the then-current archive.

| Damage route | Active delivery path | Source/attribution detail | Defense-audit consequence |
|---|---|---|---|
| Ordinary Character attack | Character HIT with DamageData | Sender is the attacking actor; primary Damage list and procs are separate stages | Standard path, but defense must define whether proc components are eligible |
| Projectile type b/c | Projectile sends HIT through resolved owner object | Owner is sender; type b targets first collision candidate, type c can hit multiple candidates with AlreadyHit tracking | Usually has actor attribution; projectile type matters |
| Projectile type d | Projectile delegates to AreaEffects with owner ID and explosion ID | Downstream explosion damage path was not fully traced in the prior audit | Still unresolved; do not assume it follows ordinary projectile HIT |
| Trap | Trap sends HIT through owner object when resolved, otherwise through Trap instance | Triggering actor ID is target; trap owner and trigger actor are distinct | Sender is not necessarily the actual damage origin; trap-mediated route must be classified separately |
| Owned MapEffect | MapEffect sends HIT through resolved owner object | owner_id supplies sender | HIT path, but periodic damage and effect identity remain relevant |
| Ownerless MapEffect | MapEffect directly calls shared Character Damage method | Sender ID zero/no resolved owner | Bypasses HIT aggregate and must not be mistaken for Player damage |
| Static environmental MapEffect | MapStaticEffects creates MapEffect with ownerId=0 | Includes tags such as lava/gas families; actual damage depends on active MapEffectData | Concrete environmental, ownerless route |
| ScriptedAction | Six direct Damage branches call shared Character Damage method | Sender/actor comes from CompanionItemUseContext; receiver and sender may differ | Bypasses ordinary HIT DamageData context |
| Internal proc damage | HIT handler calls shared Damage method for secondary proc components | Retains enclosing HIT source ID; occurs after primary aggregate delta | Must not be counted as a new external producer or automatically treated as a primary hit |

### Coverage conclusions

- A HIT-only defense observer misses ownerless MapEffect and ScriptedAction direct Damage.
- A shared per-component Damage boundary can cover more actual damage routes, but does not inherently identify producer category, full DamageData, move identity or MapEffect ID.
- Sender ID zero must remain an explicit unknown/no-resolved-actor value. It must never be silently mapped to Player.
- Trap trigger actor and trap owner are separate identities.
- Projectile explosion type d requires the downstream AreaEffects path to be traced before its damage attribution can be declared covered.
- DamageType alone cannot identify the environmental effect. If a trait is meant to respond differently to lava, gas, explosion, beam or blizzard, the producer/effect ID must be available.
- The prior archive-wide census found 13 invokes of `Character.a(Damage,boolean,int)`: one NPC override delegation, one Player override delegation, one MapEffect fallback, four internal Character paths and six ScriptedAction branches. This is a census of that exact signature in that older archive, not a universal claim about every possible damage mechanism.

**Status:** producer paths above are source-confirmed in the cited prior audit. Full current-archive revalidation, projectile type-d downstream coverage, and runtime behavior remain unresolved.



## 12. Active damage-route census revalidated against 2026-11-21 archive

A fresh archive-wide Python scan was performed against the latest available active Smali archive in the Project Library:

- Archive: `smali(20261121-155808).zip`
- SHA-256: `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`
- ZIP entries: 4,942

### 12.1. Direct HIT dispatch census

The exact direct-call signature `GameObject.a(String,int,DamageData)V` still has **15 callsites** in this archive:

| Source file | Callsites | Confirmed role from local code |
|---|---:|---|
| `Character.smali` | 7 | Ordinary attack, Cleave primary/secondary targets, direct active-skill packets and Mage Barrier reflection |
| `e/a/d/m1.smali` | 2 | Sacred Fire main packet and Undead-only additional packet |
| `Projectile.smali` | 2 | Projectile type b single-target dispatch and type c multi-target dispatch; type d still delegates to AreaEffects |
| `Trap.smali` | 2 | Owner-resolved HIT and ownerless Trap-instance HIT fallback |
| `MapEffect.smali` | 1 | Owner-resolved MapEffect HIT; ownerless branch is a direct Character Damage call |
| `MyMod.smali` | 1 | Secondary Shock HIT emitted by the custom stormStrike path |
| **Total** | **15** | |

This confirms the earlier 15-callsite count on a newer active archive, while the source-file distribution and exact line positions have shifted. The two Trap branches preserve the distinction between resolved owner and Trap-as-sender fallback. The MapEffect HIT call remains conditional on a positive owner ID and successful owner resolution.

### 12.2. Direct shared-Damage census

The exact direct-call signature `Character.a(Damage,boolean,int,int)V` still has **13 callsites**:

- NPC and Player override delegations: 2.
- MapEffect direct fallback: 1.
- Internal Character damage paths: 4.
- ScriptedAction direct damage branches: 6.

This remains an exact-signature census, not proof that every possible damage route in the game has been discovered. It does confirm that the previously documented six ScriptedAction branches and ownerless MapEffect path are still present in the 2026-11-21 archive.

### 12.3. Coverage implications unchanged

- A HIT-only observer still cannot cover all active damage: ownerless MapEffect and ScriptedAction direct Damage bypass the outer HIT dispatch.
- Sender ID zero remains unknown/no resolved actor and must not be mapped to Player.
- Trap owner and triggering actor remain separate identities.
- Projectile type d still requires a complete downstream AreaEffects trace before its damage attribution is considered covered.
- The active archive now contains a newer custom MyMod stormStrike HIT callsite; its policy remains the separately recorded Variant B decision: exclude only the secondary Shock splash, not the primary Lightning Bolt.

**Status:** active source-call census revalidated on the 2026-11-21 15:58 archive. This does not resolve Hybrid method formulas, runtime coverage, or the full projectile type-d chain. No source changes, patch, APK build or runtime test was performed.

## 13. Exact Hybrid incoming-defense pipeline and trait formulas

The Hybrid source archive was recovered from the Project Library and directly re-inspected with Python:
- `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`, 2,205 ZIP entries, CRC passed.
- Methods inspected: `MobAbilities.defense`, `MobQuirks.etherealChance/read/defense/shield/moveKey`, `MobTactics.adapt/tactics`, and the caller in `SetEffects`.

### 13.1. Exact order, once per Damage component

`SetEffects` calls `MobAbilities.defense(NPC, attacker, Damage, DamageData)` separately for every Damage component, passing the same DamageData reference for components from one packet.

Order inside `MobAbilities.defense`:
1. Resolve Mob record; return if absent.
2. For Normal damage only, evaluate ethereal dodge. Ghost and Shadow families are eligible; active smoke also enables it. Base chance: Ghost 25%, other eligible family 20%, active smoke 50%. Then apply `etherealChance`.
3. Cache dodge result in `SetEffects.State` by DamageData identity. Components in one packet reuse the same roll. A successful dodge sets this component HP to zero and returns.
4. Record positive Fire contact in `lastFireAt`.
5. Apply timed guard, affix, WorldAnswer guard/struck, Construct-vs-Normal, distant-Insect, nearby-Soldier-group and collapsed-state modifiers.
6. Call `MobQuirks.read`; success sets this component HP to zero and returns.
7. Add `MobQuirks.defense` multiplier.
8. Add `Nemesis.defense`.
9. Call `Nemesis.recordHit`.
10. Call `MobTactics.adapt` (may mutate component HP directly).
11. Apply combined multiplier: `round(hp * max(0.1, multiplier))), clamped to >=0.
12. Apply `MobQuirks.shield`.

Therefore Battle-reader precedes quirk/Nemesis mitigation and adaptation; Mana Shield is last among these stages.

### 13.2. Fading

- Trait 22: `etherealChance` returns `max(baseChance,40)`; this is a 40% minimum, not a fixed chance.
- Applies only to the Normal-damage ethereal branch. It does not apply to non-Normal damage.
- A 50% smoke chance remains 50%.
- Dodge is cached per DamageData, so all components of one packet share the same dodge result.

### 13.3. Shell and Reflector

**Shell, trait 38**
- Requires non-null attacker and positive incoming component HP.
- Compares `NPC.detectedEnemyID` with `attacker.getUniqueID()`.
- Current detected attacker: adds -0.50 to the damage multiplier.
- Any other attacker: adds +0.25.
- Null attacker: no Shell adjustment.
- Shell message cooldown: 6 seconds (`shellSaidAt`).
- The executable check is exact detected-enemy identity, not geometric side/rear position. Do not substitute the player-facing description for the code condition.

**Reflector, trait 37**
- Requires non-Normal DamageType, non-null attacker, incoming component HP > 1.
- Summoned NPC attackers are excluded; Player attackers are eligible.
- Creates same-type secondary DamageData with `max(1, incomingHP / 4)` (integer division).
- Sets secondary `setProc=true` and sends HIT to attacker's unique ID.
- Dispatch is wrapped in RuntimeException catch; exceptions are swallowed.
- This method itself does not test `setProc` before reflecting. No explicit recursion guard is visible here; two Reflector NPCs interacting needs wider message-route analysis before being called safe.

### 13.4. MobQuirks.defense modifiers

The method starts with the negative Banner Guard contribution, then adds:

| Trait | Condition | Multiplier |
|---|---|---:|
| Coward (8) | Always in this method | -0.15 |
| Thick Hide (13) | Normal damage | -0.20 |
| Veteran (16) | Normal damage, attacker exists, Manhattan distance <=80 | -0.20 |
| Brittle (28) | Normal damage | +0.25 |
| Rotten (29) | Fire damage | +0.30 |
| Old (6) | Always in this method | +0.10 |

Additional effects:
- Fear Fire (39): positive Fire component, `now >= fearAt`, and `MobProfiles.fearsFire(NPC,Mob)` true: sets `fearAt=now+20s`, `MobTactics.fled=true`, `fleeUntil=now+2s`. Does not zero the damage.
- Fast Heal (23): positive Fire or Toxic component sets `noRegenUntil=now+5s`.
- Shell and Reflector execute in this same method.

### 13.5. Battle-reader exact repeat logic

- Trait 30 only; requires non-null DamageData and positive current component HP.
- Eligible attacker: Player or NPC with `isCompanion()==true`; hostile NPCs/other actor types rejected.
- `setProc=true` packets are ignored.
- `readKeyData` prevents multiple count increments from the same DamageData object.
- Key = `originatingAnimationId` when present; otherwise `basic:<DamageType>` plus `:p` if `Damage.projectile` is true.
- New key resets count to 1; same key increments it.
- Normal trigger threshold: `readCount > 3`, i.e. fourth occurrence.
- Nemesis that recognizes the move (`key.hashCode()==Nemesis.knownMove()`) uses `readCount > 1`, i.e. second occurrence.
- Success requires `now >= readReadyAt`; resets count to 0, sets `readReadyAt=now+10s`, and stores this DamageData in `readData`.
- If the same DamageData is encountered again after a successful read, `read()` returns true, so remaining components in that packet are also zeroed. One multi-component packet cannot count as several repeated moves.

### 13.6. Damage adaptation granularity resolved

- Because `SetEffects` invokes `MobAbilities.defense` once per Damage component, `MobTactics.adapt` increments `elementHits[type]` once per positive non-Normal Damage component for tier >=2.
- Fourth qualifying component marks `adapted[type]=true`.
- Each subsequent component of that type is multiplied by 0.75 and rounded with `Math.round`.
- Counters/flags live in lazily created `MobTactics$Tactics` attached to the Mob record. The accessor only initializes if absent; no decay/reset path was found in `adapt` or `tactics()`. This supports persistence for the Mob-record lifetime, but record teardown/reuse remains a separate lifecycle question.
- Four qualifying components inside one DamageData can reach the threshold. The accurate unit is **Damage component**, not necessarily separate attack animations or HIT messages.

### 13.7. Status

**CONFIRMED:** Fading's 40% minimum; Shell -0.50/+0.25 by detected-enemy identity; Reflector same-type quarter-damage proc; Battle-reader eligibility/key/deduplication/threshold/cooldown; complete defense order; adaptation per-component count and 75% reduction.

**UNRESOLVED:** Mob-record teardown/reuse; possible Reflector recursion through two Reflector NPCs; exact active equivalents; projectile type-d attribution. No code changed.


## 14. Active per-component damage seam revalidated on 2026-11-21 archive

Active archive inspected with Python:
- `smali(20261121-155808).zip`
- SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`
- 4,942 ZIP entries.

### 14.1. Exact active component path

- `Character.a(Damage;IZI)V` begins at `Character.smali:8807`.
- It calls `CharacterSheet.a(Damage)I` at `Character.smali:9578`.
- `CharacterSheet.a(Damage)I` begins at `CharacterSheet.smali:1663`.
- That method computes active armor/protection or resistance/projectile reduction, then calls `CharacterStats.a(I)V` at line 1755.
- `CharacterStats.a(I)V` adds the resulting damage amount directly to `missingHP` (lines 261–268 in this archive).
- The shared Character component method later contains lethal transitions through virtual `MapActor.E()`; this remains downstream of the per-component mitigation.

### 14.2. Context and limitations

The active component boundary receives the individual Damage object and sender/source integer (p2). It is therefore a stronger candidate for a per-component mitigation effect than a post-HIT observer, because it runs before `CharacterSheet.a(Damage)` and before the missingHP mutation.

However:
- `CharacterSheet.a(Damage)` itself receives only Damage and the target sheet. It has no attacker object, sender ID, full DamageData or move identity.
- `Character.a(Damage;IZI)` has broader context, but complete DamageData is not a formal parameter. It reads `Character.receivedDamage` in a later branch; direct damage producers can bypass HIT and may not have a fresh receivedDamage object.
- Therefore a future helper cannot blindly treat `receivedDamage` as the current packet for every direct Damage call. It must explicitly distinguish ordinary HIT dispatch from ownerless MapEffect/ScriptedAction direct calls and preserve sender ID zero as unknown.
- The exact source-ID resolution semantics and current-message freshness must be traced for each producer before choosing a final hook.

**Status:** current active component/mitigation/missingHP path revalidated. This is a candidate seam, not an approved insertion point. No Smali was changed, no patch created, no APK built and no runtime test performed.


## 15. Projectile type-d explosion path traced through AreaEffects and MapEffect

The previously open projectile type-d route was traced in the same active archive `smali(20261121-155808).zip` (SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`).

### 15.1. Projectile dispatch

In `Projectile.smali`, the type-d branch:
- reads projectile x/y;
- resolves the collision object used as owner/sender;
- reads `Projectile.explosionID`;
- calls `AreaEffects.b(x,y,ownerId,explosionID)`;
- marks the projectile destroyed.

It does **not** directly send a single HIT DamageData packet to the collision target.

### 15.2. AreaEffects expansion

`AreaEffects.b(IIILjava/lang/String;)V`:
- creates the central fire/explosion visual;
- creates MapEffectEntity instances at the center and surrounding cardinal/diagonal offsets;
- passes the same owner ID and explosion ID into each created effect;
- uses different placement probabilities for the nearby offsets.

Each created MapEffectEntity constructor stores `caster_id`, the effect ID and coordinates, creates a `MapEffect` helper from that ID and owner ID, and marks it fully active when the entity is active.

### 15.3. Periodic damage and attribution

`MapEffectEntity.a(float)` updates the embedded MapEffect. `MapEffect.a(float,float)` performs the periodic collision/damage work:
- requires the effect to be drawn, fully active, and configured with positive damage;
- checks the effect's damage interval before processing;
- gets actors intersecting the MapEffect collision rectangle;
- creates a new DamageData for each eligible target using the MapEffect's configured DamageType and damage amount (with the existing random range/configuration modifiers);
- if `owner_id > 0` and resolves to a MapSprite, sends `HIT` through that owner object with the target's ID and the new DamageData;
- otherwise directly invokes `Character.a(Damage;IZI)V` on the target with the Damage component and zero-valued context arguments.

The ownerless fallback therefore bypasses the ordinary HIT handler and does not carry a resolved attacker object. The owner-resolved path is an ordinary HIT dispatch, but it represents periodic area-effect damage, not the original projectile collision packet.

### 15.4. Updated coverage conclusion

Projectile type d is now traced through its full source-level chain:
`Projectile(type d) -> AreaEffects.b -> MapEffectEntity -> MapEffect periodic tick -> owner-resolved HIT OR ownerless direct Character Damage`.

The original owner ID and explosion/effect ID are preserved into the MapEffect. The final damage event may nevertheless lose resolved-actor context when the owner is zero or no longer resolves. A future damage observer must distinguish:
- original projectile event;
- later periodic MapEffect tick;
- owner-resolved MapEffect HIT;
- ownerless MapEffect direct Damage fallback.

**Status:** source-level type-d producer chain closed for this archive. Runtime behavior and exact per-effect timing/data remain separate questions. No code changed.


## 16. Hybrid Mob-record lifecycle and cleanup audit

A full Hybrid Smali reference scan for `CharacterEffects.mob` found six field accesses across the archive:

- `MobAbilities.ensure(NPC)`: reads the field; returns the existing Mob record immediately if non-null; otherwise creates and assigns a new `MobAbilities$Mob`.
- `MobAbilities.mob(CharacterSheet)`: read-only accessor; returns the current field or null.
- `Character.r0()`: reads the current Mob reference, creates a new `CharacterEffects` object, then copies the same Mob reference into the new effects object.

No other direct field write or explicit null-clear of `CharacterEffects.mob` was found in the Hybrid archive.

### Lifecycle implications

- Mob state is attached to the NPC's CharacterEffects, not to a global map keyed by NPC ID.
- `ensure()` does not revalidate or rebuild an existing Mob record against the NPC's current Spawn ID, family, tier or identity. Existing state wins.
- The `Character.r0()` code path preserves the same Mob object when it replaces CharacterEffects, so any state in the Mob record (quirks, adaptation counters, Battle-reader history, shield pool and cooldowns) survives that effects-object replacement.
- No explicit cleanup routine for the Mob record was found in the scanned Smali. Ordinary object reachability/garbage collection may reclaim it when the owning NPC/CharacterSheet/effects become unreachable, but this is not an explicit game-level reset.
- The `r0()` method had no direct `->r0()V` callsites in the archive-wide literal invoke scan. Its presence proves a preservation path exists in code, not that the path is exercised during normal gameplay.
- NPC object pooling/reuse or save/load reconstruction was not proven either way by this field-reference census.

**Status:** the record's attachment, lazy initialization, existing-record reuse and effects-replacement preservation are source-confirmed. Exact NPC removal/reuse and save/load lifecycle remain unresolved. This also qualifies the earlier adaptation note: adaptation persists at least as long as the same Mob record remains attached; no claim is made that it survives NPC destruction or a reconstructed NPC.


## 17. Hybrid post-contact pipeline and exact Mob onHit effects

Direct source trace: `Character.finishSkillContact` -> `SetEffects.afterContact` -> `SetEffects.afterContactSets` -> `MobAbilities.onHit` -> `MobQuirks.onHit` -> `WorldAnswer.onHit`.

### 17.1. Eligibility and ordering

- `finishSkillContact` only enters the after-contact block when the resolved `SkillContactResolution.damage > 0`.
- `SetEffects.afterContactSets(attacker,target,DamageData,damage,critical)` rejects a null attacker, missing attacker sheet, non-positive damage, and any DamageData with `setProc=true`.
- For a valid target distinct from the attacker, it first calls `WeaponMastery.afterHit` if the target is alive.
- It then calls `MobAbilities.onHit` only when the target is an NPC and its sheet is not dead.
- `MobAbilities.onHit` again requires a Mob record, positive damage and an attacker that is not dead/disabled. It then runs family behavior, affix behavior, `MobQuirks.onHit`, and finally `WorldAnswer.onHit`.
- The damage amount supplied to these routines is the resolved positive contact damage, not the original raw DamageData component HP.
- Because the wrapper rejects `setProc=true`, proc-generated hits (including reflected/secondary proc packets) do not recursively trigger this post-contact system through this path. This is separate from the incoming-defense pipeline, which has its own per-component processing.

### 17.2. Family on-hit effects

The following branches are from `MobAbilities.onHit` and the exact `MobAbilities$Family` enum ordinal order in this archive:

| Family | Condition / chance | Effect |
|---|---|---|
| Canine | Tier >= 2; 15% | `slow(2.0f)` |
| Spider | Always | Toxic DoT, max(1, damage/4), duration 3 |
| Vermin | 25%; tier >= 1 | Toxic DoT, max(1, damage/5), duration 2 |
| Worm | Always | Armor shred |
| Snake | Always Toxic DoT; separately 20% | Toxic DoT max(1, damage/4), duration 3; 20% `slow(1.5f)` |
| Insect | Tier >= 2 | Armor shred |
| Zombie | 35% | Toxic DoT max(1, damage/4), duration 3 |
| Ghost | Always | Burn 3 mana |
| Lich | Always | Heal NPC by damage/4 |
| Fire | 30% | Fire DoT max(1, damage/4), duration 2 |
| Ice | 25% | `slow(2.0f)` |
| Shock | 25% | Shock strike for max(1, damage/2) |
| Acid | Always | Armor shred |
| Werewolf | Always | Heal NPC by damage*15/100 |
| Vampire | Always | Heal NPC by damage*30/100 |
| Shadow | Always | Burn 3 mana |

Other family ordinals have no branch in this method. The method uses integer division for the damage-derived values. The exact helper semantics for armor shred, mana burn, DOT ticking and healing caps belong to their own methods and are not inferred from this table.

### 17.3. MobQuirks.onHit effects

| Trait | Condition | Effect |
|---|---|---|
| Rabid (10) | 35% | Toxic DoT max(1, damage/4), duration 3 |
| Potent (14) | Every eligible contact | Toxic DoT max(2, damage/3), duration 4 |
| Rusty Blade (19) | 40% | Armor shred |
| Wailing (21) | 30% | `slow(1.5f)` and chilled message |
| Overcharged (25) | 20% | Sends secondary Shock HIT for max(1, damage/3), with `setProc=true` |
| Thief (7) | Player target, fewer than 3 thefts, 35% | Steals up to available gold; amount = min(player gold, player level*2 + 3 + random[0..5]); persists total and count; sets flee for 2.5 seconds |

Thief persistence:
- `loadStolen` merges Mob fields with `GameVariables` values using max().
- The variable key includes pocket kind (`gold` or `n`), current level and NPC unique ID: `GL_mobthief_<kind>_<CurrentLevel>_<uniqueID>`.
- `saveStolen` writes both values while stolen gold is positive; otherwise removes both variables.
- This is scoped to the current level and NPC unique ID, not a globally stable Spawn ID alone.
- On death, the stored gold is returned to the Player when available, then the Mob counter is reset and persistence is cleared.

## 18. Undying and Loose Bones: exact lethal recovery sequence

### 18.1. Call timing

- `CharacterSheet.computeDamageTaken(...)` applies the resolved amount through `CharacterStats.damage(amount)` before returning.
- `Character.receiveDamage` then calls `CombatPassives.afterDamageComponent(target, sourceId, Damage, resolvedDamage)`.
- That callback ignores null Damage and non-positive resolved damage. For a positive component it calls `MobAbilities.afterDamage(target)` first, then `SetEffects.afterDamage(target)`.
- Thus Mob recovery is evaluated after the current component has already modified missingHP and may have made the NPC dead.

### 18.2. Undying (trait 36)

- Requires trait ID 36, `undyingUsed=false`, and `lastHitType` not equal to Fire or Spirit.
- `lastHitType` is assigned from the current DamageType ordinal in `MobQuirks.defense` for each incoming component.
- On success, sets `undyingUsed=true` and increments a static diagnostic counter.
- Fire/Spirit lethal damage does not consume the one-time use; a later eligible lethal hit can still trigger it.
- `MobAbilities.afterDamage` tries Undying before Skeleton/Loose Bones recovery.
- Successful recovery heals missingHP to maxHP-1, i.e. exactly 1 HP remaining; sets `collapsedUntil=now+3s`; stops movement; displays the recovery message and DEATH effect.
- Since missingHP is brought below the dead threshold, the ordinary NPC death/reward path is avoided for that lethal component.

### 18.3. Loose Bones (trait 18) and Skeleton baseline

During `MobQuirks.setUp`:
- If Loose Bones is present and tier is 1 or 2, `bonesLeft=1`.
- Otherwise, if Loose Bones is present, `bonesLeft=2`.

During `MobAbilities.afterDamage`, if Undying did not succeed:
1. A Skeleton family NPC of tier 1 or 2 gets one separate baseline reassembly if `reassembled=false`. This does not require Loose Bones and sets `reassembled=true`.
2. Otherwise, if tier <= 3, call `MobQuirks.reassemble`. It requires trait 18 and `bonesLeft>0`, decrements bonesLeft and returns true.
3. If neither condition succeeds, no recovery occurs.
4. Any successful recovery uses the same 1-HP / 3-second collapse / stop-moving / DEATH-effect sequence.

Implications:
- Tier 1–2 Skeleton with Loose Bones can have its one baseline Skeleton reassembly plus one additional Loose Bones reassembly.
- Tier 3 with Loose Bones can reassemble up to twice.
- Tier 1–2 non-Skeleton with Loose Bones can reassemble once.
- The recovery method has an explicit `tier <= 3` gate. A tier-4+ Mob cannot use Loose Bones through this method, even though setup assigns `bonesLeft=2` for non-tier-1/2 values if the trait is assigned. Champion override eligibility for that combination should be checked against the actual champion table before interpreting this as a reachable gameplay bug.

Undying is independent of the reassembly counters; after Undying is consumed, later deaths can still use Skeleton/Loose Bones recovery if eligible.

## 19. Death hook, death hazard and reward ordering

### 19.1. Normal NPC death sequence

In Hybrid `NPC.die()`:
1. Existing regeneration/immortal/companion-specific branches are evaluated first; not every lethal transition necessarily enters the normal reward/death-effects path.
2. In the normal death branch, AI is requested to enter DEAD and the conversation tag is cleared.
3. `MobTactics.onDeath(NPC)` is called inside a RuntimeException guard.
4. Only after that call does the normal loot/reward processing continue.

Inside `MobTactics.onDeath`:
1. `Nemesis.onDeath`.
2. `MobQuirks.avenge`.
3. `TraitGrowth.onDeath`.
4. If a Mob record exists and `deathHandled=false`, set it true and call `WorldAnswer.onDeath`.
5. Call `MobQuirks.onDeath`.
6. Continue tier/group logic; nearby members of the same tactical group may panic/flee if they qualify.

The `deathHandled` guard is partial, not a guard around the whole method: Nemesis, Avenger and TraitGrowth calls occur before it. If `deathHandled` is already true, execution jumps out before WorldAnswer, MobQuirks.onDeath and the later group-panic pass. Whether NPC.die can legitimately be invoked more than once for one NPC instance remains a lifecycle question.

### 19.2. MobQuirks.onDeath: Thief return and death burst

The method requires a Mob record with non-zero `quirk1`.

- Thief: loads persisted stolen gold, returns the full stored amount to the Player if Player exists, resets the Mob amount and calls `saveStolen` to clear persistence.
- Bloated (20) takes precedence over Unstable (24) if both are present and uses Toxic damage.
- Otherwise Unstable chooses damage type from family: ICE -> Cold, SHOCK -> Shock, ACID -> Toxic, all other families -> Fire.
- Base burst damage is `max(2, maxHP/25)`.
- If the NPC has `undead`, `ClericSkillsV5.suppressDeathHazard` reduces the amount by its returned percentage; the final result is rounded and clamped to at least 1.
- Calls a helper named hostilesAround with radius parameter 80. The helper actually selects every active Character in GameLevel.list1 within Euclidean distance 80, excluding the dying NPC and NPC companions. It does not check faction hostility or friendliness; the Player and unrelated/friendly NPCs can therefore be included. Each selected Character receives a DoT with null attacker, selected type, computed amount and duration 3.
- Cold burst additionally applies `slow(2.0f)`; Acid burst additionally shreds armor.
- This death burst is executed before the loot/reward code in NPC.die. It does not itself cancel the death or resurrect the NPC.

### 19.3. Loot and XP

- Loot is rolled only when `respawned=false`, `droppedloot=false`, and `lootTable` is non-empty.
- The NPC is marked `droppedloot=true` before rolls.
- Event loot is rolled when `eventSpawnLocation` is present and differs from the empty string.
- `MobAbilities.lootRolls` returns 2 for Elite or Champion; otherwise 1. Each roll iterates the configured loot-table entries and drops item/gold results at the NPC position offset.
- `MobAbilities.xpMultiplier`: Elite returns 1.5; otherwise delegates to MobQuirks. Champion returns 1.5; a non-weakness primary quirk returns 1.15; weakness or no qualifying quirk returns 1.0.
- Respawned NPC XP is divided by 10 after applying the Mob multiplier, then adjusted by BloodMoon before awarding Player XP.
- The NPC death path gates player reward processing when `killedByNPC=true` unless `alwaysReward=true`. This is separate from whether MobTactics.onDeath and MobQuirks death effects execute.

### 19.4. Confirmed interaction boundaries

- Undying/Loose Bones recovery runs after a positive damage component has already been applied, but before the later normal NPC death/reward path.
- MobQuirks.onDeath is not the resurrection hook; it runs only after the normal NPC death branch has been entered.
- Death burst occurs before loot and XP and uses a null attacker for its DoT source.
- Loot-roll count and XP multiplier are independent MobAbilities reward modifiers.
- `deathHandled` protects only a portion of MobTactics.onDeath, not all pre-guard callbacks.

**Status:** source-level post-contact effects, lethal recovery, death-hook ordering and reward modifiers extracted from the exact Hybrid archive. Active-side compatibility and runtime behavior remain unverified. No code was changed.


### 18.4. Multi-component contact interaction

The Hybrid `Character.receiveDamage` path reuses an existing `activeSkillContact` when one is already in progress, and at the start of each component it checks whether the target is currently alive. The resolved component is then applied by `CharacterSheet.computeDamageTaken`, followed by `CombatPassives.afterDamageComponent` and `MobAbilities.afterDamage`.

Consequently, if one component kills the NPC and Undying or a reassembly restores it to 1 HP, a later component from the same multi-component skill contact can pass the alive check and kill it again. There is no packet-level one-recovery guard in `MobAbilities.afterDamage`; the actual limits are `undyingUsed`, `reassembled` and `bonesLeft`.

This is a source-confirmed possibility from the component loop and recovery state, not a claim that every multi-component skill can generate enough lethal components in practice. It means one attack packet may consume more than one separate resurrection resource if its components are processed sequentially after each recovery. Also, `lastHitType` is overwritten by each component's `MobQuirks.defense` call, so the damage type of the component that actually causes each lethal transition governs Undying's Fire/Spirit exclusion.

## 20. Death side systems: Avenger, Pack Leader, Nemesis, WorldAnswer and TraitGrowth

The preceding §19 established the outer order. This section records the exact side effects of the callbacks invoked by MobTactics.onDeath.

### 20.1. MobQuirks.avenge is a multi-purpose death callback

It executes before the deathHandled guard in MobTactics.onDeath and performs three independent tasks:

**Minion cleanup**
- If the dead Mob record has a non-empty minions list, every still-active minion is passed to MobQuirks.vanish, then the list is cleared.
- This cleanup is not gated by Summoner trait ID; it applies whenever the Mob record tracks minions.

**Pack Leader (trait 34)**
- Scans active NPCs in GameLevel.list1, excluding the dying NPC.
- Candidate must be alive, friendly to the dying NPC's factions, have a Mob record marked hostile, not be a Champion, have Coward trait (8), and not be listed by MobProfiles.neverRuns.
- Manhattan distance must be <=240.
- Each qualifying candidate is marked fled=true with fleeUntil=now+4s.
- Displays the “pack broken” message once, on the first qualifying ally.
- This scan is faction/radius based; it does not call sameTacticalGroup.

**Avenger (trait 33)**
- The scan runs only if the dying NPC has a Mob record and is hostile, or the dying NPC is summoned.
- Searches active NPCs other than the dying NPC. Candidate must be alive, have Avenger trait (33), have fewer than 3 vengeance stacks, be within Manhattan distance <=260, and be friendly to the dying NPC's factions.
- Each qualifying Avenger gains one vengeance stack, up to 3.
- It heals that NPC by max(1, maxHP*8/100), shows the vengeance message and SPELL effect.
- The offensive modifier reads vengeance and adds +0.12 per stack to the damage multiplier. Three stacks therefore contribute +0.36.
- This scan also uses faction relation and distance, not tactical-group identity.

### 20.2. WorldAnswer death carry

- WorldAnswer.onDeath(NPC,Mob) returns immediately if Mob is null or Mob.carry==0.
- Otherwise it copies the carried item ID locally and immediately clears Mob.carry.
- It then checks NPC.rewardsLoot(). If false, it returns after clearing the field; the carried item is not dropped.
- If true, it drops the carried item at NPC coordinates +32/+32, increments the WorldAnswer drop counter and writes a game-log entry with item name and any associated ItemPower name.
- NPC.rewardsLoot() is true when the NPC was not killed by another NPC, or alwaysReward=true, and the NPC is not respawned.
- Thus WorldAnswer carry obeys the normal reward/respawn gate, but the carry field is consumed even when that gate prevents the physical drop.

### 20.3. Nemesis death reward

When Nemesis.isNemesis(NPC) is true:
- Reads current Nemesis rank, kill count and flee count.
- Clears the active Nemesis fields: id, rank, adapt, kills, fled, escaped and move.
- Increments the persistent slain counter and persists the Nemesis state.
- If Player exists, awards gold:
  rank * 400 + (kills + fled) * 150.
- If item ID 0x2288 exists in Rules, attempts to add it to the Player backpack; the log labels this reward as the Nemesis trophy.
- Displays the Nemesis slain message and writes the gold/trophy reward to the game log.
- This method has no explicit NPC.rewardsLoot() check. It is called before WorldAnswer and ordinary NPC loot/XP processing.

### 20.4. TraitGrowth death award

- Requires a Player, a Mob record, and Mob.hostile=true.
- Manhattan distance from dead NPC to Player must be <=600.
- Award amount is selected in this order:
  - Tier >=4: 40 points.
  - Else Champion: 20 points.
  - Else Elite or tier >=3: 8 points.
  - Otherwise: 0.
- Calls TraitGrowth.add(points,0); announces only if that call succeeds.
- This runs before WorldAnswer, MobQuirks.onDeath and ordinary loot/XP.

### 20.5. Combined normal-death callback order

For a normal NPC death, the source order inside MobTactics.onDeath is:

1. Nemesis.onDeath (state reset and possible gold/trophy).
2. MobQuirks.avenge (minion dismissal, Pack Leader rout, Avenger heal/stack).
3. TraitGrowth.onDeath (trait-growth points).
4. Conditional CombatFx kill presentation.
5. deathHandled check; first execution sets it true and calls WorldAnswer.onDeath.
6. MobQuirks.onDeath (Thief return and Bloated/Unstable burst).
7. Later tactical-group panic/flee pass.
8. Return to NPC.die(), which then performs ordinary loot and XP/reward handling.

This order has several non-obvious consequences:
- Nemesis rewards and TraitGrowth are independent of the ordinary loot-table loop.
- WorldAnswer carry is gated by rewardsLoot(); Nemesis reward code is not.
- Avenger and Pack Leader effects happen before WorldAnswer and MobQuirks death effects.
- The partial deathHandled guard can skip WorldAnswer and MobQuirks.onDeath on a repeated invocation, but it does not cover Nemesis, Avenger, TraitGrowth or the earlier CombatFx call.
- A Mob record with tracked minions has those minions dismissed before other death-side effects.

**Status:** side-system methods directly extracted from the same Hybrid archive. No runtime claims are made; no code changed.


## 21. Shared helper semantics used by on-hit and death effects

The helper bodies used by §17–20 were traced to avoid treating their arguments as self-explanatory.

### 21.1. Damage over time

`MobAbilities.dot(target, source, type, perTick, ticks)` stores one active DoT slot in the target's `SetEffects.State`:
- If an existing DoT has positive ticks and its remaining nominal total (`dotPerTick * dotTicks`) is greater than the proposed total (`perTick * ticks`), the new DoT is rejected.
- Otherwise the new DoT replaces the old one. DoTs do not stack as separate independent slots.
- Stores type, per-tick amount, tick count, and source unique ID (zero if source is null).
- First tick is scheduled for `now+1s`; each subsequent tick is one second later.
- Toxic DoT also extends `skillPoisonUntil` to at least `now + ticks + 1s`.
- Fire uses FLAME visual; other types use TOXIC visual in this helper.

`MobAbilities.tickVictim(target)`:
- Runs only for a non-null target with sheet/effects that is not dead or disabled, and a positive remaining DoT tick count.
- At/after `dotNextAt`, decrements ticks, schedules the next tick at `now+1s`, resolves source by actor ID, and applies one strike.
- If the source ID no longer resolves to a living Character, the target itself is used as the strike source.
- The strike creates DamageData with `setProc=true`; it therefore does not re-enter SetEffects.afterContact/onHit processing.
- The DoT is one tick per second for the configured tick count, subject to the target remaining alive/active.

### 21.2. Armor shred

- `MobAbilities.shred(target)` stores stacks and expiry in the target's SetEffects.State.
- If the previous `shredUntil` has elapsed, stacks reset to zero before adding the new stack.
- Stack count is capped at 3; every application refreshes expiry to `now+6s`.
- `MobAbilities.armorShred(sheet)` returns `shredStacks*2` while `now < shredUntil`, otherwise zero.
- Active Hybrid CharacterSheet defense calculation subtracts this returned value from the armor/defense total. Maximum shred is therefore **6 defense points for 6 seconds**.
- The first stack displays the acid message; further stacks do not repeat it until the stack sequence expires and restarts.

### 21.3. Mana burn, healing and secondary strike

- `burnMana(target, amount)` spends `min(currentMana, amount)`; it does nothing when current mana is zero and catches RuntimeException.
- `heal(target, amount)` requires amount >0 and target sheet not dead, then delegates to CharacterSheet.heal. The helper itself does not add a separate cap; the sheet's heal implementation controls final HP.
- `strike(source,target,type,amount)` requires both actors, positive amount and target not dead/disabled. It creates same-type DamageData, marks `setProc=true`, and sends HIT to target.
- Therefore Shock/Fire secondary strikes and DoT ticks are proc packets and are intentionally excluded by the post-contact wrapper's setProc guard.

### 21.4. Revised interpretation

Family and quirk on-hit effects are not independent additive stacks of poison or armor shred:
- Multiple DoT applications compete for one target DoT slot; the higher nominal total wins, while a weaker new DoT is ignored.
- Multiple shred effects stack to at most 3, each stack subtracting 2 defense, with a shared six-second refresh timer.
- Secondary proc hits can still deal damage and enter the incoming damage path, but do not recursively trigger the post-contact onHit callbacks.


## 22. Remaining post-contact layers: Mob affixes and WorldAnswer

### 22.1. MobAbilities affix on-hit effects

These run after the family-specific branch and before MobQuirks.onHit:

| Mob affix value | Condition | Effect |
|---|---|---|
| 4 | Every eligible contact | Heal NPC by integer damage/4 |
| 5 | 30% | Slow attacker with slow(2.0f), ICE visual |
| 6 | Every eligible contact | Fire DoT max(1, damage/5), duration 3 |

The common MobAbilities.onHit eligibility still applies: Mob record exists, resolved contact damage >0, and attacker is not dead/disabled. The target NPC must already have passed SetEffects.afterContactSets' alive check.

### 22.2. WorldAnswer wound

WorldAnswer.onHit calls wound before any carry boon, under its global reentrancy guard.

Wound eligibility:
- WorldAnswer OFF must be false.
- Mob must exist and be hostile.
- Resolved contact damage must be positive.
- Attacker/target character must be Player or an NPC companion.
- DamageData with setProc=true is rejected by WorldAnswer.onHit before wound is called.
- WorldAnswer mode must be non-zero.

Chance and healing-reduction amount:
- Nemesis Mob or Champion: 40% base chance; 50% healing reduction.
- Tier >=3: 30% base chance; 40% healing reduction.
- Elite below tier 3: 35% chance; 35% healing reduction.
- Otherwise, a cutter family at tier >=1 with WorldAnswer power >=8: 10% chance; 25% healing reduction.
- Mode 2 increases the selected chance by one third (integer arithmetic).
- On success, it calls SkillRuntimeV5.healingReduction for 6 seconds with the selected percentage and increments the WOUNDS counter. It shows the wound message if SkillStatusV5.adjustHealing reports the full requested reduction was applied.

The effect is healing reduction, not direct damage or a conventional damage-over-time effect.

### 22.3. WorldAnswer carried-item boon

This phase runs only when Mob.carry is non-zero and the hit target is Player or companion. It first calls announce(), which displays/logs the carried item once per Mob record via carrySaid.

Boon values handled by onHit:
- Boon 1: sends a proc HIT of Mob.boonType for max(1, round(contactDamage * 0.20 * multiplier)).
- Boon 2: heals the attacking NPC by max(1, round(contactDamage * 0.25 * multiplier)).
- Boon 4: on a successful 20% roll (30% if boonGreat), slows the party target by 1.5f (2.25f if boonGreat). Successful activation sets boonReadyAt=now+6s.
- boonGreat sets multiplier to 1.5 for damage/healing/slow strength.
- Other boon values have no branch in this method.

The whole WorldAnswer.onHit method has a global inHit guard and a RuntimeException/finally reset path. Its own setProc check prevents its proc damage from recursively triggering WorldAnswer effects.

### 22.4. Full post-contact callback order

For an eligible positive contact against a living NPC, the source order is:

1. WeaponMastery.afterHit.
2. MobAbilities.onHit:
   - family on-hit branch;
   - Mob affix on-hit branch;
   - MobQuirks.onHit;
   - WorldAnswer.onHit:
     - wound;
     - carried-item announcement and boon, if carry is present and target is party.
3. Remaining SetEffects after-contact item-set effects.

The post-contact wrapper excludes setProc packets, while the separate incoming damage pipeline still processes the damage itself. This explains why proc damage can hurt, trigger incoming mitigation and lethal recovery, but cannot recursively create another round of family/quirk/WorldAnswer after-contact effects.

**Status:** affix and WorldAnswer post-contact behavior directly extracted from the Hybrid archive. Active equivalents and balance/runtime behavior remain unverified.


## 23. NPC.die early recovery branch and reward suppression gates

The exact Hybrid NPC.die branch was re-opened to resolve the earlier shorthand about regeneration, immortal and companion recovery.

### 23.1. Early recovery / disable branch

Before the normal death pipeline, NPC.die computes:
- Regeneration recovery eligibility: NPC has the regeneration attribute and receivedDamage is null or does not contain Fire damage.
- Immortality: NPC has the immortal attribute.
- Summoned/companion-spawn status: NPC.companionSpawn is true.

If any of these conditions is true, NPC.die:
1. Sets MapActor state to DISABLED.
2. Requests AI state DEAD.
3. Sends the NPC a RECOVER message with its own unique ID and 8.0f parameter.
4. Returns immediately.

This branch does not call MobTactics.onDeath, MobQuirks.onDeath, WorldAnswer.onDeath, ordinary loot or XP. A regeneration NPC hit by Fire does not qualify through the regeneration condition; it proceeds to the normal death branch unless another early condition applies. The immortal and companionSpawn conditions are independent of the incoming damage type.

### 23.2. Normal death versus reward eligibility

For NPCs entering the normal branch:
- MobTactics.onDeath and its death-side effects run before the killedByNPC reward gate.
- If killedByNPC is true and alwaysReward is false, the later normal loot/XP reward block is skipped.
- WorldAnswer.rewardsLoot uses the same killedByNPC/alwaysReward condition and additionally rejects respawned NPCs.
- Ordinary loot also requires not respawned, not already droppedloot and a non-empty lootTable.
- Respawned NPCs can still reach the normal death callbacks, but ordinary loot is skipped and XP is reduced to one tenth before BloodMoon adjustment.
- Nemesis reward code has no explicit rewardsLoot gate; it runs earlier inside MobTactics.onDeath if the NPC is the active Nemesis and a Player exists.

This separates three questions that must not be conflated: whether the NPC enters normal death callbacks, whether it drops carried/ordinary loot, and whether it grants ordinary XP.

**Status:** source-confirmed branch and gates from the Hybrid NPC.smali archive. No runtime behavior is claimed.


### 19.5. Correction: hostilesAround is not faction-filtered

Direct inspection of MobQuirks.hostilesAround(NPC, radius) shows that its name is misleading:
- Iterates GameLevel.list1 and accepts Character instances other than the dying NPC.
- Excludes dead/disabled characters.
- Excludes NPCs for which isCompanion() is true.
- Uses squared Euclidean distance (dx*dx + dy*dy <= radius*radius), not Manhattan distance.
- Does not call isFriendlyTo, compare factions, or inspect Mob.hostile.

Therefore Bloated/Unstable death DoT can affect the Player and any other active non-companion Character in radius 80, including faction-friendly/unrelated NPCs. This is broader than “nearby hostiles” and must be preserved as the actual source behavior in the research record.


## 24. WorldAnswer wound healing-reduction status semantics

The WorldAnswer wound helper delegates to SkillRuntimeV5.healingReduction, which delegates to SkillStatusV5.healingReduction/apply.

- The status is keyed as `heal:wa_wound` in a per-CharacterSheet status map.
- Duration is six seconds from application. Reapplication preserves the later of the existing expiry and new expiry.
- Percentage is clamped to a maximum of 95 by SkillStatusV5.apply.
- Healing reductions are not added together. SkillStatusV5.strongest selects the maximum active healing-reduction percentage across all current statuses.
- SkillStatusV5.adjustHealing(base) computes round(base * (1 - strongestPercent/100)), clamped to zero.
- The wound routine calls adjustHealing(target,100) before applying the new wound. It displays the wound message only if the target was receiving the full 100 healing before this application; an already-active healing reduction suppresses the message, but does not prevent the new status from being applied.
- Reapplying the same `wa_wound` key updates its percentage to the new wound amount and extends expiry to the later time. It does not preserve the maximum old percentage for that same key; other simultaneous keys still participate in strongest().

Thus wound is a timed healing-reduction status, not a permanent attribute and not an additive stack. Multiple sources compete by strongest percentage, while the same WorldAnswer key refreshes its duration and replaces its stored percentage.


## 25. Post-contact damage is aggregated per SkillContactResolution

The exact Hybrid `Character$SkillContactResolution.addComponent` method confirms:
- Each resolved Damage component increments `resolvedComponents`.
- It accumulates rawDamage, mitigationInputDamage and final `damage` using non-negative, overflow-safe addition.
- It accumulates absorbed and guard-absorbed damage separately.
- It ORs evaded, immune, critical and projectileDamage flags across components.
- It tracks whether damage types are mixed.

`Character.finishSkillContact` reads the accumulated `damage` field and calls `SetEffects.afterContact` once when that aggregate is positive. It then emits the summarized HIT contact event and consumes contact visuals.

Therefore:
- Family/affix/MobQuirks/WorldAnswer post-contact effects execute once per completed skill contact, not once per Damage component.
- Their damage-derived values use the aggregate resolved contact damage across components.
- This is distinct from incoming defense and `MobAbilities.afterDamage`, both of which run per individual Damage component.
- A multi-component attack can therefore cause several per-component incoming-defense/recovery checks, but only one normal post-contact callback for the completed SkillContactResolution.
- Proc-generated DamageData is rejected by the after-contact wrapper, so proc component damage is not added as a separate post-contact event through this route.

This per-contact versus per-component distinction is a core compatibility constraint for any future active-side mapping.


## 26. Updated Hybrid-to-active event boundary matrix

This is a research mapping only, not an approved hook plan. Active baseline: `smali(20261121-155808).zip`, SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`.

| Hybrid behavior | Hybrid event granularity | Active candidate boundary | Critical compatibility condition |
|---|---|---|---|
| Incoming defense: Fading, Battle-reader, Shell, Reflector, MobQuirks mitigation, adaptation, Mana Shield | Once per Damage component, with packet context passed where available | Active `Character.a(Damage;IZI)V` before final damage/death dispatch; HIT handler for packet context | Component boundary lacks full DamageData/move identity by itself. Direct damage producers must be classified; sender 0 stays unknown. |
| Post-contact family/affix/quirk/WorldAnswer onHit | Once per completed SkillContactResolution, using aggregate positive resolved damage; only if target remains alive; setProc packets excluded | Active central HIT handler after primary Damage list and aggregate missingHP delta, before secondary proc loop | Check target alive and DamageData.setProc. Do not run once per component. Ownerless MapEffect and ScriptedAction direct Damage do not enter the normal HIT contact path. |
| Undying / Skeleton reassembly / Loose Bones | After each positive Damage component has already changed missingHP; may restore to 1 HP before normal NPC death | Active component resolver immediately after HP mutation and before virtual MapActor.E() terminal dispatch | Must preserve current lethal DamageType and allow multiple sequential components to see the restored alive state. Separate from NPC death callback. |
| MobQuirks death effects: Thief return, Bloated/Unstable | Once in normal NPC.die path | Active NPC.E() after regeneration/immortal/companion recovery exits and before ordinary reward handling | Do not run on early RECOVER/DISABLED branches; respect killedByNPC/alwaysReward and respawned loot gates only where the Hybrid method does. |
| Nemesis / Avenger / Pack Leader / TraitGrowth / WorldAnswer carry | Normal NPC death callback, before ordinary loot/XP | Same active NPC.E() death branch, but separate sub-callbacks with explicit idempotence | Hybrid callback order is significant; deathHandled only partially guards it. WorldAnswer carry obeys rewardsLoot, Nemesis does not. |
| Ordinary loot and XP modifiers | Later normal death/reward processing | Active NPC.E() existing loot/XP branch | Keep existing reward classification, respawn behavior, event loot and on-die actions intact. |

### Coverage decisions still required before implementation

1. Decide whether post-contact quirks should affect only ordinary actor-to-actor HIT contacts, matching Hybrid's finishSkillContact semantics, or also direct MapEffect/ScriptedAction damage. The latter requires explicit source adapters; a shared Damage component alone is insufficient to recreate the complete contact context.
2. Decide whether environmental/proc damage should be eligible for Undying and reassembly. Hybrid evaluates afterDamage on positive components, but its lastHitType and incoming defense path depend on how the Damage component reached MobQuirks.defense.
3. Define per-NPC state ownership and lifecycle in active code. CharacterEffects currently has no Mob field; state must not leak across reused NPC objects or persist accidentally across reconstructed NPCs.
4. Keep death effects and death recovery separate. Recovery must happen before NPC.E; onDeath effects must happen only after the normal death branch is confirmed.
5. Add explicit once-only/idempotence policy for each death callback rather than relying on Hybrid's partial deathHandled guard.

No active files were changed. No Smali hooks, patches, builds or runtime tests were performed.
