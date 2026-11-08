# Cold-start handoff: Exiled Kingdoms Android mod

Last updated: 2026-11-08 (Europe/Riga).

This file is the entry point for a new ChatGPT conversation. Read it first, then read the linked project documents. The repository contains only the current Android/Smali mod project. Do not introduce Godot or unrelated work.

## Project identity and scope

- Game: Exiled Kingdoms: Enhanced Edition, Android.
- Work level: Smali patching and runtime debugging.
- GitHub: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod
- Default branch: main; repository is private.
- Current focus: ItemManager identity preservation for non-stackable items, especially companion exchange/equipment, Ground Loot TAKE ALL, Hero → Companion transfer, sale/move, and persistence/rebind.

## Mandatory workflow

1. Inspect the latest user-provided Smali archive before any code change. Compute SHA-256 and compare with the recorded base; never assume the previous archive is still current.
2. Use Python for Smali parsing, edits, archive extraction, diffing, checksums, and ZIP validation.
3. Prefer helper classes and narrow hooks. Keep original classes minimally changed.
4. Verify every class, field, method, and invoke signature against the current archive. Do not invent signatures.
5. Preserve existing game logic and all previously confirmed scenarios.
6. Patch ZIPs contain only new/modified files. Never package the full project or complete decompiled game tree unless explicitly requested.
7. Report static inspection, APK build, and runtime tests separately. Never claim a build/test that was not actually performed.
8. Before ending a long session, update this handoff with confirmed findings, open questions, exact hashes, and next steps.

## Current Smali baseline (must be rechecked)

Last supplied archive:
- Name: smali.zip
- Size: 5,566,318 bytes
- SHA-256: a5254b6e57e6d17835d97257415938d803ebb28c37f6abd8227dbc339d6328b6
- 4,681 Smali files; 4,898 ZIP entries.

This is a historical baseline, not permission to apply changes to any later archive without verification.

## ItemManager invariants

- ItemManager tracks non-stackable items only.
- InstanceId must follow the same physical item. A transfer moves the existing record; it must not generate a new ID.
- Ground pickup is performed by the hero only. Companions do not pick up ground loot.
- GroundLootPickupBridge intentionally handles only non-stackable GROUND_LOOT → hero backpack pickup. Do not broaden it into a universal bridge.
- Companion backpack/equipment owner identity is distinct from HERO:PLAYER.
- Use exact source and destination slots. Items.i(itemId) removes the first matching ID; Items.j(slot) is exact-slot removal.
- Items.a(II)Z returns boolean, not a slot index.
- For a stackable merge, capture the pre-existing destination stack slot. Do not use empty-slot transfer for a merge.
- transferSlotIfMatches requires a matching source record and empty destination status slot; it transfers the existing record.
- transferSlot can overwrite destination status and must not be used casually.
- bindItems performs owner binding/migration, not record creation.
- clearOwner and clearOwnerType are not interchangeable.
- Do not add broad resets/cleanup on menu return or per-level save transitions without evidence.

## Runtime evidence recorded

Patch ItemManager_Companion_Sale_SlotMove_patch_v2 was installed by the user. In Log 1, two Companion → Hero non-stackable transfers preserved InstanceId:
- itemId 2502, companion slot 6 → hero slot 10, InstanceId 329 → 329.
- itemId 181, companion slot 8 → hero slot 15, InstanceId 35 → 35.

Drop of non-stackable items from hero and companion bags preserved distinct IDs in the observed test.

Hero → Companion patch v1 log evidence:
- itemId 2502 moved Hero slot 10 → Companion slot 6, preserving InstanceId 329 → 329.
- itemId 151 physically moved Hero slot 0 → Companion slot 7 but arrived with InstanceId 0. There was no HTC_BEGIN_ACCEPTED marker; the Hero source slot had no ItemManager record, so v1's existing-record-only guard rejected the transaction.

Hero → Companion patch v2 is a static correction: after validating non-stackable status, owner types, and exact source slot, the bridge now calls the verified create-capable ItemStatusManager.getInstanceId method. This should create a source record for an otherwise untracked physical item before the transfer. The v2 patch is prepared, but APK build and runtime test are pending. Do not treat it as confirmed.

Known failures/gaps:
- Ground Loot TAKE ALL bypassed the single-item GroundLootPickupBridge; received items had InstanceId=0.
- Companion equipment equip/unequip is not runtime-confirmed.
- Shop sale and internal slot drag/swap were not proven by the cited runtime logs.
- Persistence/rebind, MapContainer and WorldContainer remain open audit areas.

## Companion equipment static finding

CharacterWindow toggles its selected Character between hero and companion. CharacterInventory equip/unequip invokes HeroEquipmentItemBridge, but that bridge hardcodes GameData.backpack and HERO:PLAYER. This suggests companion equipment identity can be bound to the hero owner. This is a static finding only, not a runtime-confirmed failure. Audit exact companion bag Items owner anchor before designing a separate bridge.

## Published helper reference

`verified-smali/CompanionBagTransferBridge.smali` is the helper class from the ItemManager v2 Companion → Hero path (local SHA-256: `014065af747db027b33e81e0406ca990d3ef23cc8eeddfb8ceadbdc7f4becf96`). It is not a standalone installable patch. Its hook call sites are in modified Items.smali and obfuscated CharacterWindow e/a/d/e/h.smali. Those whole files also contain changes whose separate behavior is not fully runtime-confirmed, so they are deliberately not published as confirmed source files here. Do not install this file alone.

## Existing docs to read

1. [Project rules](PROJECT_RULES.md)
2. [Current status](PROJECT_STATUS.md)
3. [ItemManager architecture](ITEM_MANAGER.md)
4. [Patch index](../patches/README.md)
5. [v2 ItemManager patch notes](../patches/ItemManager_Companion_Sale_SlotMove_patch_v2.md)
6. [Hero → Companion v1 notes](../patches/HeroToCompanion_IdentityTransfer_patch_v1.md)
7. [Hero → Companion v2 notes](../patches/HeroToCompanion_IdentityTransfer_patch_v2.md)
8. [Historical Ground Loot audit v4](archive/GROUND_LOOT_ITEMMANAGER_AUDIT_v4_HISTORICAL.md)

## Reference repositories

Use only as lookup references, not as proof of compatibility:
- Deobfuscation map: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/deobf
- Decompiled logic: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/decompiled

Current Smali always wins over reference repositories and old notes.

## Immediate next tasks

1. Validate Hero → Companion v2 by build and runtime test, including item with no prior record and failed destination add.
2. Continue static audit of GrimoireGearV5, GrimoireCompanionGearV5, CharacterSheet, CharacterInventory, and NPCBagLootable.
3. Design companion equipment owner binding without changing hero equipment behavior.
4. Implement/audit Ground Loot TAKE ALL with a separate batch bridge; do not expand GroundLootPickupBridge.
5. Add explicit runtime markers and audit sale/internal drag-swap paths.
6. Audit persistence/rebind and container owner binding.
7. Update this file after each confirmed runtime result.

## GitHub repository maintenance

Routine maintenance is delegated to ChatGPT under the user's standing instruction. Read [GITHUB_MAINTENANCE.md](GITHUB_MAINTENANCE.md) and follow its publication gates. Keep this repository limited to the current Android mod. Update docs and handoff as work progresses. Do not publish uncertain original-class edits as confirmed source; prefer isolated helper files and document required hook sites. Verify every commit by reading back the changed files.

Current confirmed-source inventory is intentionally conservative:
- `verified-smali/CompanionBagTransferBridge.smali` — helper class used by the v2 Companion → Hero path, with two runtime-confirmed transfers preserving InstanceId. This file alone is not an installable patch; hook sites and dependencies are not included in the confirmed-source folder.
