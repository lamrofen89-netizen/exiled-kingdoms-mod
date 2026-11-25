

## Correction: camera-margin clamp branch is not gated by GameLevel pause (2026-11-25)

A control-flow recheck corrected the previous follow-up's interpretation. The `GameLevel.l()Z` call near the later renderer section is part of the lighting/fade multiplier calculation (`g()` result), not the camera-margin clamp branch. The pause-state gate claim in the immediately preceding follow-up is **withdrawn**.

The fixed-margin camera clamp code is the target-selection fallback branch in the render method (label `:cond_a` in the current Smali):
- obtains Player X/Y (Y + 64);
- reads map-config `Le/a/c/b;->j:Z`;
- when `j` is true, applies min/max coordinate clamps using renderer margin `k` and map pixel dimensions;
- otherwise leaves the target coordinates unclamped by this fixed-margin block.

The map config loader's directly verified assignment remains:
- presence of metadata key `outdoor` sets `j=false`;
- absence sets `j=true`.

Therefore the verified current behavior is: **the fixed-margin follow-target clamp is conditionally enabled when the `outdoor` metadata key is absent**, based on this version's code. This is likely an indoor/non-outdoor distinction, but that semantic label remains an inference until version-compatible metadata mapping is confirmed. The `GameLevel.l()` pause flag is not the gate for this clamp.

Hybrid's camera clamp is separately and explicitly gated by `GameMap.outdoor`; the current and Hybrid map-boundary policies differ and should not be treated as equivalent.

- **2026-11-25 correction:** Withdrawn the pause-state gate claim; re-established the clamp's actual target-selection branch and map-config `j` condition.
