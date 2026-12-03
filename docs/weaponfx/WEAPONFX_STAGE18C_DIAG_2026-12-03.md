# Stage18C-Diag — Shortbow mask/runtime logging

Date: 2026-12-03

## Purpose

Replace low-value repetitive renderer status logging with a compact trace of the live shortbow atlas/frame path. The current Stage18B log contains both successful mask retrieval/render messages and a later `getOpaquePoints returned null` message, but does not identify which live texture/frame/UV combination produced each outcome.

## Patch

`WeaponFX_Stage18C_Shortbow_Mask_Diagnostics_Patch.zip`

SHA-256: `57d8e6f5be33dbeda6b9a3dad7b91c6e5a985696750015b5494551dee64a6e44`

Files:
- Replace `smali/net/fdgames/mod/weaponfx/runtime/ShortbowFireRenderer.smali`
- Add `smali/net/fdgames/mod/weaponfx/runtime/ShortbowMaskDiagnostics.smali`

Apply on top of Stage18B. Keep both WFXM assets and all Stage18B cache classes.

## New log format

`FXBOW_FRAME frame=N points=N tex=WxH region=WxH uv=U,V->U2,V2`

Records are emitted only when the signature changes and capped at 80 transitions. Destination coordinates are excluded so ordinary movement does not exhaust the cap. A null points result is recorded as `points=0`; an empty mask also produces zero points but follows the separate existing `mask frame has zero opaque points` message.

The existing one-time `FXBOW` status/error messages remain. No sword logging or rendering code is modified.

## Capture procedure

1. Idle with shortbow equipped.
2. Walk in four directions.
3. Draw/aim and release several shots.
4. Repeat while facing the opposite direction.
5. Collect `WeaponEnchantmentFX_log.txt`.

Compare frame/UV transitions and point counts around the attack animation. Check whether live texture dimensions switch between 1260x1540 and 560x700 and whether a null result correlates with a particular atlas/frame.

## Validation and limits

Baseline SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`.
Stage18B SHA-256: `9a259362c4e1a64905f7d0f49124b763e5135e9ef760f995cb43f99afe2fc9a3`.

Python static checks passed: branch labels resolved, invoke-35c register operands are within v0-v15, and ZIP CRC passed. No Smali assembler/Apktool build, APK installation, launch, or device test was performed. This patch changes diagnostics only; it does not claim to fix the shortbow fire effect.
