# WeaponFX Stage25 R2 — MotionProfile diagnostics

**Date:** 2026-12-05  
**Branch:** `weapon-enchantment-fx`  
**Patch:** `WeaponFX_Stage25_R2_MotionProfileDiagnostics_2026-12-05.zip`  
**Patch SHA-256:** `4ad20882104dc774b7148bf9377b1ff0e5be098e7836f6c5f5ee66ccde6c4f74`

## Compatibility

Apply on top of Stage25 Procedural Motion, including R1 VerifyError correction.

- Stage25 archive SHA-256: `1bf2978b39799d3b510a758dad143f5c44dbb976aa7517954f420dbc045424b0`
- Stage25 R1 archive SHA-256: `11653fb459914e42a4e7fd0a90d568dda275d1b8d44ffa6534767cbbcd49e818`

## Changed file

Only:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXMotionProfile.smali`

No renderer files are replaced. Keep the R1 generic-renderer correction installed.

## Diagnostic behavior

The multiplier arithmetic and range remain unchanged. After calculating a value, `scale(String,int)` calls a low-volume diagnostic helper.

The helper logs the first sample per weapon for each of five channel families:
- `-1`: weapon-wide angular speed;
- `0`: phase spacing;
- `1`: horizontal drift;
- `2`: vertical drift;
- `3`: particle size.

Each record begins with `WFXMOTION_PROFILE` and includes weapon key, exact first channel index, multiplier and process session seed. A static HashSet suppresses repeat records. Expected maximum: five records per weapon per process. Existing `WeaponEnchantmentFXLog` writes to `Download/Log_ek/WeaponEnchantmentFX_log.txt`.

This lets us distinguish:
1. the method was not called;
2. the method was called but a renderer path/weapon was not exercised;
3. all channel families were called and produced concrete coefficients.

## Static checks

- ZIP CRC: PASS.
- Archive contains only the changed Smali file and README.
- Source structure: one `scale` method diagnostic call; one diagnostic marker literal; no duplicate labels.
- Original multiplier arithmetic remains in place; diagnostic is invoked after result calculation.

## Not performed

No Smali assembly, APK build, install or device test. This is a diagnostic source patch, not a confirmed runtime fix.

## Test instructions

1. Install the patch over Stage25 R1.
2. Launch the game and use each of Battleaxe, Zweihander and Shortbow long enough for the weapon effect to render.
3. Collect `Download/Log_ek/WeaponEnchantmentFX_log.txt`.
4. Search for `WFXMOTION_PROFILE`.
5. Expect up to five records for each exercised weapon identity. Repeated frames should not flood the log.

Do not infer a failure merely because a weapon is not logged if its effect path was never entered. Preserve the existing Shortbow and Zweihander renderer files.
