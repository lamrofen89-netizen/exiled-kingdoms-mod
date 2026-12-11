# WeaponFX Spirit Sacred Flow Visibility v0.3.2 — 2026-12-11

## User test result

The user tested Sacred Flow v0.3.1 in game and reported: the moving stars are visible only at maximum camera zoom. A 15.8-second gameplay recording was supplied and inspected. At ordinary zoom, the moving glints are tiny and difficult to distinguish from the weapon sprite.

## Root cause

In `WeaponFXSpiritSacredFlowRuntime.draw()`, the star footprint was calculated as:

`((scaleX + scaleY) / 2) * 0.018`

The values passed as scaleX/scaleY are renderer scale factors, not the weapon's pixel width and height. The 0.018 multiplier therefore produces a very small world-space primitive. The visual size shrinks further with camera zoom, explaining why the effect becomes apparent only at maximum zoom.

## Patch v0.3.2

- Archive: `WeaponFX_Spirit_Sacred_Flow_v0_3_2_Visibility_2026-12-11.zip`
- SHA-256: `262381390c27396ea1eaab8c6affe30534a2dd67de0f8a02f5793901fb84b0f4`
- Base: Sacred Flow v0.3.1 literal-fix patch.
- Changed only the star size multiplier from `0.018f` to `0.09f` (5x).
- Star count, travel phase, speed, nearest transformed WFXM point selection, Sacred Bridge, Burst, particle pool and lighting are unchanged.
- Intended as an isolated visibility test, not a final visual tuning.

## Static validation

- ZIP contains README and the two Sacred Flow/Bridge Smali files.
- Method balance checked.
- 35c register-list bounds checked.
- No register or invoke changes were introduced.
- Exact changed Smali line verified.

## Not verified

- No Smali assembly, Apktool build, APK build, install or device test was performed.
- User must compare normal and maximum zoom after installation.

## Next tuning

If 0.09f is still too small, avoid blindly multiplying again. Inspect actual rendered weapon scales and establish a minimum world-space star footprint, while keeping the primitive proportional to weapon size. If 0.09f is too large, tune between 0.06f and 0.09f.
