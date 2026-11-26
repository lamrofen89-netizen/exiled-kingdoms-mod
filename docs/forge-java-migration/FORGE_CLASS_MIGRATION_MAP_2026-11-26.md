# Forge class migration map — 2026-11-26

Source: attached current Smali archive, SHA-256 `c71baa0ec557d1a9ce60913a56d8e7bca4aa07b0d220e8fd230d3c34ae477dc2`. Signatures below were extracted from this archive, not inferred from the deobfuscation reference.

## Verified classes and responsibilities

| Current Smali class | Verified methods | Migration classification |
|---|---|---|
| `ForgeUpgradeData` | `getLevel(Object,int,int)`, `setLevel(Object,int,int,int)`, `clearLevel(Object,int,int)`, `getArmorLevel(Object,int,int,int)` | Core state rules plus ItemManager adapter. Existing Java `ForgeUpgradeState` is API scaffold; parity details remain to port/validate. |
| `ForgeParameterBridge` | `describe(int,int,boolean)` | Game-data adapter currently reads Rules.Item fields; pure formatting logic ported to `ForgeParameterCore`. |
| `ForgeCombatBridge` | `getMainhandDamageBonus(CharacterSheet)` | Game adapter: reads main-hand slot 100 and per-instance upgrade level; diagnostic logging included. |
| `ForgeStatRefreshBridge` | `refreshHeroEquipment(Object,int,int)` | Game adapter: validates live hero inventory identity, then refreshes sheet. Keep in Smali/adapter layer. |
| `ForgeSelectionBridge` | selection lifecycle, capture, selected ID/level, upgrade, summary | UI/game context adapter and state. Keep UI selection mechanics outside pure core until separately audited. |
| `ForgeTooltipBridge` | `getLevel(Character,Lootable,int,int,int)` | Read-only context resolver; presentation/game adapter. |
| `ForgeItemPresentation` | owner-validated level reads, name suffix, add-level | Presentation adapter; read-only. Pure formatting can be ported only with exact parity tests. |
| `ForgeBadgeResolver` | item/lootable/hero level resolution and character equipment badge | Context resolver/UI adapter. Existing badge milestone is closed; do not regress. |
| `ForgeBadgeRenderer` | `format`, `attachTableBadge`, `drawGridBadge` | libGDX UI renderer. Remains adapter/presentation. |
| `ForgeCompanionBadge` | bag/equipment/quickbar badge attachment | Companion UI adapter; retain until Java/UI parity separately proven. |
| `ForgeDebugLog`, `ForgeTooltipDiagnostic` | logging/diagnostic methods | Diagnostics; not part of gameplay core. |
| `ForgeAssets`, `ForgeMusic`, `ForgeInteraction` | assets, music, interaction | Game/UI adapter and resource handling. No migration priority in first behavior-preserving pass. |

## Porting order

1. Pure parameter-description logic: **ported** to `ForgeParameterCore`, with tests.
2. Upgrade status validation/read/write rules: port exact `ForgeUpgradeData` semantics while keeping ItemManager as storage.
3. Pure combat/stat formulas: extract only after all source call sites and stat integration are audited.
4. UI selection and tooltip context resolution: remain adapters; avoid migrating UI state prematurely.
5. Badge/rendering/assets/music/interaction: last, only if migration requires it.

## First Java logic port: ForgeParameterCore

The current Smali `ForgeParameterBridge.describe` behavior is reproduced with explicit inputs:
- Armor parameter: `armorBonus > 0`, displays base plus upgrade level and the `(+1)` preview only when `preview=false`.
- Weapon stats: valid when `minDamage >= 0` and `maxDamage > 0`; displays min/max plus level, and has precedence over damageBonus.
- Fallback damage bonus: used when weapon stats are absent/invalid and `damageBonus > 0`.
- Empty description: exact Russian fallback.
- LibGDX color tag `[BLACK]` and closing `[]` are preserved.

This is a pure Java extraction only. The Smali `ForgeParameterBridge` is not yet changed to call it; no UI/runtime parity claim is made.

## Validation

- Java 8 source/target compilation: PASS (JDK 21; only source/target compatibility warnings).
- `ForgeParameterCoreTest`: PASS across armor, preview, weapon range, combined armor/weapon, damage bonus, empty case and invalid weapon-stat fallback.
- Existing scaffold tests also pass: `ForgeUpgradeStateTest`, `ModuleRegistryTest`, `ModuleRegistryLifecycleTest`.
- DEX packaging, Smali bridge call, Apktool build, APK install and game runtime: not performed.
