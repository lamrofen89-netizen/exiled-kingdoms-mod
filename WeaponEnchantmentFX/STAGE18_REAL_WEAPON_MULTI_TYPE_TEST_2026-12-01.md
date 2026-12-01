# Stage 18 — Real Weapon Multi-Type Fire Mask Test

**Date:** 2026-12-01  
**Branch:** weapon-enchantment-fx  
**Status:** diagnostic prototype only; no runtime integration

## Goal
Test Stage 17B mask-driven overlay on several actual weapon sprites and reduce the broad pink/magenta halo seen in v2. Native fire_small.png and fire_medium.png remain unchanged.

## Samples
Eight atlases from supplied sprites.zip were inspected. The selected 140x140 occupied cell was the cell with greatest alpha>8 pixel count. This is a reproducible diagnostic selection rule, not a canonical frame claim.

- female dagger: 44 alpha pixels
- male hammer: 108
- female greatstaff: 390
- male longsword: 164
- female crossbow: 261
- male maul: 227
- female wand: 36
- male battleaxe: 261

Low counts on dagger/wand indicate sparse masks and weak test cases.

## v2 finding
The v2 overlay generated attached tongues but the broad glow appeared pink/purple and diffuse at sprite scale.

## v3 changes
- reduced attachment dilation and glow radius/contribution
- reduced flame sampling density
- warmer red-orange outer edge and yellow-hot contact
- screen-up direction retained
- alpha-only masks; largest component by default, optional all components
- output strip, GIF, mask and contact sheet

## Result
v3 reduces the diffuse halo and localizes the fire. Still diagnostic: selected cells vary in sparsity, largest component can omit legitimate weapon parts, and some atlases show multiple visible disconnected pieces. No universal shadow/component classifier is established.

## Limitations / next
1. Atlas cells selected by alpha count, not verified chronology.
2. Largest-component masks may omit valid parts.
3. Flame is screen-up, not weapon-axis or gameplay-orientation aware.
4. No runtime hook, Java/Smali, APK build/install, or in-game test.
5. Native fire texture assets are not replaced.

Package: ProceduralWeaponFX_Stage18_MultiTypeTest.zip (local diagnostic package).
