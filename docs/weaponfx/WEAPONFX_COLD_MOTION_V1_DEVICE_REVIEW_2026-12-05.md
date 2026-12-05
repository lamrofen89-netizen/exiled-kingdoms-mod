# WeaponFX Cold motion v1 — device review and continuation — 2026-12-05

## Context

This report records the user-supplied gameplay clip `787257.mp4` after installing `WeaponFX_Cold_NewMotion_v1_candidate.zip`.

- Clip duration: approximately 14.7 seconds.
- The Cold effect is visibly rendering; it is not globally disabled.
- The particles are too widely dispersed and do not read as a compact aura attached to the weapon.
- In sampled frames, tiny cyan/white particles form a loose, nearly circular cloud around the character/weapon area. The weapon sprite itself is blue and concentrated, while the particle cloud remains much broader.
- This is a visual review of the supplied clip, not proof of the exact mathematical cause.

## Candidate history

### Cold Bow Motion + Light v1

- Candidate ZIP: `WeaponFX_Cold_BowMotion_Light_v1_candidate.zip`
- SHA-256: `41c7428c1069aebb0809f338814521c74f505cd0a3763691ffde785e71f90c80`
- Baseline: `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`
- Changes: GenericLayerRenderer, ParticleMotion, DynamicLight and nine WFXM resources.
- Not assembled or independently runtime-tested by assistant.

### Cold New Motion v1

- Separate Cold motion helper was introduced; GenericLayerRenderer was changed to route Cold through it.
- User installed it and supplied the clip reviewed here.
- User reports that there are problems. Candidate is not accepted.
- Assistant did not assemble the Smali or build the APK.

## Visual finding

The effect has particle visibility but fails the target silhouette:

- Too much spatial spread.
- Weak attachment to the weapon.
- Reads as a character-centered particle halo rather than a tight weapon enchantment.
- The target remains dense, compact pixel clusters attached to WFXM weapon geometry, with small independent drift and occasional short chips.
- Avoid spiral/orbit motion, broad radial expansion and flame-like continuous rise.

## Technical hypotheses to test, not yet confirmed

1. Check whether the new helper returns local offsets or already transformed offsets.
2. Trace the exact point where WFXM mask coordinates become screen/world coordinates.
3. Confirm that Cold motion is applied in weapon-local space before the existing WFXM transform.
4. Rule out adding the character/weapon center twice.
5. Check scale conversion: local pixel units, world units and render scale must not be mixed.
6. Verify that per-particle phase/seed does not correlate into a shared circular pattern.

## Required next implementation

- Inspect the exact installed `WeaponFX_Cold_NewMotion_v1_candidate.zip` and compare it with the user's previously working `WeaponFXGenericLayerRenderer.smali`.
- Use Python to extract and compare Smali and simulate motion trajectories on actual WFXM points.
- Keep a separate `WeaponFXColdMotion` helper. Do not revert to Fire motion as the final design.
- Keep Fire's existing motion methods, dedicated renderer and Longbow Stage24 path unchanged.
- Keep Cold light isolated until particle attachment and motion are correct.
- Prepare a motion-only corrective patch containing only required changed/new files.

## Validation boundary

- Video inspection: PASS (visual evidence reviewed).
- Effect visibility: confirmed in clip.
- Desired visual quality/weapon attachment: FAIL / not accepted.
- Mathematical root cause: not yet proven.
- Smali assembly, APK build and independent device test: not performed by assistant.
