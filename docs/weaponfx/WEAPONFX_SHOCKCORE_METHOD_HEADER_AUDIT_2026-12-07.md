# WeaponFX ShockCore v0.1.4 Smali method-header audit — 2026-12-07

## User-side build error

Apktool M 2.4.0-261120 reported while assembling
`WeaponFXShockCoreRuntime.smali`:

```
.register or .locals must be at first!
```

## Root cause

The method
`fade(Lcom/badlogic/gdx/graphics/g2d/Batch;)V`
had no `.locals` or `.registers` directive. All other methods in the six
Smali files had a register directive as their first non-comment method item.

Corrected by adding:

```smali
.method public static fade(Lcom/badlogic/gdx/graphics/g2d/Batch;)V
    .locals 0
```

The directive is now the first method item. The method remains stateless and
returns without changing Batch state.

## Full payload recheck

- All 6 Smali files scanned.
- Every method has `.locals` or `.registers` as its first non-comment item.
- Missing method register directives: 0.
- Out-of-range `/lit8` constants found by the literal scan: 0.
- ZIP CRC: PASS.
- Payload entries: 65.
- WFXP resources: 57.

## Candidate

- `WeaponFX_ShockCore_Integration_v0_1_4_candidate.zip`
- SHA-256: `41ae53f75b1a2d76ba5b826c5a4fef35bf959d22727c201075a1ae6167de02e5`

This is the complete v0.1.3 candidate with the missing `.locals 0` directive
added to the fade method and README note updated.

## Validation boundary

These are Python structural/static checks only. No Smali assembler, Apktool M,
DEX/APK build, install or device test was run here. User-side build is still
required. Do not treat this candidate as assembled or runtime-verified.
