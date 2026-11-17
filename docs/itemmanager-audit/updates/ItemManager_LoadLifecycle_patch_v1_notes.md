# ItemManager load lifecycle patch v1 — notes

## Patch artifact

- File: `ItemManager_LoadLifecycle_F005_F012_F019_patch_v1.zip`
- SHA-256: `cac97414597315531924bdb6a1609fc75494ec5cead91c2179b4c44388ddc1db`
- Base Smali archive: `/mnt/data/smali.zip`
- Base SHA-256: `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`
- ZIP contains exactly two replacement files:
  - `smali/net/fdgames/mod/ItemManagerPersistence.smali`
  - `smali/net/fdgames/Helpers/Serializer.smali`

## Changes

1. `ItemManagerPersistence.restore(null)` now clears `ItemStatusManager.owners` and resets `nextInstanceId` to 1 after logging `RESTORE_NULL`.
2. `ItemManagerPersistence.restore(unknownVersion)` does the same after logging `RESTORE_UNKNOWN_VERSION`.
3. Valid version-1 restore behavior is unchanged: it still captures the pre-restore snapshot, clears the owner-record map, imports saved records, and restores the counter from the payload.
4. After `ItemManagerPersistence.restore()` returns, `Serializer` calls the existing `HeroItemManagerBridge.syncCurrentHero(GameData)` method.
   - Rebinds current Hero backpack and equipment after record restore.
   - Preserves valid imported records because `getInstanceId()` returns an existing matching record.
   - Creates records for eligible physical Hero items missing from the restored payload, including Green Card granted earlier by `Patching.a(I)`.
   - Does not create InstanceIds for stackables or identity-excluded items because `ItemStatusManager.getRecord()` applies the existing `shouldSkipInstanceId()` policy.

## Findings addressed by this patch candidate

- **F-005:** stale ItemRecords are no longer retained when restore payload is null or has an unsupported version.
- **F-012:** Hero backpack/equipment are rebound and synchronized immediately after load restore, not only when Hero Grimoire is opened.
- **F-019:** the successful Patching Green Card insertion occurs before persistence restore; the new post-restore sync sees the resulting physical backpack slot and creates its missing InstanceId.

The full-backpack branch of `CharacterSheet.a(I)` drops the item to Ground Loot; the existing `GameLevelData.a(Loot)` → `GroundLootIdentitySeed.onLootBound()` path remains unchanged.

## Static validation

- Exact call signatures checked in the current archive.
- `.locals` capacities checked: `ItemManagerPersistence.restore()` has 14 locals; `Serializer.a(II)` has 12 locals.
- New references use existing methods/fields: `GameData.O()`, `HeroItemManagerBridge.syncCurrentHero(GameData)`, `ItemStatusManager.owners`, and `ItemStatusManager.nextInstanceId`.
- Unified diff contains only the intended additions in the two files.
- ZIP integrity passed; archive contains only the two listed files.
- No APK assembly or runtime testing was performed. No claim of build success is made.

## Required runtime tests

1. **Null payload / old save:** load a save with no ItemManager payload. Verify `RESTORE_NULL`, no pre-load ItemRecords remain, then Hero sync creates records for eligible current Hero items.
2. **Unknown payload version:** verify `RESTORE_UNKNOWN_VERSION`, stale records are cleared, and current Hero items are seeded.
3. **Valid version-1 payload:** load a save containing non-stackable Hero items with statuses. Confirm their InstanceIds and statuses remain unchanged after sync.
4. **Patching grant:** use an old save with version below `0x3f9` and `know_lifeextension == 1`, with free backpack capacity. Verify Green Card itemId 2621 receives exactly one InstanceId after restore.
5. **Patching with full backpack:** verify the Green Card is dropped to Ground Loot and receives its identity through the existing Ground Loot seed path.
6. **Stackables:** confirm no InstanceIds are created for stackable backpack/equipment items during post-restore sync.

## Scope boundary

This patch does not address F-017 Ground Loot restore order, F-025 container seed behavior, F-022 `alchemy_chest` reachability, or F-024 transfer rollback. Those remain separate findings.