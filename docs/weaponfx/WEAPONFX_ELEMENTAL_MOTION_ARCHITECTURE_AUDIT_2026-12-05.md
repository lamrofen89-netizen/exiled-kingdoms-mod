# WeaponFX elemental motion architecture audit — 2026-12-05

## Source and scope

- Inspected user-provided `EK ENB 3.0_src.zip`.
- SHA-256: `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`.
- ZIP entries: 5,063; Smali files: 4,836; Python ZIP CRC check: PASS.
- This is a source-level audit only. No Smali files were modified, no APK was built, and no device test was performed.

## Verified existing motion components

### `WeaponFXParticleMotion`

Exact methods:
- `horizontal(String, int, float): float`
- `vertical(String, int, float): float`

Both methods use `WeaponFXMath.sin(float)` with particle-index/time phases. They apply weapon-key-specific amplitude adjustments for `shortbow` and `battleaxe`. They do not accept a damage/element ID and do not implement separate Cold/Shock/Toxic/Death/Spirit motion laws.

### `WeaponFXMotionProfile`

Exact method:
- `scale(String, int): float`

It combines weapon-key hash, process session seed and channel number to return deterministic per-weapon/per-particle multipliers. Existing renderer uses channel -1 for global angular speed and channels 0–3 for particle phase, X, Y and size. It logs at most one sample per weapon/channel family.

This component provides deterministic variation, not element-specific physics or a particle lifecycle.

### `WeaponFXGenericLayerRenderer`

The current renderer:
- Resolves a WFXM mask and samples up to 108 points.
- Uses one elapsed-time source.
- Reads the game effect animation at `GameAssets.s[12]`, documented in source diagnostics as `fire_small`.
- Computes a shared angular phase and calls the generic `horizontal()` / `vertical()` motion methods for every sampled particle.
- Its entry point does not accept a DamageType or elemental profile argument.

Therefore, changing the motion helper alone cannot activate other elements. The renderer currently lacks both an element/profile input and an element-specific effect-region selection.

### Damage type contract

The current archive's `Damage$DamageType` enum order is verified:
- 0 Normal
- 1 Fire
- 2 Cold
- 3 Shock
- 4 Death
- 5 Toxic
- 6 Spirit

`Damage.a(String)` maps the compact damage tokens: f→Fire, c→Cold, s→Shock, d→Death, t→Toxic, sp/p→Spirit; unknown/empty→Normal. This mapping is authoritative for damage classification. UI icon names are not WeaponFX animation asset names.

## Architectural conclusion

Keep the existing deterministic variation generator. Add an element-motion layer that selects a distinct motion law while continuing to use `WeaponFXMotionProfile.scale()` as the per-weapon/per-particle variation source.

The next integration must solve two separate contracts:
1. Pass a verified element ID/profile into the generic renderer from the weapon's actual primary/secondary damage classification. Do not infer the profile from sprite color or a weapon name.
2. Select a corresponding effect source/region for that profile. Do not continue drawing `fire_small` for every element.

Fire's currently working dedicated runtime and confirmed Longbow path must remain unchanged during this work.

## Proposed motion families (design targets, not implemented)

- Fire: existing established behavior; preserve unchanged.
- Cold: restrained crystal drift/rotation, short sliding fragments and occasional outward chips; no continuous upward flame-like rise.
- Shock: sparse high-acceleration impulses, abrupt direction changes, branching arc events and quiet gaps.
- Toxic: slow buoyant drift, expansion, curl and gradual dispersion.
- Death: intermittent inward pull/return motion with unstable short outward releases and fading wisps.
- Spirit: smooth orbital/elliptical arcs, phase offsets and gentle luminous pulses.

These are design specifications only. No production formulas or runtime profiles have been committed.

## Next implementation sequence

1. Trace the exact WeaponStats primary/secondary damage classification at the generic renderer call site.
2. Design a minimal profile input that preserves existing renderer callers (compatibility wrapper or a separate overload).
3. Add element-specific motion sampling in a new helper, reusing `WeaponFXMotionProfile` for deterministic variation.
4. Add per-element effect-source resolution independently of motion selection.
5. Python-simulate the motion laws on the user's supplied pixel-art weapon reference; compare motion character and silhouette readability against the existing Fire.
6. Only then prepare a narrow Smali integration patch and run static register/label/invoke validation.

## Validation boundary

- ZIP integrity and source inspection: PASS.
- Element enum/token mapping: verified from current Smali.
- Motion helper semantics: verified from current Smali.
- New elemental motion implementation: NOT implemented.
- Smali assembly, DEX/APK build, install and device test: NOT performed.


## Follow-up source trace — WeaponStats to render hook

- `CharacterSheet.L(): WeaponStats` returns `hardcoded_weapon` when non-null; otherwise it delegates to `CharacterInventory.j()`.
- `CharacterInventory.j()` reads `slot_mainhand`; when positive, it resolves the Item through `Rules.c(itemId)` and returns that Item's `weaponStats`. Thus this accessor is specifically the active mainhand weapon stats source, with a hardcoded-weapon override.
- `WeaponFXLayerProbe.inspect(Character,Batch,TextureRegion,int,float,float,float,float)` is called from two render-loop sites in `Character.smali`. It validates the player's `CharacterSheet.A()` mainhand sprite key and resolves the exact AnimationSet/WFXM asset for the current spriteIndex slot. It then calls GenericLayerRenderer with geometry only; no WeaponStats or damage type is passed.
- The current `WeaponEnchantmentFXSmaliRuntime.draw()` independently calls `CharacterSheet.L()`, reads primary `damageType`, and falls back to secondary only when `has_secondary_damage` is true and `secondary_Damage > 0`. It currently accepts Fire only. This confirms the classification source is available without editing the original Character render loop.
- Design implication: extend the dedicated Probe with a backwards-compatible route to an overload/helper that receives both primary and valid secondary damage types. Do not collapse a mixed-damage weapon into one arbitrary type. The exact visual policy for simultaneous primary+secondary effects remains an open design decision; source inspection alone does not determine whether both overlays should be rendered concurrently or prioritized.
- No source modifications or runtime tests in this follow-up.


## Pixel atlas loader and asset lifecycle audit — 2026-12-05

### Source findings

- `GameAssets.b()` is the main asset initialization routine. It loads textures using `Gdx.files.internal(path)`, then constructs `Texture(FileHandle)`; examples include `data/sprites/white_dot.png` and other `data/...png` paths.
- `GameAssets.c()` is the disposal routine. It disposes owned textures and then clears/reinitializes asset structures. The new WeaponFX atlas must have a separate owner and must not reuse/overwrite the shared `GameAssets.c` texture field.
- The supplied baseline archive contains Smali source but not the packaged game assets, so the exact APK decoded-project asset placement still needs confirmation during integration. The proposed internal path is `data/weaponfx/particles_pixel.png`, consistent with the game's internal asset convention.

### Loader candidate

- Added `WeaponFXPixelParticleAssets.java` as an isolated LibGDX texture owner.
- Loads the 256x256 RGBA atlas from `data/weaponfx/particles_pixel.png`, uses Nearest filtering, and creates 13 TextureRegions in Runtime v2 region-ID order.
- Validates every region rectangle against texture dimensions; exposes `getRegions()`; supports idempotent `load()` and `dispose()`.
- Atlas and `particles_pixel.txt` manifest are included in `WeaponFX_PixelAtlasLoader_v1.zip`.
- Java compilation and lifecycle/region test with minimal LibGDX API stubs: PASS.

### Integration constraints and next step

- Call `load()` only on the LibGDX render thread and only after `Gdx.files` is initialized.
- Call `dispose()` from the game's asset disposal lifecycle. The precise hook is not guessed or patched yet.
- Do not alter the original `GameAssets` asset fields, Fire runtime, Longbow path, or Character render loop.
- Next source-audit task: trace the exact caller(s) of `GameAssets.b()` and `GameAssets.c()`, identify a safe helper hook point, then implement guarded Cold-only drawing through `WeaponFXLayerProbe`.
- No Smali changes, APK build, install or device test in this checkpoint.


## Exact atlas lifecycle callsite trace — 2026-12-05 (continued)

Python scan of the current baseline found the following exact call graph:

- `net/fdgames/ek/ExiledKingdoms.c()V`: after `Assets.l()`, calls `GameAssets.b()V` at line 897. This method is the initial initialization path after game-world loading.
- `net/fdgames/ek/ExiledKingdoms.dispose()V`: calls `GameAssets.c()V` at line 1156.
- `e/a/b/e.resume()V`: calls `GameAssets.b()V` at line 3724 when the main menu resumes.

Recommended hook placement (not applied):

1. Call `WeaponFXPixelParticleAssets.load()Z` immediately after the initial `GameAssets.b()V` call.
2. Call the same idempotent `load()Z` immediately after the main-menu resume `GameAssets.b()V` call.
3. Call `WeaponFXPixelParticleAssets.dispose()V` immediately after `GameAssets.c()V` in app disposal.

The boolean result must not abort startup: the atlas is an optional mod asset and the loader fails soft if Gdx/files are not ready, the file is absent, texture creation fails, or dimensions are not exactly 256x256. Repeated resume reuses the already-owned texture. All calls must run on the LibGDX render thread.

A hardened candidate was prepared as `WeaponFX_PixelAtlasLifecycle_v2.zip` (SHA-256 `a65da38ff56f717587f622562b8d4d34b7c49ba546a8ace85d347abf07f42271`). It contains the loader, 256x256 atlas, manifest, and stub-based lifecycle tests. Java compile and tests PASS.

No Smali hooks have been applied and no DEX/APK has been built. The available environment currently lacks d8, smali, and apktool executables. Next work is to prepare and validate the minimal lifecycle Smali hooks, then wire Cold-only rendering through the existing Probe seam. Preserve Fire and Longbow paths.
