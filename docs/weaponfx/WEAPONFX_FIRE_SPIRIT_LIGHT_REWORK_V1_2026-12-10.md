# WeaponFX Fire + Spirit Light Rework v1 (2026-12-10)

## Baseline
- Exact user archive: `EK ENB 3.0_src.zip`
- SHA-256: `8fc8782048d6c534b1a5b1a606f1e805200fb0579a29d617bc9c666a32f31e09`
- ZIP CRC: PASS; 5,086 entries.
- Candidate patch: `WeaponFX_Fire_Spirit_Light_Rework_v1_2026-12-10.zip`
- SHA-256: `6f3c70f6d983f2f95363bf47c8b7bc95eecad8833a303690f6485b3307ce582c`

## Fire changes
- Restore FireLightRuntime nominal PointLight radius from 48 to 72, corresponding to the previously documented Fire v2 Stage 2 torch-scale target.
- Keep the current softened Fire light alpha.
- Reintroduce the existing `WeaponFXGlow.draw` radial pass in the active Generic renderer, centered on the current weapon frame bounds.
- Preserve Fire v3 particle-pool physics and spawn logic.

## Spirit changes
- Replace the v0.1 lilac/blue particle palette with ivory, pale gold and white-gold.
- Add a dedicated `WeaponFXSpiritGlow` radial layer and new 128x128 transparent asset: `weaponfx/weapon_glow_radial_spirit_128.png`.
- Add an independent Spirit PointLight following transformed WFXM mask centroid, nominal radius 44.
- Hook Spirit light into DynamicLight tick/reset and shared texture disposal.
- Keep Spirit particle motion/pool and mixed-element dispatch structure.

## Ambient adaptation
- New `WeaponFXLightingProfile.worldLightScale()` reads RayHandler ambient Color through a narrow public bridge method on `c/f`.
- PointLight radius is scaled against global ambient luminance: darker ambient permits larger radius; brighter ambient reduces radius.
- This first pass does **not** sample nearby individual torch/lantern PointLights. Local-source sampling remains open.
- Sprite/particle brightness is not yet dynamically modulated; current adaptation targets world PointLight radius only.

## Patch contents
- `smali/c/f.smali`
- `smali/net/fdgames/mod/weaponfx/particles/WeaponFXPixelParticleAssets.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDynamicLight.smali`
- `WeaponFXFireLightRuntime.smali`
- `WeaponFXGenericLayerRenderer.smali`
- `WeaponFXLightingProfile.smali` (new)
- `WeaponFXSpiritGlow.smali` (new)
- `WeaponFXSpiritLightRuntime.smali` (new)
- `WeaponFXSpiritRuntime.smali`
- `weaponfx/weapon_glow_radial_spirit_128.png` (new)
- README.

## Static validation and limits
- Patch ZIP CRC: PASS.
- Method-local branch labels: PASS.
- 4-bit register/invoke operand audit: PASS (no v16+ narrow-register operands found).
- New Spirit light/glow hooks and disposal references: present.
- No Smali assembler was available; no Apktool M assembly, DEX verification, APK build/install or device test was performed.
- Treat as a static-validated candidate only, pending user-side Apktool build and in-game testing.

## Test order
1. Build with Apktool M.
2. Fire in dark, ordinary ambient and bright rooms: verify restored room illumination, compact radial core, readable weapon silhouette.
3. Spirit in the same conditions: verify ivory/gold particles, radial glow, independent PointLight and correct cleanup after unequip/location transition.
4. Mixed profiles: Fire+Spirit, Poison+Spirit, Cold+Spirit, Shock+Spirit.
5. Regression-check Fire particle motion and Cold/Shock/Poison behavior.
