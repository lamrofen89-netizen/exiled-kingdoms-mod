

## Follow-up audit: current camera clamp is gated by GameLevel pause state (2026-11-25)

### Verified semantic correction

The current renderer's clamp branch is additionally gated by `GameLevel.l()Z`. Direct source trace shows:
- `GameLevel.b(Z)V` stores the pause flag in `GameLevel.b` and updates the pause-time marker.
- `GameLevel.l()Z` returns that flag.
- Overview/map mode (`HUD p()==1`) sets GameLevel paused true after assigning overview zoom.
- Numerous UI/dialog paths also toggle this pause state.

Therefore the current fixed-margin camera clamp is **not confirmed as an ordinary active-gameplay camera clamp**. It runs only in a branch where GameLevel is paused and the unresolved map-config gate `Le/a/c/b;->j:Z` is true. It may be associated with overview or other paused camera contexts; exact branch semantics still require full control-flow classification.

This further separates current active renderer behavior from Hybrid:
- Hybrid's camera clamp is explicitly gated by `GameMap.outdoor` in the camera-follow target calculation.
- Current renderer clamp has a pause-state gate plus the unresolved map-config flag.
- Do not port Hybrid's outdoor clamp assumption into the current renderer.

### Revised boundary conclusion

The previous "camera center clamp versus zoomed viewport" arithmetic remains valid as a **conditional clamp geometry observation**, but it should not be presented as the normal active gameplay camera's edge behavior until the exact mode/state branch is fully mapped. Normal gameplay camera boundary behavior is now an open item.

- **2026-11-25 follow-up:** Traced GameLevel pause flag getter/setter and overview-mode pause assignment; corrected clamp scope from presumed outdoor/ordinary camera behavior to a paused-state/config-gated branch.
