# Grimoire interaction unification

Goal: make Hero and Companion Grimoire item management behave consistently while preserving their separate inventory/equipment owners and game rules.

## Status

- Prior partial research exists in [Hybrid/UI research](../research/HYBRID_RESEARCH.md) and the historical [ItemManager core audit](../itemmanager-audit/archive/source-baseline-2026-11-14-15/ItemManager_Audit_v1_5_3_CORE.md).
- No previous complete Hero/Companion interaction-unification audit was found.
- Current source baseline: `smali(20261117-201522).zip`, SHA-256 `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`.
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
