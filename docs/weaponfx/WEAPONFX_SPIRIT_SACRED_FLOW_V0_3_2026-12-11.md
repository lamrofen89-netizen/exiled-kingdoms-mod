# WeaponFX Spirit Sacred Flow v0.3 — 2026-12-11

## Goal

Replace stationary Sacred Core glints with moving star accents that travel along the weapon silhouette. The user requested visible movement along the blade, not merely evenly spaced static stars.

## Working baseline

- User-confirmed recovery baseline: `EK ENB 3.0_src_back.zip`.
- Backup SHA-256: `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94`.
- The earlier v0.3 and v0.3.1 scaled-emission experiments remain rejected. Do not layer them onto this baseline.
- This Sacred Flow patch is an incremental patch intended for the restored Spirit v0.2 Sacred Atlas setup. It can be combined with the one-file v0.2.1 primitive-size test if that build is the current working test state.

## Implementation

Archive: `WeaponFX_Spirit_Sacred_Flow_v0_3_2026-12-11.zip`

SHA-256: `f15be5885def65cad481cd5dcbb0c6bfb19e104f6134018114c3ab8c95168fd8`

Files:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritSacredBridge.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritSacredFlowRuntime.smali`
- `README.txt`

### Motion model

- The bridge now calls `WeaponFXSpiritSacredFlowRuntime.draw()` instead of static `WeaponFXSpiritSacredCoreRuntime.draw()`.
- Flow consumes the already transformed WFXM packed points (`y << 16 | x`) passed through the existing bridge.
- It computes the point-cloud bounding box and chooses the dominant axis (X for wider masks, Y for taller masks).
- For each moving star, a normalized phase travels from 0 to 1 over a 10-second loop. Stars are evenly phase-offset by their index/count and travel in the same direction.
- The target coordinate is mapped to the nearest opaque transformed WFXM point by `nearestPoint([IIF)I`. This keeps each star on the weapon silhouette rather than using free screen-space motion.
- Star count is based on dominant mask span: `clamp(floor(span / 24), 3, 6)`.
- Star size is 1.8% of the average rendered weapon dimensions.
- The helper saves and restores Batch packed color.
- Sacred Burst remains independently invoked by the bridge after Sacred Flow.

### Explicitly unchanged

- Spirit particle pool, spawn cadence and orbital particle motion.
- Existing Sacred Core class source (it is no longer called by the bridge).
- Sacred Burst runtime and light pool.
- Sacred atlas asset and primitive renderer.
- Fire, Cold, Poison and Shock.

## Static validation

- ZIP contains exactly two Smali files plus README.
- Method/end-method counts balanced.
- Branch labels resolved.
- 35c invoke lists use at most five words and only v0-v15.
- Range call uses v9..v14.
- High parameter registers are copied with `move/from16` / `move-object/from16`.
- Sacred primitive call argument order checked: Batch, TextureRegion, x, y, size, kind=2.
- The 10-second phase modulus and star-count phase offset were checked after final edit.
- No APK build or device test is claimed.

## Risks / test requirements

- Nearest-point sampling follows the dominant axis of the entire opaque weapon mask. On unusual silhouettes (large crossguards, curved blades, axes, bows) a star may follow a different nearby part of the silhouette at some positions. Inspect several weapon families.
- Motion is quantized to opaque mask pixels; a small amount of pixel stepping is expected.
- Test horizontal, vertical and diagonal weapon orientations, including dagger, one-handed sword, hammer/axe and zweihander.
- Verify stars move along the weapon, stay attached during character movement/weapon rotation, do not jump to the crossguard/handle unexpectedly, and do not leave square artifacts.
- If motion path is wrong, revert only the bridge and remove the new helper; do not touch the working Spirit v0.2 baseline.

## Build status

No Smali assembler or Apktool is available in the authoring environment. Static checks passed, but DEX/APK assembly, installation and gameplay verification remain pending.
