# ItemManager physical consistency and HeroEquipmentItemBridge VerifyError — 2026-11-21

**Date:** 2026-11-21  
**Runtime evidence:** newly uploaded `item_manager_debug_4.txt` (726,831 bytes; SHA-256 `29d74091054e7699ba46c844c455dce390df3e98021f66ec45d43e0892557934`).  
**Important filename distinction:** this is not the historical `item_manager_debug_4.txt` from 2026-11-17 used for F-012/F-017. The two uploads have different content and hashes.  
**Source archive inspected:** `smali(20261121-155808).zip`, 5,642,710 bytes, 4,942 ZIP entries, 4,725 Smali files, ZIP CRC passed; SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`.  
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
