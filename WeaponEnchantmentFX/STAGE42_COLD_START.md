# Stage42 Cold Start — Draw-loop index safety and mirrored transform
Date: 2026-12-02
Branch: weapon-enchantment-fx

## Baseline
- Archive: EK ENB 3.0_src.zip
- SHA-256: 0938556013632406b9ca66dd15e068f34baa935f51a947274223c2a3a3a10177
- Neutral sprite control: male_mainhand_zweihander.png

## Source reinspection

### Character.a(Batch)
File: smali/net/fdgames/GameEntities/Character.smali
Method: a(Lcom/badlogic/gdx/graphics/g2d/Batch;)V
- Uses MapActor.z() to populate GameAssets.a.
- Iterates GameAssets.a with an Iterator, not a numeric index.
- Normal draw: x = MapSprite.v() + Character.A0(); y = MapSprite.w() - 8 * Character.size; width = regionWidth * size; height = regionHeight * size.
- Mirrored draw: x = MapSprite.v() + regionWidth * size + Character.A0(); y unchanged; width = -regionWidth * size; height = regionHeight * size.
- Both branches return to iterator loop label :goto_2.
- Existing end-of-method WeaponFX hook remains actor-anchor based. Do not duplicate it.

### Player.z() correction
File: smali/net/fdgames/GameEntities/Final/Player.smali
- Rebuilds GameAssets.a from Character.spriteIndex in order.
- For each spriteIndex[i], resolves AnimationSet, selects state/facing animation, gets current key frame and appends TextureRegion.
- After this composite loop, it may append one extra SlashAnimation TextureRegion when state and weapon type qualify.
- Therefore only indices 0 <= i < spriteIndex.size correspond to composite asset IDs. A trailing slash frame can exist beyond that range.
- The current two-handed neutral zweihander skips that slash append via WeaponStats.c()Z, but implementation must guard the general case.

### Main-hand ID resolution
- CharacterSheet.A() returns empty if no main-hand weapon/sprite key; otherwise it returns mainhand_ + inventory sprite key.
- Character.j0() returns male or female.
- Full asset path: composite/ + gender + _ + CharacterSheet.A().
- Resolve through GameAssets.b(String)I and compare against spriteIndex[i]. Never hardcode the layer index.

## Safe diagnostic-hook design (not yet implemented)
1. Add a dedicated numeric index to Character.a(Batch) iterator loop.
2. Increment exactly once per rendered region, in both normal and mirrored branches.
3. After Batch.draw, call a helper with Character, current TextureRegion and current layer index.
4. Helper returns unless actor is Player; checks index < spriteIndex.size; resolves expected main-hand resource ID; compares it with spriteIndex[index]; logs a one-time match with region dimensions/UV and mirrored status.
5. Diagnostic helper does not draw particles yet. Later render method receives Batch and exact draw transform.
6. Preserve Batch color state. Master toggle remains OFF. Disable old actor-anchor Fire renderer while testing the new layer path.

## Current limitations
- Static inspection only; no Smali modifications, DEX assembly, APK build/install or in-game test.
- Container has no apktool, smali executable or discoverable Smali assembler JAR.
- Do not claim a patch is ready or tested.

## Next steps
1. Implement only layer-identification diagnostic helper and draw-loop index plumbing.
2. Run static verifier for labels, register bounds, invoke descriptors and method boundaries.
3. Locate/provide a Smali assembler and assemble changed class(es).
4. Package only changed/new files.
5. After in-game layer detection confirmation, add mask-based particles and independent persistent particle clocks.
