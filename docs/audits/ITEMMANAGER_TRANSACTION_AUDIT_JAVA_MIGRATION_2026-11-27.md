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


## Follow-up static pass — remaining transfer paths (2026-11-27)

Source remains the exact archive SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`; CRC passed. No patch/build/runtime test was performed.

### Companion Bag → Hero

- `begin()` resets bridge state, validates non-stackable item, exact source slot/itemId, canonical Owner type COMPANION, and requires an existing positive InstanceId (`getInstanceIdIfExists`, does not create).
- Destination capture is tied to Hero backpack object and expected itemId; captures first event slot and clears stale destination identity.
- Caller removes source via Lootable.removeItem(itemId), then bridge finish checks source slot is physically changed and destination slot contains expected item.
- Commit uses `transferSlotIfMatches`.
- Failure after source removal clears source record when source is physically empty (policy C). This may lose identity/status if destination physical item exists but validated identity transfer fails; physical item remains, and no rollback of the Hero destination is attempted by this bridge. Static risk only; no failure reproduction. This policy differs from Ground Loot Pickup and Hero→Companion.

### Hero → Companion (Exchange / STORE)

- The exact source slot is resolved before transaction for non-stackables, preferring the selected slot if it still matches; otherwise first remaining match. Stackables remain tied to selected source slot.
- Begin validates canonical HERO and COMPANION Owners, exact source slot/itemId, non-stackable, and creates/ensures the source InstanceId.
- Physical destination add occurs before identity commit. Destination slot hook captures exact slot and verifies physical itemId, clearing stale destination record.
- STORE path: Container transfer finish first; only if accepted does caller remove the exact source slot; then HeroToCompanion finish validates source empty/destination exact and transfers identity.
- If destination add fails, both bridges cancel and source remains. If Container identity validation fails, caller does not remove source and cancels HeroToCompanion. If HeroToCompanion transfer fails after physical removal, its source record is preserved for diagnostics/recovery. No exact destination rollback is performed by this bridge; the preceding Container bridge owns rollback when it is active.
- This ordering is statically consistent with the accepted mass-transfer fix. Duplicate itemIds are handled by concrete slot resolution for non-stackables.

### Ground Loot Pickup

- Begin resets state, requires exact source slot/itemId and canonical GROUND_LOOT Owner, then ensures InstanceId.
- Destination capture is Hero-backpack object + itemId event; captures only first destination slot.
- Caller physically removes the selected Lootable item before finish.
- Finish verifies exact source/destination physical states and uses validated transfer. If identity transfer fails, source record is preserved for diagnostics/recovery. If source is empty but destination is unavailable/mismatched, source record is cleared. Reset/cancel are terminal.
- No stale active-state path was found in the caller's normal sequence. Caller invokes finish after removeItem.

### Lost Inventory recovery

- beginRecover captures old Lost Backpack/Equipment references and binds Lost and Hero Owners.
- recoverAdd for tracked non-stackables captures the first empty Hero slot, clears stale destination record, physically adds, validates exact slot/itemId, then validated identity transfer. Failure removes exact destination slot and clears destination record; source record remains.
- Untracked/stackable path preserves vanilla add semantics and does not guess merge destinations.
- Caller loops each Lost slot. When add fails, it invokes recoverOverflow per remaining unit. Tracked non-stackable overflow creates exact Loot object, verifies its Items owner and slot0 physical item, then transfers the source record. Failure destroys/removes the exact created Loot object; source remains. Untracked/stale records use vanilla overflow path after source record cleanup.
- finishRecover reconciles Lost containers: valid tracked non-stackables remain in Lost inventory; empty/stale/stackable/untracked physical entries are cleared or physically removed according to reconciliation. Owners are unbound when container empties; retained containers are put back into GameData.
- No defect found in this static path. Reconciliation is intentionally destructive to untracked physical entries in Lost Inventory; that is existing recovery policy, not an ordinary transfer policy.

### Hero Equip / Unequip

- Equip bridge binds Hero backpack and, when target is Hero inventory, the same HERO owner token. It detects changed equipment field using pre-mutation snapshot, derives equipment slot code, and invokes validated cross-owner swap with exact backpack/equipment slot/item IDs. It then reconciles InstanceId reads and logs committed state. Static ordering is mutation → snapshot-based identity swap; validated swap checks are documented in earlier audit.
- Unequip identifies changed field from pre-mutation snapshot and calls legacy `transferSlot` after physical unequip/backpack allocation. This is legacy migration debt: no exact destination physical validation or rollback is present in this bridge. It is not a confirmed bug; caller allocation/order and failure semantics need a targeted audit.
- `beforeRemoveByItemId` is Hero-only and mirrors CharacterInventory.e(itemId) priority: backpack takes priority, then equipment field scan. For eligible stackable removal it clears the matching equipment record. Static hook does not bind Companion/NPC inventories as Hero.

### Legacy GrimoireExchangeV5

- Binds Hero and Companion owners, chooses direction, captures source itemId and units, remembers first-free destination slot, adds physically.
- Stackable path clears source record; non-stackable path uses legacy `transferSlot` to the remembered destination slot. Source is physically removed only after identity operation path, then quickbar update/render.
- This is a trusted legacy flow, not the validated transaction protocol. Potential destination slot drift/merge semantics remain dependent on exact Items.a(II) behavior and the event path; no failure case was reproduced. Keep as migration debt and do not silently unify with newer validated bridges.

## Transaction contract update

For the audited routes, preserve operation-specific policy:

- Ground Loot Pickup: source identity preserved on validated transfer failure; clear only when physical source is empty and destination is not valid.
- Companion Bag → Hero: source identity is cleared when physical source is empty and identity commit fails; this is a deliberate/current policy but a potential status-loss risk.
- Hero → Companion: preserve source identity on identity commit failure after physical removal; destination rollback is delegated to Container bridge where applicable.
- Lost Inventory: exact destination rollback for tracked recoverAdd; exact created-Loot rollback for tracked overflow; source remains recoverable.
- Equip: validated cross-owner swap after physical mutation.
- Unequip and GrimoireExchangeV5: legacy trusted transfer, still require migration contract.

Next audit priority: inspect validated cross-owner swap failure semantics and exact physical hooks for Hero Unequip/legacy Exchange; then finalize the operation-by-operation Transaction Contract. The Java port must implement policy as explicit per-operation behavior, not one generic rollback.


## Follow-up static pass — validated swap, Unequip and legacy Exchange (2026-11-27)

### Validated cross-owner swap semantics

Method `ItemStatusManager.swapSlotsAcrossOwnersValidated` is synchronized and resolves canonical Owners. It reads source/destination records, compares source record itemId to the expected item now in target equipment (`p2`) and destination record itemId to the displaced item now in backpack (`p5`). It then removes both old slot bindings unconditionally and re-inserts only records whose itemId matches the expected post-mutation physical identity.

- Matching records are moved/swapped by reference; no InstanceId or record clone is created.
- A mismatched source/destination record is logged and omitted from the new binding, effectively clearing stale/mismatched identity rather than attaching it to a different physical item.
- No physical resolver call is made inside this method. The caller supplies expected IDs derived from the snapshot and current inventory after the game mutation. This is a trust boundary: correctness depends on caller's snapshot/current-slot derivation.
- No physical rollback exists or is needed for this identity-only operation; game equipment mutation already happened. On mismatch, physical items remain equipped/backpack and the unmatched identity/status record is discarded from these slots. This is conservative against identity misattachment but can lose status if a record was stale or expected item IDs are incorrectly captured.
- Static review found no direct method-level bug; the contract is snapshot/current physical IDs → conditional identity swap → discard mismatched bindings.

### Hero Equip hook ordering

`CharacterInventory.a(I)Z` captures a 12-slot snapshot before mutation, performs equipment-field mutation and backpack slot mutation, calls `u()`, then invokes `HeroEquipmentItemBridge.onEquip`. Bridge detects the changed field by comparing snapshot against current values, gets the displaced item from snapshot and the newly equipped item from current slot, and calls validated cross-owner swap. Reconcile reads occur after commit. This ordering is statically coherent.

### Hero Unequip hook ordering

`CharacterInventory.a(IZ)Z` snapshots equipment, checks Hero backpack capacity and selected slot, physically adds the unequipped item to Hero backpack, clears corresponding equipment field, calls `u()`, then invokes `onUnequip`. The bridge identifies the removed slot from snapshot, logs current destination item, and calls legacy `transferSlot`.

- Physical destination slot is the p1 argument chosen by the game method, not inferred in the bridge.
- In the inspected game method, p1 is checked against empty-slot allocation and destination add is performed before identity transfer; source equipment field is cleared before bridge invocation.
- Legacy `transferSlot` moves source record if one exists, without validating source record itemId or physical destination and without rejecting an occupied destination record; caller is trusted to supply the exact slot.
- No static failure rollback or mismatch recovery exists. If record transfer does not happen, physical unequipped item remains in backpack and identity/status may remain on equipment slot or be overwritten/stranded depending on record state. This is migration debt, not runtime-confirmed failure.

### Legacy GrimoireExchangeV5 exact slot behavior

- `Items.b()` returns the first empty physical slot (0..19). `Items.a(itemId, units)` for non-stackable items calls `b()` and inserts into the first empty slot; its helper `i()` only initializes stackUnits and does not compact slots. Thus pre-captured free destination slot is statically expected to remain the exact slot for non-stackable insertion.
- Stackable items merge into an existing stack when available; exchange clears source record for stackables and does not transfer a per-instance record.
- Non-stackable path calls legacy `transferSlot` from selected source slot to the pre-captured destination slot, then source physical slot is removed.
- `transferSlot` does not verify source itemId, physical destination itemId or destination-record occupancy; exact slot allocation is caller-trusted. It removes destination record and source record then puts the source record in destination.
- The pre-captured slot contract is supported by current Items implementation. No destination-slot drift evidence found. Legacy record mismatch/occupied-record overwrite remains a static risk, not confirmed runtime bug.

## Transaction Contract draft — finalized boundaries

For Java migration, the transaction API should expose separate operations/policies rather than a generic transfer:

1. **Validated move**: exact source Owner/slot/itemId and destination Owner/slot/itemId; destination record may be cleared only when physical evidence proves stale; transfer same record reference.
2. **Validated swap**: exact post-mutation physical IDs; move only matching records; clear mismatch bindings and report outcome (currently void, so future API should return a structured result if callers need recovery).
3. **Physical rollback policy**: caller-specific exact-slot rollback, not Core responsibility.
4. **Preserve-source policy**: keep source record on commit failure for diagnostic/recovery.
5. **Clear-empty-source policy**: clear source only when physical source confirms empty and operation-specific policy explicitly requests it.
6. **Legacy trusted transfer**: keep separate, but migrate Unequip and Exchange toward validated exact-slot transfer with expected itemId and physical confirmation.
7. **Stackable policy**: never create per-instance record; clear/remove source identity when physical merge/removal occurs, and avoid guessing merged destination.

Recommended Java result enum/contract (design only; not implemented): `MOVED`, `SOURCE_MISSING`, `SOURCE_ITEM_MISMATCH`, `DEST_RECORD_CONFLICT`, `DEST_PHYSICAL_MISMATCH`, `OWNER_UNRESOLVED`, `NO_RECORD`, `SWAP_PARTIAL`. Exact names can change after implementation design.

No patch/build/runtime test was performed in this pass.


## Java Transfer/Core API draft — operation contracts (research design, not implementation)

The audited paths support a small state core plus caller-owned physical transaction policy:

### Proposed Core surface

- `moveValidated(sourceOwner, sourceSlot, expectedSourceItemId, destOwner, destSlot, expectedDestItemId)`: validate source record itemId; validate destination record/physical occupancy according to adapter evidence; move same record; return result enum. No physical mutation or rollback in Core.
- `swapValidated(ownerA, slotA, expectedA, ownerB, slotB, expectedB)`: conditional record swap based on caller-supplied post-mutation physical IDs; return explicit result describing which records matched/moved instead of current void.
- `clearRecord(owner, slot, expectedItemId?)`: optional compare-and-clear; avoid blind clear in transaction paths.
- `getRecord/readStatus`: read-only; must not allocate Owner map/record/InstanceId.
- `ensureInstanceId(owner, slot, itemId)`: only explicit creation operation; must reject stackable and verify exact physical slot in Adapter/Bridge before call.
- `capture/restore`: existing persistence contract v1, no copied parallel state.

### Proposed Adapter responsibilities

- Bind/resolve canonical OwnerToken through existing OwnerRegistry.
- Resolve actual physical item IDs and exact slots for game objects.
- Translate Hero/Companion/Container/Ground Loot objects into Owner+slot.
- Never create identity from tooltip/read-only display.
- Return explicit `UNAVAILABLE` separate from `EMPTY`.

### Proposed Bridge responsibilities

- Hook game mutation before/after where needed.
- Capture exact source and destination physical slots.
- Execute physical add/remove/equip.
- Commit Core transfer only after expected physical state exists.
- Perform caller-specific exact rollback.
- Choose explicit source policy (preserve, clear-if-empty, or legacy).
- Reset static transaction state on every terminal path.

### Suggested transfer result values

`MOVED`, `NO_SOURCE_RECORD`, `SOURCE_OWNER_UNRESOLVED`, `DEST_OWNER_UNRESOLVED`, `SOURCE_ITEM_MISMATCH`, `DEST_RECORD_CONFLICT`, `DEST_PHYSICAL_MISMATCH`, `DESTINATION_UNAVAILABLE`, `SWAP_PARTIAL`, `INVALID_ARGUMENT`.

The exact enum may be refined; the critical requirement is that callers can distinguish a no-op from a partially matched swap and decide their own recovery policy. Existing APIs that return void hide this information.

### Migration order recommended

1. Preserve existing facade/descriptors and state storage.
2. Java port validated move operation and static tests.
3. Java port validated swap and static tests.
4. Adapter conversion for Owner and physical resolver.
5. Move one low-risk caller at a time; leave bridge hook/physical mutation Smali initially.
6. Convert legacy Hero Unequip and Exchange to validated transfer after behavior tests.
7. Remove legacy transfer only after callsite inventory and runtime acceptance.

No code has been written from this design yet.


## IMJ4 Java Transfer Core prototype — strict validated move (2026-11-27)

Isolated prototype created: `ItemManager_TransferCore_IMJ4_Prototype.zip` (SHA-256 `f840445751b6b08da24e87dbd07c86008757b7449b077cfa722c8dec9616de70`). It contains StateCore prototype v3 as dependency, new `ItemManagerTransferCore`, `TransferResult`, and regression tests. Not integrated into production Smali.

### Strict move contract
- Requires canonical owner tokens (caller/adapter responsibility).
- Rejects null owners, invalid item IDs/slots, same owner+slot.
- Requires source record and exact source record itemId match.
- Requires physical destination itemId exactly equal expected itemId; 0/unknown is not commit evidence.
- A matching destination record blocks overwrite.
- A mismatched destination record is cleared only after exact physical destination proof.
- Source record remains untouched on every failure.
- On success, source record is moved unchanged, preserving InstanceId and statuses.
- Core performs identity commit only; physical add/remove/rollback, stackables, owner resolution and hooks remain caller responsibilities.

### Tests
JDK 21 compilation with `javac -Xlint:all` succeeded. `ItemManagerTransferCoreTest`: 19 checks PASS. Existing StateCore regression test: 51 checks PASS. No DEX conversion, Smali integration, APK build or runtime testing.

### Next
Review API edge cases and operation-specific failure policies, then prototype validated swap result reporting without changing the existing state representation. Only after static acceptance should an integration candidate be prepared.


### IMJ4 follow-up edge-case review

- Expanded transfer tests from 19 to 25.
- Same-owner move between different slots passes and preserves InstanceId; source clears.
- Same-owner stale destination record is cleared only when physical destination exactly confirms expected item; source record moves unchanged.
- JDK 21 compile and both suites: TransferCore 25 PASS; StateCore 51 PASS.
- Updated archive SHA-256: `b833f8291368a3c32c492f4e5f0db1d901b6487667eae6ab06cb66b1e6af5007`.
- Still isolated research prototype; no integration, DEX, APK, or runtime testing.


## IMJ5 Java Transfer Core — structured validated swap prototype (2026-11-27)

Created archive `ItemManager_TransferCore_IMJ5_Prototype.zip`, SHA-256 `e099a6fbfa37d9e95e45dba854c62960a631713251b0f3aa7ef7814c224175c4`. This extends IMJ4 strict move with structured `swapValidated`.

### Swap API
- `BOTH_RECORDS_MOVED`: both identity records matched and moved.
- `SOURCE_RECORD_MOVED`: source record matched; destination record mismatch/absent.
- `DESTINATION_RECORD_MOVED`: destination record matched; source record mismatch/absent.
- `NO_RECORDS_MATCHED`: no identity records matched expected IDs; existing mismatches cleared as in current validated swap semantics.
- `INVALID_ARGUMENT`: null owner, invalid slot/expected ID, or same-owner same-slot.

The underlying state method is synchronized and performs record removal/move atomically across identity maps. Same-owner and cross-owner swaps tested. Matching ItemRecord objects move unchanged, so InstanceId and status map follow identity. Mismatched records are cleared, matching current Smali behavior; no physical mutation or rollback is included.

### Test results
- TransferCore test: 42 PASS.
- StateCore regression test: 51 PASS.
- Total: 93 PASS.
- JDK 21 `javac -Xlint:all`: PASS.
- ZIP integrity: PASS, 33 entries.
- SHA-256 above.

No DEX conversion, Smali integration, APK build, or runtime testing. Prototype is research-only.

### Next audit focus
Review swap policy against actual Hero Equip callsite argument derivation and ensure the API parameter names/documentation clearly encode expected record IDs versus post-mutation physical slot IDs. Then edge-case fuzz/static test null/empty records, same Owner, mismatched IDs and preservation invariants before integration planning.


### IMJ5 contract clarification from exact Hero Equip callsite

Re-opened `HeroEquipmentItemBridge.onEquip` from the latest Smali archive. Argument staging is:

- source Owner: Hero backpack;
- source slot: exact backpack source slot (`p1`);
- expected source record itemId: newly equipped itemId from current equipment slot (`v6`);
- destination Owner: target CharacterInventory (Hero or Companion);
- destination slot: changed equipment slot (`v4`);
- expected destination record itemId: displaced pre-mutation itemId (`v5`).

This confirms the Swap API's expected IDs are **record itemIds to validate/move**, not the post-mutation physical itemId at the slot with the same parameter position. The physical game mutation has already occurred; source record is expected to follow the newly equipped item into equipment, while displaced destination record returns to backpack. Prototype method comments and test argument setup were clarified accordingly. Cross-owner and same-owner tests now exercise this contract.


## IMJ6 — atomic strict move refinement and expanded regression (2026-11-27)

Archive: `ItemManager_TransferCore_IMJ6_Prototype.zip`; SHA-256 `f5360539bfb3eeb7079a8dcde6f5756f9ffde4e3d0051576070742b3391114a6`.

### Refinement
IMJ5 strict move performed source/destination validation through multiple separately synchronized StateCore calls and then committed with legacy transfer. Although TransferCore synchronized its own methods, other direct StateCore callers were not serialized by that lock. IMJ6 moves the entire strict validation+commit into one synchronized StateCore method `transferSlotStrict()`; TransferCore delegates and maps explicit result values. This closes the check/commit window within StateCore.

Legacy `transferSlotIfMatches()` boolean API was restored to its prior empty-destination behavior for inherited regression compatibility. New strict API still requires exact destination physical evidence.

### Additional checks
- Repeated same-owner swap forward/reverse restores both identity IDs.
- Status maps remain attached through repeated swaps.
- InstanceId counter unchanged by Move/Swap.
- Missing source/Owner does not allocate Owner map.
- TransferCore 49 checks PASS; StateCore regression 51 checks PASS; total 100 PASS.
- JDK 21 compile with `javac -Xlint:all` PASS; ZIP integrity PASS.

No DEX conversion, Smali integration, APK build or runtime testing. Prototype remains research-only.


## IMJ7 — concurrency regression extension (2026-11-27)

Archive: `ItemManager_TransferCore_IMJ7_Prototype.zip`; SHA-256 `4ac126c02458309a0525bacc973a47122b5c248b8973220d4624e7a32c2f66f9`.

- Added 50 concurrent attempts to move one source record to two different destination Owners through `moveValidated()`.
- Each race asserts exactly one `MOVED`, exactly one `NO_SOURCE_RECORD`, source cleared, and the original InstanceId appears at exactly one destination.
- Added no-match swap on absent Owners; verifies no records appear and InstanceId counter does not advance.
- TransferCore regression: **102 PASS**; StateCore regression: **51 PASS**; total **153 PASS**.
- JDK 21 compile with `javac -Xlint:all` PASS; ZIP integrity PASS; archive contains source/test/README only, no compiled classes.
- This is concurrency testing of the Java state core only. It does not model Android/game physical inventory mutations or establish runtime integration.

### Review conclusion
The strict move transaction is atomic within StateCore synchronization. The concurrent probe demonstrated that two competing moves cannot both commit the same source identity. TransferCore takes its own monitor then StateCore's monitor; inspected StateCore paths do not call back into TransferCore, so no lock inversion was found in this prototype. No concurrency guarantee is made for physical game inventory operations or static Smali bridge transaction state.

### Next
Before integration candidate: compatibility audit for the game's Android/DEX toolchain and Java language/API level; verify conversion route from Java source to DEX/smali in the actual Apktool/Termux workflow. Do not replace production ItemManager or claim Java integration until that conversion and descriptor/API compatibility are demonstrated.


## IMJ8 — stateless helper over canonical ItemManager state (2026-11-27)

Archive: `ItemManager_TransactionCore_IMJ8_Prototype.zip`; SHA-256 `858370c9d8cce649ea2921da437e10d121ee867f6f32edce262441a1474abdb4`.

### Why this direction changed
Exact production Smali inspection confirmed the canonical identity state lives in `ItemStatusManager.owners`, with records `ItemStatusManager$ItemRecord`, existing InstanceId counter, and OwnerToken resolution through ItemOwnerRegistry. IMJ1–IMJ7 StateCore prototypes own a second record type/map/counter and are therefore research models, not direct integration candidates.

### IMJ8 design
- Stateless helper receives canonical production `owners` WeakHashMap and canonical OwnerToken keys.
- Operates on the existing `ItemStatusManager.ItemRecord` references; no record/status/InstanceId allocation and no second registry.
- Synchronizes on `ItemStatusManager.class`, matching the production static-synchronized monitor.
- Owner resolution, persistence, physical mutation, and evidence remain in existing Smali facade/bridges.
- Strict Move: exact source record, physical destination proof, matching destination record blocks, stale record clears only after proof; destination Owner map is created only on successful commit.
- Swap: structured outcomes; mismatched records cleared by existing validated policy; absent owners/no-match do not create maps.

### Checks
- 25 functional checks, including same-owner/cross-owner swap, status and record-reference preservation, missing source map behavior, absent Owner map creation, and strict destination evidence.
- 30 concurrent competing Move races over canonical WeakHashMap model: exactly one commit, one missing-source result, and one identity at destination.
- Total **55 PASS**; JDK 21 `javac -Xlint:all` PASS; ZIP integrity PASS; archive contains no compiled classes.
- Test-only stub mirrors canonical descriptor and must be excluded from APK/DEX output.
- No DEX conversion, Smali integration, APK build, or runtime testing.

### Next
Verify Java helper descriptor/API against actual ItemStatusManager fields and exact transfer/swap callsites, then prove Java-to-DEX conversion in the real toolchain before creating an integration patch.


## Java-to-DEX toolchain feasibility (2026-11-27)

- Local environment inspection: `java`/`javac` JDK 21 available; `d8`, `dx`, `apktool`, `smali`, and `baksmali` are not installed in this container. Therefore no local DEX conversion can be validated yet.
- Official Android documentation states D8 converts Java bytecode to DEX and is included in Android SDK Build Tools 28.0.1+; it accepts class files/JAR/ZIP. Reference: https://developer.android.com/tools/d8
- A third-party Android tool, Java2Dex, advertises an on-device ECJ → D8 → DEX → Smali pipeline, including multi-dex output. Treat as a candidate tool only; not installed or tested here. Reference: https://github.com/ModderTools/Java2Dex
- Preferred reproducible route for this project: compile helper against a test stub matching the canonical nested ItemRecord descriptor, then run official D8, inspect generated DEX/smali, remove test stub from output, verify package/descriptors, and only then prepare patch files. No conversion claims until this sequence is run.

### Exact transfer API callsite scope
Static search of the latest source archive found **11 invocation sites** of `ItemStatusManager.transferSlotIfMatches` across 9 bridge/diagnostic files (GroundLootBridge, GroundLootPickupBridge, DropIdentityDiagnostic, CompanionBagTransferBridge, HeroToCompanionTransferBridge, ContainerItemIdentityTransfer, ContainerToHeroTransferBridge, TakeAllIdentityTransfer, LostInventoryIdentityBridge; LostInventory has multiple callsites). This supports a central facade migration rather than changing each caller, but the facade must preserve diagnostics and supply physical destination evidence to IMJ8.


## IMJ8 exact Smali API verification — 2026-11-27 follow-up

### Exact archive revalidation
- Correct archive is `EK ENB 3.0_src(5).zip` (also byte-identical `(4)`), SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`, 5,004 entries, ZIP test PASS, roots `smali/` and `smali_classes2/`.
- Materialized un-suffixed `EK ENB 3.0_src.zip` is NOT this control archive: hash `61e23223bccf8ad7e82493d6fdf3856c92e7e623cbbb69cdb8d5e17e57c3e15e`, 5,000 entries. Do not use it. This naming trap is explicitly documented.

### Exact ItemStatusManager API
- `owners`: package-private static final `Ljava/util/WeakHashMap;`.
- `nextInstanceId`: package-private static `J`.
- `transferSlotIfMatches`: `(Ljava/lang/Object;IILjava/lang/Object;I)Z`, currently `public static synchronized`.
- Monitor for that method: `ItemStatusManager.class`.
- `ItemRecord`: `itemId:I` and `instanceId:J` are public final; `statuses:Ljava/util/HashMap;` is public final; constructor descriptor `(IJ)V`. The move must preserve the original Record object reference.
- OwnerToken has public final `ownerType:String`, `ownerId:String`, constructor `(Ljava/lang/String;Ljava/lang/String;)V`. Registry canonicalizes token instances by `ownerType:ownerId`; no equals/hashCode overrides were found in the class. Never construct a replacement token in Java.
- Owner resolution exact API: `ItemOwnerRegistry.resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;` (static synchronized). Canonical OwnerToken acquisition uses `getOwner(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`.
- Physical resolver exact API: `ItemManagerPhysicalResolver.getPhysicalItemId(Ljava/lang/Object;I)I`. `-1` is unavailable/unresolved, never empty.

### Newly confirmed mismatch: Destination-map allocation before commit
Current Smali reads destination map and immediately inserts a new empty HashMap into canonical `owners` if absent, before checking destination slot and before final commit. Failed transfers can therefore allocate an empty owner map. IMJ8's stated invariant (map created only on successful commit) is stricter than current behavior and should be retained as an intentional improvement, not described as current production behavior.

Recommended commit sequence: resolve/validate Source; read Destination map without allocating; validate Destination record; obtain physical evidence if a conflicting stale record needs it; revalidate state at commit; only then create destination map if absent and move the exact original Record reference. Failure must not mutate source or allocate destination owner map. Exception/rollback semantics must be explicitly designed.

### Newly confirmed lock-order inversion
- Validated transfer currently holds `ItemStatusManager.class` monitor, then calls synchronized `ItemOwnerRegistry.resolveOwner` (Manager → Registry).
- Registry methods `clearOwner`, `unbindItems`, and `clearOwnerType` hold `ItemOwnerRegistry.class` monitor and call synchronized `ItemStatusManager.clearOwner` (Registry → Manager).
- This is a potential static deadlock cycle. Runtime reproduction is not available and game-thread usage may reduce exposure, but IMJ7 model concurrency tests do not cover this real class lock graph.
- Physical Resolver may call `ItemOwnerRegistry.findBoundObject` for fallback owner types while transfer holds Manager monitor, another Manager → Registry path.
- A facade must not casually preserve the current nested lock pattern. A consistent lock-order strategy and review of existing cross-class synchronized paths are required before integration. Merely resolving owners before the Manager lock reduces one path but introduces owner-registry invalidation races; lock-order correction is a broader design issue, not solved here.

### Central facade contract (design only)
- Preserve the existing public descriptor and 11 caller sites initially.
- Facade/Core must use canonical OwnerToken instances, canonical `owners` WeakHashMap, and original `ItemRecord` references only.
- Physical resolver is adapter/evidence boundary; do not treat `-1` as empty.
- No new records, InstanceIds, owner maps on failed commit, second registry, or copied state.
- Preserve diagnostic begin/end and success/failure log boundaries, or explicitly replace them with equivalent instrumentation.
- Caller-specific physical rollback and source preservation/clear policy remain outside the Core.
- Exact IMJ8 Java source/API compatibility is still NOT verified: prototype ZIP raw bytes were unavailable through Library materialization in this environment. Do not claim exact Java signature or implementation review until source is reattached.
- D8 conversion, Smali descriptor inspection, APK integration and runtime tests remain unperformed.

Static findings added: empty destination map allocation on failure path (confirmed code behavior); lock inversion potential (confirmed lock graph, runtime risk unconfirmed). No patch/build/runtime test.


### Physical evidence adapter review — exact caller object vs OwnerToken lookup

The existing ItemManagerPhysicalResolver.getPhysicalItemId(Object,int) takes an OwnerToken-like owner and, for generic owner types, calls ItemOwnerRegistry.findBoundObject(owner,slot). That registry method scans itemsOwners.entrySet() and returns the first object whose value is the requested OwnerToken and whose type matches the slot domain. If more than one physical object is simultaneously bound to the same canonical OwnerToken, WeakHashMap iteration order makes this lookup non-deterministic and a stale bound object could be selected. This is a conditional static risk; duplicate live bindings for a given owner were not runtime reproduced.

All audited transfer callsites pass the physical destination object and exact destination slot into transferSlotIfMatches (destination is generally an Items object, not merely the OwnerToken). This is stronger evidence than resolving back from OwnerToken. Proposed evidence adapter: read the raw destination object/slot directly (for Items, exact d(slot) / slot itemID; optionally CharacterInventory slot 100–111 through the existing field mapping), return explicit UNAVAILABLE/-1 for unsupported types, and never search bound objects when the caller supplied the exact physical object. This adapter is design-only; no code change.

### Lock normalization proposal (not accepted/integrated)

A facade-only lock change cannot eliminate the existing inversion because synchronized ItemStatusManager methods still call synchronized ItemOwnerRegistry methods, while registry clear/unbind/type-clear call synchronized ItemStatusManager methods. Candidate normalization for review: make both state systems use one shared monitor, ItemStatusManager.class, for all accesses to ItemStatusManager.owners, ItemOwnerRegistry.owners, and itemsOwners. Registry methods would become non-method-synchronized and guard their bodies with the shared monitor; calls from ItemStatusManager would be reentrant. ItemOwnerMigration's separate class monitor is only reached from bindItems in current call graph, but diagnostics and migration call graph require a full lock audit before accepting this. Do not implement solely as a transfer hook patch.

ItemStatusManager.transferSlotIfMatches should remain a narrow public facade with the existing descriptor; initially no 11-callsite edits. A central facade can call stateless Java Core using canonical state only after exact IMJ8 source/API and DEX compatibility are verified.


## Follow-up exact source lock/API audit — 2026-11-27

The latest upload `EK ENB 3.0_src(5).zip` was inspected. It is the same content hash recorded for the source in this migration audit: SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`; ZIP CRC passed, 5,004 entries and 4,781 Smali files.

A structural lock-order inversion was confirmed between synchronized ItemStatusManager and ItemOwnerRegistry methods. ItemStatusManager paths call Registry.resolveOwner while holding the manager monitor (M→R). Registry clearOwner, unbindItems, and clearOwnerType call ItemStatusManager.clearOwner while holding the Registry monitor (R→M). This is a potential deadlock under concurrent callers, not a runtime-reproduced deadlock. Thread context must be checked before deciding exposure.

Exact descriptors, the canonical maps/OwnerToken, and classes2 transaction adapters are documented in [the exact API/lock audit](ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md). The current recommendation is to investigate two-phase Registry cleanup first; no code change yet.

The IMJ8 v2 ZIP was independently compiled and tested. The original v2 ZIP lacked its compile-only ItemStatusManager stub; compilation succeeds when the baseline stub is supplied. Test output: **307 checks PASS**. A corrected ZIP with the stub included in test-only paths was prepared and verified. The stub must not enter APK/DEX output.

No production Smali files were changed. DEX conversion, APK build, installation and runtime tests remain unperformed.
