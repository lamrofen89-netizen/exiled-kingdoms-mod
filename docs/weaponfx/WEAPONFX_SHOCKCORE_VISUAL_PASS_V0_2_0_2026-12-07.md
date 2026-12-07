# WeaponFX ShockCore v0.2.0 visual pass — 2026-12-07

## User runtime feedback

The user confirmed that v0.1.4 launches in game, but the effect quality is unacceptable. Video `787987.mp4` (about 30.2 seconds) was reviewed frame-by-frame.

Observed:
- Core appears as sparse, thin cyan marks rather than a continuous electrical body.
- Some frames show the marks clearly attached to the weapon, but their screen-space footprint is too small.
- The effect has no convincing glow volume and no visible branching structure.
- During weapon pose changes, the marks follow the weapon-local geometry, indicating that the WFXP transform is broadly functional. This is a visual observation, not proof of all weapon families or animation layouts.

## Root cause in v0.1.4

The runtime drew one 1x1 white texture stamp per WFXP node with width and height equal to one 140th of the renderer's weapon rectangle. At normal game scale this produces subpixel/thin marks. The old flicker block also changed the green channel while alpha stayed constant, despite its comment describing alpha flicker.

## v0.2.0 visual candidate

Archive: `WeaponFX_ShockCore_Integration_v0_2_0_visual_candidate.zip`

SHA-256: `fca8319819ebea8e55da3313940cea2d9ce56e9267b988825464a343e1f2c934`

Changes:
- Keeps the existing GenericLayerRenderer dispatch and WFXP path geometry.
- Draws a larger 5x5 mask-cell cyan core stamp at every ordered WFXP node.
- Draws a soft radial cyan underlay stamp at each node using the verified asset `weaponfx/weapon_glow_radial_ice_128.png`.
- Adds a small white-hot highlight every fourth node.
- Saves the original Batch color in a dedicated local register and restores it after drawing.
- Adds lazy loading and lifecycle disposal for the radial texture.
- Adds the radial PNG to the patch at the exact `Gdx.files.internal` path.

Static validation:
- 6 Smali files retained.
- Method directive audit: every method begins with `.locals` or `.registers`.
- New ShockCore draw method: no unresolved labels, no high-register operands in 35c invokes, no invalid 12x move-object operands, no out-of-range /lit8 literals.
- ZIP CRC passes; 57 WFXP resources retained; both required PNGs are present.

Not implemented yet:
- No secondary procedural branch growth.
- No travelling electrical pulse.
- No stateful fade or per-instance identity.
- No Smali assembler/Apktool build, DEX/APK build, install or user runtime test of v0.2.0 has occurred.

Next:
1. User-side Apktool M build of v0.2.0.
2. Visual test on a short weapon and a long weapon, including ranged bow if possible.
3. Tune core width/glow radius based on game-scale result.
4. Only then add bounded deterministic secondary branches and moving pulses.
5. Preserve Fire, Cold and detached ShockArcBurstRuntime v3.11.

