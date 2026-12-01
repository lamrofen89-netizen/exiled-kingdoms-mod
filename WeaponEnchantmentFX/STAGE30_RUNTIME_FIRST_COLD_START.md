# Stage30 Runtime-first Cold Start
Date: 2026-12-01
Branch: weapon-enchantment-fx

## Goal
User decided to stop spending time on offline flame geometry until runtime feasibility is proven. First target is visible Fire overlay in-game, even if rough.

## Current baseline
Uploaded `EK ENB 3.0_src.zip` inspected with Python (5,035 ZIP entries).
- Existing hook in `Character.a(Batch)` at method tail.
- Existing runtime helper and settings/logger classes present.
- Player-only gate.
- Master toggle defaults OFF; Fire toggle ON.
- Primary Fire and secondary Fire classification.
- Core `fire_small`: GameAssets.s[12].
- Glow `fire_medium`: GameAssets.s[14].
- Settings checkbox wiring found in `smali/e/a/d/k1.smali`.

## Patch prepared
`WeaponEnchantmentFX_Stage30_FireOnly_RuntimeFix_v0.1.zip`
Only changed file: `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXSmaliRuntime.smali`.
- Active glow removed from first test path (core fire only).
- Dormant glow method's X/packed-color register collision corrected; best-effort color restoration added.
- Follow-up Python review corrected coordinate arithmetic to use low locals.
- No other Smali files changed.

ZIP CRC PASS. SHA-256 `a553619df105360bb291539c898b45a484aca873fa53edbf4c6b7a4b664d1a9b`.

## Static checks
Python structural checks pass for glow removal, Fire index, Player/master gates, secondary Fire route, packed-color capture, and low-local coordinate arithmetic.

## Not verified
No Smali assembly, APK build, install, or in-game test. Actor-relative placement is not yet a true weapon transform.

## Next
Build in the user's Apktool M toolchain. Test hero with Fire weapon: master OFF/ON, idle, movement, 8 facings. Capture screenshots and `WeaponEnchantmentFX_log.txt`. Add glow only after the core overlay is proven.
