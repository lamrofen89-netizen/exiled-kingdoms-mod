# WeaponFX Stage 17.2 — Shortbow-specific ranged diagnostic (2026-12-03)

## User test context
The user clarified that the ranged test weapon is a shortbow, not a longbow. Stage 17.1's broad actor observer produced a long sequence of melee zweihander records before the actor sample budget could reliably isolate the ranged weapon. The new candidate narrows actor capture to the shortbow overlay and the verified ranged actor body sheet.

## Verified source asset facts
From the Stage 16 Python/Pillow audit of `composite.zip` (SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`):
- `male_mainhand_shortbow_ranged.png` is a ranged overlay sheet with 560x700 dimensions, 4 columns x 5 rows, 20 cells of 140x140.
- The separate actor body ranged sheet `male_naked_ranged.png` has the same 560x700 / 4x5 / 140x140 layout.
- Ranged sheets are loaded as companion textures under the base AnimationSet key, so the runtime key may contain `male_mainhand_shortbow` without the `_ranged` suffix. Live texture dimensions distinguish the ranged texture.

## Candidate patch
- Archive: `WeaponFX_Stage17_2_Shortbow_Diagnostic_Patch.zip`
- SHA-256: `3d3e169afe86eb9213f43d12e29a9190401008f5a75d1435ee0a7a1be6629234`
- ZIP CRC: PASS; two entries.
- Replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXJointDiagnostic.smali`.
- Adds no new hooks and does not replace `WeaponFXLayerProbe.smali` or `Projectile.smali`; retain the already installed Stage17.1 versions.
- Actor gate accepts AnimationSet names containing `shortbow`; separately accepts `naked` only when the live texture is exactly 560x700. This avoids melee body/composite frames being mistaken for the ranged body.
- Actor sample cap raised to 256 to cover more of the 4x5 animation grid and directional tests.
- Projectile tracing remains unchanged from Stage17.1 and records the actual runtime projectile sprite, position, angle and velocity fields. It does not assume a particular projectile sprite for shortbow.

## Static validation
- Helper methods retain `.locals 8`.
- Scratch registers remain v0-v7; parameters p0..p7 map to v8..v15.
- ZIP CRC passed.
- No Smali assembler/Apktool is available in this environment. No assembly, APK build, install or device test is claimed.

## Apply and test
1. Keep the Stage17.1 `WeaponFXLayerProbe.smali` and `Projectile.smali` hooks.
2. Replace only `WeaponFXJointDiagnostic.smali` with the file in Stage17.2.
3. Build with Apktool M.
4. Equip the shortbow on the male player. Capture idle/ready, then fire in all eight directions through the complete draw/release animation.
5. Send the full `WeaponEnchantmentFX_log.txt`.

Expected actor evidence:
- `FXACTOR asset=...male_mainhand_shortbow... tex=560x700`
- `FXACTOR asset=...male_naked... tex=560x700`

Expected projectile evidence:
- `FXPROJECTILE ... sprite=<runtime projectile sprite>`

## Acceptance gate
Do not modify the runtime WeaponFX renderer yet. First confirm that the shortbow overlay and body both resolve to the 4x5 ranged sheet, inspect UV cell coverage and signed destination dimensions, and correlate the separate projectile path. The current patch is diagnostic only and does not alter gameplay or rendering.
