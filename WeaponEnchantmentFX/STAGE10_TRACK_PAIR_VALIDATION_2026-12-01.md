# Stage 10 — Track-aware Dark/Bright Pair Validation (2026-12-01)

## Method
Full batch across 193 weapon atlases / 11,873 occupied cells. Components (alpha>0, area>=3) were tracked between adjacent occupied cells by Hungarian assignment using centroid, area, aspect and luminance cost. Per-frame candidate dark/bright pairs use area>=4, bbox gap<=70 and luminance contrast>=8. The top candidate is selected independently per frame, then recurrence is measured by its assigned component-track pair IDs. Track IDs and pair identity are heuristic; merges/splits can invalidate them.

## Results
- 192/193 atlases contain recurring selected track-pair candidates.
- 521 track-pair records (top 3 per atlas in summary) recur in at least 4 frames; median recurrence among these records: 8 frames.
- Median recurring track-pair count per atlas: 9.
- Longest recurrence in the inspected summaries: 41 frames, female offhand buckler variants.
- Example recurring pair: female mainhand dagger, pair tracks 3:1 recur in 36 frames; median offset (-6.33,-14.74) px; median gap 8.60 px; dark mean luminance 0, brighter mean 78.7.
- Female/male offhand buckler pairs recur 41/29 frames with offsets around (-7,-16) px and low dark-component luminance.
- Recurring pairs are often very directionally consistent (example dagger ratio 0.996; buckler ~0.977–0.985), but this still does not establish shadow semantics.

## Interpretation
Track-aware recurrence is stronger evidence that a dark and brighter component pair can be followed across multiple atlas cells than Stage 9's independent-frame offset statistic. However, tracks are assigned by geometric similarity, pair selection still uses a per-frame score, and the archive's cell order is not verified animation chronology. A persistent dark component may be shadow, black weapon material, outline, or another composite feature. No accepted shadow mask/classifier.

## Next
Review long-lived pair overlays and outliers by hand; validate dark-vs-bright pair membership across frame transitions, especially crossbow and grayscale/dark weapons. Then test whether subtracting the candidate dark track yields an actual weapon silhouette on reviewed cases. No runtime, Java, or Smali changes; v1.6.2 untouched.
