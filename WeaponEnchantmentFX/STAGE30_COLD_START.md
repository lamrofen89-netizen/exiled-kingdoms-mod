# Stage30 Cold Start — Runtime-first integration pivot
Date: 2026-12-01
Branch: weapon-enchantment-fx

## User decision
Pause flame-shape/brightness research. Try an early in-game integration now, then improve visuals after proving the FX renders.

## Historical integration plan
The initial plan was to fix/simplify the bridge, use `fire_small` without glow, keep the master switch OFF by default, verify the `Character.a(Batch)` hook, then test idle/movement and all 8 facings. Glow was deferred until the core effect was proven. This was the plan at Stage30 and is retained as historical context.

## Current baseline update (2026-12-03)
Stable Smali baseline:
- `EK ENB 3.0_src.zip`
- SHA-256: `2ce4c4ee68a1d0c11ff8034c98fd3a9a3bf6b62e14715499ed3aa0ba0de2a01b`

Stage62 v1 RayHandler hook patch remains withdrawn. Do not reinstall it.

## Stage30 artifact audit
Reviewed `WeaponEnchantmentFX_AnimatedGlow_v1.6.2_patch.zip` (CRC PASS, 2 files). Not install-ready. Static review found:
- Packed Batch color overwrites computed glow X, then packed-color float is passed as draw X.
- Color restoration uses overwritten register, so Batch color state may leak.
- drawGlow lacks exception-safe color restoration.
The artifact README explicitly says source-reviewed only, not assembled/build/game-tested.

---

# Stage31 — Particle motion correction
Date: 2026-12-03

## Current visual decision
The user compared the in-game ParticleDrift result with the earlier spiral motion and judged the spiral visually better. ParticleDrift v1/v1.1 makes the sparks appear displaced relative to the blade and weakens the impression that energy wraps around the weapon.

**Decision:** restore the spiral-style motion as the current weapon enchantment candidate. ParticleDrift is rejected for this effect and must not be layered onto the spiral renderer.

## Spiral model preserved separately
Full design note: [EXPERIMENTAL_SPIRAL_MOTION.md](EXPERIMENTAL_SPIRAL_MOTION.md)

The spiral remains a reusable experimental motion model for future effects such as magical vortices, orbiting energy, rotating runes, and circular auras. Keep its parameters independent so it can be reused without coupling it to the fire emitter.

## Restore candidate
Patch: `WeaponFX_SpiralRestore_v1.zip`

Included file:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali`

Behavior:
- 108 particles remain sampled from the weapon mask.
- Each particle has an individual phase offset.
- A shared monotonic elapsed-time source drives both `fire_small` and particle motion.
- Two phase-shifted sinusoidal offsets create the spiral/wave-like motion around the weapon's local geometry.
- No staggered life-cycle translation, upward drift, or ParticleDrift alpha-fade model is applied.

The renderer is restored from the timebase-unified spiral implementation. It avoids explicit `v16+` destinations that caused the reported invalid-register error in ParticleDrift v1.1.

## Validation status
The uploaded video and log show the ParticleDrift v1.1 renderer was active and drawing 108 mask-bound sparks. The user reported visible displacement relative to the sword. This is the visual basis for rejecting the drift variant.

Source-level checks on the spiral restore candidate:
- `.locals 16`;
- no explicit references to `v16` or higher in the renderer;
- uses `WeaponFXMath.sin(F)F`, not LibGDX `MathUtils`.

Not performed:
- Smali assembly with Apktool M;
- DEX conversion;
- APK build;
- installation or device test of the spiral restore candidate.

## Next test focus
1. Assemble and build the spiral restore candidate.
2. Compare the same weapon and scene with the previous spiral look.
3. Check all 8 weapon facings for local mask alignment.
4. Tune spiral radius and angular speed only after the restored version is visually confirmed.
5. Keep the experimental spiral description separate from implementation status.

## Cautions
- This patch does not implement or verify native dynamic lighting.
- Do not mix it with Stage62 RayHandler hooks.
- Do not combine `WeaponFX_ParticleDrift_v1.zip` or `WeaponFX_ParticleDrift_v1_1_RegisterFix.zip` with the spiral restore patch.
- Back up the installed renderer before replacing it.
