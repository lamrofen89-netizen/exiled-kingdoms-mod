# Hybrid Mod Research Journal — Volume 4

Continuation of the Hybrid-vs-active-mod audit. Volume 3 contains the recovered Hybrid archive inventory and broad feature-system research. This volume narrows the next implementation boundary: the active NPC AI extension points, consumable behavior, and the feasibility of integrating Hybrid tactical behavior without replacing the existing AI state machine.

## Scope and baselines

- Active Smali: user-supplied `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.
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

## Enemy-system presence audit: exact current archive result

A full Smali reference scan found:

- Hybrid references: 242 `MobAbilities`, 200 `MobQuirks`, 63 `MobTactics`, 135 `Nemesis`, 130 `WorldAnswer`, 24 `BloodMoon`, and 153 `DungeonTrials` invoke references.
- Active archive: no `MobAbilities`, `MobQuirks`, `MobTactics`, `Nemesis`, `BloodMoon` or `DungeonTrials` classes/references.
- Active `WorldAnswer` is only a small stub with `modeName()` and `powerLine()`; its only found call references are from `GrimoireHeroV5` presentation code.
- Active `ItemPowers` is a small stub and is not the Hybrid ItemPowers engine. Volume 3 contains the detailed size/API comparison.
- Active `WorldEvents`, `WorldEvent`, `DynamicEvent` and `EventLocation` classes exist. Their method structures correspond to the Hybrid named equivalents, with obfuscated method names in the active archive. The active event engine and DynamicEvent lifecycle were already traced in Volume 3; only active-vs-Hybrid data-table differences remain open.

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
- Whether every active MobBrain callback is reached for all AI subclasses, not only PatrollerAI.
- Whether active Spawn data has sufficient stable fields for deterministic family/tier/quirk assignment without extending its schema.
- Full active-vs-Hybrid event and location data comparison; active data files are not included in the current Smali ZIP.
- Runtime behavior, performance and save/load safety of any proposed MobRuntime record.

No Smali, rules, assets, APK or gameplay state modified or tested.
