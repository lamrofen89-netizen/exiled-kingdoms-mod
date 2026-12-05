# H10 Fire-Elemental Weapon Stock Patch
Date: 2026-12-05

## Result
After the user confirmed that male and female WFXM masks load in-game, the H10 Alchemist Marelle stock was audited. All 13 weapons currently listed in her shop now deal fire damage.

## Changed data
The patch includes:
- `H10.tmx` - preserves Marelle's complete current shop list.
- `items.txt` - redirects eight shop items to isolated custom weapon-stat IDs and updates their display names to match fire damage.
- `weapons.txt` - adds eight `ekmod_h10_fire_*` records. Existing shared weapon-stat records are not modified.
- 16 WFXM files under `assets/weaponfx/` - male and female masks for rod, staff, dagger, shortsword, hammer, maulrd, shortbowrd and zweihander2bl.

## Fire damage audit
| Item ID | Shop name | Fire damage |
|---:|---|---|
| 370 | Willow Wand of Flame | Primary damage type: fire |
| 380 | Flame Staff of Force | Primary damage type: fire |
| 501 | Iron Dagger of Embers | +2 fire |
| 502 | Iron Shortsword of Embers | +2 fire |
| 603 | Oaken Bow of Embers | +3 fire |
| 372 | Wand of Scorching | Existing primary fire |
| 381 | Caduceus of Scorching | Existing primary fire |
| 571 | Vulcan Dagger | Existing +2 fire |
| 582 | Shortsword of Embers | Former +2 cold converted to +2 fire |
| 591 | Flame Hammer | Former +3 shock converted to +3 fire |
| 595 | Vulcan Maul | Existing +2 fire |
| 708 | Vulcan Bow | Existing +3 fire |
| 737 | Flame Greatsword | Former +5 shock converted to +5 fire |

## Validation and limitations
- All 13 shop weapons resolve to item and weapon-stat records.
- Every one of the 13 has primary damage type `f` or secondary damage type `f`.
- Eight new weapon-stat IDs are unique and used only by the intended shop items.
- H10 XML parsing and ZIP CRC checks passed.
- The previous 16 male/female WFXM assets are retained unchanged.
- The user has confirmed successful in-game loading of both male and female masks. Damage behavior from this new data patch has not yet been tested in-game.
- APK build was not performed.
