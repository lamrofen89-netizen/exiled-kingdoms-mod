# Experimental Spiral Particle Motion

Status: preserved as a reusable experimental motion model
Date: 2026-12-03

## Why it is preserved

The spiral-style motion looked visually better around the zweihander than the
subsequent ParticleDrift v1 model. The drift model made particles appear offset
from the weapon, weakening the impression that magical energy surrounds the
blade.

The spiral model therefore remains a valid candidate for weapon enchantment
and may be reused for other effects later. It is not being discarded.

## Current implementation model

- 108 particles are sampled from points in the weapon mask.
- Each particle receives an individual phase offset based on its index.
- A shared monotonic elapsed-time source drives both the `fire_small`
  animation and particle motion.
- Two phase-shifted sinusoidal offsets are applied to the mask-derived
  coordinates. Their combination creates the visible spiral/wave-like
  movement around the weapon's local geometry.
- The implementation does not use the later staggered particle lifetime,
  upward translation, or alpha-fade drift model.

## Known tuning parameters

The current renderer uses:
- particle index phase multiplier: approximately 0.617
- shared angular time multiplier: 2.5 rad/s
- second-coordinate phase multiplier: 1.7
- additional elapsed-time contribution to the second phase: 1.3

These values are implementation constants, not a final art-direction
specification. They can be tuned after in-game comparison.

## Intended future uses

Potential reuse:
- magical vortex around a weapon
- rotating runes or energy bands
- orbiting particles around a shield or character
- elemental enchantments that should visibly wrap a 3D-looking sprite

For ordinary fire sparks that rise away from an object, a separate drift model
may be more appropriate.

## Regression note

ParticleDrift v1/v1.1 was visually judged inferior because the sparks appeared
displaced relative to the blade. Do not combine its translation/lifetime
movement with the spiral implementation without a separate visual test.

## Current patch candidate

`WeaponFX_SpiralRestore_v1.zip` restores the spiral motion using the unified
monotonic timebase. It is a source patch and has not yet been assembled with
Apktool M or tested in-game.
