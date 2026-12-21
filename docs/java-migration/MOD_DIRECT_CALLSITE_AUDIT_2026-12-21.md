# Direct Mod Call-Site Audit — 2026-12-21

## Scope and method

Scanned every Smali class in `EK ENB 3.0_src_new.zip`. Counted direct `invoke-*` instructions whose target owner is under `Lnet/fdgames/mod/`. This is a static instruction-level scan, not a runtime trace; reflection and indirect callbacks may be missed.

## Results

- Mod-to-mod distinct invoked method signatures: **868**.
- Mod-to-mod invoke instructions: **1,734**.
- Non-mod classes directly invoking mod methods: **65**.
- Distinct mod classes directly invoked by non-mod classes: **81**.
- A separate descriptor-reference graph found 522 distinct mod-to-mod class-reference edges and 29 undirected connected components (largest component: 172 classes).

## Most widely called mod entry classes

| Mod class | Non-mod caller classes |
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
| `Adapt` | 4 |
| `CooldownCounterHooks` | 4 |
| `DropIdentityDiagnostic` | 4 |
| `ForgeBadgeRenderer` | 4 |
| `ItemManagerLoadFlowDiagnostic` | 4 |
| `forge.ModHooks` | 4 |

## Highest internal coupling by direct method calls

| Mod class | Distinct mod classes called |
|---|---:|
| `weaponfx.runtime.WeaponFXGenericLayerRenderer` | 23 |
| `ItemStatusManager` | 20 |
| `ItemManagerPersistence` | 15 |
| `weaponfx.runtime.WeaponFXDynamicLight` | 12 |
| `weaponfx.runtime.ShortbowFireRenderer` | 11 |

## Interpretation

- These 65 non-mod caller classes are the first concrete inventory of existing game-to-mod integration points.
- The 81 called mod classes are not automatically 81 required Java bridges. Several may be internal classes reached through a small number of public entry methods.
- High coupling is evidence for audit priority, not an instruction to port those classes first.
- The next pass must map exact caller method -> invoked mod method -> target descriptor, then group calls into lifecycle, UI, persistence, combat, and rendering boundaries.
- Keep business logic in Java. Existing Smali call sites may remain only as minimal documented bridges/hooks under the Java-only policy.
