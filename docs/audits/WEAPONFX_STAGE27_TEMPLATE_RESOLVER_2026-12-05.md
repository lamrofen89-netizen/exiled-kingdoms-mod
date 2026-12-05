# WeaponFX Stage27: Generic Renderer template alias resolver
Date: 2026-12-05

## Implementation

Added a narrow alias lookup immediately after Generic Renderer constructs `weaponfx/<SpriteKey>.wfxm` and before `WeaponFXMaskTransform.getPoints(...)`.

New helper:
`net/fdgames/mod/weaponfx/runtime/WeaponFXTemplateResolver.smali`

Hook:
`WeaponFXGenericLayerRenderer.draw(...)`

The helper maps 161 exact incoming resource paths to 49 canonical WFXM resource paths. Unknown paths fall back unchanged to the original path.

## Compatibility boundaries

- No changes to `WeaponFXFrameMapper`, `WeaponFXMaskTransform`, particle sampling, dynamic light or cache implementation.
- No edits to Zweihander or Shortbow renderer/cache classes.
- Existing Battleaxe atlas-name handling in `WeaponFXAssetResolver` is unchanged.
- Alias mapping is based on the 161-member registry and exact WFXM equivalence established in the template-library audit.

## Candidate patch

`WeaponFX_TemplateResolver_Stage27_Candidate_2026-12-05.zip`

SHA-256: `d0d83146e708e68931308c81fe6cece8df5b5dad62d2fc764fb04437fae73251`

Contents: 49 canonical WFXM assets, registry JSON, helper Smali, one-file Generic Renderer modification, offline test and README.

## Tests

PASS:
- 49 canonical template hashes.
- 161 alias mappings.
- All alias targets resolve to a declared canonical asset.
- Helper Smali contains all registry mappings.
- Renderer contains exactly one resolver call, before mask point lookup.
- Method start/end counts balance.
- No duplicate labels.
- No non-range invoke with more than five argument words.
- Offline Python test script passes.
- ZIP CRC passes (54 entries).

Not performed:
- Smali assembly (no smali/apktool assembler available in the current environment).
- APK build, install or in-game runtime test.

Therefore Stage27 is a static candidate only. Do not mark runtime integration accepted until assembled and exercised in game.

## Important pending work

1. Assemble against the exact current Smali source and resolve any assembler diagnostics.
2. Build/install and test a matrix covering canonical and alias keys, both genders, mainhand/offhand, 9x11 and 4x5 layouts.
3. Re-test Battleaxe, while preserving Zweihander and Shortbow accepted paths.
4. Fix Wand shadow at source alpha/geometry level separately; Stage27 does not alter Wand geometry.
