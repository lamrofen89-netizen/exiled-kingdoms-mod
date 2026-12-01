# Stage 11 — Corrected Full-Frame Pair Review (2026-12-01)

## Correction note
The first Stage 11 tight-crop visualization was geometrically misleading due to crop/scale presentation. Its interpretation that candidate tracks failed to align is not used as evidence. This corrected review renders masks and bounding boxes in the original 140×140 frame coordinate system, magnified uniformly.

## Scope
Six recurring pair examples, four sample cells each: female mainhand dagger, female offhand buckler, male offhand buckler, female mainhand axe, male mainhand hammer, female mainhand crossbow. Each sample displays original frame with candidate boxes, dark track mask in blue, bright track mask in red, and original alpha mask with the dark candidate removed.

## Corrected observations
- Selected dark and bright components are spatially separate from each other in many frames, but in the dagger example they are not aligned with the apparent weapon pixels in the original frame; the weapon pixels are a separate small component.
- Removing the dark candidate leaves those apparent weapon pixels, confirming that this recurring pair is not a weapon/shadow pair in the reviewed dagger sample.
- Buckler/axe/hammer and crossbow must be evaluated atlas-by-atlas; pair recurrence alone is not semantic evidence.
- Stage 10 track-pair selection is rejected as a general shadow classifier. It remains useful for diagnostics and false-positive discovery.

## Conclusion
The earlier Stage 11 report is superseded by this corrected coordinate-consistent review. Do not implement pair-to-shadow subtraction. Next: identify candidate weapon-object tracks independently using spatial/shape continuity, then test whether other components have a consistent relation to that object. No Java/Smali/runtime changes; v1.6.2 untouched.
