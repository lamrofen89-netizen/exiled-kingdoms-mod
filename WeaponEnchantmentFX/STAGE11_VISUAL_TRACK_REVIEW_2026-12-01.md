# Stage 11 — Visual Review of Persistent Track Pairs (2026-12-01)

## Scope
Manual visual diagnostic for six recurring track-pair examples: female mainhand dagger, female offhand buckler, male offhand buckler, female mainhand axe, male mainhand hammer, and female mainhand crossbow. Four sample cells per atlas were selected from the candidate-pair recurrence sequence. Original sprite source is excluded from the package.

## Visualization
Each sample presents: tight composite crop; dark candidate track mask (blue); bright candidate track mask (red); diagnostic result after removing the dark candidate track from the crop's alpha mask. This is not a segmentation ground truth. Component reconstruction uses connected alpha labels and descriptor bboxes; in ambiguous overlapping/merged cases, exact identity can be uncertain.

## Findings
- Candidate dark/bright tracks are visually separated in many samples, and recurrence can be inspected frame-to-frame.
- In several reviewed panels, the selected components do **not** align with the apparent weapon pixels in the composite crop. Removing the dark candidate leaves the apparent weapon unchanged.
- Therefore recurring track-pair identity and offset consistency do not establish that either component represents shadow or weapon. Stage 10 candidate scoring can select unrelated composite components.
- Crossbow remains an outlier; pair recurrence is short and geometry differs from dagger/buckler examples.
- Stage 11 does not validate shadow subtraction. It exposes candidate-selection false positives and blocks the classifier.

## Conclusion
Reject the current track-pair-to-shadow interpretation for implementation. Keep tracking/visualization infrastructure diagnostic-only. Next research should use weapon silhouette/shape continuity, actual visible composite alignment, frame-to-frame pixel registration, and candidate spatial relation to the weapon object itself. Candidate pair scoring needs a weapon-object anchor before dark/bright semantics are inferred.

No Java/Smali/runtime changes; v1.6.2 untouched.
