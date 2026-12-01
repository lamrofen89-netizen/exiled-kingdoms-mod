# Stage30 Cold Start — Runtime-first integration pivot
Date: 2026-12-01
Branch: weapon-enchantment-fx

## User decision
Pause flame-shape/brightness research. Try an early in-game integration now, then improve visuals after proving the FX renders.

## Current local artifact audit
Reviewed `WeaponEnchantmentFX_AnimatedGlow_v1.6.2_patch.zip` (CRC PASS, 2 files). Not install-ready. Static review found:
- Packed Batch color overwrites computed glow X, then packed-color float is passed as draw X.
- Color restoration uses overwritten register, so Batch color state may leak.
- drawGlow lacks exception-safe color restoration.
The artifact README explicitly says source-reviewed only, not assembled/build/game-tested.

## Integration plan
1. Obtain current authoritative Smali baseline.
2. Fix/simplify bridge; first prototype uses only `fire_small`, no glow.
3. Keep master OFF by default, add explicit test switch and low-volume log.
4. Hook end of `Character.a(Batch)` only after verifying exact method/signature.
5. Python structural validation, assemble/build in verified toolchain.
6. Test hero Fire weapon: toggle off/on, idle, movement, 8 facings. Confirm overlay visible and actor-relative.
7. Add glow only after core is proven. Calibrate attachment; current actor-relative placement is not a weapon transform.

## Blocker
Current Smali baseline archive is not present in active workspace. No hook patch can responsibly be regenerated or assembled until it is available.

## No claims
No Smali assembly, DEX conversion, APK build, installation, or game test performed. Native fire textures unchanged. Stage29 geometry research preserved but not priority.
