# ItemManager Java-to-DEX integration readiness — 2026-11-27

## Exact source baseline

- Archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP CRC PASS; 5,004 entries; 4,781 Smali files; roots `smali/` and `smali_classes2/`.

## Existing Java-backed classes2 precedent

Current source contains these classes under `smali_classes2`:

- `net/fdgames/mod/forge/ForgeUpgradeState`
- `ForgeUpgradeState$ItemStatusAccess`
- `net/fdgames/mod/forge/ForgeItemStatusAdapter`
- `net/fdgames/mod/ItemManagerMoveSlotAdapter`
- `ItemManagerClearSlotAdapter`
- `ItemManagerSwapSlotAdapter`

Cross-dex references are source-confirmed:

- Root Smali `ForgeUpgradeData` calls `ForgeUpgradeState.readLevel/writeLevel` and references `ForgeItemStatusAdapter.INSTANCE`.
- Root `ItemStatusManager` calls the classes2 Move/Clear/Swap adapters.
- This proves the current source already uses classes2 helper classes called from root Smali. It is an integration precedent, not proof of the exact Java-to-DEX toolchain used for those classes.

## IMJ8 v2 prototype

Available verified ZIP: `ItemManager_TransactionCore_IMJ8_Prototype_v2_SwapSafety_verified.zip`.

- SHA-256: `b9088ba31dec1b8bbffc1706ac96e48d174177ad35c469a054748ff5655079fa`
- ZIP CRC PASS; 4 entries.
- JDK 21 compile/lint PASS when the compile-only ItemStatusManager stub is supplied.
- Test suite: **307 checks PASS**, including 250 deterministic randomized swap cases (seed `20261127`).
- Stateless over the canonical `ItemStatusManager.owners` map and original ItemRecord references; no second Owner map, ItemRecord, status map or InstanceId counter.
- Strict partial swap semantics: one-sided expected-record match does not commit. Production caller semantics still need explicit agreement.
- Test stub is compile-only and must not be included in APK/DEX.

## Toolchain availability in this session

Available:
- `java`, `javac`
- OpenJDK 21.0.12

Not available in the current container:
- `d8`, `dx`, `smali`, `baksmali`, `apktool`

Therefore no Java-to-DEX conversion or Smali disassembly can be performed here. Existing Forge Java-backed runtime precedent is user-confirmed, but the exact conversion commands/tool versions are not documented in the inspected source and are not inferred.

## Migration readiness

The transaction Core design is compatible with the existing canonical-state architecture at the model level. Integration is **not ready for production injection yet** because lifecycle reset, owner cleanup, seed synchronization and stale-object validation remain unresolved candidate contracts.

### Recommended sequence

1. Finalize the M-first lifecycle lock contract, including Registry cleanup, ContainerIdentitySeed, Persistence and Migration; do not leave independent monitors protecting canonical state.
2. Establish clean state before every Load branch and New Game. Valid saves rebuild; legacy/null/unknown versions remain at clean baseline.
3. Add owner-specific current-object validation at bridge boundaries. Existing APIs support Hero/current GameData, Companion roster lookup, MapContainer list and GroundLoot list; WorldContainer needs a read-only membership helper. Lost Inventory must permit explicitly captured recovery objects.
4. Resolve the two-phase cleanup and seed-once interleavings with deterministic tests.
5. Confirm IMJ8 strict swap semantics against production validated-swap behavior.
6. Verify Java language/API compatibility for the game's Android target and D8 toolchain.
7. Convert only new Java helper classes to DEX, disassemble and inspect exact descriptors/registers; integrate only necessary classes under classes2.
8. Keep Smali hooks narrow. Existing ItemStatusManager facade methods are the preferred boundary; preserve canonical OwnerToken and ItemRecord identities.
9. Validate ZIP/class descriptors/registers, then build with the user's Apktool M environment and runtime-test each transaction/lifecycle scenario.

## Status

Research/readiness audit only. No Java production class, Smali hook, DEX, APK build, install or runtime test performed by the assistant.
