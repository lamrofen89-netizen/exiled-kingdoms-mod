# Forge Expansion Roadmap — 2026-11-26

## Status and principle

The stable Forge Core and Forge Badge System v1.2 are closed and user-confirmed. Future work must expand the system without destabilizing the accepted core. Every expansion is a separately audited task/patch.

**Do not start roadmap features speculatively.** Each feature must be designed, source-audited against the current uploaded Smali, implemented with minimal hooks/helper classes, and tested separately.

## Revised work sequence — 2026-11-27

The earlier elemental-first sequence is paused. The user clarified the broader objective: migrate the existing ItemManager and Forge infrastructure to Java first, then implement the elemental/resistance feature on the Java architecture. Secondary-damage research is not a standalone prerequisite to Java migration; revisit the specific game damage seam when the elemental feature reaches integration.

1. **ItemManager Java migration** — start with a pure Java state/data core and compatibility façade. Current-source architecture audit: [ItemManager Java Migration Audit](ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md). No implementation started yet.
2. **Forge Java migration** — continue from the accepted ForgeUpgradeData Java port and integration candidate; migrate remaining Forge rules/state/preview/presentation logic incrementally. Keep stable Forge Core and UI behavior intact.
3. **Elemental damage/resistance feature** — resume from the 2026-11-27 research checkpoint after the Java APIs are established. Do targeted secondary-damage/resistance seam research as part of implementation, not as a separate speculative detour.
4. Then continue material costs, Forge Skill (three grades), moving existing Forge Reputation UI, upgrade-path grid, and long-term per-item selectable upgrade parameters.

### 1. Elemental damage and resistances integration — PAUSED until Java migration sequence
Connect Forge item upgrades with the game's existing elemental damage and resistance mechanics.

Scope for the next task:
- Audit current Smali paths for elemental weapon damage, elemental damage display, and resistance application.
- Identify how the game's existing elemental upgrade/status values are stored and read.
- Trace how Forge per-instance upgrade data is currently stored and applied.
- Determine a safe integration design that keeps Forge Level/upgrade state and elemental upgrade state conceptually distinct unless the source/design explicitly requires coupling.
- Explore adding elemental damage and/or resistance bonuses through Forge upgrades, preserving the game's existing rules and calculation paths.
- Audit relevant UI/tooltips so applied values are visible and consistent.
- Verify actual class/method/field signatures in the current Smali archive. Decompiled/deobfuscation GitHub references are research aids only.
- Prefer helper classes and precise hooks over broad changes to original classes.
- Use Python for Smali inspection/editing.
- Prepare a minimal patch ZIP with only changed/new files, and document exact base SHA-256.
- Separate static validation, APK build, and runtime confirmation; do not claim unperformed tests.

**Not yet specified/approved:** balance, exact elemental bonus formula, which Forge level unlocks which element, whether elemental damage and resistance are both upgradeable, upgrade costs, UI design, and any coupling to Forge skill/reputation. These decisions must be discussed after source audit, not invented.

### 2. Upgrade material costs
Plan a material-cost system for Forge upgrades. Exact materials, quantities, progression, and whether costs vary by item/upgrade level remain undecided.

### 3. Separate Forge Skill (three grades)
Add a distinct Forge Skill with three grades. The progression rules, grade thresholds, UI, and effects remain to be designed. Do not assume the tentative talent-per-upgrade idea is approved.

### 4. Move existing Forge Reputation UI
Forge reputation already exists in the game/mod. This is **not** a new reputation system.
Planned UI move: relocate the existing Forge Reputation presentation/access from the Reputation window into the School/Mastery window, alongside talents. Preserve underlying reputation mechanics unless the design explicitly changes them.

### 5. Upgrade-path grid
Design a grid/tree of Forge improvement paths, with unlock requirements and dependencies. Structure, requirements, and balance are not yet specified.

### 6. Per-item selectable upgrade parameters (long-term/final feature)
At each item upgrade stage (+1, +2, +3, etc.), offer unique selectable parameters. Each item should be independently configurable; different items can have different choices at the same Forge level.

Preferred architecture:
- Data-driven item configuration/upgrade definitions.
- Store selections by item InstanceId.
- Avoid requiring new Smali hooks for each individual item configuration where possible.
- Keep item-specific choices independent and persistent across transfers/save-load.

## Tentative idea, not a specification

A possible progression idea was raised: **+1 Forge talent for each item upgrade**. This is only a tentative thought for a future design discussion; it is not approved and must not be implemented or used for balancing without explicit confirmation.

## Current accepted baseline

- Forge Core: stable/closed.
- Forge Badge System v1.2: user-confirmed working; all tested contexts accepted, red badge overlays.
- Forge Upgrade UI/tooltip and transfer/sale/container tests documented as closed in the relevant audit.
- Do not reopen closed tests unless a regression or new integration requires a targeted check.

## Rules for every roadmap task

1. Start from the latest user-provided Smali archive; record its SHA-256 and verify archive integrity.
2. Treat GitHub deobfuscation/decompiled repositories as reference only; verify compatibility manually.
3. Smali is authoritative for current signatures and behavior.
4. Use Python for Smali analysis and edits.
5. Prefer new helper classes and minimal targeted hooks.
6. Keep original logic intact wherever possible.
7. Patch ZIP contains only new/modified files, not the full project.
8. Document patch base, files, hashes, static checks, build status, and runtime status separately.
9. Update this roadmap and cold-start/status docs after meaningful decisions or completion.


## Research checkpoint — 2026-11-27

Audit-first review has started on branch `forge-java-migration`. Existing `FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md` findings are being used as targeted verification leads; they are not assumed compatible with the latest Smali. The dated checkpoint `FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md` records findings, open questions, and the Java-first implementation direction. **No new elemental/resistance gameplay formula or upgrade contract is approved yet.** The next action is targeted verification against the latest user-provided archive before implementation.


## Current-source research note — 2026-11-27

Targeted Python inspection of the latest source baseline confirmed that current Forge main-hand level is added to inventory-backed min/max weapon damage, and the primary damage packet retains the weapon's DamageType. Therefore existing Forge Damage already increases elemental primary damage for elemental weapons; it is not a separate elemental-upgrade system. Secondary damage is a separate WeaponStats component and is not shown receiving the current Forge main-hand increment. See `FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md` for the verification matrix. No balance/design decision is made.


## Java-first architecture proposal recorded — 2026-11-27

The dated elemental/resistance research audit now contains a no-formula Java-first integration proposal. Candidate resistance seam is the per-equipment resistance aggregation in `CharacterInventory.u()`; candidate typed primary damage seam is after the weapon DamageType is known in primary DamageData construction/calculation; secondary typed damage is a separate component. Existing Forge +N already raises elemental primary weapon damage and must not be double-counted. No formulas or gameplay contract are approved. Actual rules/items data remains missing from this mounted source set.


## Rules data audit completed — 2026-11-27
User-provided `rules.zip` was audited with Python and its SHA-256 recorded in the dated Forge research checkpoint. Current table counts: 114 elemental-primary WeaponStats rows; 700 secondary-damage rows (one has missing type); 15 Item typed damageBonus rows; 219 resistance-bearing item rows. This establishes data coverage only and does not approve upgrade formulas or eligibility. Detailed counts/examples and caveats are in `FORGE_ELEMENTAL_RESISTANCE_JAVA_RESEARCH_2026-11-27.md`.


## Balance data filter — legacy dialog Forge equipment (2026-11-27)

The user clarified that many `items.txt` entries with Forge-style `+1/+2/+3` (or similar) names are legacy dialog-Forge equipment and will not be used by the new system. Exclude those legacy rows from all future balance samples/comparisons. Do not delete or modify game data automatically. Retain base items, original uniques, and natural stats. Identify/filter the legacy set explicitly during future data analysis; a plus sign alone is not sufficient proof of legacy status.
