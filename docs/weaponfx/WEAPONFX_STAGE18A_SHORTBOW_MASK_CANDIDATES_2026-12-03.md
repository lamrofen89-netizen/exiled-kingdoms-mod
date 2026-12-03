# Stage18A — shortbow mask candidates (2026-12-03)

## Accepted source and runtime boundary
- Source baseline: `EK ENB 3.0_src(20261203-153045).zip`
- SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`
- Existing sword renderer is already operational (Stage61); its probe, renderer, WFXM cache, dynamic-light lifecycle, glow and Character hooks must remain unchanged.
- Exact hook contract verified in the baseline: `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, spriteIndex, x, y, width, height)`, called from two draw paths in `Character.smali`. The current probe is male zweihander-only.
- Projectile rendering is separate in `Projectile.a(Batch)`; it draws each projectile TextureRegion using the projectile's `angle`. Arrow fire must be a separate follow-on hook, not conflated with the bow sprite renderer.

## Stage18A output
Archive: `WeaponFX_Stage18A_Shortbow_Mask_Candidates.zip`
SHA-256: `b6dea53c2f40264a6067cc18408421eeff59b9bec63e309fe6999aaa9d105365`

Generated with Python/Pillow from the supplied RGBA composite atlases:
- Main shortbow atlas: 1260×1540, 9×11 cells, 99 frames.
  - Output: `male_mainhand_shortbow.wfxm`
  - 69 non-empty frames; 3,578 mask points.
  - SHA-256: `9b7c5f4aa955eca0d2ce0571553c19ddaad6a4c31992baea271b9953a205fd3d`
- Ranged shortbow atlas: 560×700, 4×5 cells, 20 frames.
  - Output: `male_mainhand_shortbow_ranged.wfxm`
  - 20 non-empty frames; 1,254 mask points.
  - SHA-256: `b854a8b5aec3e6150078cdc2067c761f23b808f1d7903b81c5b37f2f55c7fda5`
- Each cell is 140×140. Mask bits are set where source alpha >= 32.
- WFXM byte layout was matched to the existing v1 asset: 12-byte header, 2,450 bytes per frame, MSB-first bit packing. Main atlas file size 242,562 bytes; ranged atlas 49,012 bytes.
- Preview PNGs, JSON frame report, and reproducible Python generator are included.

## Important limitation
These are raw alpha-derived candidate masks, not curated emission masks. They have not yet been visually tuned for flame distribution. The existing zweihander WFXM is a curated sparse emission mask, not a raw silhouette. The current `WeaponFXMaskCache` hardcodes the zweihander asset path and 9×11/99-frame layout. Therefore Stage18A is an asset-generation milestone only; it is not a runtime patch and does not make the bow burn yet.

## Stage18B implementation plan
1. Add an isolated shortbow cache that selects the correct mask by the live TextureRegion texture dimensions (1260×1540 vs 560×700) and decodes 9×11 vs 4×5 UV cells.
2. Add a dedicated ShortbowFireRenderer copied/adapted from the proven mask-bound sword particle path, with no writes to the sword classes.
3. Extend the existing helper with an exact `mainhand_shortbow` asset-key/index branch while preserving the zweihander branch byte-for-byte where practical.
4. Add an isolated projectile fire helper after confirming the exact projectile sprite identity/name and draw transform. Reuse the game's animated `fire_small` effect; rotate/scale from the verified projectile angle and avoid affecting non-arrow projectiles.
5. Assemble and test through Apktool M on device before calling the effect operational.

## Validation
- Python verified both source dimensions and atlas grids.
- WFXM sizes match the header/frame layout; archive CRC passed.
- Source alpha threshold and frame point counts recorded in `report.json`.
- No Smali assembly, Apktool build, APK install, launch, or device test was performed.
