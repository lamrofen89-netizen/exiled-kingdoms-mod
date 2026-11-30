# WeaponEnchantmentFX — equipped weapon classification investigation (2026-11-30)

## User runtime result from diagnostic v0.1
- Weapon FX master and Fire sub-toggle were enabled.
- Character render hook was reached for Player.
- Diagnostic log reported Player `CharacterSheet.L().damageType` ordinal 0 (Normal) in sampled Player records, while some NPC records reported ordinal 1 (Fire).
- This explains why the existing overlay selector did not draw for the tested Player, but does not yet identify which item field represents the visible fire enchantment.

## Re-opened exact Smali baseline
Baseline: `EK ENB 3.0_src(20261130-144338).zip`.
- `CharacterSheet.inventory` is public and `CharacterInventory.slot_mainhand` is the equipped item ID.
- `Rules.c(I)Lnet/fdgames/Rules/Item;` is the verified item lookup.
- Item fields verified: `name`, `damageBonus`, `hasDamageBonus`, `damageBonusType`, `weaponStats`.
- WeaponStats fields verified: `damageType`, `secondary_damageType`, `secondary_Damage`.
- The current ItemManager record is instance-based; exact read-only instance lookup exists via `ItemStatusManager.getInstanceIdIfExists(owner, slot, itemId)`. Equipment mainhand canonical slot is 100.
- Forge upgrade data currently exposes the verified status key `FORGE_UPGRADE_LEVEL` via `ForgeUpgradeData.getLevel(owner, canonicalSlot, itemId)`. This does not prove that the visible fire enchantment is stored in Forge upgrade level.
- ForgeCombatBridge and existing Forge data are combat-upgrade integration, not yet evidence that elemental enchantment classification should come from that subsystem.

## Current hypothesis, explicitly unconfirmed
The visible weapon description contains an elemental bonus (e.g. +6 Fire). This may be represented by `Item.damageBonusType` and `Item.damageBonus`, distinct from the primary `WeaponStats.damageType`. We must inspect the runtime item record and hardcoded-aware CharacterSheet resolution before changing FX classification. Do not treat this hypothesis as established until diagnostic v0.2 reports actual values for the tested weapon.

## Diagnostic patch v0.2
Created `WeaponEnchantmentFX_DiagnosticLogging_patch_v0.2.zip`, replacing only the runtime helper. It logs Player-only snapshots every 30 Player hook calls (not NPCs):
- mainhand item ID and Rules item name;
- item damage bonus and hasDamageBonus;
- Item.damageBonusType ordinal;
- Item.weaponStats primary and secondary damage-type ordinals and secondary damage;
- hardcoded-aware `CharacterSheet.L()` resolved primary type;
- ItemManager instance ID and Forge upgrade level.

Log path remains `Download/Log_ek/WeaponEnchantmentFX_log.txt`. Existing rendering logic and gameplay are unchanged. Static checks: ZIP CRC PASS; highest register v15, helper locals=15; expected diagnostic fields present. **Not Apktool M assembled, APK-built, installed, or game-tested.**

## Next
1. Apply diagnostic v0.2 over the currently working diagnostic v0.1 build; build with Apktool M.
2. Load save with Weapon FX enabled and tested fire-enchanted mainhand equipped; allow 10–20 seconds of world rendering.
3. Send `WeaponEnchantmentFX_log.txt`.
4. Use the actual field values to choose a classification rule. If `damageBonusType` is Fire but primary type Normal, implement visual selection from the bonus field only when `hasDamageBonus` and positive bonus are verified; preserve original gameplay and use a narrow helper change.
