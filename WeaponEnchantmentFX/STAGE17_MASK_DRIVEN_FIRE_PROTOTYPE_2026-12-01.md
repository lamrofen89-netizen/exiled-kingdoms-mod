# Stage 17 — Mask-Driven Procedural Weapon Fire Prototype (2026-12-01)

## Correction to Stage 16 integration direction
The Stage 16 native-fire texture replacement package is **not the correct integration for the project goal**. Do not install it for weapon-enchantment fire. It replaces global native effect textures and does not make weapon sprites burn. The archive is retained as a discarded/experimental artifact only; native `fire_small`/`fire_medium` assets must remain unchanged for this task.

## Goal
Generate fire from a weapon sprite's geometry and render it as a separate RGBA overlay over the currently animated weapon. This stage is a generator proof-of-concept, not a game integration.

## Prototype
- Added `weapon_fire_mask_generator_stage17.py`.
- Input: RGBA weapon sprite (alpha as mask) or a mask image.
- Default mask extraction selects largest connected component; `--keep-components` preserves multiple components.
- Generates 12-frame RGBA fire overlay strip, GIF preview, and extracted mask.
- Fire tongues are explicitly attached to mask pixels and rise in screen-space; a warm envelope and hot contact core are generated separately.
- A synthetic sample mask is included solely to validate the pipeline and show visual behavior. It is not an extracted Exiled Kingdoms weapon.

## Visual review
The synthetic contact sheet shows fire hugging the weapon silhouette with flickering, screen-up tongues. The current appearance is still stylized and rough: tongue geometry needs refinement, and the algorithm does not yet follow weapon orientation or classify blade/handle parts.

## Important limitations
- Prior atlas analysis showed alpha/bright/dark components can include ambiguous extra parts; a clean weapon-only mask is not yet validated across sprites.
- Largest-component extraction can wrongly discard a weapon component or retain a shadow-like component; real input masks need verification.
- No shadow separation, no weapon-axis orientation, no runtime hook, no Smali/Java integration.
- No APK build, install, or in-game test.

## Package
Local package: `ProceduralWeaponFX_Stage17_MaskDrivenPrototype.zip`
SHA-256: `41302a044b5b3b4129aa24a01401405195fe75762dfa24f2e7e8e15b5e0fdb85`
ZIP CRC check: PASS.

## Next stage
1. Obtain a real extracted weapon frame (preferably from the current baseline assets).
2. Produce/verify a weapon-only mask manually or with a validated extraction pipeline.
3. Generate overlay and inspect it over the original frame.
4. Tune flame density, height, spread, flicker, core, and glow.
5. Only after visual acceptance, design runtime drawing over the animated weapon frame. Native fire sprites stay untouched.
