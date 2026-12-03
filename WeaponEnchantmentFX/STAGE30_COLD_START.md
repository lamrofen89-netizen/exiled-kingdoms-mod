# Stage30 Cold Start — Runtime-first integration pivot
Date: 2026-12-01
Branch: weapon-enchantment-fx

## User decision
Pause flame-shape/brightness research. Try an early in-game integration now, then improve visuals after proving the FX renders.

## Current local artifact audit
Reviewed `WeaponEnchantmentFX_AnimatedGlow_v1.6.2_patch.zip` (CRC PASS, 2 files). Not install-ready. Static review found:
- Packed Batch color overwrites computed glow X, then packed-color float is passed as draw X.
- Color restoration uses overwritten register, so Batch color state may leak.
- drawGlow lacks exception-safe color restoration.
The artifact README explicitly says source-reviewed only, not assembled/build/game-tested.

## Integration plan
1. Obtain current authoritative Smali baseline.
2. Fix/simplify bridge; first prototype uses only `fire_small`, no glow.
3. Keep master OFF by default, add explicit test switch and low-volume log.
4. Hook end of `Character.a(Batch)` only after verifying exact method/signature.
5. Python structural validation, assemble/build in verified toolchain.
6. Test hero Fire weapon: toggle off/on, idle, movement, 8 facings. Confirm overlay visible and actor-relative.
7. Add glow only after core is proven. Calibrate attachment; current actor-relative placement is not a weapon transform.

## Blocker
Current Smali baseline archive is not present in active workspace. No hook patch can responsibly be regenerated or assembled until it is available.

## No claims
No Smali assembly, DEX conversion, APK build, installation, or game test performed. Native fire textures unchanged. Stage29 geometry research preserved but not priority.

---

# Stage31 — Particle drift model and spiral archive
Date: 2026-12-03

## Current baseline update
The stable Smali baseline is now available in the active workspace:
- `EK ENB 3.0_src.zip`
- SHA-256: `2ce4c4ee68a1d0c11ff8034c98fd3a9a3bf6b62e14715499ed3aa0ba0de2a01b`

Stage62 v1 RayHandler hook patch remains withdrawn. Do not reinstall it.

## Decision: preserve spiral as a separate concept
The previous particle motion is retained as a reusable design concept, not used for fire sparks.

Its behavior came from:
- per-particle phase offset: `particleIndex * 0.617`;
- shared time-driven angular phase;
- a second sinusoidal coordinate with another phase/frequency.

Since each particle was anchored to a different opaque point on the weapon mask, the two periodic offsets created a travelling spatial wave that appeared as a spiral around/along the blade. This is stylized periodic motion, not a realistic spark trajectory.

Potential future applications:
- magical vortex or orbiting energy;
- rotating runes or glyphs;
- circular aura around a weapon, character, or projectile;
- arcane trails where cyclic motion is desirable.

Keep it as a distinct effect mode with independent parameters. Do not silently reintroduce it into the fire emitter.

## New fire-particle model
Prepared candidate patch: `WeaponFX_ParticleDrift_v1.zip`

Target:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali`

Design:
1. Sample spawn anchors from the current weapon mask.
2. Stagger particle lifetimes deterministically across 108 particles.
3. Move sparks upward over a short lifetime.
4. Add only a small lateral flutter, with no global orbit around the blade.
5. Fade alpha over the particle lifetime.
6. Preserve `fire_small` animation and the monotonic elapsed-time source.
7. Preserve and restore the incoming Batch color.

Implementation notes:
- Includes the elapsed-time helper from the timebase-unified renderer.
- Uses existing `WeaponFXMath.sin(F)F`; no dependency on LibGDX `MathUtils`.
- Uses the existing mask cache and 108 mask-bound samples.
- Batch API signatures and Color fields were checked against the baseline Smali.

## Validation status
Source-level checks only:
- baseline contains `WeaponFXLayerRenderer.smali`, `WeaponFXMath.smali`, and `WeaponFXMaskCache.smali`;
- no duplicate labels or unresolved branch labels in the edited renderer;
- Batch and Color signatures checked against baseline.

Not performed:
- Smali assembly;
- DEX conversion;
- APK build;
- installation or device test.

The workspace has no Smali assembler available, so this patch is a candidate for user-side assembly and in-game validation, not a verified working build.

## Next test focus
- Confirm sparks remain attached to the weapon silhouette at all 8 facings.
- Confirm upward drift reads clearly and does not look like a blade-wide translation.
- Confirm alpha fade and original Batch tint restoration do not affect subsequent game rendering.
- Check performance and visual density; tune lifetime, drift distance, flutter amplitude, and particle count only after the first device result.

## Cautions
- This patch does not implement or verify native dynamic lighting.
- Do not mix this patch with Stage62 RayHandler hooks.
- Back up the installed renderer before replacing it.
