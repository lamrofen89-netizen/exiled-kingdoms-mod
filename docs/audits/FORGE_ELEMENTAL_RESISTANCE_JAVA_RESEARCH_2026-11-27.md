# Forge Java Expansion — Elemental Damage & Resistance Research Checkpoint

Date: 2026-11-27
Branch: `forge-java-migration`
Status: GitHub audit review started; current-source Smali verification is pending.

## Research protocol

This task begins from existing project audits and notes, not a blind archive-wide Smali scan. The audit findings below are treated as version-qualified research leads. Next, each exact class/method/field is checked against the latest user-provided Smali archive. The current Smali source is authoritative; old GitHub audit claims are not automatically current.

## Reviewed project documents

- `Кузница/FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md`
- `docs/audits/FORGE_ROADMAP_2026-11-26.md`
- Search hits in `Кузница/UPGRADE_ITEMMANAGER_DESIGN.md` (historical/legacy design; not automatically the current Forge contract)
- Forge UI display audit and cold-start documentation were searched for context.

## Existing findings from the Forge stat integration audit

### Current Forge integration reported by the audit
- `CharacterInventory.u()V`: Forge level is added to armor aggregation for canonical equipment identity slots 100–111.
- `CharacterInventory.m()I`: off-hand damageBonus path reads Forge level for canonical slot 101.
- `ForgeCombatBridge`: main-hand level is read for inventory-backed weapon min/max damage paths, canonical slot 100.
- The audit labels these static-source findings, not runtime confirmation.

### Resistance aggregation and identity
- Obfuscated helper `Ld/a/a/a/a;->a(ILCharacterSheet$ResistanceType;I)I` resolves Rules.Item resistance and adds an accumulator.
- This helper has no owner, slot, or ItemManager InstanceId context. Forge instance level must be resolved in the caller that knows the actual owner and canonical slot; do not try to infer instance identity inside this helper.
- `CharacterInventory.a(ResistanceType)` returns the resistance aggregate.
- `CharacterSheet.a(ResistanceType)` normally combines inventory resistance and effect resistance, with a separate Mage Armor elemental contribution.
- When `hardcoded_resistances` is non-null, the audited branch uses hardcoded resistance plus effects instead of inventory resistance. A generic equipment hook must not alter that branch.
- `CharacterResistances` setters/getters were reported as direct assignments/reads with no storage-level clamping.

### Damage mitigation path reported by the audit
- `CharacterSheet.b(DamageType)` maps incoming type to the corresponding ResistanceType and reads effective resistance.
- `CharacterSheet.a(ResistanceType)` combines raw inventory resistance with effects and applicable contributions.
- `CharacterSheet.a(DamageType)` applies a diminishing-return conversion to raw resistance:
  - 0–50: unchanged
  - 51–80: excess over 50 divided by 2, added to 50
  - 81–110: excess over 80 divided by 3, added to 65
  - Above 110: excess over 110 divided by 4, added to 75
  Integer division is used.
- The converted resistance is applied by `CharacterSheet.a(damage, resistance)`: resistance >=100 returns zero damage; otherwise integer damage reduction is `damage * (100-resistance) / 100`.
- Normal/physical damage uses a separate armor path. The audit says `MITIGATION_CAP` is initialized to 0.15 but has no read references in that audited archive; it is not an active universal elemental cap. The physical 15% minimum-damage safeguard is separate.

### Element mapping reported
- Fire → Fire resistance
- Cold → Cold resistance
- Shock → Shock resistance
- Death → Death resistance
- Toxic → Toxic resistance
- Spirit → Spirit resistance
- Normal → armor/physical path, no elemental resistance

### Forge design boundary from existing audit
- Existing Forge visible upgrade contract is Armor and Damage only.
- Resistance, HP/Mana, traits, and other equipment stats are not currently advertised as upgradeable by that audit.
- Existing audit explicitly says not to implement resistance bonuses merely because the aggregation point is understood; the upgrade contract/UI and balance semantics must be deliberately expanded first.
- The current roadmap's elemental/resistance task is exploratory and design-first. It does not approve formulas, unlock levels, costs, or whether both elemental damage and resistance are upgradeable.

## Java migration direction

The next extension must not default to Smali implementation. Planned split:
- Java Forge module: upgrade definitions, eligibility/rules, elemental/resistance calculations, per-instance data semantics, and testable pure logic.
- Smali: only verified game integration hooks and adapters needed to pass game-owned objects/values to Java and apply returned results.
- Keep Forge Level and elemental/resistance upgrade state distinct unless design explicitly chooses a coupling.
- Existing stable Forge Core, badge resolver/renderer, UI and ItemManager are not to be destabilized or broadly rewritten.

## Open verification items against the current Smali archive

1. Confirm the exact current descriptors and method bodies for the audit-listed resistance aggregation, mapping, diminishing-return conversion and final mitigation.
2. Confirm the current equipment aggregation owner/slot context and the two-handed off-hand rules at the exact resistance block.
3. Trace existing elemental weapon damage data/fields and display paths; identify whether current elemental damage is static item data, weapon stats, effects, or another active path.
4. Verify the existing Forge per-instance storage/read API and exact owner/slot identity flow.
5. Confirm current UI/tooltips paths that show elemental damage/resistance.
6. Identify a minimal Smali-to-Java hook surface and what values can be passed without mutating shared Rules.Item or WeaponStats.
7. Record source archive SHA-256, ZIP integrity, static checks, build and runtime status separately once current archive is available/verified.

## No implementation decisions made

Not approved or specified yet:
- Elemental damage formula and per-upgrade increment.
- Resistance formula and per-upgrade increment.
- Which elements are eligible.
- Whether elemental damage, resistance, or both are upgradeable.
- Unlock progression, costs, UI, Forge skill/reputation coupling.
- Any coupling to Forge Level.

## Next action

Obtain/confirm the latest user-provided Smali archive in this working context. Then perform targeted Python inspection of only the audit-listed classes/methods and the newly identified elemental-damage/UI paths. Update this checkpoint with a verification matrix (audit claim → current source location → status → design consequence) before implementation.
