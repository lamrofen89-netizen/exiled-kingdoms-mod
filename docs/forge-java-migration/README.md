# Forge Java migration — branch `forge-java-migration`

Status: Ohio architecture audited from the actual uploaded archives. Java module registry scaffold implemented and Java 8 compilation plus both smoke tests PASS. Current Smali baseline is attached and inspected; integration remains gated on mapping exact hook points and DEX packaging/build validation.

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
- `forge-java/core/src/test/java/net/fdgames/mod/forge/ForgeUpgradeStateTest.java`

The first Java API contract is intentionally storage-agnostic and has no Android/game imports. It is a scaffold, not yet wired into Smali. It defines the existing status key/range, validates ItemManager identity-slot ranges, and exposes read/write adapters without creating a parallel store. Formula/behavior ports wait for the exact current archive.

### Local validation

- Java 8 source/target compilation: PASS (compiled with JDK 21; only source/target deprecation warnings).
- Dependency-free smoke test: PASS (`ForgeUpgradeStateTest`).
- Gradle scaffold added but Gradle execution is not yet verified.
- DEX generation, Smali integration, Apktool build, APK installation and runtime: NOT PERFORMED.

## Blockers

- The latest Ohio module-loading archives mentioned in the previous conversation are not available in this conversation's file runtime. Re-upload them so their loader pattern can be inspected instead of guessed.
- The current Smali archive is also not attached here. The most recent Forge cold-start baseline documented on GitHub is SHA `1195a4018312efb90a7ffc88fff019944768f33914fba2dda7f57fc91eb81758`, but this historical SHA must not be treated as the current working archive without the actual ZIP.
- No APK build or runtime test is claimed.

## Research note

External mod-loader research found the Windows EK Mod Patcher / Mod Loader described on Nexus as selecting multiple mods and launching a patched game JAR, but this is not evidence for the Android Ohio module/DEX mechanism. That mechanism must be inspected from the supplied archives.

## Next
Attach current Smali ZIP and Ohio module archives. Then complete M0, replace this scaffold only after exact loader/API signatures are verified, and port the existing Forge core behavior in M2.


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
