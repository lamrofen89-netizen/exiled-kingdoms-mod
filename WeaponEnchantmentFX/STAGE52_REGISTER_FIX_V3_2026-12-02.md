# Weapon FX Stage52 RegisterFix v3 — signed literal correction

Date: 2026-12-02
Branch: weapon-enchantment-fx

## Reported error
Apktool M rejected `and-int/lit16 v2, v9, 0xffff` with:
`Invalid literal value: 65535. Must be between -32768 and 32767, inclusive.`

## Cause
The literal field of the `lit16` instruction is signed 16-bit. The unsigned notation `0xffff` is 65535 and is outside the accepted range.

## Fix
- Replace the invalid instruction with:
  - `const v2, 0xffff`
  - `and-int v2, v9, v2`
- The packed coordinate in v9 is preserved, so the upper 16 bits remain available for the Y extraction.
- All local registers remain in v0-v9; renderer stays at `.locals 10`.

## Artifact
- `WeaponFX_Stage52_RegisterFix_v3.zip`
- SHA-256: `8b98c2c799c9c8fd2557f4c1a9eac178fe10eae31c60627691ed446a0122e82c`
- Contains only replacement `WeaponFXLayerRenderer.smali` and README.

## Validation
- Python literal-range check: PASS.
- Local register range check (v0-v9): PASS.
- ZIP CRC: PASS.
- Smali assembly / APK build: not performed here.
