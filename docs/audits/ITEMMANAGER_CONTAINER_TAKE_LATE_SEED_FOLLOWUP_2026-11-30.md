# ItemManager Container TAKE and Late-Seed Follow-up — 2026-11-30

## Evidence basis
This is a continuation using committed source-derived audits, not a fresh Smali extraction. Latest baseline named by current handoff: `EK ENB 3.0_src.zip`, SHA-256 `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`. The exact F-025/F-022 findings below originate in the 2026-11-17 source review and must be rechecked against that baseline before code changes.

## F-025: current one-time seed mitigation
- Old repeated-seed mechanism is statically guarded by `ContainerSeedRegistry` for Map/World Container Items objects.
- The old 14-Nov runtime trace predates this mitigation; current-build runtime confirmation remains missing.
- Acceptance gap: MapContainer TAKE and WorldContainer TAKE should verify identity/status transfer and source record removal. Do not reuse the old trace as proof.

## Conditional late insertion coverage gap
- `MapContainer.u()` can insert a dynamic-quest variation item.
- Map parser calls it after loading; quest completion callback can call it again on loaded containers.
- One-time seed cache means a later insert into an already-seeded Items object is not covered by a subsequent ordinary seed pass.
- `ContainerToHeroTransferBridge.begin()` only transfers identity when source record exists; missing record allows vanilla TAKE.
- Eligibility of all possible quest variation items is not established by the referenced `items.txt`; this is a conditional coverage gap, not a confirmed runtime defect.
- Candidate future hook: narrow seed-on-insert after verified `MapContainer.u()` physical add path, only if the inserted item is eligible and exact slot can be validated. Do not patch before current source/signature and insertion semantics are inspected.

## F-022: duplicate `alchemy_chest` WorldContainer construction
Prior source audit reports `GameData.d(String)` special-case `alchemy_chest` creates/appends a first object, then creates/appends a second populated object with the same ID and returns the second. Later lookup can return the first empty object. Both resolve to `WORLD_CONTAINER:alchemy_chest`, while their Items objects differ, creating canonical slot-record collision risk.
- Static construction mechanism: previously confirmed.
- Reachability of the special ID in current data/gameplay: not confirmed.
- Runtime cross-talk: not confirmed.
- Do not patch until reachability is established and exact current source is rechecked.

## Priority
1. Current-build MapContainer TAKE identity/status + emptied-source-record check.
2. Current-build WorldContainer TAKE same check, independently.
3. Recheck late dynamic quest insertion eligibility/call path against latest source and data.
4. Establish `alchemy_chest` reachability; if reachable, inspect narrowly for duplicate construction correction.
5. Container collection membership bridge patch remains a separate static validation-gap candidate; do not combine unrelated fixes.

No production Smali changes, build, install or runtime test in this audit.
