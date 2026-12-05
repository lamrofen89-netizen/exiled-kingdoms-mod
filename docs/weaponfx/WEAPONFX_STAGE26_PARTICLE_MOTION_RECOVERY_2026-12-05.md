# WeaponFX Stage26 — particle motion recovery (2026-12-05)

## Result

The user confirmed: **"Огонь вернулся"** after applying Stage26 First Pass + R1 + R2 + R3. The fire effect is visible again. Treat this as a user-reported in-game recovery, not as an APK build performed by the assistant.

## Exact uploaded source baseline

- File: `EK ENB 3.0_src.zip`
- SHA-256: `10cd315a282b8023c0ec26f080d91cefdc3e56093b98aa70d0b6d4001693c6e9`
- 5,061 ZIP entries; Python ZIP inspection succeeded.
- WeaponFX runtime classes are under `smali/net/fdgames/mod/weaponfx/runtime/`; `WeaponFXParticleMotion.smali` is present.
- The archive contains the existing sword, shortbow and generic renderers, mask caches, frame mapper, mask transform, resolver and particle-motion helper.

This is the exact archive uploaded in the 2026-12-05 conversation. Do not silently substitute the older baseline hashes recorded in earlier docs.

## Stage26 patch chain

Apply in this order to the matching source baseline:

1. `WeaponFX_Stage26_IndependentParticleMotion_FirstPass_2026-12-05.zip`
2. `WeaponFX_Stage26_R1_RegisterFix_2026-12-05.zip`
   - SHA-256: `516088c80ef8ec1f4b7302c930943a035f50ee6696c5025f7796c1e006fadeba`
   - User confirmed Apktool build passed, but the fire masks disappeared at runtime.
3. `WeaponFX_Stage26_R2_VerifierTypeFix_2026-12-05.zip`
   - SHA-256: `c7e38444e08ff5a9f8288d695ddf6581e1f13421ac63c32520f8b9844c7aad90`
   - Fixed integer-to-float use in `WeaponFXParticleMotion.vertical()`. The subsequent log still contained renderer exceptions.
4. `WeaponFX_Stage26_R3_HorizontalVerifierTypeFix_2026-12-05.zip`
   - SHA-256: `00aa1f772dd68ee198f0bc2a7f8d1ec4b0d36d73e0d39e657da952dc8ae8bf1f`
   - Fixed the analogous integer-to-float misuse in `horizontal()`.

R1/R2/R3 ZIPs contain only the relevant Smali replacement(s) and README. The First Pass archive introduces the motion helper and renderer integrations.

## Runtime log review

- File: `WeaponEnchantmentFX_log.txt`
- SHA-256: `296549f98870cd6b9891813f9a3cd4a2230b86eca119226c9e627a88fd294dd2`
- 1,169 lines.
- The log contains 8 earlier `Throwable caught inside renderer` records (generic, zweihander diagnostic and shortbow paths), showing the failed intermediate state.
- Later records show successful draws after the failures:
  - `FXBOW STAGE18B`: shortbow, 108 animated mask-bound particles.
  - `FXGENERIC STAGE22`: generic WFXM path, 108 animated mask-bound particles.
  - `FXDIAG STAGE61`: zweihander path, 108 animated mask-bound particles.
- Later successful motion-profile records include channels -1, 0, 1, 2 and 3. The log therefore demonstrates recovery and execution of the motion-profile path.
- Mainhand and ranged shortbow masks both load. Observed sheets are 1260×1540 (9×11) and 560×700 (4×5), with 140×140 frames.
- Some projectile samples stop changing position near the end of their sampled lifetime; do not mistake this for the mask renderer failure.

## What Stage26 actually implements

The current helper exposes deterministic weapon/channel motion variation through `horizontal(String, int, float)` and `vertical(String, int, float)`. This is a per-particle motion field/profile, not yet a full independent particle lifecycle.

Do **not** claim that birth/death, lifetime, alpha fade, gravity, or per-particle state storage have been completed unless separately implemented and verified.

## Current working scope

- Zweihander: existing Stage61 mask-bound fire renderer.
- Shortbow: Stage18B mask-bound fire renderer; separate mainhand and ranged mask caches.
- Generic weapon layer: Stage22 renderer and resolver/cache/transform chain, exercised in the latest log with battleaxe-family composite keys.
- Stage26 motion variation is now present in all three renderer paths, with the user reporting that fire is visible again.

## Next work: finish mask transfer

1. Audit the current resolver-to-generic-renderer dispatch against the exact uploaded baseline. Confirm the exact asset keys and supported weapon families from source data, not guessed names.
2. Build a verified inventory of which weapons already have usable WFXM files and which only have source composite sprites.
3. Verify mask path construction and cache selection for each supported sheet layout (9×11 mainhand and 4×5 ranged where applicable).
4. Prioritize a small representative set (battleaxe, axe/hammer, staff, dagger, sword variants) and validate each in game before broadening.
5. Keep existing zweihander and shortbow paths intact while migrating additional masks to the generic pipeline.
6. Check UV flip, signed destination geometry, frame mapping, point bounds and empty-frame behavior for each mask.
7. Reduce diagnostic log volume after coverage is proven; retain useful failure diagnostics.
8. Package only changed/new files in each patch. Run Python structural/register/type checks before handing off Smali.
9. Record whether Apktool build and device test were performed by the user or assistant. Never claim an unperformed test.

## Rules

- Python is mandatory for Smali inspection/generation and mask/image processing.
- Prefer helper classes and narrow hooks; do not rewrite stable original game logic.
- Verify every method descriptor, field, asset path and register type against the exact current Smali archive.
- Do not overwrite the working baseline with a stale source archive.
- Update this cold-start document and the atlas/sprite reference whenever a new mask, supported weapon, or runtime result is accepted.
