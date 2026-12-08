# WeaponFX Diagnostics v1.0 — Throwable deduplication (2026-12-08)

## Purpose

The supplied `WeaponEnchantmentFX_log.txt` contains 50,946 lines. Python inspection counted 1,959 repetitions of the same Poison `VerifyError` renderer-catch header, each accompanied by a repeated stack trace. The same file also contains 1,631 occurrences of the historical `IllegalAccessError` text. These are repeated log records, not evidence of that many distinct defects.

## Source finding

The project already has `WeaponFXDiagnostic.smali`:
- `logOnce(String,String)` uses a synchronized `HashSet` to suppress previously seen keys.
- `logProbe` and `logResolution` already route through `logOnce`.
- `logThrowable(String,Throwable)` was the exception: it wrote the full stack trace directly to `WeaponEnchantmentFXLog.log(String)` on every invocation.
- `WeaponFXGenericLayerRenderer.draw()` calls `logThrowable` from its renderer-wide Throwable catch, so a persistent per-frame exception floods the log.

## v1.0 patch

Archive: `WeaponFX_Diagnostics_v1.0_ThrowableDedup_2026-12-08.zip`

SHA-256: `b894edb93a7abbc535a53f1dcc9f4ebdc878f3e6f8a89144441ca28bc73359f6`

Contains only:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDiagnostic.smali`
- `README.txt`

Change:
- `logThrowable` now builds a deduplication key from caller tag + exception class name + exception message.
- It still captures and retains the complete stack trace for the first occurrence.
- It passes the key and trace through the existing synchronized `logOnce` method.
- Identical repeated exceptions are suppressed for the process lifetime.

No renderer, Poison runtime, RayHandler, PointLight, Fire, Cold or Shock code was changed. Do not add a duplicate `WeaponFXDiagnostic` class; replace the existing one.

## Validation and limitations

- Python source-level checks: method uniqueness, local register declaration, expected `StringBuilder` invoke owner, deduplication call and literal scan passed.
- ZIP CRC test passed; archive contains exactly the one Smali file and README.
- No Apktool assembly, DEX verification, APK build/install or device test was performed.
- This is process-lifetime deduplication, not time-window throttling. A distinct exception class/message or caller tag is logged separately.
- The current patch does not add periodic suppression summaries or log levels. Those can be considered after verifying that deduplication works on device.

## Test

1. Apply the archive by replacing the existing `WeaponFXDiagnostic.smali`.
2. Build and launch the game.
3. Reproduce the same persistent renderer exception.
4. Confirm that only the first matching stack trace is written, rather than one per frame.
5. Confirm that a different exception (different class/message) still gets its own full trace.

Do not infer that the Poison light lifecycle issue is fixed by this diagnostic-only patch. It changes logging behavior only.
