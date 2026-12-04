# WeaponFX — runtime asset mapping and resolver audit (2026-12-04)

## Exact source inputs

- Smali baseline: uploaded `EK ENB 3.0_src.zip`
- SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`
- Composite source: `composite.zip`
- SHA-256: `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`
- WFXM batch: `WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip`
- SHA-256: `c25e8aaee1f832c63aab05426febb1e845fa9b0ec33f12974e150f6d2f5430d6`

All three ZIP inputs passed CRC/integrity checks in the working session.

## 1. Complete EWW-to-composite filename mapping

The 161 WFXM manifest entries were cross-checked against the actual PNG members in `composite.zip`, not inferred from naming convention alone.

Results:
- 161/161 exact basename matches exist in the composite archive.
- 139 source atlases are 1260×1540 and use 9×11 cells of 140×140.
- 22 source atlases are 560×700 and use 4×5 cells of 140×140.
- All 161 actual PNG dimensions match the grid recorded in the WFXM manifest.
- 19 of the 9×11 Shortbow-like/base atlases have a separate same-stem `_ranged` composite PNG; the WFXM manifest includes the 4×5 ranged entries separately.
- No unresolved filename or dimension mismatch was found.

Runtime path mapping is therefore exact for the batch:
`output/composite_<basename>.png` → `data/sprites/composite/<basename>.png` → `assets/weaponfx/<basename>.wfxm`.

This validates the filename and atlas-layout mapping for the 161 generated sheets. It does NOT prove that every sheet is reachable from current player equipment/rules or that every effect is visually approved in-game.

## 2. Offhand path is now source-confirmed

In the exact uploaded Smali baseline:

- `CharacterSheet.A()Ljava/lang/String;` returns `mainhand_` + `CharacterInventory.k()`.
- `CharacterSheet.F()Ljava/lang/String;` reads `CharacterInventory.o()`, returns `offhand_` + sprite ID, and returns an empty string when mainhand WeaponStats is absent or two-handed.
- `Player.W()V` obtains both identifiers and adds the offhand composite through `GameAssets.b()` before the head layer; it adds the mainhand composite after the head layer.
- Both layers are placed into `Character.spriteIndex` and drawn by the existing Character sprite loop. The existing post-draw hook receives the current list index, TextureRegion, and exact destination rectangle.

Thus the same post-draw hook can distinguish the hand by comparing the current spriteIndex slot against a side-specific resolved composite resource. No second Character draw hook is required. Offhand must still be a distinct asset key/profile; do not reuse mainhand masks merely because some source alpha images are identical.

## 3. Important GameAssets.b(String) behavior

`GameAssets.b(String)` scans `AnimationLoader.a` for an existing AnimationSet name. If absent, it checks `data/sprites/<name>.png`, constructs and appends an AnimationSet, but returns `-1` on that first lazy-load path.

Consequences:
- It is not a pure lookup.
- Calling it inside a per-frame resolver can trigger lazy asset construction and return `-1` even though the resource exists.
- A generic resolver should scan the already-populated `AnimationLoader.a` by `AnimationSet.name` without creating assets, then compare the resolved index to the current `Character.spriteIndex` entry.
- Keep asset creation in the game's existing Player.W path; the FX probe should only observe the live draw.

## 4. Frame mapper contract

The current mask caches derive row/column from normalized UV using grid dimensions, but do not expose UV flip flags and do not validate the live texture's physical dimensions.

New mapper requirements:
1. Read `TextureRegion.getTexture()`, then texture width/height.
2. Accept only the known layouts: 1260×1540 (9×11) or 560×700 (4×5).
3. Verify region width/height are exactly 140×140.
4. Read U/V/U2/V2; derive the physical cell from `min(U,U2)` and `min(V,V2)`.
5. Recover column/row using the known grid dimensions and round-to-nearest; reject non-grid-aligned values.
6. Return frame index plus `flipX=(U>U2)` and `flipY=(V>V2)`.
7. Keep destination width/height signs independent from UV flip flags. Apply each transform exactly once.

The renderer must apply the UV orientation to local mask coordinates while retaining the signed destination rectangle. The dynamic-light centroid path must use the same transformed coordinates or remain disabled for the new generic branch until updated.

## 5. Resolver contract

The resolver should receive Character, current spriteIndex slot, and live TextureRegion. It should:
- Verify Player and valid spriteIndex bounds.
- Obtain both `CharacterSheet.A()` and `CharacterSheet.F()`.
- Obtain actor gender via the existing `Character.j0()`.
- Build candidate composite keys:
  - `composite/<gender>_<mainhand-or-offhand>_<spriteId>`
- Resolve candidates by scanning `AnimationLoader.a` names without side effects.
- Compare the resolved animation index to the actual current `spriteIndex.get(slot)`.
- Select WFXM by the exact matching equipment key and atlas layout.
- Preserve the existing dedicated Shortbow branch and accepted Zweihander behavior until the generic renderer passes separate regression tests.

## 6. Implementation boundary

No Smali, Java, WFXM assets, or APK files were modified in this audit. No APK was assembled, installed, or device-tested.

Next implementation:
- Add a small pure `WeaponFXFrameMapper` helper that returns a packed frame/flip descriptor and has no asset-loading side effects.
- Add a pure `WeaponFXAssetResolver` that scans already-loaded AnimationSet entries.
- Unit-test the mapper logic against all 161 manifest layouts and synthetic flipped UVs.
- Only then wire generic mainhand dispatch into the existing Probe. Add offhand after mainhand regression is clean.
- Keep the Stage18B Shortbow path and its A>=32 assets isolated until the EWW A>=56 Shortbow candidates are explicitly compared.

## Validation summary

| Check | Result |
|---|---:|
| WFXM manifest entries | 161 |
| Exact composite basename matches | 161/161 |
| 9×11 source dimensions | 139/139 |
| 4×5 source dimensions | 22/22 |
| Dimension/grid mismatches | 0 |
| Offhand getter and Player.W insertion | Confirmed in exact Smali |
| Resolver side-effect risk in GameAssets.b | Confirmed |
| Smali edits / APK build / device test | Not performed |
