# WeaponEnchantmentFX — Cold Start
Date: 2026-11-30
Branch: weapon-enchantment-fx
Repository: lamrofen89-netizen/exiled-kingdoms-mod

## Goal
Create an optional graphics subsystem that makes elemental weapons visually expressive without changing combat balance or replacing original weapon sprites. Prefer Java core and narrow Smali hooks.

## User-provided source archives
- `rules(20261130-104509).zip`: `rules/items.txt` includes the damage_bonus and damage_bonus_type columns. Item records provide runtime classification candidates; use actual runtime Item fields where possible, not item IDs.
- `graphics.zip`: 348 entries, approximately 41 MB. Includes texture atlases and pack files, including `graphics/items.pack`. Confirmed elemental weapon sprite names include `axe_flames`, `club_fire`, `dirk_fire`, `dirk_ice`, `dirk_shock`, `hammer_toxic`, `hatchet_fire`, `hatchet_ice`, `longbow_shock`, and `maul_toxic`.
- `particle.zip`: contains particle configurations and textures. Runtime loader in current Smali baseline loads 14 configs from `data/particle/` with `data/particle` as texture directory: blood, flame, ice, toxic, death, healing, levelup, secret, torch, bonfire, speed, flame_aura, casting, spell. Each is wrapped in a MapParticleEffectPool.
- `sprites.zip`: 848 entries. `sprites/effects/` contains animated strips. Inspected strips are 1680×140 RGBA, 12 equal frames of 140×140. Candidate names include fire variants, shock variants, blizzard, gas/poison, glowing_ashes, beam, beam_blue.

## Runtime findings verified in Smali
- `GameAssets.b()` loads 27 effect-strip animations into `GameAssets.s`, indices 0–26: shield, stunned, slowed, damage, evasion, resist, sacred_fire, shock, halo, fire_1, fire_2, fire_3, fire_small, fire_small_2, fire_medium, gas, gas_2, gas_weak, gas_death, bloodlust, fire_medium_purple, smoke, glowing_ashes, gate, beam, beam_blue, blizzard.
- `EffectAnimation(String)` loads `data/sprites/effects/<name>.png`, splits each into 12 frames, and loops at 0.1 s/frame.
- Existing consumers `MapItem` and `MapEffect` draw these frames via Batch. The asset/animation loader is already native to the game; no custom sprite-strip parser is needed for these named effects.
- `SpriteEffect` is a transient effect object with name, x/y, creation and destruction times. The renderer draws its current frame at its x/y. Position is mutable, but the existing lifecycle is transient; do not spawn one each frame to simulate persistent weapon attachment.
- `Character.a(Batch)` draws the composite regions from `MapActor.z()` at actor-derived positions/scales. `Player.z()` appends native slash animation in specific states when mainhand exists and is not the condition excluded by WeaponStats.c(); NPC.z() does not append this player slash.
- The current Character render path does not expose a distinct weapon sprite draw/transform. Exact hand coordinates and weapon pose are not verified. Actor-relative FX are feasible, but accurate weapon-follow requires deriving/testing facing/state offsets.


## Elemental classification verified
- Item runtime fields include `damageBonusType`, `hasDamageBonus`, `weaponStats`, `procEffect`, and `hasProc`.
- WeaponStats has primary and secondary damage-type fields.
- DamageType enum values are Normal, Fire, Cold, Shock, Death, Toxic, Spirit.
- CharacterInventory mainhand slot is an item ID and Rules.c(itemID) returns the Item record. Before implementation, compare Item.damageBonusType and WeaponStats.damageType across representative weapons to select the authoritative visual classification.


## Attack-state findings
- ActorState enum includes ATTACKING, ACTING, SKILL_WHIRLWIND, SKILL_CHARGE, and FIRING.
- Player.z() appends native slash animation in ATTACKING or SKILL_CHARGE state when a mainhand weapon exists and the weapon condition is not excluded by WeaponStats.c().
- Character.p0() enters SKILL_CHARGE and resets state-relative time while playing the swing sound. Exact hit-frame trigger remains unverified.

## Plan
1. Trace elemental item fields and enum mapping.
2. Trace attack state timing and event hook candidates for swing/hit FX.
3. Determine hand/weapon coordinate offsets for each facing and draw ordering.
4. Build Java core for classification, persistent FX lifecycle, optional settings, and dedicated logging.
5. Prototype Fire as a visual-only actor-relative overlay using existing loaded strips, initially hero only.
6. Add short attack/hit bursts through existing SpriteEffect infrastructure at verified event points.
7. Add Cold, Shock, Toxic after the Fire prototype's placement and performance are tested.
8. Keep feature reversible, OFF toggle available, and no combat balance changes.

## Initial candidate assets
- Fire: `fire_small`, `fire_1`, `fire_2`, `fire_3`, `fire_medium`, `fire_medium_purple`; particle `flame.p`, `flame_aura.p`
- Cold: `blizzard`; particle `ice.p`
- Shock: `shock` strip plus source archive candidates `1shock`/ `2shock`; particle asset mapping still needs runtime verification
- Toxic: `gas`, `gas_2`, `gas_weak`, `gas_death`; particle `toxic.p`
- Others: `beam`, `beam_blue`, `glowing_ashes`, `smoke`

## Current status
Research and runtime asset-loader tracing are complete for this tranche. No WeaponEnchantmentFX code patch has been made or game-tested. Branch: `weapon-enchantment-fx`.

## Weapon elemental-data audit
- Supplied `rules/weapons.txt` codes map through the Smali parser: f Fire, s Shock, c Cold, d Death, t Toxic, p/sp Spirit; blank/unknown is Normal.
- WeaponStats.damageType is the primary elemental visual classification candidate. Item.damageBonusType is bonus elemental damage, a separate field; do not classify FX from it alone.
- Supplied archive has 119 non-normal weapon-stat records (Fire 37, Shock 26, Cold 23, Death 18, Toxic 5, Spirit 5). Version-sensitive data counts only.
- Runtime route: Character.sheet, inventory.slot_mainhand, Rules.c(int) -> Item; CharacterSheet.L() resolves hardcoded weapon stats or inventory stats.

## Rendering hook audit
- Character.a(Batch) renders the body and restores Batch color before returning. Overlay hook at the end is a candidate.
- MapSprite.v()/w() are isometric anchor coordinates; Character adds a private drawsize-based horizontal offset. The new helper cannot directly access Character private size/drawsize fields.
- Facing values: U, RU, R, RD, D, LD, L, LU. Side facings use a mirrored draw branch. Exact hand coordinates are not exposed.
- MapItem demonstrates reuse: GameAssets.s[index].animation.getKeyFrame(stateRelativeTime), then Batch draw at v()-42, w()-8. This confirms native effect-strip rendering.
- First overlay can be actor-relative placement test only. Accurate weapon attachment must be calibrated for all facings/states; do not overstate it.

## Proposed first code hook (not yet implemented)
- Inject at the very end of `Character.a(Batch)`, after Batch color restore and before return.
- Bridge contract: `WeaponEnchantmentFX.draw(Character, Batch, characterScale, horizontalCenterOffset)`; Smali can pass private Character.size and call private A0() offset directly, avoiding Java reflection.
- Initial runtime gate: hero Player only. Read hardcoded-aware stats through Character.sheet.L(), then classify by WeaponStats.damageType. No equipped weapon/normal type -> no overlay.
- Reuse GameAssets.s; Fire candidate effect-strip indices are 9–14 (fire_1/2/3, fire_small, fire_small_2, fire_medium). Use loaded animation and avoid allocations in the render loop.
- Master OFF short-circuit. Logs only for settings changes, first classification, and errors; never per-frame.
- v0 position is actor-relative and requires visual calibration across all 8 facings. Accurate weapon attachment is not yet established.


## Shader research note (2026-11-30)
- User pointed to LibGDX `ShaderProgram.java`: https://github.com/libgdx/libgdx/blob/master/gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java
- `ShaderProgram` is a GPU shader lifecycle/parameter API (compile/link, bind, uniforms, vertex attributes, matrices), not an effect/particle system itself.
- Future WeaponEnchantmentFX use cases: glow, animated pulse/intensity, color masks, fire heat-like flicker, cold tint/frost highlight, shock flicker. It modifies drawn content; it does not create particles or fire geometry by itself.
- Proposed staged roadmap: v0.1 sprite-strip overlay; v0.2 particle integration; v0.3 shader-based glow/pulse/color modulation; v0.4 hybrid.
- Shader work is explicitly deferred from the first Fire prototype. Risks to audit before use: SpriteBatch shader compatibility and state restoration, GPU/driver compatibility, shader/context loss after app resume, extra draw calls/flushes, and performance.
- Future promising combination: existing fire strip as visual base + particle movement/sparks + shader glow/pulse. Do not let this detour block current implementation.


## Implementation readiness check (2026-11-30)
Current Smali baseline `EK ENB 3.0_src(20261130-144338).zip` was re-opened and checked:
- Confirmed `Character.a(Batch)` tail: Batch color restoration precedes final return. Hook insertion there is viable.
- `Character.sheet` is public.
- `CharacterSheet.L()` is public and returns `WeaponStats` (hardcoded-aware resolution).
- `WeaponStats.damageType` is public.
- `GameAssets.s` is a public static array of `EffectAnimation`.
- `EffectAnimation.animation` is public, so direct use of loaded animation frames is feasible without asset loading or custom strip parsing.
- DamageType enum names verified in current baseline: Normal, Fire, Cold, Shock, Death, Toxic, Spirit.
- The bridge can receive `Character.size` and the private `A0()` offset from the same-class Smali hook. Java helper should not use reflection.
- No code has been added or built yet. Next tranche: inspect actor class/runtime hero gating and draw dimensions, then draft Java helper + minimal hook, review register requirements with Python, and only package after build/toolchain verification.


## Hero gate and draw-parameter audit (2026-11-30)
- `Final.Player` directly extends `Character`; an `instance-of Final.Player` gate is a verified way to exclude NPC/companion render calls while sharing the base Character render hook.
- `Character.a(Batch)` uses `.locals 14`; the hook can be appended without changing existing local count if it only uses new scratch registers after checking register pressure, or use explicit register extension and Python validation.
- Character exposes public `sheet`; MapActor exposes public `stateRelativeTime` and `facing`; these may be passed/used for frame timing and later facing-specific calibration.
- Character has private `size` and private `A0()`; a same-class Smali hook can pass these values to the bridge. Do not reflect them from Java.
- Toolchain check in this environment: `javac` exists, but `d8`, `smali`, and `apktool` are not currently on PATH. No Android/game API classpath is available from the baseline archive. Therefore Java-to-DEX build cannot be claimed yet; investigate existing migration toolchain artifacts or request the user's build environment when integration becomes ready.
- ItemManager Java migration research explicitly shows the limitation: its Java prototypes were compiled/tested with `javac`, but DEX conversion, Smali integration and APK build were not verified in that audit. Thus it is a useful source/test pattern, not a proven D8 pipeline precedent.
- First source tranche is now added under `WeaponEnchantmentFX/java-core/`: config and pure selector core plus 10-check regression test. `javac -Xlint:all` and test execution were performed in this environment: **10 PASS**.
- Runtime selection currently: Master OFF by default; Fire toggle ON; Fire selects loaded effect strip index 12 (`fire_small`); all other types return no effect pending separate strip/placement calibration.
- This core is game/LibGDX-independent and is designed to compile cleanly without game API classpath. Java-to-DEX conversion, renderer/bridge, Smali hook, APK integration and runtime tests remain unverified. Next: use the same user-side Termux/Android build environment used for Java prototypes to confirm D8 path, then implement the runtime bridge and hook.


## Runtime bridge source tranche (2026-11-30)
- Added `java-core/src/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXRuntime.java`.
- Runtime gate: master toggle, non-null actor/batch, and `actor instanceof Final.Player`; NPC/companions excluded.
- Classification reads `actor.sheet.L().damageType` (primary weapon type), maps verified enum names Normal/Fire/Cold/Shock/Death/Toxic/Spirit, then delegates to pure core.
- Draws a centered `TextureRegion` frame from loaded `GameAssets.s[effectIndex].animation.getKeyFrame(animationTime)`; caller supplies scale and anchor. Fire offsets are isolated and initially 0.
- Runtime test stubs are under Java Core `test-stubs/`; they are compile/test scaffolding and MUST NOT be included in APK/DEX.
- JDK 21 compile with test stubs: PASS; Core test 10 PASS; Runtime gate/draw geometry test 3 PASS.
- Runtime bridge source has not yet been compiled against the actual game DEX/classpath. D8, Smali hook, APK integration and in-game draw/position testing are not done. Cosmetic bridge catches Throwable to avoid propagating render errors; dedicated logging still needs implementation.
- Next: verify the exact DEX descriptor and Java-to-DEX pipeline using the user's Termux toolchain; then Python-validate minimal hook register pressure and integrate logging before patch packaging.


## Hook preflight draft
- Draft documented at `HOOK_DRAFT_2026-11-30.md`; not integrated.
- Python preflight against exact baseline confirms Character render method .locals=14, only one final return, hook scratch v0-v3 fit, and required fields/methods exist.
- Proposed descriptor: `draw(Character, Batch, float scale, float anchorX, float anchorY, float animationTime)`.
- Anchor/centered strip placement is still a visual hypothesis; no runtime validation. Smali assembler/D8 integration is pending.


## Runtime bridge audit tranche (2026-11-30, follow-up)
- Reopened local current baseline `EK ENB 3.0_src(20261130-144338).zip` and re-verified render method structure with Python: target `Character.a(Batch)`, `.locals 14`, exactly one final return.
- Confirmed `MapSprite.v()I` and `MapSprite.w()I` are public methods in MapSprite (not Character/MapActor); `Character.A0()I` and `Character.size:F` verified; `MapActor.stateRelativeTime:F` verified.
- Verified nested DamageType descriptor: `Lnet/fdgames/GameEntities/Helpers/Damage$DamageType;`. Java source import is `net.fdgames.GameEntities.Helpers.Damage.DamageType`; test stubs now model this nested class shape, correcting prior stub mismatch.
- Runtime logger source added: appends low-volume diagnostics to `Download/Log_ek/WeaponEnchantmentFX_log.txt`; classification changes and first exception only, not per-frame. Runtime bridge logs first render error once and catches it.
- Local JDK 21 compile against test-only stubs completed with `javac -Xlint:all`: Core **10 PASS**, Runtime **3 PASS**.
- This confirms source/test behavior only. Actual game DEX linkage, D8 conversion, hook assembly, APK integration and in-game visual placement remain unverified. Test stubs are excluded from any APK output.


## Java-to-DEX precedent located
- Retrieved and read repository audit `docs/audits/ITEMMANAGER_JAVA_TO_DEX_READINESS_2026-11-27.md`.
- It confirms existing Java-backed classes under `smali_classes2` and cross-dex calls from root Smali, but explicitly does **not** document the exact D8/DX conversion commands or tool versions. Thus we cannot honestly reconstruct a verified pipeline from repo docs alone.
- The audit's prescribed integration sequence is: compile only new helper classes; convert to DEX; disassemble/inspect descriptors; place only required classes in classes2; add narrow root-Smali hooks; validate and build using user Apktool M environment.
- Source-only runtime bundle created locally: `WeaponEnchantmentFX_JavaRuntime_Source_v0.1.zip` (four production Java files only; excludes tests/stubs). It is not an installable APK patch.


## Smali runtime fallback draft (2026-11-30)
- Toolchain search in current container confirmed no `d8`, `dx`, `smali`, `apktool`, or Android SDK tools. Java/Javac only. Repo ItemManager readiness audit confirms classes2 Java-backed precedents but no exact conversion command/tool version.
- To continue without claiming DEX conversion, created `WeaponEnchantmentFX/SMALI_RUNTIME_DRAFT_2026-11-30.md` and draft ZIP `WeaponEnchantmentFX_SmaliRuntime_Draft_v0.1.zip`.
- Alternative runtime helper uses direct Smali: master OFF by default, Fire sub-toggle ON, Player-only, primary DamageType ordinal 1 (Fire), existing GameAssets.s[12] fire_small animation, Batch draw. Character hook is at final return after Batch color restore and passes actor anchor/scale/time.
- Python checks: ZIP CRC PASS; hook insertion count 1; structural assertions PASS. **No Smali assembly, APK build, install or in-game test**. This remains a draft and must not be called an installable patch.
- The draft uses simple static toggles and does not yet include settings UI or the Java file logger. Actor-relative placement is not hand-calibrated.


## Draft v0.1 review correction / v0.2 (2026-11-30)
- Critical review of the exported v0.1 ZIP found a hook-placement error: it was inserted at the first `return-void` in Character.smali, which was the class initializer (`<clinit>`), not `Character.a(Batch)`. **v0.1 must not be installed.**
- Rebuilt draft v0.2 from the current baseline archive, locating the exact method by descriptor and inserting before that method's final return. Python structural checks confirm the hook occurs once in `Character.a(Batch)`, is absent from `<clinit>`, and ZIP CRC passes.
- v0.2 ZIP SHA-256: `14c37f4e2bb6a86ba49fa37066642f1c76b5a9ad0db0a46a636242dd99a8b26e`.
- v0.2 remains **not build-validated**: no Smali assembler/APK build available. Do not install yet. The earlier v0.1 artifact was invalid due to hook placement.


## Draft v0.3 correction (2026-11-30)
- Review found v0.2 had inverted null guards: it returned when valid objects were non-null. Do not install v0.2.
- v0.3 corrects seven null checks and retains the array bounds check for animation index 12.
- Python checks: guard polarity, bounds, one hook in exact Character.a(Batch) before final return, no hook in class initializer, ZIP CRC PASS.
- v0.3 SHA-256: 89c2e40bb570e01fb4e6e778975917b103f6e65f32569c0ed87b8b9738296cc3.
- Still not assembly/APK validated. Do not install v0.3.


## v0.3 review and v0.4 correction (2026-11-30)
- Further Smali opcode review found the hook call in v0.3 had six arguments using standard `invoke-static` (35c), which supports at most five argument registers. v0.3 is not installable.
- v0.4 moves the six arguments into contiguous registers v8-v13 and uses `invoke-static/range`. The target Character render method has `.locals 14`, so v8-v13 are locals and do not overlap p0/p1 (v14/v15).
- Python checks PASS: ZIP CRC, exact hook method uniqueness, no hook in class initializer, invoke-static/range argument range, target method locals count.
- v0.4 SHA-256: `64419c954c587c5b4c10fe0b47dff5d1e48c73ed031870d9cedd23e81eb39816`.
- Still not assembler or APK build validated. Do not install.


## Smali draft v0.5 register-encoding audit (2026-11-30)
- v0.4 helper used `.locals 16`, placing incoming parameters in v16-v21. Several constrained instructions referenced p-registers directly, which could exceed instruction encoding limits.
- v0.5 copies p0-p5 immediately to low locals v0-v5 using `move-object/from16` and `move/from16`. Subsequent constrained field/type/call instructions use low locals.
- Python static checks pass: ZIP CRC; copies before constrained operations; no direct high p-register references in constrained instruction families; hook still unique and uses `invoke-static/range`; enum Fire ordinal and GameAssets index guard checked.
- Draft v0.5 SHA-256: `5c06bd84947bac98c4d5338b33b4171cf9744aa8a403926b52e541195c9b9a97`.
- **Still not assembled, APK-built, or game-tested. Do not install.** Current environment lacks Smali assembler/apktool/D8.


## v0.5 defect: Batch.draw invoke encoding; v0.6 correction
- Further audit found the helper's `Batch.draw(TextureRegion,FFFF)` call used six register operands (receiver plus five arguments) with ordinary `invoke-interface`, exceeding 35c's five-register limit.
- v0.6 copies receiver and arguments into contiguous low registers v0-v5 and uses `invoke-interface/range {v0 .. v5}`.
- Python checks PASS: ZIP CRC; exactly one draw range call; no oversized ordinary invoke-interface register list; prior high-parameter checks and hook uniqueness retained.
- v0.6 SHA-256: `a408da8edf5d6abf5a0089f4a55b543826c1129cffc33cf31868a52baef7cff4`.
- **Not assembled/APK-built/game-tested; do not install.**


## Smali draft v0.7 color-state correction (2026-11-30)
- v0.7 adds exact packed Batch color preservation: read getPackedColor(), set neutral white for FX draw, then restore the packed color with setColor(float). This avoids character tinting the flame and avoids leaking render color state to subsequent draws.
- The Batch receiver is retained in v6 through the draw and restore sequence. White constant uses v14 (within 35c register limit); packed color is held in v16 and restored through low-register invoke.
- Baseline Batch API signatures verified in current source: getPackedColor()F, setColor(FFFF)V, setColor(F)V, and draw(TextureRegion;FFFF)V.
- Draft ZIP v0.7 SHA-256: a3eaf282f0130408f72a4a34efba2545b92fa961fd4f6382b8f57bf76c0a244b.
- Python checks: ZIP CRC PASS; helper label/branch references PASS; exact target hook still in Character.a(Batch); Batch color API signatures checked against baseline; color-save/white-draw/restore sequence present; range draw present; no v17 constrained operand remains.
- Static checks only. Still not Smali-assembled, APK-built, installed, or game-tested. Do not install.


## Smali draft v0.8: render exception containment + diagnostic log (2026-11-30)
- v0.8 protects the Batch color/draw/restore block with a catch-all. On failure it performs a best-effort restore of the saved packed color, logs one render error per process, and returns.
- Restoration itself has a nested catch; restoration failure is separately logged, preventing a second Batch exception from escaping that recovery path.
- New dedicated logger writes `Download/Log_ek/WeaponEnchantmentFX_log.txt`, using append mode and UTF-8. Logging failures are caught and sent to Android Log.e.
- Python checks on final v0.8 ZIP: CRC PASS; runtime helper labels resolved; register maximum v18 matches `.locals 19`; both catch ranges/handlers present; helper invocation unique.
- ZIP SHA-256: `783ced355049d19667c786f9538f293e52eb9bea8a7e3439daf966178490e5cc`.
- Static review only. Still not Smali-assembled, APK-built, installed, or game-tested. Do not install.


## Smali draft v0.9: early master-toggle gate (2026-11-30)
- The Character render hook now checks masterEnabled before calculating actor anchor/scale/time and before invoking the runtime helper. When OFF (default), it branches directly to return, reducing per-character render overhead.
- Static Python validation: ZIP CRC PASS; hook exactly once in Character.a(Batch), none in class initializer; target .locals 14; early master gate present; helper max register v18 with .locals 19; hook range call remains valid by register allocation.
- v0.9 ZIP SHA-256: `b2d81ee5411705aeeed563ce9e4fce6d33b46c90d1da55f7512ebcb83e081669`.
- Still no Smali assembly/APK build/game test. Not install-ready.


## Candidate v1.0 static audit (2026-11-30)
- v0.9 runtime and hook re-audited against baseline `EK ENB 3.0_src(20261130-144338.zip`.
- Confirmed DamageType enum order: Normal ordinal 0, Fire ordinal 1. Confirmed `GameAssets.s[12]` is `fire_small`.
- API descriptors verified: CharacterSheet.L() returns WeaponStats; WeaponStats.damageType; Enum.ordinal; Animation.getKeyFrame(F); TextureRegion width/height; Batch getPackedColor/setColor and draw signatures.
- Register checks: Character target method .locals 14; hook registers v0-v3 and v8-v13 are in bounds. Runtime helper .locals 19, highest v18. Six-argument helper invoke uses /range; Batch.draw receiver+5 args uses /range. No ordinary invoke with >5 registers found.
- ZIP CRC, labels/branch references, exact target method placement and hook uniqueness PASS.
- Candidate ZIP: `WeaponEnchantmentFX_SmaliRuntime_Candidate_v1.0.zip`; SHA-256 `e1f766b87f4ea38ba7320a2c5061c1c7b146bd4e8cb13e2467f435d36c3fa56a`.
- This is a static-audit candidate for Apktool M assembly. Still not assembled, APK-built, installed, or game-tested. Master toggle remains OFF by default.


## v1.0 Apktool M register failure / v1.1 correction (2026-11-30)
- User build with Apktool M 2.4.0-261120 failed smaling two new classes: `Invalid register: v16. Must be between v0 and v15, inclusive.`
- Root cause in runtime helper: constrained instructions (`move-result`, `move-exception`, `const/4`, `sget/sput boolean`, and one-operand logger invoke) referenced v16-v18. High registers are not valid for these formats. The logger was also flagged by the assembler; it was conservatively reduced from `.locals 7` to `.locals 6` so p0 maps to v6 and register footprint remains low.
- v1.1 fixes runtime to `.locals 16` / v0-v15 only: packed color stored in v13; catch/error temporaries in v15. Logger `.locals 6`. Python scan found no register refs >v15 in either new class; ZIP CRC PASS.
- v1.1 SHA-256 `be0cd10efbe79c2c7b99f11eff21dd76fda86142a014c71b414ecfed6f2c5b0d`.
- This is a register-corrected candidate only. Not assembled or game-tested; user should retry Apktool M and send the next build output.


## v1.1 build result / v1.2 logger parser correction (2026-11-30)
- User's Apktool M build got past runtime register validation but failed on `WeaponEnchantmentFXLog.smali` with a null-reference parser exception (`...n() on a null object reference`).
- Identified malformed try/catch structure in logger: catch labels/directive ordering and generic labels were not following baseline Smali syntax.
- v1.2 replaces only the logger with conventional `:try_start_0`, `:try_end_0`, `:catchall_0` labels and `.catchall {:try_start_0 .. :try_end_0} :catchall_0`, matching baseline syntax style. Logger uses v0-v5 only; ZIP CRC PASS.
- Candidate v1.2 SHA-256 `bcd0735fa026695280a60d9e7eabc68238852ec8bc9ac1b3ac28fc1306a9ba58`.
- No assembly/APK/game test yet. Retest v1.2 with Apktool M; do not install if build fails.


## v1.2 user build + safe-runtime smoke test PASS (2026-11-30)
- User confirms Apktool M build succeeded with v1.2 candidate. Main menu loads, existing save/game world loads, and gameplay smoke test completed successfully.
- Master toggle remains OFF by default; this test validates safe integration/loading with FX disabled. It does **not** validate active Fire rendering or visual placement.
- v1.2 candidate SHA-256: `bcd0735fa026695280a60d9e7eabc68238852ec8bc9ac1b3ac28fc1306a9ba58`.
- Next: design a controlled activation path (temporary developer toggle or proper settings UI), then test Fire FX in isolation. Keep default OFF and add no gameplay changes.


## Settings UI / persistence audit after smoke test (2026-11-30)
- User confirms v1.2 build, main menu, save load, and gameplay smoke test PASS with Master OFF.
- Existing mod camera settings pattern verified in baseline: `ZoomSettings` uses LibGDX `Gdx.app.getPreferences("ek_zoom_mod")`, AndroidPreferences `getBoolean/putBoolean/flush`, and attaches a ChangeListener to a CheckBox. This is a proven mod-side preference pattern in this source.
- Settings screen class `e.a.d.k1` contains an existing Camera Zoom checkbox row (baseline hook at lines around 1675–1687), demonstrating a practical insertion point/pattern for a separate Weapon FX checkbox without changing SettingsData.
- Recommended next design: dedicated `WeaponEnchantmentFXSettings` helper and separate preference namespace (e.g. `ek_weapon_fx`); Master toggle defaults OFF, Fire toggle defaults ON but only applies when master is enabled. Add checkbox in same settings screen with minimal injection, and persist user choice. Avoid modifying `SettingsData`.
- Before patch: inspect the full settings-row method, exact register/local pressure, layout columns, labels/localization strategy, and how the existing ZoomSettings injection was added. Then draft narrow patch and static-check with Python.


## Master Toggle UI patch v0.1 candidate (2026-11-30)
- After user-confirmed v1.2 build + menu/save/gameplay smoke PASS, created UI/persistence candidate `WeaponEnchantmentFX_MasterToggle_UI_patch_v0.1.zip`.
- New `WeaponEnchantmentFXSettings.smali`: separate Preferences namespace `ek_weapon_fx`, key `master_enabled`, default OFF; load/persist via existing Gdx.app.getPreferences / AndroidPreferences / flush pattern.
- New `WeaponEnchantmentFXCheckBoxListener.smali`: ChangeListener writes setting and updates `WeaponEnchantmentFXSmaliRuntime.masterEnabled` immediately.
- Modified `e/a/d/k1.smali`: adds a checkbox row labelled `Weapon FX` beside the existing mod Camera Zoom settings row pattern.
- Patch contains only 3 changed/new Smali files plus README. Static checks: ZIP CRC PASS; injected block register refs max v9 (constructor has .locals 10); Settings attach hook appears once. No duplicate labels in the constructor's inserted block.
- Candidate has **not** been Apktool M assembled, APK-built, installed, or tested. Apply on top of v1.2 and report build result. First test settings menu visibility, default OFF, toggle persistence, then startup/gameplay. Fire visual remains uncalibrated and is not the purpose of this patch.


## Active Fire test: diagnosis and next tranche (2026-11-30)
- User enabled Weapon FX and tested a weapon described as fire-enchanted. No effect was visible in the inventory screen; runtime effect is expected in world Character render, not Grimoire UI.
- Diagnostic v0.1 log confirms master/fire enabled and Player render hook reached. Sampled Player `CharacterSheet.L().damageType` was ordinal 0 (Normal). Some NPC records had ordinal 1 (Fire). Thus the current selector is reading the wrong classification source for the tested Player item, or the item runtime data differs from the displayed enchantment; exact cause remains unconfirmed.
- Reopened current baseline and verified direct classification diagnostic route: `CharacterSheet.inventory.slot_mainhand` -> item ID -> `Rules.c(I)` Item record. Item exposes `damageBonus`, `hasDamageBonus`, `damageBonusType`, `weaponStats`; WeaponStats exposes primary/secondary type and secondary amount. Mainhand ItemManager instance read-only lookup uses canonical slot 100; Forge level is a separate status and is not presumed to be elemental enchantment.
- New research document: `WEAPON_CLASSIFICATION_DIAGNOSTIC_2026-11-30.md`.
- Diagnostic v0.2 candidate created: logs Player-only snapshots every 30 Player hook calls, including equipped item ID/name, bonus amount/type, Item weaponStats primary/secondary, hardcoded-aware sheet resolved type, ItemManager instance ID and Forge upgrade level. Static ZIP/register checks PASS (CRC; max register v15, locals 15). Not Apktool M assembled/APK-built/game-tested.
- Candidate ZIP: `WeaponEnchantmentFX_DiagnosticLogging_patch_v0.2.zip`, SHA-256 `db8083d7a655450e799c07dd31b445724715c8b6b22398613560addfe072fb92`.
- Next: build with Apktool M, run 10–20 seconds with the tested fire-enchanted weapon equipped and FX enabled, send log. Do not alter FX classification until the runtime values confirm the source.


## Corrected weapon classifier and Fire event clue (2026-11-30)
- Reopened the exact supplied `rules(20261130-104509).zip` with Python. `weapons.txt` has primary `damage_type`, secondary numeric damage + `secondary type`, and separate `proc_type` status data. It does **not** show a third elemental damage column in this header; proc types are not tertiary damage.
- Current archive: 1,217 rows; primary elemental entries 114 (Fire 37, Shock 26, Cold 23, Death 18, Toxic 5, Spirit 5); secondary typed damage 699 (Shock 161, Cold 137, Fire 130, Death 107, Toxic 105, Spirit 59); 9 rows have both primary and secondary type. Counts version-dependent.
- Runtime parser verified: WeaponStats fields primary `damageType`, `has_secondary_damage`, `secondary_Damage`, `secondary_damageType`, and separate proc fields. Classifier must check secondary type too; primary-only selector is incomplete.
- User observation: vanilla Fire animation appears when combat log records Fire damage. Smali trace shows damage is represented by typed `Damage`/`DamageData`; GameLog formats type-specific output but does not itself spawn the visual in the inspected formatter. `Character.f(F)` is a verified flame-aura path that requests flame particle and transient `fire` SpriteEffect, but it is not yet proven to be the observed hit animation.
- Next: trace typed Fire damage event to effect creation, identify reusable native burst path, revise FX classifier, and stop noisy render-call diagnostics. Diagnostic v0.2 is not required for next step unless a concrete field ambiguity remains.


## Native hit effects and owner-follow particles (2026-11-30)
- Exact Fire hit branch verified in `Character.a(Damage, int, boolean, int)`: Fire damage type ordinal 1 selects renderer effect enum `FIRE` at the damaged actor's map coordinates. Cold uses ICE; Death uses DEATH; Toxic uses TOXIC; Shock creates named `shock` SpriteEffect (0.8 s). This explains the user's observation. This branch is a victim hit effect, not weapon-attached FX.
- Verified particle-owner attachment: renderer overload `a(MapObject, EffectType, float)` obtains the pooled effect then sets `MapPooledEffect.owner`. Renderer updates owner-bound particle positions from owner.x/y each frame. This supports a persistent actor-following aura without creating an effect every frame, but does not provide hand/weapon attachment.
- Next investigate whether Fire/FlameAura particle pool is suitable as the cosmetic persistent layer and exact call/enum mapping; keep hit bursts and persistent weapon aura separate.


## Item-level elemental bonus and mixed-element weapons (2026-11-30)
- Python audit of current `rules/items.txt` found 8 rows with `damage_bonus_type`: Lightning Dirk (Shock +3), Flaming Hatchet (Fire +2), Flaming Dirk (Fire +4), Cursed Fang (Death +4), Main Gauche of Shadows (Death +3), Tarand's Hatchet (Fire +4), Ghostfinger (Shock +5), Trollboy (Fire +2). Version-sensitive data.
- These item-level bonus fields are separate from `weapons.txt` primary and secondary damage. Runtime Item parser stores `damageBonus`, `damageBonusType`, and `hasDamageBonus`; WeaponStats independently stores primary and secondary types.
- The current weapons archive includes mixed primary+secondary pairs (examples: Nightwalker Touch Death+Cold; Death Ray Epic Death+Fire; Lightning Epic Shock+Fire; Crimson Sword Fire+Toxic; Kassian Longsword Shock+Spirit; several Spirit+Shock weapons). Thus a future resolver should collect all confirmed elemental components rather than return a single type from primary-only data.
- FX policy still needs a decision: persistent weapon aura could represent primary or a selected component; hit burst should preferably use the actual damage component/event. Do not layer multiple persistent effects until performance and readability are evaluated.


## FlameAura particle inspection (2026-11-30)
- `flame.p`: non-continuous burst, max 150 particles, 0.5–1.0 s particle life.
- `flame_aura.p`: continuous, 50–300 particles, 0.5–1.2 s life, ellipse approximately 18×48, additive blend. Existing native Arbenos Might route `Character.f(F)` uses renderer enum FLAME_AURA.
- Candidate for actor-following prototype only, hero-only first due to particle count. Evaluate performance/readability before NPC rollout. Keep native config unchanged initially.


## Particle lifecycle correction and release audit (2026-11-30)
- Reopened the exact baseline `EK ENB 3.0_src(20261130-144338).zip`. **Correction:** `GameLevelRenderer.playEffectOn(MapObject, EffectType, float)` is a stub (`return-void`) and must not be used.
- Actual owner-follow API is in `e/a/a/a.smali`: coordinate overload `a(Coords, EffectType, F)` obtains the pooled effect, sets position/duration, and adds it to active list `i`; owner overload `a(MapObject, EffectType, F)` then sets `MapPooledEffect.owner`.
- Renderer loop recalculates owner-follow position and draws. When an effect is complete, it calls `free()` and removes it from active list `i`.
- `MapPooledEffect.free()` only returns the object to its pool; it does not remove it from active list. Therefore manually calling free on a live effect is unsafe and can leave an active-list reference to a pooled/reused object.
- `MapPooledEffect.reset()` currently calls only superclass reset and does **not** clear `owner`. A patch should clear owner in reset to prevent stale owner references when pooled effects are reused.
- The renderer's existing `e()` cleanup method is special-case secret emitter cleanup, not a general persistent-FX release API. A continuous emitter must be stopped and allowed to complete through the renderer's normal lifecycle; do not directly free it while active.
- Next implementation gate: determine a safe stop/drain/reconcile lifecycle for a continuous effect, and verify enum-to-pool mapping for the chosen effect. Until that is proven, do not implement persistent particle FX.


## EffectType-to-pool mapping and lifecycle findings (2026-11-30)
Exact switch mapping from `e/a/a/a.smali` and GameAssets pool initialization, verified with Python against the current baseline:
- BLOOD -> GameAssets.d / blood.p
- HEAL -> GameAssets.i / healing.p
- LEVELUP -> GameAssets.j / levelup.p
- FIRE -> GameAssets.e / flame.p
- ICE -> GameAssets.f / ice.p
- DEATH -> GameAssets.h / death.p
- TOXIC -> GameAssets.g / toxic.p
- SECRET -> GameAssets.k / secret.p
- TORCH -> GameAssets.l / torch.p
- BONFIRE -> GameAssets.m / bonfire.p
- BONFIRE_NIGHT -> GameAssets.m / bonfire.p (same pool)
- LAMP -> GameAssets.l / torch.p (same pool)
- SPEED -> GameAssets.n / speed.p
- FLAME_AURA -> GameAssets.o / flame_aura.p
- CASTING -> GameAssets.p / casting.p
- MAGIC_DAMAGE -> GameAssets.q / spell.p

Important: FIRE is the native short flame effect pool (flame.p); FLAME_AURA is the continuous aura pool (flame_aura.p). In the coordinate obtain method, FIRE is configured continuous for that route, and the FLAME_AURA pool route is separately mapped; verify emitter config/route before using it as a persistent FX handle.

Lifecycle nuance: renderer completion handling removes active-list entry and calls free. The manager method `e()` is a narrow SECRET-emitter cleanup: it finds SECRET, disables continuous emission, shortens emitter duration, sets particle-effect duration, then calls free, but does not explicitly remove from active list. This method is not a general release API and must not be copied as-is for a weapon FX lifecycle.


## Stop/drain prototype feasibility (2026-11-30)
- The renderer's active-effect loop is confirmed: owner position is updated, ParticleEffect is drawn, then `isComplete()` is checked; completed effects are `free()`d and removed from the active array.
- This suggests a safe stop strategy: disable continuous emission and shorten emitter/effect duration, then let the renderer drain remaining particles and perform its normal free/remove. Never manually free an effect while it remains active.
- This is not yet implementation-ready: inspect the actual emitter API/config behavior for flame_aura and flame, test stop/drain semantics, and ensure the tracked handle cannot be reused from pool before helper clears it.
- `flame_aura.p` source config has emitter duration 4000 ms, count 50–300, emission 80–140, particle life 500–1200 ms; `flame.p` config duration 200–400 ms, count 0–150, particle life 500–1000 ms. Values are from supplied particle archive. Native route differs: FLAME_AURA obtains pool o without forcing continuous; FIRE obtains pool e and creates a MapLight; FIRE is not the persistent aura route.
- Recheck particle config and renderer route before selecting prototype: FLAME_AURA's native pool route is owner-capable, but it does not explicitly set continuous in the renderer switch. Do not assume it will run continuously just from its enum name.


## Exact emitter stop semantics (2026-11-30)
Current baseline LibGDX Smali confirms `ParticleEmitter.isComplete()`: it returns true only when (a) continuous is false or allowCompletion is true, (b) delay has elapsed, (c) durationTimer >= duration, and (d) activeCount == 0. Thus the safe drain condition is explicit and can be achieved without calling Pool.free manually.
- `setContinuous(false)` only flips the continuous flag; it does not immediately stop emission if durationTimer remains below duration.
- `ParticleEffect.setDuration(int)` is unsuitable as an immediate stop helper: it loops emitters, disables continuous, changes duration, resets durationTimer to 0, and thus starts a new finite emission window.
- Safe stop proposal for each emitter: set continuous=false and set durationTimer=duration (private fields; direct narrowly scoped Smali helper/hook required), then let active particles drain. Renderer sees ParticleEffect.isComplete() true only after activeCount reaches zero and will then free/remove normally.
- This is verified against the actual bundled LibGDX Smali semantics, but not yet game-tested. Need inspect emitter update around duration boundary to ensure setting timer exactly duration prevents any new particles, and ensure owner reference is cleared in pooled effect reset.
- Avoid using `allowCompletion` as a shortcut: while it is a separate flag, isComplete still checks duration timer and activeCount.


## Emitter update boundary verified (2026-11-30)
- Inspected full `ParticleEmitter.update(float)` in bundled Smali. Once `durationTimer >= duration`, with `continuous=false`, update skips emission and particle addition; existing active particles still update/decrement and are removed normally. This validates the proposed stop/drain field operation at source level.
- Proposed release helper therefore sets each emitter `continuous=false` and `durationTimer=duration`; it does not call `free()`. Renderer `isComplete()` will become true only after active particles drain, then its existing loop performs free+active-list removal.
- Caveat: field access is private in ParticleEmitter. Implement only through a narrow Smali method in the same class (or a targeted access/bridge), not reflection. No runtime test yet.
- Pooled owner cleanup remains a separate correction: MapPooledEffect.reset should set owner=null before/after superclass reset so reused instances cannot follow an old actor.

## Implementation choice after lifecycle audit
- For the first user-facing test, prefer the existing tested-load Smali sprite-strip overlay candidate (Master OFF by default, Fire selector, Player-only, existing GameAssets strip) rather than persistent pooled particles. It is simpler to disable, has no pool ownership/lifecycle risk, and can validate the actual visual placement with the user.
- Candidate v1.2 loggerfix has passed user-side Apktool build, menu/world load and gameplay smoke with Master OFF. Fire-on rendering/placement has not yet been tested. Persistent particle aura remains a later phase after a stop/drain bridge and owner reset are implemented/tested.


## Candidate v1.2 overlay placement audit (2026-11-30)
- Reopened candidate `WeaponEnchantmentFX_SmaliRuntime_Candidate_v1.2_loggerfix.zip` and exact full baseline. The hook is at end of `Character.a(Batch)`, after vanilla color restore, and calls helper only when Master is enabled.
- Hook anchor: `MapSprite.v() + Character.A0()` horizontally; `MapSprite.w() - 8*Character.size` vertically. Helper draws the 140x140 `fire_small` frame centered on that anchor, scaled by Character.size. Thus placement is explicitly actor-relative center-ish, not hand/weapon location. A visual test should judge scale, overlap, and draw order only; don't treat it as accurate weapon attachment.
- Existing candidate gates Master, Fire toggle, non-null actor/batch, Player type, CharacterSheet.L() primary damage type ordinal Fire, loaded GameAssets.s index 12, and animation frame. It does not resolve secondary weapon damage or Item.damageBonusType yet.
- Uploaded `EK ENB 3.0_src.zip` was inspected: it is a partial `smali_classes2` migration archive (ItemManager/Forge helpers plus unknown resources), not a full current game Smali baseline and contains no Character.smali. For WeaponEnchantmentFX, continue using the previously verified full baseline `EK ENB 3.0_src(20261130-144338).zip` until a full newer baseline is provided.
- Next useful test is Fire ON with the existing v1.2 candidate. Test standing, eight facings, movement, attacking, and toggle-off. If actor-centered placement is too intrusive, stop sprite overlay and move to calibrated actor-state/facing offsets before any further effect types.


## Candidate v1.3 null-guard correction (2026-11-30)
- Source review of v1.2 helper found reversed null-guard branches for CharacterSheet, WeaponStats, damage type, GameAssets effect array, EffectAnimation, Animation, and TextureRegion. These could allow null dereferences and reject valid objects.
- Patch `WeaponEnchantmentFX_SmaliRuntime_Candidate_v1.3_nullguardfix.zip` replaces only `WeaponEnchantmentFXSmaliRuntime.smali`; Character hook is unchanged.
- v1.3 is source-reviewed only. APK assembly/build and in-game validation are not claimed. Install over v1.2 and verify Master OFF, then Fire ON with Fire-primary weapon.


## No FX / no log report and diagnostic v1.4 (2026-11-30)
- User reports v1.3 installed but no fire FX and no log file. v1.3 archive was inspected directly. Its logger only logs exceptions, not normal early-return gates, so absence of file is expected when no exception occurs; it is not evidence that the hook failed.
- Candidate v1.2 Character hook calls runtime only if runtime masterEnabled is true. Therefore helper entry also requires Master ON.
- Prepared `WeaponEnchantmentFX_Diagnostic_v1.4_patch.zip`: one-shot runtime stage logs (helper entry, gates reached, CharacterSheet/type stage) and Logger writes to file plus Android Logcat tag `EK_WeaponEnchantmentFX`. It changes no drawing logic. Not yet built or game-tested.
- Next: install diagnostic patch with existing Character hook, enable Master, test once, collect `Download/Log_ek/WeaponEnchantmentFX_log.txt` and Logcat tag if available. The stage markers narrow the failure path; avoid speculative render changes until they show the runtime reached drawing.


## Log diagnosis and Fire-secondary patch v1.5 (2026-11-30)
- User-provided `WeaponEnchantmentFX_log.txt` contains 1,478 lines. Runtime hook entry, Master/Fire gates, and CharacterSheet/type stage all reached. Master=true and Fire=true are confirmed.
- 122 PLAYER_DIAG samples consistently show equipped mainhand item 7305 `Жестокость +2`: primary type Normal ordinal 0, secondary type Fire ordinal 1, secondary amount 6, sheetResolvedType=Normal. Prior candidate tested only primary damage type and therefore returned before drawing. This is the concrete cause of no FX for the tested weapon.
- Prepared patch `WeaponEnchantmentFX_FireSecondarySupport_patch_v1.5.zip`: helper accepts Fire primary OR Fire secondary when `has_secondary_damage=true`. No Character hook/settings/render changes. Source-reviewed against exact WeaponStats field declarations.
- v1.5 archive SHA-256 `fb9bab3e080fcd19c04790cd54d96ee7741bc1e9ff3e0a0c9823272b41c25663`. Not assembled/built/tested in-game here; no local smali/apktool assembler found.
- Keep diagnostic logging installed for next test. Expected next result: effect appears with item 7305 if draw/render code is valid. If not, next diagnosis must inspect asset/frame/Batch draw path, but classification gate is now corrected.


## Diagnostic log findings and v1.5 secondary-Fire resolver (2026-11-30)
- Uploaded `WeaponEnchantmentFX_log.txt` inspected with Python: 1,478 lines; 122 PLAYER_DIAG snapshots; no exception/error lines. Diagnostic stage markers confirm runtime entry, Master/Fire gates, and CharacterSheet/type stage were reached.
- Snapshot weapon: itemId 7305, `Жестокость +2`; Master=true, Fire=true; WeaponStats primary type ordinal 0 (Normal), secondary type ordinal 1 (Fire), secondary amount 6, has-secondary implied/confirmed in diagnostic fields; CharacterSheet resolved primary type 0 (Normal). v1.3/v1.4 runtime only accepted CharacterSheet primary Fire and thus rejected this valid secondary-Fire weapon before drawing. Root cause identified from actual log.
- Patch `WeaponEnchantmentFX_FireSecondaryResolver_v1.5_patch.zip`: replaces only runtime helper. Resolver now accepts Fire from primary damage type OR valid secondary component (has_secondary_damage=true, secondary amount >0, secondary type ordinal Fire=1). Draw-stage error log flag separated from type-stage marker.
- Source review completed. No Apktool/Smali assembler available in runtime; patch not assembled, APK-build, or game-tested. Keep diagnostic logger and Character hook from v1.4 for first test.


## Alpha feedback and animated glow candidate v1.6 (2026-11-30)
- User gameplay test of v1.5 confirms Fire overlay appears, responds to Master checkbox, and disappears when weapon is unequipped. Alpha acceptable. Current overlay is visually static while idle and appears animated/updates during running or attacks; user wants persistent animation, glow like campfires, improved position and shape.
- Candidate v1.6 patch-only helper adds independent elapsed-time frame clock (System.currentTimeMillis relative to first call), layered fire_medium glow behind fire_small core, alpha 0.30 glow, core scaled wider/taller and shifted slightly upward. Existing toggles and primary/secondary Fire resolver retained.
- Patch: `WeaponEnchantmentFX_AnimatedGlow_v1.6_patch.zip`, replaces runtime helper only. SHA-256 `b13bbd74c80e5f5c7c930b62c9d604b685b97bcdf5bb62cc6f6cad7e14ef877c`.
- Source review only: no Smali assembler available; no build/game test. This is an experimental visual pass, with placement still actor-relative, not weapon attachment. Keep v1.5 backup and test v1.6 independently.


## v1.6.2 build and in-game confirmation (2026-12-01)
- User reports the v1.6.2 patch builds after correcting invalid Smali `const/high16` float encodings (full-width float constants are now encoded with `const`).
- User confirms Fire FX is visible in-game after installation. This advances the animated/glow candidate from source-reviewed to user-confirmed build/runtime visibility.
- Visual refinement remains open: calibrate placement/shape relative to character/weapon, assess glow intensity and idle animation quality. Current placement is still actor-relative, not verified hand/weapon attachment.
- Do not claim precise weapon attachment or fully calibrated particle-like campfire glow until tested. Next visual pass should be incremental and preserve the confirmed working v1.6.2 baseline.


## Procedural weapon pixel-analysis direction (2026-12-01)
- User proposed replacing weak pre-authored/static flame animations with code-generated flame based on color pixels and geometry of the equipped weapon sprite.
- Approved research direction: Python offline sprite analysis (alpha/silhouette, palette/color clustering, shape, dominant axis, likely blade/head regions) -> debug masks and anchor maps -> compact metadata/runtime geometry -> Java procedural FX runtime -> minimal Smali hooks.
- Color-only classification is insufficient: use silhouette/shape/axis/palette scoring to distinguish metal, handle, outline, and flame-worthy regions. Validate on real assets across swords, daggers, axes, maces, bows, and unusual colored weapons.
- Desired Fire simulation: continuous idle animation, upward tongues aligned with weapon orientation, turbulence, flicker, width/height variation, hot yellow/white core, orange/red outer layers, sparks, optional glow. Bounded particle count and no render-loop allocations.
- Python is an offline analysis/prototyping tool; Python will not run inside the Android game. Runtime should be Java with narrow Smali integration.
- Preserve v1.6.2 as known-working rollback; procedural research is not implemented yet.
- New dedicated cold start: `WeaponEnchantmentFX/PROCEDURAL_WEAPON_FX_COLD_START.md`.
- First task in next dialogue: inventory/extract actual weapon sprites from current supplied assets, produce Python contact sheets, then prototype segmentation/weapon-axis detection and debug overlays. No patch/build/game test is claimed for this new direction.


## Procedural pixel-analysis progress (2026-12-01)

- Stage 0 inventory/contact sheets and alpha/component analyzer documented in `STAGE0_SPRITE_INVENTORY_2026-12-01.md`.
- User priority clarified: **weapon silhouette vs shadow separation only**; blade/handle semantic split is not needed at this stage.
- Added experimental Python candidate-mask tool `python/analyze_weapon_shadow.py` (alpha, luminance, chroma and adaptive threshold alternatives). Outputs are candidates, not validated masks.
- Sample atlases reviewed: dagger, crossbow, axe, hammer, staff, wand. Sparse/low-contrast composite atlases require frame segmentation and improved diagnostics before selecting a classifier.
- Current next step: infer frame layout, crop frames, compare alpha/RGB/shadow candidates across animation frames, and isolate weapon pixels. No runtime work; v1.6.2 untouched.


## Procedural pixel-analysis update — 2026-12-01
- Stage 0 inventory and Stage 1 shadow-mask exploration are documented in `PROCEDURAL_WEAPON_FX_COLD_START.md`.
- Stage 2 empirically found a 140×140 grid in representative weapon atlases: large atlases 9×11; smaller atlases 4×5. New Python tool: `python/analyze_weapon_atlas_grid.py`, which crops frame cells, generates alpha-threshold masks/contact sheets, and records cell occupancy metadata.
- This is grid segmentation only. Weapon silhouette vs shadow is still unresolved; alpha/luminance/chroma candidate masks remain diagnostic and unvalidated. Next: cross-frame comparison and overlay visualization. Confirmed v1.6.2 untouched.


## Procedural sprite analysis Stage 3 — 2026-12-01
- Full batch: 193 atlases, 11,873 occupied 140×140 cells, 33,246 connected components.
- New Python analyzer: `python/analyze_weapon_components.py`, records component geometry/color/alpha and creates enhanced RGB contact sheets.
- 73.23% of occupied frames show both near-black and non-near-black components under the exploratory feature rule. This is a shadow clue, not a validated classifier; dark weapon materials remain a false-positive risk.
- Detailed report: `STAGE3_COMPONENT_DIAGNOSTICS_2026-12-01.md`; local package includes six sample sheets and aggregate metrics. No original sprite files committed.
- Next: component overlays and cross-frame comparison; confirmed v1.6.2 untouched.


## Stage 4 overlay checkpoint — 2026-12-01
- Added `python/make_weapon_component_overlays.py` for component-color overlay contact sheets. Colors are arbitrary per-frame component IDs, not semantic labels.
- Six local sample sheets show spatially separate components in many frames, but components merge/split and single-component frames occur. Component count alone cannot classify shadow.
- Local Stage 4 ZIP contains script and sample sheets; sprites not committed. Next: component geometry and cross-frame positional consistency. v1.6.2 preserved.


## Procedural sprite-analysis Stage 6 (2026-12-01)
- Added `stage6_temporal_review.py`: component descriptors and Hungarian frame-to-frame matching by centroid/area/aspect/luminance, pair hypothesis ranking, tightly cropped nearest-neighbor zoom sheets.
- Six sample atlas metrics: dagger 68 cells/14 tracks; crossbow ranged 20/17; axe 69/20; hammer 68/16; greatstaff 69/35; wand 68/12. Track IDs are diagnostic only. Row-major occupied-cell sequence is unverified as animation order.
- ZIP `ProceduralWeaponFX_Stage6_TemporalReview.zip`: analyzer, six sample JSON descriptor sets and zoom review sheets; no original sprites; CRC PASS. Report `STAGE6_TEMPORAL_REVIEW_2026-12-01.md`.
- Tiny sparse pixels need tight crop/zoom; pair hypotheses remain unreliable. No accepted classifier, runtime/Java/Smali changes; v1.6.2 untouched.


## Procedural sprite-analysis Stage 7 (2026-12-01)
- Full batch: 193 weapon atlases, 11,873 occupied cells, 1,774,439 nonzero-alpha pixels. Alpha bins: 1–63 39.84%; 64–127 19.44%; 128–191 16.00%; 192–255 24.72%. Median per-frame low-alpha share 40.60%, high alpha>=128 share 37.96%, p90 low-alpha 61.82%.
- Alpha is broadly distributed; low-alpha may be shadow, anti-aliasing or translucent weapon pixels. No threshold segmentation accepted.
- Tool `python/analyze_weapon_alpha_distribution.py`; report `STAGE7_ALPHA_DISTRIBUTION_2026-12-01.md`; ZIP `ProceduralWeaponFX_Stage7_AlphaDistribution.zip` includes analyzer, CSV/JSON diagnostics, no sprites. Next: cropped threshold-mask visual comparisons and spatial stability analysis. v1.6.2/runtime untouched.


## Procedural sprite-analysis Stage 8 (2026-12-01)
- Compared alpha thresholds 1/32/64/96/128/192 across 193 weapon atlases and 11,873 occupied cells.
- Median mask pixels/bbox/components: >=1 136/25×31/3; >=32 96/23×29/3; >=64 77/22×29/4; >=96 62/20×28/5; >=128 49/19×26/5; >=192 28/13×14/4.
- Median adjacent-mask IoU: 0.722, 0.823, 0.813, 0.804, 0.574. Sharpest stability drop occurs at 128→192. Thresholding can split faint bridges and then remove fragments, so component count is non-monotonic.
- Alpha-only shadow segmentation remains rejected. Visual comparison is limited to first occupied frame of six sample weapon atlases.
- Tool/report/package: `stage8_alpha_thresholds.py`, `STAGE8_ALPHA_THRESHOLD_REVIEW_2026-12-01.md`, `ProceduralWeaponFX_Stage8_AlphaThresholdReview.zip`; package contains code/CSV/JSON/visual panel/report, no sprites.
- Next: temporal persistence and spatial-offset consistency; no runtime/Java/Smali changes; v1.6.2 untouched.


## Procedural sprite-analysis Stage 9 (2026-12-01)
- Batch: 193 weapon atlases / 11,873 occupied cells. Hungarian component tracks based on geometry/luminance are heuristic associations, not semantic IDs.
- Candidate dark/bright pairs ranked independently per frame (component area≥4, bbox gap≤70, luminance contrast≥8): 192/193 atlases had at least three candidate frames; median 61 pair frames/atlas.
- Median tracks persisting ≥3 cells: 14; median dark tracks (<30 mean luminance) persisting ≥3: 7. Median offset-consistency ratio 0.913 (mainhand 0.891, offhand 0.956), median vector about (-7,-15) px, bright centroid minus dark centroid.
- High consistency is only a hypothesis generator because pairs are not track-identity-aware and atlas/crop geometry, component merges/splits, or ranking bias may cause it. Crossbow-like outliers ~0.27 with positive offsets. No shadow classifier accepted.
- Report/package: `STAGE9_TEMPORAL_OFFSET_REVIEW_2026-12-01.md`, `ProceduralWeaponFX_Stage9_TemporalOffsetReview.zip`; package contains analyzer/CSVs/JSON/sample visual, no sprites.
- Next: track-aware pair validation and outlier review. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Procedural sprite-analysis Stage 10 (2026-12-01)
- Track-aware recurrence diagnostic: 193 atlases / 11,873 occupied cells. 192/193 atlases have recurring selected dark/bright track-pairs. Summary top-3 pair records per atlas: 521 recur ≥4 frames; median recurrence 8; median recurring pairs/atlas 9.
- Example female mainhand dagger track pair 3:1 recurs 36 frames, offset median (-6.33,-14.74), gap 8.60 px, dark luma 0, brighter luma 78.7. Buckler examples recur 41 female / 29 male frames around (-7,-16).
- This improves recurrence evidence but remains heuristic: pair selected per frame, Hungarian track association can break at merges/splits, atlas chronology is unverified, and dark pixels are not proven shadow. No accepted mask/classifier.
- Report/package: `STAGE10_TRACK_PAIR_VALIDATION_2026-12-01.md`, `ProceduralWeaponFX_Stage10_TrackPairValidation.zip`. Next: visual review of persistent pair overlays/outliers and candidate dark-track subtraction. Runtime/Java/Smali unchanged; v1.6.2 preserved.


## Procedural sprite-analysis Stage 11 (2026-12-01)
- Visual review of four selected cells each from six recurring track pairs: female dagger, female/male bucklers, female axe, male hammer, female crossbow.
- Sheets compare composite crop, dark candidate mask (blue), bright candidate mask (red), and diagnostic removal of dark candidate.
- Several candidate tracks do not align with apparent weapon pixels; removing the dark candidate leaves the apparent weapon unchanged. Recurrence/offset metrics do not establish shadow identity. Crossbow pair recurrence is short and geometry differs.
- Current pair-to-shadow interpretation rejected for implementation. Keep track system diagnostic-only. Next: weapon-object silhouette/shape continuity, actual visible alignment, frame registration; candidate scoring needs a weapon anchor. Report/package: `STAGE11_VISUAL_TRACK_REVIEW_2026-12-01.md`, `ProceduralWeaponFX_Stage11_VisualTrackReview.zip`, no source sprites. Runtime/Java/Smali unchanged; v1.6.2 preserved.


## Weapon FX research update — Stage 11 correction / Stage 12 (2026-12-01)
- Corrected Stage 11 visual masks are full-frame coordinate-consistent. The reviewed dagger recurring pair is separate from apparent weapon pixels; removing its dark component leaves the apparent weapon. Pair recurrence is not semantic shadow proof. Earlier tight-crop interpretation superseded. Report/package: `STAGE11_CORRECTED_REVIEW_2026-12-01.md`, `ProceduralWeaponFX_Stage11_CorrectedReview.zip`.
- Stage 12 batch: 193 atlases / 11,873 cells. Exploratory track-ranking metrics: median top-track persistence 0.5797 (p90 0.90, minimum 0.1884), median area 68 (p90 119), median luminance 48.25 (range 0–137.8). No object classifier accepted. Report/package: `STAGE12_TRACK_OBJECT_CANDIDATES_2026-12-01.md`, `ProceduralWeaponFX_Stage12_TrackCandidates.zip`.
- Next: shape/axis/silhouette continuity and verified track matching; no runtime/Java/Smali changes, v1.6.2 untouched.


## Weapon FX research Stage 13 (2026-12-01)
- Shape diagnostic batch: 193 atlases / 11,873 cells / 4,664 component tracks. Added exploratory PCA elongation/axis, convex-hull pixel solidity, contour perimeter/compactness, bbox aspect, area, luminance, persistence. Top-track per-atlas medians: persistence 0.1594 (p90 0.5319), area 46.5 px, elongation 3.512, solidity 1.0 (small components may trivially score 1), compactness 0.406 (pixel-scale sensitive), bbox aspect 1.0075, luminance 20.62.
- Visual/tight-crop review shows ranked tracks can be sparse/tiny or disappear; no weapon-object classifier accepted. Tracking IDs may drift/split/merge; chronology unverified.
- Report/package: `STAGE13_SHAPE_ANALYSIS_2026-12-01.md`, `ProceduralWeaponFX_Stage13_ShapeDiagnostics.zip`. Next: manual object anchors and validated mask/temporal correspondence. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Weapon FX research Stage 14 (2026-12-01)
- Manual anchor candidate tracks visually selected for six sample atlases and highlighted blue. Persistence: dagger .6522, female buckler 1.0, male buckler .8841, axe .6957, hammer .4265, crossbow .9 (crossbow only 20 occupied frames). Local track IDs are not semantic IDs.
- Nearest dark-component offsets median: dagger (+6.124,+14.373), female buckler (+5.593,+14.825), male buckler (+6.691,+16.295), axe (+5.851,+14.640), hammer (+4.330,+13.798). Crossbow only 5 pairs and weak/outlier geometry. Similar below/right offsets are exploratory; nearest-dark matches may be unrelated, tracks drift/split, chronology unverified.
- No classifier or subtraction accepted. Report/package: `STAGE14_MANUAL_ANCHOR_TRACK_VALIDATION_2026-12-01.md`, `ProceduralWeaponFX_Stage14_ManualAnchorValidation.zip`. Next: object-relative mask alignment/shape validation with manual visual truth. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Weapon FX research Stage 15 (2026-12-01)
- Stage 14 nearest-dark centroid offsets normalized by manually selected anchor bbox width/height/diagonal. Median normalized distances: axe .7579 (46 paired), crossbow .4097 (5 only), dagger 1.5019 (45), female buckler 1.0120 (66), hammer 1.0923 (29), male buckler .9995 (60). IQR variable; no universal object-relative offset.
- Dagger's anchor is tiny and magnifies normalized values. Crossbow too sparse. Nearest-dark may be unrelated; tracks drift/split; atlas chronology unvalidated. Visual sheets show anchor/candidate/vector.
- Report/package: `STAGE15_OBJECT_RELATIVE_VALIDATION_2026-12-01.md`, `ProceduralWeaponFX_Stage15_ObjectRelativeValidation.zip`. No classifier/subtraction accepted. Next: larger object mask/silhouette anchor and validate against visible weapon geometry. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Procedural Weapon FX Stage 16 — In-Game Flame Texture Test (2026-12-01)
The user chose to postpone shadow separation and test procedural generation in-game first. Native effect mapping already audited: `GameAssets.s[12]` is `fire_small`, `s[14]` is `fire_medium`; 12 frames at 140×140 per frame, 0.1s loop. v1.6.2 draws these as core + glow. Generator v3 and Stage16 report are committed in `WeaponEnchantmentFX/`. Texture-only test package replaces `assets/data/sprites/effects/fire_small.png` and `fire_medium.png`; CRC and dimensions pass. Global texture replacement may alter other native uses. No runtime/Smali/Java changes and no APK/game test performed. User-side test is the next gate; v1.6.2 stays rollback baseline.

### Stage 16 current candidate update — v4
v3 had excessive background alpha; v4 gates noise to the flame shape, compacts the flame body, and slightly strengthens glow. Current test package is `ProceduralWeaponFX_Stage16_InGameFlameTest_v4.zip` (CRC PASS; 1680×140 strips, 12 frames). SHA-256 `da29e82deeaead2731de70b55e3242a66b8e3051b4afbce9bcaa5f950a21790e`. v3 remains preserved. No game testing yet.

## Stage 16 v4 Asset Integration Patch
Texture-only patch prepared for the existing v1.6.2 WeaponEnchantmentFX runtime. Replaces `fire_small.png` and `fire_medium.png`; both 1680×140 RGBA / 12 frames. CRC PASS. SHA-256 `5502233e64543412849b7cc640e0a3fa7a9710a7d0041190576b76ebf47800bb`. Requires v1.6.2 runtime and v1.5 hook/settings. Global texture replacement; other native effects may change. No Java/Smali or APK/game test. Report in Stage16 integration audit.


## Stage 17 — Mask-Driven Weapon Fire Prototype (2026-12-01)

**Important correction:** do NOT install the Stage16 native fire texture-replacement integration patch for this weapon-fire goal. It globally replaces native fire textures and does not make weapon sprites burn. Keep `fire_small`/`fire_medium` unchanged. The Stage16 replacement patch is discarded for this task.

Stage17 prototype added: `WeaponEnchantmentFX/weapon_fire_mask_generator_stage17.py`. It accepts a weapon RGBA sprite or mask and produces a separate 12-frame RGBA fire overlay, GIF preview, and extracted mask. Synthetic sample only; not an actual EK weapon. The visual proof shows attached screen-up flame tongues but remains stylized/rough. No shadow separation, weapon-axis orientation, runtime hook, Smali/Java changes, APK build, install, or game test.

Local package: `ProceduralWeaponFX_Stage17_MaskDrivenPrototype.zip`, SHA-256 `41302a044b5b3b4129aa24a01401405195fe75762dfa24f2e7e8e15b5e0fdb85`, ZIP CRC PASS. Report: `STAGE17_MASK_DRIVEN_FIRE_PROTOTYPE_2026-12-01.md`.

Next: use a real extracted weapon frame; verify or manually correct weapon-only mask; generate overlay and review on original sprite; tune tongues/halo/core; only then design runtime overlay hook. Native fire assets remain untouched.


## Stage 17B — Real weapon sprite fire proof (2026-12-01)

Stage17B supersedes the synthetic-only visual test with a real frame from the provided `sprites.zip`: `sprites/composite/female_mainhand_axe.png`, row 2 / col 3 (140x140). Mask used alpha threshold 8 and largest connected component (77 pixels, bbox x=76..101, y=101..106). Other disconnected components were excluded in this controlled sample, not universally classified.

Added `weapon_fire_mask_generator_stage17_v2.py`: alpha-only mask extraction, largest-component/keep-components option, wider flame envelope, tapered tongues and separate glow. Generated 12-frame overlay strip/GIF and zoomed composited preview. Flame is visibly attached and flickers, but is stylized and screen-up, not weapon-axis aware. No runtime, Smali/Java, APK build/install/game test.

Package: `ProceduralWeaponFX_Stage17B_RealWeaponFireTest.zip`, ZIP CRC PASS, SHA-256 `f9018f065a5819917a83f4dd6afa72bf3e25bf3a6ee6d4f15f3c0edf7c073284`. Report: `STAGE17B_REAL_WEAPON_FIRE_TEST_2026-12-01.md`.

Next: test multiple actual weapons/frames; develop weapon-axis orientation and more robust mask selection; then review overlay behavior in runtime. Stage16 native fire replacement patch remains NOT to be installed for this goal.


## Stage 18 — multi-type real weapon mask test (2026-12-01)

- Tested eight actual atlas samples: dagger, hammer, greatstaff, longsword, crossbow, maul, wand, battleaxe. Selected cells by highest alpha>8 pixel count; this is diagnostic only and does not prove chronology.
- v2 diffuse pink/purple halo was judged too broad. v3 reduced glow/dilation and sampling, warmed the palette, and retained screen-up tongues.
- v3 is visibly more localized; still not runtime-ready. Sparse dagger/wand masks and disconnected atlas fragments expose mask-selection limitations. No universal shadow/component classifier is established.
- Generator: `WeaponEnchantmentFX/fire_generator_stage18_v3.py`; report: `WeaponEnchantmentFX/STAGE18_REAL_WEAPON_MULTI_TYPE_TEST_2026-12-01.md`; README: `WeaponEnchantmentFX/README_STAGE18.md`.
- Native `fire_small.png`/`fire_medium.png` remain unchanged. No Java/Smali/runtime hook, APK build/install, or in-game test.
- Local diagnostic package: `ProceduralWeaponFX_Stage18_MultiTypeTest.zip`; CRC PASS; SHA-256 `cedc9170d829f1268daf4d41de74771ee236e50d473a0a3d5b4d0f0bdc1e54b8`.

Next: improve mask selection and inspect component-preserving masks on more weapon orientations, then prototype axis/pose-aware direction. Do not integrate runtime yet.


## Stage 19 — component-mask/PCA audit (2026-12-01)

- Audited 759 occupied cells across 12 weapon atlases with alpha threshold >8. Largest connected component had median 54.3% of alpha pixels (quartiles 48.3%–64.7%), meaning largest-only frequently drops disconnected sprite parts.
- Controlled comparisons on dagger, greatstaff, crossbow, battleaxe suggest min component size 3 pixels preserves meaningful separated pieces better than largest-only for these samples; it is only a heuristic, not a universal classifier.
- Added `weapon_fire_mask_generator_stage19_v4.py`: min-component filtering, largest-only comparison mode, PCA axis/elongation diagnostics, and optional anchor spread along PCA axis. Flame tongues still rise screen-up; axis is not used as flame direction.
- Report and README added. Local package `ProceduralWeaponFX_Stage19_ComponentAxisAudit.zip`: CRC PASS, 30 entries, SHA-256 `72e5f120e7ea5aecb227ef3fed1145fc442cbbf2782c965757cf23c8c1c40c8e`.
- No Java/Smali/runtime hooks, APK build/install, or in-game test. Native `fire_small.png`/`fire_medium.png` unchanged.

Next: review component masks across more frames; assess temporal PCA stability; only then consider compact runtime metadata.


## Procedural Weapon FX — Stage20 temporal-mask audit (2026-12-01)
- Four atlases (dagger, greatstaff, crossbow, battleaxe) audited using alpha threshold >8 and min-component size 3.
- Occupied cells traversed row-major **provisionally; animation chronology is not verified**.
- Adjacent-mask overlap is low (median IoU: dagger 0.000, staff 0.099, crossbow 0.139, battleaxe 0.062). PCA orientation can swing widely; do not use PCA as universal flame direction.
- Direction remains screen-up. PCA is diagnostic or cautiously useful for anchor spread only. Re-extract per-frame alpha masks; keep component filter configurable, avoid largest-only universal mode.
- No Java/Smali hooks, APK build/install, or runtime test. Native fire textures remain unchanged.
- Stage20 ZIP: `ProceduralWeaponFX_Stage20_TemporalMaskStabilityAudit.zip`; SHA-256 `5082bf30b17fde505fe99a9445dab486ddd4f6a1d90514a33cba2cd40eac14d0`.
- Next gate: verify animation frame chronology from metadata/runtime capture, then rerun temporal stability before any runtime overlay prototype.


## Procedural Weapon FX — Stage21 composite-grid correspondence (2026-12-01)
- Audited 402 PNGs under `sprites/composite/` in `sprites.zip`, using alpha occupancy per 140×140 cell.
- 281 composites use standard 11×9 layout; 257 exactly match the actor atlas occupied-cell pattern (69 cells). 23 standard-grid composites have 68 occupied cells, one has 71 and differs. 118 use 5×4/20-cell grids; 2 slash assets use 5×5/15 cells; one anomalous file is 1460×1540.
- Standard mainhand sprites commonly share occupied-slot layout with actor atlases; ranged composites commonly use 5×4 grids. This supports slot correspondence but does not prove chronology, runtime current frame, draw transform, or render order.
- Stage21 package: `ProceduralWeaponFX_Stage21_CompositeGridAudit.zip`; SHA-256 `e7535e26213f8d4a5365db94c05acd7991eded08537eee5e74f4af9644500d33`.
- No Smali baseline archive was present in Stage21 workspace. Do not invent signatures. Next: inspect actual actor and weapon rendering/frame-selection code from current Smali baseline or runtime capture, then define narrow Java overlay hook. No runtime patch/build/install/test.


## Procedural Weapon FX — Stage22 all-slot preview (2026-12-01)
- Applied Stage19 v4 generator to all occupied slots in female dagger (69), female greatstaff (69), female crossbow (20), male battleaxe (69) composite atlases.
- Threshold alpha >8; min component 3; PCA axis spreads anchors only; flames screen-up.
- Mask retained-pixel medians/min/max: dagger 30/11/44; staff 252/69/390; crossbow 163.5/75/254; battleaxe 143/6/261. No empty masks in selected samples.
- Dagger's sparse silhouette yields small flames; next tune weapon-scale-aware intensity/anchor strategy without RGB fallback. Broad generator coverage is demonstrated, but runtime attachment is not.
- Package: `ProceduralWeaponFX_Stage22_AllSlotFirePreview.zip`; SHA-256 `b3fdb9e5eadd82db222053e67424d25251362abdd578625bff556ab6add46fe5`.
- Runtime frame index/chronology, draw coordinates, and actor-to-weapon transform remain unknown; current Smali archive was not available. No Java/Smali hook, APK build/install, or game test.


## Procedural Weapon FX — Stage23 adaptive flame scale (2026-12-01)
- Tested mask-area adaptive parameters against Stage22 fixed flame settings across 227 occupied cells: dagger 69, staff 69, crossbow 20, battleaxe 69.
- Formula candidate: height clamp(8+1.25√A,8,30); spread clamp(1+0.35√A,2,8); intensity clamp(0.72+0.18√(A/250),0.72,0.90), where A is retained alpha mask pixels (>8 threshold, component min 3).
- Area min/median/max: dagger 11/30/44; staff 69/252/390; crossbow 75/167/254; battleaxe 6/143/261.
- Adaptive effect scales down sparse dagger/small poses and up for large masks. Candidate only: dagger may become too small; large staff/axe can be dense. Need semantic-region tuning, no acceptance yet.
- Package: `ProceduralWeaponFX_Stage23_AdaptiveFireScale.zip`; SHA-256 `13781759f4cb6551dc7d52384eda29dee4450e7f94d43c0f161790b855af8e2c`.
- Offline only; no runtime chronology/frame index/draw transform, Java/Smali hook, APK build/install, or in-game test. Native textures unchanged.


## Stage26 — rendered anchor comparison (2026-12-01)
- Compared four real-weapon anchor strategies across 224 cells: Uniform, Broad-zone, Endpoint, Hybrid. Alpha-only mask threshold >8, components <3 pixels removed; Stage23 adaptive scale retained.
- Mean per-cell overlay alpha/pixels alpha>8: Uniform 37,268 / 592; Broad 31,552 / 521; Endpoint 32,103 / 528; Hybrid 36,941 / 589. Density proxies only, not perceived quality.
- Visual result: no universal winner. Dagger masks too sparse for robust differences; Broad may omit tiny parts. Staff broad-zone focuses wide areas but can miss narrow portions. Crossbow/battleaxe vary by pose. Uniform baseline; Hybrid candidate only.
- Stage26 ZIP CRC PASS; SHA-256 `76ab354966873147e3a037aa6a059be32251033771aed435e3f71e3e9b5a58e1`.
- No runtime/Java/Smali/APK/in-game changes or tests. Next: test lower-density hybrid ratios and sparse-mask glow-only fallback.


## Stage27 — hybrid density and sparse glow (2026-12-01)
- Tested uniform anchor density 8% vs 12%, Hybrid broad-zone ratio 50/65/80, and sparse glow-only on 224 cells.
- Mean alpha sum / pixels alpha>8: U8 31,354/520; U12 37,268/592; H50 36,696/586; H65 36,941/589; H80 35,926/574; glow-only 10,071/302.
- U8 reduces density ~16%; H50/H65 almost identical; H80 modestly lowers density. Glow-only too weak as standalone fallback at current settings, possible underlay only. No strategy accepted.
- ZIP CRC PASS; SHA-256 `d8caa5e88022f35b15f19019423b00e3446e84c762bc1fbc0e4377bef50097db`.
- No runtime/Java/Smali/APK/in-game changes or tests. Next: tune flame amplitude and minimum anchors for sparse masks.


## Procedural Weapon FX Stage28 — amplitude/minimum anchors (2026-12-01)
- Corrected-grid sweep: 227 occupied cells, 2,043 variants. Verified 140px slicing: 9x11 standard atlases; 4x5 crossbow. Stage27 declared reversed grid dimensions, so metrics are not strict cross-stage comparison.
- Amplitude means: 0.75 = 28,989 alpha sum / 596 pixels>8; 1.00 = 38,805 / 612; 1.25 = 48,600 / 644 (~±25%).
- Minimum-anchor means: 3 = 38,347 / 611; 5 = 38,730 / 616; 8 = 39,316 / 625. Raising 3→8 modest (~2.5% alpha sum), not accepted globally.
- No variant accepted; inspect dagger/crossbow visuals. Research-only; native fire textures and runtime/Java/Smali/APK unchanged. Report: STAGE28_AMPLITUDE_MIN_ANCHORS_2026-12-01.md. ZIP CRC PASS; SHA-256 61d55fb705ccc1088567de06bbe5e084149c948131f8baba87bb957d06b431b1.

### Stage28 per-weapon note
Minimum-anchor floor mostly affects dagger: at amplitude 1.0, dagger floor 3/5/8 gives 5,712/113; 6,974/131; 8,840/158 (alpha sum/pixels>8). Other weapons are essentially unchanged. Dagger remains visually sparse; minimum anchors alone are insufficient to accept a special model.


## Stage29 — Small-weapon fire model (2026-12-01)
- Tested real dagger atlas: 69 occupied cells, 25 variants, 1,725 renders; verified 9x11 grid, alpha >8, min component 3.
- Sweep: anchor floor 5/8/12/16; height multiplier 1.25/1.5/1.75; glow 1.0/1.5. Baseline min3/h1/g1 mean 5,712 alpha / 113 pixels>8. Highest min16/h1.75/g1.5: 18,562 / 321 (+225% alpha, +183% pixels), density proxy only.
- Visual: more coverage, but still narrow strokes/glow, not convincing flame shape. No variant accepted. Candidate range for geometry work min8–12, height 1.5–1.75, glow 1.0–1.5. Stage30 should redesign tapered/curved tongue geometry, not only density.
- Report `STAGE29_SMALL_WEAPON_MODEL_2026-12-01.md`, cold start `STAGE29_COLD_START.md`, full executable script `stage29_small_weapon_model.py`. ZIP CRC PASS, 29 entries; SHA-256 9ddc41fc03536bf4148de98dbdc9fa0ef789d49455d80aeb8edb21fe305b266. Offline only; no runtime/Java/Smali/APK/game changes.


## Procedural atlas analysis first tranche (2026-12-01)
- Python parsed the provided `graphics.zip` atlas `graphics/items.pack`: 1,190 region entries and 123 unique weapon-like names selected by broad weapon terms.
- Weapon sprites are generally 64x64 RGBA atlas crops. Alpha threshold >16 produced clean silhouette masks in the representative samples.
- Contact sheet includes base sprites and special elemental variants. Elemental variants often have baked background/glow/flame/ice/toxic/shock art; they are not ground truth for masks.
- PCA dominant axis is useful for elongated sprites, but direction sign is ambiguous and branched shapes (bows/axes/hammers) lower confidence. PCA elongation is only a confidence feature, not a weapon-type classifier.
- Alpha silhouette includes blade/head, handle, guard and ornaments; therefore next stage must combine geometry, projected width, palette and type-specific priors. Color-only heuristics are not trusted.
- Added repo analyzer `WeaponEnchantmentFX/tools/analyze_weapon_atlas.py` and report `PROCEDURAL_ATLAS_ANALYSIS_2026-12-01.md`. Research ZIP/contact sheet/debug sample images were created locally for the user; no binary atlas content committed to repository.
- Research artifacts ZIP CRC verified. No Java runtime, Smali patch, DEX conversion, APK build or game test in this tranche.
- Next: connected components, skeleton/centerline, projected width profile and endpoint scoring. Treat sword/dagger/staff, axe/hammer and bow as separate geometry classes; create reviewable color-region overlays before flame-mask claims.


### Projection segmentation prototype update (2026-12-01)
- Tested a coarse PCA-axis projection with endpoint brown-pixel scoring on dirk, longsword, short sword, dagger, staff, axe and hammer.
- Some samples yield plausible handle-end direction, but several have weak/no brown signal; axes/hammers/bows are not suitable for a sword-style one-axis mask.
- Diagnostic overlays are deliberately coarse: orange=handle-end guess, yellow=guard band, cyan=candidate region. They are NOT production masks.
- This confirms palette endpoint scoring can only be an auxiliary cue. Next work should add local width profile, skeleton/branch points, connected components, guard detection, type-specific geometry and confidence/manual fallback.
- Exploratory script added: `tools/segmentation_projection_experiment.py`. No runtime patch or game test.


---

## Reconciliation update — 2026-12-02 (source-of-truth)

This section supersedes any conversational claim that a Stage45–Stage50 runtime renderer is already implemented.

### Repository state
- Branch: `weapon-enchantment-fx`
- Verified branch HEAD at audit time: `a0b4a3e94bd2a89d1ea3840d55b1b1f8a2ca26b0`
- HEAD commit message: `Document safe draw-loop index and mirrored weapon layer probe design`
- The committed WeaponEnchantmentFX directory contains documentation through Stage42 plus earlier prototypes/tools. It does **not** contain committed Stage43–Stage50 runtime implementation or a particle renderer.
- Local Stage43/44 patch ZIPs and Stage45–Stage50 audit/component ZIPs exist in the working conversation files, but were not committed to this branch at the time of this reconciliation.

### Exact source baseline
- `EK ENB 3.0_src.zip`
- SHA-256: `0938556013632406b9ca66dd15e068f34baa935f51a947274223c2a3a3a10177`
- ZIP integrity: PASS.

### Stage44 — what is actually implemented and device-confirmed
- Local archive: `WeaponFX_LayerGeometry_Stage44_register_fix.zip`
- Entries:
  - `smali/net/fdgames/GameEntities/Character.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerProbe.smali`
- The hook is injected after the per-layer Batch.draw in both normal and mirrored branches.
- Probe descriptor matches both call sites exactly:
  `inspect(Character, TextureRegion, I, F, F, F, F)V`.
- Probe resolves the expected main-hand asset ID and compares it with `Character.spriteIndex[index]`; it logs only the first match.
- User confirmed that the game starts successfully with the register-fix patch. No visible FX change was expected because this is diagnostic-only.
- User-provided `WeaponEnchantmentFX_log.txt` contains `LAYER_PROBE_MATCH` for index 2 / assetId 22, with a 140x140 region and normal/mirrored observations. This confirms layer identification and draw-rectangle capture, not particle rendering.
- The Stage44 patch has not been assembled in this environment. Device startup is user-confirmed; do not claim a local APK build.

### Stage49 — what is actually implemented
- Local archive: `WeaponFX_Stage49_PackedMaskData.zip`
- Binary: `male_mainhand_zweihander.wfxm`
- Header: 12 bytes, big-endian `>4sBBBBHH`.
- Values: magic WFXM, version 1, grid 9x11, cell 140x140, 2450 bytes/frame.
- Total length: 242562 bytes.
- Frame masks are top-to-bottom row-major, continuous bitstream per frame, MSB-first; bit=1 iff source alpha > 0.
- Binary SHA-256: `33dd56c6f84f0aba91db864b4798a5e46775a15f96a2f1cc9b9b20c45551a5c9`.
- Offline Python validator compared all 1,940,400 mask bits with the neutral source atlas: 0 mismatches; 69 non-empty frames; 9,730 opaque pixels. Frame 54 contains 171 opaque pixels.
- This is offline data and generator only; it is not connected to the game renderer.

### Stage50 — actual component status (important correction)
- Two local archives exist:
  - `WeaponFX_Stage50_MaskCache_Component.zip`
  - `WeaponFX_Stage50_MaskCache_headerfix.zip` (use this as the later header-validation variant).
- The contained `WeaponFXMaskCache.smali` currently implements only:
  - `isOpaque(frameIndex, x, y):Z`
  - `load():Z`
- It validates WFXM magic/version/header dimensions/byte length and reads the internal asset `weaponfx/male_mainhand_zweihander.wfxm`.
- Python validator passes against the source atlas: 0 mismatches, 69/99 non-empty frames, 9,730 opaque pixels.
- It does **not** implement `frameIndex(TextureRegion)`, `getOpaquePoints(frame)`, a cached point list, a particle system, or a renderer. Earlier conversational statements saying those methods had been added were premature and are superseded by this audit.
- It is not hooked into `Character.a(Batch)`; it does not draw any visible effect.
- `load()` is not synchronized. Its `failed` latch is permanent after the first failed attempt. These lifecycle/concurrency semantics must be reviewed before runtime integration.
- The Stage50 ZIP stores files under a `stage50/` wrapper directory. Its README documents the intended destination paths, but the ZIP is not yet a drop-in patch archive without flattening.

### Current implementation matrix

| Component | State | Evidence |
|---|---|---|
| Main-hand layer identification | Implemented; user device log confirms | Stage44 patch + user log |
| Normal/mirrored draw geometry capture | Implemented diagnostically | Stage44 Character hook |
| Neutral zweihander atlas masks | Generated and exhaustively Python-validated | Stage49 WFXM + validator |
| Runtime mask loader | Local component only; static Smali not assembled | Stage50.1 ZIP |
| UV-to-frame resolver | Not implemented in delivered MaskCache | Method inventory |
| Opaque-point enumeration/cache | Not implemented | Method inventory |
| Persistent particle state/update | Not implemented | No class/file exists in supplied artifacts |
| Weapon-layer particle renderer | Not implemented | No class/file exists in supplied artifacts |
| Legacy actor-anchor Fire path disabled | Not implemented/verified | Existing runtime remains in source |
| Unified game patch | Not available | No complete ZIP exists |
| DEX/APK build in this environment | Not performed | No assembler/apktool available |
| In-game visible weapon FX | Not tested; current Stage44 test showed no visible change | User report |

### Correct next engineering action
Stop creating numbered audit stages. Build the actual runtime implementation against this exact baseline:
1. Extend the mask cache with a verified UV/region-to-frame mapping and one-time opaque-point extraction/cache; fix initialization failure/retry semantics and avoid render-thread allocation.
2. Implement persistent particle state with a monotonic time source and normalized weapon-local coordinates.
3. Implement a renderer that receives Batch + Character + TextureRegion + exact draw transform from the existing per-layer hook, and draws only mask-constrained particles over the held weapon.
4. Preserve existing weapon classification/settings gates but remove the old actor-anchor procedural flame call from the active Fire path.
5. Produce one flattened patch ZIP containing only changed/new Smali and the WFXM asset, plus a concise README and Python static checks.
6. Do not claim Smali assembly/APK build here. User performs the APK build and in-game tests after receiving the unified patch.

### Reporting rule
Only mark a component implemented when the file/method exists in the delivered artifact and its stated validation was actually run. Distinguish offline Python validation, static Smali inspection, assembly, APK build, and device test as separate levels.


---

## Stage51.1 — MaskCache source correction (2026-12-02)

- Local archive: `WeaponFX_Stage51_1_MaskCache_Fix.zip`.
- SHA-256: `fd4e872c3befc7ee4a6aca4cee0833eb31d8ff093603717ed3d3cd9c702b52e7`.
- Review of Stage51 found a duplicate `pointCache` field and a broken output-array cursor in `getOpaquePoints(I)[I`. The latter started writing at the pixel count instead of index zero and could throw an array-bounds exception.
- Stage51.1 removes the duplicate field and uses a separate zero-based output cursor.
- `load()` is synchronized. If `Gdx.files` is not initialized, it returns false without setting the permanent failure latch, so a later render call may retry.
- Packaged validator executed: 1,940,400 mask bits compared with the neutral source atlas, zero mismatches; 69/99 frames non-empty. ZIP CRC PASS.
- This remains a MaskCache component only. UV frame resolver and opaque-point cache are present in this local replacement, but persistent particles, layer renderer, Character hook integration, legacy actor-anchor removal and unified patch are still not delivered.
- No Smali assembly, DEX conversion, APK build or in-game FX test.
- Detailed report: `STAGE51_1_MASKCACHE_CORRECTION_2026-12-02.md`.


## Stage51.2 — MaskCache scan optimization (2026-12-02)

- Local archive: `WeaponFX_Stage51_2_MaskCache_Optimized.zip`.
- SHA-256: `99f252a014df145d14828ee5dc02180c815738bddfe214511188d90b2db5dd5b`.
- Stage51.1's point enumeration called `isOpaque()` for every pixel in two passes; each call entered synchronized `load()`. Stage51.2 now calls `load()` once and scans packed bits directly in both passes.
- Validator PASS: all 1,940,400 mask bits; 9,730 points; 69 non-empty frames; frame 54 has 171 points. Static checks confirm unique field/method, zero-based fill cursor, and no per-pixel `isOpaque()` call.
- Public descriptors and WFXM format unchanged.
- Still only a MaskCache component. No particle motion, weapon-layer renderer, Character hook integration, legacy actor-anchor removal, Smali assembly, DEX/APK build or device FX test.
- Report: `STAGE51_2_MASKCACHE_SCAN_OPTIMIZATION_2026-12-02.md`.


## Stage52 — mask-bound renderer prototype (2026-12-02)

- Local archive: `WeaponFX_Stage52_MaskBoundRenderer_Prototype.zip`.
- SHA-256: `39ae24b5f9362ce9a96e2f9f74b2665f53cf1d620d5613bab5cc38d71e8df9b8`.
- Added a layer-bound renderer for the single verified neutral asset `composite/male_mainhand_zweihander`, hero Player only.
- Both normal and mirrored `Character.a(Batch)` layer paths now pass Batch, TextureRegion, and exact draw rectangle to the helper. The 8-argument hook uses `invoke-static/range`.
- Renderer resolves the WFXM frame, samples opaque points, and draws 12 animated `glowing_ashes` regions at those points. Particle phase uses `System.nanoTime()`; mask Y is inverted into LibGDX draw coordinates; negative draw width is preserved for mirrored placement.
- Existing master setting and Fire toggle gate the renderer. Batch packed color is restored after drawing. Legacy actor-anchor renderer call removed from Character render method.
- Confirmed source descriptors for Batch draw/color, Animation.getKeyFrame, GameAssets.b(String), Character.j0(), and CharacterSheet.A().
- Bundled Python validator passed; ZIP CRC passed. No Smali assembler/D8/Apktool available here; no Smali assembly, DEX conversion, APK build, install or in-game visual test.
- Limitations: only male neutral zweihander; 12 glowing-ash sprites, not volumetric flames; row-major point traversal can jump across disconnected mask regions; no companion, female, other weapon, attack burst, or +1/+6 tiers.
- Detailed report: `STAGE52_MASK_BOUND_RENDERER_2026-12-02.md`.


## Stage52 Register Fix v1 (2026-12-02)

- User-reported Apktool M 2.4.0-261120 error: `Character.smali: Invalid register: v16`.
- Root cause: Stage52 changed `Character.a(Batch)` from `.locals 15` to `.locals 16`, shifting `p0` to physical `v16`; original narrow-register instructions in this method cannot encode that shifted alias.
- Fix archive: `WeaponFX_Stage52_RegisterFix_v1.zip`, SHA-256 `fe0c0f2dbeb49a0b76e5760a124c520b19c03f22eb7b5e8c76420be3eb5cf8d1`.
- Restore `.locals 15`. Both hook calls now use contiguous `v7..v14`; iterator, Boolean, offset constant and loop index are saved/restored around the call. Helper descriptor and runtime classes unchanged.
- Archive contains only replacement `Character.smali`, README and validator. Replace that file while retaining Stage52 helper classes and WFXM asset.
- ZIP CRC and bundled Python static validator PASS. Smali assembly/APK build not performed here; await user's Apktool M rebuild result.
- Report: `STAGE52_REGISTER_FIX_2026-12-02.md`.


## Stage52 RegisterFix v2 (2026-12-02)

- User-reported Apktool M error: `WeaponFXLayerRenderer.smali: Invalid register: v17`.
- Root cause: Stage52 renderer had `.locals 32` and high locals in four-bit-register instruction forms.
- Local replacement archive: `WeaponFX_Stage52_RegisterFix_v2.zip`, SHA-256 `366d61b83a1b338aedc8d9b4c764087214580b1e9a69b34202afe427048447bf`.
- Contains only replacement `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLayerRenderer.smali` and README.
- Renderer rewritten with `.locals 10`; explicit locals limited to v0-v9. Parameters are read with `move/from16`; Batch.draw uses `invoke-interface/range {v0 .. v5}`. Corrected 1/140 float constant to `0x3bea0ea1`.
- Keep Character.smali from RegisterFix v1; v2 only replaces WeaponFXLayerRenderer.smali.
- Python static checks and ZIP CRC PASS. No Smali assembly/APK build/device test has been performed here.
- Detailed report: `STAGE52_REGISTER_FIX_V2_2026-12-02.md`.


## Stage52 RegisterFix v3 — signed literal correction (2026-12-02)

- User-reported Apktool M error: `Invalid literal value: 65535. Must be between -32768 and 32767`.
- Cause: `and-int/lit16` accepts a signed 16-bit literal; `0xffff` is 65535 and rejected.
- Replacement: `const v2, 0xffff` followed by `and-int v2, v9, v2`. Packed coordinate in v9 is retained for upper-bit Y extraction.
- Local archive: `WeaponFX_Stage52_RegisterFix_v3.zip`.
- SHA-256: `8b98c2c799c9c8fd2557f4c1a9eac178fe10eae31c60627691ed446a0122e82c`.
- Python literal-range, register-range (v0-v9), and ZIP CRC checks PASS. Smali assembly/APK build not performed here.
- Report: `STAGE52_REGISTER_FIX_V3_2026-12-02.md`.


## Stage60 — baked weapon-shadow exclusion (2026-12-02)
- Device evidence from Stage59: `fire_small` is selected from `GameAssets.s[12]`; the old “index 22” log line was stale diagnostic text, not the selected array index.
- Runtime UV `U=0..1/9`, `V=1/11..2/11` selects WFXM frame 9 after Stage58's UV-row fix.
- Neutral atlas frame 9 contains 243 alpha-positive pixels: 102 in the mixed-color blade component, 20 in the mixed-color guard/hilt component, and 121 in a separate fully black RGB(0,0,0) component (baked shadow). Alpha-only Stage49 mask therefore included the shadow.
- Stage60 rebuilds WFXM by 8-neighbour connected-component analysis per atlas cell. Pure-black pixels in components at least 90% black are excluded; mixed-color components are preserved, including their dark weapon details. Frame 9 becomes 122 points (121 shadow pixels removed).
- Local patch: `WeaponFX_Stage60_ShadowIsolatedMask.zip`; WFXM SHA-256 `376027899a93b49129a83c089221c81c105bb34dbbba1c4f96420d389f28e1d5`. It includes the filtered asset and a renderer file based on Stage59 with diagnostic strings corrected from index 22 to index 12 only.
- Python validation: all 99 frames decoded and per-frame point counts matched; WFXM size 242562 bytes; ZIP CRC PASS. Alpha-only total 9730, filtered total 5979.
- Install over Stage58 + Stage59: replace `assets/weaponfx/male_mainhand_zweihander.wfxm` and `WeaponFXLayerRenderer.smali`; retain Stage58 `WeaponFXMaskCache.smali`.
- No Smali assembly/APK build or Stage60 device test yet. Next: verify no particles on baked shadow, then calibrate any remaining blade-only offset. Detailed report: `STAGE60_SHADOW_ISOLATION_2026-12-02.md`.


## Stage60 HeaderFix v1 — runtime mask-load failure (2026-12-02)
- User device log after Stage60: frame index resolves, then `getOpaquePoints()` returns null. Renderer correctly exits before drawing particles. Thus the absence of all FX is a mask-load failure, not a result of shadow filtering.
- Compared Stage60 WFXM with the current source `WeaponFXMaskCache.load()` checks. The loader expects header bytes: offset 7 = 0x8c (cell width 140), offsets 8..9 = 0x008c (cell height 140), offsets 10..11 = 0x0992 (2450 bytes/frame). Stage60 had malformed bytes at offsets 7..11 and was rejected.
- Corrected only the 12-byte WFXM header; all 242550 payload bytes (99 × 2450) remain byte-for-byte unchanged from Stage60. Correct header hex: `5746584d01090b8c008c0992`.
- Hotfix archive: `WeaponFX_Stage60_HeaderFix_v1.zip`; contains only the replacement WFXM asset and README. Binary SHA-256: `abecf39ba89574baca83c50748ab9c2ebbb9b398f7095a763cf501d8e1555ff9`; ZIP CRC PASS.
- Python validation: exact header bytes match the source loader; 99 frames decode; frame 9 has 122 points; total 5979 points over 69 non-empty frames.
- Install: replace only `assets/weaponfx/male_mainhand_zweihander.wfxm`. Keep Stage58 MaskCache and current Character/renderer hooks. No Smali/APK build or device retest yet.


## Stage60 follow-up audit — Stage61 fallback proposal withdrawn (2026-12-02)
- Re-opened the live branch HEAD and the exact `WeaponFXMaskCache.smali` from the user-provided `EK ENB 3.0_src.zip`.
- The source archive is a Smali/source baseline; it does not bundle the separately delivered WFXM asset. Its absence from that ZIP is **not** evidence that the runtime asset is missing. The loader expects the asset at `assets/weaponfx/male_mainhand_zweihander.wfxm`, supplied by the Stage60 mask patch / HeaderFix patch.
- Confirmed loader contract from Smali: 12-byte header `5746584d01090b8c008c0992`; total file length `0x3b382` `(242562)`; 99 frames × 2450 bytes. HeaderFix v1 documents this exact header and the corrected asset SHA-256 `abecf39ba89574baca83c50748ab9c2ebbb9b398f7095a763cf501d8e1555ff9`.
- Therefore the previous Stage61 ProceduralFallback proposal was based on a false premise (asset absent) and is withdrawn. Do **not** install `WeaponEnchantmentFX_Stage61_ProceduralFallback_patch.zip`. It has not been assembled, APK-built, or device-tested and is not part of the accepted patch chain.
- Current accepted test point remains Stage60 HeaderFix v1 layered over Stage58 MaskCache + current Character/renderer hooks. Only replace the WFXM asset with HeaderFix v1; do not add fallback hooks.
- Next gate: user device test with HeaderFix v1. Capture a fresh log from a clean app launch and test the same zweihander pose/facing. Verify `load()` succeeds, `getOpaquePoints(frame 9)` returns 122 points, and the renderer draws FX. Then inspect whether particles avoid the baked shadow and whether any blade-only offset remains.
- No new runtime patch is authorized by this audit. Keep the existing Stage60/HeaderFix artifacts and cold-start as the source of truth until device evidence arrives.


## Stage60 log forensics — session ambiguity (2026-12-02)
- Re-read the supplied `WeaponEnchantmentFX_log.txt` against the exact `WeaponFXMaskCache.smali` in `EK ENB 3.0_src.zip`.
- The log contains two renderer entries: first `getOpaquePoints` succeeds and 36 particles + 5 markers are drawn; the later entry resolves frame 9 but returns null.
- This cannot be treated as proof of a failure occurring later in the *same initialized cache instance*: `WeaponFXMaskCache.load()` immediately returns true once static `data` is non-null, and a failed load sets static `failed=true` so later attempts fail without retry. There is no code path in the inspected class that changes a successfully populated `data` back to null.
- The supplied log has no timestamps, process/session markers, or explicit cache reset markers. It may contain appended output from separate launches/builds. Do not infer a single continuous sequence from its line order.
- The second entry is consistent with the malformed Stage60 WFXM header being rejected by `load()`, but this diagnosis must be rechecked against a fresh log after installing HeaderFix v1.
- Renderer source also contains stale diagnostic strings (e.g. old effect index text) in branches that are not necessarily the active Stage59 draw path. Trust actual selected array index and device behavior over stale message text.
- No runtime code was changed in this forensic pass. Current next gate remains the clean-launch HeaderFix v1 device test, with a freshly cleared log or a uniquely named per-run log.


## Numbered per-launch diagnostic logs — patch v1 (2026-12-02)
- User requested a distinct WeaponEnchantmentFX log for every game launch to prevent concatenated sessions.
- Patch archive: `WeaponEnchantmentFX_NumberedLogs_patch_v1.zip`; SHA-256 `2c65c1c6c72adf3ea29f4fca6c5d98faa5f53b27dc51f8c9c3a5bf949bb9319e`.
- Replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXLog.smali`; no call-site edits. Existing `WeaponEnchantmentFXLog.log(String)` calls automatically use the per-process filename.
- First log event in a process scans `Download/Log_ek/` and selects the first unused `WeaponEnchantmentFX_log_N.txt` starting at N=1. The selected name is cached in a static field, and all later writes in that process append to that same file. Next launch selects the next unused number. Existing unnumbered log is left untouched.
- Python structural checks: labels unique, all branch targets resolve, `.locals 8`, ZIP CRC PASS. Static validation only; Smali assembly, APK build, and device test have not been performed.
- Install: replace only the logger Smali file, rebuild APK, then launch game twice. Expected files: `WeaponEnchantmentFX_log_1.txt` and `WeaponEnchantmentFX_log_2.txt`, each containing only one process session.


## Diagnostic logging patch v2 — MaskCache trace (2026-12-02)

- User confirmed that the earlier video and `WeaponEnchantmentFX_log.txt` were recorded after installing Stage60 HeaderFix v1. The earlier recommendation to repeat that same test was incorrect; HeaderFix v1 is not being treated as an untested control point.
- New archive: `WeaponEnchantmentFX_DiagnosticLogging_patch_v2.zip`; SHA-256 `08bbb5d4a65debd6f997bd2f2e1c545718559dfa36a2f50fca16b72607585ccd`.
- Replaces only:
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXLog.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXMaskCache.smali`
- Logger uses the already prepared per-process numbered-file behavior: `Download/Log_ek/WeaponEnchantmentFX_log_N.txt`. Existing log files are preserved; each process chooses the first unused number.
- MaskCache diagnostics now report load entry, cached-data path, Gdx.files null, internal handle acquisition/null handle, readBytes null, actual resource length, header mismatch plus actual 12-byte header, successful load, sticky failure state, caught Throwable, per-frame point-array construction and point count, and getOpaquePoints failure reason.
- Cached point-array hits are not logged to avoid render-loop spam. WFXM validation values, mask decoding, frame resolution, and renderer logic are unchanged.
- Static Python checks: unique labels and resolved branch targets; ZIP integrity PASS. No Smali assembler is installed in this environment, so this patch has **not** been assembled, APK-built, or device-tested. User-side Apktool M build is required before testing.
- Test: install both replacement Smali files, rebuild, fully force-stop the game, launch once, reproduce the same zweihander facing/pose test, then send the highest-numbered `WeaponEnchantmentFX_log_N.txt` and a short video/screenshot. Do not reinstall HeaderFix or change the WFXM asset as part of this logging test.
- Diagnostic interpretation: if the new log shows `MASKLOAD SUCCESS` and `MASKPOINTS built frame=9 count=122`, loading and point extraction passed. If it reports a failure, the reason and actual header/length are now explicit. If points succeed but no particles appear, the next investigation moves to renderer gates/draw calls rather than the loader.


## Device test after DiagnosticLogging v2 — WFXM replacement not active (2026-12-02)

- User supplied `WeaponEnchantmentFX_log_1.txt` from the new diagnostic build.
- Renderer path is reached: matching male zweihander, mask-bound renderer active, UV rect logged, draw entry reached, settings/fire gates pass, and frame index 9 resolves.
- Loader obtains an internal file handle, then rejects the resource header.
- Expected 12-byte header: `57 46 58 4D 01 09 0B 8C 00 8C 09 92`.
- Actual runtime header: `57 46 58 4D 01 09 0B 00 00 8C 00 8C`.
- Therefore the runtime resource is not the Stage60 HeaderFix v1 binary. This is a resource packaging/replacement/install problem, not evidence of a renderer or UV defect. Do not modify renderer or mask decoding on the basis of this log.
- Once the first header check fails, the cache sets sticky `failed=true`; later calls in the same process return false without retry. This is expected cache behavior.
- Logging issue: the current diagnostic patch emits repeated `MASKPOINTS build` / sticky-load-failure messages on render callbacks, producing a 144 KB log. Before the next diagnostic run, suppress repeated failure output (log the first failure only) to avoid render-loop spam.
- Next action: inspect the built APK's exact `assets/weaponfx/male_mainhand_zweihander.wfxm` entry and compare its first 12 bytes and SHA-256 with HeaderFix v1. The expected patched header is above. Also verify the asset is in the actual APK asset root, not merely present in the working folder or patch ZIP. Keep Smali renderer/cache unchanged until this resource check passes.


## Stage61 MathUtils compatibility fix — source audit (2026-12-02)

- Re-opened the exact local Stage61 renderer (`WeaponFXLayerRenderer_Stage61.smali`) and compared it with the Stage60 renderer.
- Found exactly two new direct calls to `Lcom/badlogic/gdx/math/MathUtils;->sin(F)F` in the Stage61 particle-motion block: one for lateral flutter and one for vertical drift.
- Scanned all 4,814 Smali files in the supplied `EK ENB 3.0_src.zip`: no `MathUtils` references and no `MathUtils.smali` class. This confirms the direct dependency is not provided by this source baseline.
- Root cause of the device error `NoClassDefFoundError: com/badlogic/gdx/math/MathUtils` is therefore the two new Stage61 renderer invocations, not WFXM or MaskCache. Device log independently confirmed WFXM load success, mask point extraction, and `fire_small` TextureRegion availability before the exception.
- Prepared local patch `WeaponFX_Stage61_MathUtils_CompatibilityFix_v1.zip`: replaces both calls with `WeaponFXMath.sin(F)F` and adds a minimal helper implemented through Android's standard `java.lang.Math.sin(D)D`. Particle count, timing phase, mask, UV mapping, and geometry are unchanged. WFXM and MaskCache are not included.
- Python checks: exactly two replacement calls, zero MathUtils references in patched renderer, helper descriptor and conversion sequence inspected, ZIP CRC PASS. Archive SHA-256: `4b28724e15b0ebf118439bcfdbbe7fbe019efa18ae0d4a8d856ffa9a7f6bd919`.
- **Not yet assembled, APK-built, or device-tested.** Install over the Stage61 renderer only while retaining the current Stage60 WFXM and MaskCache. If Apktool M reports an assembly/register error, stop and send the exact error before changing other components.


## Native TMX light system audit (2026-12-02)

### Confirmed implementation
- The supplied source baseline contains a native LibGDX 2D dynamic-lighting subsystem. Relevant classes: `c/f.smali` (`RayHandler`), `c/c.smali` (`LightMap`), `c/b.smali` (`Light` base), `c/e.smali` (`PositionalLight`), `c/d.smali` (`PointLight`), and `net/fdgames/TiledMap/Objects/MapLight.smali` (game/TMX wrapper).
- `RayHandler` owns active/pending light collections, a Box2D world reference, camera bounds, shader programs, and a `LightMap`. It computes light geometry and renders light meshes with a shader, then composes the light map through framebuffer passes. This is a genuine dynamic-light system, not a sprite overlay.
- `LightMap` creates two RGBA8888 framebuffers, a quad mesh, and several ShaderProgram instances. Its fragment shaders combine the light texture with an ambient color. Additional shader source performs blur/softening passes (the generated shader uses neighbouring texture samples and FBO dimensions).
- `PointLight` is the concrete positional light used by `MapLight`. The wrapper constructs it with 8 ray samples, a color, configured radius, and initial position; `PositionalLight` stores world position and builds light geometry meshes.

### TMX/game behavior
- `MapLight` stores position, radius, type, optional owner, nocturnal flag, and lifetime. The default radius is 300 when the supplied radius is zero.
- The wrapper's update checks `GameData.night` when `nocturnal=true`. During daytime it sets the native PointLight distance/radius to zero and exits; otherwise it proceeds with normal updates.
- Dynamic map lights are updated only when the player exists and the light is within a distance threshold of 480 game units. Their update cadence is throttled to roughly 0.14 seconds. Owner-bound lights follow the owner's map-object position.
- `MapLight.a(RayHandler)` constructs and registers a `PointLight`, resolves owner position when applicable, converts map coordinates to isometric light coordinates, and assigns a color based on light type.
- Observed type colors in the wrapper include warm orange/yellow for torch/fire, yellow for aura_yellow, red for flash_red, white for flash_white, blue for flash_blue, and blue-toned aura_blue. Some transient flash types animate radius/alpha and self-destruct.
- The game renderer (`e/a/a/a.smali`, source `GameLevelRenderer`) owns the RayHandler instance, creates MapLight instances, updates/removes them, and invokes `RayHandler.a()` after preparing the camera. Thus map lighting is part of the level render pipeline.
- In `H10.tmx` specifically, XML inspection found three objects with name `Light`, type `light`, at (373.667,178.333), (657.25,1774.08), and (1167.92,78.7497). They have no per-object `<properties>` in this file. The previously noted three `flame` / `mapeffect` objects are separate effects; proximity does not prove they drive the Light objects.

### WeaponEnchantmentFX implications
- Reusing the existing native lighting pipeline is technically plausible, but it is not equivalent to drawing a glow sprite: a light must be registered with the current level's RayHandler, positioned in the same isometric coordinate space, updated, and removed/disposed correctly.
- The current `MapLight` wrapper is tightly coupled to global game-level collections and lifecycle. Do not instantiate it directly for weapon particles without auditing registration, cleanup, map transitions, and ownership.
- Next research gate: inspect the exact TMX object parser path that calls `GameLevelRenderer` light creation methods, confirm how the `night/nocturnal` flag is supplied, and trace the final LightMap composite relative to Batch/world rendering. Then prototype a single temporary PointLight attached to the hero mainhand with strict lifecycle cleanup. Keep it separate from the existing mask-bound particle renderer.
- No Smali or runtime files were changed in this audit. No APK build or device test was performed. Findings are static analysis of the supplied `EK ENB 3.0_src.zip` and `tmx.zip` only.


## Light system deep trace — TMX ingestion and runtime lifecycle (2026-12-02)

### TMX parser: object layer
- `smali/e/a/c/b.smali` scans map object entries and checks object property `type` for exact string `light`.
- It reads optional `conditions`, constructs `net/fdgames/GameLogic/ConditionsSet`, and only proceeds when `ConditionsSet.a()` returns true.
- It reads `id` (default `fire`), `x`, `y`, and optional `distance`; missing distance defaults to the parser's local fallback value. Coordinates are parsed as floats then converted to integers.
- It constructs `MapLight(x, y, id, distance, 0, false)` and adds it to map collection `F`.

### TMX parser: tile properties
- The same parser scans tile properties for key `light`. Its value is used as the light id.
- Tile coordinates are derived from tile indices multiplied by 32. The parser sets `nocturnal=true` when the light id string contains `lamp`; other ids in this path are not marked nocturnal by that condition.
- It constructs `MapLight` and adds it to the same `F` collection. The tile path also separately handles `torch` by creating a `Coords` entry for its associated map particle effect; this is a parallel visual effect, not the PointLight itself.
- Thus TMX object-layer lights and tile-property lights converge on the same MapLight runtime type, but their parameter defaults and nocturnal flag differ.

### MapLight construction and behavior
- `MapLight.<init>(IILjava/lang/String;IFZ)` stores `nocturnal` from its final boolean argument. It initializes x/y with a +64 offset, maps ids such as `torch` and `fire` to the default warm light type, and assigns a default radius of 300 when radius is zero.
- `MapLight.a(Lc/f;)` creates a `PointLight` (`Lc/d`) with 8 rays, the selected Color and radius, then registers it with the RayHandler through the PointLight superclass constructor.
- `MapLight.a()` updates an owner-bound source position, checks timed destruction, applies the nocturnal/day gate, and updates active lights only when a Player exists and the source is within 480 units. Position refresh is performed for owner-bound sources. Animated light variants update on a 0.14-second game-time cadence.
- Nocturnal gate is explicit: when `nocturnal` is true and `GameData.night` is false, it sets PointLight distance/radius to 0 and returns. The current source does not show a symmetric restoration in that branch; the later normal update path for active lights sets radius according to type. Verify actual behavior in a fresh runtime before assuming all transitions are symmetrical.
- Renderer `e/a/a/a.smali` iterates the map's `F` list each frame, removes destroyed/null entries and calls `MapLight.a()` on live entries. It then invokes `RayHandler.a()` after the update loop.
- `RayHandler.a(OrthographicCamera)` sets its camera/projection and renders each registered light mesh into the LightMap framebuffer, then runs the LightMap composition/blur path. `LightMap` owns two RGBA8888 framebuffers and shader programs including a multi-sample blur pass.

### Implications for WeaponEnchantmentFX
- Reusing the real PointLight is technically plausible, but creating a MapLight directly per frame is not acceptable: its constructor registers a mesh-backed light with RayHandler and its `b()` cleanup removes/disposes it. A weapon source needs one persistent instance and explicit lifecycle cleanup.
- The current `MapLight` is coupled to map collection `F`, map renderer update cadence, map-local coordinates and map unload/reload. A dedicated lightweight weapon-light manager should own a persistent PointLight and update its position/radius/color, or integrate a single MapLight instance into the existing map lifecycle with safe removal.
- `PointLight` constructor takes RayHandler, ray count, Color, distance, x, y. Its superclass registers itself in RayHandler. `MapLight` uses 8 rays.
- The light renderer runs as a separate LightMap pass. Need still verify exact composition ordering relative to the world Batch and the weapon overlay hook in the live render method before integrating; source inspection of the RayHandler method alone does not establish whether the weapon overlay is illuminated or occluded by the light pass.
- No code patch created in this research step. No Smali assembly, APK build or device test.


## Stage62 — native RayHandler weapon PointLight hook v1 (2026-12-02)

- Source audit confirmed `GameLevelRenderer` calls `RayHandler.a(OrthographicCamera)` to configure the camera, iterates and updates map `MapLight` instances, then calls `RayHandler.a()V` to render the LightMap. The main world Batch begins only after this light pass. Thus the weapon overlay hook executes later in the frame; a PointLight position published by the weapon renderer is consumed on the next RayHandler pass (normally one-frame latency).
- `RayHandler` is `Lc/f;`, `PointLight` is `Lc/d;`, `PositionalLight` is `Lc/e;`, and base `Light` is `Lc/b;`. Verified APIs: `PointLight.<init>(Lc/f;ILcom/badlogic/gdx/graphics/Color;FFF)V`, `PositionalLight.a(FF)V`, `PointLight.a(F)V`, and `Light.b()V` for removal/disposal.
- Prepared experimental archive `WeaponFX_RayHandlerLightHook_v1.zip`; SHA-256 `a05de0d3a6771f10877db7537582a25047b821c3111be8d1906a1aeccdfe9dca`.
- Patch changes only `smali/c/f.smali` and `WeaponFXLayerRenderer.smali`, and adds `WeaponFXLightRuntime.smali` plus the Stage61 `WeaponFXMath.smali` compatibility helper.
- Hook design: weapon renderer publishes the center of the current rendered layer rectangle after settings/mask gates pass. At the start of native `RayHandler.a()V`, helper maintains one 8-ray warm PointLight (radius 64) in RayHandler's normal registered-light collection. It updates position/radius in place, removes the light through `Light.b()` after 250 ms without a fresh weapon sample, handles RayHandler replacement, and clears static references after RayHandler disposal. No per-frame PointLight/Mesh creation.
- Position currently uses weapon layer rectangle center, not a calibrated grip or blade hotspot. This is a first test position only. The light pass is before the main world Batch; this adds world illumination but does not guarantee post-light shading of the weapon sprite itself. Verify on device before adjusting composition order.
- Static Python checks: exact hook counts, no remaining MathUtils reference in renderer, expected PointLight constructor/removal descriptors, timeout constant, and ZIP CRC PASS. **No Smali assembly, APK build, install or device test has been performed.** Treat as experimental; keep Stage60 WFXM and MaskCache unchanged.
- Installation overlays the archive on Stage61 MathUtils CompatibilityFix: replace `smali/c/f.smali` and WeaponFXLayerRenderer; add WeaponFXLightRuntime and WeaponFXMath. Rebuild with Apktool M before any device test. If assembly fails, capture exact file/line and do not install.


## Stable rollback checkpoint and Stage62 withdrawal (2026-12-03)

- User restored the game from a known-good backup after the experimental Stage62 v1 caused immediate process exit on launch.
- The newly supplied stable source archive is `EK ENB 3.0_src.zip`, SHA-256:
  `2ce4c4ee68a1d0c11ff8034c98fd3a9a3bf6b62e14715499ed3aa0ba0de2a01b`.
- Treat this archive as the current user-confirmed stable source checkpoint for subsequent work. It contains 5,042 ZIP entries. Do not mix Stage62 files into this baseline unless individually re-audited.
- Stage62 `WeaponFX_RayHandlerLightHook_v1.zip` remains withdrawn. Its known defects include unreachable `publishPosition(FF)V` in the renderer and unverified startup behavior. The diagnostic rollback-A patch was a test artifact only; user has since restored the stable backup. Do not treat Stage62 as installed or active.
- Previous bugreport analysis found an ANR dated 2026-11-24 in GLSurfaceView surface resize synchronization, but it does not establish the cause of the later Stage62 launch failure.

## Arbenos Might visual-effect investigation (2026-12-03)

### Supplied video observations
- User supplied `786163.mp4` (23.95 s, ~59.87 fps). The displayed sequence shows the skill activation notification, then a bright golden/orange character effect and a broad warm illuminated patch around the character in nighttime scenes.
- This is a visual observation only. The video does not prove whether the ground illumination is a native RayHandler PointLight, a large additive sprite/particle, or a combination.

### Source findings in the stable baseline
- `Character.z0()V` handles spell/skill identifier `arbenos_might`. It reads the skill rank and calls `Character.d(IF)V` with rank-dependent bonuses/durations:
  - rank branch 1: bonus 4, duration 20.0;
  - next rank branch: bonus 8, duration 25.0;
  - higher rank branch continues in the same method and must be transcribed from the exact Smali before changing mechanics.
- `Character.d(IF)V` sets `CharacterEffects.might_arbenos=true`, stores `mightBonus_arbenos`, and schedules `UNMIGHT_ARBENOS` using the actor's current time and supplied duration.
- `CharacterEffects` stores the active flag and bonus. Its strength aggregation includes `mightBonus_arbenos`; `SheetBonus` also applies it conditionally to a weapon-type branch. This is gameplay/stat logic, not lighting.
- `Character.b0()V` assembles transient actor effect regions. When `might_arbenos` or `might_prayer` is active, it obtains the loaded `damage` animation frame and adds its TextureRegion to the actor effect list. This is a confirmed sprite/effect rendering path. It is not evidence of a dynamic light object.
- `e/a/d/m1.smali` skill UI recognizes strings containing `arbenos`; this is UI classification and not the lighting implementation.
- No direct RayHandler/PointLight construction was found in the direct Arbenos state-setting path during this pass. Further trace is needed from the actor effect list consumer and particle/effect update path to determine the source of the broad illumination.

### Diagnostic patch
- Prepared `ArbenosMight_Diagnostic_v1.zip`, SHA-256:
  `d262bfa7a37a5d26ea4ee368f7e391332d89e5ea9dec5277812ca3a0594ff8b7`.
- Contains only:
  - `smali/net/fdgames/GameEntities/Character.smali`
  - `smali/net/fdgames/mod/weaponfx/runtime/ArbenosMightDiag.smali`
- Adds Logcat tag `ArbenosDiag` at `Character.d(IF)V` activation (bonus and duration) and at `Character.b0()V` when the Arbenos effect active state changes.
- No gameplay values, effect animation, particle, lighting or RayHandler logic are modified.
- Static structural inspection performed with Python. Smali assembly, Apktool M build, installation and device test have NOT been performed. Treat as a diagnostic candidate, not a verified installable patch.
- Expected capture: clear Logcat, activate Arbenos Might, wait for effect expiry, then export lines matching `ArbenosDiag`. Also record whether the broad ground illumination follows the active interval and whether it changes with map/time of day.
- Next research step: inspect the consumer of the `GameAssets.a` effect-region list populated by `Character.b0()V`, then trace the actual draw call and any particle/light registration. Compare this against the RayHandler map-light pass before deciding how to attach weapon illumination.


### Arbenos rank table correction
- Exact source lines in `Character.z0()V` show rank 1 -> bonus 4 / 20.0 s; rank 2 -> bonus 8 / 25.0 s; rank 3 -> bonus 12 / 25.0 s. The skill is then decremented through `SkillSet.k("arbenos_might")`.
- All three branches also call `Character.f(F)V` with the same duration, so that method must be traced separately; do not assume it is only a cosmetic timer.
