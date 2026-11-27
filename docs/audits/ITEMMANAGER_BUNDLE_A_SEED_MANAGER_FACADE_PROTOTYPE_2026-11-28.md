# ItemManager Bundle A — Seed Manager facade prototype (2026-11-28)

## Baseline
- Archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Verified callsites
Direct Seed callsites in the baseline:
- `seed(Object,String,String)`: NPCBagLootable (1), ContainerOwnerBindingBridge (2)
- `clearSeeded()`: GameData (1), ItemManagerPersistence.restore() (1)

## Scratch prototype
Archive: `ItemManager_BundleA_seed_manager_facade_scratch.zip`
Changed-only ZIP with 7 entries:
1. ItemStatusManager.smali
2. ContainerIdentitySeed.smali
3. ContainerSeedRegistry.smali
4. NPCBagLootable.smali
5. GameData.smali
6. ItemManagerPersistence.smali
7. ContainerOwnerBindingBridge.smali

## Transformation
- Added synchronized Manager facade `seedContainerIdentity(Object,String,String)`, routed to Seed's non-synchronized `seedCore`.
- Added synchronized Manager facade `clearSeededContainerIdentity()`, routed to Seed's non-synchronized `clearSeededCore`.
- Existing Seed public methods retained as compatibility delegates to the Manager facades.
- Seed original implementations renamed to Core methods and no longer use the Seed class monitor.
- Direct external callsites switched to the canonical Manager facades.
- ContainerSeedRegistry documentation updated: its methods are now expected to be called under the canonical Manager monitor.
- The existing seeding algorithm, owner verification, cache behavior, 20-slot scan, stackable filtering, InstanceId creation, and diagnostic marker were preserved in the prototype.

## Static checks
- ZIP CRC test passed.
- 7 changed-only entries.
- Duplicate method headers: none.
- Duplicate labels checked per method: none.
- Branch targets checked per method: no missing labels.
- Explicit v-register bounds check: no warnings.
- This does not substitute for Apktool smali assembly or runtime testing.

## Risks / status
- Scratch only; not integrated into the full Bundle A patch.
- Manager facade method signatures are source-verified against current files and newly introduced.
- Need audit all Seed/Registry entry paths and lifecycle reset interaction before integration.
- New Game reset should eventually be an explicit lifecycle operation coordinating Manager, Registry, and Seed state; do not assume this prototype makes reset atomic.
