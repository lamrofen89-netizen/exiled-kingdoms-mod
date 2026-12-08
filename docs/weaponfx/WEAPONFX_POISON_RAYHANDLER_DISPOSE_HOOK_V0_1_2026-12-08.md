# WeaponFX Poison — RayHandler dispose hook v0.1

**Date:** 2026-12-08  
**Status:** user-confirmed working across location transitions

## Problem

The Poison dynamic PointLight could disappear after a location transition. The shared RayHandler is disposed and recreated during level changes. The Poison light had its own lifecycle, but it was not explicitly cleared at the RayHandler disposal boundary.

## Narrow fix

Patch archive: `WeaponFX_Poison_RayHandler_dispose_hook_v0.1_2026-12-08.zip`  
SHA-256: `5d69c9e14282bab1c9131339dbbde728827d2aa2ca2d1b8ceb59d8eb0dda3a6a`

Changed file:
- `smali/c/f.smali`

Hook:
- Method: `dispose()V`
- Placement: at method entry, before the original RayHandler disposal code.
- Call: `WeaponFXPoisonLightRuntime.reset()V`

This removes the Poison PointLight while the old RayHandler is still alive. The original disposal body then proceeds unchanged.

## Scope and compatibility

- Poison-specific cleanup only.
- Does not call the broad `WeaponFXDynamicLight.reset()`.
- Does not modify Fire, Cold, or Shock light runtimes.
- Does not alter the original RayHandler disposal logic beyond the entry hook.
- Requires the existing `WeaponFXPoisonLightRuntime.reset()V` helper from the installed Poison runtime.

## Runtime evidence

The user explicitly confirmed: **“Работает.”** The attached post-patch `WeaponEnchantmentFX_log.txt` contains 304 lines (24,592 bytes). Its final line (304) is `DYNAMIC_LIGHT: RESET`, consistent with the disposal cleanup path being reached.

The same log also contains an earlier `IllegalAccessError` at line 115 and earlier `RayHandler is NULL` messages. They occur earlier in the file and are not treated as evidence that the final installed hook is still failing; the user's runtime confirmation takes precedence for acceptance.

## Validation boundary

- Patch was prepared as a minimal Smali replacement archive.
- No assistant-side Apktool assembly, DEX verification, APK build, or installation is claimed.
- Runtime acceptance is based on the user's explicit device confirmation.

## Accepted result

Keep this hook in the Poison implementation. Do not remove it or replace it with a broad shared-light reset during future refactoring. Continue Spirit and Decay as separate effect runtimes without reopening accepted Fire, Cold, or Shock behavior.
