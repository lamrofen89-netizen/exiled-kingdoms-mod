# Stage 9 — Temporal Persistence and Pair Offset Diagnostics (2026-12-01)

## Scope
Python-only diagnostic across 193 mainhand/offhand weapon composite atlases and 11,873 occupied 140×140 cells. Connected components (alpha>0, area>=3) were tracked between adjacent occupied cells using Hungarian assignment and a cost based on centroid, area, aspect and luminance. Tracks are heuristic associations, not semantic weapon/shadow identities. Per-frame candidate dark/bright component pairs were ranked by component area, luminance contrast and bbox gap; only candidates with both areas >=4, gap <=70 px and contrast >=8 were retained. This deliberately remains a diagnostic.

## Batch metrics
- 193 atlases; 11,873 occupied frames.
- 192/193 atlases had at least three frames with a retained pair offset.
- Median retained pair-frame count per atlas: 61.
- Median component tracks persisting at least 3 frames: 14.
- Median dark-luminance tracks persisting at least 3 frames: 7 (dark threshold is mean component luminance <30).
- Median offset-consistency ratio: 0.913.
- Mainhand median ratio: 0.891; offhand median: 0.956.
- Female-atlas median ratio: 0.923; male-atlas median: 0.913.
- Median pair-offset vector by atlas: approximately dx=-7 px, dy=-15 px (diagnostic coordinate sign convention: bright-component centroid minus dark-component centroid).

## Important interpretation / caveats
The high directional consistency is a **hypothesis generator, not evidence that the dark component is shadow**. Candidate pairs are independently selected in each frame, with no identity constraint. A repeated vector can result from atlas composition, pose/crop conventions, or selection bias. The component tracking itself may incorrectly associate components when animation cells change abruptly or when components merge/split. The alpha>0 component set includes anti-aliasing/translucency and possibly weapon pixels. No semantic mask/classifier was accepted.

Crossbow-like atlases were notable outliers: several had low offset-consistency (~0.27) and positive rather than negative median displacement, suggesting the current ranking rule is not universal and/or that the pair hypothesis changes by frame. This should be reviewed before considering any threshold or offset rule.

## Visual review
`sample_offset_review.jpg` shows first occupied frames of six male mainhand sample atlases with the top heuristic pair boxes. Blue = darker component; red = brighter component. It is not a segmentation ground truth. These panels are intended to expose ranking errors.

## Files
- `stage9_temporal_offset.py`: batch analyzer.
- `stage9_make_samples.py`: six-sample visual panel generator.
- `atlas_metrics.csv`: per-atlas track and offset summaries.
- `frame_metrics.csv`: per-frame pair diagnostics.
- `summary.json`: aggregate and per-atlas results.
- `sample_offset_review.jpg`: sample visual panel.

## Conclusion / next
There is a recurring dark/bright component displacement pattern in the heuristic-selected pairs, but candidate selection is not identity-aware and cannot prove shadow separation. Next stage should validate the pair across temporal component tracks, test track-level dark/bright persistence and bbox overlap/shape, and explicitly inspect outliers (crossbow, grayscale/dark weapon types). Do not use this as a runtime mask yet. No Java/Smali/runtime changes; v1.6.2 untouched.
