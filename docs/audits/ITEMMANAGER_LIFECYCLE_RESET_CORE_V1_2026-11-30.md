# ItemManager Lifecycle Reset Core v1 — 2026-11-30

## Source baseline

- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `24cbbd727ba5fec75673833afbf0e6d0a343ea2b00daa95703c5457e9faf6075`
- 5,018 ZIP entries; 4,795 Smali files; ZIP CRC passed.

The second uploaded archive `EK ENB 3.0_src(20261129-164135).zip` is a distinct alternate snapshot (SHA-256 `56eec2264c15632d7443298ea55dce56f97c23b592b612078a977aebf7205703`, 5,017 entries / 4,794 Smali). It removes `ItemManagerRecordCreateReplaceCore.smali` and differs in five files, including `ItemStatusManager.smali`. This patch is explicitly based on the first archive and preserves its RecordCreateReplace Java-Core integration.

## Accepted predecessor

User confirms `ItemManagerTransferCore_v4_Clean_CurrentBaseline_LoggingOnly.zip` was installed, Apktool build succeeded, and game launch was confirmed. Its archive SHA-256 is `76a6845060d8193b32903065e27ee8d5765e5eb1c440fccbbb82d8335c2b5946`. Build/startup acceptance closed; no transfer scenarios were repeated or claimed.

## Source-backed lifecycle issue

Current `ItemManagerPersistence.restoreCore(Data)` cleared the container-seed cache before version dispatch, but null and unknown-version branches did not clear canonical ItemRecord owners or reset `nextInstanceId`. Registry tokens and Items bindings also survived. Repeated same-process legacy/unsupported restores could retain stale ItemManager state from the prior loaded save.

New Game had three separately synchronized reset calls (Manager records/counter, Registry tokens/bindings, seed cache), leaving a multi-step lifecycle boundary rather than one M-first operation.

## Candidate

Archive: `ItemManager_LifecycleResetCore_v1_CurrentBaseline.zip`

SHA-256: `7099a406e5ffa02dd55069f0cc89a0f182a62b13281253e7d5235d3c6b04a1c3`

Changed-only payload:
- `smali/net/fdgames/mod/ItemStatusManager.smali`
- `smali/net/fdgames/GameWorld/GameData.smali`
- `smali/net/fdgames/mod/ItemManagerPersistence.smali`
- `smali_classes2/net/fdgames/mod/ItemManagerLifecycleResetCore.smali`
- `README.md`

### Behavior

- Adds synchronized M-first `ItemStatusManager.resetLifecycleState()` facade.
- New Game replaces the three separate resets with one lifecycle-reset facade call.
- Every restore starts with lifecycle reset before null/unknown/version-1 branching.
- Core clears canonical ItemRecord maps, resets IID counter to 1, clears Registry token map and Items bindings, clears seed cache, and advances monotonic generation.
- Adds synchronized M-first `lifecycleGeneration()J` accessor for future stale-lifecycle validation.
- Core methods are package-private and source scan found only the Manager facade as a caller; no public bypass.
- Version-1 persistence restore continues to reconstruct saved records and computes the safe next IID from saved counter/records after the clean baseline.
- Current `ItemManagerRecordCreateReplaceCore` integration in `ItemStatusManager.smali` is preserved byte-for-byte except for the two new facade methods.

## Static validation

Python checks:
- ZIP CRC and exact 5-entry payload: PASS.
- Changed-file overlay against stated baseline: PASS.
- Local register bounds: PASS.
- Branch/label resolution: PASS.
- Reset operation order: PASS.
- New Game uses one reset facade: PASS.
- RestoreCore uses reset before version dispatch: PASS.
- Core direct caller scan: only synchronized Manager facade.
- Lifecycle model: 8 scenarios / 22 assertions PASS, covering New Game, repeated reset, v1 restore, counter recovery, null restore, unsupported version, stale binding/cache clearing and consecutive generations.

## Not performed

No Smali assembler, Apktool build, APK install or runtime test for this lifecycle candidate. It is pending user build/runtime acceptance.

## Focused runtime acceptance after build

1. Load a version-1 save with known Forge/ItemManager status and verify status/InstanceIds survive.
2. Load a legacy/null ItemManager payload after another save in the same process; verify stale records/bindings do not carry over and new IDs restart safely.
3. Load an unsupported version; verify clean state without crash.
4. Start New Game; verify reset behavior and no regression in Hero/Companion/container identity.
5. Load two saves consecutively in one process; verify records remain save-specific.


## Lifecycle Reset Core v1 — dedicated diagnostic logging candidate (2026-11-30)

The no-log candidate is superseded. Use only `ItemManager_LifecycleResetCore_v1_CurrentBaseline_WithLogging.zip`.

- ZIP SHA-256: `f9524e995893bec930a164b753ac7e833a1e6ed3c2007d2496ed410dd37987b2`; 7 entries; ZIP CRC PASS.
- Current base: `EK ENB 3.0_src.zip`, SHA-256 `24cbbd727ba5fec75673833afbf0e6d0a343ea2b00daa95703c5457e9faf6075`.
- Changed-only payload: ItemStatusManager, GameData, ItemManagerPersistence, ContainerSeedRegistry, new LifecycleResetCore and LifecycleDebugLog in classes2, README.
- Dedicated numbered file: `Download/Log_ek/ItemManagerLifecycle_log_N.txt`.
- Logs reset reason, pre-reset owner-map count/IID counter/Registry token count/bindings/seed cache size, reset result and generation; restore version, v1 restored owner-map count and next IID, null/legacy and unknown version, completion.
- Logger buffers while M-first reset/restore is in progress and flushes only after `ItemStatusManager.class` is released. It is independent of ItemStatusDebugLog enable switches.
- Static checks: ZIP CRC, changed Smali local-register bounds, branch/exception labels, descriptors/call-path assertions PASS. No Smali assembler, APK build, install or runtime test performed. The previous lifecycle model (8 scenarios/22 assertions) remains model-only.

Runtime acceptance remains New Game, v1 restore, legacy/null restore after another save, unsupported version, consecutive loads, and checking the lifecycle log file.
