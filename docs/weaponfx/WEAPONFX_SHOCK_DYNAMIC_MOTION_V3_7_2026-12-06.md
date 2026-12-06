# WeaponFX Shock v3.7 — Dynamic Core Motion (2026-12-06)

## Status

Candidate patch prepared from the user-supplied `EK ENB 3.0_src.zip` and the preceding v3.6 candidate. Static inspection completed. Apktool assembly and in-game verification have **not** been performed.

Patch: `WeaponFX_Shock_v3_7_DynamicCoreMotion_candidate.zip`

SHA-256: `06bdfa719f53433e2ad66038d79213afba86f2a6b61738aa70f622fe01fe4841`

## Findings from the supplied source

- `WeaponFXMotionProfile.scale(String, int)` derives stable per-session multipliers from a session seed and a weapon/channel key. Its output range is approximately 0.8–1.4.
- `WeaponFXColdMotion` uses independent particle phases and different horizontal/vertical motion functions. This is the architectural reference; Cold files are not changed by v3.7.
- `WeaponFXColdBurstRuntime` uses `Math.random()` for burst scheduling, count, point selection, and direction variation.
- The v3.6 Shock core was still drawing sampled WFXM points at fixed coordinates. Its permanent visibility gate did not animate their geometry.
- The v3.6 `WeaponFXShockRuntime.draw` declared `.locals 10` while using `v14` and `v15`. With seven incoming parameters, those registers alias parameter registers `p4` and `p5` (frame width and height). This risks overwriting the frame dimensions.
- Expanding locals also changes the physical register used by the contiguous `Batch.draw` argument window, so v3.7 explicitly writes the TextureRegion into `v11`.

## v3.7 changes

### New `WeaponFXShockMotion.smali`

Adds `offset(int index, int channel, float amplitude)`:
- Uses `System.nanoTime()` modulo one second and `Math.sin()` for continuous time-based oscillation.
- Horizontal and vertical channels run at 8 Hz and 11 Hz. Integer-cycle frequencies keep the phase continuous at the one-second wrap.
- Uses the Smali two-address `rem-long/2addr` form for the modulo operation.
- Each sampled point receives a stable phase offset derived from its index and channel.
- `WeaponFXMotionProfile.scale("shock_core", index*4+channel)` supplies per-session variation.
- The helper does not use a per-frame random number, avoiding visual jitter and float precision loss from converting the full nanosecond clock directly to float.

### Updated `WeaponFXShockRuntime.smali`

- Adds independent X and Y oscillation to each sampled contour point.
- Raises the draw method local-register count from 10 to 16 to separate locals from incoming parameters.
- Explicitly populates `v11` with the TextureRegion before each `Batch.draw` register-range call.
- Retains v3.6 persistent-core timing and packed WFXM coordinate extraction.

### Updated `WeaponFXShockArcBurstRuntime.smali`

- Raises outward travel speed from 7.5 to 22 frame-units/second.
- Adds independent low-amplitude sinusoidal lateral wobble to active particles.
- Retains random initial contour point, direction variation, and burst scheduling.

### Unchanged files

- `WeaponFXGenericLayerRenderer.smali` is included unchanged from v3.6 to preserve its Shock dispatch.
- No Cold or Fire implementation is modified.

## Verification performed

- ZIP integrity check passed.
- Static check of branch labels and references passed.
- Checked the new helper descriptor against its call sites: `offset(IIF)F`.
- Checked Shock draw method local count and contiguous Batch.draw register-window setup.
- Confirmed the patch contains only the Shock core, new motion helper, Shock burst runtime, unchanged Shock dispatch file, and README.

## Not yet verified

- Apktool/Smali assembly.
- Runtime behavior on device.
- Whether the current particle atlas makes the motion sufficiently legible at normal zoom.
- Full polyline/branch geometry. v3.7 animates the sampled core nodes and edge-burst particles; it does not yet draw complete branching lightning paths.

## Next validation

Install the candidate and record the same weapon at normal zoom and maximum zoom, both idle and during attack. Confirm:
1. Core nodes visibly change position without shaking/jitter.
2. Burst particles travel away from the contour and visibly wobble.
3. No frame-size distortion, disappearing core, or Batch color/state leakage occurs.

Only after this check should full branching polyline geometry be added.
