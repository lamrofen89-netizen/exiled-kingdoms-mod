# Poison RayHandler diagnostic patch v0.3.4.1 — preserve clearPointLight access (2026-12-08)

## Finding from the latest user log

The new `WeaponEnchantmentFX_log.txt` is 11,557 bytes / 141 lines. It contains:
- `DYNAMIC_LIGHT: RESET` followed by `DYNAMIC_LIGHT: SET_HANDLER` at lines 98–99.
- Poison renderer branch reached at line 113.
- Immediately afterward, `WeaponFXGenericLayerRenderer.draw()` throws `IllegalAccessError` at line 115 because `WeaponFXDynamicLight.clearPointLight()V` is inaccessible.
- The stack points to `WeaponFXGenericLayerRenderer.draw(...:258)`.

This exception occurs before the Poison light update reaches `WeaponFXPoisonLightRuntime`. Therefore the later `GET_HANDLER_NULL` diagnostic is not reached in this failed renderer pass. The log does not establish a RayHandler-null failure after the handler is registered.

## Root cause

The original v0.3.3 patch correctly changed:
```smali
.method private static clearPointLight()V
```
to:
```smali
.method public static clearPointLight()V
```

However, the v0.3.4 lifecycle diagnostic archive was built from a source snapshot in which the method was private. Applying v0.3.4 after v0.3.3 silently reverted the access fix and reintroduced the exact `IllegalAccessError`.

This was a patch composition error. The user log conclusively exposes it.

## Corrected patch

Archive: `WeaponFX_Poison_v0.3.4.1_RayHandler_access_preserved_2026-12-08.zip`

SHA-256: `34531205b81d84e698172137120fa6816997cc65d4e49b574df92601d50f50b3`

Contains only:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDynamicLight.smali`
- `README.txt`

The corrected file retains all v0.3.4 lifecycle markers:
- `DYNAMIC_LIGHT: RESET`
- `DYNAMIC_LIGHT: SET_HANDLER`
- `DYNAMIC_LIGHT: GET_HANDLER_NULL`

and restores:
```smali
.method public static clearPointLight()V
```

Python validation: exact modifier correction, required marker presence, no private declaration remaining, ZIP CRC PASS. The archive has exactly two entries.

Not performed: Apktool assembly, DEX verification, APK build/install or device test.

## Install and next test

Use v0.3.4.1 as the final replacement for `WeaponFXDynamicLight.smali`. Do not apply original v0.3.4 afterward. Rebuild and confirm that the `IllegalAccessError` is gone. Only then can the new log establish whether `GET_HANDLER_NULL` occurs after location transition.

Fire, Cold, Shock, Poison particle logic and PointLight method bodies are not changed. The accepted Shock status remains closed.
