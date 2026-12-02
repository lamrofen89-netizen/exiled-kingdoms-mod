# Stage36 Cold Start — First real-weapon mask and elemental overlay prototype
Date: 2026-12-02
Branch: weapon-enchantment-fx

## Sources inspected
- Smali archive: `EK ENB 3.0_src.zip`
- Smali SHA-256: `0938556013632406b9ca66dd15e068f34baa935f51a947274223c2a3a3a10177`
- Sprite archive: `sprites(1).zip`
- Sprite archive size: 132,307,319 bytes
- Target atlas: `sprites/composite/female_mainhand_longswordfr.png`
- Atlas dimensions: 1260×1540 RGBA; 9×11 cells of 140×140 px.

## First real mask extraction
- Used atlas cell (row 0, column 0), corresponding to the first atlas cell, as a diagnostic sample.
- Pixel threshold: alpha > 16 and max(R,G,B) > 8.
- This extracts the blue weapon pixels and excludes the separate black shadow pixels in this specific `longswordfr` atlas.
- Extracted mask contains 83 pixels.
- The original sprite and shadow were left unchanged in the preview; element overlays are separate composited layers.
- This RGB condition is currently validated only for this blue-tinted `longswordfr` atlas. It is NOT a generic weapon/shadow classifier and must not be blindly applied to neutral, grayscale, or differently colored weapons.

## First elemental visual prototype
Preview file generated in the conversation:
- `WeaponFX_Stage36_ElementalMask_Contact.png`
- Contact sheet includes Fire, Lightning, Poison, Ice, Shadow.
- Rows represent base, +1 and +6.
- Base: sparse pixels inside the extracted mask.
- +1: restrained one-pixel exterior contour.
- +6: stronger contour plus sparse bright interior accents.
- Pixel placement is deterministic for reproducibility.
- The result is a diagnostic contact sheet, not a final visual approval. At 140×140 cell scale the sword itself is small; inspect enlarged crops and more animation frames before deciding densities and alpha values.

## Verified animation atlas geometry
From `AnimationSet.smali`:
- Frame cell size is 0x8c = 140 px for ordinary sprites (0xc8 = 200 px for `_large`).
- The animation helper creates TextureRegions from atlas coordinates and selects frames by state/facing.
- The constructor configures multiple ActorState animation ranges; it is not safe to treat all 99 atlas cells as one simple sequential animation.
- `AnimationSet.a(ActorState, Facing)` maps Facing ordinals to SpriteFacing enum entries. Direction mirroring/mapping must be followed from the actual enum and constructor data.
- The optional `_ranged` texture path remains a separate atlas source for relevant ranged states.

## Important limitations / no premature generalization
1. The first mask uses color separation specific to this atlas. A general pipeline must inspect connected components, color/alpha distribution, and frame geometry per sprite family.
2. Do not assume a universal blue/non-black rule. For weapons whose real pixels are gray/black, separate shadow removal needs a different method.
3. Do not reuse frame 0's mask for other animation cells. Each cell has its own pose and must have its own mask.
4. The preview is not an in-game result and is not an APK patch.
5. No Smali files were changed; no DEX/APK build, install, or runtime test was performed.

## Next steps
1. Generate a full 99-cell audit for both male and female `longswordfr`: per-cell alpha count, non-black count, connected components, bounding boxes, and candidate weapon/shadow separation.
2. Decode the constructor's state/facing frame ranges and map actual frame cells for idle, movement, attack, hit, death, and ranged states.
3. Test the mask classifier against other weapon atlases, including neutral-color swords, axes, staffs, bows, and the user's previously requested flamberge candidate. No flamberge-named atlas file was found in the sprite archive.
4. Create enlarged per-frame overlays to judge pixel density and visibility.
5. Only after mask extraction works across multiple weapon families, implement runtime mask caching and the per-layer draw hook.
6. Keep the original atlas immutable and effects in a separate runtime overlay.

## Output status
- Static atlas analysis and visual prototype only.
- No Smali modification, assembly, DEX conversion, APK build, install, or in-game test.
