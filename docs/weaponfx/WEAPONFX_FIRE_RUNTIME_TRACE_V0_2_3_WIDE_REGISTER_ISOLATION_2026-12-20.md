# WeaponFX Fire Runtime Trace v0.2.3 — Wide Register Isolation

**Date:** 2026-12-20  
**Status:** static candidate only; not assembled or runtime-accepted.

## Runtime evidence

The newest user-supplied `WeaponEnchantmentFX_log.txt` (3,036 bytes) still reports:

```
VerifyError: Verifier rejected class WeaponFXFireParticlePoolRuntime
draw(...): [0x84] copy-reference v8<-v0 type=Conflict
```

The exception is caught by `WeaponFXGenericLayerRenderer`. Fire dispatch and mask resolution are reached, and the Fire PointLight is created/updated, but the particle/surface renderer class is rejected.

The matching `item_manager_debug_1.txt` contains:
- `FIRE_TRACE event=DISPATCH`
- `maskPoints=76` in later snapshots
- `active=0`, `spawn=0/0`, `surface=0/0`
- a WeaponFX-owned warm PointLight in RayHandler.

This confirms v0.2.2 did not resolve the verifier failure. The missing particle/surface visuals are downstream of class verification, not evidence of a missing mask or weak PointLight.

## Exact source

- User-supplied `EK ENB 3.0_src.zip`
- SHA-256: `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`
- 5,105 ZIP entries; CRC passed.
- This SHA matches the baseline used for Trace v0.2.1/v0.2.2.

## Diagnosis

In `WeaponFXFireParticlePoolRuntime.draw(...)`, `System.nanoTime()J` was stored in the wide pair `v8/v9`. The method later reuses `v8` as a reference register for the Batch argument to `drawSurface`. Trace v0.2.1/v0.2.2 added instrumentation but left the timestamp pair in the same local registers.

## v0.2.3 candidate

Archive: `WeaponFX_Fire_Runtime_Trace_v0.2_3_Wide_Register_Isolation.zip`  
SHA-256: `b4873016ad646e191a26be2f12c215045679859a7a5b091589b2fd92789f7b25`

Only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFireParticlePoolRuntime.smali` and README are included. The timestamp wide pair is moved from `v8/v9` to `v23/v24`; `.locals` increases from 23 to 25. With seven parameter words, the method uses `v0..v31`. Trace, ParticlePool, Surface Sheath, color handling and gameplay logic are otherwise unchanged.

Python static checks: register bounds and ordinary move encodings PASS; old timestamp references in v8 removed; ZIP CRC PASS.

## Not performed

No Smali assembler/Apktool execution, APK build, install or device test was performed. Do not treat v0.2.3 as accepted until the user builds and runs it. Afterward verify that the VerifyError is absent and that FIRE_TRACE reports nonzero particle activity and surface draws.

## Next step

Apply v0.2.3 to the exact source SHA above, build with Apktool M, and provide the new FX log if the class still fails verification. If the error moves to another instruction, inspect the new verifier offset rather than layering another register tweak blindly.
