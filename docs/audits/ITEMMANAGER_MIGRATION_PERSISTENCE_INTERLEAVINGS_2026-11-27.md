# ItemManager Migration and Persistence Interleavings — 2026-11-27

## Exact source

Archive: `EK ENB 3.0_src(5).zip`
SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Migration semantics confirmed

`ItemOwnerMigration.migrate(legacy, canonical)` is source-derived:

1. Null/same-object inputs return.
2. If legacy owner has no map, return.
3. If canonical has no map, the exact legacy map reference is installed under canonical and legacy key is removed.
4. If canonical map exists, migration copies only slot keys absent from canonical.
5. Slot collisions are resolved **canonical-wins**, using slot key only. The code does not compare itemId or InstanceId before discarding the legacy conflicting record; both records are diagnostic-logged.
6. Non-conflicting ItemRecord objects are moved by reference, preserving their InstanceId and status-map object.

### Consequence / review risk

Canonical-wins may be correct when canonical state is trusted, but a stale canonical record can win against a physically valid legacy record. Existing source does not validate physical slot contents or merge statuses during migration conflict resolution. This is a risk to review, not an established bug. Do not change the rule until the caller/lifecycle contract and physical evidence are audited.

## Persistence restore semantics confirmed

`ItemManagerPersistence.restore(Data)` holds the Persistence class monitor (P), not `ItemStatusManager.class` (M), while it:

- clears `ItemStatusManager.owners`;
- calls `ItemOwnerRegistry.getOwner` (P→R);
- reconstructs per-owner HashMaps and ItemRecord objects;
- skips records with itemId <= 0, InstanceId <= 0, or stackable/no-identity items;
- inserts restored maps into owners;
- sets nextInstanceId to at least 1, saved counter, and imported max InstanceId + 1.

The map clear and later puts are not atomic with synchronized Manager transaction methods, because those use M and restore does not acquire M.

### Deterministic lost-write interleaving

Model:
1. Restore clears owners.
2. Concurrent Manager transaction creates/writes a fresh map for canonical Owner.
3. Restore inserts its reconstructed map under the same Owner, replacing the concurrent map.

The transaction's record is lost. The model reproduces this ordering deterministically. This is a source-supported race window, not a runtime/device reproduction.

## Capture alias detail

Capture assigns `RecordData.statuses` directly from `ItemRecord.statuses` (same HashMap reference), not a defensive copy. Whether this causes a save-time issue depends on serializer timing and the surrounding save lifecycle; no failure was observed. Worth checking, but not treated as a confirmed defect.

## New Game reset interleaving

GameData New Game sequence is Manager reset (M), Registry reset (R), ContainerSeed reset (S), sequential and not atomic across monitors. A bind/transaction may interleave between reset phases. Exact risk requires lifecycle thread/context testing.

## Model archive

`ItemManager_Migration_Persistence_Interleaving_Model_2026-11-27.zip`
- Python unittest: **21 PASS**
- SHA-256: `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`

Coverage includes canonical-wins conflicts (different item IDs and same item ID/different InstanceId), preservation of nonconflicting Record references, restore replacement/counter behavior, capture status alias, duplicate serialized slot behavior, and deterministic restore-vs-transaction lost write.

## Boundaries

Python model only. No production Smali edits, DEX conversion, APK build, installation, or runtime test. No claim that the interleaving was observed on Android.

## Next

1. Audit save/load serializer timing and whether capture Data is serialized immediately or retained.
2. Audit migration callers/legacy-owner provenance and physical evidence at bind time.
3. Design a unified M→R state lock contract; restore must hold M for clear/rebuild/counter update and then R as needed, without P being the canonical state lock.
4. Add deterministic concurrency tests for restore/bind/transaction/reset before production changes.


## Save serializer timing follow-up

Exact Serializer save method calls ItemManagerSaveBridge.beforeSave, then immediately calls Json.prettyPrint(SaveGameData), then writes the resulting string to the save file. Capture therefore does not hand off to a delayed queue in this path. However, captured RecordData.statuses is still the same mutable HashMap reference; a concurrent status mutation between capture and prettyPrint can affect the serialized snapshot or race with serialization. This is a potential concurrent consistency issue only; no runtime occurrence was observed.

The load method deserializes SaveGameData, performs normal level setup, then calls ItemManagerSaveBridge.afterLoad synchronously in the inspected method. The bridge restore call is followed by companion binding, hero sync, and current-level GroundLoot binding. The method is not declared synchronized; actual thread context remains unverified.

## Bind caller provenance (partial caller audit)

Exact bindItems callers include Hero Player.y0 (backpack and CharacterInventory under HERO:PLAYER), CompanionOwnerBindingBridge (companion equipment inventory and bag under COMPANION:spawn_id), NPCBagLootable constructor, Items.ekPurge, GrimoireCompanionGearV5, and identity-transfer/reward bridges. Several are repeat-bind paths. Legacy migration receives the physical Items/Inventory object as legacy key and canonical OwnerToken as destination. Caller-specific timing/physical evidence is not yet fully audited.


## Direct bind rebind risk

The direct `bindItems` method always resolves the new canonical token and calls migration with `physicalObject` as legacy key, then overwrites `itemsOwners[physicalObject]`. If the physical object was already bound to old OwnerToken T_old, canonical records are keyed by T_old, not the physical object. Migration therefore does not find that old record map; rebinding to T_new can leave T_old records in the Manager map while the physical object resolves to T_new. The Registry owners map retains tokens until explicit clear/reset. Current caller IDs appear intended stable, so this is an API-risk case; no actual rebind failure has been observed.

Model added three rebind cases. Final Python test count: **24 PASS**. Updated ZIP SHA: `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`.
