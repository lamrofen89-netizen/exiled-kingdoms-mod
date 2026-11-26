# Lifecycle hook audit — 2026-11-26

Source archive inspected: current uploaded Smali ZIP
SHA-256: `c71baa0ec557d1a9ce60913a56d8e7bca4aa07b0d220e8fd230d3c34ae477dc2`
ZIP entries: 4,976; Smali files: 4,758; CRC: PASS.

This audit separates verified existing call sites from proposed migration hooks. It does **not** authorize patching all lifecycle events before the Java/DEX packaging path is proven.

## Verified current lifecycle points

| Lifecycle | Current file/method | Existing call-site evidence | Status |
|---|---|---|---|
| New game | `net/fdgames/GameWorld/GameData.smali`, `a(PlayerCreation;I)V` | Calls `ItemStatusManager.resetForNewGame()`, `ItemOwnerRegistry.resetForNewGame()`, and `ContainerIdentitySeed.clearSeeded()` in the new-game initialization path (archive lines 1228–1230). | Exact existing hook point verified. |
| Before save | `net/fdgames/Helpers/Serializer.smali`, `d(II)V` | Calls `ItemManagerSaveBridge.beforeSave(SaveGameData)` after SaveGameData has received GameData/LevelData and version, before serialization setup (archive line 2084). | Exact existing hook point verified. |
| After load | `net/fdgames/Helpers/Serializer.smali`, `a(II)V` | Calls `ItemManagerSaveBridge.afterLoad(SaveGameData)` after normal game/level state load and level initialization, before load-success diagnostics/return (archive line 664). | Exact existing hook point verified. |
| Level binding | `net/fdgames/GameLevel/GameLevelData.smali`, `a(GameLevelData)V` | Calls `GroundLootBridge.bindLevel(GameLevelData)` (archive line 786). | Candidate level-loaded hook; confirm method semantics before adding ModHooks call. |
| Location reset | `net/fdgames/GameLevel/GameLevelData.smali`, `k()V` | Calls `PassiveSchoolXP.onFuryLocationReset()` and `GroundLootBridge.resetAll()` (archive lines 3111–3112). | Verified reset boundary; not necessarily a level-load event. |
| Frame/render | Not yet mapped. | No central render/frame facade identified in this pass. | Research required; do not patch speculatively. |
| Bootstrap/startup | Not yet mapped. | No single mod bootstrap class verified in this pass. | Research required. |

## Architecture implication

Ohio's pattern suggests a static central facade and focused modules, but this target archive currently has distributed direct hooks. The new pure-Java scaffold provides:

- `ModRuntime`: process-wide, idempotent initialization.
- `ModHooks`: thin facade intended for verified game call sites.
- `ModModule`: initialization plus optional new-game/save/load/level/frame callbacks.
- `ModuleRegistry`: deterministic registration order and per-module failure isolation.

No game-side call sites have been added yet. The Java facade is not callable from the game until the Java classes are compiled and packaged into a verified DEX path.

## Next audit steps

1. Identify the game startup/bootstrap method that runs exactly once per process and inspect register/init timing.
2. Map a frame/render call that can safely host a future `onFrame(delta)` callback; avoid adding per-frame work until modules need it.
3. Confirm the semantics of the `GameLevelData.a(GameLevelData)V` candidate before treating it as `onLevelLoaded`.
4. Determine whether the target Apktool project supports additional DEX packaging and class resolution, or whether Java sources must be compiled into an existing DEX namespace.
5. Only then wire the first `ModHooks` call site. Preserve all existing direct hooks and behavior.
