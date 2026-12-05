# H10 Elemental WeaponFX Assets Integrated Patch
Date: 2026-12-05

## Purpose
Deliver an installable test patch containing the actual WFXM resources required by the eight elemental weapons added to Alchemist Marelle's H10 stock. This corrects the earlier stock-only patch, which changed the shop list but did not include the mask assets.

## Runtime asset path verified in Smali
- WeaponFXGenericLayerRenderer constructs the runtime path `weaponfx/<basename>.wfxm`.
- WeaponFXGenericMaskCache reads that path through `Gdx.files.internal(...)`.
- Therefore the APK asset tree must contain these files under `assets/weaponfx/`.
- This path is also consistent with the earlier Axe_of_the_Depths_RD_Mask_and_Torg_Shop_Patch.zip.

## Included resources
The integrated patch contains 16 real WFXM files: male and female variants for each key:
- rod
- staff
- dagger
- shortsword
- hammer
- maulrd
- shortbowrd
- zweihander2bl

The WFXM bytes are copied from WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip without conversion. Each file was checked for WFXM v1 magic/version, supported 9x11 or 4x5 layout, and expected byte length.

## H10 stock additions
H10.tmx object ID 87 (Alchemist Marelle) retains its previous stock and adds:
- 372 Wand of Scorching (rod)
- 381 Caduceus of Scorching (staff)
- 571 Vulcan Dagger (dagger)
- 582 Shortsword of Frost (shortsword)
- 591 Thunder (hammer)
- 595 Vulcan Maul (maulrd)
- 708 Vulcan Bow (shortbowrd)
- 737 Thunder (zweihander2bl)

## Patch artifact
`H10_Elemental_WeaponFX_Assets_Integrated_Patch_2026-12-05.zip`

SHA-256: `0f12f868c925ca55e087b0aa0ff01a6e9ed9f33cfac40d879b8f222f58fbbf07`

Contents:
- H10.tmx
- 16 files under assets/weaponfx/
- README_H10_Elemental_WeaponFX_Integrated_Patch.md

## Validation
- ZIP integrity test passed.
- H10.tmx XML parsing passed.
- H10 object ID 87 contains all eight new item IDs.
- All 16 WFXM files passed header/layout/length validation.
- APK build and in-game runtime test have NOT yet been performed.
- Asset presence does not by itself prove resolver selection or successful rendering for every weapon family; those require in-game tests.
