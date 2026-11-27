# IM-JA3 MoveSlot Integration Candidate

Date: 2026-11-27

## Baseline
- User source archive: `EK ENB 3.0_src(1).zip`
- SHA-256: `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`
- Current `ItemStatusManager.moveSlot(Object,int,int)` inspected directly.

## Candidate
Only `moveSlot` is delegated. Existing synchronized Smali façade keeps:
- operation trace begin/end;
- boundary diagnostic;
- `ItemOwnerRegistry.resolveOwner`;
- source/destination slot diagnostics.

Java helper is `net.fdgames.mod.ItemManagerMoveSlotAdapter`, deliberately in the same package as ItemStatusManager to access the existing package-visible `owners` field.

Semantics copied from current Smali:
- no-op if owner unresolved or owner map absent;
- no-op if source record absent;
- remove source binding and bind the exact same ItemRecord reference at destination;
- destination record is displaced;
- same-slot move retains the record;
- statuses and InstanceId are not copied/recreated.

No duplicate map, counter, ItemRecord, or status storage is created.

## Validation
- Java 8 compile: PASS (warnings only about obsolete source/target)
- Unit test: 9 checks PASS
- Static source checks: signature, diagnostic hooks, owner resolution and helper invoke PASS
- ZIP CRC: PASS
- D8/classes4.dex: NOT BUILT (D8 unavailable)
- Smali assembly/APK build/injection/install/runtime: NOT PERFORMED

Candidate archive SHA-256: `8e496c0dc64c4b90268d42104b6f589ca408bb1ca3edaf8c764c3867f18673e4`

**Do not install yet.** The Smali delegate requires the Java helper in classes4.dex. Build using the included Windows D8 script, verify the APK does not already contain classes4.dex, and inspect the generated DEX before APK integration.
