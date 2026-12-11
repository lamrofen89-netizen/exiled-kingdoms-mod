# WeaponFX Spirit v0.3.1 Core Stride Correction — 2026-12-11

## Trigger

User reported severe visual regression after installing Spirit Scaled Readability v0.3 and supplied screenshot plus the resulting `EK ENB 3.0_src.zip`.

Uploaded source archive SHA-256: `b316aae653b04585da4828e77612fbbe46473746c53c78b359d765b8f02a3869`.

## Confirmed defect

In `WeaponFXSpiritSacredCoreRuntime.draw()`, the contour stride returned by `WeaponFXSpiritScale.coreStride([IFF)I` was stored in `v2`. Inside the contour loop, the atlas draw setup overwrites `v2` with the X coordinate before calling `WeaponFXSpiritSacredPrimitiveAssets.draw(...)`. On the next iteration, `rem-int v10, v7, v2` therefore uses the floating-point coordinate bit pattern as the modulo divisor rather than the stride.

This is a confirmed register-lifetime / value-clobber bug. It can cause incorrect contour-glint cadence and can raise ArithmeticException if the overwritten bit pattern is zero. It is not sufficient evidence by itself to attribute every visual artifact in the screenshot to this one bug.

## Correction

Preserve the stride in `v13` immediately after the helper call and use `v13` for the modulo test. The atlas draw uses only `v0-v5` for its range arguments, so `v13` remains intact through the call.

## Patch

- `WeaponFX_Spirit_Scaled_Readability_v0_3_1_CoreStride_Fix_2026-12-11.zip`
- SHA-256: `3a91846d21524b9211e5cb01cbc4e2fe02df0daf229f53972ee692718e291a2b`
- Single-file replacement: `WeaponFXSpiritSacredCoreRuntime.smali` plus README.
- Apply over v0.3 Register Fix.

## Static validation / limits

- Confirmed stride is preserved in v13 and modulo reads v13.
- Existing invoke/range argument window is v0-v5; it does not overwrite v13.
- No Smali assembler, DEX build, Apktool M build or device test was run here.
- The screenshot's character-sprite appearance remains unconfirmed; request a fresh log if it persists after this correction. Do not claim this correction fixes unrelated sprite rendering.

## Immediate safety recommendation

If the user sees severe regression, revert to the last user-confirmed working baseline (v0.2 Register Fix) until the v0.3.1 correction is built and tested. Keep Fire, Cold, Poison and Shock untouched.
