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
