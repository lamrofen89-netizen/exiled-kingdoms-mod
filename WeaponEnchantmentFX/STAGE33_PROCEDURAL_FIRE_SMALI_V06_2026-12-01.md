# Procedural Fire Smali Port v0.6 Tongue Mask — 2026-12-01

## Scope
Ported a simplified integer mask from the Python v0.6 concept into the existing Smali ProceduralFireRuntime. Replaced only colorAt() and added tongueAlpha() helper. Existing Pixmap clear, cached Texture, update throttle, Batch.draw, and runtime hook/gates remain unchanged.

## Geometry
- lower body starts at y=22 and expands to the base
- three tongue mask calls with separate centers/top thresholds/widths
- deterministic frame phase cycling 16 states
- integer-only geometry and RGBA alpha/color assembly (no trig)
- helper uses six integer parameters, low-register-safe locals

## Candidate
ZIP: `WeaponEnchantmentFX_Stage33_ProceduralFireRuntime_SmaliCandidate_v0.6_tongues.zip`
SHA-256: `5f32e11800633d8044497771fe22d8932d7c4c4019e10653283453617b55d924`
Smali SHA-256: `11fad9a83008734dd12e78dafbc1c988e45918abdbc8a8b07e1ea9e6e071b2e1`

## Static checks
- ZIP CRC: PASS
- duplicate labels: none
- branch targets resolved: PASS
- explicit max local register: v11 (draw method has 12 locals); helper parameter aliases map v6-v11, helper declares 6 locals
- archive contains only runtime Smali + README
- offline mirror preview generated for 16 phases; geometry is visibly multi-peaked, but pixel scale remains coarse and preview is not an in-game result

## Not verified
No Smali assembler/Apktool available in this environment. Not assembled, APK-built, installed, or tested in-game. Candidate only.

## Next
User should build/test candidate. If the silhouette remains too conical, adjust tongue centers/top/width and body envelope based on screenshot/video. Then replace wall-clock phase with audited ENB game-time source; do not combine this with geometry validation.


## Apktool M build failure and v0.6.1 fix
User build log: `Invalid register count: 6. Must be between 0 and 5, inclusive.` Root cause is the three ordinary `invoke-static` calls to `tongueAlpha(IIIIII)I`, which pass six argument words; non-range invoke supports at most five. v0.6.1 changes only those calls to `invoke-static/range {v1 .. v6}`. ZIP CRC PASS; three range calls confirmed; no remaining six-word ordinary invokes. Candidate ZIP SHA-256 `48cb81fa0d2efc5e3909165331ecc213e9958bfcd3dda1cbae3037dd2dc36c4e`. No local assembly; user should rebuild with Apktool M.
