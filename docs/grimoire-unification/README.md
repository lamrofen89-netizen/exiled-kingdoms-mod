# Grimoire interaction unification

Goal: make Hero and Companion Grimoire item management behave consistently while preserving their separate inventory/equipment owners and game rules.

## Status

- Prior research exists in [Hybrid/UI research](../research/HYBRID_RESEARCH.md) and the historical [ItemManager core audit](../itemmanager-audit/archive/source-baseline-2026-11-14-15/ItemManager_Audit_v1_5_3_CORE.md).
- No previous complete Hero/Companion interaction-unification audit was found.
- First shared movement primitive prepared on 2026-11-18: [implementation update](updates/2026-11-18_unified_bag_movement_v1.md).
- Current state: **shared bag movement primitive only; full interaction unification is not complete**.

## Design boundary

One shared interaction model should handle selection, dragging, hit testing, accepted targets, drag ghost, and movement intent. Hero and Companion adapters must retain their own authoritative inventory, equipment, quickbar and ItemManager owner bindings.

Do not make the UI controller directly own InstanceIds or persistence records.

## Planned stages

1. Shared physical/ItemRecord-safe bag move/swap primitive.
2. Shared drag/selection controller, first integrated into Companion.
3. Companion equipment drag/drop and explicit target-slot behavior.
4. Migrate Hero GearSlot input listener to the same controller.
5. Runtime parity and regression tests.

## Rules

- Work against the exact current Smali archive and record its SHA-256.
- Use Python for Smali analysis and patch generation.
- Prefer helper classes and narrow hooks.
- Verify every method/field descriptor and register use.
- Do not replace companion-specific ring, offhand, two-handed, or class eligibility logic with Hero assumptions.
- Patch ZIPs contain only added/modified files.
- Do not claim build or runtime acceptance until performed.
