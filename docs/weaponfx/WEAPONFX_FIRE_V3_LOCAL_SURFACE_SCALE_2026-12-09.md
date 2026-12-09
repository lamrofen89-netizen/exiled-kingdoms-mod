# WeaponFX Fire v3 — Local Surface Scale v0.1 (2026-12-09)

## Scope

Target: oversized Fire v3 surface glow on compact blunt-weapon heads, observed on Crushing Ember (item 585, template family `mace`).

This is a renderer correction, not a generator or mask-regeneration task. Existing Eww semantic assets, family deduplication, WFXM resources, Fire v2 Light, Cold, Shock and Poison are preserved.

## Exact source

- Uploaded `EK ENB 3.0_src.zip`
- SHA-256: `fb4eb78c3f1a0e67d7c9469a5ab728de826ceb43f11d96e59af2dada73d15c1f`
- 5,085 ZIP entries; ZIP CRC PASS.
- Current `WeaponFXTemplateResolver` maps both male and female `mainhand_macerd.wfxm` aliases to their base `mainhand_mace.wfxm` resources.

## Findings

The current `WeaponFXFireParticlePoolRuntime.drawSurface()` uses the full weapon draw dimension as the surface sprite diameter basis:

- outer amber layer: 12% of the larger weapon draw dimension;
- inner hot layer: 6% of the larger weapon draw dimension.

For a 140 px weapon frame, the outer layer is 16.8 px regardless of how compact the actual WFXM emission-point cloud is.

The supplied WFXM masks already contain localized emission points. The problem is therefore not a missing Eww semantic generator or a need to rebuild WFXM. The renderer expands the local point cloud into an oversized glow.

## WFXM geometry measurements

For each active frame, decoded the 140x140 MSB-first WFXM bitplane and measured the larger axis-aligned extent of its selected points. Candidate outer diameter is 65% of that extent, with a 4 px minimum extent and a cap at the original weapon draw dimension.

| Family | Gender | Active frames | Total points | Median candidate outer diameter |
|---|---|---:|---:|---:|
| mace | male | 65 | 1,786 | 6.5 px |
| mace | female | 64 | 2,002 | 6.5 px |
| hammer | male | 63 | 1,037 | 3.2 px |
| hammer | female | 64 | 970 | 3.2 px |
| maul | male | 65 | 3,373 | 9.1 px |
| maul | female | 65 | 3,506 | 9.8 px |
| warhammer | male | 65 | 1,859 | 6.5 px |
| warhammer | female | 64 | 1,739 | 7.2 px |

The previous renderer uses 16.8 px for all these 140 px frames. This is a static geometry comparison, not proof of final in-game appearance.

## Patch

- Archive: `WeaponFX_Fire_v3_Local_Surface_Scale_v0.1.zip`
- SHA-256: `a24a0747cfedd6989ddfe2fb1011c9ece2e48fb3e67bae67d0a52c266b5b619a`
- Contains only `WeaponFXFireParticlePoolRuntime.smali` and `README.txt`.
- Adds private helper `surfaceDimension([IFF)F`, which computes the local WFXM point-cloud extent and clamps the surface glow basis to 65% of that extent.
- Keeps a 4 px minimum extent and never exceeds the larger weapon draw dimension.
- Existing particle spawn coordinates, pool lifecycle, particle colors/lifetimes, WFXM resources and other elemental runtimes are unchanged.

## Static validation

- Patch ZIP CRC PASS.
- New helper and modified `drawSurface` method: branch targets resolve.
- 4-bit register operand audit PASS for both changed methods.
- Helper uses 13 locals; `drawSurface` uses 19 locals.
- Float multiplier `0x40ad5555` verified as approximately 5.4166665, producing the intended 0.65 effective outer-diameter factor after the existing 0.12 multiplier.
- No Apktool/Smali assembler, DEX verification, APK build, install or in-game test is claimed.

## User-side validation required

1. Build with the project's Apktool M version.
2. Test Crushing Ember in both problematic poses.
3. Check mace, hammer, maul and warhammer variants.
4. Regression-check sword, axe, staff/wand and bow.
5. Confirm that the surface glow stays on the striking head and remains visually strong enough.

Status: **static-validated candidate; not runtime accepted**.
