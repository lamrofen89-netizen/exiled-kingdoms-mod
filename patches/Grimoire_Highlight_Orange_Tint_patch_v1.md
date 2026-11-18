# Grimoire Highlight Orange Tint — v1

**Status:** patch prepared; static source match verified. APK build and in-game visual confirmation are not recorded.

## Artifact

- ZIP: `Grimoire_Highlight_Orange_Tint_patch_v1.zip`
- ZIP SHA-256: `ed3359f8731ffedf00cf64a490536900e8bd8b0bc2382c047394a4b9dd6727bb`
- Payload files: 1
- Payload file: `smali/net/fdgames/UI/Windows/GrimoireGearV5$GearSlot.smali`
- Modified file SHA-256: `9ef02f37b965843acc4f53307416347735de3f390f687b71f3fc5ef0687152d1`

## Change

A small hue adjustment to the Hero Grimoire's slot halo tint:
- green channel: 0.80 → 0.72
- blue channel: 0.38 → 0.30
- red channel unchanged at 1.0

No changes to selection logic, animation, geometry, alpha, or other Grimoire behavior.

## Base and verification

- Base archive: latest user-supplied `smali.zip` in the 2026-11-19 continuation.
- Base SHA-256: `5f7694de5fa21fc5292269dffca84881adf851883ec5a8c623057cf138f8dd98`
- The patched file in the ZIP is byte-for-byte identical to the corresponding file in that supplied archive.
- Static inspection only. No APK build or runtime test is claimed.

The ZIP contains only the one modified Smali file. The binary patch archive is not hosted in this repository unless separately uploaded.
