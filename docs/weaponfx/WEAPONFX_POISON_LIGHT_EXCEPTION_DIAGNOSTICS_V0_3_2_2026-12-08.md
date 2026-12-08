# WeaponFX Poison v0.3.2 — dynamic-light exception diagnostics

Date: 2026-12-08  
Status: diagnostic patch prepared; awaiting Apktool M build and in-game log.

## Current evidence

The latest user-provided `WeaponEnchantmentFX_log.txt` (SHA-256 `c9cb183af3daf3657748721b91435653303a12a55f5ce6f7f984373c90c77192`) contains 27,824 lines.

The final render sequence confirms:

- `FXGENERIC draw entry reached`
- `FXGENERIC gates passed: settings=true effect profile enabled`
- `FXGENERIC mask points available`
- `FXGENERIC Poison light branch reached`
- `FXGENERIC dynamic light update failed; particle rendering continues`
- `FXGENERIC Poison-only profile: Fire particle loop bypassed`
- `WeaponFX POISON v0.2.0 procedural pixel runtime reached`

The Poison-only branch and WFXM point acquisition are therefore reached. The dynamic-light failure is caught inside the light-update handler and the current handler logs only a generic message.

The log contains 1,959 earlier `VerifyError` messages from the old `WeaponFXPoisonRuntime.drawCore()` register-type failure. They occur in the earlier portion of this same log; no later VerifyError appears after the final renderer path resumes around line 27,468. These historical repetitions are not evidence that the final runtime path still fails verification.

No `POISON LIGHT:` markers appear in the supplied log. The renderer branch marker is present, but the helper-level diagnostic markers are absent. This means the log does not prove that the installed helper matches the v0.3.1 diagnostic source.

## Root cause of missing diagnostic detail

The light-update catch in `WeaponFXGenericLayerRenderer.draw()` currently:

1. receives the thrown `Throwable`;
2. logs only `FXGENERIC dynamic light update failed; particle rendering continues`;
3. continues particle rendering.

The project already contains `WeaponFXDiagnostic.logThrowable(String, Throwable)`, which formats the complete Android stack trace using `Log.getStackTraceString()` and writes it through `WeaponEnchantmentFXLog.log()`. The light-update catch was not calling this existing helper.

## v0.3.2 patch

Archive: `WeaponFX_Poison_v0.3.2_exception_trace_diagnostics_2026-12-08.zip`  
SHA-256: `61a2d0c0a9a9ced9b519c7135974223abc068770b6211e20d85eae36faba4b45`

Only two Smali files are included, plus README:

- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXPoisonLightRuntime.smali`

Changes:

- The existing light-update catch retains its generic fallback marker and additionally calls the already-existing `WeaponFXDiagnostic.logThrowable(String, Throwable)`.
- Poison Light emits one-time checkpoints for:
  - entry to `update()` and RayHandler request;
  - RayHandler availability;
  - immediately before and after the PointLight constructor;
  - immediately before and after `setPosition`;
  - immediately before and after `setDistance`.
- Retains the v0.3.1.1 `const/16 v2, 0x8` assembler correction.
- No changes to Shock, Fire, Cold, Poison particle motion, or PointLight tuning are intended.

## Apply and test

Apply v0.3.2 after v0.3.1.1, replacing only the two listed Smali files. Rebuild with Apktool M, then load the Poison test weapon once and retrieve:

`Download/Log_ek/WeaponEnchantmentFX_log.txt`

Expected result: the log contains `FXGENERIC dynamic light exception detail` followed by the exception and stack trace, plus the last successful `POISON LIGHT:` checkpoint.

## Validation and limitations

Performed here:

- ZIP integrity test passed.
- Archive contains exactly two Smali files and README.
- Confirmed the baseline contains the exact `WeaponFXDiagnostic.logThrowable(String, Throwable)` method.
- Confirmed method and end-method counts remain balanced.
- Confirmed the earlier out-of-range `const/4 v2, 0x8` is absent from the patched light class.
- Added checkpoint IDs use `const/16`.

Not performed:

- No Apktool assembly.
- No DEX verification.
- No APK installation or device test.
- No claim that Poison PointLight is now visible.

Next step is to obtain the real exception trace before changing the PointLight implementation.
