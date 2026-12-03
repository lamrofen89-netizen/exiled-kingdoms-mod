# WeaponFX Universal Pipeline — Stage 3: Effects and Projectile Audit
Date: 2026-12-03

## Sources
- `effects.zip`, SHA-256: `67b681a134abf35a6bb44158bece4617111ce906c700936371b69867a5721df9`, ZIP CRC PASS, 58 entries.
- `rules.zip`: `weapons.txt`, `offhand_weapons.txt`, `items.txt`, `map_effects.txt`.

## 1. Effects strips
- 48 PNGs in `effects/`.
- Every image is RGBA 1680×140, 12 horizontal frames of 140×140.
- Total indexed frames: 576.
- No `.atlas` files are present. `projectiles.pack` is a separate LibGDX-style region descriptor, not an `.atlas` file.

### Direct references in map_effects.txt
- Fire: `fire_1`, `fire_2`, `fire_3`, `fire_small`, `fire_small_2`, `fire_medium`.
- Toxic: `gas_2`, `gas_weak`, `gas`, plus `effect1`–`effect4` in toxic-damage rows.
- Death: `gas_death`.
- Cold: `blizzard`.
- Shock: `beam` (row `beam_red`, damage type `s`); `beam_blue` has no damage type in its row.
- Spirit-tagged: `fire_medium_purple` is used by `flames_faith_weak1..3` with damage type `sp`.
- Utility/other: `smoke`, `glowing_ashes`, `gate`, `effect5`–`effect14`, `resist`, `shield`.

Exact data caveat: these are the names and damage-type values in `map_effects.txt`; visual resemblance does not prove a weapon-overlay role.

### Not directly named by map_effects.txt
`1shock`, `2shock`, `bloodlust`, `damage`, `effect15`, `evasion`, `fire_medium_blue`, `fog_death`, `gas_3`, `halo`, `ripple-water`, `sacred_fire`, `shock`, `slowed`, `stunned`.
This does not prove they are unused; they may be referenced by status/equipment rendering or code.

## 2. Projectile pages and pack mismatch
- Five PNG pages exist: `projectiles.png`, `projectiles1.png` … `projectiles4.png`; each is 1024×128 RGBA.
- `projectiles.pack` has 73 region entries in five page sections: 18 + 18 + 18 + 18 + 1.
- The first four declarations name `projectiles.png` through `projectiles3.png`.
- The fifth section declares `projectiles.png` again and contains only `arrow5` (`xy=1,1`, `size=48,48`).
- Given the page order and existence of `projectiles4.png`, the last declaration likely intended `projectiles4.png`. This is an inference, not confirmed metadata.
- The fifth PNG visibly contains a full projectile row, but the pack has no region declarations for most of that page. Resolve this mismatch before implementing a generic loader or relying on all region names.
- Pack declares RGBA8888, Nearest/Nearest, repeat none. Coordinates use the LibGDX bottom-left convention; Pillow crops require Y conversion.

## 3. Weapon rules linkage
- `weapons.txt`: 1,217 rows; `offhand_weapons.txt`: 136 rows; `map_effects.txt`: 65 rows.
- Projectile sprite IDs include `b_magic`, `arrow1`–`arrow5`, `fire1`, `death1`, `w_magic`, `ice1`, `ion`, `ion_single`, `lightning`, `acid1`, `black_magic`, `g_magic`, `r_magic`, `dagger1`.
- `proc_type` values include `stun`, `emp`, `paralysis`, `slow`. These are proc categories, not element identifiers.
- Weapon rules separately store `damage_type`, `secondary type`, and `proc_type`; do not conflate them.
- Abbreviations seen in weapon rules: `f`, `s`, `c`, `d`, `t`, `p`. Verify their mapping through the actual parser before assigning all six names.

## 4. WeaponFX implications
- Candidate small/local overlays for controlled tests: `fire_small`, `fire_small_2`, `fire_medium`, `fire_medium_blue`, `fire_medium_purple`, `glowing_ashes`, `shock`, `1shock`, `2shock`.
- Large-area effects (`blizzard`, `gas_*`, `gas_death`, `gate`, `smoke`, `effect*`) should not automatically be transplanted onto a weapon; their scale and anchor may be world-space.
- Projectile sprites are projectile visuals, not blade overlays. Treat them as a separate rendering class.
- Keep source alpha as the authoritative silhouette. Shadow-filtered/core masks remain experimental pending visual review.

## 5. Next steps
1. Trace weapon damage abbreviations and projectile sprite IDs through the parser/runtime.
2. Resolve the fifth projectile-page metadata mismatch.
3. Build per-frame alpha bounds/centroids for the candidate effects and test one fire, cold, shock, toxic and Spirit overlay on representative weapon masks.
4. Verify Death and Spirit mappings through runtime code; do not infer them from colors or filenames.

## Generated local artifacts
- `effects_576_frame_index.csv`
- `projectile_regions_pack_audit.csv`
- `weapons_visual_links.csv`, `offhand_weapons_visual_links.csv`
- `projectile_pages_full.png`, `projectile_regions_contact.png`
- Full local bundle: `WEAPONFX_Stage3_Effects_Projectiles_Audit.zip`
