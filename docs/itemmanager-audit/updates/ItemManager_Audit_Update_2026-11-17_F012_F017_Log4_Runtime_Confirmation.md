# ItemManager runtime verification — Log 4, F-012 / F-017

**Date:** 2026-11-17  
**Log:** `item_manager_debug_4.txt`  
**Bytes:** 1,201,417  
**Lines:** 14,024  
**SHA-256:** `52bd84bb9ba64ad41364a49f775e29a611f092863ee91ea13ed575faf4a955f9`  
**Patch under test:** `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip`  
**Patch SHA-256:** `1410d9b6f12dced2bc90ffc52d18ab31f1905a3d4354995f45070e0f16b008ac`

The complete log was materialized and parsed with Python. It contains two successful loads of save slot 1, three save writes, four TAKE ALL bridge starts, and no `Exception`, `Fatal`, `ERROR`, `VERIFY_PROBE_FAIL`, or `TRANSFER_FAILED` markers.

## F-012 — Hero binding after restore

**Disposition: runtime-confirmed for the tested load path.**

On the first load, the sequence is:

1. `LOAD_BEGIN slot=1`.
2. `RESTORE_BEGIN` / `PERSIST_IMPORT`.
3. `PERSIST_RESTORE_POST_SNAPSHOT`.
4. Post-restore owner binding and Hero physical audits.
5. `LOAD_SUCCESS_POST_SNAPSHOT`.

The first post-restore snapshot has 5 owner tokens, 0 Items bindings and 5 status owners. By `LOAD_SUCCESS_POST_SNAPSHOT`, it has 5 owner tokens, 2 Items bindings and 5 status owners. Those two bindings are:
- Hero backpack `Items` → canonical `HERO:PLAYER`;
- Hero equipment `CharacterInventory` → canonical `HERO:PLAYER`.

The Hero physical audits execute before the load-success snapshot. The log contains no evidence that the user had to open Hero Grimoire to trigger this binding; the binding is already complete at the load-success boundary.

**Conclusion:** F-012 is runtime-confirmed as fixed by the post-restore Hero sync hook for this save/load scenario.

## F-017 — Ground Loot persistence and post-restore binding

**Disposition: existing-record preservation runtime-confirmed; missing-record reseed fallback not yet directly tested.**

The second load occurs after the session has created multiple Ground Loot owners and saved the state. At the second `PERSIST_RESTORE_POST_SNAPSHOT`:

- 18 owner tokens;
- 16 Items bindings;
- 18 status owners;
- 109 ItemRecords.

The subsequent `LOAD_SUCCESS_POST_SNAPSHOT` contains:

- the same 18 owner tokens;
- 18 Items bindings;
- the same 18 status owners;
- the same 109 ItemRecords.

Python comparison of all snapshot record tuples `(ownerType, ownerId, slot, itemId, instanceId)` confirms exact equality between the second `PERSIST_RESTORE_POST_SNAPSHOT` and `LOAD_SUCCESS_POST_SNAPSHOT`: zero missing records, zero added records, and zero changed tuples.

The 36 Ground Loot records across the persisted `C1_test` owners retain their owner/slot/itemId/InstanceId tuples. The post-load physical snapshot includes the Ground Loot Items bindings. The 2 additional Items bindings are Hero backpack and Hero equipment; the Ground Loot record set remains unchanged.

All 109 InstanceIds in each of the two second-load snapshots are unique; no duplicate InstanceId was found.

This confirms that the post-restore sequence coexists with valid persisted Ground Loot records and does not reseed them with new IDs or duplicate them.

**Unverified boundary:** this log does not deliberately omit a Ground Loot ItemRecord from an otherwise valid version-1 persistence snapshot. Therefore it does not directly prove the fallback case where `GroundLootIdentitySeed` must create a missing record after restore. That narrow case remains untested.

## Additional observations

- Two successful load operations of slot 1 are present.
- Three `SAVE_WRITTEN` events are present.
- Four `TAKE_ALL_BRIDGE_BEGIN` events are present; no transfer-failure marker is present.
- No exception/error/fatal markers were found.
- The log does not prove F-005 null/unknown restore behavior; no `RESTORE_NULL` or unknown-version event is present.
- No new defect attributable to the two post-restore calls was observed.

## Final status

- **F-012:** runtime-confirmed fixed for tested load path.
- **F-017:** valid persisted Ground Loot records survive restore and post-restore binding unchanged; missing-record reseed fallback remains untested.
- **F-005:** unchanged and outside this patch.
- No further patch is indicated by Log 4.
