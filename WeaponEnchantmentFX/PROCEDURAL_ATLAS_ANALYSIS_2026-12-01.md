# Procedural Weapon FX — Atlas Inventory / Python Preflight
Date: 2026-12-01

## Source
- User-provided `graphics.zip`, analyzed offline with Python.
- Atlas: `graphics/items.pack` and referenced atlas PNG pages.

## First-pass findings
- Parsed **1,190 atlas region entries** from `items.pack`.
- Found **123 unique weapon-like named regions** via a broad name heuristic (axe, battleaxe, club, dagger, dirk, hammer, mace, maul, bow, staff, sword, blade, scimitar, hatchet, greataxe, spear, weapon_).
- Weapon sprites are generally **64×64 RGBA atlas crops**, often with meaningful transparency.
- Alpha threshold `alpha > 16` cleanly isolates the silhouette for the tested crops.
- Contact sheet shows base weapon sprites and elemental variants with baked backgrounds/glow/fire/ice/poison/shock. Those effect variants are not reliable ground truth for procedural masks.

## Sample alpha / geometry observations
Representative base sprites: `axe1`, `dirk`, `hammer1`, `longbow`, `weapon_longsword1`, `weapon_shortsword1`, `weapon_dagger1`, `staff0`, `weapon_bow`.
- Alpha silhouette is a useful first segmentation layer.
- PCA yields a dominant axis for elongated weapon sprites but its sign is ambiguous (which endpoint is blade/handle); branched shapes such as bows, axes and hammers reduce reliability.
- PCA elongation is a confidence feature, not a weapon-type classifier. Representative values: dirk ~23, longsword ~13, hammer ~8, axe ~7, longbow ~3.2, bow ~4.2 (threshold/crop dependent).
- Alpha silhouette includes the whole weapon: blade/head, handle, guard and ornaments. It cannot alone identify the elemental region.
- Color-only heuristics are risky. Classification should combine silhouette geometry, principal-axis projection, local width profile, hue/saturation/brightness and shape priors.

## Artifacts created locally
- `analyze_weapon_atlas.py`: reproducible offline parser/extractor/contact sheet and alpha/PCA/color-stat preflight (Pillow + NumPy).
- `weapon_contact_sheet.jpg`: overview of 123 weapon-like regions.
- `inventory.json` / `inventory.txt`: region metadata and analysis statistics.
- `samples/`: selected source crops and alpha-mask debug images.
- Research ZIP is available in this conversation: `ProceduralWeaponFX_Research_2026-12-01.zip`.

## Next experiment
1. Refine weapon naming and semantic deduplication while retaining atlas entries.
2. Add connected-component analysis, skeleton/centerline, projected width profile, endpoint scoring.
3. For swords/daggers/staffs, test endpoint inference from blade taper, metal-color regions and guard/handle colors.
4. For axes/hammers, use branched head-vs-shaft logic rather than a single axis.
5. For bows, classify curved limbs and string/grip separately.
6. Generate human-reviewable region overlays before claiming automatic blade/head segmentation.
7. Prototype procedural flame offline only on reviewed masks/anchor maps.

No Android runtime code, Smali patch, DEX conversion, APK build, or in-game test was performed.


## Projection/endpoint experiment (exploratory, not final classifier)
- PCA-axis projection divided into coarse bins with a brown-pixel endpoint score was tested.
- It produced plausible handle-end guesses on some examples (longsword/staff/axe) but weak or zero signal on dirk, short sword and dagger. Hammer/axe head geometry makes blade-style segmentation invalid.
- Diagnostic overlays use orange for guessed handle, yellow for a guard band, cyan for candidate region. These are coarse debug labels only and must not be used as runtime masks.
- Palette endpoint scoring is auxiliary, not primary segmentation. Next: width profiles, connected components, skeleton branch points, edge/guard detection, type-specific models and confidence/manual metadata for uncertain sprites.
- Added exploratory script: `WeaponEnchantmentFX/tools/segmentation_projection_experiment.py`.
