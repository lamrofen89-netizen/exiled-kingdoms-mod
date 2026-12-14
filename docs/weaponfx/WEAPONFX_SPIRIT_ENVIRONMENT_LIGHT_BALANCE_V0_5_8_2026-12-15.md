# WeaponFX Spirit Environment Light Balance v0.5.8 — 2026-12-15

## User visual finding

The user compared gameplay captures 856001.mp4 (earlier visual state) and 856007.mp4 (v0.5.7 environment-light test). In the newer capture, the environment illumination reads as a broad yellow wash and competes with the weapon's saturated golden spark illumination. The older presentation is perceived as more dramatic because the weapon remains the dominant visual accent.

## Source inspected

- User-provided `WeaponFX_Spirit_v0.5.7_SizeAware_Environment_Light.zip`.
- User-provided `WeaponFX_Spirit_v0.5.7_register_fix.zip`.
- The register-fix archive contains the complete current environment-light helper class, including the compact-register correction.
- The size-aware archive also contains the SpiritRuntime and DynamicLight integration files.
- A full current decoded Smali source archive was not supplied in this step. Therefore the v0.5.8 patch is strictly incremental on the v0.5.7 register-fix class and does not claim compatibility with unrelated newer Spirit branches without verification.

## v0.5.8 candidate

Patch: `WeaponFX_Spirit_v0.5.8_Ambient_Balance.zip`

SHA-256: `49f41015970e1de2f73bc8bfa33ba3e26fe628426902a1dab43f27ca10b5fc42`

Only replaces:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritEnvironmentLightRuntime.smali`

Changes:
- Environmental PointLight alpha reduced from 0.38 to 0.14.
- Ray count increased from 8 to 16 to make the weaker spill less coarse.
- Six saturated golden spark lights remain untouched.
- WFXM centroid positioning remains unchanged.
- Size-aware radius formula remains unchanged: `72 + 0.55 * max(abs(drawWidth), abs(drawHeight))`, clamped to 88..144.
- v0.5.7 compact-register fix is retained.
- DynamicLight lifecycle hooks are not changed.

## Validation

Python static checks PASS:
- method/end-method balance;
- method-local duplicate-label checks;
- branch-target resolution;
- compact invoke register bounds;
- explicit register bounds;
- expected alpha/ray constants;
- ZIP CRC and exact two-file archive inventory.

Not performed:
- Smali assembly;
- Apktool build;
- APK installation;
- runtime/device test.

## Test protocol

Apply this patch over the v0.5.7 register-fix state, then build with Apktool M. Compare the same weapon and location before/after. Evaluate:
1. Golden weapon/spark light remains the strongest accent.
2. Environment light softly reaches nearby ground/walls without washing out the weapon.
3. Dagger versus staff still shows size-aware radius differences.
4. Location transition, weapon swap and enchantment removal clear/update the light correctly.
5. No FPS regression from the 16-ray single environment light.

If ambient spill remains too strong, adjust only its alpha. Do not alter the six golden spark lights.

## Status

Candidate prepared; awaiting user-side Smali assembly and visual test. Do not mark accepted until the user confirms the build and in-game result.
