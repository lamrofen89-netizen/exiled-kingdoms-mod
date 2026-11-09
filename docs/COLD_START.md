# Cold-start handoff: Exiled Kingdoms Android mod

Last updated: 2026-11-09 (Europe/Riga).

This file is the entry point for a new ChatGPT conversation. Read it first, then read the linked project documents. The repository contains only the current Android/Smali mod project. Do not introduce Godot or unrelated work.

## Project identity and scope

- Game: Exiled Kingdoms: Enhanced Edition, Android.
- Work level: Smali patching and runtime debugging.
- GitHub: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod
- Default branch: main; repository is private.
- Current focus: ItemManager identity preservation for non-stackable items, especially stackable-ID prevention, companion exchange/equipment, ground pickup, and persistence/rebind.

## Mandatory workflow

1. Inspect the latest user-provided Smali archive before any code change. Compute SHA-256 and compare with the recorded base; never assume the previous archive is still current.
2. Use Python for Smali parsing, edits, archive extraction, diffing, checksums, and ZIP validation.
3. Prefer helper classes and narrow hooks. Keep original classes minimally changed.
4. Verify every class, field, method, and invoke signature against the current archive. Do not invent signatures.
5. Preserve existing game logic and all previously confirmed scenarios.
6. Patch ZIPs contain only new/modified files. Never package the full project.
7. Report static inspection, APK build, and runtime tests separately. Never claim a build/test that was not actually performed.
8. Before ending a long session, update this handoff with confirmed findings, open questions, exact hashes, and next steps.

## Latest source archives

Unpatched input archive:
- Name: `smali.zip`
- Size: 5,573,377 bytes
- SHA-256: `d40da604bc23327ce596fc4bf7c19bcf9272d59902697baf6b4c55975929fb66`
- ZIP entries: 4,903
- Smali files: 4,686
- Uncompressed Smali payload: 35,028,360 bytes

Effective current archive prepared by overlaying the installed v1 guard:
- Name: `smali-current-2026-11-09.zip`
- Size: 5,498,553 bytes
- SHA-256: `aa9e5dfe0270ee2bb88dee6e45ac6325f6661ef0155054ce2c32206ed0a8196f`
- ZIP entries: 4,903
- Smali files: 4,686
- Exactly one path differs from the input archive: `smali/net/fdgames/mod/ItemStatusManager.smali`.
- The patched file SHA-256 is `125824125a033e4b445d7753b8e4ed6c067ce315b36b2293d7618d9b430c992e`.

The effective archive is reconstructed from the supplied base plus the exact v1 patch. It is not a newly decompiled APK. It has been verified byte-for-byte to differ from the base at exactly one path.

## ItemManager invariants

- ItemManager tracks non-stackable items only.
- One individual non-stackable item = one InstanceId; that ID follows the same physical item through transfers.
- Stackable ingredients/resources are tracked by itemId and quantity in the slot and must not receive personal InstanceIds.
- Ground pickup is performed by the hero only. Companions do not pick up ground loot.
- `GroundLootPickupBridge` intentionally handles only non-stackable GROUND_LOOT → hero backpack pickup. Do not broaden it into a universal bridge.
- Companion backpack/equipment owner identity is distinct from HERO:PLAYER.
- Use exact source and destination slots. `Items.i(itemId)` removes the first matching item ID; `Items.j(slot)` is exact-slot removal.
- `Items.a(II)Z` returns boolean, not a slot index.
- For a stackable merge, capture the pre-existing destination stack slot. Do not use empty-slot transfer for a merge.
- `transferSlotIfMatches` requires a matching source record and empty destination status slot; it transfers the existing record.
- `transferSlot` can overwrite destination status and must not be used casually.
- `bindItems` performs owner binding/migration, not record creation.
- `clearOwner` and `clearOwnerType` are not interchangeable.

## Confirmed result: stackable InstanceId guard v1

Patch: `ItemManager_NoStackableInstanceId_guard_patch_v1.zip`
- Patch ZIP SHA-256: `54dffd997a005a250aebbe7e97268e49af479a543c073ec2372ff0aefd78f08e`
- Replaces only `smali/net/fdgames/mod/ItemStatusManager.smali`.
- Central guard in `getRecord(Object;IIZ)ItemRecord` returns null for create-capable calls when itemId <= 0 or the item is stackable. Read-only requests are unchanged.
- Patched file SHA-256: `125824125a033e4b445d7753b8e4ed6c067ce315b36b2293d7618d9b430c992e`.
- User installed the patch and supplied runtime log `item_manager_debug_3.txt`, SHA-256 `6828a3f25931288070c617ce01653f04a2e7baa618d7e1586f0efe03883df740`.

Log findings: CREATE=0; PERSIST_CAPTURE_INCLUDE=130; PERSIST_RESTORE=4; VERIFY_PROBE_OK=6; INV_SWAP=6; SAVE_WRITTEN=2; Exception/FATAL/ERROR=0. Stackable items appeared as NO_RECORD; existing non-stackable IDs remained readable and persisted. Observed slot swaps kept IDs with their items. No explicit TRANSFER or GROUND markers were present, so the full ground route remains unproven.

## Other ItemManager evidence and open paths

- Companion → Hero non-stackable transfer preserved InstanceId in two observed cases: itemId 2502, Companion slot 6 → Hero slot 10, ID 329 → 329; itemId 181, Companion slot 8 → Hero slot 15, ID 35 → 35.
- Drop of non-stackable items from hero and companion backpacks preserved distinct IDs in the observed test.
- Ground Loot TAKE ALL bypassed the single-item GroundLootPickupBridge in an earlier test; batch pickup needs a separate bridge.
- Hero → Companion v1 transferred itemId 2502 with ID 329 preserved. ItemId 151 moved physically but had ID 0 because source slot had no ItemManager record and v1 required an existing record.
- Hero → Companion v2 adds source record creation after checks for non-stackable status, owner types, and exact source slot. It is a static correction only; APK build/runtime test are pending.
- Companion equipment equip/unequip is not runtime-confirmed.
- Sale/internal slot drag-swap, persistence/rebind, MapContainer, and WorldContainer remain audit areas.

## Published helper reference

`verified-smali/CompanionBagTransferBridge.smali` is a helper from the ItemManager v2 Companion → Hero path. It is not a standalone installable patch; hook sites and dependencies are not included in the confirmed-source folder. Do not install this file alone.

## Existing docs to read

1. [Project rules](PROJECT_RULES.md)
2. [Current status](PROJECT_STATUS.md)
3. [ItemManager architecture](ITEM_MANAGER.md)
4. [GitHub maintenance policy](GITHUB_MAINTENANCE.md)
5. [Patch index](../patches/README.md)
6. [Stackable InstanceId guard audit](audits/ITEMMANAGER_NO_STACKABLE_INSTANCEID_GUARD_v1.md)
7. [v2 ItemManager patch notes](../patches/ItemManager_Companion_Sale_SlotMove_patch_v2.md)
8. [Hero → Companion v1 notes](../patches/HeroToCompanion_IdentityTransfer_patch_v1.md)
9. [Hero → Companion v2 notes](../patches/HeroToCompanion_IdentityTransfer_patch_v2.md)
10. [Historical Ground Loot audit v4](archive/GROUND_LOOT_ITEMMANAGER_AUDIT_v4_HISTORICAL.md)

## Reference repositories

Use only as lookup references, not as proof of compatibility:
- Deobfuscation map: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/deobf
- Decompiled logic: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/decompiled

Current Smali always wins over reference repositories and old notes.

## Immediate next tasks

1. Run full non-stackable route: Hero → Companion → Hero → ground → Hero pickup. Confirm the same InstanceId at each step.
2. Save/reload after transfers and verify identity persists.
3. Validate Hero → Companion v2 by build and runtime test, including item with no prior record and failed destination add.
4. Continue static audit of GrimoireGearV5, GrimoireCompanionGearV5, CharacterSheet, CharacterInventory, and NPCBagLootable.
5. Determine a safe companion equipment bridge with explicit companion owner context.
6. Separately implement/audit Ground Loot TAKE ALL batch transfer.
7. Audit sale, internal drag/swap, persistence/rebind, MapContainer, and WorldContainer.

## GitHub repository maintenance

Routine maintenance is delegated to ChatGPT. Follow [GITHUB_MAINTENANCE.md](GITHUB_MAINTENANCE.md). The owner explicitly authorized publication of the complete current Smali source tree to this private repository on 2026-11-09. The effective source archive above is prepared and verified locally, but is not yet uploaded to GitHub. Do not claim it is published until the archive or its full contents have been committed and read back. Do not publish APKs, proprietary assets, saves, credentials, or raw debug logs.
