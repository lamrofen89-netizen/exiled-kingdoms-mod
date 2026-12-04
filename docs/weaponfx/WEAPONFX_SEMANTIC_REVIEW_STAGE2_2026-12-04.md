# WeaponFX semantic review — stage 2
**Date:** 2026-12-04  
**Inputs:** `WeaponFX_full_results.zip`, `composite.zip`, `WeaponFX_Mask_Generator_Termux.zip`  
**Scope:** representative overlays for axe, blunt, staff, rod and ranged-bow geometry. No generated mask was modified.

## Method
- Parsed the per-frame TXT records and reconstructed each mask crop from the packed RGBA atlas.
- Composited the mask's A channel as a red overlay on the corresponding 140x140 original composite sprite frame.
- Inspected representative sheets for battleaxe, warhammer, greatstaff, wand, longbow ranged and greatbow ranged.
- Aggregated active frame count, emission point count and coverage-pixel count for representative base sheets.
- Read `masks_fast.py` classification/build logic and `masks_family.py` family-sharing logic.

## Representative sheet metrics
| Sheet | Active frames | Mean emission points/frame | Mean coverage pixels/frame |
|---|---:|---:|---:|
| Female mainhand axe | 64 | 23.8 | 27.6 |
| Female mainhand battleaxe | 64 | 29.7 | 51.3 |
| Male mainhand axe | 64 | 23.2 | 31.9 |
| Male mainhand battleaxe | 65 | 26.5 | 54.1 |
| Female mainhand hammer | 64 | 15.1 | 15.0 |
| Male mainhand hammer | 63 | 16.4 | 16.4 |
| Female mainhand maul | 65 | 30.7 | 53.8 |
| Male mainhand warhammer | 65 | 24.5 | 28.4 |
| Female mainhand staff | 65 | 19.3 | 19.3 |
| Male mainhand spiritstaff | 65 | 17.1 | 17.1 |
| Male mainhand staff | 65 | 18.5 | 18.6 |
| Female mainhand rod | 64 | 11.7 | 11.7 |
| Female mainhand wand | 65 | 14.6 | 14.5 |
| Male mainhand wand | 62 | 10.2 | 10.2 |
| Male longbow ranged | 20 | 30.8 | 44.0 |
| Male shortbow ranged | 20 | 20.0 | 19.9 |
| Female greatbow ranged | 20 | 31.8 | 42.6 |

## Findings
### Axe and blunt
- Battleaxe and maul representatives have denser head coverage than plain axe and hammer representatives.
- The overlays generally concentrate coverage around the head/striking end, with the shaft mostly excluded.
- Plain hammer and wand/rod variants are notably sparse compared with battleaxe/maul. This is not automatically wrong: the source silhouette and semantic mask weights differ, but these should remain on the manual review list.
- No systematic detached red coverage was apparent in the inspected representative sheets.

### Staff and rod
- Greatstaff coverage concentrates strongly around the saturated crystal/head component, consistent with the generator's gem detection branch.
- Plain staff/rod/wand coverage is substantially sparser. The generator uses a heuristic for plain staff/rod orientation; for a plain wand it explicitly treats the hand end as a guess and weights the full length more evenly toward the presumed tip.
- Therefore plain rods/wands are the largest semantic uncertainty in this stage. They should not be approved solely from successful pixel/format validation.

### Ranged bows
- Longbow ranged masks show denser coverage than shortbow ranged masks in the representative overlays.
- Bow coverage is symmetric around the principal-axis midpoint by design, allowing both limbs to receive emission.
- Whether the string should emit remains a design choice; this review does not infer a requirement to include it.
- Ranged atlas overlays appear geometrically coherent in the inspected longbow/greatbow examples.

## Continuity caveat
The maximum centroid/tip jumps computed from adjacent atlas cells are only triage signals. The cell-to-animation playback order must be verified before interpreting those values as temporal discontinuities. Do not edit masks based only on row-major neighbor distances.

## Decisions
- No masks changed.
- No generator changes made.
- No WFXM conversion, runtime integration, APK build or device test performed.
- Keep axe/blunt representatives as provisional; keep plain rod/wand as higher-priority semantic review candidates; bow string emission needs a product decision.

## Visual evidence
Generated local overlays (red = mask coverage):
- `composite_male_mainhand_battleaxe_overlay.jpg`
- `composite_male_mainhand_warhammer_overlay.jpg`
- `composite_male_mainhand_greatstaff_overlay.jpg`
- `composite_male_mainhand_wand_overlay.jpg`
- `composite_male_mainhand_longbow_ranged_overlay.jpg`
- `composite_female_mainhand_greatbow_ranged_overlay.jpg`

## Next step
Review the plain rod/wand masks against the original in-hand sprite and confirm whether their emission should cover the full shaft or only the tip. Then audit remaining axe/blunt/staff family representatives and only after that prepare the EWW-to-WFXM bridge.
