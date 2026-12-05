# WeaponFX — Stage25 source audit and cold-start checkpoint

**Date:** 2026-12-05  
**Branch:** `weapon-enchantment-fx`  
**Scope:** Stage25 Procedural Motion integration for Battleaxe/generic WFXM, Zweihander and Shortbow.

## Evidence inspected

- Stage25 archive: `WeaponFX_Stage25_ProceduralMotion_Battleaxe_Zweihander_Shortbow_2026-12-05.zip`
- Stage25 archive SHA-256: `1bf2978b39799d3b510a758dad143f5c44dbb976aa7517954f420dbc045424b0`
- Stage25 R1 VerifyError correction: `WeaponFX_Stage25_R1_VerifyErrorFix_2026-12-05.zip`
- R1 archive SHA-256: `11653fb459914e42a4e7fd0a90d568dda275d1b8d44ffa6534767cbbcd49e818`
- Runtime log supplied 2026-12-05: `WeaponEnchantmentFX_log.txt` (519 lines; inspected in conversation; raw log intentionally not committed).
- R1 archive contents: only `WeaponFXGenericLayerRenderer.smali` and its README.
- Stage25 archive contents: three renderers, new `WeaponFXMotionProfile.smali`, and README.

The uploaded runtime log reports FXGENERIC Stage22, FXDIAG Stage61 and FXBOW Stage18B. It does not contain a Procedural Motion marker. This does not prove that the profile calls are absent, because Stage25 has no motion-specific diagnostics. The log also cannot establish that the R1 renderer was installed.

## Actual Stage25 behavior from source

The helper exposes:

```smali
scale(Ljava/lang/String;I)F
```

It creates a process-local seed on first call using `System.nanoTime()`, hashes the weapon identity and channel, and returns a deterministic channel multiplier in the approximate range 0.85–1.15 for that process.

Weapon identities:
- Generic WFXM path: passed weapon key from the generic renderer.
- Zweihander: `weaponfx_zweihander`.
- Shortbow: `weaponfx_shortbow`.

Channels:
- `-1`: weapon-wide angular speed.
- `4*i`: per-particle phase spacing.
- `4*i+1`: lateral drift amplitude.
- `4*i+2`: vertical drift amplitude.
- `4*i+3`: particle draw size.

The values are stable for the same weapon/channel during one process, but change after process restart. The implementation does not generate a new particle simulation. It scales parameters of the existing mask-bound sinusoidal spiral.

The original particle positions still originate from WFXM mask points. The existing fire animation source remains `GameAssets.s[12]` / `fire_small`. The current render paths continue to draw the existing mask-bound particle set (up to 108). Stage25 does not implement independent particle birth/death, per-particle lifetime, alpha fade, gravity/acceleration, turbulence, or a separately simulated ember layer.

## Why the visual difference is hard to notice

1. The multiplier range is narrow (about ±15%).
2. The multipliers are fixed per channel for the duration of a process; they are not per-frame random impulses.
3. The same sinusoidal motion model and WFXM anchor positions remain in place.
4. No diagnostic output exposes the selected profile or the resulting coordinates.
5. The helper is called repeatedly from the particle loop (five channel lookups per particle per rendered frame). It re-hashes the key and recomputes the channel value instead of caching a compact profile. This is unnecessary hot-path work and should be optimized before adding more motion features.

Therefore Stage25 should be classified as **experimental parameter variation**, not a completed Procedural Fire particle system.

## R1 VerifyError correction

The Stage25 generic renderer originally passed `v17` as a String to `WeaponFXMotionProfile.scale`, but initialized it after an unconditional jump. R1 moves the `move-object/from16 v17, p6` assignment before the null check, so the verifier sees the register initialized before every reachable use.

Static archive inspection confirms the assignment is present near method entry in the R1 payload and no longer appears in the unreachable block. The reported original VerifyError was:
`register v17 has type Undefined but expected Reference: java.lang.String`.

No Smali assembler, APK build, or device test was run by this audit. R1 remains a source-level correction until the user confirms build and runtime behavior.

## Current working paths and preservation rules

- Male Shortbow mainhand path: keep `ShortbowFireRenderer.draw` and its firing suppression behavior intact.
- Male Zweihander mainhand path: keep the existing `WeaponFXLayerRenderer.draw` path intact.
- Generic Battleaxe path: uses `WeaponFXGenericLayerRenderer` and the WFXM mask pipeline.
- Do not replace these paths with one another or regress the established renderers while experimenting.
- Do not use `GameAssets.b(String)` in the generic render hook; lazy creation can return an invalid index on first use.
- Keep mask UV handling and negative destination geometry independent; do not apply a second flip.
- Dynamic light centroid uses the mask point array; preserve stable array identity where required by `WeaponFXDynamicLight.updateFromMask`.

## Recommended next implementation sequence

### A. Instrumentation and verification
Add low-volume, once-per-weapon diagnostics that expose:
- resolved weapon identity and renderer path;
- one profile sample for each channel;
- base and resulting angular speed;
- representative particle phase, X/Y drift and draw size;
- whether the profile path was actually entered.

Do not log every frame or every particle. Add an explicit diagnostic enable switch so normal gameplay remains quiet.

### B. Remove hot-path recomputation
Build a compact per-weapon profile once (or lazily once per session) containing the weapon-wide speed multiplier and the channel seed/state needed by the particle loop. Avoid repeated String hashing and `System.nanoTime()` access in the draw loop. Preserve stable per-session variation.

### C. Separate the visual layers
After A/B are verified:
1. Keep the WFXM-bound contact flame.
2. Add a separate, bounded ember/spark layer with its own lifetime, upward velocity, size and alpha fade.
3. Add a separately controlled dynamic glow/flicker layer.

Do not implement all three layers in one large Smali rewrite. Prefer new helper classes and narrow renderer calls.

## Test status

| Item | Status |
|---|---|
| Stage25 ZIP structure / CRC | Inspected; archive readable |
| Stage25 helper and renderer call sites | Source inspected |
| R1 register initialization correction | Source inspected |
| Motion-specific runtime diagnostics | Not present |
| Smali assembly | Not performed |
| APK build | Not performed |
| Device test of R1 | Not confirmed |
| Visible Procedural Motion difference | User reports no obvious difference |

## Immediate handoff

1. Confirm which exact files from Stage25 and R1 are installed in the current APK.
2. Do not treat the supplied log as proof of Stage25 installation.
3. Implement low-volume motion diagnostics and profile caching as a separate narrow patch.
4. Preserve Shortbow and Zweihander paths.
5. After the user builds and tests, update this document with exact runtime evidence and the tested archive identity.

Raw runtime logs, APKs and proprietary game assets are not stored in this repository.


## Stage25 R2 MotionProfile diagnostic patch — 2026-12-05

- Candidate patch: `WeaponFX_Stage25_R2_MotionProfileDiagnostics_2026-12-05.zip`.
- SHA-256: `4ad20882104dc774b7148bf9377b1ff0e5be098e7836f6c5f5ee66ccde6c4f74`.
- Replaces only `WeaponFXMotionProfile.smali`; must be applied on top of Stage25 R1. Do not replace renderers.
- Adds at most five `WFXMOTION_PROFILE` records per weapon per process: angular-speed channel -1 and first sample of channel families 0–3. Each record contains weapon key, exact channel, multiplier and session seed.
- Uses existing `WeaponEnchantmentFXLog`; no per-frame/per-particle log flood intended.
- Static checks: ZIP CRC PASS; only one Smali replacement plus README; no duplicate labels; diagnostic call is after the unchanged multiplier calculation.
- No Smali assembly, APK build, install or device test. Runtime status pending.
- Detailed patch notes: [Stage25 R2 MotionProfile diagnostics](WEAPONFX_STAGE25_R2_MOTION_DIAGNOSTICS_2026-12-05.md).

Next: install on top of Stage25 R1, exercise Battleaxe, Zweihander and Shortbow, then inspect `WFXMOTION_PROFILE` records. Do not proceed to new particle simulation until the coefficients and all three call paths are confirmed.
