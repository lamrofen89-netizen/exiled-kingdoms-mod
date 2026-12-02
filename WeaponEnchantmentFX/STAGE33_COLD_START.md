# Stage33 Cold Start — Resume from completed mask research
Date: 2026-12-02
Branch: weapon-enchantment-fx

## Purpose
Correct the continuation point after reviewing the existing WeaponEnchantmentFX history. Do not repeat atlas slicing, alpha-threshold experiments, mask/component separation, or the Stage17–29 visual research unless a concrete defect is found.

## Source-reviewed project state
- Stage29 (`STAGE29_COLD_START.md`) is the latest detailed visual-model record available in the branch. It documents the real dagger atlas sweep: 69 occupied cells, 25 variants, 1,725 renders; alpha threshold >8 and component minimum 3; multiple density/height/glow sweeps. It explicitly concludes that density improvements did not solve the flame-shape problem and no variant was accepted.
- Stage30 (`STAGE30_COLD_START.md`) records the user's decision to stop flame-shape/brightness research and attempt early runtime integration. The audited `WeaponEnchantmentFX_AnimatedGlow_v1.6.2_patch.zip` is not install-ready due to packed Batch color/register corruption, unsafe color restoration, and missing exception-safe restoration.
- Stage30's first runtime prototype is deliberately narrow: `fire_small` only, no glow, master switch OFF by default, explicit test switch, low-volume logging. Hook only after exact method/signature verification. Test OFF/ON, idle/movement, and all 8 facings. Add glow only after the base effect is proven.
- Stage31 records the later visual direction: mask-driven elemental pixels constrained to weapon silhouette; tiers 0/+1/+6; five elements (fire, lightning, poison, ice, shadow); preserve original sprite.
- Stage31's statement that weapon sprites/masks were unavailable was true for that earlier workspace state. The user has now uploaded `sprites(1).zip`, but this does not authorize repeating completed prior mask research.

## Current decision
Runtime-first integration remains the next implementation milestone. The mask-driven generator is the intended visual architecture, but do not restart the already completed mask research. Reconcile the Stage30 runtime-first path with Stage31 mask-driven output at implementation time: first prove the runtime draw bridge and actor attachment with the smallest safe test, then feed it mask-derived pixels/contour data. Do not reintroduce the old free-standing flame as the final visual.

## Immediate blocker
The current authoritative `EK ENB 3.0_src.zip` Smali baseline is not present in the active workspace for this continuation. Stage30 explicitly requires it before regenerating hooks. The sprite archive alone is insufficient to verify the exact Character draw method, bridge signatures, register budgets, or current runtime classes.

## Required next input
Obtain the current authoritative Smali source archive (or the exact current versions of:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXSmaliRuntime.smali`
- `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali`
- the target Character draw method source).

Then:
1. Audit the current bridge and renderer against Stage30 findings.
2. Verify exact hook descriptor and callsite in the supplied Smali.
3. Implement a minimal, reversible runtime proof with switch OFF by default and bounded logging.
4. Use Python for structural validation and register/descriptor checks.
5. Produce a patch ZIP containing only changed/new files.
6. Do not claim assembly, APK build, install, or in-game validation unless actually performed.

## Explicitly not next
- No new 140x140 atlas-grid discovery.
- No repeated alpha threshold/component/shadow study.
- No re-running Stage29 dagger sweeps.
- No speculative flamberge identification.
- No visual glow tuning before runtime draw/placement is proven.

## No claims
This stage is a source-based handoff correction and implementation plan only. No Smali was modified, assembled, built, installed, or tested in-game in this stage.
