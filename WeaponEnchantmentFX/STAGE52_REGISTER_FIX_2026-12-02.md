# Stage52 Register Fix v1 — 2026-12-02

## User-reported build error
Apktool M 2.4.0-261120:
`Character.smali: Invalid register: v16. Must be between v0 and v15, inclusive.`

## Root cause
The Stage52 patch raised `Character.a(Batch)` from `.locals 15` to `.locals 16`. This shifted the physical parameter alias for `p0` to `v16`. The original method contains instructions with 4-bit register operands, so the assembler rejects that shifted parameter register.

## Fix
- Restored `.locals 15` in the exact target method.
- Reworked both WeaponFXLayerProbe call sites to use contiguous `v7..v14`.
- Saved and restored the four live render-loop values around the helper call: iterator (`v7`), Boolean (`v6`), draw offset (`v13`), and loop index (`v14`).
- Copied `p1` and `p0` into low argument registers using `move-object/from16`.
- Kept the hook descriptor and runtime helper classes unchanged.

## Patch
- `WeaponFX_Stage52_RegisterFix_v1.zip`
- SHA-256: `fe0c0f2dbeb49a0b76e5760a124c520b19c03f22eb7b5e8c76420be3eb5cf8d1`
- Contains only replacement `smali/net/fdgames/GameEntities/Character.smali`, README and validator.
- Replace Character.smali only; keep Stage52 runtime helper classes and WFXM asset installed.

## Validation
- ZIP integrity: PASS.
- Bundled Python validator: PASS (target locals, both hook ranges, save/restore of loop state, parameter moves).
- Smali assembly/APK build: not performed here. User should rebuild with Apktool M and provide the next exact error if one appears.
