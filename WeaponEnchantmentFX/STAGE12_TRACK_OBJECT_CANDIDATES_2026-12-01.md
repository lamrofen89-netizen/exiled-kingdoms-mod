# Stage 12 — Persistent Component Track Diagnostics (2026-12-01)

## Batch
193 weapon atlases; 11,873 occupied cells. Existing Hungarian component tracking reused. Tracks ranked diagnostically by persistence, median component area, luminance, and aspect ratio. Ranking score is exploratory and does not mean “weapon object”.

## Aggregate top-ranked track statistics
- Median persistence of top-ranked track per atlas: 0.5797 (90th percentile 0.90; minimum 0.1884).
- Median area of top-ranked track: 68 pixels (90th percentile 119).
- Median luminance of top-ranked track: 48.25; range 0–137.8.
- Examples show multiple tracks with similar persistence, including very dark tracks, so persistence/brightness/area alone cannot semantically identify the weapon.

## Representative track diagnostics
The visual package includes top-ranked tracks for dagger, female/male buckler, axe, hammer and crossbow, with selected early/middle/late occurrences. Green is a component mask over its source frame crop; it is not a semantic segmentation.

## Conclusion / next
No object-track classifier accepted. Candidate ranking is useful for organizing manual review but needs weapon silhouette/axis/shape cues and validated cell-to-cell temporal relationships. Keep all results offline; no runtime/Java/Smali changes; v1.6.2 untouched.
