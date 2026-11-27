# ItemManager Bundle A — Forge Tooltip Manager facade prototype (2026-11-28)

## Baseline
Archive `EK ENB 3.0_src(5).zip`; SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Verified baseline callsites
Full Smali scan found **0 direct callsites** for `ForgeTooltipDiagnostic.logSelection`. The diagnostic is dormant in the baseline, but its implementation had a lock edge:
Forge monitor F -> Registry R and Manager M. Manager paths also call diagnostic systems, so this lock domain was considered unsafe if enabled.

## Scratch prototype
Archive: `ItemManager_BundleA_forge_manager_facade_scratch.zip`
Changed-only ZIP (2 files):
- `ItemStatusManager.smali`
- `ForgeTooltipDiagnostic.smali`

Transformation:
- Original synchronized method renamed `logSelectionCore`, monitor removed.
- Public compatibility method `logSelection` retained as a delegate to new Manager facade.
- Added synchronized Manager facade `forgeTooltipLogSelection` acquiring canonical M and calling Core.
- Diagnostic behavior and read-only nature preserved; no binding or InstanceId creation introduced by this transformation.

## Lock route
M -> Forge Core. The Forge monitor is removed, eliminating F as an independent lock domain.

## Static checks
- ZIP CRC passed.
- Changed-only entries: 2.
- Duplicate method headers checked: none.
- Full method-level label/branch/register validation remains to be run through the project static checker before any integration.
- No Apktool build or runtime test performed.

## Status
Scratch prototype only. Because baseline callsite count is zero, this change has no live behavior effect unless diagnostic is later activated, but it makes that activation's synchronization route canonical.
