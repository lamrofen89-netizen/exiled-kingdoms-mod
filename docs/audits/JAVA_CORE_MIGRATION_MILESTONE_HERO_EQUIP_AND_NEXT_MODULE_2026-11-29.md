# Java-Core Migration Milestone: Hero Equip Runtime Acceptance and Next Module Plan — 2026-11-29

## Accepted milestone

The user reports the Hero Equip patch works in game after the ConstFix3 build. The original regression was caused by post-hoc numeric itemId change detection: physical equip could swap distinct instances of the same numeric itemId while the snapshot diff remained unchanged.

The accepted implementation:
- Captures exact source backpack slot and target equipment sheet index from vanilla equip routing.
- Leaves vanilla physical equip operation unchanged.
- Uses explicit source/destination slot context in the bridge.
- Java-Core transaction logic checks source/destination InstanceId preconditions, calls the existing validated ItemManager swap facade, and checks postconditions.
- Smali hooks/helper remain the integration layer; the logic is separately tested in Java and represented as Smali under the existing `smali_classes2` root.
- User confirms actual game behavior works. Do not overstate untested ring/edge cases unless separately reported.

## Accepted patch artifact

`HeroEquip_InstanceId_JavaCore_Smali_Candidate_v1_ConstFix3.zip`

SHA-256: `9fe7c94112c6652ae628f6567c386bc7eda3d73f80ceba12b820841b59086155`

Patch contents are the targeted CharacterInventory hook, Hero bridge, and new HeroEquipTransactionCore helper. Apktool M assembly and user runtime testing succeeded according to user report.

ConstFix3 fixed high-parameter move encoding in the helper. A later ConstFix4 upload exists but was not inspected here and is not the accepted tested artifact.

## Current baseline inspected

Uploaded `EK ENB 3.0_src.zip`:
- SHA-256: `846828400fb4e9bb4f3bc653c154461b3fd0190747306534142479844e701e49`
- 5,016 ZIP entries.
- 4,791 Smali files: 4,765 in `smali/`, 26 in `smali_classes2/`.
- ZIP CRC: PASS.

## Migration approach now proven

Separate Java source/test Core is developed and tested; implementation is integrated manually as Smali in the existing DEX roots. Original game logic is preserved with narrow hooks. D8 is not part of the workflow. This is a successful integration pattern, not proof of an automated Java-to-Smali compiler.

## Next module: ItemManagerValidatedSwapCore

### Why this module
- It is a central mutation operation used by validated swaps and is already represented by a helper in the current source.
- A Java prototype exists and previously passed **14 assertions**.
- Hero Equip now depends on the existing validated-swap facade, so this module is a natural next migration seam.
- It is narrower than migrating the entire ItemStatusManager and avoids changing Transfer Core.

### Scope
Migrate the mutation body of `ItemManagerValidatedSwapCore.swapValidated(...)` to a separately tested Java Core, then manually integrate the equivalent Smali behind the existing synchronized facade.

Keep unchanged at first:
- Public facade method signatures and return/status semantics.
- Synchronization/lock ownership in ItemStatusManager.
- Owner resolution and diagnostics/logging in the facade.
- Existing `owners` WeakHashMap; no duplicate map.
- Existing ItemRecord instances and InstanceIds; no recreation/copying.
- Transfer Core.
- Vanilla physical item movement.

### Exact invariants to verify against baseline
1. Source/destination owner validation and same-owner behavior.
2. Map creation and exact slot lookup semantics.
3. Source/destination records are validated by itemId before rebind.
4. Stale/mismatched records are not rebound.
5. Mutation order: snapshot both references, remove both old keys, rebind only validated records.
6. Empty source/destination slots and same owner/same slot edge cases.
7. Return bitmask semantics (valid source, valid destination, source mismatch, destination mismatch, invalid owner).
8. ItemRecord references and statuses are preserved exactly; no InstanceId increment or status recreation.
9. Logging and synchronization stay in the original facade unless a separate reviewed change is approved.

### Work sequence
1. Re-open current baseline and the Java prototype/test archive; verify exact method signature and facade contract.
2. Audit edge cases against the current Smali helper and ItemStatusManager call path.
3. Run Java compile and deterministic tests, expand tests for any uncovered cases.
4. Implement the narrow Smali helper/delegate integration, avoiding unrelated ItemManager edits.
5. Python static validation: registers, invoke formats, labels, descriptors, method balance, literal encoding, archive CRC, and patch file scope.
6. Deliver a Type B ZIP with only changed/new files and README.
7. User performs Apktool M assembly and in-game tests. Test occupied/empty source/destination, same owner and cross-owner, stale itemId records, duplicate itemIds with distinct InstanceIds, status preservation, and regressions in Hero/Companion Grimoire and exchange.
8. On user confirmation, update the accepted checkpoint and cold-start docs.

## Not done for the next module
No new ItemManagerValidatedSwapCore migration patch was prepared in this checkpoint. Prototype and baseline need fresh inspection before code changes. No build/runtime claim for this next module.
