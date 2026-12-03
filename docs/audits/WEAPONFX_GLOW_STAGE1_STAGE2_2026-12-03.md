# WeaponFX Glow: Stage 1 accepted, Stage 2 experiment (2026-12-03)

## Accepted visual checkpoint: Stage 1 v1.4

User reviewed the in-game result and confirmed: “Теперь хорошо.” This is the accepted rollback point.

Artifact: `WeaponFX_GlowStage1_Integration_v1_4_Alpha004.zip`  
SHA-256: `29c57f04d92941eb14a038517444f8138f7727bef60f68d6f0e974942b5bef8e`

Parameters:
- Radial additive halo: 12x12
- Alpha: 0.04
- RGB tint and radial texture unchanged from the prior Stage 1 iteration
- Original 108-particle spiral, particle timing, and fire/spark sprite unchanged

The accepted Stage 1 patch contains the renderer, glow helper and `assets/weaponfx/weapon_glow_radial_128.png`. Preserve this ZIP as the known-good visual rollback. User confirmation is visual/runtime confirmation of this appearance; it is not evidence that the assistant independently assembled the APK.

## Stage 2 experiment: dual halo

Artifact: `WeaponFX_GlowStage2_DualHalo_v1.zip`  
SHA-256: `c11d1c9f0438bc56fd734d16467d9d2383f2b74593f5f5ebbf2a1e91c4235356`

Stage 2 retains the accepted Stage 1 core and adds a broader, weaker radial halo at the same particle coordinates:
- Outer halo: 22x22, alpha 0.008
- Draw order: outer halo -> Stage 1 core -> original fire/spark sprite
- Same cached radial texture and additive blend mode

The Stage 2 patch is experimental and has not been built or tested in-game. It adds one extra glow draw per particle, so performance and visual contribution need checking. If it muddies the sparks or causes frame-rate loss, roll back to Stage 1 v1.4.

## Source and validation

Stable user-restored source archive used for the surrounding WeaponFX investigation:
- `EK ENB 3.0_src.zip`
- SHA-256: `2ce4c4ee68a1d0c11ff8034c98fd3a9a3bf6b62e14715499ed3aa0ba0de2a01b`

The Stage 2 ZIP was statically inspected with Python:
- ZIP contents limited to the two Smali files, shared PNG asset and README files
- No ordinary invoke argument list exceeding five register words was found in either Smali file
- No Apktool assembly, APK build, install or runtime test was performed

## Next test

Compare Stage 2 against Stage 1 in the same scene and with the same weapon/animation. Assess whether the broad halo adds useful depth without obscuring the spark sprites or degrading performance. Do not change spiral coordinates, spark sprite, or Stage 1 core while evaluating this isolated variable.
