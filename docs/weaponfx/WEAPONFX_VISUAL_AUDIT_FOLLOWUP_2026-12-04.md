# WeaponFX full visual and semantic follow-up
**Date:** 2026-12-04  
**Inputs:** `WeaponFX_full_results.zip`, `composite.zip`, `WeaponFX_by_Eww.zip`  
**Status:** representative geometry audit completed; runtime approval remains pending.

## 1. Reproducibility and source integrity

Input archive hashes:
- `WeaponFX_full_results.zip`: `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`
- `composite.zip`: `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`

The authoritative full-run root `output/` contains 161 PNG/TXT pairs and 161 `preview_full/` contact sheets. The nested `output/weaponfx/` remains the older 16-sheet control set.

All 161 TXT source MD5 prefixes match their exact source composite PNGs. Source dimensions:
- 139 main atlases: 1260×1540, 9×11 cells.
- 22 ranged atlases: 560×700, 4×5 cells.
- Every cell is 140×140.

## 2. Comparison against the original Eww generator

The original `masks.py` from `WeaponFX_by_Eww.zip` was run against the same `composite.zip` source. This avoids comparing outputs made from different source revisions.

Across 47 directly comparable base sheets and 2,705 active frames:
- Point coordinate sets match in 2,705/2,705 frames.
- Point counts match in 2,705/2,705 frames.
- Point `t/weight` values match within 0.01 in 2,705/2,705 frames.
- Active-pixel RGBA values match exactly in 99.935% of compared pixels.
- The remaining 82 active-pixel differences are confined to G/A; R/B have no active-pixel differences. They are quantization/boundary differences, not point-layout changes.

This confirms that the current full generator reproduces the Eww geometry model very closely on identical inputs. Replacing the generator with Eww is not justified.

## 3. Family sharing and variant verification

The full result contains 49 generator geometry families and 161 asset sheets. All 49 representative contact sheets were visually reviewed. Variant-level checks then compared 6,471 corresponding frame pairs inside those families.

Across those pairs:
- emission point records are identical;
- tip and light coordinates are identical;
- A/G/B geometry channels are identical;
- R brightness is recalculated per variant.

Therefore the 49 representatives cover the shared geometry of all 161 generated sheets. This is a geometry-level review, not a separate visual sign-off of every variant's RGB brightness.

The 161 source sheets contain 47 unique full-sheet alpha signatures. Two exact-alpha duplicate cases cross the generator's family boundaries:
1. `female_mainhand_battleaxerd` shares its complete RGBA source image with `male_mainhand_battleaxerd`; its alpha also matches the male battleaxe family.
2. `male_mainhand_shortsword` and `male_offhand_shortsword` share alpha, but remain separate hand families. Keep them separate until the runtime hand/mirror transform is verified.

## 4. Spatial validation

Across all 161 generated sheets:
- 228,938 TXT emission points were checked; all 228,938 fall on nonzero source-composite alpha.
- 456,169 nonzero EWW A-channel coverage pixels were checked; all 456,169 fall inside source-composite alpha.
- No point or A-coverage pixel was found outside the source composite alpha.

This establishes spatial containment. It does not by itself prove that every included component is semantically the desired blade, head, limb, or crystal.

## 5. Visual findings and holds

### Shortbow
The mainhand and ranged representatives show the expected two-limb bow structure. Some frames contain separated coverage components. The symmetric bow model can include a string or secondary component when that component exists in the source weapon layer.

**HOLD:** decide whether the bowstring should emit. Do not silently remove or add it.

### Female battleaxerd — GEO-007
- 57 active frames.
- 392 emission points total; mean 6.88 points per active frame.
- Maximum adjacent-column tip movement: 49.24 px.

The source PNG is byte-identical to `male_mainhand_battleaxerd`, and its alpha matches the male battleaxe geometry family. The current generator keeps the female sheet in a separate family, so it is processed with its saturated red RGB. Direct Eww processing of the red female/male source yields similarly sparse masks (392/405 points), while the male full-generation output inherits the neutral male battleaxe family's shared geometry.

This points to a family-boundary/color-semantics inconsistency, not an off-sprite placement defect. The Eww axe weighting uses saturation to distinguish material regions, so red RGB changes the coverage weighting.

**HOLD:** do not apply a one-off override yet. A general exact-alpha sharing rule scoped by hand/grid should be evaluated, with the neutral representative chosen explicitly and the tip/light orientation checked.

### Staff, rod and wand
The Eww semantics are explicit:
- staff: weight is concentrated toward the head/tip;
- plain rod/wand: coverage extends along the weapon, weighted hotter toward the tip;
- gem-mode staff/rod: gem region receives additional weight.

The small point counts on plain wand/rod sheets are not sufficient evidence of a defect. No systematic off-source placement was found. No generator correction is approved from this audit.

### Axe, blunt and blades
Representative contact sheets show coverage generally following the expected head/blade regions. Several families have large adjacent-cell tip movements (up to 70.83 px). The inspected pairs show substantial pose/orientation changes; these values remain triage signals, not automatic defects.

### Flamberge
No flamberge asset was identified. `longswordfr` remains a straight blade and must not be relabelled as a flamberge.

## 6. WFXM bridge boundary

EWW PNG/TXT remains the semantic geometry source. WFXM v1 is a runtime compatibility projection, not a replacement for EWW data.

WFXM v1 stores one bit per pixel and therefore cannot retain EWW R/G/B, tip, light, or per-point t/weight. Those fields must remain available in the original PNG/TXT or a future extended runtime format.

## 7. Current status

- No generator source was modified.
- No EWW PNG/TXT output was overwritten.
- No runtime Smali was modified.
- No APK was assembled or tested.
- GEO-007 and bowstring semantics remain explicit review holds.

## 8. Next steps

1. Test the zweihander WFXM v1 bridge candidate against the existing runtime.
2. Compare candidate density and active-frame mapping against the legacy WFXM bytes.
3. Resolve the GEO-007 cross-gender exact-alpha family rule.
4. Resolve shortbow string/secondary-component policy.
5. Convert a small approved representative set before scaling to the remaining families.
