# H10 elemental test stock removal
Date: 2026-12-08

## Decision
The user explicitly discontinued the H10 Alchemist Marelle elemental WeaponFX test stock. The dedicated test stock and its custom fire-only item variants are obsolete and must not be reintroduced.

## Historical purpose
The 2026-12-05 H10 test-stock work added test weapons to Marelle's shop to exercise weapon-family masks and elemental WeaponFX. Eight shop items were assigned isolated `ekmod_h10_fire_*` WeaponStats IDs so shared weapon-stat records would not be changed. This was an isolated visual test harness, not a permanent gameplay feature.

References:
- [Initial H10 test-stock update](H10_ALCHEMIST_WEAPONFX_TEST_STOCK_2026-12-05.md)
- [H10 elemental test-stock selection](WEAPONFX_H10_ELEMENTAL_TEST_STOCK_2026-12-05.md)
- [H10 fire elemental stock patch](WEAPONFX_H10_FIRE_ELEMENTAL_STOCK_2026-12-05.md)
- [H10 longbow/wand mask completion](WEAPONFX_H10_LONGBOW_WAND_MASK_FIX_2026-12-05.md)
- [H10 elemental assets integrated patch](WEAPONFX_H10_ELEMENTAL_ASSETS_INTEGRATED_PATCH_2026-12-05.md)

## Data cleanup patch v0.1
Archive: `H10_Elemental_Test_Stock_Removal_v0.1.zip`
SHA-256: `22e4f4a4a0192d4e23b7600421a55dca8d02a7aade90abaa4e86968b26b9baa4`

Only `items.txt` and this README are included. The following eight entries were restored to base names and existing weapon-stat keys:

| Item ID | Name | WeaponStats key |
|---:|---|---|
| 370 | Willow Wand | `wand_1` |
| 380 | Staff of Force | `staff_1` |
| 501 | Iron Dagger | `iron_dagger` |
| 502 | Iron Shortsword | `iron_shortsword` |
| 582 | Shortsword of Frost | `ice_shortsword` |
| 591 | Thunder | `hammer_shock` |
| 603 | Oaken Bow | `long_bow` |
| 737 | Thunder | `greatsword_thunder` |

All eight restored keys exist in the current supplied `weapons.txt`. No `ekmod_h10_fire_*` reference remains in the patched `items.txt`. `weapons.txt` requires no edit because the current copy already contains the base definitions and no custom H10 definitions.

## H10 map cleanup v0.2: completed

The user supplied the current `H10.tmx`. A narrow edit changed exactly one `shop_items` property for Alchemist Marelle.

Restored list:
`5000,5002,5006,5008,5009,5010,6002,301,302,370,380,300,440,5015`

Removed temporary IDs:
`501,502,603,372,381,571,582,591,595,708,737`

Patch: `H10_Elemental_Test_Stock_Removal_v0.2.zip`
SHA-256: `2792c4f3f1ff3e247d11596a0c225da2ebb947a870eb88fb23cd84121531d9bf`

The ZIP contains only `H10.tmx` and README. The source XML was checked: exactly one target property matched and was replaced; all other map content was preserved by a single string-level property replacement; ZIP CRC passed.

The user installed the cleanup and explicitly confirmed: **“Краши ушли.”** Treat the H10/Marelle cleanup as user-runtime-confirmed. This does not establish that every unrelated WeaponFX diagnostic in historical logs is resolved.

## Boundaries
- Do not remove the WeaponFX engine, Fire effect, WFXM masks, or legitimate vanilla elemental weapons.
- Do not change ItemManager, InstanceId allocation, ownership, Java bridge, or equipment logic.
- Do not delete the historical dated documents; they remain records of the now-retired test harness.
- Do not treat the data patch as runtime-tested. No Apktool build or in-game test was performed.
