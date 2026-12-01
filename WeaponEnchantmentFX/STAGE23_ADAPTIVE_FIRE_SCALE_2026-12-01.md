# Stage23 — Adaptive flame scale by weapon mask area (2026-12-01)

## Goal
Stage22 showed broad coverage, but sparse weapons such as daggers and small battleaxe poses received the same flame height/spread as large masks. Stage23 tests mask-area-aware flame parameters offline.

## Formula tested
For retained mask area A after alpha threshold 8 and connected-component minimum 3:
- Height: clamp(8 + 1.25*sqrt(A), 8, 30) pixels
- Spread: clamp(1 + 0.35*sqrt(A), 2, 8)
- Intensity: clamp(0.72 + 0.18*sqrt(A/250), 0.72, 0.90)
- Anchor count remains 12% of mask pixels (minimum 3, maximum 55).
- Flame direction remains screen-up; PCA axis affects anchor spread only.

Compared with Stage22 fixed parameters (height 22, spread 5, intensity 0.9), adaptive parameters visibly reduce the effect on sparse masks and increase it on larger masks. This improves proportionality but is **not accepted as a final aesthetic setting**: dagger flames may become too small, while staff/battleaxe large masks can produce dense fire. Further tuning must consider semantic weapon regions, not area alone.

## Coverage
- Dagger: 69 occupied slots; retained area min/median/max 11/30/44.
- Greatstaff: 69; 69/252/390.
- Crossbow: 20; 75/167/254.
- Battleaxe: 69; 6/143/261.
- Total: 227 occupied cells.

## Runtime status
Offline diagnostic only. No chronology verified, no runtime frame index or draw transform, no Java/Smali hook, APK build/install, or in-game test. Native fire textures untouched.

## Decision
Adaptive scale is a useful candidate control. Keep fixed and adaptive modes available for later visual tuning; do not integrate yet. Next priority remains obtaining current Smali source and locating actor/weapon frame selection and draw transforms.
