# ItemManager Java Migration — DTO/Facade Compatibility Boundary

**Audit date:** 2026-11-27  
**Source archive:** `EK ENB 3.0_src(1).zip`  
**SHA-256:** `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`  
**Source inspection:** Python extraction from supplied archive. No APK build, Smali assembly, installation or runtime test was performed.

## Executive decision

**Do not replace `ItemStatusManager`, `ItemRecord`, or `ItemStatus` with the IM-J1 prototype yet.** The current API and DTOs are a compatibility surface used by many classes. Lowest-risk boundary:

1. Keep existing Smali `ItemStatusManager` as public compatibility façade initially.
2. Keep nested `ItemRecord` and `ItemStatus` descriptors and fields intact.
3. Introduce Java behind a narrow adapter/core boundary. Avoid a second state store: Java must operate on existing owner/slot records or exact existing record references.
4. Migrate incrementally, method-by-method, while external callers continue invoking established façade signatures.
5. Treat persistence as a separate checkpoint and retain current v1 capture/restore semantics.

This is an integration design recommendation, not a claim the Java core is wired in.

## 1. DTO contracts verified

### `ItemStatusManager$ItemRecord`
Descriptor: `Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- Class `final`, superclass Object
- Constructor `<init>(IJ)V`
- `public final itemId:I`
- `public final instanceId:J`
- `public final statuses:Ljava/util/HashMap;`
- Constructor initializes statuses to a new HashMap.

Preserve these descriptors and constructor through initial integration.

### `ItemStatusManager$ItemStatus`
Descriptor: `Lnet/fdgames/mod/ItemStatusManager$ItemStatus;`
- Class `final`, superclass Object
- Constructors `<init>()V` and `<init>(JJ)V`
- `public value:J`
- `public expiresAt:J`

The no-argument constructor is required by `Helpers.Json.newInstance(Class)` restoration. Do not remove it.

## 2. Manager state exposed outside the class

Static fields:
- `owners:Ljava/util/WeakHashMap;` (package/default access)
- `nextInstanceId:J` (package/default access)

Source-wide census:
| Field | References | Smali files |
|---|---:|---:|
| owners | 23 | 6 |
| nextInstanceId | 8 | 3 |

Consumers include persistence, owner migration, lifecycle diagnostics and trace diagnostics. Do not privatize, rename or replace with a second Java map/counter during drop-in migration.

## 3. Current Manager API surface

Keep signatures stable during first integration unless callers are deliberately migrated and verified:
- `getInstanceIdIfExists(Object,int,int):long`
- `getRecordIfExists(Object,int,int):ItemRecord`
- `getRecordAtSlot(Object,int):ItemRecord`
- `getInstanceId(Object,int,int):long`
- `setStatus(Object,int,int,String,long,long):void`
- `hasStatus(Object,int,int,String):boolean`
- `isStatusActive(Object,int,int,String,long):boolean`
- `getStatusValue(Object,int,int,String):long`
- `getStatusExpiry(Object,int,int,String):long`
- `removeStatus(Object,int,int,String):void`
- `clearSlot(Object,int):void`
- `clearOwner(Object):void`
- `swapSlots(Object,int,int):void`
- `moveSlot(Object,int,int):void`
- `swapSlotsAcrossOwners(Object,int,Object,int):void`
- `swapSlotsAcrossOwnersValidated(Object,int,int,Object,int,int):void`
- `transferSlot(Object,int,Object,int):void`
- `resetForNewGame():void`
- `transferSlotIfMatches(Object,int,int,Object,int):boolean`
- `isStackableItem(int):boolean`
- `isIdentityExcluded(int):boolean`
- `isKnownItem(int):boolean`
- `isEquipmentItem(int):boolean`
- `shouldSkipInstanceId(int):boolean`

Private `getRecord(Object,int,int,boolean)` remains internally central; avoid competing implementations.

## 4. External call counts

| Method | External references |
|---|---:|
| clearSlot | 75 |
| getInstanceId | 16 |
| shouldSkipInstanceId | 14 |
| transferSlotIfMatches | 12 |
| getRecordAtSlot | 11 |
| getInstanceIdIfExists | 9 |
| moveSlot | 8 |
| swapSlots | 6 |
| getRecordIfExists | 5 |
| transferSlot | 3 |
| getStatusValue | 3 |
| setStatus | 2 |
| swapSlotsAcrossOwnersValidated | 1 |
| resetForNewGame | 1 |

This favors a stable façade rather than changing many callers simultaneously.

## 5. DTO consumer census

| Field | References | Files |
|---|---:|---:|
| ItemRecord.itemId | 20 | 7 |
| ItemRecord.instanceId | 9 | 7 |
| ItemRecord.statuses | 11 | 5 |
| ItemStatus.value | 4 | 4 |
| ItemStatus.expiresAt | 5 | 4 |

Consumers include persistence, physical audit, lost-inventory identity bridge, trace/lifecycle diagnostics, debug logger and container-window diagnostics. DTO replacement is not a local edit.

## 6. Recommended migration

### Phase A — compatibility adapter design (next)
- Keep Smali DTOs and Manager state fields.
- Java adapter/core receives existing state or works through a narrow bridge returning exact DTO references.
- No duplicate owners WeakHashMap and no independent InstanceId counter.
- Keep synchronization at Manager boundary until locking is audited.
- Prototype tests do not establish DEX integration.

### Phase B — first low-risk method
Select a self-contained method after side-effect review; implement behind the existing wrapper and compare behavior with current Smali.

### Phase C — stateful mutation
Move record mutations only after tests prove record-reference identity, status map/object preservation, owner resolution, stale-record handling and source/destination validation.

### Phase D — persistence
Port capture/restore only after adapter stability. Preserve v1 owner token resolution, physical-slot filtering, eligibility/positive-ID checks, status-copy restore, ID-counter recomputation, and null/unknown-version behavior.

## 7. No-go until adapter is proven
- Do not put IM-J1 prototype ZIP into `smali_classes2`.
- Do not replace Manager or nested DTO classes.
- Do not rename/privatize `owners` or `nextInstanceId`.
- Do not create a second identity map or InstanceId sequence.
- Do not change persistence version/format.
- Do not claim APK integration or runtime behavior.

## 8. Validation
- ZIP CRC: PASS
- DTO descriptors/fields/constructors extracted: PASS
- Manager signatures enumerated: PASS
- External field/method refs enumerated: PASS
- Java integration: NOT IMPLEMENTED
- DEX/Smali assembly: NOT TESTED
- APK build/install/runtime: NOT TESTED

## Next concrete task
Implement and test the compatibility adapter boundary. IM-J1 remains a reference/test prototype, not a production patch.
