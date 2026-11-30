# Procedural Weapon FX — Cold Start
Date: 2026-12-01
Branch: weapon-enchantment-fx
Repository: lamrofen89-netizen/exiled-kingdoms-mod

## New direction
The user proposed replacing weak/static pre-authored flame strips with code-generated flame that analyzes weapon sprite pixels and uses the weapon's actual silhouette/color pixels as the spatial basis. This is a new research/implementation direction, not yet implemented.

Goal: build a procedural elemental FX system whose effects are geometrically related to the equipped weapon sprite, rather than a generic actor-centered overlay.

## Concept pipeline
1. Locate and extract weapon sprites/textures from the supplied graphics/assets archive.
2. Use Python for offline image analysis and prototyping:
   - inspect RGBA and alpha masks;
   - segment sprite silhouette from transparency/background;
   - analyze color clusters and palette/brightness;
   - identify likely blade/head/shaft/handle regions heuristically;
   - infer dominant weapon axis and candidate flame anchors;
   - generate debug masks, overlays, still frames, and GIF previews.
3. Validate heuristics against a representative sample: swords, daggers, axes, maces, bows, and mixed/colored weapons. Color alone must not be treated as semantic truth; combine alpha/silhouette, shape, dominant axis, and palette scoring.
4. Export compact metadata/masks or calibrated anchors suitable for Android runtime. Avoid requiring Python in-game.
5. Implement runtime simulation/rendering in Java where feasible, with minimal Smali hooks. Python remains the analysis/test/asset-preparation tool.
6. Start with Fire, then generalize the geometry/runtime to Cold, Shock, Toxic, etc.

## Proposed procedural fire model
- Flame field/anchors aligned to the weapon's blade or head region.
- Time-varying tongues: upward drift in the inferred local direction, turbulence, width/height variation, flicker, and color gradient.
- Hot core (white/yellow), mid flame (yellow/orange), outer flame (orange/red), plus sparks.
- Optional glow/light pass, carefully measured for draw-call and performance cost.
- Animation must continue while idle and not depend on running/attacking animation.
- Reconcile local weapon orientation with actor facing and attack pose. Exact weapon transforms are not currently exposed/verified.

## Architecture proposal
Python offline:
- Sprite inventory/extractor
- Sprite segmentation and color/shape analysis
- Weapon region/axis estimator
- Flame mask/anchor generator
- Debug visualizer and frame/GIF renderer
- Batch validation report

Android runtime (Java core; narrow Smali bridge):
- Weapon FX resolver/classification
- Per-weapon geometry/metadata lookup
- Procedural particle/flame simulation with deterministic seed and bounded allocations
- Renderer that respects Batch state and avoids per-frame allocations
- Settings gates and low-volume diagnostics
- Runtime lifecycle keyed to equipped weapon/actor, no leaked pooled effects

## Important constraints
- Preserve the known working v1.6.2 patch as baseline/rollback; do not overwrite it during experiments.
- v1.6.2 has user-confirmed build and visible Fire, but remains actor-relative, not accurately attached to the weapon.
- Python analysis must use real extracted sprites from the current supplied asset baseline, not fabricated examples.
- Do not claim accurate sprite recognition until debug overlays are reviewed on real assets.
- Do not claim Java-to-DEX, APK build, or game testing unless actually performed.
- Smali work: use Python for register/structure checks; prefer new helper classes and narrow hooks; verify signatures against the exact current baseline.
- Patch archives should contain only changed/new files, not the whole project.

## First research tranche
1. Find the exact current weapon sprite/texture assets and extraction format.
2. Build Python inventory and contact sheet for weapon sprites.
3. Select representative sprites and inspect alpha/palette/geometry.
4. Prototype segmentation and weapon-axis detection; create debug images.
5. Compare inferred flame anchors against actual character weapon rendering/facing. Actor/hand transform calibration is a separate required step.
6. Evaluate whether runtime can draw procedural geometry/particles using the game's LibGDX version and available Batch/Texture APIs; avoid committing to shaders prematurely.
7. Design performance-safe simulation: fixed/bounded particle counts, no allocations in render loop, update only when FX enabled and weapon equipped.

## Status at cold start
- Existing WeaponEnchantmentFX work through v1.6.2 is preserved and documented in parent COLD_START.md.
- The procedural pixel-analysis approach is approved as the next research direction.
- No procedural sprite analyzer, masks, Java simulation, runtime hooks, or game patch have been implemented yet.
- Next action: inspect and inventory real weapon sprite assets using Python, then create the first analyzer/debug visualizer.