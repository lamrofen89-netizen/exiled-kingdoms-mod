# Stage27 Cold Start — Hybrid Density / Sparse Glow

Date: 2026-12-01
Branch: weapon-enchantment-fx

Tested 224 cells across dagger/staff/crossbow/battleaxe with alpha>8, component min 3, Stage23 adaptive settings.
Mean metrics per cell:
- Uniform 8%: 31,354 alpha sum / 520 pixels alpha>8
- Uniform 12%: 37,268 / 592
- Hybrid 50%: 36,696 / 586
- Hybrid 65%: 36,941 / 589
- Hybrid 80%: 35,926 / 574
- Sparse glow-only: 10,071 / 302

8% uniform is ~16% lower density than 12%. Hybrid 50 and 65 are nearly identical; 80% broad-zone bias lowers density modestly. Glow-only fallback is too weak at current parameters as a standalone sparse-mask replacement; possible underlay only. No strategy accepted. Keep uniform 12% baseline and hybrid 50/65 candidates.

Stage27 ZIP CRC PASS; SHA-256 d8caa5e88022f35b15f19019423b00e3446e84c762bc1fbc0e4377bef50097db.
No runtime/Java/Smali/APK/in-game changes or tests.


## Stage28 follow-up correction
Stage28 re-sliced source atlases using verified 140px cells (9 columns x 11 rows for standard weapon atlases; crossbow 4x5). Stage27 script declared reversed row/column dimensions; Stage28 aggregate metrics are not strict continuation. Stage28 tests amplitude 0.75/1.00/1.25 and minimum anchors 3/5/8 on 227 cells. See `STAGE28_AMPLITUDE_MIN_ANCHORS_2026-12-01.md`. No runtime integration.
