# Stage34 Cold Start — Audit of the Smali archive already attached to the dialogue
Date: 2026-12-02
Branch: weapon-enchantment-fx

## Exact source archive inspected
- Filename: `EK ENB 3.0_src.zip`
- Size: 5,749,276 bytes
- SHA-256: `0938556013632406b9ca66dd15e068f34baa935f51a947274223c2a3a3a10177`
- ZIP integrity: PASS (`testzip() == None`)
- This SHA differs from the previously remembered baseline prefix `94fb95d6...`. Treat the attached archive above as the source actually inspected in this dialogue; do not silently claim it is byte-identical to the earlier archive.

## Verified files and hashes
- `smali/net/fdgames/GameEntities/Character.smali`
  - SHA-256: `ec597d61a8792aa2a9a46337afa0465fe48df671064638c8744bca576cf745f9`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXSmaliRuntime.smali`
  - SHA-256: `05ff451394cddd7453fea4d48259deca853fcd7930d206bb390a58948ba5619f`
- `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali`
  - SHA-256: `05e29d3b9419b43d3ceb14e92af9ec2235b1ee839b41c71c30d5887c5f395115`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXSettings.smali` exists.
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXCheckBoxListener.smali` exists.
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXLog.smali` exists.

## Current Character render hook (verified)
- Exact method: `Character.a(Lcom/badlogic/gdx/graphics/g2d/Batch;)V`
- Method range in extracted source: lines 4790–5220.
- Existing WeaponEnchantmentFX hook is already present at the tail of this method, after the normal Character draw branch and before return.
- Hook checks `WeaponEnchantmentFXSmaliRuntime.masterEnabled` before calling.
- It passes Character, Batch, `Character.size`, X derived from `MapSprite.v() + Character.A0()`, Y derived from `MapSprite.w() - 8*size`, and `MapActor.stateRelativeTime`.
- Invocation uses `invoke-static/range {v8 .. v13}` matching descriptor `(Character, Batch, F, F, F, F)V`.
- This is an actor-relative anchor, not an actual weapon transform. It is not yet a blade/grip attachment point.

## Current runtime flow (verified)
- `WeaponEnchantmentFXSmaliRuntime.draw(Character, Batch, F, F, F, F)` first reads master/fire gates, rejects non-Player actors, resolves `Character.sheet`, `CharacterSheet.L()WeaponStats`, and accepts primary Fire or positive secondary Fire damage.
- For accepted Fire weapons it calls `ProceduralFireRuntime.draw(Batch, scale, x, y)` and immediately returns.
- The legacy GameAssets EffectAnimation draw code below that unconditional return is unreachable in the current method.
- `ProceduralFireRuntime` generates a 48x88 RGBA Pixmap/Texture, updates at ~25 FPS, and draws a free-standing generated flame centered on the actor-relative X/Y. It does not consume weapon silhouette masks.
- Runtime `masterEnabled` defaults false. `WeaponEnchantmentFXSettings` also initializes settings to false and persists preference `ek_weapon_fx/master_enabled`. The user-facing checkbox listener calls `setEnabled`.
- Runtime logging writes `Download/Log_ek/WeaponEnchantmentFX_log.txt`.

## Implementation implications
1. The hook and checkbox/master gate already exist in this archive. Do not add a duplicate Character hook or a second master toggle.
2. The immediate next engineering task is not atlas discovery. It is to harden and simplify the existing runtime bridge, and establish an actual weapon-relative anchor using verified draw/weapon pose data.
3. The current Fire-only classifier and actor-relative procedural flame are diagnostic scaffolding, not the target mask-driven elemental renderer.
4. Stage30's earlier audit of `AnimatedGlow v1.6.2` remains relevant to that separate artifact; do not merge its unsafe glow code into this runtime.
5. The Stage31 mask-driven visual target remains: element pixels clipped to weapon silhouette; tier 0 interior pixels, +1 subtle contour, +6 stronger contour/sparse accents; preserve original sprite.
6. Next inspect the exact weapon render/pose pipeline and its available sprite/region/rotation/offset data. Only then implement a minimal weapon-local overlay. Keep default OFF and use bounded logging.

## No claims
This is static source inspection only. No Smali modification, assembly, DEX conversion, APK build, install, or in-game test was performed.
