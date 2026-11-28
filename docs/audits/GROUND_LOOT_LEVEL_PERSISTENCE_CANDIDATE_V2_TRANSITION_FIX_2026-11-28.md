# Ground Loot Level Persistence Candidate v2 — transition restore fix (2026-11-28)

## Scope
Focused review of candidate v1 against the exact source archive and the actual Serializer method boundaries. Regression: upgraded Ground Loot item loses status after location transition and return.

## Baseline
- `EK ENB 3.0_src.zip`
- SHA-256: `6c867ae6d95747346aa01798785e96d91b4603cfb6eed4decef8a340395ad237`

## Review finding
Candidate v1 contained the restore hook in the global LoadGame path (`Serializer.a(II)`) and `ItemManagerSaveBridge.afterLoad()`, but **did not contain a restore hook inside the per-location load method `Serializer.f(String)**. Thus the main leave-location/return-location path could save the level-local data but would not restore it on return. Candidate v1 was incomplete for the reported regression.

## v2 correction
Added one call in `Serializer.f(String)`, immediately after `GameLevelData.b()`, using the existing local `v0` GameLevelData:

```smali
invoke-virtual {v0}, Lnet/fdgames/GameLevel/GameLevelData;->b()V
invoke-static {v0}, Lnet/fdgames/mod/GroundLootPersistence;->restoreFromLevel(Lnet/fdgames/GameLevel/GameLevelData;)V
```

No new registers required. Other patch files are carried forward unchanged from candidate v1.

## Artifact
`GroundLoot_LevelPersistence_PATCH_candidate_v2_transition_restore_FIX.zip`
- SHA-256: `c95494e6ecfb186e8c1104b7d7d45c0a8c5aa730dea36ee9a0f935ed0ed7f091`
- 6 ZIP entries: 5 Smali files + README.
- ZIP CRC PASS; duplicate entry names: 0.
- Hook verified in exact `Serializer.f(String)` method, after level initialization.
- No APK assembly/build/install/runtime testing performed.

## Status
Candidate v2 is the correct candidate for the location-transition test. It remains unassembled and untested in-game. Candidate v1 should not be used for the reported transition regression test.


## Runtime acceptance checkpoint — location transition (2026-11-28)

**User-confirmed in-game PASS:** after dropping an upgraded item on Ground Loot, travelling to another location, and returning, the item's upgrade/status is preserved. The reported regression is resolved for this scenario. This validates the missing per-location restore path corrected in candidate v2. Candidate v2 is now runtime-confirmed for the primary leave/return test; do not mark broader Save/Load, multiple-container, pickup/no-resurrection, or Hero/Companion preservation scenarios as tested unless separately confirmed.
