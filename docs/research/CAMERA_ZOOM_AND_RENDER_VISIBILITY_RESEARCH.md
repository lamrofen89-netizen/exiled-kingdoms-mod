

## User decision: no zoom-in beyond native default (2026-11-25)

User-defined constraint for the planned camera zoom feature:

- **Do not allow camera zoom closer/more magnified than the game's default framing.**
- Native default zoom is **1.0** in ordinary gameplay.
- Therefore the planned user-controlled range may only move outward from native framing: zoom values **≤ 1.0**. Values above 1.0 are forbidden by the feature.
- The `+` button proposal is consequently removed/redefined: the two round buttons should be **− (zoom out)** and a second control is not needed for zoom-in; alternatively, if retaining two buttons for consistency, the second must not increase zoom above 1.0. Preferred UI is currently a single round **−** button unless a separate reset-to-default button is desired.
- Camera target zoom should be clamped at **1.0** as its upper bound. Native camera mode/script branches remain untouched and user override remains suspended outside ordinary Mode 0 gameplay.

This user decision reduces risk on the zoom-in side, but zoom-out actor visibility and viewport/map-edge risks remain unresolved and must be investigated before choosing the lower zoom bound. No implementation has been performed.
