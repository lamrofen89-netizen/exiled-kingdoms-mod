# WeaponFX Poison v0.3.1 — Light diagnostics

Date: 2026-12-08

## Purpose

Diagnose why the v0.3.0 green PointLight was not visible in the user's game screenshot. This is instrumentation only; it does not change light color, radius, particle behavior, or lifecycle.

## Patch

Archive: `WeaponFX_Poison_v0.3.1_light_diagnostics_2026-12-08.zip`

SHA-256: `ced765001f15fe35d122f64fd88a459e9f6ddba5b1184adb03a0e2363f4800dc`

Incremental patch; apply on top of v0.3.0.

Changed files:
- `WeaponFXGenericLayerRenderer.smali`: one-shot marker when the Poison light branch is reached.
- `WeaponFXPoisonLightRuntime.smali`: one-shot markers for method entry, null RayHandler, PointLight construction start and constructor success.

## Interpreting the log

- Missing `FXGENERIC Poison light branch reached`: renderer branch condition/path is not reached.
- Branch marker but missing `POISON LIGHT: updateFromMask reached`: callsite/dispatch issue.
- `RayHandler is NULL`: registration/lifecycle issue.
- `creating PointLight` without `constructor succeeded`: constructor failed; inspect adjacent renderer exception diagnostics.
- `constructor succeeded` but no visible light: investigate radius/color/world-coordinate scale and RayHandler rendering.

## Validation

- Python static checks passed: method boundaries, unique labels, branch targets and ZIP CRC.
- Apktool assembly, DEX verification and in-game test have not been performed.
- Baseline APIs for `PointLight` constructor and positional-light movement were checked against the project Smali baseline.

## Next test

Install v0.3.1 on top of v0.3.0, launch a level with a Poison weapon equipped, wait several seconds, then send the new `WeaponEnchantmentFX_log.txt` from `Download/Log_ek`. The one-shot markers should identify the failing stage without flooding the log.


## v0.3.1.1 assembler literal correction

User's Apktool M build reported `Invalid literal value: 8. Must be between -8 and 7, inclusive.`

Cause: diagnostic marker ID 8 used `const/4`, whose signed 4-bit literal range is -8..7. Changed only that instruction in `WeaponFXPoisonLightRuntime.smali` to `const/16 v2, 0x8`.

Corrected incremental archive: `WeaponFX_Poison_v0.3.1.1_const_literal_fix_2026-12-08.zip`

SHA-256: `77d15e271b16394f8a87b717faf3f03227f1882a4c6dbfdd19dfcac0ad088541`

Python validation: ZIP CRC passed; scan of const/4 literals in both patched Smali files found no out-of-range values. Apktool assembly and device test remain pending.
