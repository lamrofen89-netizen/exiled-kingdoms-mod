# WeaponFX Stage 8 — exact TextureRegion-to-mask mapping (2026-12-03)

## Accepted source
- `EK ENB 3.0_src.zip`
- SHA-256: `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`
- Source archive: 5,046 entries.

## Findings from source
### 1. Runtime asset is a real Texture, not a pre-split atlas region
`AnimationSet.<init>(String)` loads `data/sprites/{name}.png` through `Assets.j(String)`. `Assets.j` returns the Texture from the game's AssetManager. The constructor then builds TextureRegions from that texture.

### 2. Composite grid dimensions
The inspected male mainhand composite images are 1260×1540 RGBA. With the game's 140×140 region size, the source grid is exactly 9 columns × 11 rows (99 cells). The generated `composite_uv_cell_map.csv` enumerates all cell pixel bounds and normalized UV bounds.

### 3. TextureRegion source coordinates are explicit
In bundled `TextureRegion.setRegion(IIII)`:
- `u = x / textureWidth`
- `v = y / textureHeight`
- `u2 = (x + width) / textureWidth`
- `v2 = (y + height) / textureHeight`
- stored region width/height are absolute values.

Therefore a runtime mapper can recover the source rectangle from the live region:
- `left = min(u,u2) * textureWidth`
- `top = min(v,v2) * textureHeight`
- `width = abs(u2-u) * textureWidth`
- `height = abs(v2-v) * textureHeight`

Round to nearest integer as LibGDX does. Then compute cell column/row by dividing the recovered source origin by 140, after verifying the dimensions are 140×140.

### 4. Important flipped-region trap
`TextureRegion.getRegionX()` returns `u * textureWidth`, not the minimum of the two U endpoints. When the source width is negative, it returns the right edge of the source cell. Do not use `getRegionX()` as the cell's left coordinate for flipped regions.
Use `min(u,u2)` and separately detect horizontal mirroring from `u > u2`. Apply the same rule to V if vertical flipping is ever used.

### 5. AnimationSet has multiple frame-construction paths
- Private `AnimationSet.b(Texture;...)` builds 8-frame directional animations from 140×140 regions. For this path, the horizontal source rectangle is the same physical cell at x=280..420 (column 2), with negative source width for the flipped variant. The row changes according to `frameInfo.row`.
- Public static `AnimationSet.a(Texture;IIIII...)` builds horizontal frame sequences using caller-supplied frame count, row and frame dimensions. It is used by other animation states and can select other columns.
- Consequently, there is no safe single hard-coded cell sequence for all actor states. The current live TextureRegion is the authoritative source of the selected cell and flip state.

The generated `animationset_b_path_frame_map.csv` records the eight-region sequences for the five SpriteFacing values (U, RU, R, RD, D) based on the constructor's `frameInfo` transitions. It describes only the private `b()` path, not every animation state.

## Runtime mapper contract
For the existing post-draw hook, the future helper should:
1. Read the TextureRegion's live U, V, U2, V2 values and its Texture dimensions.
2. Recover the physical source rectangle with min/max endpoints.
3. Validate 140×140 dimensions and 140-pixel grid alignment.
4. Derive row/column from the physical source rectangle.
5. Preserve flipX/flipY from endpoint ordering.
6. Select the corresponding per-cell weapon mask and mirror it as required.
7. Map local mask coordinates into the exact Batch destination rectangle already passed by the hook.

Do not key a mask by spriteIndex alone. Sprite index identifies the asset layer; live UVs identify the actual animation cell.

## Artifacts
- `composite_uv_cell_map.csv`: all 99 cell bounds and normalized UVs.
- `animationset_b_path_frame_map.csv`: directional 8-region sequence for the private AnimationSet.b path.
- `weaponfx_stage7_axe_grid.png`: 9×11 source-grid diagnostic for the axe sheet.

## Limitations
- Source audit and offline coordinate derivation only.
- No live runtime UV trace was captured in this stage.
- Vertical texture-origin behavior still needs one controlled runtime diagnostic, although the constructor's source y argument and normalized V endpoints are explicit.
- No Smali/Java changes, DEX/APK build or device tests.

## Next concrete action
Add a temporary, low-volume diagnostic to the existing WeaponFX probe (or use an existing diagnostic build) to log asset ID, texture width/height, U/V/U2/V2, recovered pixel rectangle, flip flags and destination x/y/w/h for a few frames across idle, walk and attack. Compare these logs to the offline 9×11 grid. Only then implement the multi-cell mask cache. Keep diagnostics gated and removable; do not add a per-frame log flood.
