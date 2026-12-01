# Stage21 — Composite-grid correspondence audit (2026-12-01)

## Source and method
Audited 402 PNGs under `sprites/composite/` in user-supplied `sprites.zip`. Alpha occupancy was evaluated per 140×140 cell; RGB was not used. Compared standard 11×9 composite grids against the 11×9 occupied-cell template of `sprites/female_knight.png`. This is a structural grid test, not proof of runtime frame index semantics or chronological order.

## Aggregate results
- 402 composite PNGs inspected.
- 281 files use the standard 1260×1540 / 11×9 grid.
- Of those, 257 have an occupied-cell pattern exactly matching the actor atlas reference (69 occupied cells).
- 23 standard-grid composites have 68 occupied cells, generally one slot absent; 1 has 71 occupied cells and differs from actor template.
- 118 files use 560×700 / 5×4 grids with 20 occupied cells.
- 2 slash assets use 700×700 / 5×5 grids with 15 occupied cells.
- 1 anomalous composite image is 1460×1540 and does not divide into 140-pixel cells.

## Weapon examples
Standard mainhand assets (dagger, staff, axe/maul/sword families) commonly share the same 11×9 occupied-slot pattern as actor sprite atlases. Ranged-specific crossbow/bow composites commonly use the 5×4, 20-cell grid. This supports frame-slot correspondence at the atlas-layout level, and means alpha extraction should be frame-cell-local.

## What this does and does not establish
- Supported: many weapon composites share a matching occupied-cell grid with actor atlases; their sprites are organized in corresponding slots.
- Not established: which slot is which animation, chronological order, runtime current-frame index, weapon draw position/transform, whether weapon is rendered before/after actor, or how pose/facing changes map to slot.
- Therefore, atlas row-major traversal is no longer an arbitrary sampling order for standard 11×9 grids, but it is still not verified chronology. Label cells by row/column and avoid temporal metrics until runtime frame mapping is captured.

## Runtime blocker
The next source-dependent step requires the current Smali baseline or runtime capture: inspect actor sprite draw path and composite weapon draw path, identify atlas region/frame selection and exact batch draw transform. No such baseline archive was present in this Stage21 workspace, so no Smali signature was guessed.

## Decision
Keep offline mask generator and visual prototypes. Next gate: inspect current Smali source for actor/weapon frame selection and draw coordinates, then design a narrow Java overlay hook. No runtime patch, Java/Smali modification, APK build/install, or game test in Stage21.
