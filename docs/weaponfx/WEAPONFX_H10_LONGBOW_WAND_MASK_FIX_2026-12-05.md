# WeaponFX: H10 Longbow and Wand Mask Completion

Date: 2026-12-05

## Context

The H10 Alchemist Marelle fire-stock patch included WFXM assets for several shop weapons, but omitted the Oak Bow (`longbow`) and Willow Wand (`wand`) families. The user confirmed that the shortsword mask is working, while the Oak Bow and Willow Wand did not display WeaponFX.

## Source audit

The source batch `WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip` already contains both families for male and female characters:

- `male_mainhand_longbow.wfxm`
- `female_mainhand_longbow.wfxm`
- `male_mainhand_longbow_ranged.wfxm`
- `female_mainhand_longbow_ranged.wfxm`
- `male_mainhand_wand.wfxm`
- `female_mainhand_wand.wfxm`

The ranged longbow pair is a distinct 4x5 WFXM resource. The regular longbow and wand masks are 9x11 resources.

## Resolver finding

The baseline `WeaponFXAssetResolver.resolve(Character, int)` constructs the resource key from the character gender prefix and the exact equipment slot key, then checks the loaded AnimationSet name for that sprite slot. It does not provide a wand-to-rod alias. Therefore `wand` must remain a separate resource family from `rod`.

## Patch produced

Archive: `H10_Fire_WeaponFX_Longbow_Wand_Mask_Fix_2026-12-05.zip`

This additive archive preserves all files from `H10_Fire_Elemental_Weapon_Stock_Patch_2026-12-05.zip` and adds the six WFXM files listed above. Existing H10 map, items, weapons, fire damage assignments, and shortsword masks are retained unchanged.

Validation performed:
- WFXM magic/version/layout and payload lengths validated for all six added files.
- Regular masks: 9x11, 242,562 bytes.
- Ranged masks: 4x5, 49,012 bytes.
- ZIP CRC: PASS.

Not yet verified:
- APK build.
- In-game runtime rendering of Oak Bow and Willow Wand after installing this correction.
- Exact runtime selection of the ranged longbow AnimationSet on both genders.

## Next runtime checks

1. Equip Oak Bow with a male character and verify idle/equipped and ranged attack rendering.
2. Repeat with a female character.
3. Equip Willow Wand with male and female characters and verify the generic renderer resolves `mainhand_wand`.
4. Keep `wand` and `rod` separate during further asset integration.
5. The shortsword mask is already user-confirmed; do not alter it during this correction.
