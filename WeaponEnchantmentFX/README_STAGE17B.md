# Stage 17B — Real Sprite Flame Test

Research package demonstrates procedural flame on a real weapon sprite frame extracted from the provided sprites.zip.

- Source: female_mainhand_axe atlas, row 2 / col 3, 140x140 RGBA.
- Mask: alpha threshold 8, largest connected component (77 pixels).
- Generator: weapon_fire_mask_generator_stage17_v2.py.
- Outputs: 12-frame RGBA overlay strip, overlay GIF, composited zoom GIF/contact sheet, mask.

Run:
```bash
python weapon_fire_mask_generator_stage17_v2.py real_axe_raw_frame_2_3.png --out test --height 24 --spread 7
```

Visual R&D only. Flame direction is screen-up, not weapon-axis aware. No runtime/game integration or APK testing.
