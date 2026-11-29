# IMJ4 ValidatedSwapCore Revalidation and Next SwapSlot Java-Core Candidate — 2026-11-29

## Baseline

Current user archive: `EK ENB 3.0_src.zip`
SHA-256: `846828400fb4e9bb4f3bc653c154461b3fd0190747306534142479844e701e49`
5,016 entries, ZIP CRC PASS.

## Correction to migration plan

The validated swap mutation helper is already present in the current baseline as `ItemManagerValidatedSwapCore.smali`. The synchronized `ItemStatusManager.swapSlotsAcrossOwnersValidated` facade resolves owner tokens, logs pre/post state, and calls this helper. Therefore the previously prepared IMJ4 v5 candidate is not a new migration: its helper is byte-identical to the helper in the current baseline, and its facade rewrite removes several current diagnostic records. **Do not install v5** for this migration.

The baseline already contains the Java-prototype-equivalent mutation behavior. The user logs `item_manager_debug_4.txt` and `item_manager_debug_6.txt` show 12 IMJ4 calls total; all have no mismatch/invalid-owner flags. Results were flags 1 (source record matched, empty destination) or 3 (both records matched), including occupied/occupied and occupied/empty cases. This is runtime evidence for the existing helper path, not acceptance of the old v5 patch.

## Java revalidation

A standalone expanded test harness was run against the prototype-equivalent implementation: **21 checks PASS**. It covers both valid records, stale source, stale destination, both stale, both empty, source-only, destination-only, same-owner swap, same-slot stability including conflicting expected IDs, null source/destination, and exact record/reference payload preservation.

## Next migration: unvalidated same-owner SwapSlot adapter

Current call chain, verified in baseline:
- `ItemStatusManager.swapSlots(Object,II)` synchronized facade
- `ItemManagerSwapSlotAdapter.swapSlotRecords(Object,II)` wrapper
- `ItemStatusManager.swapAdapterSlotRecords(Object,II)` synchronized adapter facade
- `ItemManagerSwapSlotAdapter.swapSlotRecordsCore(Object,II)` mutation body

The mutation body operates on the existing owner map, reads both slot record references before mutation, writes/removes the opposite slot, and preserves exact ItemRecord references. No owner map is created. This is a narrow operation and can be moved to a standalone helper without changing callers or synchronization.

## Candidate patch

`IMJ4_SwapSlot_JavaCore_TypeB_v1.zip`
SHA-256: `00dad0baf199e5d5dccb31cd3f755b393e70e089ba4b502233cc5f5a1b9623f0`

Only two Smali files plus README:
- `smali_classes2/net/fdgames/mod/ItemManagerSwapSlotAdapter.smali`: core method delegates to the new helper.
- `smali_classes2/net/fdgames/mod/ItemManagerSwapSlotCore.smali`: new helper performs existing-map slot swap.

Java standalone compile and tests: **10 checks PASS**. Tests cover occupied/occupied, occupied/empty both directions, empty/empty, missing map, null owner, same-slot occupied/empty, exact record/status object preservation, and cleanup of the destination key when source is empty.

Python static checks: method/signature uniqueness, helper invoke, branch labels, register bounds, invoke argument register limits, ZIP CRC, and patch file scope PASS. The helper uses only v0–v4 and p0–p2.

No Apktool M assembly, APK build, install, or runtime test has been performed. User-side gate remains required.

## Next tests

After Apktool M build:
1. Reorder/swap two occupied slots and confirm exact Forge status/InstanceId moves with the item.
2. Occupied ↔ empty slot in both directions.
3. Empty ↔ empty.
4. Same slot selected twice.
5. Confirm no stale records/duplicate identities and no regression in Hero/Companion Grimoire, quickbar and exchange.
