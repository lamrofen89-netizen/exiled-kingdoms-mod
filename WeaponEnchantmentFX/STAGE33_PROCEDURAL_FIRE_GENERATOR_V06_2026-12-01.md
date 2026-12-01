# Procedural Fire Generator Prototype v0.6 — 2026-12-01

## Why v0.5 was not accepted visually
Gameplay video still shows a tapered rectangular/conical mass. v0.5 removed scanline-driven center drift but did not solve silhouette. Treat v0.5 as a motion experiment, not a visual success.

## Generator direction
A Python offline prototype preserves the runtime frame size (48x88 RGBA) and changes the silhouette:
- Main body begins around 25% of image height, not at the top.
- Three separate animated tongues with different offsets, heights, width profiles, and oscillation.
- Lower body remains broad and connected; tongues extend upward independently.
- Frame index is deterministic, so repeated frame number produces the same output.
- Warm palette and transparent perimeter retained.

## Prototype artifact
ZIP: `WeaponEnchantmentFX_ProceduralFireGenerator_v0.6_Prototype.zip`
SHA-256: `7df871e6774add5b06bc37e7cfc8f973936f9d3001440b6defea7bd1a8ab48de`
Contains Python prototype, 16-frame contact sheet, dark-background preview, GIF and README.

## Status / next
Python prototype preview generated. This is not a Smali patch, has not been assembled or game-tested. Next: port silhouette math into Smali helper methods using integer-friendly calculations and low-register-safe locals; retain Pixmap clear/Texture cache/update path. Validate visual geometry first, then replace wall-clock animation phase with ENB game-time source after exact API audit.
