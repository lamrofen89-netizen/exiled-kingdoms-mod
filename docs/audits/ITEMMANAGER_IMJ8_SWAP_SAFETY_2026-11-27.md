# IMJ8 Swap Safety Review — 2026-11-27

## Scope

Re-opened the attached `ItemManager_JavaMigration_ColdStart_2026-11-27.zip` and `ItemManager_TransactionCore_IMJ8_Prototype.zip`. Re-read the current repository cold-start, project status, and Java migration audit. The exact production Smali archive is not attached in this dialogue, so no new Smali API, lock graph, callsite, or physical adapter verification was performed.

## Baseline prototype

The attached IMJ8 prototype was freshly compiled and executed:

- `javac -Xlint:all`: PASS
- `ItemManagerTransactionCoreTest`: **55 checks PASS**
- Prototype ZIP integrity: PASS

## Finding: swap mismatch policy can detach identity records

The original IMJ8 `swapValidated` removes both slot bindings before evaluating whether either record matches the expected item IDs. Its existing no-match test asserted that both records were detached. This behavior is consistent with the prototype's test, but it is destructive if caller expectations or physical evidence are wrong.

## V2 research change

Created `ItemManager_TransactionCore_IMJ8_Prototype_v2_SwapSafety.zip` (research prototype only). New strict swap policy:

- Both records match: swap the original Record references and return `BOTH_RECORDS_MOVED`.
- Neither matches: return `NO_RECORDS_MATCHED`; preserve both bindings.
- Exactly one matches: return `PARTIAL_MATCH_NOT_COMMITTED`; preserve both bindings for caller-side reconciliation.

The swap no longer performs implicit stale-record cleanup. Cleanup/reconciliation is a separate policy and must be supported by operation-specific physical evidence.

## V2 validation

- `javac -Xlint:all`: PASS
- `ItemManagerTransactionCoreTest`: **307 checks PASS**
- Includes 250 deterministic randomized swap scenarios (seed `20261127`) covering full-match, source-only match, destination-only match and no-match. Partial/no-match asserts both original Record references remain bound.
- ZIP integrity: PASS
- ZIP includes only Java source, test source, and README.
- ZIP SHA-256: `98d9702af6bfe5547da5771252a589e9be7498050d5e881124a81e6e6ad63c9e`

## Boundaries

This is not Smali integration. No DEX conversion, APK build, install, or runtime test. The exact production Smali source archive remains required before the lock strategy, exact API compatibility, physical evidence adapter, and callsite integration can be audited further.

## Next

1. Obtain the exact control Smali archive identified in the prior handoff.
2. Re-verify exact API and lock graph.
3. Review strict swap semantics against Hero Equip caller contract; preserve production behavior only where explicitly required and documented.
4. Verify Java-to-DEX toolchain before any integration patch.
