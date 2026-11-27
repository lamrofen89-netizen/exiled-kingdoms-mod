# ItemOwnerRegistry two-phase cleanup model — 2026-11-27

## Exact production source

Archive: `EK ENB 3.0_src(5).zip`

- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP CRC: passed
- 5,004 entries / 4,781 Smali files
- Roots: `smali/`, `smali_classes2/`

The archive SHA is verified against the attached file. A previously appended hash in the audit/handoff was incorrect and has been corrected in affected GitHub documents.

## Model created and tested

Research-only standalone Java model:

- `RegistryCleanupModel.java`
- `RegistryCleanupModelTest.java`

ZIP: `ItemOwnerRegistry_TwoPhaseCleanup_Model_2026-11-27.zip`

SHA-256: `d4554fe856970ecd85752fe2b40de56eb227b2825c59a06a50060af99b2c5b42`

Compilation: `javac -Xlint:all` PASS.

Test result: **22 checks PASS**.

Covered:
1. Canonical token reuse for multiple physical objects bound to the same logical owner.
2. Unbinding one of multiple physical objects retains owner records.
3. Last unbind detaches the canonical owner and clears its records.
4. A new binding after detachment receives a new token.
5. Delayed cleanup of the old token after rebind cannot erase new-token records.
6. `clearOwnerType` clears only matching type bindings/records.
7. Stale unbind after object rebind cannot remove the current binding.\n8. Two simultaneous unbinds complete and clear the shared token safely.\n9. Concurrent bind/resolve/unbind/clear stress completes within timeout and raises no exceptions.

## Interpretation

The two-phase model supports the proposed semantics: mutate Registry state while holding only the Registry lock, detach exact canonical token(s), release that lock, then clear ItemStatusManager state for those detached tokens.

The model's bind path now follows the proposed M→R order: it acquires the model Manager lock before the Registry lock. Cleanup still detaches under Registry and releases it before status cleanup.\n\nThis is **not** a production implementation and does not prove the real game's thread schedule. The stress test exercises the model's lock discipline; it does not reproduce the exact ItemOwnerRegistry/ItemStatusManager monitor inversion or prove runtime deadlock absence.

## Exact production behavior still to preserve

- `clearOwner(type,id)`: remove canonical token key, then clear that token's ItemStatusManager records.
- `unbindItems(object,type,id)`: only unbind if the object's current token matches both requested type and ID; retain shared token records if another object still points to it; remove canonical key only if it still maps to the exact token.
- `clearOwnerType(type)`: remove canonical tokens and physical bindings for the type; clear records for detached canonical tokens.
- Canonical token comparisons are identity-based in the inspected source (OwnerToken does not override equals/hashCode).

## Important concurrency/race cases for production design

The model's delayed-cleanup test validates the key safety property: after old token T is detached and a new T2 is created under the same logical key, cleanup of T must not clear T2's state.

Still required before Smali implementation:
- Concurrent rebind while unbind cleanup is delayed.
- Two physical bindings to one canonical owner and simultaneous unbinds.
- Stale unbind request after an object has been rebound to another token.
- `clearOwnerType` racing with `bindItems`.
- Cleanup racing with validated transfer.
- `resetForNewGame` interactions with ItemStatusManager reset.
- Exact weak-binding behavior and object lifecycle.
- Review the delimiter-based owner key (`type:id`) and whether type/id domains can contain delimiter collisions.

No production Smali files were changed. No DEX conversion, APK build, install, or runtime test performed.
