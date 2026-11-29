# ItemManager Current Baseline Audit — Restore Fallback and IMJ5 Core — 2026-11-30

## Source baseline

User-uploaded `EK ENB 3.0_src.zip`:
- SHA-256: `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`
- 5,018 ZIP entries; 4,795 Smali files.
- ZIP integrity: PASS.
- Current source includes Quiet Default logging and IMJ5 Create/Replace Core in `smali_classes2`.

## Runtime checkpoint

User confirmed inventory performance returned to normal after Quiet Default logging v2. Latest logs `item_manager_debug_5.txt` and `forge_debag_5.txt`:
- Transfer Core V2 shown operations: all SUCCESS.
- Forge capture/read/upgrade/readback sequence: capture succeeded; instanceId stable in the sample; level read 0, upgrade applied, readback level 1.
- Do not repeat accepted MoveSlot, SwapSlot, Hero Equip or previous five IMJ5 gameplay scenarios without new evidence.

## Create/Replace Core static review

Reviewed `ItemStatusManager.getRecord(Object,int,int,boolean)` and `ItemManagerRecordCreateReplaceCore.resolveOrCreate(HashMap,Integer,int,boolean)`:
- Same-slot, same-item record returns the exact existing object (IID/status preservation).
- Missing or stale record with create=false returns null and does not mutate.
- Missing or stale record with create=true allocates a new ItemRecord, uses the shared nextInstanceId, increments the counter and inserts/replaces.
- Facade retains eligibility, Owner resolution, map creation policy and synchronized public methods.
- No logic defect found in the mutation core in this pass.

## Diagnostic semantics debt

The IMJ5 instrumentation is semantically inaccurate in two places:
- `RECORD_CREATE_REPLACE_CORE_BYPASS_EMPTY_ITEM` is emitted at method entry before the positive-itemId guard, so it is not evidence that an empty itemId bypass occurred.
- The facade's legacy `CREATE` record event is emitted for both missing-record creation and stale-record replacement. It does not distinguish CREATE from REPLACE.
- `OWNER_MAP_CREATE` marker is emitted immediately before map allocation/put and therefore records intent/path entry, not an explicit postcondition.

Logging is disabled by default. These issues are diagnostic clarity debt, not evidence of gameplay failure or performance regression.

## Static defect identified: restore fallback leaves stale in-memory state

`ItemManagerPersistence.restoreCore(Data)` clears seeded container identity at entry. For valid v1 data it clears ItemStatusManager's owner-record map and reconstructs records. But the null-data (`restore_null`) and unknown-version (`restore_unknown`) branches only log and return; they leave existing owner-record maps and `nextInstanceId` untouched.

This can retain stale records/statuses if a save without compatible sidecar data (legacy/null or unsupported version) is loaded in the same process after another save. This is a static risk; no runtime reproduction has been performed.

## Candidate correction

Patch: `ItemManager_LegacyRestore_Reset_v1.zip`
- SHA-256: `73906582185aba1a9ce1c3c4a160bdc32e671c5937c0e0080d2b12f9a81e1753`
- Contains only `ItemManagerPersistence.smali` plus README.
- On null/unknown-version restore, clears the ItemStatusManager owner-record map and resets `nextInstanceId=1`, failing closed rather than retaining previous-save state.
- Stable ItemOwnerRegistry mappings are not cleared; post-load hero/companion binding continues as before.
- ZIP integrity and exact-file-content checks: PASS.
- Smali assembler/APK build/runtime: NOT performed (assembler unavailable in this environment).

## Next

1. User may install/build/test the restore fallback patch. The focused runtime scenario is: load a legacy save without ItemManager sidecar after another save has ItemManager records, then verify stale status/IID data is not retained. If unavailable, defer runtime test until a suitable save exists.
2. Correct IMJ5 diagnostic event semantics in a separate low-risk patch, without enabling logging by default.
3. Continue static audit of persistence capture/restore and OwnerRegistry lifecycle. Keep accepted migration cores as no-touch boundaries.
