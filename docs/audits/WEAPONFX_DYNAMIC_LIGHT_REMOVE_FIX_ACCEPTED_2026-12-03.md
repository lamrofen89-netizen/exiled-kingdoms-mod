# WeaponFX Dynamic Light removal fix — accepted runtime checkpoint (2026-12-03)

## Status

**ACCEPTED — user-confirmed runtime PASS.**

The user reports that the dynamic-light removal fix works correctly: “Все отлично. Фиксируем.” A follow-up source archive and gameplay video were supplied on 2026-12-03.

## Exact supplied source baseline

- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`
- ZIP entries: 5,046
- ZIP integrity: readable; archive CRC verification should be run before any future patch overlay.
- The exact archive contains:
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDynamicLight.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGlow.smali`
  - `smali/e/a/a/a.smali`

This upload supersedes older source hashes for future WeaponFX work. Do not assume it is byte-identical to earlier baselines.

## Confirmed removal defect

In this version of box2dlights:

- `Lc/b;->dispose()V` disposes the two mesh objects but does **not** unlink the Light from the RayHandler light collections.
- `Lc/b;->b()V` performs the Light removal path: unlink from the active/inactive RayHandler collection, clear its RayHandler reference, then dispose the meshes.

Calling `dispose()` directly left a disposed PointLight reachable from RayHandler rendering. When the weapon was unequipped and the helper cleared its own static reference, RayHandler could still visit the disposed light. This matched the observed native-crash behavior.

## Accepted correction

File: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDynamicLight.smali`

Method: `clearPointLight()V`

Accepted call:
```smali
invoke-virtual {v0}, Lc/b;->b()V
```

The previous direct `Lc/b;->dispose()V` call is superseded and must not be reintroduced.

The helper clears its `pointLight` field before removal and clears `lastUpdateNanos` afterward. The `reset()` path delegates to the same cleanup routine before clearing the RayHandler reference.

Renderer lifecycle hooks in the supplied baseline:
- `e/a/a/a.f()V`: calls `WeaponFXDynamicLight.reset()` before RayHandler disposal.
- `e/a/a/a.a(F)V`: calls `WeaponFXDynamicLight.tick()`.
- `e/a/a/a.c()V`: registers the newly created RayHandler with `setRayHandler(Lc/f;)`.

## Current WeaponFX visual checkpoint

- Spiral particle movement is retained; the user preferred this over the drift experiment.
- Stage 1 glow is accepted at alpha `0.04` and 12×12 size. In `WeaponFXGlow.smali`, alpha is `0x3d23d70a`; size is `0x41400000`.
- Stage 2 broad dual halo is rejected/discarded. Do not add it.
- Dynamic light is a real box2dlights PointLight, separate from the decorative glow sprite.
- Current dynamic-light source uses 8 rays, warm tint, nominal radius 80 with subtle breathing. These are implementation values, not a claim that the source is physically calibrated.

## Runtime evidence and limits

- User confirmed the unequip/removal fix works and supplied a gameplay video with the updated source archive.
- This is a user-reported runtime acceptance, not an independently reproduced test by the assistant.
- No assistant-side Apktool build, APK installation, or device test is claimed.
- The separate Logcat capture diagnostic v1 produced zero-byte files on the user's Android 16 device. It is not accepted and should not be used as evidence that no system crash was logged. For future native-crash investigation, capture with ADB from a host computer.

## Next-work rules

1. Start from the exact supplied archive SHA above.
2. Preserve `Lc/b;->b()V` as the sole normal removal path for this dynamic PointLight.
3. Keep reset-before-RayHandler-dispose ordering.
4. Do not reintroduce Stage 2 dual halo.
5. Keep patches changed-file-only; use Python for Smali inspection and validation.
6. Re-run a source overlay check against this exact archive before any further WeaponFX edit.
