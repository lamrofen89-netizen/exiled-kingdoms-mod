# Poison RayHandler lifecycle diagnostics v0.3.4 (2026-12-08)

## Findings from source comparison

The latest user-provided files were inspected:
- `WeaponFXDynamicLight.smali`
- `WeaponFXPoisonLightRuntime.smali`
- `WeaponFXGenericLayerRenderer.smali`
- `WeaponFXDiagnostic.smali`
- latest `WeaponEnchantmentFX_log.txt` (8,708 bytes; 97 lines)

The recovered baseline `EK_ENB_baseline.zip` was also inspected (5,080 entries; 4,852 Smali files).

### Shared handler lifecycle in baseline

- `smali/e/a/a/a.smali`, method `f()V`: if the active renderer and its RayHandler exist, calls `WeaponFXDynamicLight.reset()` before disposing the old `Lc/f;` handler.
- `smali/e/a/a/a.smali`, constructor: creates a new `Lc/f;`, stores it in the renderer field, then calls `WeaponFXDynamicLight.setRayHandler(Lc/f;)V`.
- A full Smali reference scan of the inspected baseline found no other external caller of `WeaponFXDynamicLight.reset()` or `setRayHandler()`.
- `setRayHandler()` ignores null input. For a different non-null handler it calls reset, then stores the new handler.
- `getRayHandler()` returns the exact same static `rayHandler` field. Shock also uses this getter, so the getter itself is not a Poison-specific incompatibility.

### Poison vs Fire/Cold/Shock

- Fire and Cold read the same shared static `rayHandler` field directly inside `WeaponFXDynamicLight`.
- Poison reads it through `getRayHandler()`.
- Shock's `WeaponFXShockArcLightRuntime` also uses `getRayHandler()`; therefore getter usage alone does not explain the Poison-only symptom.
- Poison owns a separate `PointLight`, last-update timestamp, timeout and reset/clear path. The Poison-only generic renderer branch first clears the warm Fire PointLight, then calls `WeaponFXPoisonLightRuntime.updateFromMask()`.
- Poison update returns early when the shared getter returns null. It does not assign or clear the shared handler field.
- Poison's 150 ms timeout clears only its own PointLight and timestamp; it does not null the shared RayHandler.

### Latest log evidence

The new log records one successful Poison light creation and positioning sequence, followed by a one-time `RayHandler is NULL` marker. The log has no timestamps or lifecycle markers, so the exact ordering relative to renderer disposal/recreation cannot be established from that file alone. It does not prove that the null occurred immediately after a location transition.

## v0.3.4 diagnostic patch

Archive: `WeaponFX_Poison_v0.3.4_RayHandler_lifecycle_diagnostics_2026-12-08.zip`

SHA-256: `ff1983f3cb481a7c942098295d7e4480f452477377f9528e70aa3bded4668df9`

Contains only:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDynamicLight.smali`
- `README.txt`

Adds lifecycle-only log events:
- `DYNAMIC_LIGHT: RESET` on each shared controller reset.
- `DYNAMIC_LIGHT: SET_HANDLER` whenever a new non-null handler is accepted.
- `DYNAMIC_LIGHT: GET_HANDLER_NULL` once per null interval, suppressed on repeated reads until a non-null handler is observed or reset occurs.

The added boolean only prevents repeated null messages. Existing handler ownership, reset order, PointLight logic, effect routing and colors are unchanged.

Static checks:
- Exact logger signature `WeaponEnchantmentFXLog.log(String)V` verified in the inspected baseline.
- Modified method register bounds checked: setRayHandler locals=1/max v0; getRayHandler locals=2/max v1; reset locals=1/max v0.
- New `const/4` literals within range.
- ZIP CRC PASS; exactly one Smali replacement plus README.
- No Apktool assembly, DEX verification, APK build/install or device test performed.

## Test interpretation

Apply over the currently installed Poison v0.3.3 patch stack.

After reproducing a location transition, inspect event order:
1. `RESET -> GET_HANDLER_NULL -> SET_HANDLER`: teardown/recreation sequence observed. If Poison does not recover after the final SET_HANDLER, inspect the first post-registration Poison update and its PointLight recreation.
2. `RESET -> GET_HANDLER_NULL` without a later `SET_HANDLER`: the new RayHandler registration did not occur after teardown.
3. `SET_HANDLER` without a later `RESET`, followed by `GET_HANDLER_NULL`: investigate a source/build mismatch, another write not present in the scanned baseline, or concurrent access. This contradicts the inspected write references.
4. `SET_HANDLER -> RESET -> SET_HANDLER`: expected handler replacement; correlate Poison's first update after the final registration.

This patch is instrumentation only. It does not claim to fix the Poison light disappearance. Preserve Fire, Cold and accepted Shock.
