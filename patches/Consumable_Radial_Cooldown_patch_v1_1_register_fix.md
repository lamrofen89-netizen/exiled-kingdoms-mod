# Consumable radial cooldown — v1.1 register fix

**Status: USER-CONFIRMED RUNTIME WORKING.** The project owner reports that the radial consumable cooldown works in game and is satisfied with the result.

## Base and artifact

- Patch: `Consumable_Radial_Cooldown_patch_v1_1_register_fix.zip`
- Patch SHA-256: `d6234866dbef2c3cf7e5bddcd92e7acb9814ec7a90d6c0e2b84f25f39c242293`
- Preparation base: `smali(20261121-132513).zip`
- Preparation-base SHA-256: `2c987ccee0a5768fd604d28e33da7802f3ac0c40777305bd096f8850a0f6d3bf`
- The v1.1 patch replaces the earlier v1 candidate and fixes its reported Apktool Smali assembly error: `Invalid register: v18`.
- ZIP integrity passed. The register correction was statically inspected; no independent Apktool build is claimed here.

## Included files

1. `smali/e/a/a/CooldownRadialRenderer.smali` — new shared radial overlay renderer.
2. `smali/net/fdgames/mod/CooldownCounterHooks.smali` — cooldown progress and Quickbar drawing hook.
3. `smali/net/fdgames/mod/CompanionCooldownCounterActor.smali` — Companion cooldown visual actor.
4. `smali/net/fdgames/UI/Windows/GrimoireGearV5$GearSlot.smali` — Hero Grimoire slot rendering integration.

All four patch payload files match the frozen 2026-11-21 source archive byte-for-byte. The current archive contains the new renderer and the three modified files.

## Behavior recorded as runtime-confirmed

- Hero and Companion consumable cooldowns remain independent.
- Cooldown duration is four in-game seconds.
- Numeric cooldown counters are replaced by a radial dark overlay that progressively reveals the original icon.
- The visual is applied in Grimoire inventory slots and Quickbar cells.
- The cooldown uses game time, so its visual progress pauses with the game's paused state while the Grimoire is open.
- The overlay is visual only; consumable use logic is preserved and the visual does not take over touch input.

The owner reports the feature works in game. This is user-reported runtime confirmation; it is not an independent APK build or test performed by the repository maintainer.

## Current integrated source

The user's new frozen `smali.zip` upload (2026-11-21) has SHA-256 `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876` (5,642,730 bytes; 4,942 ZIP entries; 4,725 Smali files; ZIP CRC passed) and contains all four payload files exactly:

- `CooldownRadialRenderer.smali`: `04378e585e57133d25b803a5b136bd8ea0093f1a84909fd4fb927c5f836faa3a`
- `CooldownCounterHooks.smali`: `3227d1e79b8211f4c91f952af6e485c3ea90208314528c53310762f1fedbc394`
- `CompanionCooldownCounterActor.smali`: `ad2a22f1e81e0f06151b3a699a591d7d27e8d6dd577dca6cb7b4969bef662668`
- `GrimoireGearV5$GearSlot.smali`: `f57998e6816d7effa4cca53d8fd613d34173ddce20f2bccb3fd149d835d5ddbb`

The v1.1 ZIP is a four-file patch only. The full Smali archive is the frozen working baseline supplied by the owner, not part of this patch artifact.
