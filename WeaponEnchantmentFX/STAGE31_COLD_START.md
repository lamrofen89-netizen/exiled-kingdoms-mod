# Stage31 Cold Start — Mask-driven procedural pixel FX
Date: 2026-12-01
Branch: weapon-enchantment-fx

## User direction
The FX must be attached to the procedural generator and use weapon silhouette masks. Photorealistic fire is not required: use sparse elemental pixels constrained to the weapon mask. Upgrade +1 gets a restrained contour glow; +6 gets a stronger contour and a few bright accents.

## Current baseline supplied
- Archive: `EK ENB 3.0_src.zip`
- Relevant existing Smali:
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXSmaliRuntime.smali`
  - `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali`
- The current procedural renderer creates a free-standing 48x88 flame silhouette and is not mask-driven.
- The source archive contains Smali only; no weapon PNGs, atlas files, or researched mask dataset were present.

## Patch 1 prepared
Offline Python generator: `WeaponEnchantmentFX_ProceduralMask_Patch1.zip` (created locally in this dialogue; not yet committed here).
- Extracts silhouette from sprite alpha (threshold configurable, default 16).
- Generates sparse elemental pixels clipped to silhouette.
- Tier 0: interior elemental pixels.
- +1: restrained one-pixel contour.
- +6: brighter contour, sparse adjacent pixels and occasional accents.
- Elements: fire, lightning, poison, ice, shadow.
- Does not alter original weapon art; outputs transparent overlay and composite preview.
- Validation: Python test PASS on synthetic sword mask, five elements and tiers 0/1/6.
- ZIP integrity and local Python execution completed. This is an offline prototype only, not a game/runtime patch.

## Important constraints / next steps
1. Obtain the researched weapon sprite/mask archive or source atlas from prior stages. It is not in the supplied Smali ZIP or current local workspace.
2. Run Patch 1 against real sprite/mask assets and inspect representative weapons (flamberge, swords, axes, hammers, bows).
3. Tune mask cleanup: remove shadow/fragment noise, preserve silhouette, test alpha threshold and component filtering.
4. Export compact runtime masks or mask-derived pixel data.
5. Integrate the mask-driven output into the existing procedural runtime. Do not retain the free-standing flame shape as the default visual.
6. Runtime master switch remains OFF by default until the in-game test verifies render, placement and performance.
7. Keep +1/+6 as visual thresholds: +1 subtle contour, +6 stronger but not sprite-obscuring.

## No claims
No Smali assembly, DEX conversion, APK build, install or in-game test was performed. No real weapon masks were processed because their source archive is currently missing.
