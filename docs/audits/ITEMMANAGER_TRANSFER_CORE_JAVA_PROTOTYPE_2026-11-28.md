# ItemManager Transfer Core Java Prototype — 2026-11-28

## Exact current source baseline

User-provided archive: `EK ENB 3.0_src.zip`
- SHA-256: `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`
- 5,011 ZIP entries; CRC PASS.
- Roots include `smali/` and `smali_classes2/`; 24 entries in classes2 Smali tree.
- No Java sources present in the uploaded archive.

This baseline supersedes the previous Ground Loot source hash for the migration continuation. It includes the Ground Loot Persistence v2 runtime-confirmed transition fix, per user confirmation.

## Migration target

The first transaction primitive selected for Java extraction is the strict validated record transfer:

`ItemStatusManager.transferSlotIfMatches(Object source, int sourceSlot, int expectedItemId, Object destination, int destinationSlot): boolean`

The current Smali method is static synchronized and performs:
1. Resolve source and destination Owner tokens through ItemOwnerRegistry.
2. Reject null tokens.
3. Require source owner map and source ItemRecord.
4. Verify source record.itemId == expected itemId.
5. Create destination owner map if absent.
6. Reject destination record already tracking expected itemId.
7. If destination record conflicts, replace it only when physical resolver confirms expected itemId in the destination slot.
8. Move the exact same ItemRecord reference from source slot to destination slot.
9. Preserve source record on all failure paths.

The core does not create InstanceId, clone records, or copy statuses.

## Current caller routes scanned in this source

Direct callers of `transferSlotIfMatches` found by Python source scan:
- GroundLootBridge
- GroundLootPickupBridge
- CompanionBagTransferBridge
- HeroToCompanionTransferBridge
- ContainerItemIdentityTransfer
- ContainerToHeroTransferBridge
- TakeAllIdentityTransfer
- LostInventoryIdentityBridge (4 call sites)
- DropIdentityDiagnostic (diagnostic caller)

No other direct call sites were found in this archive scan.

## Source-only Java prototype

Artifact:
`ItemManagerTransferCore_JavaPrototype_20261128.zip`
SHA-256: `b6ab94e5a0b209638e35900619880aa90e66b341427199055bbef39854ec9228`

Prototype Java core receives the canonical WeakHashMap and already-resolved owner tokens. Owner resolution, physical probe, logging, and the synchronized Manager lock remain caller responsibilities. The Smali facade is not modified yet.

Test result: **13 assertions PASS** using a minimal ItemStatusManager test stub:
- success moves exact reference;
- missing source record;
- source itemId mismatch;
- destination already tracking expected item;
- destination conflict with unknown physical state;
- destination conflict proven stale by physical expected item;
- null source/destination owner;
- missing source map;
- failure preservation of source/destination records.

## Integration caution

This is a source prototype only. It does not yet prove Java-to-DEX compatibility with the real Smali classes or Android build toolchain. Do not replace the existing Smali method until:
1. compile against verified descriptors/stubs;
2. D8 emits classes2.dex with expected package/class;
3. exact facade call is inserted and lock/diagnostic routes are preserved;
4. static field/method resolution and register checks pass;
5. user builds APK and performs focused runtime transfer tests.

## Next

The next bounded task is to prepare a D8 integration candidate for this one primitive only: add the Java core into classes2, replace the mutation body inside the existing synchronized Smali facade with a call to the core, keep Owner resolution and diagnostics in Smali, then statically compare all success/failure semantics and build-gate the changed dex. No broad transaction rewrites yet.


## Integration preflight update — 2026-11-28

Exact baseline re-opened: SHA-256 `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`, 5,011 entries, CRC PASS. Prototype archive hash revalidated; source extracted and javac compiled; tests rerun: `PASS 13 assertions`.

Real Smali descriptors confirmed: package-visible static `ItemStatusManager.owners: WeakHashMap`; inner `ItemRecord.itemId:I`, `instanceId:J`, `statuses:HashMap`; `ItemManagerPhysicalResolver.getPhysicalItemId(Object,int):I`. Existing facade is `public static synchronized transferSlotIfMatches(Object,int,int,Object,int):boolean`, so the existing Manager monitor can remain around the Java core call.

**Toolchain blocker:** no `d8`, `dx`, or `r8.jar` was found in PATH or searched common system locations. No DEX was generated; no Smali integration edit was made. Therefore this is preflight only, not an integration candidate or installable patch. The next gate is to obtain/use D8, compile against exact descriptors, then validate DEX/class/member resolution and lock/diagnostic/success/failure semantics before creating a changed-only patch.
