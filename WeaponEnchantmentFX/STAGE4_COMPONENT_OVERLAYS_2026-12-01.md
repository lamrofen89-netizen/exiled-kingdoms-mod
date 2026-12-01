# Procedural Weapon FX — Stage 4 component overlay review aids
Date: 2026-12-01
Branch: weapon-enchantment-fx

Added `python/make_weapon_component_overlays.py`. It colors each connected alpha component in a diagnostic frame, after RGB boost, and produces contact sheets with cell row/column and component-count labels. Colors are arbitrary per-frame component IDs; they do not imply weapon/shadow semantics.

Six sample overlays (dagger, crossbow, axe, hammer, staff, wand) were generated locally. They show that many frames contain separate small components with clear spatial separation, including a dark component offset below weapon-colored pixels. Some frames merge/split components or have only one component, so component count alone cannot be used as a rule.

Local package `ProceduralWeaponFX_Stage4_ComponentOverlays.zip`: overlay script + six sample contact sheets + README; no original sprites included. Next: use component geometry and cross-frame positional consistency to score shadow candidates, then review black/dark weapon cases. No classifier accepted; v1.6.2 untouched.
