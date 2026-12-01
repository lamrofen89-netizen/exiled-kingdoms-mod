# Stage 16 — Procedural Fire v4 Asset Integration Patch (2026-12-01)

## Purpose
Prepared a texture-only integration patch for the already installed WeaponEnchantmentFX v1.6.2 runtime. The user asked for the procedural v4 textures to be integrated into the game. Shadow separation is intentionally postponed.

## Package
`WeaponEnchantmentFX_ProceduralFire_v4_AssetIntegration_patch.zip`
- `assets/data/sprites/effects/fire_small.png`
- `assets/data/sprites/effects/fire_medium.png`
- `README_INTEGRATION_v4.md`

The two textures replace the game's native `fire_small` and `fire_medium` strips. Each is RGBA 1680×140, 12 frames of 140×140. v1.6.2 uses these as the main fire and glow layer.

## Integration scope
- Texture files only. No Java/Smali or gameplay changes.
- Requires the working v1.6.2 runtime plus the existing v1.5 Character hook and Settings UI.
- Global replacement: other native game uses of fire_small/fire_medium may also change.
- Back up originals before merging; rollback is restoring the two PNGs.

## Validation
- Source v4 archive CRC: PASS.
- Integration ZIP CRC: PASS.
- Dimensions/frame count: PASS.
- Package SHA-256: `5502233e64543412849b7cc640e0a3fa7a9710a7d0041190576b76ebf47800bb`.
- APK build/install/in-game test: not performed.

## Next
User installs this asset patch with existing v1.6.2 and reports the in-game appearance. Tune generated fire texture and glow from gameplay screenshots/video before resuming mask/shadow separation.
