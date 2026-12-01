# Stage26 Cold Start — Anchor Render Comparison

Date: 2026-12-01
Branch: weapon-enchantment-fx

Four real composite atlases / 224 cells were rendered with Uniform, Broad-zone, Endpoint, and Hybrid anchor selection. Alpha threshold >8; components <3 px removed; Stage23 adaptive fire scale retained; anchors 12% of mask area, clamp 3–55.

Mean metrics per cell:
- Uniform: alpha sum 37,268; 592 pixels alpha>8.
- Broad-zone: 31,552; 521 pixels; eligible region mean 55.9%.
- Endpoint: 32,103; 528 pixels; eligible region mean 65.9%.
- Hybrid: 36,941; 589 pixels.

Density metrics are proxies, not visual quality. Dagger is too sparse for robust differences; broad-zone may omit tiny parts. Staff benefits visually from focused broad zones but may omit narrow sections. Crossbow/battleaxe vary by pose. No strategy accepted; Uniform baseline, Hybrid candidate only.

ZIP: ProceduralWeaponFX_Stage26_AnchorRenderComparison.zip
CRC PASS; SHA-256 76ab354966873147e3a037aa6a059be32251033771aed435e3f71e3e9b5a58e1

No runtime/Java/Smali/APK/in-game changes or tests. Next: lower-density hybrid ratios and sparse-mask glow fallback.
