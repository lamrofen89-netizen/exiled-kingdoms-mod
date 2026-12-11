# WeaponFX Spirit v0.3 Register Fix — 2026-12-11

## Reported build error

Apktool M 2.4.0-261209 reported:

`WeaponFXSpiritSacredBurstRuntime.smali`
`Invalid register: v20. Must be between v0 and v15, inclusive.`

## Root cause

The static `draw(Batch;[IFFFFZ)V` method declares `.locals 16`. Its incoming parameters therefore occupy physical registers beginning at v16; in particular p4 and p5 alias v20 and v21.

The call to `WeaponFXSpiritScale.burstSpread(FF)F` used the 35c register-list form:
`invoke-static {p4, p5}, ...`

The 35c invoke format only encodes registers v0-v15. The assembler correctly rejected v20.

## Fix

Before the invoke, copy the parameters into local registers:

`move/from16 v13, p4`
`move/from16 v14, p5`
`invoke-static {v13, v14}, ...->burstSpread(FF)F`

No algorithm, scale formula, burst behavior or other Spirit runtime was changed.

## Package

- `WeaponFX_Spirit_Scaled_Readability_v0_3_register_fix_2026-12-11.zip`
- SHA-256: `c2aa86274eb20a6cdc41c190785644022892669d6baecf49faf1b8a05d967102`
- Incremental replacement for the v0.3 package; includes the same five Smali files, atlas PNG and README.

## Validation

- Confirmed offending `invoke-static {p4, p5}` is absent.
- Confirmed replacement uses `v13, v14`.
- Reviewed invoke register lists in the changed files. Constructor calls using p0 are valid because those methods have `.locals 0` and p0 aliases v0.
- APK/DEX assembly and device test are not claimed. User must rebuild with Apktool M.
