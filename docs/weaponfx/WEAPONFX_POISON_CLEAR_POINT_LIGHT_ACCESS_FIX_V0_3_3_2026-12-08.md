# WeaponFX Poison v0.3.3 — clearPointLight access fix

**Date:** 2026-12-08  
**Status:** narrow source-level fix prepared; awaiting user-side build and runtime test.

## Runtime evidence

The latest supplied `WeaponEnchantmentFX_log.txt` is 4,942,648 bytes and 50,735 lines. Its final repeated failure is:

```
java.lang.IllegalAccessError:
Method 'void net.fdgames.mod.weaponfx.runtime.WeaponFXDynamicLight.clearPointLight()'
is inaccessible to class
'net.fdgames.mod.weaponfx.runtime.WeaponFXGenericLayerRenderer'
```

The stack points to `WeaponFXGenericLayerRenderer.draw()` at the Poison light branch. The log also shows the generic renderer gates passed and mask points were available. Therefore the Poison branch is reached; the current failure is access control, before the target method body executes.

The earlier `VerifyError` messages in this log occur earlier in the file and refer to the previous `WeaponFXPoisonRuntime.drawCore()` register-type issue. The final/latest repeated failure is the `IllegalAccessError` above.

## Source verification

In the supplied `WeaponFXDynamicLight.smali`:

```smali
.method private static clearPointLight()V
```

In the supplied v0.3.1.1 renderer source, the Poison branch calls:

```smali
invoke-static {}, Lnet/fdgames/mod/weaponfx/runtime/WeaponFXDynamicLight;->clearPointLight()V
```

The method is static and the invoke opcode/descriptor match. The defect is the `private` access modifier: a different class cannot invoke it.

## Patch

`WeaponFX_Poison_v0.3.3_clearPointLight_access_fix_2026-12-08.zip`  
SHA-256: `805d0e13f5ec2aadca7099efb9d14786cb317600e8109e40d69a57cad8133c00`

Only changed Smali line:

- Before: `.method private static clearPointLight()V`
- After: `.method public static clearPointLight()V`

Included files:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDynamicLight.smali`
- `README.txt`

No method body, field, invocation, PointLight tuning, Shock/Cold/Bow behavior or particle logic was changed. The internal calls from `WeaponFXDynamicLight.tick()` and `reset()` remain valid.

## Validation and limits

- Exact declaration and external caller verified against the supplied source files.
- ZIP contains only the one changed Smali file plus README.
- ZIP CRC: PASS.
- Source diff: one modifier change only.
- No Apktool assembly, DEX verification, APK build/install, or device test performed by assistant.

## Next test

Apply v0.3.3 over the v0.3.2 diagnostic state, rebuild, and test a Poison weapon. Confirm the green light appears and clears on unequip/level transition. If another light exception appears, inspect its full stack trace; do not change Shock or rewrite the PointLight lifecycle without new evidence.
