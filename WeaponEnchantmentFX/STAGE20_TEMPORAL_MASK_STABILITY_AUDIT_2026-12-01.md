# Stage 20 — Temporal mask stability audit (2026-12-01)

## Scope and caveat
Four weapon atlases were inspected: female dagger, female greatstaff, female crossbow, male battleaxe. Alpha masks use threshold `alpha > 8`; component-retention metric counts components of at least 3 pixels. Occupied cells were traversed row-major **only as a provisional sequence**. Atlas layout does not establish animation chronology, so temporal conclusions are exploratory.

## Results
- **Dagger:** 69 occupied cells; median PCA axis change 3.3°; 90th percentile 9.5°; median adjacent-mask IoU 0.000; mean IoU 0.052; mean retained-component-count change 0.47.
- **Greatstaff:** 69 cells; median axis change 18.2°; P90 67.4°; median IoU 0.099; mean 0.116; mean component-count change 1.13.
- **Crossbow:** 20 cells; median axis change 13.2°; P90 54.2°; median IoU 0.139; mean 0.151; mean component-count change 1.53.
- **Battleaxe:** 69 cells; median axis change 11.6°; P90 60.5°; median IoU 0.062; mean 0.091; mean component-count change 0.62.

## Interpretation
- Adjacent row-major cells show low mask overlap, especially dagger and battleaxe. This is not proof of instability over animation time: cell order may mix poses, directions, or sprite variants.
- PCA orientation swings substantially for staff/crossbow/axe. PCA-derived fire direction is unsafe as a universal control. Keep fire tongues screen-up for now; PCA may remain a diagnostic or cautiously spread attachment anchors.
- Per-frame alpha-mask extraction is preferable to reusing one mask across all poses.
- Small disconnected components are common. Stage19's min-component-size filter is useful but configurable; do not universally use largest-only.
- This remains an offline visual study. No runtime hook, Java/Smali integration, APK build/install, or in-game test.

## Next gate
1. Establish actual animation-frame sequence from metadata or runtime capture.
2. Run temporal metrics on verified order.
3. Validate mask extraction and anchor stability against verified animation.
4. Only then design a small runtime overlay prototype. Native fire textures remain untouched.
