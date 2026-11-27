# ItemManager implementation bundle sequence — 2026-11-27

## Status
Planning only. No production changes, DEX/APK build or runtime tests. The bundles are intentionally atomic; do not install partial lock-domain changes.

## Bundle A — Lock-safe canonical foundation (all-or-nothing)
Files/classes requiring coordinated change:
- `ItemOwnerRegistry`: bind M→R; clear/unbind/type cleanup detach under R and exact-token clear under M; reset coordinator-owned.
- `ItemOwnerMigration`: canonical map under M, no independent Mi.
- `ContainerIdentitySeed` + `ContainerSeedRegistry`: M-first; seed cache M-owned or M→S; eliminate S→M/R.
- `ItemManagerPersistence`: M for capture/restore; detached snapshots; no independent P over canonical map.
- `ItemManagerTraceDiagnostic`: no T→R; snapshot before log.
- Canonical state diagnostics (`ItemOwnerMigrationDiagnostic`, `ItemManagerLifecycleDiagnostic`, any direct-map dump): snapshot under M and log after release.
- Transaction diagnostic callsites in `ItemStatusManager`: no file I/O or nested diagnostic locks participating in correctness while M is held.
- Review `ForgeTooltipDiagnostic` and any remaining diagnostic lock that reads Manager/Registry state; diagnostics must consume snapshots.

Why atomic: if Registry/Migration/Seed/Persistence/Trace are only partially migrated, old lock edges and shared-map races remain. Do not ship an intermediate subset.

Acceptance:
- M/R and M/R/S stress no deadlock.
- Bind+RAW migration concurrent with transaction.
- Two-phase unbind/clearType and exact old-token cleanup race.
- Capture/restore serialized with transaction; detached snapshot verified.
- Seed/reset/cache-clear race, matching ID idempotence.
- Diagnostics cannot reintroduce T→M/R.
- Source audit confirms no canonical map access outside M.

## Bundle B — Clean lifecycle boundary
Files:
- new `ItemManagerLifecycleCoordinator` helper (candidate class name);
- `GameData.a(PlayerCreation,int)` New Game hook;
- `ItemManagerPersistence.restore(Data)` clean baseline/version branch;
- `ItemManagerSaveBridge.afterLoad` restore then current owner binding;
- `ItemManagerSaveBridge.beforeSave` detached snapshot flow;
- `GameLevelData.C()` and `k()` Ground Loot reset semantics.

Acceptance:
- New Game clears M/R/seed and advances generation atomically.
- Valid current Load reconstructs exact saved owner/slot IDs/statuses/counter.
- Legacy/null/unknown Load in same process leaves clean baseline.
- Main-menu transition followed by Load does not reuse previous static records.
- Level reset/ID reuse creates fresh GroundLoot token; New Game's later `k()` cleanup remains idempotent.

## Bundle C — Owner membership validators
Files/classes:
- new owner-specific validated binding helper (candidate `ItemManagerOwnerBindingBridge`);
- targeted read-only current-instance/member helpers in GameData/GameLevelData where existing API is insufficient;
- existing bridge and direct bind callsites from the caller matrix.

Owner rules:
- HERO: current GameData + exact current backpack and inventory.
- COMPANION: current Party NPC identity by spawn_id; just-added allowed only after append.
- MAP_CONTAINER: identity in current `GameLevelData.r()`.
- WORLD_CONTAINER: read-only private-list membership helper; never use lookup-or-create.
- GROUND_LOOT: identity in current `GameLevelData.t()`; bindLevel verifies current list; explicit constructor merge destination exception; cleanup exempt from membership.
- LOST: current fields or explicit captured recovery object inside transaction.

Acceptance:
- stale object rejection for all owner families.
- valid current UI/lifecycle/creation/load/transfer callsites accepted.
- merge constructor exception works without broad stale-bind allowance.
- no direct production bindItems call bypasses validation except low-level internal restore/seed paths documented.

## Bundle D — Transaction Core integration
Only after A–C and swap semantics are accepted:
- DEX-injected stateless IMJ8 Core under classes2.
- narrow ItemStatusManager façade hooks.
- physical vanilla mutations remain in callers; Java Core commits original ItemRecord references only after validated mutation.
- route-specific rollback/reconciliation remains in bridge/caller.
- no duplicate owner map/record/status/counter.

Acceptance:
- compile/lint and model tests.
- exact Java→DEX conversion; disassemble; verify class/method descriptors, register limits, classes2 placement and references.
- APK build in user's Apktool M environment.
- runtime scenarios: move/swap/equip/unequip/drop/pickup/companion exchange/TAKE ALL/sale/reward/Lost Inventory/Save/Load/New Game/ground merge.
- Logs show transaction and lifecycle invariants; no claims before actual build/install/test.

## Toolchain gate
JDK21 is available in this session; D8/DX/Smali/Baksmali/Apktool are not. Existing Java-backed classes2 precedent is confirmed, but conversion tool versions/commands remain unknown. Bundle D cannot be honestly validated here. Bundle A–C are Smali-side candidates but still need user build and runtime tests before production adoption.

## Next
The next deliverable should be a concrete file-by-file patch design for Bundle A, including exact method-level transformation strategy and test expectations. No production patch until toolchain/build validation is available.
