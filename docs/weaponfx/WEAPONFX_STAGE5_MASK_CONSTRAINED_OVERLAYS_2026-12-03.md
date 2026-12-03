# WeaponFX Universal Pipeline — Stage 5: mask-constrained overlays
Date: 2026-12-03

## Goal
Compare a weapon-silhouette-constrained color/effect treatment against the earlier PCA-aligned aura prototypes. This stage is offline Python experimentation only.

## Inputs and selection
- `composite.zip`: six male mainhand sheets: longsword, zweihander, axe, staff, hammer, dagger.
- `effects.zip`: 48 effect strips, 12 frames each.
- For each weapon, selected the frame with the largest count of pixels with alpha > 16.
- Extracted a source-alpha mask and excluded only detached pixels with mean RGB <= 8 for this prototype. This removes the pure-black detached shadow component observed in these six selected frames. It is a provisional mask cleanup heuristic, not a universal production rule.
- The six source frames are tiny in their 140x140 game cells (weapon bbox roughly 20–48 px wide), so the review sheet crops to the silhouette and enlarges with nearest-neighbor sampling.

## Overlay method
- Candidate source strips: Fire `fire_medium`, Cold `blizzard`, Shock `1shock`, Toxic `gas_weak`, Death `gas_death`, Spirit `fire_medium_purple`.
- The source strip's selected frame is used as an alpha/activity field.
- A restrained element-color glaze is applied to weapon pixels only, modulated by source frame alpha.
- A separate soft ring is generated from a dilated/blurred weapon mask. This aura is kept outside the weapon silhouette.
- Core tint and external aura are separate layers. This avoids treating a diffuse world-space cloud as if it were the weapon geometry.

## Results / interpretation
- The mask-constrained core preserves the weapon silhouette and makes the element color track the weapon instead of placing a large cloud behind it.
- Fire, Shock and Spirit remain the clearest candidates for recognizable persistent/periodic accents.
- Toxic's green identity is visible, but should remain a narrow edge/wisp treatment.
- Cold remains a weak direct source: `blizzard` is an area/weather texture. The blue profile tint is only a placeholder treatment and does not make `blizzard` a suitable weapon particle source.
- Death remains low-contrast in the source strip. A grey-violet tint helps readability but is a design override, not a discovered in-game Death particle.
- Staff and axe geometry expose a limitation: a single connected bounding-box placement is not enough for branched/complex silhouettes. Future masks should support per-component or per-segment anchors.
- Current representative pose selection is max alpha occupancy, not a verified idle/equip state. Weapon sprites still include some source material shading; only detached near-black components were filtered.
- This is not a final texture, shader, or runtime algorithm. No Smali/APK changes, build, or device tests.

## Generated files
- `elemental_mask_clipped_zoom.png`: cropped/enlarged comparison, six weapons × original + six profiles.
- `elemental_mask_clipped_contact.png`: full-frame comparison.
- `*_zweihander_maskclip.gif`: six 12-frame diagnostics.
- `weapon_mask_geometry.csv`: selected frame, silhouette bbox, mask pixel count.
- `profile_frame_selection.csv`: selected effect frame and alpha coverage.

## Next step
Do not add these color glazes directly to runtime. First create geometry profiles with component/segment anchors for sword, axe, staff and hammer. For Cold and Death, search for smaller/local source sprites or design new particle primitives from scratch while retaining the actual game palette as reference. Then test particles distributed along the weapon centerline and clipped to the silhouette, with a separately controlled edge aura.
