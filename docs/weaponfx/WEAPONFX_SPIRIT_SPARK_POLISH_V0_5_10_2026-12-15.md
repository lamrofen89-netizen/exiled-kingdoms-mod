# WeaponFX Spirit v0.5.10 — Spark Polish (2026-12-15)

## User instruction and scope

The user explicitly deferred further geometry changes pending tests with other weapons and elemental effects. The previously observed mace case (effect concentrated on the handle rather than the striking head) remains a separate investigation.

This patch changes only spark-light appearance and adds a small light-free animated surface-glint pass. It does not modify WFXM geometry, mask transforms, frame mapping, centroids, environment-light position/radius, or weapon-family profiles.

## Exact source

- User-supplied `EK ENB 3.0_src.zip`
- SHA-256: `dffba838d561e435fbb401ff74b7aad51b4ad2987d136d90481a8a7d9b08605c`
- 5,100 ZIP entries; Python ZIP CRC validation passed.

## GitHub history reviewed

1. [Fire v3 local surface scale](WEAPONFX_FIRE_V3_LOCAL_SURFACE_SCALE_2026-12-09.md): Crushing Ember (item 585, family `mace`) showed an oversized surface glow because the renderer used 12%/6% of the full 140 px weapon frame rather than the much smaller local WFXM point-cloud extent. The WFXM emission points were already localized. This was a renderer scale issue, not a missing mask.
2. [FrameMapper atlas-coordinate audit](WEAPONFX_FRAMEMAPPER_ATLAS_COORDINATES_2026-12-09.md): identified a possible mismatch between normalized UV minima and the EWW reference's integer region-coordinate frame lookup. It was explicitly not proven as the sole runtime cause.
3. [Spirit light-field architecture audit](WEAPONFX_SPIRIT_LIGHT_FIELD_ARCHITECTURE_AUDIT_2026-12-11.md): WFXM points are transformed opaque pixels, not a contour-ordered polyline. The audit requires not connecting adjacent row-major points into a path. Family-specific head/tip weighting remains a later, separately tested step.

Given the user's instruction, no geometry or mapper fix is included here.

## Patch

Archive: `WeaponFX_Spirit_v0.5.10_Spark_Polish.zip`  
SHA-256: `742b7cf8c231ddca2da97c60cc182d3dd57ea36297e1a46d1e510d7e71798869`

Contains only:
- `WeaponFXSpiritSparkLightRuntime.smali`
- `WeaponFXSpiritSurfaceSparkRuntime.smali` (new)
- `WeaponFXSpiritRuntime.smali`
- README

### 1. Six spark PointLights

- Rays: 6 → 8.
- RGB: (1.00, 0.68, 0.24) → (1.00, 0.74, 0.18).
- Alpha: 0.28 → 0.32.
- Six slots, positions, lifetimes, expiry behavior and DynamicLight ownership are retained.

The supplied SparkLightRuntime also had six missing `.end method` terminators: each `update0..update5` method ran directly into the next `expireN` declaration. The patch closes those six methods explicitly before their corresponding expiry methods.

### 2. New light-free surface glints

`WeaponFXSpiritSurfaceSparkRuntime.draw()`:
- Samples eight small glints from the existing transformed opaque WFXM point array.
- Advances the sample window across the point array each renderer pass, producing moving/twinkling pixels on the weapon.
- Does not connect row-major points, create PointLights, access RayHandler, or modify particle pools.
- Uses 65% of one average WFXM cell for pixel size.
- Uses a warm ivory-gold Batch tint.
- Is called inside SpiritRuntime's existing Batch color save/restore try block.
- Its phase is reset from the existing Spirit reset path.

### 3. Explicitly untouched

- `WeaponFXSpiritEnvironmentLightRuntime.smali`
- `WeaponFXDynamicLight.smali`
- `WeaponFXMaskTransform.smali`
- `WeaponFXFrameMapper.smali`
- `WeaponFXGenericLayerRenderer.smali`
- WFXM and EWW assets
- Fire, Cold, Poison and Shock runtimes
- Existing detached Spirit particle pool and attack-spark scheduling

## Static validation

- Changed/new Smali method delimiters balanced.
- Method-local labels unique; branch targets resolve.
- Non-range invoke register operands stay within v0–v15.
- New helper uses `.locals 16`; no explicit local v16+.
- Helper uses the same `Batch.draw(TextureRegion;FFFF)V` overload already used by the existing Spirit pixel renderer.
- Helper has no PointLight/RayHandler calls.
- Patch ZIP CRC passed.

Not performed: Smali assembly, Apktool/DEX build, APK installation, or device testing.

## Device test order

1. Build with Apktool M 2.4.0-261209.
2. Check the existing Spirit weapon appearance first: golden spark light should be slightly denser and yellower.
3. Confirm small moving glints appear on the weapon surface without adding new lights.
4. Test dagger, sword, staff/wand, axe, hammer/mace and bow if available.
5. Check mixed elemental profiles to ensure other effects are visually unchanged.
6. Keep the mace head/handle geometry question open until the cross-weapon tests are complete.

Status: **static-validated candidate; awaiting Apktool M assembly and in-game review.**
