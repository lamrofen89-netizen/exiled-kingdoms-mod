# Stage22 — All-slot procedural fire preview (2026-12-01)

## Purpose
Stage21 established structural slot-grid correspondence for many composite atlases. Stage22 applies the existing Stage19 v4 offline generator to every occupied cell in four representative weapon atlases. It tests broad visual coverage, not chronology or runtime attachment.

## Setup
- Four atlases: female dagger (69 cells), female greatstaff (69), female crossbow (20), male battleaxe (69).
- Alpha threshold >8; minimum connected component 3 pixels; axis spread enabled for anchor distribution only.
- Flames remain screen-up. Atlas cells labelled row,column; no claim row-major order is animation chronology.

## Mask coverage
| Weapon | Cells | Retained mask pixels median | Min | Max | Empty masks |
|---|---:|---:|---:|---:|---:|
| Female dagger | 69 | 30 | 11 | 44 | 0 |
| Female greatstaff | 69 | 252 | 69 | 390 | 0 |
| Female crossbow | 20 | 163.5 | 75 | 254 | 0 |
| Male battleaxe | 69 | 143 | 6 | 261 | 0 |

## Observations
- Attached flame generated for all occupied cells in the four test atlases.
- Dagger's sparse silhouette produces small flames. Improve weapon-scale-aware intensity/anchor strategy without RGB fallback.
- Greatstaff and battleaxe have more geometry; orientation varies across atlas slots while flame direction remains screen-up.
- Crossbow's separate 5×4 atlas is handled cell-by-cell.
- PCA anchor spreading may alter flame width placement but is not flame direction.

## Limitations
Runtime frame index/chronology, exact draw coordinates and actor-to-weapon transform remain unverified. Current Smali source archive was not present in this workspace. Offline only; no Java/Smali hook, APK build/install or in-game test.

## Next
Improve scale handling for sparse weapons and inspect current Smali actor/weapon frame selection and draw transforms. Runtime overlay prototype remains gated on source/runtime confirmation.
