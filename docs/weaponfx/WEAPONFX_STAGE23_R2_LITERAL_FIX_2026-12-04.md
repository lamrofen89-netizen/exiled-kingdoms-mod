# WeaponFX Stage 23 R2 — signed lit16 correction (2026-12-04)

## User build error

Apktool M 2.4.0-261120 reported:

`Invalid literal value: 65535. Must be between -32768 and 32767.`

Affected file: `WeaponFXMaskTransform.smali`.

## Root cause

The coordinate unpacking used:

```smali
and-int/lit16 v15, v13, 0xffff
```

The `lit16` instruction encodes a signed 16-bit immediate. Decimal 65535 is outside its legal range.

## Correction

R2 replaces that instruction with:

```smali
const v15, 0xffff
and-int/2addr v15, v13
```

This keeps the full 32-bit mask constant in a `const` instruction and performs the bitwise operation using registers. Coordinate unpacking, point packing, UV flip behavior, public descriptors and cache behavior are unchanged.

## Patch

- `WeaponFX_Generic_Mainhand_Battleaxe_Stage23_R2_LiteralFix_2026-12-04.zip`
- SHA-256: `29dfbe60d7ce72dfbb6d371b457c8380a574ab1f6043d0c589f0ea70336fb4df`
- Same narrow Stage23 file set as R1; only MaskTransform source and README differ from R1.

## Static validation

- ZIP CRC: PASS.
- Local labels: unique and all branch targets resolve.
- Fixed-list invoke registers: physical register index <= v15.
- All detected `*/lit16` constants are within signed 16-bit bounds.
- Specific invalid 65535 lit16 operand removed.

## Not performed

No Smali assembler, DEX/APK build, install, launch or device test was performed here. User must rebuild with Apktool M to confirm assembler acceptance.

## Next

Replace R1 with R2 and rebuild. If another error appears, use the exact reported file, instruction and literal/register value to make the next narrow correction. Do not change unrelated runtime branches.
