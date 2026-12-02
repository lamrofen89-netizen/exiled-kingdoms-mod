# Stage35 Cold Start — Weapon composite layer and animation pipeline verified
Date: 2026-12-02
Branch: weapon-enchantment-fx

## Source archives inspected
### Smali
- File: `EK ENB 3.0_src.zip`
- Size: 5,749,276 bytes
- SHA-256: `0938556013632406b9ca66dd15e068f34baa935f51a947274223c2a3a3a10177`
- ZIP integrity: PASS
- This is the actual archive attached in the dialogue. It differs from the previously remembered `94fb95d6...` baseline; do not claim the two are identical.

### Sprite archive
- File: `sprites(1).zip`
- Size: 132,307,319 bytes
- SHA-256: `6a8855598f0c4dff1a7d1e9b2525da70d13a603be90b3650033eb179aaed4bc6`

## Critical correction to Stage34
Stage34 incorrectly concluded that the weapon was not in the character composite. That conclusion was premature. Actual source inspection proves that the weapon is an explicit composite layer. Do not continue investigating a hypothetical separate weapon renderer unless new evidence contradicts this verified path.

## Verified player composite assembly
Source: `smali/net/fdgames/GameEntities/Final/Player.smali`, method `W()V`.

The method assembles `Character.spriteIndex` from item sprite names returned by CharacterSheet:
- `CharacterSheet.i()`: clothing sprite name (default `clothes`).
- `CharacterSheet.A()`: main-hand sprite name, built as `mainhand_` + inventory main-hand item's `Item.sprite`.
- `CharacterSheet.F()`: off-hand sprite name, built as `offhand_` + inventory off-hand item's `Item.sprite`; it returns empty for a two-handed main-hand weapon.
- `CharacterSheet.x()`: head sprite name, built as `head_` + head item's sprite (default `head`).

In Player.W(), composite resources are added in this order when present:
1. clothes/body layer
2. off-hand layer
3. head layer
4. main-hand layer

The off-hand and main-hand layers are skipped when ActorState is `f`. Optional layers mean the main-hand layer's array index is dynamic; never hardcode it as a fixed index.

## Verified animation and drawing pipeline
Source: `smali/net/fdgames/GameEntities/Character.smali`.

- `Character.a(Batch)` begins by calling `MapActor.z()` to obtain the current TextureRegion layers.
- `Character.z() -> Array<TextureRegion>` rebuilds the shared `GameAssets.a` region list from `Character.spriteIndex`.
- For each spriteIndex entry, it calls `GameAssets.a(index) -> AnimationSet`.
- It selects the animation with `AnimationSet.a(ActorState, Facing)`.
- It obtains the current frame with `Animation.getKeyFrame(MapActor.B())`.
- It appends each selected TextureRegion to the output list.
- Character.a(Batch) iterates those regions and draws each at the same actor base coordinates and same `Character.size` scale, using each region's own width/height.
- Thus the main-hand weapon has the same current ActorState, Facing, animation clock and base draw transform as the character composite. The weapon region is a real independently selected TextureRegion, not a guessed hand offset.

## Verified atlas geometry
Sprite archive contains weapon composite atlases such as:
- `sprites/composite/male_mainhand_longswordfr.png`
- `sprites/composite/female_mainhand_longswordfr.png`
- `sprites/composite/male_mainhand_longsword.png`
- `sprites/composite/male_offhand_swordbl.png`

Sample dimensions for the above weapon atlases: 1260 x 1540 px.
AnimationSet Smali constructs TextureRegions with width/height 0x8c = 140 px.
Therefore the atlas grid is 9 columns x 11 rows, with 140 x 140 cells.
The source AnimationSet defines state/facing frame selection and mirroring; do not invent a separate frame map or assume all rows are ordinary sequential frames.

For male main-hand longsword sample:
- Every cell in rows 1–5 has nonzero alpha across 9 columns.
- Rows 6–11 have shorter frame sequences, with transparent cells where no frame exists.
- Per-frame alpha silhouettes vary with pose, so mask extraction must be per actual atlas cell, not a single static sword silhouette reused for every direction/pose.


## Additional verified details from the draw-loop and AnimationSet audit

### Exact layer draw location
- In `Character.a(Batch)`, the shared `GameAssets.a` TextureRegion list is iterated at lines 4945–5031.
- The current region is held in `v1`.
- Its draw transform is computed immediately before `Batch.draw(region, x, y, width, height)`:
  - x = `MapSprite.v() + Character.A0()`
  - y = `MapSprite.w() - 8 * Character.size`
  - width = `region.getRegionWidth() * Character.size`
  - height = `region.getRegionHeight() * Character.size`
- The most reliable surgical insertion candidate is immediately after this per-layer `Batch.draw`, guarded so it runs only for the current main-hand region. This makes the overlay share the exact same transform as the equipped weapon and avoids the actor-anchor approximation.
- Do not use a fixed layer index. Determine the main-hand resource ID from `CharacterSheet.A()` and match it against the parallel `Character.spriteIndex` list; then use the corresponding region in `GameAssets.a`. Confirm array/list APIs and null cases before writing Smali.

### Optional ranged atlas
- `AnimationSet.<init>(String)` always loads the base texture using `Assets.j(name)`.
- It checks whether `data/sprites/<name>_ranged.png` exists. If present, it loads `texture_ranged`.
- For ActorState `l`, the animation is built from `texture_ranged` when available; otherwise it falls back to the base texture.
- Other states use the base texture in the inspected constructor paths.
- Therefore the mask/overlay source must account for the actual texture used by the current frame, including the optional `_ranged` atlas. Do not assume one base atlas covers every weapon pose.

## Implications for WeaponEnchantmentFX
1. The preferred source for the live weapon mask is the actual current main-hand TextureRegion already selected by the game's animation pipeline.
2. Avoid estimating a grip point or translating the weapon from the actor center. The region already has the correct actor-relative position and dimensions when drawn.
3. Main-hand layer index is dynamic because clothes/off-hand/head may be absent. Identify the main-hand spriteIndex by matching the equipped item sprite name/resource ID, not by a fixed list position.
4. Candidate integration: in the existing Character draw hook, pass the current main-hand TextureRegion (or its atlas/frame metadata) to a helper and render the mask-clipped elemental overlay using the same x/y/width/height transform as that layer. Verify ordering so the overlay sits on the weapon without obscuring it.
5. The existing hook at the end of Character.a(Batch) is already present. Do not add a duplicate hook. A helper may need to render at the point where the main-hand layer is drawn if overlay must be interleaved exactly with the weapon layer. Compare two options before patching:
   - draw an overlay immediately after the main-hand TextureRegion in the existing layer loop;
   - capture the main-hand region/transform and draw an overlay later, ensuring no later layer covers it.
6. This supports all five planned elements: Fire, Lightning, Poison, Ice, Shadow. The same mask/frame pipeline can be shared; only palette and procedural pattern differ.
7. Tier target remains: base = sparse interior pixels; +1 = restrained contour; +6 = stronger contour and sparse bright accents. Preserve original weapon readability.

## Existing WeaponFX code status
- Existing Character hook is already present in `Character.a(Batch)`.
- Existing runtime is still Fire-only diagnostic scaffolding and draws at actor-relative coordinates.
- `ProceduralFireRuntime` does not yet consume the current weapon TextureRegion or its alpha mask.
- Master toggle defaults OFF; keep it OFF by default.
- Logging path: `Download/Log_ek/WeaponEnchantmentFX_log.txt`.

## Next concrete work
1. Inspect `Character.a(Batch)` loop around the TextureRegion draw to determine exact safe insertion point and register availability.
2. Confirm how to identify the main-hand entry from `spriteIndex` and how `GameAssets.b("composite/" + mainhandName)` maps to its index.
3. Inspect atlas pixel orientation and alpha channel in Python; define a frame-mask extraction/cache strategy keyed by sprite resource + frame region.
4. Prototype one actual equipped weapon atlas (start with male/female longsword) and verify mask overlay on several ActorState/Facing frames.
5. Only then implement a minimal helper class and a surgical hook. Use Python for Smali generation/validation.
6. Keep patches limited to changed/new files. Do not build/test APK unless actually done.

## No claims
This stage is static Smali and sprite-atlas inspection only. No Smali modification, assembly, DEX conversion, APK build, install, or in-game test was performed.
