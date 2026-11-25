

## Correction: retain both zoom controls, but cap zoom-in at native 1.0 (2026-11-25)

Clarification of the user decision:

- Both round **− and +** controls are required.
- **−** moves zoom farther out (decreases the OrthographicCamera zoom value).
- **+** moves zoom closer again (increases the value toward native framing).
- The **+** control must never move the camera closer than native default framing: maximum user-controlled zoom is **1.0** in ordinary gameplay.
- This is not a zoom-in-above-default feature. It is a return/adjustment toward the native 1.0 framing after zooming out.
- The lower bound remains undecided until actor visibility and map-edge behavior are audited.
