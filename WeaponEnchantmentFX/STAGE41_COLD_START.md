# Stage41 Cold Start — Main-hand layer identity verified
Date: 2026-12-02
Branch: weapon-enchantment-fx

## Current source baseline
- Archive: `/mnt/data/EK ENB 3.0_src.zip`
- Size: 5,749,276 bytes
- SHA-256: `0938556013632406b9ca66dd15e068f34baa935f51a947274223c2a3a3a10177`
- ZIP integrity previously verified.
- Sprite control sample: `male_mainhand_zweihander.png` supplied in conversation.
- Do not silently substitute `male_mainhand_zweihanderrd1.png`: that atlas is aura/element-colored and is not the neutral test sample.

## Important verified rendering details

### Character draw loop
File: `smali/net/fdgames/GameEntities/Character.smali`
Method: `a(Lcom/badlogic/gdx/graphics/g2d/Batch;)V`
- Method starts at source line 4790.
- It invokes `MapActor.z()` before drawing.
- It iterates `GameAssets.a` at lines 4945–5031.
- The current `TextureRegion` is held in `v1`.
- Normal draw transform is computed in `v2..v5` and passed to `Batch.draw(region,x,y,width,height)` at line 5029.
- Mirrored draw branch uses a negative width and is drawn at line 5170.
- Existing WeaponFX hook remains at lines 5195–5218 and currently uses actor anchor. Do not add a duplicate end-of-method hook.
- To overlay only the weapon, a new helper should be called immediately after the appropriate per-layer draw call, in both normal and mirrored branches, with the exact region and transform.

### Critical Player.z override
File: `smali/net/fdgames/GameEntities/Final/Player.smali`
- `Player.W()` constructs `Character.spriteIndex` as ordered asset IDs.
- The list order is: clothes/body, optional off-hand, head, optional main-hand.
- Main-hand ID is resolved from `CharacterSheet.A()`, which returns `mainhand_` + equipped item's sprite key.
- Off-hand is resolved from `CharacterSheet.F()`; it returns empty for a two-handed main-hand weapon.
- `Player.z()` overrides the inherited `MapActor.z()`.
- It iterates `spriteIndex` in order, resolves each ID with `GameAssets.a(I) -> AnimationSet`, selects current state/facing animation, calls `getKeyFrame(MapActor.B())`, and appends the resulting TextureRegion to `GameAssets.a`.
- Therefore the index in the rendered `GameAssets.a` list corresponds to the same index in `Character.spriteIndex` for Player. This is the verified basis for identifying the main-hand layer dynamically; never hardcode its list index.
- This is specific to Player's override. NPCs have their own construction path and must not be assumed identical.

### Exact main-hand ID resolution
- `CharacterSheet.A()Ljava/lang/String;` returns empty if there is no equipped main-hand WeaponStats or sprite key.
- Otherwise it returns `mainhand_` + `CharacterInventory.k()`.
- `Player.W()` combines this with `j0()` (gender prefix) and `composite/` to resolve the AnimationSet asset ID through `GameAssets.b(String)`.
- The same exact resolution should be reused by the FX helper and compared against `Character.spriteIndex[index]`.

## Current FX implementation status
- Existing runtime class: `WeaponEnchantmentFXSmaliRuntime`.
- It is Fire-only diagnostic scaffolding, checks weapon damage type, then calls `ProceduralFireRuntime.draw(Batch,scale,actorX,actorY)`.
- That renderer is still actor-anchor based and must not be mistaken for the final weapon-bound implementation.
- Master toggle remains OFF by default.
- Existing Fire prototype must not be allowed to render simultaneously with the new weapon-bound layer renderer.

## Target visual behaviour
Five elements:
1. Fire — stronger moving embers, hot cores, short trails.
2. Lightning — current restrained density and fast broken arcs.
3. Poison — current restrained density and slow nodes/veins.
4. Ice — stronger icy-white flashes and crystalline accents.
5. Shadow — stronger deep-violet moving particles and pulses.

Particles must move continuously even while the hero is idle. Particle time must be independent of actor movement and animation clock. On frame/facing changes, particles should map to corresponding normalized weapon-mask coordinates rather than reset or teleport.

Tier design:
- Base: sparse moving interior particles.
- +1: restrained contour and slightly increased activity.
- +6: stronger contour, more particles, brighter accents.
Keep original sprite readable and exclude atlas shadow from the effect mask.

## Immediate implementation plan
1. Add a loop index in Character.a(Batch) and pass it with the current region/transform to a helper after each draw in both normal and mirrored branches.
2. Helper checks Player only, obtains expected main-hand asset ID from CharacterSheet.A() + gender prefix, resolves it via GameAssets.b(String), and compares with Character.spriteIndex[index].
3. Log one-time positive/negative detection and current region UV/size to `WeaponEnchantmentFX_log.txt`.
4. First patch is a safe layer-identification diagnostic. Then add mask-clipped particles for the neutral `male_mainhand_zweihander.png` sample. Do not claim visible particle rendering until the mask/UV mapping and overlay path are implemented.
5. Ensure the old actor-anchor Fire renderer is disabled when the new layer renderer is active.
6. Build a ZIP with only changed/new Smali and required generated mask assets. No full project archive.

## Validation status
- Static Smali inspection only.
- No Smali modification, assembly, DEX conversion, APK build, install, or in-game test has been performed in this stage.
