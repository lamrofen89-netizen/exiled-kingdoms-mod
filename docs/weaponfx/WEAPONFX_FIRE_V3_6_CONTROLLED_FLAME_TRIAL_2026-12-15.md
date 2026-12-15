# WeaponFX Fire v3.6 — Controlled Flame trial (2026-12-15)

## Purpose

User reviewed gameplay capture `856166.mp4` and requested a trial Fire correction. The visible concern is excessive accumulation of orange particles/glow into a cloud rather than a readable flame/ember composition.

This is a conservative density-control experiment, not a Fire v4 redesign.

## Exact source

- User-supplied `EK ENB 3.0_src.zip`
- SHA-256: `dffba838d561e435fbb401ff74b7aad51b4ad2987d136d90481a8a7d9b08605c`
- 5,100 ZIP entries; source ZIP CRC passed.

## Historical reference reviewed

The repository record [WeaponFX Fire v3 Local Surface Scale](WEAPONFX_FIRE_V3_LOCAL_SURFACE_SCALE_2026-12-09.md) established that compact mace/blunt weapon glow was a renderer-scale issue, not missing WFXM samples. The current source already includes `surfaceDimension([IFF)F` and the local WFXM extent clamp. This behavior is preserved.

## Patch

- Archive: `WeaponFX_Fire_v3.6_Controlled_Flame_Trial.zip`
- SHA-256: `be4a50c4debfc5f9ea7712041ad2b1fab7d68d7e52c7af39e093be2677715574`
- Payload: only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFireParticlePoolRuntime.smali` plus README.

Changes:
1. Detached particle birth cadence is reduced to one birth every two renderer passes. Surface rendering still runs every pass.
2. Surface glow sample count is reduced from 24 to 16.
3. Surface sample indices are distributed over the complete WFXM point array using `sampleIndex * pointCount / sampleCount`, avoiding the previous integer-stride sampling that could stop before the end of arrays whose length was not divisible by the stride/count.
4. Preserved pool capacity (72), particle types, colors, lifetimes, velocities, local surface-dimension helper, surface colors, Fire PointLight runtime and lifecycle.

Untouched: FireLightRuntime, WFXM, MaskTransform, FrameMapper, Spirit, Cold, Shock, Poison and Decay.

## Static validation

- ZIP CRC: PASS.
- Method boundaries: PASS.
- Duplicate labels: none.
- Unresolved branch labels: none.
- Compact invoke register bounds in modified methods: PASS.
- Explicit register window audit in modified methods: PASS.
- Exactly two methods changed in the one Smali class: `spawn()` and `drawSurface()`.

## Not performed

No Smali assembler / Apktool M execution, DEX build, APK build/install or device runtime test was performed by the assistant.

## Device test plan

1. Confirm Smaling with Apktool M 2.4.0-261209.
2. Compare the same weapon and location before/after, especially the dark scenes where the orange cloud was visible.
3. Check sword, staff, mace head and handle, hammer/maul, axe and bow.
4. Confirm the surface sheath remains visible and the detached embers are less crowded.
5. Check mixed Fire + Spirit/Cold/Shock profiles and location/weapon transitions.

Status: **experimental candidate; not release accepted**. Rollback is one file: restore the previous `WeaponFXFireParticlePoolRuntime.smali`.
