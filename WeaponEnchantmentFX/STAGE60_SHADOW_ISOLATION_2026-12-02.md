# Stage60 — Shadow-isolated weapon mask (2026-12-02)

## Root cause
Runtime UV after Stage58 selects atlas frame 9 (row 1, column 0):
`U=0.0..0.11111111`, `V=0.090909086..0.18181817`.

The neutral source cell in `male_mainhand_zweihander.png` contains 243 alpha-positive pixels. Connected-component/RGB inspection:
- 102 pixels in a mixed-color main weapon component;
- 20 pixels in a mixed-color guard/hilt component;
- 121 pixels in a separate fully black component, the baked-in weapon shadow.

The previous alpha-only WFXM therefore emitted particles on both weapon and shadow.

## Stage60 patch
Local patch: `WeaponFX_Stage60_ShadowIsolatedMask.zip`.

Files:
- `assets/weaponfx/male_mainhand_zweihander.wfxm`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali` (diagnostic text only)
- `README_STAGE60.md`

Mask generation uses 8-neighbour connected components per 140x140 atlas cell. Components that are at least 90% pure black RGB (0,0,0) have their pure-black pixels excluded. Mixed-color components are retained, including dark weapon details. Frame 9 changes from 243 to 122 points; the 121-pixel shadow component is removed.

WFXM v1 layout is unchanged: 99 frames, 2450 bytes/frame, total 242562 bytes. Binary SHA-256:
`376027899a93b49129a83c089221c81c105bb34dbbba1c4f96420d389f28e1d5`.

The renderer's effect selection was already index 12 (`fire_small`) in Stage59; only stale diagnostic strings claiming index 22 are corrected here.

## Validation
- Source atlas dimensions/grid verified (1260x1540 RGBA, 9x11 cells, 140x140).
- All 99 packed frames decoded and point counts matched generated masks.
- Alpha-only total 9730; filtered total 5979.
- Frame 9: 243 -> 122 points.
- ZIP CRC PASS.
- No Smali assembly, APK build, or Stage60 device test has been performed.

## Install
Replace the WFXM asset and renderer at the exact paths listed above. Keep the Stage58 UV-row mapping fix installed. Renderer is based on Stage59 and retains `fire_small` selection and Stage57 diagnostic overlay.

## Next
Test the same weapon pose/direction. Confirm particles no longer appear on the baked shadow. If a residual offset remains on the blade itself, investigate the remaining local-coordinate transform separately; do not reintroduce alpha-only shadow pixels.
