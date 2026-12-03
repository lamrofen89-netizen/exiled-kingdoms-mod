# WeaponFX Stage17.3: joint zweihander + shortbow diagnostic

Date: 2026-12-03

## User decision
Sword and bow must coexist in one WeaponFX system. Do not replace the zweihander branch with the shortbow branch. Continue collecting the remaining sword elemental/effect data while adding the bow as another supported weapon layer.

Only weapon sprite layers are relevant to this capture. Body, clothes, and head are explicitly out of scope because their sprites will already be positioned by the game.

## Source and prerequisite
- Baseline archive: `EK ENB 3.0_src(20261203-153045).zip`
- Baseline SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`
- Based on Stage17.2's `WeaponFXJointDiagnostic.smali`.
- Requires the Stage17.1 `WeaponFXLayerProbe.smali` hook and `Projectile.smali` observer to remain installed. Stage17.1's probe calls the joint diagnostic before the legacy zweihander-only render gate.

## Changes
- Replaced only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXJointDiagnostic.smali`.
- Tracks AnimationSet names containing `shortbow` and `zweihander`.
- Sword and bow have separate counters, each capped at 256 records.
- Removed the prior body-sheet acceptance branch. No `naked`, `clothes`, or head tracking remains.
- Log records identify the stream as `FXACTOR weapon=zweihander` or `FXACTOR weapon=shortbow`, then include asset key, AnimationSet index, live texture dimensions, UV rectangle, and destination rectangle.
- Projectile observer was left unchanged.

## Patch artifact
- `WeaponFX_Stage17_3_Joint_Sword_Shortbow_Diagnostic_Patch.zip`
- SHA-256: `00c567ea26d9f469f7c795fbfac0d662a40aa769846b9f95b2d48fa34d1d4265`
- Contains the replacement diagnostic helper and README only.
- ZIP CRC: PASS.
- Python structural check: PASS. `.locals 8`; explicit scratch registers in inspectActor are v0-v7. Parameter registers remain p0-p7.
- Smali assembly, Apktool build, APK launch, and device test: NOT performed.

## Install
Apply the single Smali file over the Stage17.1/17.2 diagnostic installation. Keep the existing Stage17.1 probe and projectile observer. Do not replace or edit the legacy zweihander render gate in `WeaponFXLayerProbe.smali`; it remains the sword's current rendering path. This patch expands diagnostic observation only.

## Capture plan
1. Keep the male zweihander equipped and capture the remaining sword elemental/effect scenarios.
2. Equip the male shortbow and capture the ranged bow layer.
3. Include all eight directions and representative idle/ready/attack/release states.
4. Send the complete `WeaponEnchantmentFX_log.txt`.

Acceptance: the log contains both weapon streams, no body/head records, and each stream retains its own sample budget. Do not change `WeaponFXLayerRenderer` until the combined data has been inspected.
