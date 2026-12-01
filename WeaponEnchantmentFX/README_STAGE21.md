# Stage21 Composite-grid correspondence

Offline audit of 402 composite PNGs in the supplied sprites archive. Alpha occupancy per 140×140 cell is compared against an actor atlas grid.

Run:
```bash
python composite_grid_audit.py sprites.zip --out inventory.csv
```

257/281 standard 11×9 grids exactly match the actor reference's occupied-cell pattern; 118 composites use a 5×4 grid. This structural match supports slot correspondence but does not prove chronology, runtime frame index, or weapon draw transform.

No runtime integration, Java/Smali edits, APK build/install, or in-game test.
