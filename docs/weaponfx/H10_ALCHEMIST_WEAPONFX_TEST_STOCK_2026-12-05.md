# H10 Alchemist Marelle — WeaponFX test stock update (2026-12-05)

## Map edit

Source: supplied `H10.tmx`. Alchemist Marelle is object ID 87, spawn key `alchemist_marelle`.

Only her `shop_items` property was changed. Original shop modifier (0.8), spawn, conversation, schedule, faction and all other map data remain unchanged.

Added:
- `501` — Iron Dagger; weaponstats `iron_dagger`; sprite family `dagger`.
- `502` — Iron Shortsword; weaponstats `iron_shortsword`; sprite family `shortsword`.
- `603` — Oaken Bow; weaponstats `long_bow`; sprite family `longbow`.

Already present and retained:
- `370` — Willow Wand; weaponstats `wand_1`; sprite family `wand`.
- `380` — Staff of Force; weaponstats `staff_1`; sprite family `staff`.

New shop list:
`5000,5002,5006,5008,5009,5010,6002,301,302,370,380,501,502,603,300,440,5015`

## Patch artifact

- `H10_Alchemist_WeaponFX_Test_Stock_Patch.zip`
- SHA-256: `63fb2e0ed8d1f52b721220673aff2f6bb29b38daee7b23fcf307339567738c8d`
- Contains only `H10.tmx` and this patch README.
- XML parse passed; ZIP CRC passed.
- Patch adds the three missing stock entries. It does not modify Smali or runtime renderers.

## Corresponding mask resources

The 161-file WFXM batch contains the male mainhand resources for:
- `male_mainhand_dagger.wfxm`
- `male_mainhand_shortsword.wfxm`
- `male_mainhand_longbow.wfxm`
- `male_mainhand_staff.wfxm`
- `male_mainhand_wand.wfxm`

The selected three additions therefore provide basic in-game test items for three additional weapon shapes. The existing wand and staff entries provide two more test cases without changing the map inventory beyond the additions above.

## Runtime validation status

Previously evidenced runtime paths:
- Zweihander: dedicated Stage61 path.
- Shortbow: dedicated Stage18B path.
- Battleaxe-family generic renderer: Stage22/23 generic path; successful generic draw records were present in the latest diagnostic log.

Do not infer that every visual variant in these families has been tested. The following families remain without confirmed in-game mask validation in the current project record:
- Dagger
- Shortsword
- Longsword
- Greatsword (distinct sprite family from zweihander)
- Longbow and greatbow
- Staff, greatstaff and spiritstaff
- Wand and rod
- Axe variants (single-hand axe family)
- Hammer and warhammer
- Mace
- Maul
- Offhand axe and offhand shortsword
- Female weapon sheets/variants generally

Axe of the Depths has a separate candidate patch, but it is not counted as broad validation of the axe/battleaxe families.

## Test sequence

1. Install the map patch.
2. Visit H10 during Marelle's day schedule and confirm the three new entries appear in her shop.
3. Buy/equip Iron Dagger, Iron Shortsword and Oaken Bow separately.
4. Test idle, movement and attack animations; capture WeaponFX log.
5. Then test the already-stocked Willow Wand and Staff of Force.
6. Confirm exact resolved asset key, live texture dimensions, decoded frame index, non-empty point count and successful Generic Renderer draw for each weapon.

No APK build, install or in-game test was performed by the assistant.
