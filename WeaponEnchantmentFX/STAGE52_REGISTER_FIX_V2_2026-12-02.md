# Weapon FX Stage52 RegisterFix v2 (2026-12-02)

## Reported failure
Apktool M 2.4.0-261120:
`WeaponFXLayerRenderer.smali: Invalid register: v17. Must be between v0 and v15, inclusive.`

## Root cause
The Stage52 renderer declared `.locals 32` and used high local registers in instruction forms with four-bit register fields. The assembler rejected the method.

## Fix
Archive: `WeaponFX_Stage52_RegisterFix_v2.zip`
SHA-256: `366d61b83a1b338aedc8d9b4c764087214580b1e9a69b34202afe427048447bf`

Only replacement file:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali`

- Rewritten renderer declares `.locals 10`; all explicit local registers are v0-v9.
- Parameters p0-p5 are accessed through `move-object/from16` / `move/from16` into low registers.
- Six-argument Batch.draw call uses contiguous `invoke-interface/range {v0 .. v5}`.
- Point count remains intact while each packed point is decoded.
- Corrected 1/140 float constant to IEEE-754 `0x3bea0ea1`.
- Batch tint is not modified, so there is no tint state to restore.
- Character.smali is not included; retain the prior Character RegisterFix from v1.

## Validation
- Python static checks: PASS.
- Maximum explicit local register: v9.
- Locals count: 10.
- Batch.draw range is contiguous v0..v5.
- ZIP CRC: PASS.
- No Smali assembler or Apktool M execution in this environment. Device/build success is not claimed.

## Apply
Replace only `WeaponFXLayerRenderer.smali` in the Stage52 patch set with the file from RegisterFix v2. Keep the Character.smali from RegisterFix v1. Rebuild and report the next exact error, if any.
