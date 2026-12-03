# WeaponFX Universal Pipeline — Stage 2 composite inventory (2026-12-03)

## Inputs
- `composite.zip` SHA-256: `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`
- 406 ZIP entries, CRC PASS, 402 PNG files.
- Library `items.txt`: 1,179 WEAPON rows, 62 unique weapon sprite IDs.
- Every one of the 62 IDs has a male mainhand composite PNG; 60/62 also have female PNGs. Female exceptions: `dualas`, `zweihanderdual`.

## Verified sprite layout
- Mainhand composites are 1260x1540, dividing into 9x11 frames of 140x140.
- Runtime FX diagnostics independently report 140x140 regions and UV dimensions 1/9 by 1/11.
- Ranged composite sheets include 560x700 (4x5) images.
- The six representative masks preserve all 99 frames and their original alignment.

## Representative assets processed
- Straight longsword: `composite/male_mainhand_longsword.png`
- Zweihander / greatsword: `composite/male_mainhand_zweihander.png`
- Axe: `composite/male_mainhand_axe.png`
- Staff: `composite/male_mainhand_staff.png`
- Hammer: `composite/male_mainhand_hammer.png`
- Dagger: `composite/male_mainhand_dagger.png`

## Flamberge finding
- The literal word `flamberge` does not occur in the item table.
- `longswordfr` is used by Winter Wail, Lament and Ancestral Blade of the Deer, all with `sword_ice_*` weaponstats.
- Visual comparison shows `longswordfr` has the same straight geometry as the ordinary longsword. It is an ice/frost variant, not a wavy blade.
- No verified flamberge/wavy-blade silhouette was found among the 62 item sprite IDs represented by `composite.zip`. Do not label `longswordfr` as flamberge.

## Mask prototype
- Raw masks use source alpha threshold >=16; no hand tracing.
- A second experimental core mask removes detached, very dark lower-right connected components that appear to be weapon drop shadows.
- The shadow filter is provisional. Raw alpha masks are retained as the faithful source reference.
- WFXM export was not attempted; runtime binary compatibility remains a separate gate.

## Elemental audit
- Confirmed DamageType enum: Normal, Fire, Cold, Shock, Death, Toxic, Spirit.
- Weaponstats token frequencies in item data: fire=78, ice=120, shock=102, death=96, toxic=42, spirit=36, poison=24, tesla=12.
- Tesla is present as a weaponstats family but is not a separate DamageType enum value in the audited enum.
- Item data contains both `poison` and `toxic` weaponstats identifiers. Their exact runtime mapping to DamageType still needs to be traced; do not merge them based on naming alone.
- Holy appears in item traits/attributes; do not equate it to Spirit without tracing the actual damage path.

## Project and Library search
- Library search found `items.txt` and WeaponEnchantmentFX diagnostic logs.
- No additional WeaponFX design document or separate mask collection was found in the accessible Library tree.
- Current conversation attachments include `weaponfx.zip`, the release bundle and `composite.zip`.

## Next actions
1. Review experimental core masks against raw alpha and actual in-game weapon frames.
2. Find an external/mod-added flamberge sprite only if that exact silhouette is required; it is absent from the current item table/composite inventory.
3. Compare generated masks with the existing zweihander WFXM and verify the runtime binary contract before writing WFXM.
4. Trace weaponstats identifiers through the actual parser and DamageType assignment before finalizing elemental profiles.

No APK build or device test was performed during this inventory stage.
