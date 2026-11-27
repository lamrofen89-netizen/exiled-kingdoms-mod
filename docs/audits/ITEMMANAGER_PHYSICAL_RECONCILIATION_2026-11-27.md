# ItemManager Physical Reconciliation / Seed Audit — 2026-11-27

## Exact source

`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Persistence capture physical decision

`ItemManagerPersistence.capture` skips records for stackable/no-identity item IDs. For other records:
- If an ItemManager operation is marked active, physical validation is bypassed and the record is included.
- If physical resolver returns -1 (no bound/available physical object), include unverified.
- If physical ID is <=0, skip as no physical slot item.
- If physical ID differs from record itemId, skip mismatch.
- If physical ID matches record itemId, include.
Capture does not compare a physical InstanceId (the game container only provides itemId here), so equal itemId does not independently validate InstanceId.

## Seed behavior

`ContainerIdentitySeed.seed` first resolves owner and rejects a non-OwnerToken or owner-type/id mismatch. It scans 20 bag slots and only seeds positive, non-stackable items. For MAP_CONTAINER/WORLD_CONTAINER it uses a per-object seed-once marker; other supported owner types do not use that cache gate in this method.

`ItemStatusManager.getRecord`:
- returns an existing record unchanged when itemId matches;
- when itemId mismatches, logs the old record and creates a new ItemRecord with nextInstanceId, overwriting that slot record;
- it does not merge old status map into the replacement.

This is an identity reconciliation rule: physical itemId wins over stale record itemId during seeding, while Migration conflict resolution is canonical-owner slot-wins. These are different policies and need explicit decision coverage.

## Physical audit diagnostic

Read-only audit labels:
- EMPTY_NO_RECORD
- MISSING_IDENTITY_RECORD
- ORPHAN_RECORD_EMPTY_SLOT
- RECORD_ITEM_MISMATCH
- INVALID_INSTANCE_ID
- RECORD_MATCH

Audit compares physical itemId, record itemId, and positive InstanceId. It does not validate physical InstanceId (not available).

## Caller provenance reviewed

- Hero Player.y0: binds GameData.backpack and current CharacterInventory to HERO:PLAYER, then clears the resolved inventory owner map, replaces CharacterInventory, and resets related player state. This appears to be a reset path, but exact intent is not assumed. Existing bindings are weak-keyed; replaced inventory may remain bound until key is collected.
- Hero inventory removal bridge binds before clearSlot.
- Hero Item purge binds the Items object before its purge slot loop.
- Companion bag: NPCBagLootable constructor binds the actual NPC bag and seeds it; companion gear UI binds equipment inventory and bag before audits/slot loops; CompanionOwnerBindingBridge binds existing bag/equipment on save/lifecycle.
- Ground loot: GroundLootBridge binds Loot.h() Items using GROUND_LOOT:<ownerId>; level binder iterates current loots and invokes seed hook; destroy unbinds.
- Map/world containers: ContainerOwnerBindingBridge derives MAP_CONTAINER from current level + coordinates and WORLD_CONTAINER from persistent id. It rejects a physical object already bound to a different OwnerToken instead of reassigning. Container seed then creates missing equipment identities.
- Hero reward, TAKE, TAKE ALL, sale and lost-inventory/recovery bridges bind stable hero/companion owners in the inspected paths. These are operation-specific binds, not general container lifecycle binds.

## Model

ZIP: `ItemManager_PhysicalReconciliation_Model_2026-11-27.zip`
Python unittest: **29 PASS**.
SHA-256: `14b4deba2d1d409f2d6153b08680cd596f1b65da041578bee9948e484d8b2361`.

Model tests source-derived capture decisions, seed preserve/create/replace semantics, owner mismatch block, and diagnostic reconciliation outcomes. Model only; no production Smali, DEX, APK, install, or Android runtime test.

## Risk / follow-up

1. Capture mismatch filtering and seed mismatch replacement can disagree with migration canonical-wins conflict behavior. Build a full owner/slot matrix before changing any policy.
2. Capture unverified records are preserved when no physical resolver object is available. Determine lifecycle cases that legitimately produce unbound physical owners.
3. Direct bindItems remains weaker than bindIfNeeded for owner mismatch/rebind.
4. Audit exact Player.y0 reset caller contexts before interpreting its bind-then-clear order.
5. Continue caller audit for ground-loot stable IDs, map/world container lifecycle, and all bind paths; identify any raw-owner record creation path that can survive to persistence.


## GroundLoot lifecycle follow-up

GroundLoot owner key is `CurrentLevel:Loot.uniqueID`. `GameObject.uniqueID` is assigned from `GameLevel.d()`, which increments current `GameLevelData.lastID`; therefore IDs are level-scoped and the level string is part of the owner key. GroundLoot binds during creation and level bind/load; level bind also invokes identity seeding. Cleanup unbinds destroyed Loot objects; resetAll clears the GROUND_LOOT owner type. Merge binds both endpoints, transfers eligible identity, then marks the source Loot destroyed on complete merge; cleanup unbind is later in level cleanup.

Model ZIP `ItemManager_GroundLoot_Lifecycle_Model_2026-11-27.zip`; **13 tests PASS**; SHA-256 `2f9b756159efd6d50fca190068243348e9459f033c2974428542033c15a63adc`.

Open question: exact serializer persistence/restoration of inherited GameObject.uniqueID and GameLevelData.lastID across level save/load is not yet established. Do not assume GroundLoot owner key stability across load until the Json field behavior and load construction order are verified. The current model tests key formula and lifecycle, not save/load ID reconstruction.


## Serializer eligibility narrowed

The custom Json cacheFields implementation walks the class hierarchy to Object and uses getDeclaredFields for each class. It excludes transient, static, and synthetic fields, then attempts setAccessible(true). GameObject.uniqueID is protected and not marked transient/static in source, so it is eligible for inherited-field serialization. GameLevelData.lastID is public and likewise eligible. This narrows the prior question: the fields are eligible, but exact saved JSON omission behavior under the serializer's prototype/default-value mode and reconstruction order has not been verified against an actual save. Therefore GroundLoot key stability across save/load is likely supported by field serialization, but remains not empirically confirmed.
