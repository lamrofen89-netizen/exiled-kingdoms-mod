# WeaponFX Stage17.4 — joint capture 800 records per weapon

## Baseline
Accepted source: `EK ENB 3.0_src(20261203-153045).zip`  
SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`

## User clarification
The user already rotated through all directions. The previous 256-record cap truncated samples because repeated animation draws consumed the budget. Do not treat the absence of all eight directions in the truncated log as evidence that the user failed to test them.

## Patch
Archive: `WeaponFX_Stage17_4_Joint_Capture_800_Per_Weapon.zip`  
SHA-256: `5d1590fe3476958a3bd977ed9bfa2b816892cb1832156f91a4f00e7eb3b05511`

Only replacement file:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXJointDiagnostic.smali`

- Zweihander cap: 800 records (`0x320`).
- Shortbow cap: 800 records (`0x320`).
- Counters remain independent.
- Projectile observer remains unchanged at 48 records.
- Body, clothes, and head remain excluded.

## Preserve the working sword implementation
The existing zweihander fire effect is the accepted runtime reference: its WFXM mask, mask-bound particle placement, animated `fire_small` effect, glow and dynamic-light path remain untouched. This patch changes diagnostic sampling only. Do not replace or broaden the legacy zweihander renderer gate as part of this capture-budget change. Shortbow is still diagnostic-only; it is not claimed to have runtime effects.

## Validation
- Baseline SHA-256 verified.
- Python diff: exactly two changes, each per-weapon limit from 256 to 800.
- Helper keeps `.locals 8` and the existing register window.
- Projectile limit remains 48.
- ZIP CRC: PASS.
- Smali assembly, Apktool build, APK launch, installation and device test: NOT performed.

## Next
Apply only this helper replacement over the current Stage17.1/17.3 diagnostic setup. Collect the complete log and analyze the directional coverage against UV cells and signed destination transforms. The next runtime work should reuse the proven zweihander mask-bound renderer architecture, not rewrite the sword effect.
