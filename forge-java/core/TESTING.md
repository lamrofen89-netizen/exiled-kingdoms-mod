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
