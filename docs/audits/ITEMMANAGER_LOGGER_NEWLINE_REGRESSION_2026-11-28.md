# Lite Logger newline patch regression — 2026-11-28

## Runtime result
User installed `ItemManager_Logging_Lite_NewlineFix_v1_20261128.zip`. New log:
- `item_manager_debug_3.txt`: 1,123,032 bytes (~1.12 MB), 18,149 lines.
- Newline formatting is corrected: markers and messages are separated into individual lines.
- However, the logger whitelist/verbose filter from Lite v2 was not preserved by newline-fix v1. Diagnostic noise returned: 4,588 STATUS_VALUE_READ, 972 PHYSICAL_AUDIT, 138 OWNER_MAP_SNAPSHOT, 771 RECORD_CLEAR_SLOT and 360 snapshot records.
- This is a patch regression in logging only; no ItemManager transfer logic is changed.

## Transfer Core runtime
10 `[IM_TRANSFER_CORE_V2] ENTER` operations and 10 `[IM_TRANSFER_CORE_V2] SUCCESS` outcomes. No `TRANSFER_FAIL`, `MISMATCH`, ERROR or WARNING markers found in the ItemManager log. The broader log has 14 operation begin/end pairs; all completed.
Scenarios visible include hero-to-ground-loot, loot-to-loot, take-all loot-to-hero, companion-to-hero, hero-to-world-container, and hero-to-ground-loot drops.

## Startup log
No crash/fatal/exception markers found. The repeated `quest:bounty_solliga` initialization error remains and is unrelated to the logger/Transfer Core patch. Forge debug reports `MAINHAND_DAMAGE_APPLY itemId=380 slot=100 instanceId=239 level=1`.

## Corrected candidate
`ItemManager_Logging_Lite_NewlineFix_FilterPreserved_v2_20261128.zip` — based directly on Lite Filtered v2, with newline normalization inserted only in `write(String)`; compact whitelist and `verboseEnabled` preserved.
SHA-256: `b66cf974eb8d6e24aa7522e5cbe3623c8087888eaab9ce735956fca1ce2e2aac`.
Static checks: ZIP CRC PASS, only logger Smali + README, filter markers preserved, `.locals 6`, local registers v0-v5. No assembler, APK build or runtime test by assistant. Runtime test pending.
