# Forge Java Expansion — Elemental Damage & Resistance Research Checkpoint

Date: 2026-11-27
Branch: `forge-java-migration`
Status: Existing GitHub audits reviewed; targeted current-source Smali verification completed. Rules/items data audit and Java architecture proposal remain pending.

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


## Current-source verification — 2026-11-27

### Archive identity
User source `EK ENB 3.0_src.zip` inspected with Python: SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`; 5,707,203 bytes; 5,001 ZIP entries; 4,778 Smali files; ZIP CRC/read integrity passed. This matches the project's latest recorded source baseline.

### Audit claims checked against current Smali

| Claim | Current source evidence | Result |
|---|---|---|
| Resistance aggregate rebuild | `CharacterInventory.u()V`, lines 2573–2704 | Confirmed: clears aggregate, loops ResistanceType, sums equipped item resistances, stores result. |
| Off-hand resistance excluded for 2H | Same method, lines 2643–2654 | Confirmed explicit `twohander` guard. |
| Inventory resistance getter | `CharacterInventory.a(ResistanceType)I` | Confirmed: returns aggregate object's getter. |
| Hardcoded resistance bypass | `CharacterSheet.a(ResistanceType)I` | Confirmed: hardcoded + effect resistances when hardcoded field non-null; normal branch uses inventory + effects + applicable bonuses. |
| Raw-resistance curve | `CharacterSheet.a(DamageType)I` | Confirmed current tiers: above 50, above 80, above 110; integer division. |
| Damage mitigation | `CharacterSheet.a(Damage)I` | Confirmed: non-Normal uses mapped resistance and reduction helper; projectile reduction is afterward. Normal uses separate armor/defense path. |
| Forge main-hand damage | `CharacterSheet.b(Z)I`, `c(Z)I` | Confirmed inventory-backed branches call `ForgeCombatBridge.getMainhandDamageBonus(sheet)`; hardcoded-weapon branch remains separate. |
| Primary damage type | `CharacterSheet.a(FIZZ)DamageData`, `WeaponStats.damageType` | Confirmed primary packet keeps the weapon DamageType while amount comes from calculated min/max damage. |
| Existing Forge Damage can affect elemental primary damage | Primary packet + current Forge main-hand hook | Confirmed consequence: if WeaponStats primary type is elemental, existing Forge +N increases that typed primary damage. This is general Forge Damage, not a dedicated elemental upgrade. |
| Secondary damage | `WeaponStats.secondary_Damage/secondary_damageType/has_secondary_damage`; CharacterSheet packet builder | Confirmed separate component from primary; existing main-hand Forge level hook is not shown adding to secondary component. |
| Off-hand typed damage bonus | `CharacterInventory.m()I`, `n()DamageType` | Confirmed Forge level is added to off-hand damageBonus at canonical slot 101; off-hand damageBonusType supplies component type. |

Current DamageType enum labels/order verified: 0 Normal, 1 Fire, 2 Cold, 3 Shock, 4 Death, 5 Toxic, 6 Spirit. The resistance switch matches the six elemental types; Normal remains on armor path.

### Design consequence
Existing Forge Damage already increases an elemental weapon's primary damage when its weapon DamageType is elemental. A new feature must be distinguished deliberately (e.g. selectable independent typed bonus, secondary-damage enhancement, or adding an element to Normal damage). These are questions, not approved designs. Do not double-count elemental primary damage by adding another bonus without an explicit formula.

### Verification boundary
- Targeted Python inspection: performed.
- Archive identity/CRC: PASS.
- Current resistance aggregation, getter, CharacterSheet resistance and mitigation APIs, weapon data fields and Forge main-hand bridge: static verification performed.
- Smali assembly/APK build/runtime: not performed.
- Gameplay formulas and upgrade contract: not approved.

### Next research
Continue targeted review of Rules.Item/WeaponStats parsing and data semantics, ForgeParameterBridge and tooltip/UI display for primary and secondary typed damage. Then propose Java Core API and minimal Smali integration seams, still without inventing balance.


## Historical elemental upgrade formula found in the old Forge design

The repository's `Кузница/UPGRADE_ITEMMANAGER_DESIGN.md` contains an older `EkFeat` design/implementation reference. It records elemental increments at levels +1..+6 as `0, 0, +1, +2, +2, +3`, alongside old percentage-based armor/HP/Mana/resistance rules. This is **historical legacy design**, not the current InstanceId-based Forge contract and not approved for reuse. The same document explains that the old system keyed upgrades by `itemId`, conflated duplicate instances, and has been superseded by per-InstanceId status storage. Keep the formula only as a reference for a future design discussion; do not port it or assume it is the intended new balance.


## Current Forge UI and Java-module boundary checked

- Current `ForgeParameterBridge.describe(IIZ)String` is only a delegate to `ForgeParameterCore.describe(IIZ)String`. The inspected Smali core displays Armor + level or primary weapon min/max Damage + level (and the fallback item damageBonus). It does not describe or preview separate elemental/resistance upgrades.
- Current `GrimoireGearV5.bonuses(Item)` displays existing typed `Item.damageBonus` using `damageBonusType`, six trait values, armor/HP/Mana and six resistance values. `damageTag(DamageType)` labels non-Normal typed damage. These are existing item-stat presentation, not Forge selectable elemental upgrade UI.
- `WeaponStats` exposes primary `damageType`, secondary damage flag/value/type and `procEffect`; `Rules.Item` exposes typed `damageBonusType`/flag/value and `procEffect`. These are candidate data fields to map in the next targeted rules-data audit.
- Current Java migration is narrow: `ForgeUpgradeState` and its `ItemStatusAccess` core are Java-backed; `ForgeUpgradeData` remains the Smali facade, and `ForgeParameterCore` is still Smali. Do not call the whole Forge Java-port.

## Historical formula caution

The old `UPGRADE_ITEMMANAGER_DESIGN.md` record includes +1..+6 elemental increments `0, 0, +1, +2, +2, +3`. This is explicitly legacy itemId-based design. It is not part of the current per-InstanceId contract and is not approved balance for the new system.


## Weapon/item parser and display pass — 2026-11-27

Current source confirms the data model/parser fields, but the actual `rules/items.txt` data archive is not present in the mounted source set; therefore individual weapon rows and prevalence of elemental/secondary damage are not yet audited.

### Parser fields verified
- `WeaponStats`: minDamage/maxDamage (parser columns 2/3), primary `damageType` (column 14), optional secondary damage (column 15), secondary type (column 16), proc effect/chance/level (columns 17–19). The parser sets the secondary-damage flag based on whether the secondary-damage field is non-empty.
- `Rules.Item`: typed `damageBonus` + `damageBonusType` + `hasDamageBonus`; resistance values are stored in `ResistanceBonus`; item parser handles `procEffect` as a separate item property.
- Thus three separate notions must not be conflated: primary WeaponStats typed damage, WeaponStats secondary typed damage, and Item.damageBonus typed damage (used by off-hand path).

### Display findings
- Current `ForgeParameterBridge.describe(IIZ)` delegates to `ForgeParameterCore.describe(IIZ)`. The core previews Armor + Forge level or WeaponStats min/max + Forge level, and fallback Item.damageBonus + level. It does not show separate elemental/resistance upgrade choices.
- Current `GrimoireGearV5.bonuses(Item)` shows typed `Item.damageBonus` using its `damageBonusType`, all six trait values, armor/HP/Mana, and six resistance values. The `damageTag(DamageType)` helper labels non-Normal typed bonuses. This is existing-stat display only.
- Forge selection UI has no current preview contract for elemental/resistance upgrades; current Forge Parameter Core is Smali, not Java.

### Data limitation
The source ZIP contains Smali classes, not the active rules/items table. Exact item rows, elemental weapon counts, secondary damage combinations, proc definitions and localized UI labels require the corresponding user-provided rules/data archive. Do not infer those from parser capability alone.

### Next checkpoint
Map current Forge Java module interfaces and storage semantics, then produce a Java-first design proposal for typed elemental/resistance upgrades with minimal Smali seams. Keep legacy elemental formula from old `EkFeat` reference explicitly non-authoritative.


## ItemManager status/storage architecture verified — 2026-11-27

Current source inspection confirms the storage layer needed for a future Java extension:
- `ItemStatusManager.setStatus(owner, physicalSlot, itemId, key, value, expiry)` stores a named status in the existing ItemRecord's status map; status value and expiry are 64-bit values.
- `getStatusValue(...)` performs a non-creating lookup: it resolves the existing record without creating it and returns zero if owner/record/key is absent.
- `transferSlot(sourceOwner, sourceSlot, destinationOwner, destinationSlot)` resolves owner bindings and moves the ItemRecord object itself. Existing named statuses therefore travel with the same per-instance record on transfers, rather than being reconstructed by itemId.
- The existing Forge level uses key `FORGE_UPGRADE_LEVEL`; new elemental/resistance state could technically use additional named statuses on the same record, but **specific keys/schema are not yet selected**.

This is confirmed current-source infrastructure and supports a Java data-driven per-instance design. Do not write statuses or add keys until the gameplay design specifies what state is needed.


## Java-first integration architecture proposal (no gameplay formulas)

This is a technical proposal derived from the verified seams; it does not approve upgrade values or unlocks.

### Java Core
- A pure Java Forge elemental/resistance rules module owns data definitions, type mapping, eligibility/validation, calculations and testable rules.
- It receives normalized inputs (item/instance level, typed base values, selected type, current raw resistance) and returns a contribution/result. It must not mutate `Rules.Item`, `WeaponStats`, or game-owned resistance objects.
- Keep general Forge Level/status separate from elemental and resistance selection/status. Storage schema/status keys are deferred until the design chooses the required selections.

### Smali adapters/hooks
- Resistance candidate seam: current `CharacterInventory.u()V` per-equipment resistance aggregation. Adapter must pass the actual `CharacterInventory` owner, canonical equipment slot and validated itemId to the read-only ItemManager/Java Core path; two-handed off-hand exclusion remains exactly as vanilla.
- Elemental primary damage candidate seam: primary typed `DamageData` construction/calculation, after the weapon DamageType is known. Do not blindly add a new elemental value to the generic min/max path, because existing Forge +N already raises that primary typed amount and could double-count.
- Secondary damage candidate seam: current separate secondary component creation from `WeaponStats.secondary_Damage` and `secondary_damageType`. This is a distinct path and must be analyzed if the feature is intended to upgrade secondary typed damage.
- UI adapter: current Forge Parameter Core is Smali; if elemental/resistance upgrades are approved, port presentation/rules to Java Core and leave Smali as a thin facade. Tooltip display should use validated read-only per-instance status and never create InstanceId.

### Suggested Java module boundaries (names provisional)
- `ForgeElementalUpgradeCore`: pure rules/calculation/eligibility.
- `ForgeElementalUpgradeData`: read/write API for per-instance selected state, implemented via an ItemStatusManager adapter.
- `ForgeElementalGameAdapter`: Smali-only conversion between game enums/owners/slots and Java Core inputs/outputs.
- `ForgeElementalPreviewCore`: data-only preview formatting/values, integrated with the Java Forge parameter module after design.

### Required design decisions before implementation
1. Is the new feature a selectable typed damage bonus, a secondary-damage upgrade, an element conversion/addition, or some combination?
2. Is resistance upgradeable per item, and if so, is the type selectable or fixed by the item?
3. Does the existing general Forge +N remain independent, and how is double-counting prevented?
4. What are eligibility, progression, costs, and UI selection rules?

Once those decisions are made, implementation should begin with Java Core unit tests, then the narrow Smali adapter/hook, static checks, build, and user runtime tests.


## Rules archive audit — 2026-11-27

### Archive identity
- User upload: `rules.zip` (31 ZIP entries; includes rules/items.txt and rules/weapons.txt plus localized skill files).
- SHA-256: `c6993218612736d8b76da1e93648c8e07bc383496fd968b97c0c4c8c34eb793a`.
- Python ZIP read/integrity inspection performed.
- Tables analyzed: `rules/items.txt` (1,809 rows), `rules/weapons.txt` (1,217 rows). Item→WeaponStats references: 1,179 matched; no non-empty weaponstats reference was missing.
- This is the user-supplied data archive; archive-to-game-build compatibility is not independently versioned here.

### Weapon primary typed damage
Primary `damage_type` codes mapped using the current DamageType enum: `f=Fire`, `c=Cold`, `s=Shock`, `d=Death`, `t=Toxic`, `p=Spirit`. Blank primary type is treated as Normal/default by the weapon data path.

| Primary type | WeaponStats rows |
|---|---:|
| Fire | 37 |
| Shock | 26 |
| Cold | 23 |
| Death | 18 |
| Toxic | 5 |
| Spirit | 5 |
| **All typed elemental primary** | **114** |
| Blank/default primary type | 1,103 |
| **Total** | **1,217** |

Examples verified from table: Fire — Wand of Scorching A1, Imperial Battlemage Wand A1, Rod of Incineration A2, Staff of Scorching; Cold — Crystallized Wand, First Winter A4, Staff of the Seas; Shock — Tesla Emitter A2, Tesla Rod A2, Relampago; Death — Staff of Dead Kings A5, Tolassian Staff, Ghost Touch; Toxic — Mamba, Coral Snake, Poison Spit, Acid Blast; Spirit — Spirit weapon series, Paladin Longsword, Vindicator. Examples are data labels, not a completeness list.

### Weapon secondary typed damage
Rows with non-empty `secondary damage`: **700** of 1,217 WeaponStats rows. Secondary type counts:

| Secondary type | Rows |
|---|---:|
| Shock | 161 |
| Cold | 137 |
| Fire | 130 |
| Death | 107 |
| Toxic | 105 |
| Spirit | 59 |
| Type missing | 1 |
| **Total** | **700** |

One anomalous row found: `axe_sword` / `Axe and Sword` has secondary damage 6 but blank secondary type. Do not infer its type; this should be checked against the current parser/game behavior if this weapon is relevant to a feature.

Examples: Scimitar of Flames (secondary Fire 2), Dancing Flame (Fire 7), Icy Wand (Cold 2), Frog Wand (Cold 3), Wand of Storms (Shock 4), Tolassian Wand (Death 3), Acidspitter A1 (Toxic 5), Golden Branch (Spirit 4). Secondary typed damage is common in the data and is a separate component from primary damage.

### Item typed damageBonus
15 item rows have non-empty `damage_bonus`:
- 7 with blank type (Normal/default): Dirk, Main Gauche, Hatchet, Toecutter, Bluesteel Dirk, Dirk of the Gambler, Dirk of Betrayal.
- 8 typed elemental: Shock (Lightning Dirk, Ghostfinger), Fire (Flaming Hatchet, Flaming Dirk, Tarand's Hatchet, Trollboy), Death (Cursed Fang, Main Gauche of Shadows).
- No Cold/Toxic/Spirit typed item damageBonus entries in this table.

This is the distinct Item-level typed bonus used by off-hand/item damage paths, not WeaponStats primary or secondary typed damage.

### Resistance-bearing item data
219 item rows have a non-empty resistance vector. Non-zero row counts by element (vectors may contain more than one element, so counts overlap):

| Resistance | Rows with nonzero value |
|---|---:|
| Fire | 75 |
| Spirit | 74 |
| Shock | 61 |
| Cold | 57 |
| Toxic | 39 |
| Death | 38 |

These counts are per item row, not unique item instances or equip-eligible items. Item eligibility must be checked against item type, attributes and actual equipment logic before designing resistance Forge upgrades.

### Research consequences
1. Typed primary damage exists in 114 WeaponStats rows; the existing Forge main-hand +N affects these primary typed amounts because damage type is retained through packet creation.
2. Secondary typed damage is present in 700 rows and is a separate component. It may be a larger potential design surface than primary typed damage, but its application path must be verified and balancing must account for the high prevalence.
3. Item-level typed `damageBonus` is only present on 15 rows and is predominantly off-hand equipment. Do not conflate it with primary/secondary WeaponStats damage.
4. Resistance values are widespread across 219 item rows. Upgrade eligibility cannot be inferred from “has resistance”; many rows may be non-equipment, quest, or special items.
5. These data counts are descriptive. They do not approve any new upgrade formula, level unlock, cost, selection rule, or Forge Level coupling.

### Verification boundary
- Rules table parsing/counts: Python performed; archive SHA recorded.
- Data interpretation: mapped type codes to current enum labels; blank type treated as default/Normal according to current data path.
- Runtime weapon damage and resistance behavior: not tested by this data audit.
- Build/runtime: not performed.


## Balance filter rule — legacy dialog Forge items excluded (2026-11-27)

User clarified that many rows in `rules/items.txt` whose names contain Forge-style `+1`, `+2`, `+3` (and similar upgrade suffixes) are legacy equipment created/used by the old dialog-based Forge system. Those legacy items will no longer be used and **must be excluded from all future balance samples and comparisons** for the new Forge system.

- Exclude legacy dialog-Forge upgraded weapons, armor, and equipment from baseline balance calculations, progression comparisons, and upgrade-stat distributions.
- Do not delete or rewrite those rows in the game data as part of this analytical rule.
- Keep ordinary base items, original uniques, and naturally occurring item bonuses/resistances in the sample.
- Treat this as an analytics/balancing filter only; no implementation or item-removal decision is implied.
- During future rules audits, identify/filter legacy rows explicitly before calculating distributions. Do not assume every item name containing a plus sign is legacy without checking the naming/data context.


## Sequencing update — Java migration first (2026-11-27)

This research checkpoint is frozen as a reference. The active work sequence is now **ItemManager Java migration → Forge Java migration → elemental damage/resistance implementation**. No further standalone secondary-damage audit is required before Java migration. Revisit the exact primary/secondary typed-damage and resistance seams during feature implementation once the Java module APIs are established. The latest current-source findings remain valid for their recorded archive SHA, but no formula, eligibility, progression, cost or UI contract has been approved. See [ItemManager Java Migration Audit](ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md) and the revised [Forge roadmap](FORGE_ROADMAP_2026-11-26.md).