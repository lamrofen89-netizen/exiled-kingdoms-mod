# Hero Grimoire Equip Regression: InstanceId Transaction Core Prototype — 2026-11-29

## Source baseline inspected
- `EK ENB 3.0_src.zip`
- SHA-256: `da7c04f0344751c4c542a480e0626dea2e4b0bbfd378c31d30abff0800cc6854`
- 5,014 ZIP entries; 4,793 Smali files; ZIP CRC PASS.
- Source files inspected: `HeroEquipmentItemBridge.smali`, `HeroItemManagerBridge.smali`, `ItemStatusManager.smali`, `ItemManagerValidatedSwapCore.smali`, `CharacterInventory.smali`.

## Confirmed regression mechanism
Current `HeroEquipmentItemBridge.onEquip()` uses `findChanged()`, which compares the 12 equipment fields by numeric itemId. When the selected pack item and target equipment item have the same itemId but distinct ItemRecord/InstanceId, vanilla physical equip can exchange the instances while the numeric fields remain equal. `findChanged()` returns -1, so ItemManager swap is skipped.

Current log batch corroborates a no-change detection case: source and target physical IDs are both 502, bridge's changed-slot detection does not enter the IMJ4 transaction path. This does not establish that the Java validated-swap mutation itself is defective.

## Companion comparison
Companion gear logic is explicit-slot transaction flow: it already knows source bag slot and destination gear slot, performs physical exchange, then calls ItemManager using those slot coordinates. It does not depend on a post-hoc numeric itemId diff to discover the transaction.

## Vanilla Hero destination routing
The exact `CharacterInventory.a(I)Z` branch establishes target slot before mutation:
- weapon/mainhand: UI sheet index 6
- head 0, body 1, hands 2, legs 3, feet 4
- shield/offhand 7
- ring: index 5 when ring1 empty; index 10 when ring1 occupied and ring2 empty; otherwise index 5
- cloak 8, necklace 9, belt 11

The target must be captured from the vanilla branch (or resolved from source item type plus pre-equip snapshot). Do not infer it after equip from itemId equality. Canonical ItemManager mapping is verified against `HeroItemManagerBridge.sheetIndexToSlotCode()`; equipment slots use code +100.

## Java prototype
Artifact: `HeroEquip_InstanceId_JavaCore_Prototype_v1.zip`
SHA-256: `ee9093ecae5ce27aa6f3f431b626ba221d51c99bef3af74ab3bfdb26ee327934`.

Prototype provides:
- deterministic target resolver from stable bridge type codes and pre-equip snapshot, including ring selection, plus captured sheet-index to canonical slot conversion;
- validated transaction core using explicit source/destination slots;
- source/destination IID preconditions, validated facade swap, and IID postcondition checks;
- runtime entry-point source using inspected `ItemStatusManager.getInstanceIdIfExists(Object,int,int)` and `swapSlotsAcrossOwnersValidated(Object,int,int,Object,int,int)` signatures.

Java compile/test: **PASS 30 assertions**, including duplicate itemIds with different IIDs, occupied and empty destinations, source/destination mismatch rejection, missing destination records, runtime facade contract using a test stand-in, and exact destination routing/ring cases.

## Integration design
- Smali remains a narrow adapter: capture source itemId and exact target sheet index from the vanilla equip branch, bind owners, map target index to canonical ItemManager slot, and invoke Java Core.
- Java Core commits ItemManager transaction by explicit slot coordinates and validates IID pre/post.
- Keep vanilla physical equip unchanged.
- Do not change Transfer Core or validated swap mutation.
- Preserve current fallback reconciliation/diagnostics if source record is absent; behavior needs explicit design before integration.

## Not done
- Prototype only. No production Smali hook/helper translated or integrated.
- Java runtime method compiled against a test facade stand-in matching the inspected signatures, not the actual game classes.
- Automated Java-to-Smali workflow remains unestablished; D8 remains rejected.
- No APK build/install/runtime test. User testing is required after a static-validated patch.

## Next
1. Implement exact target-index capture in `CharacterInventory.a(I)Z` from its existing branches, without changing physical equip semantics.
2. Replace post-hoc `findChanged(itemId)` gate in Hero bridge with explicit source/destination transaction context.
3. Translate Java Core into Smali under the current workflow; verify descriptors, register bounds, branches, and invoke forms with Python/static checks.
4. Prepare ZIP containing only changed/new Smali and documentation.

## Smali integration candidate — static checkpoint

Candidate archive: `HeroEquip_InstanceId_JavaCore_Smali_Candidate_v1.zip`, SHA-256 `1bfabc871db921e933399198dfcea6eb4130f4f153344c01af32f9eb21831151`.
Only three Smali files are included:
- `CharacterInventory.smali`: captures original source itemId and exact target sheet index from the vanilla equip branches; no physical equip mutation changed.
- `HeroEquipmentItemBridge.smali`: replaces the post-hoc `findChanged(itemId)` equip gate with an explicit source/destination transaction; emits `HERO_EQUIP_JAVA_RESULT`.
- new `smali_classes2/net/fdgames/mod/HeroEquipTransactionCore.smali`: canonical slot mapping, source/destination IID prechecks, existing validated swap call, and IID postcondition checks.

Python static validation: PASS — local register bounds, conditional/35c high-register limits, branch/switch labels, hook/helper descriptors, and canonical slot mapping. Java prototype tests: **30 assertions PASS**. Candidate ZIP CRC PASS.

No Smali assembler or Apktool M build was available here; no APK build, install, or runtime test. Candidate is not runtime-confirmed. D8 remains rejected.

Target test after user build: identical-itemId equip into occupied slot; empty slot; ring1 empty, ring2 empty with ring1 occupied, both rings occupied; inspect `HERO_EQUIP_JAVA_RESULT=0` and IID movement.


## Smali const literal assembler correction — 2026-11-29
The first candidate failed Apktool M smali assembly because equipment sheet-index literals 8 and 9 were encoded with `const/4`, whose signed 4-bit literal range is -8..7. Corrected both to `const/16`. Corrected candidate SHA-256 `1bfabc871db921e933399198dfcea6eb4130f4f153344c01af32f9eb21831151`; ZIP CRC PASS; Python scan reports no out-of-range `const/4` literals. This is a static correction only; user rebuild/runtime remains pending.


## Runtime acceptance — 2026-11-29

User reports the corrected ConstFix3 build works in game. Hero Grimoire equip selection and equipment exchange are now functioning, confirming the duplicate-itemId regression is resolved in the tested scenario. This is user-reported runtime confirmation; do not infer untested ring routing or all equipment edge cases.

Accepted artifact: `HeroEquip_InstanceId_JavaCore_Smali_Candidate_v1_ConstFix3.zip`, SHA-256 `9fe7c94112c6652ae628f6567c386bc7eda3d73f80ceba12b820841b59086155`. Apktool M build and in-game test succeeded per user report. ConstFix3 is the accepted tested artifact; ConstFix4 was subsequently uploaded but has not been inspected in this checkpoint.

## Migration milestone and next module

This is the first user-confirmed runtime success for the project's Java-Core + thin Smali integration approach. Java logic is separately testable; the integration is manually represented in Smali. D8 remains rejected and no automated Java-to-Smali conversion is claimed.

Next migration candidate: `ItemManagerValidatedSwapCore` mutation logic. A Java prototype previously passed 14 assertions. Migrate the mutation body only, behind the existing synchronized facade, preserving signatures, locking, owner resolution, diagnostics, the existing owners map, exact ItemRecord references, and Transfer Core as a no-touch boundary. See `JAVA_CORE_MIGRATION_MILESTONE_HERO_EQUIP_AND_NEXT_MODULE_2026-11-29.md` for the plan. Fresh baseline/prototype review is required before preparing the next patch.
