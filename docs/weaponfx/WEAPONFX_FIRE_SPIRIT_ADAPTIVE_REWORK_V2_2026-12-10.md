# WeaponFX Fire + Spirit Adaptive Rework v2 — 2026-12-10

## Baseline and confirmed inputs

- Current user Smali archive: `EK ENB 3.0_src.zip`, SHA-256 `8fc8782048d6c534b1a5b1a606f1e805200fb0579a29d617bc9c666a32f31e09`.
- Preserves the user's confirmed Spirit-light attachment from `WeaponFX_Fire_Spirit_Light_Rework_v1`, SHA-256 `6f3c70f6d983f2f95363bf47c8b7bc95eecad8833a303690f6485b3307ce582c`.
- Merges the user's confirmed Fire v3 Local Surface Scale v0.1, SHA-256 `a24a0747cfedd6989ddfe2fb1011c9ece2e48fb3e67bae67d0a52c266b5b619a`.
- The user explicitly clarified that Local Surface Scale did not repair handle/grip mask points. Handle correction was made separately by recalculating points in the WFXM mask files. This patch does not change those masks.

## Fire v3

- Keeps the Fire v3 persistent pool and its particle physics.
- Carries the accepted Local Surface Scale v0.1 `WeaponFXFireParticlePoolRuntime.smali` byte-for-byte: local WFXM point-cloud bounds, surfaceDimension helper, 24 sampled sheath points, local surface diameter.
- Does not roll back to Fire v2 or Fire v1.
- Restores Fire PointLight base radius to 72, with a small pulse around that radius.
- Fire PointLight radius and alpha adapt to global ambient and nearby RayHandler positional lights.
- The accepted Local Surface Scale sheath color/alpha is left unchanged to preserve the tested Fire appearance. The generic full-frame legacy `WeaponFXGlow.draw` pass is removed from the active Generic renderer so it cannot add a second broad halo over the mask-local sheath.

## Spirit Sacred Light

- Preserves the confirmed Spirit PointLight routing and lifecycle from v1.
- Uses a dedicated `weaponfx/weapon_glow_radial_spirit_128.png`: compact white core, ivory transition, soft gold falloff and transparent edge.
- Replaces the old fixed frame-center radial pass with a compact radial glow centered and sized from the transformed WFXM mask bounds.
- Makes the three particle classes visibly distinct: sacred gold, warm ivory and white-hot glints.
- Spirit PointLight base radius is 56; radius and alpha adapt to global ambient and nearby RayHandler positional lights.
- Spirit particle and radial-glow brightness adapt modestly to global ambient, retaining higher minimum visibility than the world light.

## Adaptive lighting implementation

- `WeaponFXLightingProfile.ambientScale()` reads RayHandler ambient Color.
- `worldLightScale(x,y)` combines ambient scale with the strongest distance-attenuated nearby positional light sampled from RayHandler active/static arrays.
- The sampler uses each positional light's center, radius, RGB and alpha. A light within 0.2 world units of the weapon origin is skipped to avoid feedback from the weapon's own PointLight.
- World-light scale is clamped to a minimum of 0.65. Particle and Spirit glow scales have higher floors.
- This is a static implementation hypothesis pending runtime verification of the game's RayHandler light lists and coordinate relationship. If local torches do not affect the measured result in-game, inspect the actual light-list contents and coordinate transform before changing thresholds.

## Patch contents

Only changed/new files plus README are included:
- `smali/c/f.smali`
- `WeaponFXDynamicLight.smali`
- `WeaponFXFireLightRuntime.smali`
- `WeaponFXFireParticlePoolRuntime.smali`
- `WeaponFXGenericLayerRenderer.smali`
- `WeaponFXLightingProfile.smali`
- `WeaponFXSpiritGlow.smali`
- `WeaponFXSpiritLightRuntime.smali`
- `WeaponFXSpiritRuntime.smali`
- `WeaponFXPixelParticleAssets.smali`
- `weaponfx/weapon_glow_radial_spirit_128.png`

Copy the PNG to the game asset root at exactly `weaponfx/weapon_glow_radial_spirit_128.png`.

## Validation and status

- Patch ZIP CRC: PASS.
- Python static checks: register totals, narrow 4-bit operands, non-range invoke register limits, method-local branch labels and required Spirit lifecycle/call references: PASS.
- Fire Local Surface Scale implementation is byte-identical to the user's supplied v0.1 file.
- No Smali assembler, Apktool M build, DEX verification, APK install or in-game test was performed by the assistant.
- Status: **static-validated candidate; awaiting user-side build and gameplay test**.

## Test order

1. Apktool M build.
2. Fire: dark room, normal ambient, next to torches/lanterns; confirm the local sheath remains visible and the room light contracts in bright areas.
3. Spirit: same lighting locations; confirm white/gold particles, local mask-sized radial glow and adaptive PointLight.
4. Mixed Fire + Spirit and Poison + Spirit.
5. Unequip/re-equip, change location, and confirm Spirit/Fire lights are removed and recreated correctly.
6. Regress Cold, Shock and Poison.
