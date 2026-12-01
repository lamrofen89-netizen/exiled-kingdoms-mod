# Stage 19 — Component-mask and weapon-axis audit

**Date:** 2026-12-01  
**Branch:** `weapon-enchantment-fx`  
**Status:** diagnostic only; no runtime integration

## Scope
Audited 759 occupied cells across 12 weapon atlases from supplied `sprites.zip`, using alpha threshold >8. Connected-component analysis and 2D PCA axis estimation were calculated for each selected occupied cell.

## Findings
- Across the 759 inspected occupied cells, largest connected component represented a median **54.3%** of alpha-mask pixels (quartiles 48.3%–64.7%). A largest-component-only mask frequently removes legitimate sprite fragments.
- Mean component count across sampled weapon atlases ranged from about 2.6 to 8.9; crossbow cells are especially fragmented.
- Controlled selected-cell comparisons (dagger, greatstaff, crossbow, battleaxe) show a minimum component size of 3 pixels preserves visually meaningful separated parts better than largest-only. This is a sample-level heuristic, not a universal semantic classifier.
- PCA orientation is computed, but very small/sparse masks and nearly isotropic masks can yield unstable axes. Axis direction is diagnostic and not yet a trustworthy pose/weapon orientation.

## v4 generator
`weapon_fire_mask_generator_stage19_v4.py` adds minimum component size, optional largest-component mode, PCA axis/elongation diagnostics, and optional spreading of flame anchors along the local PCA axis. Fire tongues remain screen-up.

## Selected samples
- Female dagger: 44 pixels, 2 components, largest 29 (66%).
- Female greatstaff: 390 pixels, 8 components, largest 142 (36%).
- Female crossbow: 261 pixels, 9 components, largest 157 (60%); min-size 3 retains 254 pixels.
- Male battleaxe: 261 pixels, 3 components, largest 131 (50%).

## Limitations
No universal component classifier; 3-pixel cutoff is a diagnostic candidate. No Java/Smali hooks, APK build/install, or in-game test. Native `fire_small.png` and `fire_medium.png` remain untouched.

Next: review component masks across more frames; test robust axis estimation on temporal frame sequences; then design runtime metadata/mask format only after broader validation.
