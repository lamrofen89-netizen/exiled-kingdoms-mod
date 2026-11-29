# ItemManager Persistence and Owner Lifecycle Follow-up — 2026-11-30

## Baseline

User source: `EK ENB 3.0_src.zip`
SHA-256: `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`
5,018 ZIP entries / 4,795 Smali files; CRC PASS.

## OwnerRegistry lifecycle static audit

- `getOwnerCore(type,id)` returns an existing stable OwnerToken or creates one in the canonical `owners` HashMap.
- `bindItemsCore` obtains the stable token, migrates records from the raw Items object to the token (if any), then writes the Items→OwnerToken association into `itemsOwners`.
- `resolveOwnerCore` resolves a bound object to its token; unbound objects remain their own key (legacy behavior).
- `unbindItemsCore` removes only the exact Items-object association. It clears canonical records and removes the token only when no other Items object remains associated with that token.
- `clearOwnerCore` clears canonical ItemStatusManager records and removes the canonical token entry.
- `clearOwnerTypeCore` iterates canonical tokens and removes matching entries with Iterator.remove, then removes matching WeakHashMap bindings.
- `resetForNewGameCore` clears both registry maps.
- All public registry operations are routed through synchronized ItemStatusManager wrappers. Core methods are not independently synchronized.

No confirmed gameplay defect found in this pass.

## Legacy migration

`ItemOwnerMigration.migrateCore(raw,canonical)`:
- If canonical map is absent, moves the exact legacy HashMap reference and removes the raw key.
- If canonical map exists, merges only absent slot keys; canonical conflicts are preserved and logged. Legacy map is then removed.
- No record object is cloned during map migration; exact ItemRecord references are retained.

This is consistent with the documented canonical-wins policy. No change recommended.

## Ground Loot persistence lifecycle

- Ground Loot owner ID is `CurrentLevel + ":" + Loot.uniqueID`.
- Level capture filters the global detached snapshot to `GROUND_LOOT` owners whose IDs begin with the current level prefix and attaches the scoped data to GameLevelData.
- Level restore filters the sidecar by the current level prefix, validates owner ID against a Loot object currently present in the level, validates bag slots/item eligibility/itemId/InstanceId, then calls the synchronized scoped merge.
- `mergeGroundLootPersistence` clears only current-level Ground Loot record maps and reimports scoped records. Other levels and other owner types are not cleared.
- Call-site scan confirms capture/restore hooks in Serializer and ItemManagerSaveBridge. Full SaveGame restore performs main ItemManager restore and then binds current-level Loot objects before scoped Ground Loot merge.

No confirmed Ground Loot persistence defect found in this pass. Invalid serialized loot entries are removed by the existing load guard; its diagnostic `removedIndex` currently counts accepted/processed entries rather than the true raw array index, a diagnostic naming/accuracy issue only.

## Restore fallback issue already identified

Null and unknown-version main ItemManager sidecar paths log and return without clearing existing ItemStatusManager owner maps or resetting nextInstanceId. Candidate `ItemManager_LegacyRestore_Reset_v1.zip` was prepared; ZIP integrity/static checks PASS, runtime pending. This remains the next focused user test if a legacy/null-sidecar save can be loaded after another save's ItemManager state exists.

## Next static area

Continue auditing owner-specific bridges and cleanup hooks (container/map owners, lost-inventory generation, companion binding) for exact token/ID lifetime and cross-generation reuse. Keep detailed logging disabled by default; no accepted migration cores should be re-tested absent a new regression.
