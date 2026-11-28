# ItemManager Bundle A integrated patch candidate v12 — static gate

**Date:** 2026-11-28  
**Baseline:** `EK ENB 3.0_src(5).zip`  
**Baseline SHA-256:** `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Candidate

Integrated the 17 changed Smali files from combined scratch v11 with the LifecycleDiagnostic v12 overlay replacement. This produces a single changed-only patch candidate for the exact baseline above.

**Archive:** `ItemManager_BundleA_COMBINED_PATCH_CANDIDATE_v12_20261128.zip`  
**Archive SHA-256:** `565b413485bfe70c2b042111243a309ee29a05074b86c13ab964e1968a069adf`  
**Contents:** README + 17 Smali files. No project-wide archive.

## Validation

- Baseline ZIP CRC: PASS.
- Patch ZIP CRC: PASS.
- v12 overlay applied to baseline for checker review.
- Bundle A checker v2: 101 targeted methods, 0 errors; 1 warning for the optional/missing `ItemManagerVerifyDiagnostic.smali` target (not part of the patch).
- Expanded changed-file structural checker: 199 methods; duplicate class/method 0; register-bound errors 0; branch-label errors 0; duplicate-label errors 0; unresolved internal mod invokes 0.
- Direct changed-class method inventory: 17 Smali files as expected.
- Lifecycle v12 output is detached from Manager lock; physical slot sampling remains inside the lock as documented interim behavior.

## Important limitation

This is a **static patch candidate**, not an assembled APK. The environment has Java but no Apktool executable and no decoded project/APK build inputs available for an assembly/build. Smali assembly, APK build, installation and runtime tests have not been performed. The user must apply the candidate to the exact baseline and build using their Apktool M setup.

## Next gate

No further broad audit is planned before the user's assembly/build. If a build error appears, fix the concrete reported issue and re-run structural validation. Do not reopen unrelated audit areas without evidence.
