# ItemManager Bundle A — Trace logSlot Manager facade prototype (2026-11-28)

## Exact baseline
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Verified lock edge
Baseline `ItemManagerTraceDiagnostic.logSlot()` was synchronized on Trace monitor (T), and inside it:
- Registry.resolveOwner() (R)
- reads physical Items slot getters
- directly reads Manager owners and per-owner records (M)

This creates T->R/M. Manager methods also call Trace.logSlot(), creating the reverse M->T path.

## Scratch prototype
Archive: `ItemManager_BundleA_trace_manager_facade_scratch.zip`
Changed-only entries:
- `ItemStatusManager.smali`
- `ItemManagerTraceDiagnostic.smali`

Transformation:
- Added synchronized Manager facade `traceLogSlot(String,Object,int,int)`.
- Original synchronized Trace method renamed `logSlotCore`, retaining its T monitor.
- Existing public `logSlot` becomes a compatibility delegate to the Manager facade.
- All existing callsites remain source-compatible and automatically route M->T.

## Lock result
The new hierarchy is M->T. The Trace monitor is still used by begin/end/isOperationActive and logSlotCore, but those operations do not acquire M. Thus the audited reverse T->M edge from logSlot is removed in the prototype. The remaining lock duration still includes physical sampling and diagnostic file output while M/T are held; this is a contention concern, not solved by this prototype.

## Static checks
- Changed-only ZIP contains 2 entries.
- ZIP CRC passed.
- Method header uniqueness passed.
- Labels checked per method; no duplicates.
- Branch targets checked per method; none missing.
- No assembly/build/runtime test was performed.

## Status
Scratch only. Do not integrate until diagnostics are reviewed and the complete Bundle A lock architecture is assembled.
