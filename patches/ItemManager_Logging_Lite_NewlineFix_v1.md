# ItemManager Lite Logger Newline Fix v1 — 2026-11-28

**Status:** prepared candidate; static checks only; user runtime test pending.

## Exact baseline
- `EK ENB 3.0_src.zip`
- SHA-256: `76aabc415d62fedff6bd085afd68192f2b1f694719166788318d9d798d3f77fc`
- 5,012 ZIP entries; 4,789 Smali files; ZIP CRC passed.

## Patch
ZIP: `ItemManager_Logging_Lite_NewlineFix_v1_20261128.zip`
SHA-256: `b7bf9483a576eb5f887dc3476caa84850772a7e1fde9bdb83e60cc6e87243fcf`

Only replacement: `smali/net/fdgames/mod/ItemStatusDebugLog.smali`.

The private `write(String)` method normalizes literal escaped `\\n` sequences into real line breaks and appends a newline to messages that do not already end in one. No ItemManager or Transfer Core mutation logic is changed.

## Static checks
- ZIP CRC passed.
- ZIP contains only the logger Smali and README.
- `.locals 6`; local-register references stay in v0–v5.
- Existing method descriptor and write path preserved.
- No Smali assembly, APK build, install or runtime test performed by assistant.

## Test request
Install on the current baseline and capture a compact ItemManager log. Confirm each Transfer Core marker appears on a separate line and no duplicate blank-line flood occurs. Transfer Core logic must remain unchanged.
