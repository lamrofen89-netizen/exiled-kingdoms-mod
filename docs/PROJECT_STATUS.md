# Project status and handoff

Last consolidated: 2026-11-09. This is a handoff snapshot, not a claim that every listed item is complete.

## Latest Smali source archives

Unpatched input archive:
- File: `smali.zip`
- Size: 5,573,377 bytes
- SHA-256: `d40da604bc23327ce596fc4bf7c19bcf9272d59902697baf6b4c55975929fb66`
- ZIP entries: 4,903
- Smali files: 4,686
- Uncompressed Smali payload: 35,028,360 bytes

Effective current archive, with installed ItemManager v1 guard overlaid:
- File: `smali-current-2026-11-09.zip`
- Size: 5,498,553 bytes
- SHA-256: `aa9e5dfe0270ee2bb88dee6e45ac6325f6661ef0155054ce2c32206ed0a8196f`
- Same 4,903 ZIP entries and 4,686 Smali files.
- Byte comparison confirms exactly one changed path: `smali/net/fdgames/mod/ItemStatusManager.smali`.
- Patched file SHA-256: `125824125a033e4b445d7753b8e4ed6c067ce315b36b2293d7618d9b430c992e`.

The effective archive is reconstructed from the supplied archive plus the exact installed v1 patch. It is not a newly decompiled APK. The archive is prepared locally but has not yet been uploaded to GitHub.

Historical baseline from 2026-11-08: SHA-256 `a5254b6e57e6d17835d97257415938d803ebb28c37f6abd8227dbc339d6328b6`, 4,681 Smali files, 4,898 ZIP entries. Do not use it as the current base.

## Confirmed ItemManager result: no stackable InstanceIds

Patch: `ItemManager_NoStackableInstanceId_guard_patch_v1.zip`
- ZIP SHA-256: `54dffd997a005a250aebbe7e97268e49af479a543c073ec2372ff0aefd78f08e`
- Contains only `smali/net/fdgames/mod/ItemStatusManager.smali`.
- Central guard in `getRecord(Object;IIZ)ItemRecord`: create-capable calls for invalid or stackable item IDs return null; read-only behavior is unchanged.
- The user's post-install runtime log `item_manager_debug_3.txt` has SHA-256 `6828a3f25931288070c617ce01653f04a2e7baa618d7e1586f0efe03883df740`.

### Log 3 findings

- `CREATE`: 0.
- `PERSIST_CAPTURE_INCLUDE`: 130.
- `PERSIST_RESTORE`: 4.
- `VERIFY_PROBE_OK`: 6.
- `INV_SWAP`: 6.
- `SAVE_WRITTEN`: 2.
- `Exception`, `FATAL`, `ERROR`: 0.
- No explicit `TRANSFER` or `GROUND` events in this log; this test does not establish the full ground-transfer route.
- Stackable items in hero and companion/container inventories appeared as `NO_RECORD`, as intended.
- Existing non-stackable IDs remained readable; observed slot swaps kept IDs with their items.
- Persistence capture/restore retained existing records; `nextInstanceId` remained 502 in the observed restore.

Conclusion: v1 is runtime-confirmed for preventing new stackable InstanceId creation in the tested session. It does not prove every transfer, ground pickup, or equipment scenario.

## Previously confirmed / still open

The Companion → Hero bridge class used by the v2 patch is published at [verified-smali/CompanionBagTransferBridge.smali](../verified-smali/CompanionBagTransferBridge.smali). The class is a source reference, not a standalone patch.

- Companion → Hero non-stackable transfer preserved InstanceId in two observed runtime cases under patch v2:
  - itemId 2502, Companion slot 6 → Hero slot 10, InstanceId 329 → 329.
  - itemId 181, Companion slot 8 → Hero slot 15, InstanceId 35 → 35.
- Drop of non-stackable items from hero and companion backpacks preserved distinct IDs in the observed test.
- Ground Loot TAKE ALL did **not** preserve InstanceIds in the earlier observed log; it bypassed the single-item pickup bridge.
- Hero → Companion v1: itemId 2502 transferred successfully, Companion slot 6, InstanceId 329 → 329.
- Hero → Companion v1: itemId 151 physically moved but had InstanceId 0. The log had no `HTC_BEGIN_ACCEPTED`; source Hero slot 0 had no ItemManager record, so v1's existing-record-only guard rejected the transaction.
- Hero → Companion v2 is a static correction that creates a source record on demand after validating the exact physical item and owners. APK build and runtime test remain pending.
- Sale and internal slot-move paths were not proven by the cited runtime log.
- Companion equipment equip/unequip behavior is not runtime-confirmed.

## Next work

1. Run the complete non-stackable identity route: Hero → Companion → Hero → ground → Hero pickup; verify the same InstanceId at every stage.
2. Save/reload after transfers and verify identity persists.
3. Validate Hero → Companion v2 by build and runtime test, including an item with no prior record and failed destination add.
4. Continue static audit of `GrimoireGearV5`, `GrimoireCompanionGearV5`, `CharacterSheet`, `CharacterInventory`, and `NPCBagLootable`.
5. Determine a safe companion equipment bridge with explicit companion owner context.
6. Separately implement/audit Ground Loot TAKE ALL batch transfer.
7. Audit sale, internal drag/swap, persistence/rebind, MapContainer, and WorldContainer paths.

## Publication status

The owner explicitly requested publication of the complete current Smali source tree to this private repository on 2026-11-09. The effective archive is prepared locally and validated to contain the base source plus the exact v1 overlay. It is not yet on GitHub because the connected browser cannot access the local attachment through its file picker. Do not claim the source upload is complete until it is committed and read back. Documentation updates are already committed.
