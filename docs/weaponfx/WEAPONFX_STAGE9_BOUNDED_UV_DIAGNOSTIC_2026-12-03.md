# WeaponFX Stage 9 — bounded UV diagnostic patch candidate (2026-12-03)

## Purpose
Collect enough live UV samples to validate the Stage 8 source-cell mapping without creating a per-frame log flood.

## Patch
Local archive: `WEAPONFX_Stage8_UV_Diagnostic_Patch_candidate.zip`.
SHA-256: `58a092bf8bac1ddcba5e7b150fdc310bd8fd0f5736229fde44cebf058acb3c55`.

The archive contains only:
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali`

Changes:
- Keeps the existing male-player / zweihander probe gate.
- Keeps the existing one-time `FXGEOM` line.
- Adds `FXUV` samples when the live TextureRegion UV tuple changes.
- Hard cap: 12 samples per process. Identical consecutive UV tuples are skipped.
- Each line records sample number, spriteIndex, texture dimensions, region dimensions, U/V/U2/V2 and destination x/y/w/h.
- No new class, no new hook site, and no per-frame disk writes after the sample cap.

## Static validation performed
- Reopened the accepted source archive and verified every called TextureRegion/Texture getter exists with the expected descriptor.
- Checked all branch labels in the modified Smali for duplicate or missing targets.
- Verified patch ZIP contains exactly one modified Smali file and passes ZIP CRC.

## Not validated
- No Smali assembler or Apktool is available in this analysis environment, so this candidate has NOT been assembled.
- No DEX/APK build, install or device test.
- Treat as a diagnostic candidate only; do not combine with other unverified WeaponFX edits.

## Expected log format
Lines begin with `FXUV`, for example:
`FXUV sample=1 spriteIndex=... tex=1260x1540 region=140x140 UV=... to ... dst=...,... ...x...`

The source pixel rectangle can be reconstructed offline from the UV endpoints and texture dimensions. For flipped regions, use min(U,U2), not getRegionX().

## Test procedure
1. Apply this one-file candidate to the currently accepted Smali baseline.
2. Build with Apktool M. If assembly fails, do not install; send the exact error and line.
3. Launch and equip the male zweihander that currently passes the probe gate.
4. Capture idle, walk and attack animations. Stop after the first 12 distinct UV samples.
5. Send `WeaponEnchantmentFX_log.txt`; the next step is Python reconstruction of the source cell/flip and comparison against the 9×11 composite grid.

## Safety
This patch only changes diagnostics. It does not change rendering, mask selection, particles, PointLights or gameplay logic.
