# Forge Java Core: Local Test Runner

## Purpose

This folder contains the dependency-free Java migration core and smoke tests. The test runner compiles the core and test sources with the local JDK, then runs the three test entry points.

## Run in Termux

From the repository root:

```bash
cd ~/exiled-kingdoms-mod/forge-java/core
chmod +x run-tests.sh
./run-tests.sh
```

Expected final line:

```
=== ALL TESTS PASSED ===
```

## What is tested

- `ForgeParameterCoreTest`: parameter description output, preview formatting, weapon/armor combinations, and invalid-input fallback.
- `ForgeUpgradeStateTest`: valid and invalid item identity slots, upgrade-level limits, read/write behavior, status key and expiration, invalid stored values, and suffix formatting.
- `ModuleRegistryTest`: registration, duplicate registration, initialization state, and isolation when a module initialization fails.

## Build artifacts

The local `build/` directory and generated source lists are ignored by Git.

## Verification boundary

Passing these tests verifies only the dependency-free Java core. It does **not** verify DEX packaging, Smali integration, APK assembly, or in-game behavior.
## GitHub Actions CI

The workflow `.github/workflows/forge-java-core.yml` automatically runs the same compile-and-test script on pushes and pull requests targeting `forge-java-migration`, when core files or the workflow change. It can also be started manually from the Actions tab with `workflow_dispatch`.

The CI run uses Ubuntu and Temurin Java 21. A green workflow confirms the core compilation and three smoke tests passed in CI; it still does not verify DEX conversion, APK integration, or in-game behavior.

## One-command local build (Termux)

After D8 is available in PATH, run:

```bash
cd ~/exiled-kingdoms-mod/forge-java/core
bash build-forge.sh
```

This runs the Java compile and smoke tests, then converts the compiled core classes to DEX using `run-d8.sh`. The resulting DEX output is in `build/dex/`. This is a build artifact only; it is not an APK patch and is not game-integrated.
