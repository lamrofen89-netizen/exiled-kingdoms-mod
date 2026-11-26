# Forge Java migration — branch `forge-java-migration`

Status: Ohio architecture audited from the actual uploaded archives. Java module runtime/facade/lifecycle scaffold implemented and Java 8 compilation plus lifecycle smoke test PASS. Current Smali baseline is attached and inspected. Exact save/load call sites are verified; game-side integration remains gated on DEX packaging/build validation.

## Goals

- Move existing, approved Forge behavior into a Java core without changing gameplay, formulas, storage, UI or balance.
- Preserve the current ItemManager as the only per-item identity/status/persistence authority.
- Keep Smali hooks thin: read validated physical item context, call Java core, apply results to existing game paths.
- Build/validate Java independently on PC; package compiled DEX only after the loader and build pipeline are verified.

## Repository research completed

Reviewed:
- `docs/audits/FORGE_ROADMAP_2026-11-26.md`
- `docs/audits/FORGE_BADGE_AUDIT_2026-11-26.md`
- `docs/audits/FORGE_UPGRADE_UI_DISPLAY_2026-11-25.md`
- `Кузница/UPGRADE_ITEMMANAGER_DESIGN.md`
- `Кузница/README_FORGE_COLD_START_2026-11-24.md`
- `Кузница/FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md`
- `docs/ITEM_MANAGER.md`

Existing Forge classes and accepted responsibilities must be preserved. Do not introduce parallel Forge storage or duplicate ItemManager persistence.

## Migration phases

### M0 — baseline and loader/build research
- Record current archive SHA-256 and exact class signatures from the user-provided Smali.
- Inspect Ohio mod/module integration archive for how extra classes/DEX are included, initialized and loaded.
- Establish a reproducible Java → class → DEX build pipeline matching the target Android runtime.
- Confirm startup/init order and error reporting. No speculative loader hooks.

### M1 — behavior inventory and API contract
- Extract all current Forge classes and direct callers from the exact archive.
- Classify behavior as core logic, game adapter, UI/presentation, diagnostics.
- Preserve current data contract: ItemManager status key `FORGE_UPGRADE_LEVEL`, range 0..6, per-instance state.
- Write migration mapping and parity checklist.

### M2 — Java core migration
- Port only source-verified existing behavior.
- Keep data access behind a small adapter interface; ItemManager remains storage.
- No new balance/formulas/features during migration.
- Unit tests compare old and new behavior for known inputs where source allows.

### M3 — thin Smali adapter integration
- Hook verified current call sites only.
- Keep original UI and game mechanics paths intact.
- Reuse current Forge presentation/badge/tooltip classes until parity is demonstrated.
- Patch ZIP contains only changed/new files.

### M4 — parity validation
Static checks, build, device runtime are separate status gates:
1. Java compilation/tests.
2. DEX generation and loader verification.
3. Apktool build.
4. Installation/launch smoke test.
5. Forge behavior tests: upgrade/read, badge, tooltip, equipped stats, transfer, save/load, Hero/Companion.
6. Regression check for closed badge milestone.

## Current implementation

Branch: `forge-java-migration` (created from `main`).

Files added:
- `forge-java/settings.gradle`
- `forge-java/build.gradle`
- `forge-java/core/build.gradle`
- `forge-java/core/src/main/java/net/fdgames/mod/forge/ForgeUpgradeState.java`
- `forge-java/core/src/main/java/net/fdgames/mod/forge/ModModule.java`
- `forge-java/core/src/main/java/net/fdgames/mod/forge/ModContext.java`
- `forge-java/core/src/main/java/net/fdgames/mod/forge/ModuleRegistry.java`
- `forge-java/core/src/main/java/net/fdgames/mod/forge/ModRuntime.java`
- `forge-java/core/src/main/java/net/fdgames/mod/forge/ModHooks.java`
- tests for `ForgeUpgradeState`, registry initialization and lifecycle dispatch

The first Java API contract is intentionally storage-agnostic and has no Android/game imports. It is a scaffold, not yet wired into Smali. It defines the existing status key/range, validates ItemManager identity-slot ranges, and exposes read/write adapters without creating a parallel store. Formula/behavior ports wait for the exact current archive.

### Local validation

- Java 8 source/target compilation: PASS (compiled with JDK 21; only source/target deprecation warnings).
- Dependency-free smoke tests: PASS (`ForgeUpgradeStateTest`, `ModuleRegistryTest`, `ModuleRegistryLifecycleTest`).
- Gradle scaffold added but Gradle execution is not yet verified.
- DEX generation, Smali integration, Apktool build, APK installation and runtime: NOT PERFORMED.

## Current verified Smali baseline

- SHA-256: `c71baa0ec557d1a9ce60913a56d8e7bca4aa07b0d220e8fd230d3c34ae477dc2`
- ZIP entries: 4,976; Smali files: 4,758; CRC: PASS
- `net/fdgames/mod/` classes: 109
- The current archive and Ohio reference archives were available and inspected in this conversation.
- Save hook verified: `Serializer.smali` invokes `ItemManagerSaveBridge.beforeSave(SaveGameData)` at the save preparation call site.
- Load hook verified: `Serializer.smali` invokes `ItemManagerSaveBridge.afterLoad(SaveGameData)` after normal game/level load and level initialization.
- New-game reset calls for ItemStatusManager and ItemOwnerRegistry are already present in `GameData.smali`; exact method and call-site details are recorded in `LIFECYCLE_HOOK_AUDIT_2026-11-26.md`.
- No DEX packaging, Apktool build, installation or runtime test is claimed.

## Research note

External mod-loader research found the Windows EK Mod Patcher / Mod Loader described on Nexus as selecting multiple mods and launching a patched game JAR, but this is not evidence for the Android Ohio module/DEX mechanism. That mechanism must be inspected from the supplied archives.

## Next
1. Finish lifecycle call-site mapping from the exact Smali archive (startup/new game/save/load/level/render).
2. Verify Android DEX packaging and class visibility for an additional Java namespace; do not assume `classes2.dex`/`classes3.dex` insertion is sufficient.
3. Create the first thin bridge only after the packaging/build path is reproducible.
4. Port Forge behavior incrementally, with parity tests and no feature/balance changes.


## Ohio reference adaptation — completed first research pass

See `OHIO_ARCHITECTURE_AUDIT.md`. The inspected Ohio archives do **not** contain a dynamic module loader. They use separately packaged DEX namespaces, a central static `Hooks` facade, focused feature classes, lifecycle call sites and try/catch fallback isolation. We are adapting these patterns, not inventing a runtime DEX loader.

Current Smali ZIP is now attached and inspected:
- SHA-256: `c71baa0ec557d1a9ce60913a56d8e7bca4aa07b0d220e8fd230d3c34ae477dc2`
- ZIP entries: 4,976
- Smali: 4,758
- CRC: PASS
- `net/fdgames/mod/` classes: 109

### Modular registry scaffold added
- `ModModule`: focused module lifecycle contract.
- `ModContext`: platform-neutral log/error context.
- `ModuleRegistry`: explicit registration order, duplicate rejection, module state, failure isolation.
- Initialization failure is logged/marked FAILED and does not stop later modules.
- No dynamic discovery/class-loader behavior.
- No game, Android or libGDX imports in these core classes.

### Local validation
- Java 8 source/target compile: PASS (JDK 21, compiler emits obsolete source/target warnings only).
- `ModuleRegistryTest`: PASS (failed module does not block healthy module).
- `ForgeUpgradeStateTest`: PASS.
- DEX packaging and Apktool build: not performed.


See also: [`LIFECYCLE_HOOK_AUDIT_2026-11-26.md`](LIFECYCLE_HOOK_AUDIT_2026-11-26.md) for verified new-game/save/load call sites and candidates requiring more audit.

See also: [`FORGE_CLASS_MIGRATION_MAP_2026-11-26.md`](FORGE_CLASS_MIGRATION_MAP_2026-11-26.md) for current Forge class inventory and port order.\n\n## Runtime/facade scaffold — second pass

Added a process-wide `ModRuntime` and a thin `ModHooks` facade. `ModModule` now exposes optional lifecycle callbacks: new game, before save, after load, level loaded, and frame. `ModuleRegistry` dispatches callbacks in registration order and isolates each module callback failure; a failed initialization remains `FAILED` and is excluded from later callbacks. Registration is closed after runtime initialization, and runtime initialization is idempotent.

This remains pure Java scaffolding. No Smali call sites were added and no compiled DEX was inserted. Lifecycle dispatch test: PASS.


## First behavior port

`ForgeParameterCore` is now added as the first pure Java behavior extraction from the current `ForgeParameterBridge.describe` Smali. The game-data bridge is unchanged; Java receives explicit parameter values and reproduces the existing armor/weapon/damage description strings and preview behavior. Parity smoke tests cover armor, preview, weapon range, combined armor/weapon, damage bonus, empty and invalid-stat fallback. Test: PASS. This is not yet connected to game UI and is not a runtime parity claim.


## First Smali injection patch prepared

A small behavior-preserving injection patch is prepared in the conversation artifact `ForgeJava_Migration_First_Smali_Patch.zip`. It adds `ForgeParameterCore.smali` and replaces `ForgeParameterBridge.smali` with a delegate preserving the existing public method signature and callers. The current method body is moved verbatim into the transitional core class. This is a structural extraction, not yet the platform-neutral Java core call: it deliberately retains `Rules.Item` access until the DEX/Java packaging path is available. ZIP CRC and basic Smali structure/branch-label checks pass. Apktool assembly/build and runtime test have not been performed.
