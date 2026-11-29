# Diagnostic coverage rule and SwapSlot/MoveSlot diagnostic patch — 2026-11-29

## New project-wide rule

**Every new patch must immediately include a diagnostic-coverage review.** Review the production call path and verify that diagnostic logging is actually invoked at the relevant path, not merely that a diagnostic helper/class exists. Where coverage is missing, add path markers and before/after snapshots. Perform static reachability, signature, register, label, and ZIP integrity checks before delivering the patch. This rule applies to new patches and changes to existing hooks/adapters.

## Evidence motivating the rule

The installed SwapSlot Java-Core candidate and the user's in-game checks were not observable in the supplied compact logs because the synchronized ItemStatusManager.swapAdapterSlotRecords facade simply called swapSlotRecordsCore and returned. The MoveSlot facade had the same blind spot. Diagnostic helper availability was not equivalent to call-path coverage.

## Diagnostic patch

Artifact: IMJ4_SwapSlot_MoveSlot_DiagnosticCoverage_v1.zip
SHA-256: e29ce30ef17a1d37912bef2bbedfe4b068b23098c7b90b37159fb5338b537265

Scope: one modified file, smali/net/fdgames/mod/ItemStatusManager.smali. Mutation cores are untouched.

The synchronized SwapSlot and MoveSlot facades now emit forced events for:
- BEGIN and null-owner / missing-owner-map cases;
- CORE_CALL and CORE_RETURN, proving the facade reached and returned from its adapter core;
- before and after snapshots for both affected slots, including owner, slot, itemId, InstanceId or NULL;
- END.

The existing ItemManagerValidatedSwapDiagnostic helper temporarily enables ItemStatusDebugLog per event and restores the prior state. This avoids the previous silent-log situation while retaining the logger's existing control state.

## Static checks

- Baseline ZIP SHA-256: 846828400fb4e9bb4f3bc653c154461b3fd0190747306534142479844e701e49
- Candidate ZIP CRC: PASS
- Patch scope: exactly one modified Smali file + README
- Facade signatures preserved
- Diagnostic helper descriptors verified against baseline
- Added facade locals: 4; register references stay within the declared range
- Unique labels and goto-target checks: PASS
- No mutation-core changes
- Apktool assembly/APK build/runtime: NOT performed; user validation pending

## User runtime log checklist

For exercised SwapSlot calls, expect IM_SWAP_ADAPTER|BEGIN, CORE_CALL, CORE_RETURN, before/after record snapshots for A/B, and END. MoveSlot has the equivalent IM_MOVE_ADAPTER sequence. A missing BEGIN means the facade was not reached; BEGIN without CORE_CALL indicates an earlier path/guard issue; CORE_CALL without CORE_RETURN indicates an exception/abnormal exit; snapshots expose record movement and identity preservation.


## Correction notice
The original archive delivered with this audit has a VerifyError and must not be installed. HashMap.get results need explicit ItemRecord casts before typed diagnostic calls. Corrected archive and evidence: docs/audits/DIAGNOSTIC_COVERAGE_VERIFYERROR_FIX_2026-11-29.md.
