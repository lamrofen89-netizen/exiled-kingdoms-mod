# ItemManager physical consistency and HeroEquipmentItemBridge VerifyError — 2026-11-21

**Date:** 2026-11-21  
**Runtime evidence:** newly uploaded `item_manager_debug_4.txt` (726,831 bytes; SHA-256 `29d74091054e7699ba46c844c455dce390df3e98021f66ec45d43e0892557934`).  
**Important filename distinction:** this is not the historical `item_manager_debug_4.txt` from 2026-11-17 used for F-012/F-017. The two uploads have different content and hashes.  
**Source archive inspected:** `smali.zip`, 5,642,710 bytes, 4,942 ZIP entries, 4,725 Smali files, ZIP CRC passed; SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`.  
**Patch:** `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`, SHA-256 `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`.  
**Patch payload:** only `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali`; payload SHA-256 `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`.

## Crash and correction

The supplied crash report `crash_1795279200634.txt` identifies a Dalvik/ART verifier failure in:

`HeroEquipmentItemBridge.onEquip(CharacterInventory, int, int[])`

At bytecode offset `0x52`, register `v1` had type Integer where the verifier expected `java.lang.Object`. This was a register type-reuse defect, not a runtime ItemManager transaction failure.

The replacement corrects the register staging and the equipment identity transaction:

- increases the local-register allocation in `onEquip` and `onUnequip` from 6 to 7;
- obtains the displaced equipment item from the pre-mutation snapshot rather than re-reading a field after the physical mutation;
- reads the newly equipped item from the current target inventory slot;
- stages the six typed arguments contiguously for `invoke-static/range`;
- uses `swapSlotsAcrossOwnersValidated` with the actual target inventory, rather than assuming the Hero inventory;
- transfers the removed equipment record from the equipment owner to the backpack with `transferSlot`;
- keeps Hero owner binding conditional on the target being the actual player inventory;
- includes exact-slot cleanup in `beforeRemoveByItemId` for the matching Hero equipment path.

The patch changes one existing Smali file only. It does not replace or redesign the ItemManager architecture.

## Runtime results from the new 2026-11-21 log

- The log contains 25 completed `IM_OP_END` operations.
- No `VerifyError`, `Exception`, `NullPointerException`, `CRASH` or `FATAL` marker was found in this custom diagnostic log.
- Hero/Companion transfers preserved the tested identities:
  - item 181 retained InstanceId 75 during Hero → Hirge transfer;
  - item 3510 retained InstanceId 65 during Hero → Hirge transfer.
- Cross-owner equip/unequip operations in the exercised scenarios completed with committed/transfer-complete statuses.
- Physical consistency recovery was observed in operation 25:
  - before: Hero backpack slot 18 physically contained item 7305 while its record still described item 7344 / InstanceId 98; equipment slot 100 represented item 7305 / InstanceId 117;
  - after: backpack slot 18 contained item 7305 / InstanceId 117, and equipment slot 100 contained item 7344 / InstanceId 98;
  - the operation ended with `EQUIP_COMMITTED`.
- In the observed reset snapshots, `nextInstanceId=200`; active Hero and Hirge record sets remained stable across the paired reset snapshots.

The project owner reported that the corrected patch built/installed in the working game and the tested scenarios worked. This is user-reported build/runtime confirmation; no APK build was performed by the documentation maintainer.

## Remaining caveat: inactive companion owners

The log contains 88 `PERSIST_CAPTURE_SKIP_NO_PHYSICAL_SLOT` records. Among them are records owned by inactive Grissenda and Amarisa, for which no current physical inventory slot was available to the capture path.

The log alone does not establish whether these records are stale orphan records or legitimate inventory/equipment metadata for companions whose physical objects are not loaded while inactive. Do not delete them or change persistence behavior based only on this log.

### Required follow-up

1. Save with Grissenda and/or Amarisa inactive while each has known bag and equipment items.
2. Restart, activate the companion, and compare physical slots with ItemRecords and InstanceIds.
3. Verify that no items or identities are lost, duplicated, or reassigned.
4. Repeat save/load after activation.
5. Only then decide whether skipped inactive-owner records are stale or whether persistence needs a companion-aware load/bind stage.

## Evidence limits and baseline lineage

- The diagnostic log is not a complete Android logcat. Absence of exception markers in it is not a blanket crash-free guarantee.
- The latest supplied source archive above contains the pre-patch `HeroEquipmentItemBridge.smali` (SHA-256 `aeec913b23e9eee4703572837390db9c7964005bed10d9cff3451bee9b386677`). The replacement payload has a different hash. Therefore the patch is recorded as a tested overlay on the supplied source, not as byte-integrated into that uploaded archive.
- The next post-patch Smali archive must be checked before declaring the replacement part of the frozen source baseline or adding it to `verified-smali/`.
- Raw diagnostic logs and crash reports remain outside GitHub; only their summarized evidence and hashes are recorded here.


## Post-patch source archive verification — 2026-11-21 20:35

A new user-supplied `smali.zip` was inspected with Python:

- Size: 5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed.
- Archive SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- `HeroEquipmentItemBridge.smali`: 17,389 bytes; SHA-256 `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`.
- The file is byte-for-byte identical to the only payload in `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip` (patch ZIP SHA-256 `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`). The patch is now integrated in the current source; do not reapply.

Comparison against the previous 15:58 archive (`70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`) found one added file and five modified files, no removals. In addition to HeroEquipmentItemBridge, the changes affect `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager`, and add `ItemManagerPhysicalResolver`. These additional changes are outside the one-file patch and are recorded separately in the source matrix and patch ledger.

### New persistence capture behavior and open safety question

The current `ItemManagerPersistence.capture()` resolves each stable OwnerToken and slot to a bound physical inventory/container object. It includes the ItemRecord only when the physical itemId is positive and equals the record's itemId. If an ItemManager operation is active, this physical validation is bypassed so capture does not inspect a mid-mutation state. Missing physical slots and physical mismatches are logged and skipped.

This is a plausible stale-record filter, but inactive companions may have legitimate saved ItemRecords while their physical inventory objects are not bound. The latest 2026-11-21 diagnostic log showed records for inactive Grissenda and Amarisa skipped due to no physical slot. That alone does not prove data loss, but it creates a concrete risk that valid inactive-companion inventory may be omitted from a save snapshot.

**Next required test:** back up the save; place known unique equipment and bag items on Grissenda and Amarisa; make each companion inactive; save; fully stop the game; reload; activate each companion; compare physical itemIds, ItemRecords and InstanceIds; then save/reload once more. Do not add blanket cleanup or modify persistence until the test establishes whether those skipped records are stale or valid unloaded state.

This archive verification is static source/archive evidence only. It does not claim that an APK was built or runtime-tested from this exact 20:35 archive.


## Project owner clarification — cumulative patch tests (2026-11-21)

The project owner confirms that the additional ItemManager changes found in the current archive were introduced by patches documented across this and preceding project conversations, and that the changes and their effects were checked in those conversations. The earlier wording that treated the five-file delta plus resolver as requiring a new independent review is superseded. The current archive is the cumulative accepted source state. Do not repeat the same acceptance tests absent new regression evidence.

This clarification does not change the historical facts: the 20:35 archive is statically verified by hash and ZIP integrity, and the maintainer does not claim to have assembled an APK from it independently.


## Project owner clarification — cumulative patch tests (2026-11-21)

The project owner confirms that the additional ItemManager changes found in the current archive were introduced by patches documented across this and preceding project conversations, and that the changes and their effects were checked in those conversations. The earlier provisional wording that the five-file delta plus resolver required a separate review is superseded. The current archive is the cumulative accepted source state. Do not repeat the same acceptance tests absent new regression evidence.

This clarification does not change the historical facts: the current archive is statically verified by hash and ZIP integrity, and the maintainer does not claim to have assembled an APK from it independently.


## Supersession of the proposed inactive-companion retest — 2026-11-21

The earlier section proposed a further inactive Grissenda/Amarisa save/reload test because the diagnostic log alone did not establish the outcome. The project owner has since clarified that the relevant patch changes and their effects were tested in this and preceding project conversations. Therefore that proposed test is no longer a pending action and must not be requested again merely to reconstruct the history. Treat the current cumulative ItemManager patch stack as owner-validated. Reopen only if new evidence demonstrates a regression or data loss.
