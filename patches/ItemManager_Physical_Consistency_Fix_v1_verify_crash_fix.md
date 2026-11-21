# ItemManager Physical Consistency Fix v1 — VerifyError correction

**Status:** user-reported build/install and runtime confirmation on 2026-11-21; exact payload is byte-integrated in the current 2026-11-21 20:35 `smali.zip`.  
**Patch ZIP SHA-256:** `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`  
**Preparation source:** `smali.zip`, SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`.  
**Payload:** one replacement file, `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali`.  
**Payload SHA-256:** `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`.

## Problem

The previous build crashed with a verifier error in `HeroEquipmentItemBridge.onEquip(CharacterInventory, int, int[])`: at offset `0x52`, `v1` was typed as Integer but consumed as `java.lang.Object`.

## Change

The one-file replacement corrects register allocation and typed argument staging, uses the pre-mutation equipment snapshot to identify the displaced item, reads the new item from the actual target slot, and routes the identity update through the validated cross-owner swap. The unequip path transfers the record from the actual equipment owner to the Hero backpack. Hero-only owner binding and removal cleanup remain guarded by the real player-inventory identity.

## Validation

- Patch ZIP integrity: passed.
- Patch contains exactly one Smali file.
- User supplied the subsequent `item_manager_debug_4.txt` (2026-11-21; SHA-256 `29d74091054e7699ba46c844c455dce390df3e98021f66ec45d43e0892557934`).
- The log records 25 completed ItemManager operations and no verifier/exception/crash markers.
- Operation 25 confirms the physical-item/ItemRecord reconciliation path and ends with `EQUIP_COMMITTED`.
- The project owner reports that the patch built/installed and the tested game scenarios work.

The historical 2026-11-17 F-012/F-017 file named `item_manager_debug_4.txt` is a different upload. Do not conflate the two logs.

## Installation and compatibility

The 15:58 preparation archive contained the pre-patch file. The later 20:35 `smali.zip` was verified to contain this exact payload byte-for-byte. The patch is already integrated in the current source; do not apply it again. Older source archives still require the patch if they are used as the build base.

## Remaining ItemManager work

The new log also shows inactive Grissenda/Amarisa owner records being skipped by persistence capture when no physical slot is available. Their legitimacy is unresolved. Keep this separate from the VerifyError fix and do not add blanket cleanup. See [the audit journal](../docs/audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md).


## Current source integration — 2026-11-21 20:35

The newly supplied `smali.zip` has SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`, size 5,645,526 bytes, 4,943 ZIP entries and 4,726 Smali files; ZIP CRC passed. Its `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` is 17,389 bytes and SHA-256 `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`, exactly matching this patch payload. The patch is therefore **integrated / exact match** in the current source. Do not reapply it.

The same archive includes separate ItemManager changes in `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager`, plus the new `ItemManagerPhysicalResolver`. Those changes are not part of this one-file patch and require separate review. Exact archive delta is recorded in the [source baseline matrix](../docs/SOURCE_BASELINE_MATRIX.md).


## Owner confirmation of cumulative integration — 2026-11-21

The project owner confirms that this VerifyError fix and the related ItemManager changes represented in the current cumulative source were tested in the preceding project conversations. The latest `smali.zip` contains this patch payload byte-for-byte. The additional current-source changes in `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager` and `ItemManagerPhysicalResolver` belong to the surrounding patch sequence and were also validated in those conversations; they are not part of this one-file ZIP. Do not reapply this patch or reopen those completed tests without new regression evidence.


## Owner confirmation of cumulative integration — 2026-11-21

The project owner confirms that this VerifyError fix and the related ItemManager changes represented in the current cumulative source were tested in the preceding project conversations. The latest `smali.zip` contains this patch payload byte-for-byte. The additional current-source changes in `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager` and `ItemManagerPhysicalResolver` belong to the surrounding patch sequence and were also validated in those conversations; they are not part of this one-file ZIP. Do not reapply this patch or reopen those completed tests without new regression evidence.


## Superseding note — inactive companion persistence follow-up (2026-11-21)

The earlier note describing inactive Grissenda/Amarisa records as an unresolved follow-up predates the project owner's clarification. The owner confirms the related ItemManager changes and their effects were tested in the preceding project conversations. The proposed duplicate save/reload test is therefore not a pending task. The current cumulative source is accepted; investigate this area again only if new regression evidence appears.
