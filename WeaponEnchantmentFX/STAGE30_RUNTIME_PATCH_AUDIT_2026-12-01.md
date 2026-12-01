# Stage30 — Runtime Prototype Readiness Audit
Date: 2026-12-01
Branch: `weapon-enchantment-fx`

## Decision
Pause offline flame-geometry research and prioritize a real in-game proof. The currently available local `WeaponEnchantmentFX_AnimatedGlow_v1.6.2_patch.zip` is **not safe to install as-is**. Static review found a severe drawGlow coordinate/color-state bug. No current Smali baseline archive is available in this workspace, so the Character hook cannot be regenerated or assembled against the authoritative source here.

## Artifact reviewed
- `WeaponEnchantmentFX_AnimatedGlow_v1.6.2_patch.zip`
- ZIP CRC: PASS
- Entries: 2 (`WeaponEnchantmentFXSmaliRuntime.smali`, `README_v1.6.txt`)
- README says source-reviewed only and not Smali-assembled, APK-built, or game-tested.

## Findings
### Critical: drawGlow X coordinate is overwritten by packed Batch color
In `drawGlow`, code computes `v14` as glow X, then calls `Batch.getPackedColor()` and stores packed color into `v14`. Subsequent Batch.draw uses `v14` as X, so glow is positioned using packed-color float instead of computed coordinate. It can be far from actor or off-screen.

### Critical: Batch color restoration is incorrect
Packed color is stored in `v14`, but `v14` is reused as X. Final `Batch.setColor(F)` restores using overwritten value, potentially leaking altered Batch color state.

### High: drawGlow lacks exception-safe color restoration
Unlike the main fire draw block, drawGlow does not protect color mutation/draw/restore with exception-safe restoration.

### Hook/placement limitation
Hook draft inserts at end of `Character.a(Batch)` after Batch color restore and calls helper with actor anchor/scale. Overlay is actor-relative, not weapon-transform-relative. Hand/weapon attachment and facing calibration remain unverified. Exact hook cannot be regenerated without current baseline.

### Runtime test gate
Runtime helper is master-disabled by default; a test needs master enabled. Fire is separately gated. Logging exists in helper, but hook/settings integration is unavailable locally for verification.

## Recommended next tranche
1. Obtain current authoritative Smali baseline.
2. Fix and simplify bridge; first prototype uses only `fire_small`, no glow.
3. Add explicit test ON switch and low-volume logging.
4. Insert hook at verified tail of `Character.a(Batch)` using Python structural checks.
5. Assemble/build in user’s verified Apktool M environment; no build-success claim until verified.
6. In-game first test: Fire weapon on hero, master OFF/ON, idle, walk, all eight facings. Record screenshots/log.
7. Add glow only after core draw succeeds; calibrate anchor separately.

## Not done
No Smali baseline available locally. No Smali assembly, DEX conversion, APK build, install, or in-game test. No runtime patch produced. Native fire textures unchanged.

Conclusion: the first integration test should use the existing loaded `fire_small` animation and a minimal actor-relative overlay. Geometry research is secondary until render viability is proven.
