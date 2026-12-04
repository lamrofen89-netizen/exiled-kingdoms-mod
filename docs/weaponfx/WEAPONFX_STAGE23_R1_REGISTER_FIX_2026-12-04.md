# WeaponFX Stage 23 R1 — Apktool M invalid-register correction (2026-12-04)

## User build failure

Apktool M 2.4.0-261120 reported:
- `WeaponFXGenericLayerRenderer.smali`
- `WeaponFXMaskTransform.smali`
- `Invalid register: v16. Must be between v0 and v15, inclusive.`

## Root cause

Two fixed-format invoke instructions encoded high parameter aliases as explicit invoke operands:
1. GenericLayerRenderer used `invoke-virtual {p6, v11}` for `String.substring(I)`. With `.locals 16`, p6 maps above v15 and is not legal in a 35c invoke.
2. MaskTransform used high parameter aliases (notably p4/p5) directly in ordinary invoke operand lists. The method has six incoming register words and `.locals 12`, so p4/p5 map to v16/v17.

## Correction

Patch:
- `WeaponFX_Generic_Mainhand_Battleaxe_Stage23_R1_RegisterFix_2026-12-04.zip`
- SHA-256: `06c6dd1e44ea025be43141a5eaa9fc8b4d1524d1163db66fadbb86a9799084be`

Changes:
- GenericLayerRenderer copies p6 to local v5 with `move-object/from16` before invoking `String.substring(I)`.
- MaskTransform uses `.locals 16` and copies p0..p5 into v0..v5 with `move-object/from16` / `move/from16`; all ordinary invoke operands are then low locals.
- No public method descriptors, WFXM paths, flip semantics, cache keys, cache size or renderer dispatch behavior changed.

## Static validation

- ZIP CRC: PASS.
- All Smali labels unique and branch/handler targets resolve.
- Every ordinary invoke operand maps to physical register v0..v15.
- Parameter aliases in fixed invoke lists are evaluated using each method's .locals count.
- The reported invalid-v16 call sites are corrected.

## Not performed

No Smali assembler was available here. The exact Apktool M rebuild has not yet been rerun by the user. No DEX/APK build, install or runtime test is claimed.

## Next

Replace the previous Stage23 candidate with this R1 archive and rebuild. If another error appears, capture the complete Apktool output and exact source line; do not apply unrelated register edits.
