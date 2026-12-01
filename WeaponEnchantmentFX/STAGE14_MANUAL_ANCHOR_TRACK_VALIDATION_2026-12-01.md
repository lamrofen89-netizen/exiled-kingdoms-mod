# Stage 14 — Manual Anchor Track Validation (2026-12-01)

## Method
Six canonical weapon atlases were visually reviewed with component-labelled frame sheets. A candidate track was manually selected per atlas from the local component tracks; track IDs are atlas-local and remain outputs of the existing Hungarian matcher, not semantic IDs. The selected candidate is highlighted blue in review sheets. Nearest dark component (mean luminance <=5, area >=3) was then measured per frame. Offset is dark-centroid minus anchor-centroid. This is exploratory and does not prove weapon/shadow semantics or chronology.

## Candidate anchor summary

| Atlas | Track | Occurrences | Persistence | Median area | Median luma |
|---|---:|---:|---:|---:|---:|
| female_mainhand_dagger | 1 | 45/69 | 0.6522 | 18.0 | 75.66 |
| female_offhand_buckler | 3 | 69/69 | 1.0000 | 47.0 | 52.43 |
| male_offhand_buckler | 1 | 61/69 | 0.8841 | 78.0 | 57.04 |
| female_mainhand_axe | 2 | 48/69 | 0.6957 | 66.5 | 44.24 |
| male_mainhand_hammer1 | 1 | 29/68 | 0.4265 | 42.0 | 45.55 |
| female_mainhand_crossbow | 5 | 18/20 | 0.9000 | 88.0 | 106.72 |

## Nearest dark-component offsets

| Atlas | Paired frames | Median dx | Median dy | Median distance | p90 distance |
|---|---:|---:|---:|---:|---:|
| female_mainhand_axe | 46 | 5.851 | 14.64 | 16.307 | 24.013 |
| female_mainhand_crossbow | 5 | 4.127 | 1.624 | 10.722 | 28.903 |
| female_mainhand_dagger | 45 | 6.124 | 14.373 | 15.115 | 19.39 |
| female_offhand_buckler | 66 | 5.593 | 14.825 | 16.719 | 18.54 |
| male_mainhand_hammer1 | 29 | 4.33 | 13.798 | 14.747 | 19.747 |
| male_offhand_buckler | 60 | 6.691 | 16.295 | 17.87 | 19.918 |

## Interpretation
- Candidate tracks have moderate-to-high persistence in most samples, but dagger/axe/hammer tracks terminate early in the row-major occupied-cell sequence; buckler candidates persist longer. Crossbow has only 20 occupied cells and its nearest-dark pairing is sparse, making its offset result weak.
- Dagger, buckler, axe and hammer show broadly similar positive local-frame offsets (dark candidate below/right of selected anchor). This is a useful relation to test, but nearest-dark matching can select unrelated black components and track matching can drift.
- The frame order is row-major atlas cell order and has not been validated as animation chronology. No semantic ground truth is available.
- No classifier or mask subtraction accepted. Stage 14 only establishes manually chosen candidate anchors for future object-relative diagnostics. No Java/Smali/runtime changes; v1.6.2 untouched.

## Package contents
Python script, track-cell CSV, offset CSV, summary JSON, visual anchor-track sheets, and this report. Source sprite atlases are not included.
