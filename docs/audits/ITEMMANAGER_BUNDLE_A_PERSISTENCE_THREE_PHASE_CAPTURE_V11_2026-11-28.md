# ItemManager Bundle A — Persistence three-phase capture prototype v11 (2026-11-28)

## Artifact
`ItemManager_BundleA_COMBINED_scratch_v11_20261128.zip`
- Changed-only archive: 17 Smali files (15 prior files + 2 Capture DTO classes).
- SHA-256: `c0428c1eca9551ce72aff6eaa0f36eac606badfba0b5fd98088417e780324eda`.
- Scratch only; not an installable candidate.

## Capture route
Public Persistence `capture()` obtains Work from synchronized Manager facade, then finishes outside M. A legacy Manager `captureItemManagerPersistence()` compatibility method delegates to Persistence capture without owning M.

### Phase A — under canonical M
- Copies Data and nextInstanceId.
- Copies OwnerData and owner tokens into parallel transient Work lists.
- Copies RecordData scalars and deep status values for identity-eligible records.
- Creates transient CaptureCandidate records holding ownerToken, OwnerData, RecordData, slot/itemId and action.
- Samples Trace operation state per eligible record, preserving baseline call granularity.
- No physical resolver calls and no logging.

### Phase B — outside M
- Resolves physical ItemId.
- Classifies candidates: identity skip, trace include, unverified include, match include, no physical slot skip, mismatch skip.
- No canonical mutation and no diagnostic file output.

### Phase C — synchronized Manager facade
- Refreshes Data.nextInstanceId.
- Reconciles owner existence against current canonical owner map, dropping owner DTOs whose tokens no longer exist.
- Revalidates candidate canonical record by owner token + slot + itemId + instanceId.
- Refreshes detached status map from current canonical ItemRecord.
- Adds only revalidated candidates to OwnerData records.
- Candidates removed/replaced between Phase A and C become `PERSIST_CAPTURE_SKIP_CANONICAL_CHANGED`.
- No logging inside this gate.

### Phase D — outside M
- Emits prior identity/physical/include diagnostics from detached Candidate scalar data.
- Emits canonical-changed diagnostic for stale candidates.
- Emits PERSIST_EXPORT boundary.
- Transient Work/Candidate owner-token references are dropped after capture returns; returned Data contains only persistence DTOs.

## Semantic model tests
- Stable-state old vs split equivalence: 500/500 random cases, including output records, owner retention and diagnostic classifications.
- Canonical mutation revalidation: 300/300 cases. Removed/replaced records are not emitted; matching records refresh statuses from canonical state.
- These are Python model tests, not execution of Smali.

## Static preflight
- Targeted checker: 99 methods, 0 errors, 1 expected missing target warning (`ItemManagerVerifyDiagnostic.smali` absent from changed-only ZIP).
- Expanded overlay checker: 197 methods, 0 structural errors.
- Internal mod invoke resolution: 0 unresolved.
- ZIP CRC: PASS.
- No Apktool assembly, APK build, installation or runtime test.

## Remaining caveat
Physical sampling is best-effort between Phase A and Phase C. A physical container may change after sampling but before the canonical revalidation gate. Canonical Owner/Record/Status/counter state is revalidated/refreshed; physical state is not made atomic. This limitation is documented and must not be described as an atomic physical snapshot.
