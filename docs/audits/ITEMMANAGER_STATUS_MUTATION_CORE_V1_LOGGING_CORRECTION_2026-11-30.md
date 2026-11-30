# ItemManager Status Mutation Core v1 — Logging Correction

Date: 2026-11-30
Baseline: `EK ENB 3.0_src.zip`, SHA-256 `8d36a627e748bfacf5f4838db7b230f142f0a6d2aec25ae3a2ae01a64d792dcc`.

## Candidate status
The prior `ItemManagerStatusMutationCore_v1_CurrentBaseline.zip` was superseded before user testing because it lacked mutation-specific logging. Do **not** install/test the logging-free candidate.

Current candidate: `ItemManagerStatusMutationCore_v1_WithLogging.zip`
SHA-256: `9445c0884f6251e16775b2a55d5333541bd48b1857334b2c404049e63c5d8d60`

## Scope
Same narrow migration: the HashMap mutations for `ItemStatusManager.setStatus` and `removeStatus` moved to helper `smali_classes2/net/fdgames/mod/ItemManagerStatusMutationCore.smali`. Facade synchronization, signatures, diagnostic boundary, getRecord policy and ItemStatus construction remain preserved.

## Required logging
New logger `ItemManagerStatusMutationDebugLog` writes to `Download/Log_ek/ItemManagerStatusMutation_log_N.txt`, new numbered file per process/session. Events:
- SET_RESULT: key, value, expiresAt, replaced flag, map size before/after.
- SET_SKIPPED: null map or null key.
- REMOVE_RESULT: key, existed flag, map size before/after.
- REMOVE_SKIPPED: null map or null key.
- Log write errors to Android Logcat tag `EK_ItemManagerStatusMutation`.

## Static validation
- Changed-only patch payload: modified facade, new Core, new dedicated logger, README.
- ZIP CRC PASS.
- New Smali labels/references checked; no missing branches.
- New helper register bounds checked.
- Standalone Java-equivalent tests from earlier v1: 13 assertions PASS.
- No APK build, installation, or runtime test performed by assistant.

## User test gate
1. APK build + launch to main menu.
2. Perform a Forge status/upgrade call to setStatus.
3. If possible overwrite the same status.
4. Verify other statuses remain intact.
5. Save/load and confirm persistence.
6. Send `ItemManagerStatusMutation_log_N.txt` and result.

No test should be repeated just to collect missing logs; the logging is included before the first user test.


## Build-error correction (Apktool M register limit)
The logging candidate initially failed Apktool M with `Invalid register count: 6. Must be between 0 and 5` at the non-range invoke to `ItemManagerStatusMutationCore.set`. Corrected archive: `ItemManagerStatusMutationCore_v1_WithLogging_registerfix.zip`, SHA-256 `487de7acab94c9a2ef23b4d0d19b1c330435a027582b3d06a1f07a90eca5c886`. `setStatus` now uses `.locals 6`, stages the six argument words into contiguous `v0..v5`, and calls `invoke-static/range {v0 .. v5}`. ZIP CRC PASS. No APK build performed by assistant; user should retry build with this corrected archive. This correction is the only functional integration change.


## Runtime VerifyError correction

User reported Forge-upgrade crash: `VerifyError` rejected `ItemManagerStatusMutationCore.constructor()`. Static inspection of the delivered ZIP found both helper classes had a wrongly named method `.method private constructor()V` which called `Object.<init>`; because this is not the JVM `<init>` constructor, verifier rejected use of the uninitialized receiver. Corrected both `ItemManagerStatusMutationCore` and `ItemManagerStatusMutationDebugLog` constructor names to `.method private <init>()V`. The corrected changed-only ZIP retains the earlier register-range fix and dedicated logging.

Corrected artifact: `ItemManagerStatusMutationCore_v1_WithLogging_registerfix_VerifierFix.zip`, SHA-256 `6ce768b521b0444d947743d7112dbb786f6e8ee50b986d18eb87309a885dd125`. ZIP CRC PASS, 4 files, no remaining bad constructor pattern. APK build/runtime not performed here. The registerfix-only ZIP is superseded. User should build/test only this VerifierFix artifact.
