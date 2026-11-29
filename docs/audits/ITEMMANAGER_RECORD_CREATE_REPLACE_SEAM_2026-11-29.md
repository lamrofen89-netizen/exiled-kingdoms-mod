# ItemManager Java Migration — Next Seam Source Audit (2026-11-29)

## Baseline

User upload: `EK ENB 3.0_src(20261129-164135).zip`
- SHA-256: `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`
- ZIP entries: 5,017
- Smali files: 4,794
- ZIP integrity: PASS

## Scope and exclusions

This is a targeted audit of ItemRecord mutation boundaries. Accepted MoveSlot (10 runtime PASS), SwapSlot (8 runtime PASS), Hero Equip (2 runtime PASS) remain accepted. Transfer Core and Hero Equip Core are NO-TOUCH. No repeat runtime tests were performed.

## Source findings

### ItemRecord creation/replacement — centralized in ItemStatusManager.getRecord

Exact private signature:
`getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`

The method is the central creation/replacement path. Its caller-facing public APIs include:
- `getInstanceId(Object,slot,itemId)` — create-enabled
- `getInstanceIdIfExists(Object,slot,itemId)` — read-only
- `getRecordIfExists(Object,slot,itemId)` — read-only

Census in this baseline:
- `getInstanceId`: 16 call references in 13 Smali files
- `getInstanceIdIfExists`: 13 call references in 9 files
- `getRecordIfExists`: 5 references in 4 files
- `getRecordAtSlot`: 11 references in 3 files

Create-enabled call paths include Hero/Companion UI, Hero inventory synchronization, equipment bridge, Ground Loot merge/pickup, Hero→Companion transfer, TAKE ALL, reward insertion, container identity seeding and Forge selection/status adapter. The production footprint is broad enough that the facade must remain compatible.

### Exact current semantics to preserve

1. `itemId <= 0`: return null; do not clear an existing slot record.
2. Positive identity-ineligible item (central `shouldSkipInstanceId(I)` predicate): call `clearSlot(owner,slot)` and return null. This clearing behavior occurs even on a read-only lookup; it is a current-source semantic and must not be silently changed.
3. Owner is resolved through `ItemOwnerRegistry.resolveOwner`. Null owner returns null.
4. Missing owner map: read-only path returns null without creating a map; create-enabled path creates the owner HashMap.
5. Matching existing record (`record.itemId == requested itemId`): return the exact same ItemRecord reference, preserving InstanceId and statuses; no counter increment.
6. Existing mismatched record: log `SLOT_ITEM_MISMATCH_OLD`. Read-only path returns null and leaves the stale record untouched. Create-enabled path replaces it with a fresh ItemRecord.
7. Missing record: read-only returns null. Create-enabled creates a new ItemRecord with current `nextInstanceId`, increments the monotonic counter by one, and inserts it in the slot map.
8. Creation log `CREATE` is emitted after insertion. The facade also owns boundary logging and owner/rule resolution.
9. The record's `itemId` and `instanceId` are final; its `statuses` HashMap is mutable.

### Other direct mutation sites

A direct map-mutation census of ItemStatusManager found:
- `getRecord`: owner-map creation + slot-map record put; primary creation/replacement boundary.
- `setStatus`: status HashMap put; two production callers (ForgeSelectionBridge and ForgeItemStatusAdapter).
- `removeStatus`: status HashMap remove; one production caller (ForgeUpgradeData.clearLevel).
- `clearOwner`: owner-map remove; lifecycle operation.
- legacy/simple cross-owner swap and transfer methods still contain inline mutations, but validated transfer/swap production paths have dedicated existing cores and are NO-TOUCH.
- `mergeGroundLootPersistence`: multi-owner persistence reconciliation and map mutations; high-risk lifecycle/persistence boundary.
- owner migration mutates owner/slot maps in `ItemOwnerMigration`; lifecycle coupling makes it a high-risk candidate.

ClearSlot already delegates its record-removal operation to `ItemManagerClearSlotAdapter` under `smali_classes2`. MoveSlot, SwapSlot and accepted validated transfer/swap are not candidates for reopening.

## Candidate comparison

| Candidate | Production footprint | Mutation boundary | Risk | Decision |
|---|---|---|---|---|
| Record create/replace in `getRecord` | Central; create-enabled identity API referenced by 13 files | One slot-map put + InstanceId allocation/replacement | Medium, semantics must be exact | **Selected for design** |
| Status set/remove | 3 caller references | Small status-map put/remove | Low, but narrow and Forge-specific | Defer |
| Owner migration | Limited direct method but cross-owner state lifecycle | Multiple map moves/cleanup | High | Defer |
| Persistence restore/ground-loot merge | Save/load and sidecar lifecycle | Multi-owner reconciliation | Very high | Defer |
| Legacy transfer/swap inline paths | Existing transaction surface | Physical/identity coupling | High; accepted cores already cover target paths | No-touch unless proven defect |

## Next seam selected

**IM-J5 candidate: ItemRecord Create/Replace Mutation Core**, extracted from the private `ItemStatusManager.getRecord` path.

Selection rationale:
- It is a central real production path, not an isolated helper with no callers.
- It is the remaining direct mutation boundary for creating/replacing ItemRecord slot bindings and allocating InstanceIds.
- It can be separated from owner resolution, eligibility/rules checks, logging, and UI/game object dependencies.
- The public Smali facade can retain all current signatures and synchronized behavior.
- It does not require changing physical inventory operations or accepted Move/Swap/Transfer/Hero Equip cores.

## Proposed facade/core split (design only; no implementation yet)

Facade retains:
- itemId positivity guard;
- identity eligibility check and existing ineligible-item clear behavior;
- owner resolution;
- WeakHashMap owner lookup/create policy;
- slot-key construction;
- mismatch diagnostic snapshot/logging;
- create/read flag;
- CREATE boundary logging;
- synchronization and public API descriptors.

Core candidate owns only deterministic record-map operation:
- return matching existing record unchanged;
- return null for missing/mismatch when create=false, without mutating;
- when create=true, create fresh ItemRecord with current monotonic InstanceId, increment counter, and replace/insert slot binding;
- preserve exact map/record references and avoid creating a second owner registry/state map.

Implementation design must be checked against current helper conventions and verifier constraints before code. The core should receive the already-resolved slot map and exact key/itemId/create contract; no game-facing Rules/Character/Items objects. Counter ownership and result signaling for facade diagnostics must be designed explicitly before implementation.

## Required synthetic test matrix before integration

- non-positive itemId does not clear stale slot;
- identity-ineligible positive item clears slot even on read-only call;
- null owner no mutation;
- absent owner map: read-only does not create;
- absent owner map: create path creates map and record;
- matching record returns exact same reference and does not advance ID;
- missing read returns null/no ID increment;
- missing create allocates current ID and increments once;
- mismatched read returns null and leaves stale record/counter unchanged;
- mismatched create replaces stale record with new ID;
- status map on matching record remains untouched;
- fresh record starts with empty statuses;
- sequential creates produce monotonic unique IDs;
- create flag false is strictly non-mutating except the already-existing eligibility-clear semantic.

## Status

- Source archive verification: PASS.
- Targeted Python source census: PASS.
- Candidate selected: design only.
- Java/Smali implementation: not started.
- Synthetic tests: not run.
- APK build, install, runtime: not performed.



## Candidate implementation prepared — Type B v1

Candidate ZIP: `ItemManager_RecordCreateReplace_JavaCore_TypeB_v1.zip`
- SHA-256: `812d449213d36a411ab182fae491dec63849f40198854f0c21f18629bd2ceb77`
- Contains exactly two Smali files and README; ZIP integrity PASS.
- Changed facade: `smali/net/fdgames/mod/ItemStatusManager.smali` (only private `getRecord` body changed).
- New helper: `smali_classes2/net/fdgames/mod/ItemManagerRecordCreateReplaceCore.smali`.

### Core contract implemented in candidate

- `resolveOrCreate(HashMap,Integer,int,boolean)` is mutation-only and receives the already-resolved slot map/key.
- Matching itemId returns the exact existing ItemRecord reference; no counter mutation.
- Missing/mismatch in read-only mode returns null; leaves map and counter unchanged.
- Create mode creates a new ItemRecord with the shared `ItemStatusManager.nextInstanceId`, increments that same counter, then inserts/replaces the slot binding.
- No duplicate map, counter, DTO or owner registry is introduced.
- Facade retains eligibility, owner resolution, owner-map creation policy, mismatch diagnostic, synchronization/public descriptors and `CREATE` event.
- Production-path diagnostic coverage is inserted around the helper call: `RECORD_CREATE_REPLACE_CORE_BEGIN/RETURN`, before/after record snapshots. This coverage uses the existing ItemStatusDebugLog switches.

### Validation performed

- Python static checks: 52 methods scanned across changed facade/helper; register bounds, p-register bounds, branch labels, invoke word counts and method balance: PASS, 0 errors.
- Exact helper invocation descriptor, logger descriptors, shared counter field and ItemRecord constructor/field descriptors checked against baseline: PASS.
- Java semantic models: 26 helper-level + 27 facade semantic checks = **53 checks PASS**.
- Smali assembler/Apktool M build: unavailable/not performed.
- APK install/runtime: not performed.

### Runtime acceptance gate

Test only new create/replace scenarios. Do not repeat accepted MoveSlot, SwapSlot or Hero Equip tests. Enable existing ItemStatusDebugLog for targeted evidence and verify actual production-path BEGIN/RETURN plus before/after snapshots for: eligible empty-slot create; matching read/reuse; stale mismatch read (must not replace); stale mismatch create (must replace); identity-ineligible clear-on-read; non-positive itemId no-clear; owner-map read-only versus create policy. The full scenario list is in the patch README.

**Disposition:** candidate is statically validated and synthetic-tested, but not assembled, APK-built, installed or runtime accepted. User build/runtime gate remains open.

Runtime diagnostic detail: boundary markers require both `ItemStatusDebugLog.enabled` and `verboseEnabled`; record snapshots require `enabled`. Use the existing forced-log diagnostic patch or enable both switches temporarily.


### Diagnostic coverage follow-up (v2) — 2026-11-29

The seven user-defined gameplay checks were mapped to actual facade paths. Tests 1–4 invoke the Java mutation core and emit its BEGIN/RETURN markers. Test 5 (identity-ineligible clear), test 6 (non-positive/empty itemId), and test 7A (owner-map absent, read-only) exit before the core and were not explicitly logged in v1. This is correct architecture, but insufficient diagnostic coverage.

V2 adds explicit facade bypass markers: `RECORD_CREATE_REPLACE_CORE_BYPASS_EMPTY_ITEM`, `RECORD_CREATE_REPLACE_CORE_BYPASS_SKIP_IDENTITY_CLEAR`, `RECORD_CREATE_REPLACE_CORE_BYPASS_OWNER_MAP_READONLY`; plus `RECORD_CREATE_REPLACE_CORE_OWNER_MAP_CREATE` for test 7B. Bypass markers confirm observation by the facade, not execution of the new core. The create marker is followed by core BEGIN/RETURN in the create-path.

Patch: `ItemManager_RecordCreateReplace_JavaCore_TypeB_v2_DiagnosticCoverage.zip`, SHA-256 `267c167ac331fd4e1bee6f35a57ad78d43b95477e90d379c8a10afee72ca3a0f`. Static validation: 52 methods, register/branch validation PASS, zero errors; ZIP CRC PASS. Smali assembly, APK build, installation and runtime are NOT performed. Enable both `ItemStatusDebugLog.enabled` and `verboseEnabled` to see boundary/guard markers.


### Startup crash chain audit — 2026-11-29

Crash log identified a non-Loot entry (`com.badlogic.gdx.utils.r`) in `GameLevelData.loots`, causing a cast in GroundLootBridge.bindLevel. Audited downstream consumers: GameLevelData typed Loot loops and GroundLootPersistence.restoreFromLevel also cast the collection, so an isolated bridge guard would defer the crash. Combined hotfix sanitizes the collection in bindLevel before subsequent typed consumers, preserves valid Loot bind/seed behavior, removes invalid elements via iterator, and emits a class/index diagnostic.

Patch: `ItemManager_IMJ5_v2_GroundLoot_LoadGuard_Combined_Hotfix.zip`; SHA-256 `f6488299912380feeb9f4cfa51f142831b8f0b6cda8849e3a379f41bb4c8fb97`. Static validation PASS; no assembler/APK/runtime testing. Root cause of unexpected serialized class remains open.
