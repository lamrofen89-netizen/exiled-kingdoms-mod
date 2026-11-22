# Forge equipment stat integration audit — 2026-11-22

## Source baseline

smali.zip SHA-256: `f0ac104013881fba2e639316c7181da305d83e7e47b614a1ab45683c70b94270` (5,668,615 bytes; 4,962 ZIP entries; 4,745 Smali files; CRC passed).

This is the latest user-supplied archive inspected for this audit. It differs from older baseline hashes recorded in the repository. Findings below are tied only to this archive.

## Confirmed current integration

- `CharacterInventory.u()V` reads `FORGE_UPGRADE_LEVEL` for the 12 equipment identity slots 100–111 and adds the level to each item's `armorBonus`.
- `CharacterInventory.m()I` adds the level for the off-hand `damageBonus` path at canonical slot 101.
- `ForgeCombatBridge` reads main-hand level at canonical slot 100 for inventory-backed weapon min/max damage paths.
- These are static source findings, not APK/runtime confirmation.

## Resistance calculation

The current archive contains `Ld/a/a/a/a;->a(ILnet/fdgames/GameEntities/CharacterSheet/CharacterResistances$ResistanceType;I)I`:

```smali
.method public static a(ILnet/fdgames/GameEntities/CharacterSheet/CharacterResistances$ResistanceType;I)I
    .locals 1
    invoke-static {p0}, Lnet/fdgames/Rules/Rules;->c(I)Lnet/fdgames/Rules/Item;
    move-result-object v0
    invoke-virtual {v0, p1}, Lnet/fdgames/Rules/Item;->a(Lnet/fdgames/GameEntities/CharacterSheet/CharacterResistances$ResistanceType;)I
    move-result v0
    add-int/2addr v0, p2
    return v0
.end method
```

It resolves the Rules.Item by itemId, reads that item's resistance for the supplied enum, and adds the accumulator. This helper does not itself know the owner, slot, or ItemManager InstanceId. A safe forge extension must therefore obtain the level in the caller, where owner and canonical slot are available, rather than attempting to infer identity inside this helper.

`CharacterResistances.a(ResistanceType)` maps enum ordinals 0–5 to fire, cold, shock, death, toxic and spirit, respectively, and adds the shared `all` value. The setter/getter behavior and any game-side clamping still require a separate review before adding bonuses.

## HP and Mana calculation

`CharacterInventory.u()V` aggregates equipped-item `HPBonus` and `ManaBonus` into inventory-level totals. Forge level is not currently included in those totals.

`CharacterSheet.a0()V` runs the recalculation sequence:
1. `inventory.u()`
2. create `CharacterTraits` if absent
3. `traits.b()`
4. `stats.l()`
5. `skillSet.f()`

`CharacterStats.l()V` invalidates its cache and refreshes cached level, damage, max HP, armor bonus and max Mana. `CharacterStats.f()I` returns calculated max HP plus `modBonusHP`; `g()I` calculates max Mana. Current missing-resource values are stored separately in `missingHP` and `missingMana`, exposed by `h()I` and `i()I`. This separation means increasing inventory HP/Mana totals is not enough to establish how current HP/Mana should behave. The code paths that consume these inventory totals and convert them into effective current/max resources still need tracing.

## Traits

The current equipment trait aggregation in `CharacterInventory.u()V` selects the maximum contribution for each trait index across equipped items; it does not sum the values. A Forge trait bonus must preserve this rule unless a deliberate balance change is approved. Two candidate semantics remain distinct:
- add Forge level to each item's trait before taking the maximum;
- add Forge level once to the selected maximum.

No choice is made in this audit.

## Recalculation trigger

`CharacterSheet.a0()V` is a confirmed full recalculation entry point. The current Forge upgrade path should be checked to ensure this entry point (or an equivalent safe refresh) is invoked after upgrading equipped items. The existing `CharacterInventory.u()` refresh alone does not refresh the `CharacterStats` cache through `stats.l()`.

## Recommended implementation order

1. Trace the exact consumers of inventory HPBonus/ManaBonus and how they combine with `CharacterStats.f()/g()` and missingHP/missingMana.
2. Trace resistance aggregation end-to-end, including setter/getter and any caps or clamping.
3. Implement resistance integration through a new helper that receives the real owner, canonical slot and itemId; keep the original obfuscated helper unchanged unless a concrete need is proven.
4. Decide trait bonus semantics explicitly before coding.
5. Verify the post-upgrade recalculation path through `CharacterSheet.a0()` or a proven equivalent.
6. Only then prepare a narrow patch. No Smali files were changed for this audit.

## Verification boundary

- Python archive inspection and static method extraction: performed.
- ZIP CRC: passed.
- Smali assembly / Apktool build: not performed.
- APK installation / runtime testing: not performed.


## Follow-up: HP/Mana consumers and resistance storage

Further tracing in the same archive resolved the direct HP/Mana consumers:

- `CharacterInventory.h()I` returns accumulated equipment `HPBonus`.
- `CharacterInventory.l()I` returns accumulated equipment `ManaBonus`.
- `CharacterSheet.B()I` calculates effective maximum HP. It adds `CharacterStats.f()`, inventory `HPBonus`, skill `BonusSet.HP`, and other trait/skill contributions.
- `CharacterSheet.C()I` calculates effective maximum Mana. It adds `CharacterStats.g()`, inventory `ManaBonus`, and trait/skill contributions.
- Current HP is exposed by `CharacterSheet.q()I` as effective max HP minus `CharacterStats.missingHP`, clamped at zero. Current Mana is `CharacterSheet.r()I`, effective max Mana minus `missingMana`, clamped at zero.
- Equipment HP/Mana bonuses are applied at the CharacterSheet effective-max layer, not inside `CharacterStats.f()/g()`. Forge level should be added to the inventory aggregate (or a separate additive bridge consumed at the same layer), not to CharacterStats base formulas.
- `missingHP` and `missingMana` represent deficits, not current resource values. Raising max HP/Mana while leaving the deficit unchanged raises current HP/Mana by the same amount. Lowering max stats may leave a deficit larger than the new maximum; current getters clamp the resulting current value to zero. Do not mutate missingHP/missingMana as part of the upgrade unless the design explicitly defines a healing/resource-adjustment rule.

Resistance storage:
- `CharacterResistances.a(ResistanceType, int)` directly assigns the per-type field; it does not clamp.
- `CharacterResistances.a(int)` directly assigns the shared `all` field; it does not clamp.
- `CharacterResistances.a(ResistanceType)` returns the selected type plus shared `all`.
- `CharacterResistances.d()` resets all seven stored values to zero.
- No cap is enforced in these storage methods. Any game-level cap/mitigation behavior must be searched downstream in combat/damage resolution before deciding whether Forge resistance bonuses need clamping.

### Updated implementation implication

HP/Mana can be implemented by adding per-instance levels to the already accumulated `CharacterInventory.HPBonus` / `ManaBonus` totals during `CharacterInventory.u()`. This preserves the existing CharacterSheet formulas and deficit semantics. The write must use the real inventory owner and each canonical equipment slot; it must not alter shared `Rules.Item` definitions. After an upgrade to equipped gear, the refresh path should run `CharacterSheet.a0()` (or prove an equivalent sequence) so both inventory totals and CharacterStats caches are refreshed.

This is a stronger implementation candidate than previously available, but remains static analysis only. Damage-resolution cap analysis for resistances is still open.


## Follow-up: resistance consumer path

The resistance path is now traced through the CharacterSheet API:

- `CharacterInventory.a(ResistanceType)` returns `ResistanceBonus.a(ResistanceType)`.
- `CharacterSheet.a(ResistanceType)` normally adds inventory resistance and effect resistance, plus the separate Mage Armor elemental contribution where applicable.
- If `hardcoded_resistances` is non-null, the method uses hardcoded resistance plus effect resistance instead of inventory resistance. This branch is relevant to special/hardcoded characters and must remain unchanged by a generic equipment Forge hook.
- The UI class `Le/a/d/e/s;` reads the CharacterResistances values for display. The 24 getter references in that class are UI reads, not combat caps.
- `CharacterResistances` setters/getters do not clamp. The complete combat damage-resolution cap/mitigation path has not yet been identified; therefore no resistance cap is asserted.

### Safe candidate point

The natural extension point remains the resistance aggregation in `CharacterInventory.u()V`, where the real inventory owner, itemId and canonical equipment slot are available. Add the per-instance Forge contribution to the inventory resistance aggregate before `CharacterSheet.a(ResistanceType)` combines it with effects. Do not modify the hardcoded-resistance branch or effect-resistance storage. Before implementation, inspect the exact resistance aggregation block and confirm it is recalculated on every equipment change through the normal inventory refresh.


## Follow-up: exact resistance-to-damage calculation

The current Smali confirms the following complete path for non-physical damage:

1. `CharacterSheet.b(DamageType)` maps the incoming damage type to one of the six `ResistanceType` values and calls `CharacterSheet.a(ResistanceType)`.
2. `CharacterSheet.a(ResistanceType)` obtains inventory resistance (unless `hardcoded_resistances` is set), adds effect resistance and applicable skill/trait contributions.
3. `CharacterSheet.a(DamageType)` converts the resulting raw resistance using a diminishing-return curve:
   - 0–50: unchanged;
   - 51–80: excess above 50 is divided by 2, then added to 50;
   - 81–110: excess above 80 is divided by 3, then added to 65;
   - above 110: excess above 110 is divided by 4, then added to 75.
   Integer division is used.
4. The converted value is passed to `CharacterSheet.a(damage, resistance)`. This method applies the reduction to incoming elemental damage. Its implementation returns zero damage when resistance is at least 100; otherwise it computes `damage * (100 - resistance) / 100` using integer division.
5. The damage-type branch for `DamageType.Normal` is separate and uses armor/defense logic, not the elemental resistance path.

The `MITIGATION_CAP` field is initialized to 0.15 in CharacterSheet but has no read references elsewhere in the current Smali archive. It must not be treated as an active universal resistance cap. The 15% constant seen in the physical-damage branch is a minimum-damage safeguard for that separate armor calculation, not an elemental resistance cap.

DamageType-to-ResistanceType mapping confirmed from the enum constructors and switch:
- Fire → Fire
- Cold → Cold
- Shock → Shock
- Death → Death
- Toxic → Toxic
- Spirit → Spirit
- Normal → no elemental resistance; separate armor path

### Updated conclusion for Forge resistance bonus

No additional Forge-specific clamp is required at the storage layer based on current evidence. The existing nonlinear conversion and 100% effective reduction boundary are applied downstream to the total resistance. A Forge bonus added to the inventory resistance aggregate will therefore pass through the same vanilla diminishing-return curve and damage calculation as item/effect/skill resistance.

Do not add the Forge level directly to post-conversion damage reduction: it belongs in the raw inventory resistance total, before `CharacterSheet.a(ResistanceType)` and the diminishing-return conversion.

## Correction: off-hand participation differs by stat

The exact current `CharacterInventory.u()V` blocks show:
- Armor: off-hand contributes only when `twohander == false`.
- Resistance: off-hand contributes only when `twohander == false`.
- HPBonus: off-hand contributes whenever `slot_offhand != 0`; this block does not check `twohander`.
- ManaBonus: same as HPBonus; this block does not check `twohander`.

Thus a shared all-stats equipment loop would not preserve vanilla behavior. A Forge HP/Mana integration must mirror the unconditional off-hand inclusion of those two vanilla aggregates, while Armor/Resistance must retain the twohander guard.


## Follow-up: current Forge upgrade refresh path

A direct inspection of the latest supplied `ForgeSelectionBridge.upgrade(I)Z` shows that after writing and reading back `FORGE_UPGRADE_LEVEL`, it sets `upgraded = true` and calls only `ForgeWindow.refreshInfo()`.

It does **not** call `CharacterSheet.a0()V`, `CharacterInventory.u()V`, or another visible gameplay-stat recalculation method in this method body. Therefore the earlier assumption that the current upgrade bridge refreshes equipped defense is not supported by the latest source archive and is superseded by this finding.

`CharacterSheet.a0()V` is confirmed to run:
- `inventory.u()`
- `traits.b()`
- `stats.l()`
- `skillSet.f()`

A future patch must add a safe hero-sheet refresh after a successful upgrade only when the selected item is actually equipped. Backpack upgrades do not need an immediate equipment-stat recalculation. The current Forge selection flow is Hero-only, but the exact safe route from selected owner/slot to the live `CharacterSheet` must be verified before adding the hook. Do not call `a0()` blindly on a guessed sheet or owner.

This also affects the already-integrated Armor/main-hand/off-hand bonuses: the calculation hooks exist, but the current upgrade transaction itself does not visibly trigger their recalculation immediately after changing the status. Runtime behavior may update on a later vanilla recalculation; that is not equivalent to an immediate refresh guarantee.


## Follow-up: verified normal Grimoire recalculation sequence

The current Hero Grimoire source contains two relevant patterns:
- During initial gear-window setup, it calls `HeroItemManagerBridge.sync(backpack, inventory, sheet)`, then calls `CharacterSheet.a0()`.
- The `figures()` method also calls `CharacterSheet.a0()` before reading displayed armor and other figures.

This confirms that the game already uses `a0()` as the standard recalculation entry point before reading gear-derived figures. The Forge upgrade method does not currently invoke it.

The selected Forge owner is stored as an Object in `ForgeSelectionBridge.selectedOwner`; selected slot and itemId are stored separately. Current Forge UI is Hero-only, but the stored owner object alone is not a safe substitute for the live player sheet. A refresh hook should:
1. Run only after a successful status write/readback.
2. Run only for canonical equipment slots 100–111.
3. Verify that the live GameData singleton and its player/sheet are non-null without creating a new GameData instance.
4. Revalidate that the selected physical item is still in the selected slot before refreshing.
5. Call `CharacterSheet.a0()` once, then retain the existing `ForgeWindow.refreshInfo()` UI refresh.

For backpack slots 0–19, skip the gameplay stat recalculation. No such refresh helper has been added yet.


## Source correction: off-hand handling in HP/Mana and traits

A re-read of the exact current `CharacterInventory.u()V` block corrects the previous follow-up note: **HPBonus and ManaBonus also skip off-hand when `twohander == true`**. Both blocks contain an explicit twohander guard. Resistance and Armor use the same guard. Thus all four audited aggregates exclude off-hand when the main-hand item is two-handed. The previous statement that HP/Mana included off-hand unconditionally was incorrect and is superseded.

The private helper `CharacterInventory.a(Rules.Item)` aggregates four ItemAttributes values:
- gossip bonus via `ItemAttributes.f()`;
- detection bonus via `ItemAttributes.c()`;
- devices bonus via `ItemAttributes.d()`;
- XP bonus via `ItemAttributes.g()`.

It is called for body, head, hands, legs, feet, mainhand, offhand (only when not twohander), ring, ring2, belt, cloak and necklace. It does not process the six `traitBonus[]` values.

## Traits: exact index mapping and selection semantics

`Rules.Item.a(int)` reads `Item.traitBonus[index]` (allocating a six-element zero array if null). The six indices map as follows from `CharacterTraits.c/d/e(I)`:
- 0 Strength
- 1 Endurance
- 2 Agility
- 3 Intellect
- 4 Awareness
- 5 Personality

The equipment aggregation in `CharacterInventory.u()V` creates a six-element `traits` array. For each index, it compares each equipped item's `traitBonus[index]` and retains the largest positive value. It is a maximum, not a sum. The off-hand comparison is guarded by `twohander == false`.

This establishes the exact vanilla trait source and slot participation. It does not determine the intended Forge rule. Adding the upgrade level to each item's trait before the max operation would make the strongest upgraded item dominate; adding it once after max would grant a flat bonus even if the item with the maximum trait value is not upgraded. These remain different balance designs and neither is assumed.

## Current aggregate participation matrix

| Aggregate | Equipment source | Off-hand when twohander |
|---|---|---|
| DefenseBonus / Armor | Rules.Item.armorBonus | Excluded |
| HPBonus | Rules.Item.HPBonus | Excluded |
| ManaBonus | Rules.Item.ManaBonus | Excluded |
| ResistanceBonus | Rules.Item resistance per enum | Excluded |
| Traits[0..5] | Rules.Item.traitBonus[index], maximum | Excluded |
| gossip/detection/devices/XP | ItemAttributes helper values, summed | Excluded |

All six rows follow the current `twohander` off-hand exclusion in `CharacterInventory.u()V`. No source Smali was changed.


## Follow-up: current Forge upgradeable-stat contract

The latest `ForgeParameterBridge.describe(IIZ)Ljava/lang/String;` was inspected directly. Its current UI contract is narrower than the full equipment stat set:

- If `Rules.Item.armorBonus > 0`, it displays `armorBonus + level`.
- If `weaponStats` contains valid min/max damage, it displays both values plus level.
- Otherwise, if `Rules.Item.damageBonus > 0`, it displays `damageBonus + level`.
- If none of those conditions match, it displays `Нет параметров для улучшения`.

It does not currently display or advertise upgrades to HPBonus, ManaBonus, resistances, traitBonus, gossip/detection/devices bonuses or XPBonus.

### Design boundary

The existence of those fields in vanilla equipment does not mean the Forge design has approved increasing them. The current visible upgrade contract is Armor and Damage only. Therefore:
- Do not implement HP/Mana/resistance/trait Forge bonuses merely because their aggregation points are now understood.
- Keep the current stat-audit findings as extension options, not approved gameplay behavior.
- Before adding any new stat type, update the Forge upgrade design/UI contract and define whether each level adds +1 to that stat, whether zero-base stats are eligible, and whether an item with only that stat becomes upgradeable.
- If future design explicitly expands the contract, the safe aggregation points and vanilla twohander rules are already documented above.

This narrows the next code task: prioritize a safe immediate stat refresh after upgrading currently supported Armor/Damage items, then verify that the existing Armor and weapon damage hooks are actually reflected in the active character stats. No HP/Mana/resistance/trait patch should be prepared until the upgrade-stat contract is expanded deliberately.


## Follow-up: verified live hero sheet access for post-upgrade refresh

The latest source confirms these exact links:
- `GameData.O()` returns the static GameData singleton, creating it if absent.
- `GameData.player` is public and has type `GameEntities.Final.Player`.
- `Player` inherits `GameEntities.Character`, which has public field `sheet: CharacterSheet`.
- `CharacterSheet.inventory` is public and has type `CharacterInventory`.
- `CharacterSheet.a0()V` is public.

Therefore a refresh bridge can verify that the selected ItemManager owner is exactly the live hero sheet's `inventory` object before invoking `sheet.a0()`. It must not merely assume that every CharacterInventory owner is the hero. The identity comparison `sheet.inventory == selectedOwner` is the required guard.

Caveat: `GameData.O()` lazily constructs a singleton if it is null. Since Forge is opened from the live game, this is expected to be initialized, but a strict no-creation refresh should use a verified non-creating accessor or add a minimal peek accessor to GameData. Do not use `O()` and claim it is a pure read.

## Forge UI consistency note

`ForgeParameterBridge.describe(itemId, level, isUpgraded)` currently advertises only Armor and Damage:
- positive `armorBonus` → armor + level;
- valid `weaponStats.minDamage/maxDamage` → both damage bounds + level;
- otherwise positive `damageBonus` → damageBonus + level;
- otherwise it displays `Нет параметров для улучшения`.

HPBonus, ManaBonus, resistances and trait bonuses are not displayed as upgradeable. Separately, `ForgeSelectionBridge.getSummary()` still contains the placeholder text `Изменения характеристик: будут добавлены позже`. This is stale/inconsistent with the current Armor/Damage display and should be reconciled in a later UI pass, not silently treated as proof that every stat type is approved.

## Current implementation priority

1. Keep the approved Forge stat scope at Armor and Damage until the design explicitly expands it.
2. Add a guarded live-hero stat refresh after successful upgrade of a worn item. Verify `sheet.inventory == selectedOwner`; do not refresh for backpack slots.
3. Confirm that Armor and main-hand min/max damage values are read from the recalculated live sheet after refresh.
4. Only then decide whether to expand the upgrade contract to HP/Mana/Resistance/Traits.

No source Smali was changed in this follow-up.


## Follow-up: ground-loot ownership and ItemManager identity path (current archive)

Current archive rechecked on 2026-11-22:
- `smali.zip` SHA-256: `123481802b6785bb90f4f85cb3bfb62dcb730df90e03dea8920a9db77ea0fa50`
- 5,669,427 bytes; 4,963 ZIP entries; 4,746 Smali files; ZIP CRC passed.

This archive supersedes the older source baseline at the top of this audit for all new findings below.

### Ground Loot is already a registered ItemManager owner

The earlier statement that ItemManager has no Ground Loot owner support was incomplete and is corrected here.

Verified source chain:
1. `GroundLootBridge.ownerId(Loot)` creates a stable key from `GameData.CurrentLevel + ":" + Loot.uniqueID` (`GameObject.m()I`).
2. `GroundLootBridge.bindLoot(Loot)` obtains `Loot.h() Items` and binds it through `ItemOwnerRegistry.bindItems(items, "GROUND_LOOT", ownerId)`.
3. `GroundLootBridge.bindLevel(GameLevelData)` iterates the level's `loots` ArrayList, calls `bindLoot()`, then `GroundLootIdentitySeed.onLootBound()`.
4. `ItemManagerSaveBridge.afterLoad(SaveGameData)` calls `GroundLootBridge.bindLevel(GameLevelData.s())` after ItemManager persistence restore and hero/party owner binding.
5. `GroundLootPickupBridge.begin(Items, slot, itemId)` accepts only an Items object whose resolved owner token has type `GROUND_LOOT`; it ensures an InstanceId exists before pickup.
6. After physical pickup, `GroundLootPickupBridge.finish()` transfers the record from the exact ground slot to the exact newly inserted hero backpack slot using `ItemStatusManager.transferSlotIfMatches()`.
7. `GroundLootBridge.mergeSlot()` also binds source and destination Loot instances and transfers eligible non-stackable equipment records when merging ground piles.

Consequently, after a Loot has been bound, the exact `Items` returned by `Loot.h()` can be passed to `ForgeUpgradeData.getLevel(items, physicalSlot, itemId)`. `ForgeUpgradeData` / `ItemStatusManager` resolve the Items object to its canonical OwnerToken. A generic Lootable object itself should not be passed as the ItemManager owner.

### Important lifecycle caveat

`Loot.h()` itself simply returns its private `items` field; unlike `WorldContainer.h()` and `MapContainer.h()`, it does not bind on access. Binding occurs through `GroundLootBridge.bindLevel()` after load and explicit `GroundLootBridge.bindLoot()` calls in ground-loot merge paths. Therefore a UI hook must not assume that every newly-created, not-yet-bound Loot object is registered merely because `h()` was called.

`WorldContainer.h()` binds via `ContainerOwnerBindingBridge.bindWorldContainer()` using its stable `id`. `MapContainer.h()` binds via `bindMapContainer()` using current level and map coordinates. Those are separate container owner types and must not be conflated with `GROUND_LOOT`.

### Implication for the missing tooltip upgrade display

The ground-loot item record is not inherently inaccessible. The likely missing piece is the display path failing to request the level from the already-bound Items owner + selected physical slot, or the selected-item details UI only rendering base `Rules.Item` values.

The next audit target is therefore the exact selected-item details/tooltip builder used by the Lootable window. It should pass:
- the `Items` object returned by the current `Lootable.h()`;
- the selected physical slot index;
- the verified `itemId` from that same slot.

The bridge must re-read `items.d(slot)` and require it to equal the expected itemId before reading the level. If the Loot owner is not yet bound, return level 0 without creating an owner token or InstanceId. UI display must remain read-only.

### Scope correction

The previous recommendation to add a new generic Lootable-to-owner resolver is unnecessary for already-bound ground Loot, WorldContainer and MapContainer paths. Reuse the established owner bindings and exact Items object. Do not change ItemManager transfer/persistence internals for a display-only tooltip fix.

No source Smali was changed during this audit update.


## Follow-up: exact selected-item tooltip builder found

The tooltip implementation is now identified in the current archive:

- `Le/a/d/e/t.smali` is the item details panel.
- Its public `a(I)V` receives only `itemId`.
- It sets the item name via `Rules.d(itemId)`, description via `Rules.Item.d()`, class restrictions, and delegates the stat table to `Le/a/d/e/s.a(I)V`.
- `Le/a/d/e/s.a(I)V` reads the base values directly from `Rules.Item`: `armorBonus`, `HPBonus`, `ManaBonus`, `traitBonus[]`, `damageBonus`, resistance values and, for weapon items, `weaponStats.minDamage/maxDamage`.
- No Forge level or owner/slot identity is passed into either tooltip method. This directly explains why the tooltip remains at base armor even when the live character armor calculation and ItemManager status include the Forge level.
- The active caller found in this UI is `Le/a/d/e/h.l()V`: after rebuilding inventory/container slots, it obtains selected itemId via private `v()I` and calls `this.m.a(itemId)`, where field `m` is `Le/a/d/e/t`. This is the selected-item details refresh point for the window.

### Safe extension design

Do not mutate `Rules.Item` or `WeaponStats`. Add an overload to the tooltip/stat display path that accepts a validated level (or validated owner + physical slot + itemId) and applies the additive presentation bonus only to the displayed Armor/Damage values currently supported by Forge.

For the Lootable window, derive the physical source from the current selection:
- `M0` is the current `Lootable`;
- `Y0` is the selected physical slot;
- `M0.h()` returns the backing `Items`;
- verify `Items.d(Y0) == v()` before calling the read-only `ForgeUpgradeData.getLevel(Items, Y0, itemId)`.

This uses the already-established owner binding for Ground Loot, WorldContainer and MapContainer when present. For `Loot`, binding lifecycle remains explicit; if the owner is not bound, the tooltip must show base stats and must not create an InstanceId as a side effect.

The next implementation review must verify the `X0` source modes and selected slot mapping for hero backpack/equipment vs Lootable, then extend the tooltip without breaking existing non-container contexts. No Smali was changed.
