# Legacy Mod Dependency Graph — 2026-12-21

## Static graph results

- Legacy mod classes: **228**.
- Mod-to-mod descriptor-reference edges: **522**.
- Undirected connected components: **29**; largest component: **172 classes**.
- Direct mod-to-mod invoked method signatures: **868**.
- Direct invoke instructions: **1,734**.
- Original/non-mod classes directly invoking mod methods: **65**.
- Distinct mod classes directly invoked by original/non-mod classes: **81**.

Descriptor-reference edges include field/method/type references and are not equivalent to executable calls. Direct invoke counts come from `invoke-*` instructions. Neither scan is a runtime trace; reflection and indirect callbacks may be missed.

## Highest internal direct-call coupling

| Mod class | Distinct mod classes called |
|---|---:|
| `weaponfx.runtime.WeaponFXGenericLayerRenderer` | 23 |
| `ItemStatusManager` | 20 |
| `ItemManagerPersistence` | 15 |
| `weaponfx.runtime.WeaponFXDynamicLight` | 12 |
| `weaponfx.runtime.ShortbowFireRenderer` | 11 |

## Main direct game-to-mod entry points

| Mod class | Original caller classes |
|---|---:|
| `ItemStatusManager` | 10 |
| `SchoolHooks` | 9 |
| `CompanionQuickbarHooks` | 7 |
| `ForgeSelectionBridge` | 7 |
| `PassiveSchoolXP` | 7 |
| `ItemManagerTraceDiagnostic` | 6 |
| `ItemOwnerRegistry` | 6 |
| `ForgeBadgeResolver` | 5 |
| `ItemStatusDebugLog` | 5 |
| `forge.ModHooks` | 4 |

## Migration interpretation

The 65 original caller classes are the first concrete inventory of existing integration points. They do not imply that 65 Smali files must remain: several calls may be consolidated behind a small Java-facing bridge surface after method-level mapping.

Do not choose migration order from graph centrality alone. The next step is to map caller method → invoked mod method → target descriptor and classify lifecycle, UI, persistence, combat, and rendering boundaries. All business logic remains Java; Smali remains limited to minimal documented bridges/hooks.
