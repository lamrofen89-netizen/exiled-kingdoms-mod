# ItemManager Bundle A — Remaining lock edges (source-baseline pass, 2026-11-27)

Baseline SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

A follow-up Python scan inspected synchronized methods and cross-domain invocations in Migration, Persistence, Seed, Trace, and ForgeTooltip.

## Confirmed cross-domain edges

| Domain | Method | Calls into |
|---|---|---|
| Mi | `ItemOwnerMigration.migrate` | M |
| P | `ItemManagerPersistence.capture` | M, T |
| P | `ItemManagerPersistence.restore` | M, L, S, R |
| S | `ContainerIdentitySeed.seed` | M, R |
| T | `ItemManagerTraceDiagnostic.logSlot` | R, M |
| F | `ForgeTooltipDiagnostic.logSelection` | R, M |

The earlier Registry Core/facade prototype is not sufficient by itself. It removes the Registry monitor from canonical operations but creates/retains an M-first entry boundary. The callers holding P/S/T/F/Mi must be coordinated to prevent reverse edges and to avoid performing slow diagnostic output or physical sampling under locks.

## Key implications

- Migration must be M-gated, not Mi-first; direct canonical `ItemStatusManager.owners` access is confirmed.
- Persistence cannot keep its own P monitor while calling Manager, Registry, Seed, and LifecycleDiagnostic. Capture/restore must be redesigned around a safe canonical boundary and detached data.
- Seed's synchronized wrapper cannot remain S-first while resolving owners or creating Manager identity state.
- Trace `logSlot` must not hold T while resolving owners or reading canonical records. Operation-state synchronization can remain a separate small domain only if it does not call back into canonical state.
- ForgeTooltipDiagnostic has an F→R/M path; it is dormant in the scanned baseline but must still be made safe or left disabled.
- LifecycleDiagnostic's direct live-map traversal is an independent blocker and must consume detached snapshots.

## Status
This is an exact-source audit. No Apktool build or game runtime test has been performed. The scratch facade archive is experimental and must not be integrated.
