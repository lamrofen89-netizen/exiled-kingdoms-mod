# ItemManager Bundle A — Persistence canonical Manager gate prototype v3 (2026-11-28)

## Exact baseline
- `EK ENB 3.0_src(5).zip`
- SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Scratch artifact
`ItemManager_BundleA_COMBINED_scratch_v3_20261128.zip`
- 11 changed-only Smali entries.
- SHA-256 `0f3ac7d4e6c89d305041f2d193d6c44e4d5513132cf5ed2eaf7363c2377bb858`.

## Persistence routing transformation
- Public `capture()` and `restore(Data)` remain compatibility APIs and are no longer synchronized.
- Their implementations moved to non-synchronized `captureCore()` and `restoreCore(Data)`.
- Added synchronized Manager facades:
  - `captureItemManagerPersistence()`
  - `restoreItemManagerPersistence(Data)`
- The facades acquire the canonical Manager class monitor and call Persistence Core.
- This removes Persistence monitor P as an independent lock domain and ensures canonical owner-map access is under M in these API paths.

## Still unresolved / tradeoff
- Capture's physical resolver sampling still occurs while M is held.
- Diagnostic output remains inside capture/restore core while M is held.
- Restore still calls pre/post LifecycleDiagnostic dumps during the Manager critical section.
- Detached structural snapshot + physical sampling/output phases are not yet implemented.
- Persistence behavior/partial-failure semantics were preserved in the transformation; no rollback was added.

## Static validation
- ZIP CRC: PASS.
- Changed-only archive: 11 entries.
- 173 methods in changed files checked against combined baseline+overlay: no duplicate method headers, duplicate labels, missing branch labels, or explicit register range errors.
- Internal invoke resolution against archive baseline+overlay: 0 warnings.
- Targeted checker: 0 errors; 2 expected missing-file warnings because the patch is changed-only.
- No Apktool assembly, APK build, install, or runtime test performed.

## Status
Combined scratch v3 is a structural integration checkpoint. It removes the separate Persistence lock, but the Manager critical section is still too broad. Next work is to implement detached canonical snapshot and split physical validation/log output, then audit Lifecycle diagnostics.
