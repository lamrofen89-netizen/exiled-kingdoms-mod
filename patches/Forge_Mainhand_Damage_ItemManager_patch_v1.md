# Forge main-hand damage integration v1

Date: 2026-11-22

- Patch ZIP: `Forge_Mainhand_Damage_ItemManager_patch_v1.zip`
- ZIP SHA-256: `1ef8be3c75ac835bfceddda0f2e1800993ca3c424f9e9c3d72bef886f0c30348`
- Base Smali SHA-256: `b0716aff1146a7918093e3ba24bfa2aebd9fa9fa8fdd8d6acdad4ce039fd28d7`
- Files: 3 Smali payloads + README.

## Changes

- New `ForgeCombatBridge.getMainhandDamageBonus(CharacterSheet)` resolves the currently equipped main-hand weapon from `CharacterSheet.inventory.slot_mainhand`.
- Reads the per-instance upgrade level via `ForgeUpgradeData.getLevel(inventory, 100, itemId)`. Canonical ItemManager slot code 100 is main hand.
- Adds the returned level to inventory-backed `WeaponStats.maxDamage` in `CharacterSheet.b(Z)` and `WeaponStats.minDamage` / max damage in `CharacterSheet.c(Z)` paths. `hardcoded_weapon` branches are left unchanged.
- Emits `MAINHAND_DAMAGE_APPLY` with itemId, slot, InstanceId and level when a nonzero bonus is applied.
- Fixes `ForgeDebugLog` newline output: literal backslash+n is replaced by an actual newline.

## Files

- `smali/net/fdgames/GameEntities/CharacterSheet/CharacterSheet.smali`
- `smali/net/fdgames/mod/ForgeDebugLog.smali`
- `smali/net/fdgames/mod/ForgeCombatBridge.smali` (new)

## Validation and limits

- ZIP CRC passed.
- Static register-use review performed for modified methods and helper.
- Required classes, fields and method signatures were checked in the exact base Smali archive.
- No Apktool/Smali assembly, APK build or in-game test was performed.
- This covers main-hand base min/max damage getters only; secondary damage, procs and the Grimoire `+N` badge remain separate work.
- Do not treat this candidate as runtime-verified until the user builds and tests it.
