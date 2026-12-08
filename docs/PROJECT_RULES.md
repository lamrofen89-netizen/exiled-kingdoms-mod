# Project rules

## Smali workflow

1. Before editing, inspect the current user-provided Smali archive and calculate its SHA-256.
2. Use Python for Smali inspection, transformation, archive checks, and static validation.
3. Prefer new helper classes and narrow hooks. Keep original game classes minimally changed.
4. Never invent class, field, method, or constructor signatures. Verify them in the exact current Smali base.
5. Preserve existing game logic and already-confirmed behavior.
6. Use the project's GitHub `deobf` and `decompiled` repositories as references only. Verify compatibility manually against the current Smali archive.
7. Recalculate register usage whenever `.locals` or parameters change. Check labels, invoke signatures, register ranges, and branch targets.
8. Static validation is not an APK build or runtime test. Report these states separately.

## Patch packaging

- ZIP archives contain only added or modified files required by that patch.
- Do not package the whole project or full Smali tree unless explicitly required.
- Every patch note states the exact base archive, SHA-256, dependencies, included files, behavior, limitations, and test status.
- State whether a patch is additive or replaces an earlier patch.
- Do not claim an APK was built or tested unless it actually was.

## ItemManager invariants

- ItemManager tracks non-stackable items only.
- InstanceId follows the item through moves; do not generate a replacement ID during a transfer.
- All ground pickup is performed by the hero. Companion backpacks interact through exchange or drop flows.
- `GroundLootPickupBridge` intentionally handles only non-stackable `GROUND_LOOT` → hero backpack pickup. Do not turn it into a universal transfer bridge.
- Companion backpack and equipment ownership must remain distinct from `HERO:PLAYER`.
- A destination-slot transfer helper is valid only for a physically empty destination without a useful existing record. Stackable merges use their own path.
- Use exact-slot removal when identity depends on slot position; item-ID-only removal can remove the wrong matching item.
- Preserve mismatch diagnostics until cleanup behavior is proven safe.
- Do not add broad ItemManager resets or cleanup behavior without evidence.
- Stackable items must not receive InstanceIds; the central creation guard in `ItemStatusManager.getRecord()` enforces this invariant.

## Gameplay / School XP

- Passive School XP is awarded only for confirmed useful effects.
- Keep active-skill XP behavior intact and prevent repeated awards where specified.
- When adding a passive skill XP rule, update `SchoolXPDescriptions.smali` in the same patch.
- Do not create one Smali class per passive skill; extend the existing system.
- Remove temporary diagnostic logging after confirmation, except explicitly retained diagnostics.

## Documentation and testing

- Smali is authoritative when it conflicts with older notes.
- Do not upload raw debug logs by default; they may contain unrelated player/session data.
- Record runtime scenarios individually. “Game launches” is not full feature validation.
- Warn when the working conversation approaches its context limit and prepare a handoff document before switching sessions.

## GitHub repository maintenance

Repository maintenance is delegated to ChatGPT as the operational maintainer. Follow [GITHUB_MAINTENANCE.md](GITHUB_MAINTENANCE.md) for scope, source publication gates, Git workflow, evidence labels, and cold-start requirements. The project owner explicitly authorized publication of the complete current Smali source tree to this private repository on 2026-11-09. This authorization overrides the ordinary exclusion of a full Smali tree for this specific publication only; it does not include APKs, proprietary assets, saves, credentials, or raw logs. Keep the repository private.


## Experimental data and test-location rules

1. **Never place temporary test items in ordinary production locations or shops.** The H10 / Alchemist Marelle incident is the cautionary example: temporary elemental stock persisted after the test and misdirected crash diagnosis.
2. The dedicated test map is `C1_test.tmx` (displayed area name: **Lannegar Tract**). Use it for temporary item/equipment/WeaponFX testing.
3. In this test location, test items may be placed in designated chests/containers and in the inventories or shop lists of designated test NPCs. Record the exact map object IDs, NPCs, tags, item IDs, and custom WeaponStats keys used.
4. Every experiment requires a unique identifier, purpose, touched-file list, rollback plan written before implementation, test scenarios, evidence, and cleanup checklist.
5. After an experiment is accepted or cancelled, remove temporary definitions, references, stock entries, and fixtures. Search the full data set for every experiment ID, item ID, custom key, and tag before declaring cleanup complete.
6. Do not modify shared vanilla WeaponStats records to make a test effect appear. Prefer isolated test definitions scoped to the test location.
7. Before diagnosing a crash or regression, inspect recent GitHub commits and history, recent data changes, and the relevant experiment journal before proposing code changes.
8. Keep verified facts separate from hypotheses. State exactly what logs, source, and runtime tests prove; never promote an inference into a confirmed root cause.
9. Update `docs/COLD_START.md`, the relevant subsystem journal, and experiment documentation after every meaningful decision or test.
10. Preserve Java Bridge, ItemManager, InstanceId allocation/ownership, and accepted subsystems unless direct evidence identifies them as the cause. No speculative cleanup or broad reset.

See [Dedicated test location: C1_test.tmx](TEST_LOCATION_C1_TEST.md).
