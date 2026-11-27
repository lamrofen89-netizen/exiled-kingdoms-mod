# ItemManager Bundle A — Persistence and Seed callsite consolidation (2026-11-28)

## Exact baseline
Archive: `EK ENB 3.0_src(5).zip`
SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Persistence API callsites
Full scan across both Smali roots:
- `ItemManagerPersistence.capture()`: 1 direct call, `ItemManagerSaveBridge.beforeSave()`
- `ItemManagerPersistence.restore(Data)`: 1 direct call, `ItemManagerSaveBridge.afterLoad()`

This provides a narrow route for eventual API consolidation. It does not prove the bridge itself is the only runtime path via reflection; no reflection path was identified in this scan.

## ContainerIdentitySeed callsites
- `seed(Object,String,String)`: 3 direct callsites:
  - `NPCBagLootable`
  - `ContainerOwnerBindingBridge` (2)
- `clearSeeded()`: 2 direct callsites:
  - `GameData`
  - `ItemManagerPersistence.restore()`

## Lock concern
Current Seed synchronized `seed()` owns the Seed monitor while it calls Registry/Manager. Registry/Manager paths are being consolidated around the Manager monitor. This creates a reverse-order risk if a Manager-held path calls Seed.

## Safe direction proposed
- Canonical gate: `ItemStatusManager.class` monitor.
- Seed mutation and resolution operations should route through the canonical gate.
- Seed should not retain a separate lock around cross-domain calls.
- `clearSeeded()` must participate in the same canonical gate once lifecycle reset and restore are consolidated.
- Diagnostic dumping must consume detached data and perform output/physical sampling after canonical state capture.

## No patch claim
This is source-backed callsite and lock-route analysis. No Bundle A integration/build/runtime test is claimed.
