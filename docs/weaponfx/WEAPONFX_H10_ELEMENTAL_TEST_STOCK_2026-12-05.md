# H10 Alchemist Marelle: elemental WeaponFX test stock (2026-12-05)

## Purpose

Add eight weapons with verified elemental damage to Alchemist Marelle's H10 shop. Selection was cross-checked from `items.txt` (`item_ID`, `weaponstats`, `sprite`) against `weapons.txt` (damage fields) and the 161-entry WFXM batch.

## Selected weapons

| Item ID | Weapon | Weapon stats | Damage | Sprite / mask key |
|---:|---|---|---|---|
| 372 | Wand of Scorching | `wand_fire_1` | fire 4–6 | `rod` / `male_mainhand_rod.wfxm` |
| 381 | Caduceus of Scorching | `staff_fire_1` | fire 5–9 | `staff` / `male_mainhand_staff.wfxm` |
| 571 | Vulcan Dagger | `fiery_dagger` | physical 1–3 + fire 2 | `dagger` / `male_mainhand_dagger.wfxm` |
| 582 | Shortsword of Frost | `ice_shortsword` | physical 2–5 + cold 2 | `shortsword` / `male_mainhand_shortsword.wfxm` |
| 591 | Thunder | `hammer_shock` | physical 5–6 + shock 3 | `hammer` / `male_mainhand_hammer.wfxm` |
| 595 | Vulcan Maul | `maul_fire` | physical 6–14 + fire 2 | `maulrd` / `male_mainhand_maulrd.wfxm` |
| 708 | Vulcan Bow | `vulcan_bow` | physical 3–7 + fire 3 | `shortbowrd` / `male_mainhand_shortbowrd.wfxm` |
| 737 | Thunder | `greatsword_thunder` | physical 6–15 + shock 5 | `zweihander2bl` / `male_mainhand_zweihander2bl.wfxm` |

All eight sprite keys have corresponding male and female WFXM entries in `WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip`.

## Shop change

Only `shop_items` on H10 object ID `87` (`alchemist marelle`) is changed. The original stock is preserved. Earlier test stock is also retained: IDs `501`, `502`, and `603` (Iron Dagger, Iron Shortsword, Oaken Bow). The eight new IDs are appended: `372,381,571,582,591,595,708,737`.

## Validation and limits

- XML parsed successfully after editing.
- Shop list contains no duplicate item IDs.
- Patch archive CRC check passed and contains only `H10.tmx` plus this README.
- The WFXM file existence is verified; runtime rendering for these eight families is not yet confirmed by this stock patch.
- APK build and in-game test were not performed.

## Installation

Back up the existing H10 map file, replace it with the patched `H10.tmx`, then rebuild the APK. Equip each weapon in game to test its corresponding resolver/mask branch.
