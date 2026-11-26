# Forge migration inventory — research snapshot

Branch: `forge-java-migration`  
Date: 2026-11-26  
Status: research based on repository audits; exact current Smali source is not available in this session.

## Existing Forge components to preserve

| Existing component | Current documented responsibility | Migration disposition |
|---|---|---|
| `ForgeUpgradeData` | Read/write per-item Forge level through ItemManager status | Move pure level validation/contract to Java; Smali adapter remains for ItemManager access until DEX loader is verified |
| `ForgeItemPresentation` | Read-only level adapters and `+N` title formatting | Pure presentation helpers can migrate; existing UI hooks remain temporarily |
| `ForgeTooltipBridge` | Resolves level for Character/Lootable tooltip contexts | Keep as thin game/UI adapter initially |
| `ForgeBadgeResolver` | Resolves Hero equipment owner/slot/item for badges | Keep as adapter; do not duplicate slot-resolution logic in Java core |
| `ForgeBadgeRenderer` | Shared badge drawing/layout | UI/rendering stays Smali/libGDX unless Java module safely exposes game types |
| `ForgeCompanionBadge` | Companion bag/equipment/quickbar badge integration | Keep UI adapter; migration only after core parity |
| `ForgeParameterBridge` | Existing Forge upgrade parameter preview and stat-related bridge | Port calculation rules only after exact current method bodies are extracted |
| `ForgeStatRefreshBridge` | Refreshes game stat state after Forge changes | Keep game adapter; exact recalculation sequence must be verified against current source |
| `ForgeCombatBridge` | Inventory-backed Forge weapon damage integration | Port pure calculations; preserve caller/context resolution in adapter |
| `ForgeSelectionBridge` | Selected item context integration with Forge UI | Keep adapter |
| `ForgeItemIconBridge` | Icon integration | UI adapter |
| `ForgeDebugLog` | Forge diagnostics | Keep or replace only after call sites and file behavior are source-verified |
| `ForgeTooltipDiagnostic` | Tooltip diagnostics | Keep until migration parity and diagnostic needs are reviewed |

This table is based on the repository's documented cold-start and UI/stat audits. It is not a source-level verification of the current Smali archive.

## Accepted data contract

- Item identity and persistence are owned by ItemManager.
- Forge status key: `FORGE_UPGRADE_LEVEL`.
- Documented valid levels: 0..6.
- Item identity must be InstanceId-based; base itemId is not a unique identity.
- Canonical identity slots: backpack 0..19; equipment 100..111.
- Read-only UI/tooltip/presentation must not create InstanceId or mutate ItemManager.
- No new Forge storage map, serializer, or parallel persistence layer.

## Port order

1. **Status contract / pure helpers** — scaffold is present in `ForgeUpgradeState`; smoke test passes.
2. **Existing Forge level read/write behavior** — source-extract and parity-test exact `ForgeUpgradeData`; implement Java adapter contract only after loader/API verification.
3. **Presentation formatting** — exact suffix behavior and zero/invalid handling from current `ForgeItemPresentation`.
4. **Upgrade parameter calculations** — exact existing Armor/Damage behavior; no new formulas.
5. **Combat damage helper** — exact current Forge mainhand/offhand paths, caller context, and vanilla path parity.
6. **Stat refresh sequencing** — preserve existing post-upgrade refresh behavior and avoid double recalculation.
7. **Integration adapters** — switch verified call sites gradually; keep UI badge/tooltip implementations until each context passes parity.

## Elemental/resistance expansion is not part of the behavior-preserving migration

The next roadmap feature remains a separate post-migration task. Existing research identifies resistance and elemental pathways, but the formulas, unlock distribution and balance are not approved. Migration must not add elemental damage/resistance, HP/Mana, traits, costs, Forge Skill or reputation UI changes.

## Source and runtime gates

Before source port:
- Attach current Smali ZIP and record SHA-256.
- Extract all Forge classes and enumerate call sites.
- Compare source bodies with the audit notes.
- Inspect the Ohio module archives for DEX/module loading and initialization.
- Determine exact Android/Java language/API constraints and DEX packaging.
- Establish a repeatable class-to-DEX build and module registration process.

After each migrated behavior:
- Java unit parity test.
- DEX/build validation.
- Apktool build.
- Device launch.
- Feature-specific runtime test.
- Regression check against accepted Forge Badge v1.2 contexts.

No APK build or runtime test is claimed.
