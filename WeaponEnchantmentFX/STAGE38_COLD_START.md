# Stage38 Cold Start — Plain zweihander mask test
Date: 2026-12-02
Branch: weapon-enchantment-fx

## User-selected test weapon
- Atlas: `male_mainhand_zweihander.png`
- This is the plain, unenchanted zweihander selected by the user for baseline FX testing.
- Do not use `male_mainhand_zweihanderrd1.png` as the baseline. The user reports that RD1 was manually edited and already has a pronounced aura.
- Test the five elemental styles on the plain zweihander first. The user's mod already colorizes elemental weapons, so this neutral atlas is the control asset for validating all FX styles without elemental tint bias.

## Source file and dimensions
- Uploaded image: `male_mainhand_zweihander.png`
- Dimensions: 1260 x 1540 RGBA
- Alpha channel contains the weapon and separate shadow components.
- Atlas is a 9 x 11 grid of 140 x 140 cells.
- 69 cells have nonzero visible alpha at threshold > 8.

## Important correction to previous mask method
Do not use orange/red hue segmentation as a general weapon mask. That method was only useful on the previously supplied RD1 sprite, which has a colored manually edited aura.
The plain zweihander is predominantly dark/neutral. For this asset, segmentation must begin from alpha geometry and connected components.

## Frame 09 component analysis
- Frame index 09 (row 2, column 1, zero-based atlas indexing) has a clear horizontal weapon pose.
- At alpha threshold >= 32, connected components have areas:
  - 90 px: primary blade/body component, bounding box x=78, y=99, w=29, h=14.
  - 71 px: lower long parallel component, interpreted as the atlas shadow; exclude from elemental mask.
  - 15 px: compact component near the blade root, interpreted as guard/grip detail; include in elemental mask.
- Working mask therefore includes 105 pixels (90 + 15), excluding the 71-pixel lower shadow.
- This is an asset-specific verified starting point, not yet a universal rule for every weapon or every frame. Validate component topology for each frame before generalizing.

## First elemental visual prototype
- File generated: `Stage38_PlainZweihander_ElementalTests_v2.png`
- It shows Fire, Lightning, Poison, Ice and Shadow at Base, +1 and +6.
- Base uses sparse elemental pixels inside the weapon mask.
- +1 adds a restrained one-pixel contour and sparse internal accents.
- +6 strengthens the contour and increases bright internal accents.
- Original sprite pixels are retained; elemental overlay is separate.
- The prototype is static and generated offline with Python. It is not integrated into Smali/runtime and is not an in-game screenshot.

## Current visual/mask conclusions
1. The plain zweihander is the correct neutral baseline for testing the five effects.
2. Do not color-classify the weapon silhouette. Use alpha, component geometry and spatial relationship.
3. Preserve small compact components near the blade root when they are part of the weapon; exclude the long offset parallel shadow.
4. Keep shadow pixels out of the elemental overlay mask.
5. The same elemental effect generator should be reusable across all five elements; only the procedural pattern and palette differ.
6. Do not let elemental marks obscure the original weapon outline or texture.

## Next steps
1. Review the Stage38 v2 contact sheet visually and tune density, especially at the actual in-game scale.
2. Inspect multiple poses from the plain zweihander atlas; confirm which connected components belong to weapon vs shadow in each pose.
3. Build a robust per-frame mask extraction rule; avoid hardcoding frame 09 topology.
4. Generate animated previews for several frames and verify that effects follow weapon movement without flicker.
5. Only after mask extraction is stable, implement the helper/runtime path and a surgical draw-loop hook.
6. Keep the existing WeaponEnchantmentFX master toggle default OFF and logging bounded.
7. Do not claim Smali assembly, APK build, install or in-game testing unless actually performed.

## No claims
This stage is offline Python image analysis only. No Smali files were modified, no DEX/APK was built, and no in-game test was performed.

## Follow-up refinement: preserve hilt, exclude shadow

The first mask draft used only the largest connected component (90 px) and omitted a small detached hilt/guard component. A component diagnostic showed three components in frame 09:
- 90 px main blade/body (x=78, y=99, 29 x 14)
- 71 px long lower parallel shadow (x=74, y=114, 39 x 12)
- 15 px compact component near the blade root (x=68, y=109, 7 x 4)

The corrected working mask includes the 90 px blade/body plus the 15 px compact guard/grip component, for 105 pixels total. The 71 px parallel lower shadow remains excluded.

## Refined effect prototype
- File: `Stage38_PlainZweihander_ElementalTests_v3.png`
- The five effects now have distinct pixel signatures rather than only different colors:
  - Fire: warm orange points with hot yellow accents.
  - Lightning: broken cyan/white trace.
  - Poison: concentrated green nodes and short veins.
  - Ice: pale blue crystal-like glints.
  - Shadow: restrained violet internal marks and rim accents.
- Tiers remain Base / +1 / +6.
- This remains a static visual study on one frame. It is not a complete effect design approval and not runtime code.

## Important limitation
Frame 09's component interpretation is asset- and pose-specific. The next mask pass must compare several frames and classify each component by shape, orientation, proximity to the blade root, and parallel offset. Do not blindly include the third-largest component on every frame.

## Continuous elemental motion requirement (user-confirmed)
User explicitly wants elemental pixels to move continuously and chaotically over the weapon even while the hero is standing still. This is a core design requirement.

### Runtime behavior
- FX animation clock must be independent of ActorState, walking, attack, and character stateRelativeTime.
- Continue updating while the weapon is equipped and FX are enabled, including idle/standing.
- Pause only when FX are disabled, the actor/weapon is not rendered/active, or the game is paused (subject to verified game lifecycle hooks).
- Use a bounded fixed update cadence (target 20–30 updates/sec) and render interpolation where appropriate.
- Use deterministic per-weapon/per-owner seed plus a continuously advancing time accumulator. This avoids reseeding and visible random flicker every frame.
- Particle/mark positions should persist across frames and move along valid weapon-mask pixels. Never choose arbitrary atlas pixels outside the mask.
- Use a mixture of speeds, lifetimes, pulse phases and short trails to create controlled chaos.
- Keep the original sprite visible. Do not repaint the full weapon surface with a solid element tint.

### Element-specific motion signatures
- Fire: small sparks/embers travel along the blade, irregular upward flicker, occasional short hot cores.
- Lightning: fast discontinuous jumps/short branching arcs between nearby valid mask pixels; brief bright flashes, low duty cycle.
- Poison: slower drifting droplets/nodes with short connecting veins and occasional pulses.
- Ice: slow glints that travel or appear along edges, intermittent crystalline pinpoints.
- Shadow: slow dark-violet wisps/marks that drift and fade, with occasional subtle rim pulses.

### Tier behavior
- Base: sparse moving internal particles, no persistent strong contour.
- +1: same moving particles plus a thin, low-alpha contour shimmer.
- +6: stronger but still broken contour shimmer, more particles and rare brighter accents.
- Tier changes intensity/density, not the underlying weapon mask or animation clock.

### Temporal stability requirements
- Do not regenerate all particle positions randomly on every draw call.
- Maintain particle state (position/path phase, velocity, age/lifetime, intensity) between updates.
- Wrap/recycle particles only after lifetime completion; use smooth fade-in/fade-out.
- Seed by stable equipped item identity where available; if item identity is not stable, use a stable owner + slot + sprite key. Verify exact APIs before Smali/Java implementation.
- Animation must remain visibly alive at idle, but avoid chaotic full-frame flicker and avoid excessive CPU/GPU work.

## Offline animated previews

### First preview (superseded)
- File: `Stage39_ContinuousElementalMotion.gif`
- Used a simple ordered traversal of mask pixels. It demonstrated the idea but is not a good final motion model.

### Second preview (current)
- File: `Stage39_ContinuousElementalMotion_v2.gif`
- Uses plain zweihander frame 09, a 107-pixel alpha-derived mask including the main blade and compact hilt component while excluding the lower parallel shadow.
- Five side-by-side panels, one per element; 48 frames at 80 ms/frame (12.5 fps preview).
- Each element has nine persistent particles with independent velocity, phase, pulse and short trail.
- Particle positions update by a momentum-biased random walk constrained to neighboring pixels in the weapon mask. This is more spatially coherent than the first preview's ordered list traversal.
- The simulation advances independently of actor movement, so it remains active while the hero is idle.
- This is still a concept preview on one static weapon frame. It does NOT yet animate the weapon's own atlas frames, use the actual in-game draw transform, or establish final in-game appearance/performance.
- The final runtime target remains 20–30 updates/sec with interpolation or equivalent smooth timing.

## Next steps
1. Inspect multiple poses from the plain zweihander atlas; confirm weapon-vs-shadow components in each frame.
2. Build robust per-frame mask extraction; avoid hardcoding frame 09 topology.
3. Extend the particle simulation to move between corresponding masks as the weapon animation changes, preserving particle continuity and avoiding flicker.
4. Review the motion at actual in-game scale; tune particle count, speeds, trails and element signatures.
5. Choose runtime architecture for persistent particle state and independent FX clock. Prefer a new Java helper/core with a narrow Smali hook if feasible.
6. Verify how runtime identifies the currently equipped main-hand region and tier without fixed layer indices.
7. Only after mask extraction and temporal behavior are stable, implement the helper/runtime path and surgical draw-loop hook.
8. Keep existing WeaponEnchantmentFX master toggle default OFF and logging bounded.
9. Do not claim Smali assembly, APK build, install or in-game testing unless actually performed.

## No claims
This stage is offline Python image analysis and GIF prototyping only. No Smali files were modified, no DEX/APK was built, and no in-game test was performed.
