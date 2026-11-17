# Candidate patch — post-restore Hero and Ground Loot synchronization (F-012 / F-017)

**Artifact:** `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip`  
**Patch SHA-256:** `1410d9b6f12dced2bc90ffc52d18ab31f1905a3d4354995f45070e0f16b008ac`  
**Files:** exactly 1 — `smali/net/fdgames/Helpers/Serializer.smali`  
**Base Smali SHA-256:** `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`

## Change

Immediately after `ItemManagerPersistence.restore(Data)` and before `LOAD_SUCCESS` / `LOAD_SUCCESS_POST_SNAPSHOT`, the patch calls:

1. `HeroItemManagerBridge.syncCurrentHero(GameData.O())`
2. `GroundLootBridge.bindLevel(GameLevelData.s())`

Both helper methods already exist in the base archive. The insertion uses the existing `Serializer.a(II)V` method's `.locals 12` and reuses `v0`; no register-count change is made.

## Intended scope

- F-012: bind the loaded Hero backpack/equipment to canonical `HERO:PLAYER` and synchronize eligible occupied slots immediately after persistence restore.
- F-017: rebind loaded Ground Loot and reseed eligible occupied slots after valid persistence restore, so a missing record is not left absent merely because the initial seed ran before restore.

## Explicit non-scope

- This patch does **not** fix F-005. For null/unknown ItemManager data, `restore()` still leaves the old `ItemStatusManager.owners` map intact; same-slot/same-itemId stale records may still be reused.
- It does not change transfer bridges, slot mutation semantics, owner key formats, or stackable-item behavior.
- It does not change the existing save format.

## Validation status

- ZIP integrity checked: passed.
- ZIP contains exactly the one intended replacement file.
- Python diff confirms the only insertion is the two helper calls and comments after `restore()`.
- Method register declaration remains `.locals 12`; all used registers are within the declared local range.
- Both helper signatures were verified in the same base Smali archive.
- User installed the patch and supplied `item_manager_debug_4.txt` for runtime verification.
- Log 4 confirms F-012 on the tested path: Hero backpack and equipment are bound to `HERO:PLAYER` before `LOAD_SUCCESS_POST_SNAPSHOT`, without opening Hero Grimoire.
- Log 4 confirms preservation of valid persisted Ground Loot state: 36 Ground Loot records across 13 owners are identical before and after the post-restore calls. All 109 records in the second-load snapshots have unique InstanceIds.
- The deliberately omitted-record fallback case for F-017 remains untested.
- A separate F-016 residual is visible: orphan records remain in empty equipment slots and are still captured. This is not introduced or fixed by this patch.
- APK assembly was performed by the user as part of installation; no claim is made that the assistant built the APK.
