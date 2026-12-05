# WeaponFX Stage 24 — ranged mask path correction (2026-12-05)

## Baseline and inputs

- Smali baseline: user-supplied `EK ENB 3.0_src.zip`.
- Baseline SHA-256: `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`.
- WFXM resources: user-supplied `weaponfx.zip`.
- Resource archive SHA-256: `9c9933c2ccbb62797ba977d5efa847f65e980ef084f974ef6386a5fcedc94101`.
- Patch: `WeaponFX_RangedMaskPath_Fix_v1.zip`.
- Patch SHA-256: `5904f04e616c5a39676657588310f49cdd63a13ce7b597b7902fc06ff56b79a2`.

## Confirmed runtime chain

1. `CharacterSheet.A()` returns `mainhand_` + `CharacterInventory.k()`. It describes the equipped weapon key and does not append `_ranged` when the animation changes to the ranged atlas.
2. `WeaponFXAssetResolver.resolve()` builds `composite/<gender>_<weapon-key>` after validating the exact AnimationSet name at the sprite slot.
3. `WeaponFXFrameMapper.map()` detects the physical ranged atlas by its 560×700 texture dimensions, 140×140 region, and 4×5 grid. It packs the ranged-layout flag in bit 9.
4. `WeaponFXGenericLayerRenderer.draw()` decodes the ranged flag and correctly selects columns=4, rows=5. Before this fix, it then built the WFXM path from the unchanged equipped-weapon key without adding `_ranged`.
5. `WeaponFXGenericMaskCache.load()` validates the WFXM header and byte length against the requested grid. A main 9×11 WFXM resource therefore fails validation when requested as 4×5; no opaque points are returned and no weapon-bound particles are drawn.

This is the confirmed cause of the missing generic ranged mask: the live atlas is identified as ranged, but the mask resource name remains the non-ranged key.

## Correction

Modified only:

`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`

After extracting the basename from the composite key, the renderer now checks the already-decoded row count. When rows=5 (the 4×5 ranged layout), it appends `_ranged` before adding `.wfxm`. Main 9×11 paths (rows=11) are unchanged.

The existing `WeaponFXTemplateResolver` already contains canonical aliases for ranged Longbow, Greatbow, and Shortbow resources, including the supported Longbow variants. No resolver table change is needed.

## Important clarification: male Longbow base alias

The resolver maps `male_mainhand_longbow.wfxm` to `male_mainhand_arba.wfxm`. This was initially suspicious, but the supplied `weaponfx.zip` proves these two files are byte-identical (same size and SHA-256). This alias is not the ranged-mask failure and is not changed by this patch.

## Static validation

- Verified the six canonical ranged aliases for male/female Longbow, Greatbow, and Shortbow point to their corresponding ranged WFXM resources.
- Verified those ranged resources have WFXM v1 headers with 4 columns, 5 rows, 140×140 cells, and 49,012-byte file size.
- Verified the male Longbow main mask is 9×11 and 242,562 bytes.
- Verified the patch ZIP contains exactly one replacement file and its contents match the reviewed patched Smali.
- Static checks: PASS.

## Not yet done

- No Smali assembler was available in the execution environment.
- No DEX/APK build, install, launch, or device test was performed.
- Treat this as a statically reviewed patch candidate until the user rebuilds and tests it.

## Test plan

1. Apply the one-file patch to the exact baseline above.
2. Build the APK.
3. Equip Longbow and observe idle/mainhand animation: main 9×11 mask should remain unchanged.
4. Enter ranged/combat pose: renderer should request `male_mainhand_longbow_ranged.wfxm` or `female_mainhand_longbow_ranged.wfxm`, depending on character.
5. Check that the ranged mask follows the bow rather than the previous mainhand geometry.
6. Repeat with Greatbow and female Shortbow as regression checks because they use the same generic ranged-layout branch.
7. Capture `Download/Log_ek/WeaponEnchantmentFX_log.txt` only if a runtime failure remains.

## Next independent issue

Wand shadow contamination is separate. Its lower-intensity mask points must be reviewed frame-by-frame against the character/shadow preview. Do not apply a global Y cutoff: valid wand points can also occur in the lower part of a frame.
