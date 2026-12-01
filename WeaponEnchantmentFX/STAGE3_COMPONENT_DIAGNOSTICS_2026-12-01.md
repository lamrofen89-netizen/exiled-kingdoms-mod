# Procedural Weapon FX — Stage 3 component/color diagnostics
Date: 2026-12-01
Branch: weapon-enchantment-fx

## Scope and method
All 193 composite mainhand/offhand atlases from user-provided sprites.zip were processed using the 140×140 grid hypothesis. Each occupied cell was segmented into connected components at alpha>=1. Component features include area, local bounding box, mean RGB, mean/median luminance, mean alpha, and near-black/low-luminance pixel fractions. Contact sheets boost RGB brightness 5x for diagnostic visibility.

## Batch results
- Atlases processed: 193
- Occupied frames/cells: 11,873
- Connected components recorded: 33,246
- Frames containing both at least one component with mean luminance <=8 and one component with mean luminance >8, each area>=3: 8,695 (73.23%)

This is a promising cue: in many visible frames, a near-black detached component appears below/offset from the brighter weapon pixels and may represent cast shadow. However, black/very dark weapon materials can share these features. **No classifier or mask has been accepted.**

## Tools
Added `python/analyze_weapon_components.py`. Usage:
```bash
python analyze_weapon_components.py sprites.zip --out stage3_out --boost 5
python analyze_weapon_components.py sprites.zip --out stage3_out --names dagger axe hammer staff wand
```
Outputs per atlas: enhanced contact sheet, JSON component report, CSV component table. Dependencies: Pillow, NumPy, SciPy.

## Local diagnostic package
`ProceduralWeaponFX_Stage3_ComponentDiagnostics.zip` contains analyzer, aggregate JSON/CSV and enhanced contact sheets for six representative weapons. Original sprites are not included.

## Conclusion / next
Stage 3 supports investigating separated near-black components as shadow candidates, but RGB alone is insufficient. Next: component ID overlays; spatial offset/shape features; temporal cross-frame comparison; manually review false-positive risk for dark/black weapons. Keep the goal as whole weapon silhouette separated from shadow; blade/handle semantics remain deferred. v1.6.2 untouched; no runtime/Smali/Java changes.
