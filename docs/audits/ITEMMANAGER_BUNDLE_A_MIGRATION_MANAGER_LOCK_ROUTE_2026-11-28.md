# ItemManager Bundle A — Migration lock route verified (2026-11-28)

## Source-backed callsite scan
Exact baseline archive:
- `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

A full scan of both `smali/` and `smali_classes2/` found exactly **one** direct callsite for:
`ItemOwnerMigration.migrate(Object,Object)`

Callsite:
- `smali/net/fdgames/mod/ItemOwnerRegistry.smali`
- line 83 in the baseline scan
- invoked from Registry's owner resolution path

## Consequence for synchronization design
Migration does not need a standalone lock domain if Registry is converted to Manager-first facade/core and this sole call path is guaranteed to execute under `ItemStatusManager.class` monitor.

Proposed migration transformation:
1. Remove `synchronized` from Migration.migrate to eliminate the Migration monitor.
2. Keep merge algorithm and partial progress unchanged.
3. Preserve diagnostic calls and conflict logging, but ensure they execute only inside the Manager gate during this migration path.
4. Re-verify callsites after transformation. If any new direct caller is added later, it must route through the Manager gate.

This reduces the M->R->Mi lock chain to M->R and avoids the Registry->Migration->Manager inversion. This is a design proof based on the exact baseline callsite scan, not yet an integrated transformation.

## Semantics to preserve
- Null legacy/canonical objects and same-object migration remain no-op.
- Missing legacy map remains no-op.
- If canonical map is absent, legacy map becomes canonical and legacy key is removed.
- If canonical exists, only absent slot keys are copied; conflicts retain canonical records and log both sides.
- Legacy map is removed after merge loop completion.
- Exceptions/partial progress must not be artificially rolled back.

## Status
Audit and route design only. No installable Bundle A patch or build claim.
