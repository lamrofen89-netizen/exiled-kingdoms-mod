# ItemManager Bundle A — v11 capture callsite and mutation semantics audit (2026-11-28)

## Source-backed route scan
Combined baseline+v11 scan found:
- `captureWorkCore()`: only direct call is Manager synchronized `captureItemManagerPersistenceWork()`.
- `finalizeCaptureWorkCore(Work)`: only direct call is Manager synchronized `finalizeItemManagerPersistenceCaptureWork(Work)`.
- `finishCaptureWork(Work)`: only direct call from Persistence public `capture()`, after Work is returned from the M-gated Phase A facade.
- `logCaptureCandidate`: only internal calls from finishCaptureWork after Phase C returns.

## Preserved capture behavior
- Stackable/identity-excluded records skip before Trace operation sampling, matching baseline.
- Trace operation state sampled once per eligible record, preserving baseline call granularity.
- OwnerData is initially created for every stable OwnerToken owner, then reconciled against current canonical owners in Phase C; retained owners with no eligible records remain.
- Physical resolver outcomes preserve -1/unverified, <=0/skip, mismatch/skip, match/include.
- Included RecordData scalar identity preserved.
- Statuses are deep copied in Phase A and refreshed from canonical ItemRecord during Phase C.
- nextInstanceId refreshed during Phase C.
- Canonical owner removed after Phase A is dropped; canonical record removed/replaced after Phase A is skipped.
- Diagnostics are emitted after finalization and outside M.

## Additional model checks
- Stable-state equivalence: 500/500.
- Record removal/replacement/status mutation revalidation: 300/300.
- Owner removal and retained-empty-owner behavior: 100/100.

## Lock note
Phase B physical resolver is outside M, but its Registry fallback may reacquire the Manager facade briefly. HERO/COMPANION bridge paths do not use Registry fallback. This is a short lookup route, not the original long capture critical section.

## Remaining race
Physical state may change after Phase B sampling and before Phase C. Canonical owner/record identity is checked in Phase C, but physical state is not re-sampled. Capture is therefore best-effort, not atomic across physical containers and canonical records.
