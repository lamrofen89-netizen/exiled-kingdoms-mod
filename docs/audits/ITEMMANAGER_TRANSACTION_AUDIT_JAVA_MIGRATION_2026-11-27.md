# ItemManager transaction audit and Java migration preparation — 2026-11-27

## Scope and source

This is a static research checkpoint for the ItemManager Java migration, using the latest supplied source archive in the current dialogue:

- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP CRC: passed; 5,004 entries; roots `smali/` and `smali_classes2/`.
- No source changes, APK assembly, installation, or runtime tests were performed during this audit pass.

## Accepted checkpoints

User-confirmed runtime checkpoints carried forward:

- `MoveSlot`: PASS.
- `ClearSlot`: PASS; adapter helper diagnostics reported 655 successful calls, 0 failures.
- `SwapSlot` quiet mode: PASS; user reports logging-related micro-freezes resolved and performance acceptable.

These are owner-reported tests, not independently reproduced by this audit.

## Transfer validation contract

`ItemStatusManager.transferSlotIfMatches` statically verifies:

1. Source and destination Owner resolution.
2. Source record exists.
3. Source record `itemId` equals expected item.
4. Destination occupancy/record is checked.
5. A conflicting/stale destination record is only removed after physical destination verification.
6. The same `ItemRecord` reference is moved.
7. Failure preserves source record.

No new InstanceId or cloned record is created by this validated transfer.

## Owner and physical adapter boundaries

- Hero Backpack + Equipment share logical Owner `HERO:PLAYER`; bag slots 0–19 and equipment slots 100–111.
- Companion Bag + Equipment share `COMPANION:<spawn_id>`.
- Map Container: `MAP_CONTAINER:Level:X:Y`.
- World Container: `WORLD_CONTAINER:<stable container ID>`.
- Ground Loot: `GROUND_LOOT:Level:<Loot.uniqueID>`.
- Owner Registry canonicalizes/binds Owners; do not introduce a second registry or InstanceId counter in Java.
- Physical resolver uses adapter-side game references. Java Core must not directly depend on `GameData`, `Player`, `NPC`, `CharacterInventory`, `Items`, `Party` or UI classes.
- Physical resolver `-1` means unavailable/unresolved, not empty.

## Persistence and lifecycle risks

- Save schema v1: Data/version/nextInstanceId/owners; OwnerType/OwnerId/records; records contain slot, itemId, InstanceId and statuses.
- Capture physically validates when possible. Temporarily unavailable owners are retained as unverified rather than treated as empty.
- Restore clears ItemStatusManager owner maps and restores records/counter, but does not directly clear ItemOwnerRegistry owner/binding maps. This is an investigation item, not a proven defect.
- `restore(null)` and unknown version return without clearing existing state. Legacy-save load or same-process save-slot switching could leave stale ItemManager state. Static risk only; no runtime reproduction is documented here.
- New Game resets ItemStatusManager, Owner Registry and container seed cache. Ground Loot lifecycle clears GROUND_LOOT owner type on level reset.
- Companion Owner state can outlive temporary NPC/bag absence intentionally.

## Transaction bridge matrix

| Path | Identity API | Physical ordering | Failure policy |
|---|---|---|---|
| Ground Loot Merge | validated transfer | destination add → identity transfer → source removal | exact destination rollback |
| Ground Loot Pickup | validated transfer | source removal → Hero destination validation → identity transfer | preserve source record for diagnostics/recovery; cleanup when source physically empty in relevant branch |
| Companion Bag → Hero | validated transfer | source removal → destination validation → transfer | clear source record when source physically empty on failure |
| Hero → Companion | validated transfer | source removal → exact destination capture → transfer | preserve source record on failed transfer |
| Container Store | validated transfer | destination add → exact slot capture → transfer | exact destination-slot rollback |
| Container → Hero | validated transfer | destination add → exact slot capture → transfer | exact rollback |
| TAKE ALL | validated transfer | exact destination capture → transfer | slot-specific rollback |
| Lost Inventory recovery | validated transfer | destination add → physical confirmation → transfer | destination rollback/reconciliation |
| Hero Equip | validated swap | equipment mutation → snapshot reconciliation | validated |
| Hero Unequip | legacy transfer | physical unequip → backpack slot → transfer | legacy/caller-dependent |
| Grimoire Exchange V5 | legacy transfer | destination add → identity transfer → source removal | legacy trusted contract |

The different failure policies are intentional and must not be collapsed into one generic rollback behavior without an operation-specific contract.

## Static bridge-state audit

### TAKE ALL

- `beginBulk()` resets previous state.
- `beginItem()` resets item-state before the next item.
- `finishItem()` resets item-state on success and terminal failure/mismatch paths.
- `endBulk()` completes and resets bulk state.
- No obvious stale active-state path was found in the inspected lifecycle.

Potential destination-slot risk: `onGroundLootCreated()` uses `Items.f(itemId)`, an itemId scan, to find a destination slot. If duplicate physical itemIds exist, the first match may not be the newly added item. Exact `Items.f` semantics and TAKE ALL call ordering still need verification; this is not confirmed runtime failure. Java transaction capture should be event/exact-slot based where possible.

### Container transfer

- `begin()` resets prior state.
- Validates source owner, slot and itemId; validates canonical destination Owner type.
- Captures/reserves exact destination slot.
- `finish()` checks physical source/destination and owner validity.
- Transfer uses the existing ItemRecord.
- Failed transfer rolls back the exact reserved destination slot.
- `cancel()` resets state.

No obvious lifecycle defect was identified in this static pass.

### Drop diagnostic

The normal lifecycle is begin → source capture → Ground Loot created → destination capture → transfer → finish/reset.

The `DROP_GROUND_ITEM_NOT_FOUND` / unavailable Loot branch appears to leave `active` set until a later matching finish or next begin/reset. This is a static lifecycle risk, not a confirmed gameplay defect. Verify actual drop hook order and terminal callbacks before patching; this diagnostic bridge is not the core identity-transfer engine.

## Java migration boundary

Prototype work exists but is not integrated as a full Java migration:

- StateCore prototype v3: 51 static checks PASS.
- SharedStateAdapter prototype: 11 checks PASS.
- Validated transfer prototype: 44 static checks PASS.
- Validated swap prototype: 51 static checks PASS.
- MoveSlot Java source kit and Type-B candidate exist.
- The user tested the MoveSlot behavior, but the accepted integration helper was Smali-generated/injected rather than a verified Java-to-DEX build. Do not label this full Java migration.
- D8/baksmali conversion/build path was not verified in the earlier prototype work.

Architecture target: preserve Smali public facade and nested ItemRecord descriptors/API; Java Core operates on existing shared state only; Adapter resolves game objects/Owners/physical slots; Smali Bridge remains responsible for hooks and transaction-specific physical mutation/rollback. No copied DTO state, second Owner Registry, second InstanceId counter, or independent status map.

## Immediate next audit

1. Finish exact physical/order analysis of Companion Bag transfer, Hero→Companion, Ground Loot Pickup and Lost Inventory recovery.
2. Verify Hero Equip/Unequip and legacy Exchange behavior against the latest source.
3. Check exact-slot and duplicate-itemId edge cases; avoid inferring slot from itemId-only scans.
4. Complete transaction contracts: preconditions, source capture, destination capture, commit, rollback and recovery policy.
5. Resolve the static-state/lifecycle risks only if call-order evidence or runtime reproduction demonstrates a defect.
6. Then design the Java Transfer/Core port against the contract; do not implement a second transaction engine blindly.

## Evidence boundary

This document records static source inspection and prior owner-reported checkpoints. It does not claim APK assembly or runtime verification for the new findings.
