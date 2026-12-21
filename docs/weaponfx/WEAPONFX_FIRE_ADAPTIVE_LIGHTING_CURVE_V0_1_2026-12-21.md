# WeaponFX Fire adaptive lighting curve v0.1

**Date:** 2026-12-21  
**Status:** static candidate, pending Smali assembly and user runtime acceptance.

## Baseline
- Exact source archive: `EK ENB 3.0_src.zip`
- SHA-256: `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`
- The second uploaded copy has SHA-256 `908727cf6c2689356fa095435c6d616c394cbebc33bae963020538579926ec3b`; it is not byte-identical to the patch baseline.

## Runtime evidence used
- Diagnostic captures show RayHandler ambient RGBA changing between bright and dark scenes.
- Several external map torches are present as ordinary PointLights.
- Earlier Fire sampling could return zero while sources existed in the arrays, because sources outside their effective radius correctly contribute zero at the sampled point.
- The previous sampler selected only the maximum contribution per array, then the maximum of the two arrays. It did not accumulate overlapping external lights.
- The previous Fire scale had a 0.65 floor, limiting the amount of daytime/local-light suppression.

## Implementation
- New `WeaponFXFireLightingCurve` computes a Fire-only scale from ambient luminance and aggregate external PointLight illumination at the weapon centroid.
- Formula: `clamp(1 - 0.72 * max(ambientLuminance, localLightSum), 0.28, 1.0)`.
- Local PointLight contributions are accumulated across both RayHandler arrays, saturating at 1.0.
- Lights marked `weaponFXOwned` are excluded. The old arbitrary 0.2-world-unit origin skip is not used by the new Fire sampler.
- Only `WeaponFXFireLightRuntime` is redirected to this new curve. Shared `WeaponFXLightingProfile` behavior and Spirit call sites are not changed.
- Existing Fire PointLight applies the scale to both radius and alpha. At maximum illumination it retains 28% of both. ParticlePool and Surface Sheath rendering are untouched, so the flame remains visible independently of the world-light halo.

## Payload
- `smali/c/f.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFireLightRuntime.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFireLightingCurve.smali` (new)

Patch ZIP: `WeaponFX_Fire_Lighting_Curve_v0.1.zip`  
SHA-256: `4f81a0403cdf8015b30cdbdb9356da964ef77456651c43a11e104077a935b183`

## Validation and limits
- Python checks: new method boundaries, branch labels, duplicate labels, register windows and declared `.locals` passed.
- ZIP CRC passed.
- Numerical response sanity check: illumination 0 / 0.35 / 0.50 / 0.75 / 1.0 maps to scale 1.00 / 0.748 / 0.64 / 0.46 / 0.28.
- Smali assembler, Apktool, APK build, install and device runtime tests were not performed. Do not mark accepted until the user builds and tests.
- Test one weapon across darkness, one nearby torch, overlapping torches, and daylight. Verify smooth halo reduction and persistent visible flame.
