# Grimoire interaction unification

Goal: make Hero and Companion Grimoire item management behave consistently while preserving their separate inventory/equipment owners and game rules.

## Status

- Prior partial research exists in [Hybrid/UI research](../research/HYBRID_RESEARCH.md) and the historical [ItemManager core audit](../itemmanager-audit/archive/source-baseline-2026-11-14-15/ItemManager_Audit_v1_5_3_CORE.md).
- Earlier Hero Grimoire interaction research exists in the prior conversation “Аудит холодного старта”. The current repository notes do not fully reproduce that audit. Do not treat the absence of a standalone audit file in this folder as evidence that the work was never done; recover the prior findings and reconcile them before repeating analysis.
- Current source baseline: `smali.zip` (2026-11-21 upload), SHA-256 `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`.
- Companion already had `BagDrag` for backpack↔backpack and backpack↔quickbar. It did not support equipment drag targets.
- Companion equipment drag/drop v2 is prepared after fixing a six-word invoke register-list error: [implementation update](updates/2026-11-18_companion_equipment_drag_v1.md).
- v2 fixes the user's Apktool M build error by staging six consecutive argument registers and using `invoke-direct/range`. ZIP CRC and invoke/register scans pass. **Not independently assembled or runtime-tested.**
- The earlier `Grimoire_Unified_Bag_Movement_patch_v1.zip` was superseded/abandoned after review; do not install or combine it.

## Design boundary

One shared interaction model should handle selection, dragging, hit testing, accepted targets, drag ghost, and movement intent. Hero and Companion adapters must retain their own authoritative inventory, equipment, quickbar and ItemManager owner bindings.

Do not make the UI controller directly own InstanceIds or persistence records.

## Planned stages

1. Companion equipment drag/drop, reusing its existing `BagDrag` listener and companion-specific equip/unequip adapters.
2. Add Hero-equivalent accepted-target highlighting and drag feedback.
3. Support equipment→occupied backpack swaps with ItemManager-safe transaction semantics.
4. Extract a shared drag-state/hit-test controller and migrate both Hero and Companion listeners to it.
5. Runtime parity and regression tests.

## Rules

- Work against the exact current Smali archive and record its SHA-256.
- Use Python for Smali analysis and patch generation.
- Prefer helper classes and narrow hooks.
- Verify every method/field descriptor and register use.
- Do not replace companion-specific ring, offhand, two-handed, or class eligibility logic with Hero assumptions.
- Patch ZIPs contain only added/modified files.
- Do not claim build or runtime acceptance until performed.


## Continuity correction — 2026-11-19

- Current target source baseline is the user-supplied 2026-11-19 `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`. The 2026-11-17 baseline above is historical patch-preparation context only.
- **Hero equipment → Quickbar works**, confirmed by the user. Do not classify it as a defect or modify that path.
- Continue from the previous “Аудит холодного старта” conversation rather than repeating Hero interaction research. The remaining reported failures concern Companion weapon/equipment → Quickbar, Companion selection/double-tap behavior, empty equipment-slot highlighting, and the reported absence of “Привязать”; verify against the original audit and current source before implementation.
- Companion selected-item accessor crash fix: user confirmed the crash was resolved. Log 16 supports correct unequip commit and InstanceId preservation; Log 19 supports physical slot/ItemManager record alignment. Neither establishes full UI parity.
- The v2 equipment drag patch is static-validated only and has not been independently built or runtime-tested against the 2026-11-19 source. The unified bag movement v1 patch is abandoned.
- The canonical recovery instructions and patch/test evidence chain are in [project COLD_START](../COLD_START.md).


## Continuity update — 2026-11-21

- Latest user runtime report: equipment→backpack drag unequip works, but accepted equipment targets are not highlighted and the drag ghost is not visible.
- Exact source audit and next implementation plan: [Companion drag feedback audit](updates/2026-11-21_companion_drag_feedback_audit.md).
- Current baseline for this work: `smali.zip`, SHA-256 `ad57b3770d7b3c7839e0bfa9f47e1e4dc77fbae949832e5f2effed24c6426145`.
- Confirmed Ghost defect: `BagDrag` retains a pooled `InputEvent` past `Stage.touchDown()`; `Stage` returns that event to its pool before long press. Replace the retained event with stable Stage/coordinate data.
- Confirmed highlighting gap: `makeSlot()` only consults ordinary selection fields; no parent drag-state is connected to equipment target frame selection.
- Candidate visual-only patch prepared locally: `Companion_Grimoire_Drag_Feedback_patch_v1.zip`, SHA-256 `7cc0f2d78152ccd1a665a8f5568704bf16981133e1404e34f5208b358169d05a`; [patch notes](../../patches/Companion_Grimoire_Drag_Feedback_patch_v1.md). Static checks passed; no Apktool build or runtime test. Preserve the working equipment→backpack transfer and ItemManager paths.


## Drag/drop regression correction — 2026-11-21

- Active inspected source: `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`. Earlier 2026-11-19 and `ad57...` references are stale/incorrect for this upload.
- v1 Drag Feedback payload is already integrated byte-for-byte in the active source. User test confirmed Ghost behavior and exposed release/tap/highlight defects.
- v2 static candidate addresses release target hit-test ordering and missing bag tap-to-move. See [v2 patch notes](../../patches/Companion_Grimoire_DragTap_Regression_patch_v2.md).
- v2 does not implement the Hero `halo` drawing path; Companion highlight parity remains open. No Apktool build or runtime confirmation.


## BagTap access violation correction — 2026-11-21

- Runtime evidence: `crash_1795253490762.txt` reports `IllegalAccessError` because BagTap directly accesses private selection fields of its enclosing class.
- v3 candidate adds `GrimoireCompanionGearV5.handleBagTapTarget(I)V` and makes BagTap call the owner method. This keeps private field access within the declaring class.
- [v3 patch notes](../../patches/Companion_Grimoire_DragTap_AccessFix_patch_v3.md). Static checks only; no build/runtime confirmation.
- Separate `cancelEquipmentSlotTap()` null-receiver NPE remains open.


## Occupied-slot tap selection correction — 2026-11-21

- Latest inspected source: `smali(20261121-094209).zip`, SHA-256 `2cb1dd8857aa91bc80ba36c729aea4ec0e8c895f86e263617d7c9d94c0860a53`.
- Log 13 confirms the occupied-slot tap was incorrectly routed into `moveBagSlot()`.
- Patch v1 corrects only the decision in `handleBagTapTarget(I)V`: occupied slot selects that item; empty slot receives the selected item. Existing `moveBagSlot()` transaction is untouched.
- [Patch notes](../../patches/Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.md). Static checks passed; runtime test pending.


## Companion labels and halo — 2026-11-21

- `slotLabel(I)` and label placement were already present in Companion source; v1 aligns the displayed names with Hero `SLOT_NAMES` terminology.
- Hero uses the `halo` region in `GearSlot.draw()`. Companion previously had only `slot`/`slot_lit` frame backgrounds. Candidate v1 adds a Drawable that draws the shared halo behind accepted targets with the Hero clock-driven pulse and strengthens the currently hovered equipment target via Stage hit-testing.
- The hover update does not rebuild the Grimoire during pointer movement.
- Candidate ZIP SHA-256: `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`. Three-file static candidate; no assembly/build/runtime test.
- [Patch notes](../../patches/Companion_Grimoire_Labels_Halo_patch_v1.md) · [Source and log audit](updates/2026-11-21_companion_labels_halo_patch_v1.md).


## Final runtime confirmation and frozen source baseline — 2026-11-21

The user confirmed the final Companion Grimoire fixes work in game.

- Halo works for Hero and Companion.
- Companion equipment-slot labels are legible in white.
- Backpack item cells no longer show equipment captions over their icons.
- Occupied-cell Quickbar swap works for Hero and Companion.
- The final one-file caption-scope patch exactly matches the latest supplied Smali archive.

Current control archive: `smali.zip`, 5,642,114 bytes, 4,941 entries, 4,724 Smali files, CRC passed, SHA-256 `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`.

The final patch and exact payload comparison are documented in [the runtime checkpoint](updates/2026-11-21_companion_grimoire_runtime_checkpoint.md) and [patch notes](../../patches/Companion_Grimoire_Bag_Item_Labels_Fix_v1.md). This checkpoint supersedes the earlier candidate-only status of the labels/halo patch for the tested behavior. No APK build is claimed.
