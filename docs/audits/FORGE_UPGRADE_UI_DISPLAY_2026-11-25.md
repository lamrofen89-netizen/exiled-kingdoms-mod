# Forge Upgrade UI Display Audit — 2026-11-25

## Scope and source

Read-only static audit of Forge-upgrade display paths. No Smali files were modified and no patch was produced.

- Source archive: user-uploaded `smali.zip`
- SHA-256: `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`
- ZIP entries: 4,971
- Smali files: 4,754
- ZIP CRC: passed
- Documented cold-start SHA differs: `784e8597418c10e933a77415e9dc0197e7f3ba25c5076d334521de9809aa7c30`
- Archive size is 39 bytes smaller than the documented archive. Counts match; this archive is treated as the current inspected source, but it is not byte-identical to the documented baseline.

## Confirmed runtime checkpoint (do not reopen absent regression)

Hero → Ground Loot transfer was user-confirmed in game: improved title shows `+1`; Forge status survives single-item transfer and TAKE ALL. This audit does not modify that path.

## Forge presentation infrastructure found

| Class | Static role |
|---|---|
| `ForgeUpgradeData` | Read/write upgrade-level status |
| `ForgeItemPresentation` | Read-only level adapters for Items/CharacterInventory and suffix formatting |
| `ForgeTooltipBridge` | Read-only selected-item Tooltip level resolver |
| `ForgeBadgeResolver` | Hero equipment badge level resolution |
| `ForgeBadgeRenderer` | Badge presentation |
| `ForgeCompanionBadge` | Companion bag/equipment/quickbar badges |
| `ForgeStatRefreshBridge` / `ForgeParameterBridge` | Forge stat refresh/integration |
| `ForgeSelectionBridge` | Forge selection integration |
| `ForgeItemIconBridge` | Forge icon integration |
| `ForgeTooltipDiagnostic` | Tooltip diagnostics |

## Confirmed call sites in current archive

### CharacterWindow item Tooltip

File: `smali/e/a/d/e/h.smali`

The selected item update path in `public l()V` calls:

```smali
ForgeTooltipBridge.getLevel(Character, Lootable, mode, physicalSlot, selectedItemId)
ItemPreviewTable.a(physicalSlotOrItemId, forgeLevel)
```

The bridge supports three explicit mode values:

- `1`: backpack/bag — reads Character.sheet inventory Items, verifies the exact slot itemId, then reads Forge status.
- `2`: equipment — verifies CharacterSheet equipment slot itemId, maps sheet slot to canonical equipment slot, then reads Forge status.
- `4`: loot/container — verifies Lootable.getItem(slot), then its Items backing slot and itemId, then reads Forge status.

All branches return level 0 if null/invalid/mismatched data is encountered. Bridge comment and implementation are read-only: no InstanceId or owner binding is created during Tooltip read.

### ItemPreviewTable

File: `smali/e/a/d/e/t.smali`

Method `a(II)V`:
1. Passes Forge level into the preview Tooltip widget `e/a/d/e/s` via `setForgeLevel`.
2. Builds base title through `Rules.d(itemId)`.
3. Calls `ForgeItemPresentation.getDisplayName(baseName, level)`.
4. Sets the resulting Label text.

The suffix adapter adds ` +N` only when level > 0. Level 0 leaves the base name unchanged; null name returns an empty string.

### Hero equipment badges

File: `smali/net/fdgames/UI/Windows/GrimoireGearV5$GearSlot.smali`

`drawForgeBadge()` calls `ForgeBadgeResolver.getHeroLevel(...)`, then the shared badge renderer. Static integration found; runtime UI verification still pending for the audit.

### Companion Grimoire

File: `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`

Found Forge integration in:
- `buildSelectedCard()`: obtains level from bag Items or CharacterInventory and formats selected-card name through `ForgeItemPresentation.getDisplayName()`.
- `makeSlot()`: companion equipment badge via `ForgeCompanionBadge.addEquipmentBadge()`.
- `buildBag()`: bag badge via `ForgeCompanionBadge.addBagBadge()`.
- `buildQuickbar()`: quickbar badge via `ForgeCompanionBadge.addQuickbarBadge()`.

The badge helpers use read-only presentation adapters that validate the physical itemId against the relevant slot before status lookup. This is static evidence only, not runtime PASS.

## Current static map / confidence

| UI path | Forge name | Badge | Tooltip / stats | Static status | Runtime |
|---|---|---|---|---|---|
| CharacterWindow selected item / preview | ItemPreviewTable + ForgeItemPresentation | N/A | Tooltip receives level; armor/damage bonuses and weapon endpoints adjusted | Static PASS for bridge modes 1/2/4 | Not full matrix |
| Hero backpack selected card | GrimoireGearV5.showCard() suffix | N/A | Forge level passed into bonus/stat lines | Static PASS | **Runtime PASS: TEST 01** |
| Hero equipment slots | N/A | ForgeBadgeResolver + renderer | CharacterWindow mode 2 bridge | Static PASS | Not tested |
| Hero Quickbar | N/A | Resolver area 3, validates binding and source owner | Tooltip context not independently mapped | Static PASS for badge | Not tested |
| Companion selected card | ForgeItemPresentation suffix | N/A | Custom companion card receives Forge level for stat presentation | Static PASS | Not tested |
| Companion equipment | N/A | ForgeCompanionBadge | Custom companion card path | Static PASS | Not tested |
| Companion bag | N/A | ForgeCompanionBadge | Custom companion card path | Static PASS | Not tested |
| Companion Quickbar | N/A | ForgeCompanionBadge | Tooltip context not independently mapped | Static PASS for badge | Not tested |
| Standard Hero↔Companion exchange | CharacterWindow ItemPreviewTable modes 1/4 | N/A | Bridge supports Hero bag and NPCBagLootable | Static PASS | Not tested |
| Sale / merchant selection | CharacterWindow Hero bag mode 1 | N/A | ItemPreview Tooltip supported; ShopSaleItemRecordBridge found for sale removal | Static PASS | Not tested |
| World / map containers, Activable, Loot, Vault | CharacterWindow mode 4 selected Lootable side | N/A | Bridge validates Lootable slot + backing Items | Static PASS for common path | Ground Loot transfer/name runtime checkpoint; other contexts not tested |
| Custom GrimoireExchangeV5 section | None (icon/count only) | None | No Tooltip call found | Potential display gap / intentional compact UI | Not tested |
| Forge window | Base name; Forge level shown separately | Separate +N badge and current-level line | ForgeParameterBridge preview | Static PASS | Not tested |

## Important caveats

- `Static path found` is not a runtime PASS. It means a hook/call was verified in this exact archive.
- This table is intentionally conservative. Do not infer every mode-4 Lootable is a world container or that all exchange/sale contexts use CharacterWindow.
- `Rules.d()` searches alone are not sufficient to identify display names; classify call sites by method and UI context.
- ItemManager core is not changed. No patch, APK build, install or runtime test was performed.

## Next static investigation

1. Trace every caller/opening context of CharacterWindow and identify values assigned to modes 1/2/4 and the selected slot/item.
2. Trace Tooltip construction inside companion Grimoire (bag, equipment, quickbar) and identify whether it reuses ItemPreviewTable/CharacterWindow or a custom builder.
3. Find all UI callers of `ForgeItemPresentation`, `ForgeTooltipBridge`, `ForgeBadgeResolver`, `ForgeCompanionBadge`, and direct `ForgeUpgradeData.getLevel` calls, classifying each by UI context.
4. Search for independent item-name/tooltip builders in Exchange, merchant sale, container, and Quickbar.
5. Only after this map is complete choose the first runtime scenario. No patch until a concrete gap/regression is found.

## Status

- Archive integrity: PASS
- Source hash reconciliation with COLD_START: DIFFERENT ARCHIVE (counts match; hash/size differ)
- Static Forge presentation infrastructure: PARTIAL MAP
- Full caller/UI map: IN PROGRESS
- Patch: NONE
- APK build: NOT PERFORMED
- Runtime tests in this audit: NOT PERFORMED

## Second static pass: independent Grimoire cards and ForgeWindow

### Hero Grimoire selected item card

File: `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali`

`showCard()` is a custom builder, not the CharacterWindow ItemPreviewTable. It independently:
- obtains the selected item ID and base name via `Rules.d(itemId)`;
- calls `selectedForgeLevel()` and appends ` +N` to the title when level > 0;
- uses the selected Forge level to add the level delta to weapon min/max damage;
- passes the level into `bonusLinesFor(...)` so item bonuses can be rendered with Forge-aware values.

`selectedForgeLevel()` reads the selected backpack physical slot and verifies the slot contains the selected positive itemId before reading Forge status. This is static evidence of an exact-slot/ID guard. Hero card title and stat presentation therefore have an independent Forge-aware implementation.

### Companion Grimoire selected item card and Tooltip

File: `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`

The companion Tooltip is a custom card builder (`buildSelectedCard()`), not a reuse of Hero CharacterWindow's `ItemPreviewTable`:
- selected-slot state is validated against the companion's current physical bag/equipment slot; stale selection is cleared when the item no longer matches;
- Forge level is resolved from the exact bag slot or canonical equipment slot using `ForgeItemPresentation`;
- title is formatted with `ForgeItemPresentation.getDisplayName()`;
- the Forge level is supplied to companion weapon/stat presentation helpers.

This means Hero and Companion cards use similar adapters but distinct card builders. Both are static Forge-integrated paths; runtime equivalence of all stats remains untested.

### Forge window

File: `smali/e/a/d/ForgeWindow.smali`, `showSelected()`

The selected Forge item's base title comes from `Rules.d(itemId)` and is shown without suffix in that title line. Forge level is shown separately in a dedicated yellow `+N` badge and in the “Текущее улучшение: +N” line. The same method obtains upgrade-state from `ForgeSelectionBridge`, uses `ForgeItemIconBridge`, and calls `ForgeParameterBridge.describe(itemId, level, hasUpgraded)` for the changes preview.

This is not currently classified as a missing suffix: the Forge window deliberately/explicitly displays the level separately from the base name. Runtime appearance still requires checking.

### Direct Forge status readers classified

Current archive direct `ForgeUpgradeData.getLevel()` callers:

- `CharacterInventory.m()`: equipment/stat path; not identified as a UI name builder.
- `GrimoireGearV5.selectedForgeLevel()` and `forgeLevelAt()`: Hero Grimoire selected-card and slot-level helpers.
- `ForgeCombatBridge`: combat calculation.
- `ForgeTooltipDiagnostic`: diagnostic read.
- `ForgeItemPresentation`: shared read-only UI adapters.
- `ForgeTooltipBridge`: CharacterWindow selected-item Tooltip resolver.

No additional independent UI name builder was identified from these direct Forge status calls in this pass.

## Updated candidate runtime sequence

The static Hero and Companion card builders both have Forge suffix and stat-level integration. To avoid testing an already-confirmed transfer path, the first runtime scenario should be **Hero Grimoire selected backpack item card**, checking name suffix, weapon/armor improved stat lines, Tooltip consistency and vanilla item behavior. Companion card is the next comparison scenario, because its Tooltip is a separate builder.

## Exchange section discovered

`GrimoireV5.chapterFor()` creates `GrimoireExchangeV5` for the EXCHANGE section. The Hero Grimoire's `openExchange()` navigates into this Companion Grimoire section.

Current class: `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali`.

Static observations:
- `buildSide()` draws each non-empty slot using item icon and stack count only. It does not build an item-name label, Forge suffix, Forge badge, or Tooltip.
- The slot listener's tap routes to `transferSlot(slot, companionSide)`; long-press on the companion side routes to `useSlot(slot)`. There is no Tooltip call in the listener.
- No Forge-related call was found in `GrimoireExchangeV5` or its `SlotListener`.

**Potential display gap (static finding, runtime not tested):** Exchange currently has icon/count-only slot presentation, so it cannot show Forge level through name, badge, or Tooltip in its grid. This may be an intentional compact transfer UI. Mark as NOT TESTED / potential gap, not a confirmed defect, until the user checks whether any other UI layer presents details for the selected exchange item.

This is a distinct UI presentation path and should remain in the audit matrix.

## Standard CharacterWindow exchange and sale paths

Two different exchange UI implementations exist and must not be conflated:

### Standard exchange window (CharacterWindow)

`GrimoireV5$ExchangeOpener` opens the original CharacterWindow with mode 1 and an `NPCBagLootable` for the companion backpack. The CharacterWindow's selected-source modes are:
- mode 1: Hero backpack;
- mode 2: equipment;
- mode 4: current Lootable (including NPC bag / container).

The selected-item update path passes the selected source mode, physical slot and selected itemId to `ForgeTooltipBridge`, then passes the resolved level to `ItemPreviewTable`. Therefore static integration is present for Hero backpack and the mode-4 companion bag side of standard exchange, subject to runtime confirmation.

### Sale / shop selection path

The original CharacterWindow is also used for shop interactions. The sale action in `e/a/d/e/h.smali` calls `ShopSaleItemRecordBridge.removeSoldItem()` on the Hero backpack source. The selected-item Forge Tooltip resolver supports mode 1 and validates the Hero backpack physical slot/itemId. Static display integration appears to cover the Hero-side item selection during sale; runtime not tested.

### Custom Grimoire Exchange section (separate path)

`GrimoireExchangeV5` remains a different, compact exchange section. Its grid shows icon and stack count only and has no Forge badge/name/Tooltip calls. The standard CharacterWindow exchange and this custom section are separate UI paths.

## Updated UI-path classification

| UI path | Static Forge coverage | Runtime |
|---|---|---|
| Standard Hero ↔ Companion exchange via CharacterWindow | Mode 1 Hero bag and mode 4 NPCBagLootable are supported by Tooltip bridge + ItemPreviewTable | Not tested |
| Shop sale selection via CharacterWindow | Hero bag mode 1 supported by Tooltip bridge + ItemPreviewTable; sold item status removal bridge found | Not tested |
| Custom Grimoire Exchange section | Icon/count only; no Forge presentation or Tooltip call | Not tested; potential display gap/intentional compact design |

## CharacterWindow open-context inventory

A caller scan of `CharacterWindow.a(mode, Lootable)` and `a(mode, Lootable, Character)` found these current-source contexts:

- `GameHud` interaction with `Shop` (`y.smali`, method `a(Shop)`).
- Companion bag exchange via `NPCBagLootable` (`GrimoireV5$ExchangeOpener`).
- Map containers (`MapContainer`).
- Ground `Loot` objects.
- Activable-owned Lootable containers.
- ScriptedAction-created Lootable windows.
- Vault / vault2 / vault3 / vault4 WorldContainer contexts.
- Several dialog/input listeners route to these container openers.

The selected Tooltip bridge's mode 4 reads the active `Lootable` physical slot and backing `Items`, verifies the itemId in both, and reads Forge level. This is the common static mechanism for container-side selected item display; all caller contexts above still require runtime checks by representative UI scenario.

## Name builder scan (current archive)

A scan of direct `Rules.d(itemId)` item-name calls in UI-related Smali found:
- `ItemPreviewTable` (CharacterWindow preview, Forge-aware adapter).
- `ForgeWindow.showSelected()` (base title; separate Forge +N badge/current-level line).
- `GrimoireGearV5.showCard()` (custom Forge suffix).
- `GrimoireCompanionGearV5.buildSelectedCard()` (custom Forge suffix).
Other direct calls found were in non-item-display contexts (plant naming, GameLog, reward, AI potion logic).

A scan for direct `Rules.Item.name` field reads in UI Smali found none. Calls to Item string getters `b()/c()/d()` are limited to the Hero and Companion item-card builders in this archive. This is a search-based result, not a proof that no hidden/inlined display builder exists.

## Updated runtime test shortlist

1. Hero Grimoire selected backpack card (name suffix + enhanced stats + Tooltip).
2. Companion Grimoire selected bag card (independent card builder).
3. Standard CharacterWindow Hero ↔ Companion exchange (mode 1 and mode 4).
4. Shop sale selection (Hero bag item; sale-status transfer/removal behavior).
5. Representative world/map container and Ground Loot selected-item preview (mode 4). Ground Loot transfer/suffix is already runtime-confirmed; only the display path needs a new check if necessary.
6. Custom GrimoireExchangeV5 icon/count grid: decide whether missing Forge presentation is intentional or needs a narrow presentation addition after user runtime confirmation.

## Hero Quickbar badge path

`GrimoireGearV5$GearSlot.draw()` invokes `drawForgeBadge()` for GearSlot instances. `ForgeBadgeResolver.getHeroLevel()` supports area code 3 (Quickbar), validates the quickbar slot range (0..4), checks the bound itemId, and resolves the source owner:
- quickbar binding source 1 → Hero backpack Items slot;
- source 2 → Hero equipment slot mapped to canonical equipment status.

Therefore Hero Quickbar badge integration is statically present. Runtime display and Tooltip behavior remain untested.

## CharacterWindow ItemPreview Tooltip stat integration

File: `smali/e/a/d/e/s.smali` (Tooltip widget) receives Forge level through `ItemPreviewTable.setForgeLevel()`.

Static Forge-dependent values found:
- Armor bonus: when base armor bonus is positive, add Forge level.
- Item damage bonus: when base damage bonus is positive, add Forge level.
- Weapon damage range: add Forge level to both minimum and maximum damage.
- Other item properties are read from the base Rules.Item fields; no additional Forge deltas were found in this pass.

Level 0 leaves the base armor/damage values unchanged through conditional additions. This is static logic only; runtime values and actual character stats must still be compared in game.

## Audit coverage update

Hero Quickbar is now classified as **Static PASS (badge hook)**, not Partial: area code 3 is handled by ForgeBadgeResolver with source-owner and itemId validation. Tooltip/name behavior for Quickbar itself remains a separate runtime/UI-context question.

## Selected first runtime scenario (pending user test)

**Target:** Hero Grimoire selected backpack item card.

Use one upgraded weapon in the Hero backpack:
1. Select the weapon and verify the title shows the correct `+N`.
2. Verify displayed minimum/maximum damage equal the base item values plus Forge level.
3. Equip it and compare the actual Character/equipment damage values with the card's values.
4. Move/reorder the same weapon within the Hero backpack, select it again, and confirm suffix/status remains attached to the same physical item.
5. Select a normal unupgraded weapon and verify no suffix and unchanged base values.
6. Confirm no crash or UI regression.

Result: **NOT TESTED**. This scenario is selected as the first runtime checkpoint; do not advance to the Companion card until the user reports results.


## Runtime Test 01 — Hero Grimoire selected item card

**User-confirmed: PASS on all checklist points.**

- Correct `+N` suffix on upgraded selected item: PASS.
- Forge-adjusted minimum and maximum weapon damage: PASS.
- Selected card values match actual equipped Character/equipment values: PASS.
- Moving/reordering the same item in the backpack preserves its Forge status: PASS.
- Vanilla/unupgraded item shows no suffix and unchanged base values: PASS.
- No crash or regression observed: PASS.

This closes the Hero Grimoire selected-card path. No code change was needed. Continue with the Companion Grimoire selected bag card as the next runtime scenario; do not re-test TEST 01 unless a regression is reported.


## Runtime Test 02 — Companion Grimoire selected item card

**User-confirmed: PASS.** Companion selected-card Forge presentation is working. This closes the selected-card checkpoint; no patch was needed.

## Runtime Test 03 — Grimoire exchange transfer behavior and Forge preservation

**User runtime report:**
- Forge-enhanced names/descriptions remain correct in Hero and Companion backpack/equipment UI.
- Single-item transfer works and preserves Forge presentation/status.
- Hero → Companion mass transfer is defective: the selected quantity is added to Companion, but Hero loses only one item (or the source item remains in the tested case).
- Companion → Hero supports only single-item transfer; there is no quantity selector. This is an absent feature, not a failed mass-transfer test.
- There is no separate “standard exchange gameplay window” in this context. The exchange being tested is the custom Grimoire exchange UI; CharacterWindow is a technical component/path, not a separate user-facing window.

### Log evidence (item_manager_debug_1.txt)

The five HERO_TO_COMPANION_STORE operations (opId 13–17) all identify the same Hero physical source slot 16, itemId 503, InstanceId 246 in HTC_SOURCE_BEFORE. Companion additions are successful and land in destination slots 14, 15, 16, 17, and 18 respectively. The post-removal snapshots show Hero slot 16 still holding item 503/InstanceId 246 after each operation. The final snapshot also exposes a stale ItemRecord at physically empty Hero slot 19 (record itemId 503, InstanceId 248), which is a separate consistency symptom requiring investigation. This log evidence confirms repeated destination adds without successful removal of the exact source in this test; it does not by itself prove the exact value or mutation point of static selection field Y0.

### Current-source call path (verified against uploaded archive SHA-256 2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147)

smali/e/a/d/e/h.smali, private a(I):
- Gets the selected itemId once through v().
- For the ordinary/non-WorldContainer branch, each loop iteration obtains the destination Items, starts HeroToCompanionTransferBridge.begin(...), calls ContainerItemIdentityTransfer.begin(...), then Lootable.b(itemId).
- If add succeeds, calls ContainerItemIdentityTransfer.finish(...); if it returns true, reads static Y0 and calls Items.j(Y0), then HeroToCompanionTransferBridge.finish(...).
- ContainerItemIdentityTransfer.begin() explicitly accepts MapContainer, WorldContainer, and Ground Loot, and does not arm for the Companion NPCBagLootable path. Therefore for this exchange it is inactive and its finish() returns true without validating/removing anything.
- HeroToCompanionTransferBridge.begin() searches the Hero Items for the first physical slot matching itemId and captures that slot/InstanceId. Its finish() checks whether the captured source slot is actually empty; the log shows HTC_SOURCE_STILL_PRESENT for the tested source.

### Investigation status / correction to prior chat conclusions

- Confirmed defect: mass Hero → Companion adds the selected quantity to Companion but does not remove the corresponding source instances in the test; source slot 16 remains present across all five operations.
- Strong suspect: the ordinary Companion exchange branch's physical removal uses Items.j(Y0), while Y0 is a static selection field. The exact UI-to-physical slot mapping and whether/how Y0 changes during the loop are not yet proven. Do not claim a confirmed Y0=2, Y0=19, or a root cause from uncorrelated REMOVE_SLOT mutation lines; those earlier conclusions in chat were premature.
- ShopSaleItemRecordBridge.removeSoldItem() / Items.i(itemId) belongs to the WorldContainer branch and is not the ordinary Companion exchange path demonstrated by HERO_TO_COMPANION_STORE operations. Do not conflate these branches.
- Reverse Companion → Hero is single-item only because the custom exchange UI has no quantity-selection mechanism. No mass-transfer behavior was tested in that direction.

### Next exact investigation

1. Trace the custom exchange selection callback that sets X0/Y0 and determine the coordinate/index semantics for the Hero backpack side.
2. Correlate the transfer loop with mutation-log timestamps and source/destination snapshots without assuming mutation events contain opId.
3. Determine why Items.j(Y0) does not remove the captured Hero source slot in this test, and why a stale record appears at empty slot 19.
4. Only after the mapping/call path is proven, design a narrow exact-slot removal preserving Forge status, InstanceId, and Quickbar bindings. No patch yet.

**Status:** TEST 01 PASS; TEST 02 PASS; TEST 03 Forge display/preservation PASS for tested UI contexts and single transfer, mass Hero → Companion FAIL; reverse mass transfer NOT AVAILABLE. Patch: NONE. APK build: NOT PERFORMED.


## Log re-analysis correction — mutation indices are not a single batch sequence

A fresh Python re-parse of `item_manager_debug_1.txt` shows `opId 13` and `14` occur 156 ms apart, while `opId 15` begins about 7 seconds later after a `WINDOW_REFRESH` and a new `ITEM_RECORD action=ID_READ ... slot=16`. Do not describe `opId 13–17` as one continuous mass-transfer loop or claim Y0 changes from 2 to 19 within a single loop. They are five transfer operations across at least two temporally separated interaction segments; exact batch boundaries are not logged.

The current `CharacterWindow.l()` Hero-backpack refresh maps UI indices 0..19 directly to `CharacterSheet.l().Items.e(i)` and writes the itemId into each corresponding slot widget. The callback `b(II)` is the only current-source writer of static `Y0` (aside from constructor reset); the mass handler `a(I)` does not write it. `NPCBagLootable.b(itemId)` simply calls companion `Items.a(itemId)`, and `Items.j(slot)` does not mutate CharacterWindow selection. Therefore the earlier hypothesis that destination add itself necessarily changes Y0 inside the same mass loop is unsupported and should not be repeated.

The logged `REMOVE_SLOT` indices still establish that physical removal was attempted at slot 2 for op13/op14 and slot19 for op15–17, while the HeroToCompanion bridge independently reports/captures the first matching source physical slot 16 for item503/InstanceId246. The test defect remains confirmed, but why the selected UI index passed to `Items.j()` differs from the captured physical source is unresolved. The exact UI mode/selection state at each operation and the mass-transfer dialog's batch boundaries must be traced next. Do not infer Y0 values solely from mutation logs or claim that Y0 changed within a single batch.


## Root-cause localization — fixed source slot repeated, identity bridge searches first duplicate

Further current-source and log inspection establishes the defect mechanism for the op15–17 sequence:

- `CharacterWindow.a(I)` loops the requested transfer count, but on every iteration it adds the same itemId and then rereads static `Y0` and calls `Items.j(Y0)`. It does not advance to another source slot or stop when that source slot becomes empty.
- The log for op15, op16, and op17 records `REMOVE_SLOT arg1=19`. After op15, the snapshot shows Hero slot19 physically empty, while slots16 and17 still contain item503. Op16 and op17 continue calling removal at slot19 (empty), while Companion destination slots17 and18 are populated.
- `HeroToCompanionTransferBridge.begin(backpack,destination,itemId)` calls `Items.f(itemId)` to find the first matching physical slot, then captures that slot and its InstanceId. `Items.f(itemId)` is a first-match linear scan of slots0..19. In this test, that bridge captures slot16 / InstanceId246 even when `Y0` is19.
- Thus physical source removal and identity bridge are targeting different duplicate instances: the transfer loop removes the selected slot19 once and repeatedly removes the now-empty slot19, while the bridge repeatedly captures the first duplicate slot16. Its source-present check is therefore expected to report slot16 still present. This also creates risk of incorrect/stale ItemStatus records for the wrong physical slot.

This mechanism is directly supported by the current Smali and the op15–17 log sequence. It localizes the mass-transfer failure; it is not yet a patch design. The correction must select/advance a concrete physical source slot for each transfer iteration and pass that exact slot to identity capture/removal, with a verified rollback/failure path. Preserve Forge status, InstanceId, and Quickbar binding. Before implementation, inspect the existing transfer bridge APIs and inventory-slot selection semantics; no patch yet.


## Candidate patch prepared — Hero → Companion mass transfer (2026-11-25)

The exact source archive was rechecked before editing: `smali.zip`, SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`.

Patch: `HeroToCompanion_MassTransferFix_v1.zip` (SHA-256 `f4ae881abd7d1f84052ff0dc1a4578d7b3a7f19328b3b6e5ff077fb8971f5fe0`). Contains only:
- `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali`
- `smali/e/a/d/e/h.smali`
- `README.md`

### Candidate implementation
- `HeroToCompanionTransferBridge.begin(items,destination,itemId,sourceSlot)` now captures an exact physical source slot. The old 3-argument method remains as a compatibility wrapper that finds the first matching slot and forwards to the overload.
- Added `resolveSourceSlot(items,preferredSlot,itemId)`: returns the preferred slot if it still contains the item; otherwise performs a first-match scan for a remaining physical slot.
- In `CharacterWindow.a(I)` mass Hero→Companion loop, non-stackable items resolve the exact slot on every iteration. The selected slot is preferred on the first pass; after it empties, the resolver chooses another matching slot. The exact resolved slot is used for bridge setup and physical `Items.j(slot)` removal. Stackables remain tied to the selected slot to avoid transferring from another stack. If no physical source slot is found, the iteration skips adding to the destination.
- Exact source slot is saved across diagnostic register reuse before the removal call.

This candidate addresses the localized mismatch between repeated selected-slot removal and the bridge's independent first-match source capture. It is not yet accepted or runtime-proven.

### Static validation
- ZIP CRC: PASS.
- Patch contains exactly 2 Smali files + README.
- Method signatures/call sites checked against current archive.
- Python local-register-boundary and method-local branch-label checks: PASS for both changed files.
- No Smali assembler available in the environment; APK build: NOT PERFORMED.
- Runtime test: NOT PERFORMED.

### Required user test matrix
1. Mass-transfer duplicate non-stackable items with same itemId but distinct InstanceIds and Forge levels. Verify each physical source instance is removed once and each destination receives the matching Forge level/InstanceId.
2. Transfer quantities smaller than and equal to duplicate count.
3. Stackable item transfer from selected stack; confirm it does not cross into a second stack.
4. Destination-full/failed-add behavior: source must remain and destination count must not increase.
5. Quickbar bindings and save/load after transfer.

**Status:** Root cause localized; candidate patch prepared; static checks PASS; build/runtime acceptance pending.


## TEST 03 — Runtime acceptance and closure (2026-11-25)

User confirms the candidate patch works correctly across all planned points. Hero↔Companion transfer in the Exchange window is confirmed correct. Transfer in the ground-loot pickup window is also confirmed correct. Forge upgrades and identity transfer behavior are accepted for the tested contexts.


**Status: TEST 03 CLOSED.** No further patch changes requested for this test. Candidate `HeroToCompanion_MassTransferFix_v1` accepted by user runtime testing.


## Runtime Test 04 — Shop Sale and Forge-group quantity handling

**User-confirmed: PASS. TEST 04 CLOSED (2026-11-25).**

- Forge-level grouping works: upgraded items are separated by Forge level and are not mixed with other levels or unupgraded items.
- Selected sale quantity is respected: choosing 1, 2, or 5 sells that requested quantity, provided the group has enough items.
- If requested quantity exceeds the available matching Forge group, sale quantity is capped at that group's available count.
- Single sale removes the selected physical item instance; group mass-sale uses the correct matching Forge-level group.
- User confirms the v2 quantity patch works correctly in game.

Patch accepted: `ShopSale_ExactSlot_ForgeGroupFix_v2_quantity_patch.zip` (SHA-256 `c6cf8b21e31eddbba497218d70498cce244f4abd7777ef0401a45dba4addb484`). The v1 candidate was found to overwrite the requested sale quantity with the full Forge-group count; v2 preserves the requested count and only clamps against available quantity.

No APK build or runtime test was performed by the assistant. Runtime acceptance is the user's confirmation.

### Current source baseline after TEST 04

Latest user-uploaded `smali.zip`: SHA-256 `bc3404250f9d513a2dbfc4bf8e53c8da1861d107e20c22b96d07233db3179f8a`; 4,971 ZIP entries; 4,754 Smali files; ZIP CRC passed. Use this archive as the baseline for future work.


## Runtime checkpoint TEST 05/06 and current source update (2026-11-26)

Current user-uploaded `smali.zip` SHA-256: `7a8cdc2665f29d152de5d28b4c492154415626152e90df3763ca2882dccf4883` (4,971 entries; ZIP CRC passed). This supersedes the previous archive baseline for future code work.

- **TEST 05 — Loot/Vault/map containers and ground-dropped items: user-confirmed PASS, CLOSED.** Tooltip/name/status presentation is correct in the tested contexts.
- **TEST 06 — Hero Grimoire equipped Forge-upgraded item tooltip: user-confirmed PASS, CLOSED.** The corrected v2 opcode is present in the current source. Earlier v1 runtime crash was caused by `invoke-direct` calling the public virtual `getBackpackForForge()`; v2 changed this to `invoke-virtual`.
- **Hero weapon elemental/damage icons: user-confirmed corrected.** The Hero Grimoire tooltip now works correctly. Current static chain includes `GrimoireGearV5` → `GrimoireIconV5.damageIcon()` → icon/markup helpers. This closure is limited to the Hero Grimoire tooltip context; other UI paths are not thereby runtime-tested.

### Remaining runtime checklist
1. Hero equipment Forge badges across supported slots; upgraded vs vanilla and slot/item identity.
2. Hero Quickbar Forge badges, including bag/equipment source bindings and stale binding validation.
3. Companion Grimoire Forge badges: bag, equipment, Quickbar.
4. Standard CharacterWindow visual tooltip contexts: exchange, shop/sale, NPC/lootable, vault and other mode-4 contexts as applicable. Transfer TEST 03 and sale TEST 04 behavior are already closed; this checklist is visual presentation only.
5. ForgeWindow: base title, separate `+N` badge, current upgrade line, preview parameters.
6. Review custom `GrimoireExchangeV5` icon/count-only UI. Determine whether lack of tooltip/name/badge is intentional compact design or a desired enhancement; currently only a potential gap.

No patch or APK build was performed for TEST 05/06 in this update; closure is based on the user's runtime confirmation. Keep static and runtime evidence separate.
