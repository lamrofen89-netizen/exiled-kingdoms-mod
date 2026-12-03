# WeaponFX Stage 7 — runtime weapon draw contract audit (2026-12-03)

## Scope
Static audit of the accepted `EK ENB 3.0_src.zip` Smali source. This stage traces the existing weapon sprite draw path and the current WeaponFX hook. It does not change code.

## Confirmed draw path
1. `Player.smali` builds the player's composite sprite index list from the equipment sheet identifiers. For mainhand, the asset key is formed as `composite/{gender}_mainhand_{spriteId}` and resolved through `GameAssets.b(String)`; the resulting integer index is added to `Character.spriteIndex`.
2. `Character.smali` method `a(Batch)` iterates the global `GameAssets.a` TextureRegion collection. For each region it calculates a draw rectangle and calls `Batch.draw(TextureRegion, x, y, width, height)`.
3. Immediately after the weapon region draw, the existing hook calls `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, spriteIndex, x, y, width, height)`.
4. `WeaponFXLayerProbe.inspect` currently gates to Player + male + `mainhand_zweihander`, checks that the current spriteIndex entry equals the resolved `composite/male_mainhand_zweihander` asset index, then invokes `WeaponFXLayerRenderer.draw(Batch, TextureRegion, x, y, width, height)`.
5. The hook therefore already receives the actual per-frame TextureRegion and the exact destination rectangle used for the base weapon draw. This is a verified screen/world-batch draw contract, not an estimated position from the character center.

## What this enables
- The draw rectangle provides the placement and scale for a mask overlay in the same coordinate system as the weapon sprite.
- The TextureRegion provides current atlas UVs, so a runtime profile can select the corresponding animation frame rather than assuming a single static pose.
- The sprite index and equipment identifier provide a reliable gate for choosing a per-weapon profile.
- Segment masks can be sampled in local 140×140 frame coordinates and mapped into the draw rectangle, subject to correct UV/frame mapping and vertical orientation validation.

## Critical unknowns before implementation
1. Exact mapping between each composite atlas TextureRegion's UVs and the 9×11 source-frame index must be verified against runtime UV logs or a controlled test.
2. Direction/mirroring behavior: determine whether the TextureRegion itself is flipped or whether the renderer selects mirrored atlas frames. Do not assume one.
3. Draw rectangle coordinate orientation and sprite-local origin need validation with the existing `FXGEOM` diagnostics.
4. The global `GameAssets.a` collection order and `GameAssets.b(String)` index contract should be verified before relying on any numeric index outside the current lookup.
5. The current mask cache is still hard-coded to `weaponfx/male_mainhand_zweihander.wfxm`; it is not yet a multi-weapon or per-frame profile loader.

## Architectural decision
Do not add a separate hook per weapon. Keep the existing single post-draw hook and generalize the helper layer:
- resolve current equipment sprite ID;
- resolve current TextureRegion frame/UV;
- choose profile by sprite ID + gender;
- map local mask/segment coordinates into the actual draw rectangle;
- draw overlay;
- preserve the existing PointLight lifecycle cleanup behavior.

Keep the Smali patch minimal: only the existing hook call site should need to remain in the original renderer if the helper can do the rest.

## Source files inspected
- `net/fdgames/GameEntities/Final/Player.smali`
- `net/fdgames/GameEntities/Character.smali`
- `net/fdgames/assets/GameAssets.smali`
- `net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali`
- `net/fdgames/mod/weaponfx/runtime/WeaponFXMaskCache.smali`

## Validation status
Static source audit only. No Smali edits, DEX build, APK build, or device test.

## Next concrete action
Inspect `GameAssets.b(String)`, atlas/TextureRegion creation and existing `FXGEOM` logs. Establish exact UV-to-frame mapping and flip behavior, then extend the mask format to hold per-frame masks and segment profiles. Do not generalize runtime rendering until those two mappings are proven.


## Addendum — flip behavior verified
- `AnimationSet` creates the directional TextureRegions from `frameInfo`; the `flipped` flag changes the sign of the source-region width passed to the `TextureRegion(Texture,x,y,width,height)` constructor.
- The bundled LibGDX `TextureRegion.setRegion(int,int,int,int)` converts the signed width into UV endpoints, while storing absolute region width. Therefore the horizontal flip is encoded in the UV ordering (`u2 < u` for negative width), not by changing the destination draw rectangle.
- Runtime mask sampling must respect UV direction. A local mask cannot be mapped by frame index alone; it must also account for the actual region U/V endpoints.
- The remaining uncertainty is which exact source cell each directional TextureRegion selects, plus any vertical row/origin convention. Flip itself is no longer an unknown.
