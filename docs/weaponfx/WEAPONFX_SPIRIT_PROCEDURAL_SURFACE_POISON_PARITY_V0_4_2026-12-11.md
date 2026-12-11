# WeaponFX Spirit Procedural Surface v0.4.0 — Poison Parity

Date: 2026-12-11

## User visual references

- `791688.mp4`: current Spirit Sacred Flow appearance. Golden stars are detached, visually tiny at normal zoom and read as separate decorative sprites.
- `791691.mp4`: Poison reference. Its weapon surface appears continuously active, with a coherent pixel layer and independently moving particles.

## Source audit

Compared `WeaponFXPoisonRuntime.smali` and `WeaponFXSpiritRuntime.smali` from the user's known-good backup:

- Backup archive: `EK ENB 3.0_src_back.zip`
- SHA-256: `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94`

Poison's visual quality comes from a compact procedural pixel pipeline, not from large sprite primitives:

1. `drawCore()` samples up to 36 points across the complete transformed WFXM point array and paints the weapon surface with low-alpha color.
2. The 108-slot particle pool has three visual kinds.
3. `particleY()` gives each kind a different vertical behavior: rising vapor, falling/accelerating droplets, and slower rising bubbles.
4. `particleSize()` gives each kind a different footprint.
5. `drawParticles()` adds lateral sinusoidal drift, lifetime fade, and small secondary tail/highlight pixels.
6. The existing `spawn()` samples the transformed WFXM mask and uses `WeaponFXMotionProfile` for weapon-specific variation.
7. `drawPixel()` centers the scaled pixel sprite before calling Batch.draw.

Spirit already had the same pool arrays and spawn/update infrastructure, but its rendering path had diverged:
- the mask-cell surface core had been disabled;
- particle rendering used Sacred Atlas stars/motes with elliptical orbit behavior;
- the active draw path added SpiritGlow and SacredBridge/Sacred Flow;
- Spirit's `drawPixel()` computed centered coordinates in local registers but passed the original parameters to Batch.draw, discarding the centering calculation.

## v0.4.0 patch

Archive: `WeaponFX_Spirit_Procedural_Surface_Poison_Parity_v0_4_2026-12-11.zip`

SHA-256: `9410f6d73d2a30f5afe9e32c1a937b3366214a292674a5e08f81c7cee725d1eb`

Single file:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritRuntime.smali`

Changes:
- Restores the 36-point low-alpha surface core, using warm ivory/gold rather than Poison green.
- Replaces atlas-star particle drawing with Poison-style procedural pixels.
- Adds three Spirit particle kinds: rising sacred motes, falling warm sparks with short tails, and slow ivory orbs with offset highlights.
- Copies the proven Poison vertical trajectory and size differentiation, with Spirit palette values.
- Fixes Spirit.drawPixel() to pass centered x/y to Batch.draw.
- Active Spirit draw now calls only `drawCore()` and `drawParticles()`; it no longer calls `WeaponFXSpiritGlow.drawFromMask()` or `WeaponFXSpiritSacredBridge.draw()`.
- Sacred Flow/Atlas/Burst classes remain present but are dormant from SpiritRuntime's active draw path. They are retained for rollback/reference and should not be deleted until v0.4 is confirmed.

Unchanged:
- Spirit spawn algorithm, pool capacity, attack cadence and WeaponFXMotionProfile.
- SpiritLightRuntime and dynamic light lifecycle.
- Poison, Fire, Cold, Shock, Death/Decay and all resolver/classifier logic.

## Static validation

- ZIP contains exactly one modified Smali file plus README.
- Method balance and branch labels checked.
- 35c invoke lists checked for five-word limit and v0-v15.
- invoke-range bounds checked.
- 4-bit move and two-register branch operands checked.
- lit8/lit16 signed ranges checked.
- No new Smali classes, assets or runtime dependencies.

## Not verified

No Smali assembler, Apktool build, APK build, install or device-side gameplay test was performed here. User-side assembly and visual testing remain required.

## Test plan

1. Normal camera zoom: surface should remain visibly active, not only at maximum zoom.
2. Idle weapon: low-alpha warm surface core plus moving motes.
3. Walking/running: motes should drift independently but remain born on the weapon mask.
4. Attack: falling sparks/tails should become more active via existing attack spawn cadence.
5. Test dagger, one-handed sword, hammer and zweihander.
6. Confirm no oversized star sprites, no detached star train, and no regression to character rendering.

