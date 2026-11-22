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
