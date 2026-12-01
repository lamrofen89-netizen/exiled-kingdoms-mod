# Stage31 — Procedural Fire Core Prototype
Date: 2026-12-01
Branch: weapon-enchantment-fx

## Decision
Stage30 sprite overlay was confirmed working in-game, but it is only a renderer feasibility test and its actor-relative placement is not weapon-accurate. Offline sprite geometry refinement is stopped. Stage31 begins the actual procedural-fire path.

## Prototype
Created dependency-free Java core: `ProceduralFireCore.java`.
- Raster size: 48x88
- Output: transparent RGBA pixel array (0xRRGGBBAA)
- tapered flame envelope
- animated center drift
- multi-frequency edge turbulence
- widening tongue modulation
- soft outer alpha and brighter inner core
- deterministic seed

## Validation
- Java compile succeeded.
- Java smoke test succeeded: dimensions, non-empty alpha, and time-dependent output verified.
- Python preview mirror produced 12-frame contact sheet and enlarged sample.
- 24-frame offline sample showed changing pixels and variable alpha coverage.

## Package
`WeaponEnchantmentFX_Stage31_ProceduralFireCore_v0.1.zip`
SHA-256: `d230e59361d3b8bdbbfc5405e055bfd1b2e1568838d884251a8fa26ea8df25bb`

## Not integrated / not verified
- No Smali runtime bridge.
- No Pixmap/Texture creation in EK.
- No mask sampling or weapon transform anchor.
- No APK build/install/in-game test of procedural output.
- This is a procedural raster silhouette, not yet a full particle/fluid simulation.

## Next Stage32
Create a minimal runtime bridge: Pixmap RGBA8888 -> generated pixel writes -> Texture cache -> Batch draw. Rate-limit texture regeneration and preserve the sprite test toggle until the procedural path is independently confirmed. Do not return to sprite geometry tuning.
