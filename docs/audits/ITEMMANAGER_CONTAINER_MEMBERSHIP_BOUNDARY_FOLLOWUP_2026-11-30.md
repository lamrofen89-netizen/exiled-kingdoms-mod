# ItemManager Container Membership Boundary Follow-up — 2026-11-30

## Baseline and evidence
- Current handoff baseline: `EK ENB 3.0_src.zip`, SHA-256 `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`.
- This follow-up uses the already committed exact-source caller matrix and bridge review. The baseline archive itself was not re-uploaded in this turn; no fresh source extraction or production Smali edit is claimed.
- Relevant evidence: `ITEMMANAGER_OWNER_MEMBERSHIP_CALLER_MATRIX_2026-11-27.md`, `ITEMMANAGER_LIFECYCLE_PATCH_HOOK_CHECKLIST_2026-11-27.md`, `verified-smali/ContainerOwnerBindingBridge.smali`.

## Confirmed boundary gaps in the reviewed source
### MapContainer
- `MapContainer.h()` invokes binding on each Items getter access.
- Owner key is `CurrentLevel:x:y`.
- Current bridge validates non-null Items, current GameData/current level and nonempty level string, then derives coordinates.
- It does **not** prove exact MapContainer object membership in the current level's map-container collection.
- Existing canonical OwnerToken mismatch refusal is fail-closed and must remain.

### WorldContainer
- `WorldContainer.h()` invokes binding on each Items getter access.
- Owner key is the container ID.
- Bridge validates object/Items/nonempty ID and refuses canonical owner mismatch.
- It does **not** prove exact object membership in current GameData's world-container collection.
- `GameData.d(String)` is lookup-or-create and must not be used as a read-only membership validator.

## Design requirements (not a patch)
- Map validation: current GameData and current level; exact object identity in current map-container collection; owner key matches that level and coordinates. Preserve mismatch refusal and one-time identity seed behavior.
- World validation: read-only current collection traversal; exact object identity plus matching ID. Do not call lookup-or-create to validate.
- Validation must fail closed without mutating Registry, creating OwnerTokens, or seeding records for stale objects.
- Getter-triggered validation must be cheap; avoid full collection scans if a stable read-only index/helper already exists, but do not invent one without inspecting source.
- Cleanup/unbind remains separate from live membership validation because cleanup may run after an object is removed from the collection.

## Existing model evidence
The owner-membership model documented in the caller matrix reports 32 deterministic checks PASS. These are model checks, not production implementation or runtime evidence. They cover current/stale object identity, level/collection membership, stable-owner mismatch, and valid creation/transfer exceptions.

## Risk classification
- **Static-confirmed validation gap:** current bridge has no exact live-collection membership check.
- **Gameplay defect:** not confirmed. No runtime evidence demonstrates stale Map/World object reuse or item identity corruption.
- **Patch:** none.
- **Build/install/runtime:** none.

## Next audit
Inspect exact current source methods for:
1. Map-container collection accessor and membership semantics.
2. World-container collection storage/accessor and insertion/removal/reconstruction lifecycle.
3. Whether container object instances are reused across level/world transitions or replaced.
4. Whether getter calls occur during construction before collection insertion; if so, document an explicit constructor-scoped exception analogous to Ground Loot's fresh merge destination.
Then decide whether a read-only membership helper can be added without touching vanilla collection behavior.
