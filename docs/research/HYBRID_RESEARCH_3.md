# Hybrid Mod Research Journal — Volume 3

Continuation of the Hybrid-vs-active-mod research. Volume 1 preserves the initial inventory and feature-system research. Volume 2 preserves the combat feedback, damage and death-attribution audit. This volume revalidates the active render integration boundary against the newly supplied 2026-11-19 Smali archive.

## Scope and baseline

- Purpose: identify Hybrid mechanics that can be selectively adapted to the active Exiled Kingdoms: Enhanced Edition mod.
- Current active source: user-supplied `smali.zip`.
- SHA-256: `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.
- Size: 5,629,305 bytes.
- ZIP entries: 4,936; Smali files: 4,719; ZIP CRC passed.
- Prior active baseline used in Volume 2: SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- The prior archive binary is not mounted in this session. Therefore this pass does not claim a byte-level old-vs-new archive diff. It rechecks the relevant current files directly.
- Hybrid reference archive previously used by Volume 2: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`. Its binary is not mounted in this session; Hybrid-side behavior below is carried forward from the already documented exact-archive inspection, not freshly re-extracted here.
- Method: Python ZIP validation, full Smali string scan and direct inspection of current render classes. Read-only; no Smali edits, APK build or runtime test.

## Current active source: Character sprite rendering revalidation

### Concrete class path

- `MapSprite` defines the abstract Batch draw contract `a(Batch)V`.
- `MapActor` remains abstract and does not provide a concrete Batch draw implementation.
- `Character.a(Batch)V` is the concrete character sprite draw method.
- Both `Final/NPC` and `Final/Player` extend `Character` and inherit this draw method.
- The actual isometric map renderer is obfuscated `Le/a/c/a;`, source attribute `ADTIsometricTiledMapRenderer.java`. Its tile draw routine retrieves each visible `MapSprite` and dispatches `MapSprite.a(Batch)` polymorphically. The renderer is therefore not the named `net/fdgames/Render/GameLevelRenderer` stub.

### Current Character draw state composition

Current `Character.smali`:
- Size: 456,062 bytes.
- SHA-256: `c99123e8c1520f5c24547fca5125cdf89adafdc349b7704a3896ef29460b0684`.

Current `Character.a(Batch)V` performs these operations:

1. Draws selected/target marker content in its preliminary branch.
2. Applies the scene tint returned by `Le/a/c/a.f()`.
3. Applies the global alpha value from `GameAssets.b` when it differs from 1.
4. Iterates `GameAssets.a`, the actor's TextureRegion list, and draws each sprite layer.
5. For `t0() == true`, switches to the static semi-transparent dark Character color while drawing the sprite layers.
6. Restores the scene tint after the sprite loop / method path.

The base `Character.t0()` returns false. `NPC.t0()` overrides it using `CharacterSheet.Y()`; Player inherits the base behavior.

The current draw method has no HitFlash timestamp, intensity, flash color or CombatFx call. It must preserve scene tint, global alpha and NPC dark tint if a flash layer is ever added.

### Archive-wide absence scan

The 4,719 current Smali files were scanned case-insensitively for:
- `shake`
- `cameraShake`
- `screenShake`
- `trauma`
- `CombatFx`
- `drawFlash`
- `onHit`
- `onKill`

No matches were found. This supports the earlier conclusion that the active archive does not currently contain Hybrid's named CombatFx subsystem or an obvious named equivalent. It does not prove that no unrelated obfuscated implementation can affect the camera or character rendering.

## Current active camera lifecycle

Main renderer:
- Descriptor: `Le/a/a/a;`.
- Source attribute: `GameLevelRenderer.java`.
- Size: 86,919 bytes.
- SHA-256: `2a3e659cc80815b40058502f5c355d1d295ac936b98fbc59d019f8ad2d4b4b95e`.
- Camera field: `g: OrthographicCamera`.

The current render method has one `OrthographicCamera.update()` call at line 1231. The other occurrence in this class is in camera construction at line 3419.

Important ordering detail:
- The render method calculates/tracks the normal camera position and zoom before the update.
- Immediately after `camera.update()`, a HUD-mode branch can adjust `camera.position.y` using a UI-derived offset.
- Rendering then continues through the map renderer and the remaining world passes.

This post-update position adjustment is an important integration constraint. A shake implementation must not overwrite or accumulate the normal camera target or the later HUD offset.

### Camera shake adaptation boundary

Hybrid's documented implementation applies a temporary offset to the OrthographicCamera position immediately before `camera.update()`, then subtracts that same offset from the mutable position immediately afterward. The updated camera matrices retain the shaken view while the persistent position is restored.

For the active renderer, the corresponding narrow insertion boundary is around the single render-time update at line 1231, not the constructor update. If implemented later, the hook must:

1. Calculate the temporary shake offset from a monotonic wall-clock source, as Hybrid does, or explicitly choose another clock.
2. Add the offset to the current camera position immediately before the render-time update.
3. Call `camera.update()` with the temporary position.
4. Subtract exactly the same offset immediately after update, before the existing HUD-mode position adjustment.
5. Leave the normal camera tracking, zoom and HUD offset logic intact.
6. Clear or neutralize state on level transition, renderer replacement and disabled setting.

This is an integration design only. No camera helper or patch has been created.

## HitFlash adaptation boundary

Hybrid's documented `CombatFx.drawFlash` redraws the target actor's existing TextureRegions, temporarily using a silhouette shader when available and a blend-only fallback otherwise. It snapshots/restores Batch shader, blend functions and color, including an exception path.

The active common draw method `Character.a(Batch)` remains the narrowest shared place for a per-character flash because Player and NPC inherit it. However, it already composes scene tint, global alpha and NPC dark tint.

A safe future integration should not simply replace Batch color with white or draw a full-screen overlay. It should:
- keep per-target flash state outside Character's serialized schema, preferably in a new helper keyed by Character identity;
- compose the flash with the current scene tint/global alpha and preserve the NPC tint behavior;
- draw only the target Character's existing sprite layers;
- snapshot and restore Batch shader, blend source/destination functions and Color on every exit path;
- avoid replacing the active particle/sprite effect pipeline or the active CharacterEffects class.

The current active `Character.a(Batch)` is a suitable candidate boundary, but exact Smali insertion and register impact must be checked again if implementation is selected.

## Hybrid behavior carried forward from Volume 2

The following are findings from the previous exact Hybrid archive inspection, retained as reference rather than newly reverified against a mounted Hybrid ZIP:

- Hybrid `CombatFx.onHit(target, attacker, damage, critical)` ignores disabled state, null targets and non-positive damage; stores a short-lived per-target flash in a WeakHashMap.
- Ordinary hit intensity is 0.65, critical intensity 1.0; a new hit refreshes the target entry.
- Flash duration is 0.16 seconds, driven by `System.nanoTime()`, independent of game-time scaling/pause.
- Hybrid uses a silhouette shader when available and a lower-alpha blend fallback.
- Player damage at or above 12% of maximum HP can trigger shake; critical hits dealt by Player can request a smaller shake.
- Qualifying kills can request a larger shake through Hybrid's MobTactics path.
- Hybrid applies shake before camera update and restores the mutable camera position after update.

See Volume 2 for the original detailed call-path and threshold evidence.

## Integration assessment

| Component | Current active status | Porting assessment |
|---|---|---|
| FloatingText | Active obfuscated counterpart `Le/a/d/x;` already exists | Do not port Hybrid FloatingText |
| General particle/sprite effects | Active renderer already owns particle and SpriteEffect collections | Do not replace the active effects pipeline |
| HitFlash | No named CombatFx/drawFlash/onHit symbols; common Character draw path identified | Candidate for a small helper and narrow render hook |
| Camera shake | No shake-named symbols found; render-time camera update boundary identified | Candidate for a small helper around the existing camera update |
| CharacterEffects | Active and Hybrid schemas differ materially | Never replace wholesale |

## Evidence classification

### CONFIRMED from current 2026-11-19 Smali
- Archive SHA, size, entry count, Smali count and ZIP CRC.
- Current Character, MapActor, NPC, Player and main renderer file hashes.
- Player and NPC inherit Character.
- Character has the common Batch draw implementation and its current tint/alpha/NPC-state composition.
- Isometric renderer dispatches through MapSprite.a(Batch).
- Main renderer's render-time camera update and subsequent HUD position adjustment.
- No occurrences of the searched CombatFx/hit-flash/camera-shake identifiers in the current archive.

### CARRIED FORWARD from prior Hybrid archive inspection
- Hybrid CombatFx hit/kill thresholds, flash duration/intensity, WeakHashMap state, shader/blend restoration and camera shake envelope.
- Hybrid's call placement in its own Character, MobTactics and GameLevelRenderer paths.

### INTERPRETATION
- A new helper can add Hybrid-like HitFlash and camera shake without replacing active combat state or the existing general effects pipeline.
- The render-time camera update and Character draw method are the narrowest current integration boundaries identified.

### NOT VERIFIED
- Byte-level difference between the 2026-11-19 active archive and the previous 2026-11-17 active archive, because the previous ZIP binary is not mounted in this session.
- Fresh extraction of Hybrid source behavior, because the Hybrid ZIP binary is not mounted in this session.
- Runtime compositing, performance, camera behavior under all HUD modes and visual quality.
- Whether any unsearched obfuscated helper creates an unrelated visual shake/tint effect.

No Smali, assets, APK or gameplay state modified/tested.


## Hybrid archives recovered from the Project Library (2026-11-19)

A recursive Project Library inventory was performed, including nested folders. Eight archives whose names contain `_Hybrid` were found and materialized for direct inspection. All eight ZIP CRC checks passed.

| Archive | Bytes | Entries | SHA-256 |
|---|---:|---:|---|
| `smali_EK_Hybrid.zip` | 4,066,104 | 2,205 | `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1` |
| `rules_EK_Hybrid.zip` | 550,279 | 69 | `6e48b1dd46bbd214a593d8447ffe6a360c2786f282095db88952901874a79193` |
| `graphics_EK_Hybrid.zip` | 23,073,302 | 241 | `3cfa163e1ac3cad7f05df9c25142ef8f9fb0a967416982046696b46d55026168` |
| `tmx_EK_Hybrid.zip` | 15,292,915 | 321 | `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0` |
| `world_EK_Hybrid.zip` | 64,612 | 41 | `902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910` |
| `quests_EK_Hybrid.zip` | 574,104 | 770 | `004e911e5f6106ace0f7a20ac585f3d7f926ade86964af77ef5aa40fdbbaff66` |
| `ui_EK_Hybrid.zip` | 13,302,646 | 172 | `a23dbced460a2a06246cf894e938712f98d9b0a59df19b8400300dba45648ff6` |
| `particle_EK_Hybrid.zip` | 34,436 | 27 | `8b0386ce84aaa985e125271aeeb476bfecb666e064f44cf946c3461a485034d4` |

The Hybrid Smali archive hash exactly matches the Hybrid archive recorded in Volume 2. The files are now available for direct Python/ZIP inspection in this working session; the previous limitation about inaccessible prior-conversation attachments no longer applies to these eight Library archives.

## Hybrid enemy traits: MobQuirks architecture and all 39 trait labels

### Data model and assignment

Hybrid `MobQuirks` defines `COUNT=40`, with index 0 reserved for NONE and 39 actual named traits (IDs 1–39). The Mob record stores two primary slots, `quirk1` and `quirk2`, plus an `extra` bitmask for IDs 30–39. `all()` returns the combined active trait list; `has()` checks both primary slots and the extra bitmask; `give()` adds only extra-bitmask traits in the 30–39 range.

Assignment is deterministic per spawn through `MobAbilities.stableRoll(spawn, key)`, not a fresh unconstrained random roll on every load:
- Explicit champion spawn IDs are mapped to two fixed traits, receive +25 to the mob HP-percent modifier, and may receive a third fixed trait from the `THIRD` map.
- Ordinary assignment is skipped for tier 4+, forced/unique cases, and spawn IDs classified as plain beasts.
- Otherwise the stable `quirk` roll is compared with a family-specific `MobProfiles.quirkChance()` threshold.
- The stable `quirkpick` roll selects a family weakness on one quarter of outcomes when that family has weaknesses; otherwise it selects from the family's strength list. Thus the normal random path assigns one primary quirk, not an arbitrary collection of several.
- Hardy and Ancient add further HP-percent bonuses. Loose Bones initializes a tier-dependent number of reassemblies. Rock adds a ranged `rock` ability if the mob does not already have a throw ability.

### Player-facing trait catalogue

The following names and descriptions are read from Hybrid `ui/strings/strings.txt`. They are presentation text, not a substitute for the executable mechanics; exact behavior is implemented across MobQuirks, MobAbilities, MobTactics, Nemesis and WorldAnswer.

| ID | Trait | Hybrid description (Russian localization where supplied) |
|---:|---|---|
| 1 | Hardy | Здоровья заметно больше, чем у сородичей |
| 2 | Vicious | Бьёт сильнее обычного |
| 3 | Nimble | Двигается быстрее |
| 4 | Scarred | Получает меньше урона от всего |
| 5 | Limping | Двигается медленнее |
| 6 | Old | Медлительный, бьёт слабее и получает больше урона |
| 7 | Thief | Крадёт золото при ударе и пытается сбежать с ним |
| 8 | Coward | Убегает, когда сильно ранен |
| 9 | Rock | Бросает камни издалека |
| 10 | Rabid | Укус может отравить |
| 11 | Lone | Свирепеет, когда рядом нет сородичей |
| 12 | Frenzy | Ниже половины здоровья атакует гораздо быстрее |
| 13 | Thick Hide | Оружие ранит слабее; магия и стихии работают полностью |
| 14 | Potent | Каждый удар отравляет |
| 15 | Skittish | Очень быстрый, его трудно догнать |
| 16 | Veteran | Вблизи оружие ранит слабее; лучше бить издалека или магией |
| 17 | Berserk | Раненый бьёт гораздо сильнее |
| 18 | Loose Bones | Рассыпается и снова поднимается несколько раз |
| 19 | Rusty | Ржавый клинок временно ослабляет броню |
| 20 | Bloated | При смерти выпускает ядовитое облако |
| 21 | Wailing | Вой замедляет противника |
| 22 | Fading | Часть ударов проходит сквозь него; помогает магия |
| 23 | Fast Heal | Быстро лечится; огонь или яд временно останавливают лечение |
| 24 | Unstable | Взрывается при смерти |
| 25 | Overcharged | Атакует быстрее и иногда наносит электрический урон |
| 26 | Ancient | Очень высокий запас здоровья |
| 27 | Mana Shield | Щит поглощает начальный урон |
| 28 | Brittle | Оружие наносит ему больше урона |
| 29 | Rotten | Огонь наносит ему значительно больше урона |
| 30 | Mimic / Battle-reader | Запоминает повторяющийся приём и уклоняется от следующего повторения |
| 31 | Deserter | Исчезает тяжело раненным и может вернуться сильнее |
| 32 | Summoner | Дважды за бой призывает сородичей |
| 33 | Avenger | Гибель союзников поблизости лечит его и усиливает атаки |
| 34 | Pack Leader | Усиливает ближайшую стаю; после смерти вожака стая ненадолго рассеивается |
| 35 | Banner | Ставит знамя, усиливающее защиту и атаку союзников рядом |
| 36 | Undying | Один раз восстаёт после смертельного удара, кроме огня и святого урона |
| 37 | Reflector | Возвращает заклинателю четверть урона заклинаний |
| 38 | Shell | Снижает урон от текущего противника; уязвим сбоку и сзади |
| 39 | Fear Fire | Огонь заставляет его бежать несколько секунд |

### Executable behavior boundaries confirmed in MobQuirks

- `offense()`, `defense()`, `attackSpeed()` and `moveSpeed()` apply trait modifiers to the mob's combat sheet/attack calculations.
- `onHit()` implements several on-hit effects, including toxic damage-over-time, armor shredding, slowing and proc-based shock damage.
- `onDeath()` handles stolen-gold return and death-triggered effects such as Bloated/Unstable.
- `tick()` performs Fast Heal once per second, healing 2% max HP when allowed; the code checks `noRegenUntil`, and damage/fire paths can suppress healing.
- `shield()` implements Mana Shield as a separate shield-HP pool initialized to 20% max HP (minimum 5); absorbed damage is subtracted before normal damage, and the shield breaks once depleted.
- `reassemble()` consumes a remaining Loose Bones resurrection count.
- `undying()` permits one resurrection unless the last hit type was Fire or Spirit.
- `read()` implements Mimic/Battle-reader against Player or companion DamageData, ignores proc-generated DamageData, and tracks repeated move keys before triggering the “Saw it coming!” response.
- `fightTick()` handles Deserter and Summoner state transitions; `summon()` creates one or two temporary NPC minions depending on champion/Nemesis status.
- Packleader, Banner, Avenger, Reflector, Shell and Fear Fire are not merely labels; their hooks are spread across aura, defense, on-hit, death and combat-tick methods.

### Integration dependency: MobAbilities

`MobQuirks` is not an independent plug-in class. Its runtime record is `MobAbilities$Mob`, stored in Hybrid's `CharacterEffects.mob` field. `MobAbilities.ensure(NPC)` lazily creates that record, determines hostile/family/tier state, builds family abilities, applies elite selection, then calls:
- `MobQuirks.setUp()`
- `Nemesis.setUp()`
- `WorldAnswer.setUp()`

The Hybrid `MobAbilities$Mob` object contains the trait slots/bitmask, ability list, family/tier/hostile state, minion list, combat counters, cooldowns, and state used by Nemesis, MobTactics and WorldAnswer. `MobAbilities` itself is 219,840 bytes in this archive. This is a substantial coupled enemy-system framework, not a small self-contained trait table.

## MobTactics: tactical AI and elemental adaptation

Hybrid `MobTactics.tick(NPC, AI, MapActor)` runs only for an ensured hostile mob with a Character target. It uses per-mob `MobTactics$Tactics` state stored inside `MobAbilities$Mob`. Confirmed behaviors include:

1. **Combat potion animation/heal:** humanoid family, tier >= 1, once per mob, below 35% current HP, and not busy. The NPC stops, plays a one-second encounter animation, displays `MOB_POTION`, then heals 30% of max HP. The timer is stored in `potionUntil`; `potionUsed` prevents another use.
2. **Fleeing:** cowardly mobs may retreat when below a health threshold. The quirk Coward uses a 50% threshold, the generic coward profile uses 25%, and Fame's flee bonus is added. `MobProfiles.neverRuns(spawn_id)` can veto fleeing. The flee state lasts four seconds, with movement orders at half-second intervals and a retry delay.
3. **Target selection:** ranged mobs and Bandits of tier >= 1 periodically search for a weaker enemy within 256 map units and retarget.
4. **Kiting:** ranged tier >= 1 mobs may move away when the target is closer than 72 units, with a five-second readiness interval and a 0.9-second kite window.
5. **Unreachable-target sprint:** when the target remains more than 160 units away for over three seconds, eligible tier >= 1 mobs can sprint for two seconds, with a ten-second cooldown. Some family profiles veto this behavior.
6. **Flanking/surrounding:** eligible mobs attempt to take a surround position when multiple allies are already attacking and the target is outside immediate attack range.
7. **Help call:** `WorldAnswer.callHelp()` is consulted during the combat tick.

Separate from movement tactics, `MobTactics.adapt()` tracks positive non-Normal damage types for tier >= 2. After four hits of the same damage type, that type becomes adapted; subsequent damage of that type is reduced to 75% of its prior value. The adaptation state is per MobTactics record.

### Critical distinction: Hybrid's "potion" vs the active mod's actual consumables

Hybrid's `MobTactics` potion branch does **not** read an inventory, select an item ID, decrement a quantity, or call the game's item-use path. It is a timed AI healing action with a potion message/animation and a direct heal of 30% max HP after one second.

The current active mod has a separate, already-integrated consumable system:
- Active `Rules/Spawn.smali` adds a `consumables:String` field; Hybrid `Rules/Spawn.smali` has no such field.
- Active `NPC.smali` has `battleConsumables:HashMap` and `lastConsumableUseTime`; Hybrid NPC has neither.
- Active `mod/AIWrapper.smali` parses spawn consumables as `itemId:count;itemId:count`, applies the configured HP/mana potion values, writes a combat log entry, decrements/removes the stored count, and enforces a three-second cooldown.
- The active `PatrollerAI` calls `AIWrapper.tryUseConsumableWithCooldown(NPC)` in its combat-state update. The current active AI also contains existing `MobBrain` hooks and V5 decoy/smoke handling.

Therefore Hybrid's timed heal is not a replacement for the active mod's consumable inventory behavior. If the tactical AI is ever adapted, both mechanisms must be evaluated separately; do not remove or overwrite `AIWrapper`, `Spawn.consumables`, `NPC.battleConsumables`, or the active PatrollerAI hook.

## Active-vs-Hybrid compatibility findings

Current active baseline: `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`.

| Component | Hybrid | Current active mod | Consequence |
|---|---|---|---|
| `CharacterEffects.mob` | Present, transient | Absent | MobAbilities cannot be copied unchanged; its storage dependency must be designed explicitly |
| `Spawn.consumables` | Absent | Present | Active spawn schema has a custom consumable extension |
| NPC consumable fields | Absent | `battleConsumables`, `lastConsumableUseTime` present | Preserve active potion state |
| AIWrapper | Absent | Present, called by active PatrollerAI | Preserve actual configured consumable use |
| MobAbilities / MobQuirks / MobTactics | Present as large coupled system | No matching named classes or direct symbol references | Selective port needs a new integration layer, not class replacement |
| PatrollerAI | 55,918-byte expanded Hybrid implementation | 15,723-byte active implementation with MobBrain/AIWrapper hooks | Never replace wholesale |
| CharacterEffects schema | Different field model | Active-only elemental/status fields remain | Never replace wholesale |

Current active file hashes used for this comparison:
- `CharacterEffects.smali`: `81d19e40fef14068066c9e9ed25ec5b171c95f962601079db11c2ba74a77dcf2`
- `Spawn.smali`: `32a1b9332b05b9927e498f1ec4b421da5ca44ac82417549e284fefa404f75d71`
- `NPC.smali`: `6597e7f06f20916049e0a86bba082030227b1d5f505af052c48111e2b3c8a444`
- `PatrollerAI.smali`: `e503c902d07797c058199d6686e4fc1bcbfdb20f66bdd4c2f21936956e3e5464`
- `mod/AIWrapper.smali`: `2de9c58e6d678103f99de09f33814ef60cc81d47bd627c312f7d566db1d00899`

### Porting assessment

- **Do not port the full Hybrid MobAbilities/MobQuirks/MobTactics stack as a block.** Its state, spawn-family classification, ability catalog, elite/Nemesis/WorldAnswer initialization, damage hooks, death hooks and AI tick integration are coupled.
- A small selection of quirks can be implemented independently in new helper state, but each must be traced to its full lifecycle (spawn assignment, combat effects, death, re-spawn/save semantics and UI text).
- A tactical AI helper is a more plausible incremental candidate than replacing PatrollerAI, but its invocation must coexist with active AIWrapper consumables, MobBrain hooks, and V5 decoy/smoke behavior.
- Preserve the active mod's actual item-backed enemy consumables. Hybrid's scripted 30%-max-HP heal is an additional optional behavior, not an equivalent implementation.

## Evidence classification for this pass

### CONFIRMED from recovered Hybrid archives
- Eight `_Hybrid` archives were found in the Project Library, materialized and ZIP-validated; hashes and entry counts are recorded above.
- MobQuirks IDs, bitmask storage, deterministic assignment path, champion overrides and family-based strength/weakness selection.
- All 39 trait labels and player-facing descriptions in Hybrid UI strings.
- MobAbilities.ensure initialization order and MobQuirks/Nemesis/WorldAnswer setup calls.
- MobTactics potion, flee, retarget, kite, sprint, flank and elemental adaptation branches.
- Hybrid MobTactics potion does not consume an inventory item.

### CONFIRMED from current active 2026-11-19 Smali
- Active CharacterEffects has no `mob` field.
- Active Spawn and NPC include the custom consumable fields.
- Active AIWrapper parses, applies and decrements configured consumables and has a three-second cooldown.
- Active PatrollerAI calls AIWrapper in its combat update and contains active MobBrain/V5 integrations.
- No matching named MobAbilities/MobQuirks/MobTactics/WorldAnswer/Nemesis classes or references exist in the active archive.

### NOT VERIFIED
- Runtime behavior or balance of any Hybrid quirk/tactical behavior in the active mod.
- Exact compatibility of any Hybrid family/ability tables with the active mod's current rules data.
- Whether every Hybrid quirk string is shown for every mob/UI configuration.
- Whether the active custom consumable thresholds are ideal; this pass records implementation behavior, not a balance recommendation.

No Smali, rules, graphics, TMX, APK or gameplay state was modified.


## Nemesis: persistent champion rivalry and learning loop (2026-11-19)

### Identity and persistence

- A Nemesis is not a generic NPC tag. `Nemesis.isNemesis(NPC)` compares the NPC's `spawn_id` against the currently selected Nemesis spawn ID.
- The candidate IDs come from `MobQuirks.CHAMPIONS`; the map keys are sorted lexicographically to form a stable ordered list, and a persisted integer ID selects one entry.
- Nemesis state is stored through `Settings.getGlobalVariable/setGlobalVariable`, not inside the NPC object or ordinary level state.
- Each key is namespaced with a derived value based on the current Player name and `SkillSet.randomSkillSeed`, then prefixed `NEM_<derived>_`. This separates rivalry state between player identities/seeds in the settings store.
- Persisted fields include selected champion ID, rank, adaptation type, kills, fled count, escaped count, move hash, next eligible ambush time and slain count.

### Rank, power and learned traits

When `MobAbilities.ensure()` initializes the selected Nemesis:
- `MobAbilities$Mob.champion` is set.
- The spawn's fixed Champion quirks are loaded.
- Current Nemesis rank is copied into the Mob record.
- The rank-indexed `MobQuirks.NEMESIS_LEARNS` entries are granted as extra quirks.
- HP-percent modifier becomes at least 25, then increases by 15 per Nemesis rank.
- NPC level is raised relative to the spawn's original max level and current Player level, capped by the Nemesis rank progression.

Rank is clamped to 1–5 while active. The UI strings describe the Nemesis as learning another trick with each rank.

### How the Nemesis learns from a fight

- `Nemesis.recordHit()` records positive damage by DamageType ordinal only when the target Mob is a Champion and the source is Player or a Companion. It also records the engagement time.
- `Nemesis.defense()` checks the persisted adaptation DamageType. When the incoming DamageType matches, it returns a -0.4 modifier, i.e. a 40% reduction contribution in the MobAbilities defense calculation.
- `MobTactics.adapt()` separately adapts ordinary tier-2+ mobs after four repeated positive hits of the same non-Normal DamageType, with a 25% reduction. This is distinct from the Nemesis's between-encounter 40% learned resistance.
- `Nemesis.remember()` chooses the DamageType that dealt the most total damage in the previous encounter and stores that as the next adaptation. It also stores the last repeated move key recorded by the Mimic/Battle-reader trait.
- The stored move hash and adaptation are presented in the Nemesis intro/history UI.

### Death, escape and reward state transitions

- If a Champion/Nemesis kills the Player, `Player` calls `Nemesis.onHeroDeath(player, killerId)`. The method uses the actual killer when it is a Champion; otherwise it searches for a recently engaged Champion within a 10-second window and 900 map units. It then records the Nemesis encounter as a Player defeat.
- When the Player leaves an area, `Nemesis.onHeroLeavesArea()` searches for a Champion engaged within the previous 8 seconds and within 700 map units. If the Champion remains alive with at least 25% HP and a higher HP fraction than the Player, the encounter is recorded as the Player fleeing.
- A Champion that escapes through the Deserter path also calls `Nemesis.escaped()`; the Nemesis rank rises (maximum 5), escaped count is incremented, learned damage/move data is saved and a new ambush cooldown is stored.
- Killing the active Nemesis resets its active ID/rank/adaptation/kill/flee/escape/move fields and increments the total slain counter. If a Player object is available, reward gold is calculated as `rank * 400 + (kills + fled) * 150`; item ID 8840 (`0x2288`) is added as the trophy when that item exists.
- The Nemesis's rank therefore grows through defeating the Player, escaping from the Player, or being allowed to desert; the final kill closes the active rivalry and grants rank/history-scaled rewards.

### Ambush scheduling

- `Nemesis.onAreaEntered()` only schedules an ambush if a Nemesis is active, Nemesis intro is enabled, and the persisted `next` time has elapsed.
- It rolls 1–100 and accepts values <=35 (35%); the scheduled delay is 4–10 seconds in the current game-time clock.
- The global `Nemesis.tick()` is called from Hybrid `Player` update. It pumps MobIntro, calls `DungeonTrials.tick()`, detects area transitions and executes due ambushes only when the target area still matches and the level is not paused.
- `ambush()` refuses to spawn if the same Nemesis is already alive in the area, or if there are no other living hostile MobAbilities records. It finds a free spot near the Player, creates the NPC from the selected champion Spawn, tags it `nemesis`, creates AI, makes it visible, notifies it of the Player, persists a ten-minute next-ambush time and initializes its MobAbilities record.
- This is a multi-system lifecycle: Player update, area transition, Settings persistence, champion spawn table, MobAbilities initialization, AI creation, MobIntro UI and DungeonTrials tick.

### Integration implications

Nemesis is a strong long-term feature candidate but not a standalone spawn-on-timer helper. It depends on:
- stable Champion spawn IDs and fixed Champion quirk definitions;
- MobAbilities/MobQuirks runtime state and damage-type counters;
- Player death and area-leave callsites;
- Settings global variables with per-character namespacing;
- a global update tick and area-transition detection;
- NPC free-space placement, AI creation and intro UI;
- trophy item data and reward handling.

A selective port could start with persistent rivalry state and rank progression, but it would need a deliberate replacement for the Hybrid MobAbilities record and an audit of active Player death/area-leave paths. Do not copy Hybrid Player wholesale.

### Evidence classification

**CONFIRMED from Hybrid Smali:**
- Settings-backed, per-player/seed namespaced Nemesis state.
- Rank 1–5, champion selection via sorted CHAMPIONS map keys, rank-scaled HP/level and learned quirks.
- Damage-by-type accumulation for Player/Companion hits.
- 40% Nemesis adaptation versus the separate 25% MobTactics adaptation.
- Player-death, area-leave, deserter-escape and Nemesis-death transitions.
- 35% area-entry ambush roll, 4–10 second delay, hostile-presence gate and ten-minute next-ambush cooldown.
- Nemesis death reward formula and trophy item ID 8840.
- Global tick is called from Hybrid Player update and also advances DungeonTrials.

**NOT VERIFIED:**
- Actual in-game frequency/balance of ambushes and rank progression.
- Whether every champion spawn key remains valid in the supplied active mod's current bestiary.
- Whether item 8840 exists with the same meaning in the active rules data.
- Runtime persistence behavior across multiple characters/save slots.

No code, data, APK or gameplay state was modified.


## Blood Moon: recurring global time event (2026-11-19)

### Schedule and activation

Hybrid `BloodMoon.isBloodNight(gameTime)` derives the game-day index using 1,080 game-time minutes per day and divides the day into 45-minute segments. Dusk is segment 21 (21:00); dawn is segment 5 (05:00). The active interval is 21:00–05:00, attributed to the day on which the night began. It is a Blood Moon night when that day index modulo 5 equals 4: one scheduled night every five in-game days.

The event is mechanically active only when both conditions are true:
- the game clock is in the scheduled Blood Moon night;
- the current GameMap is outdoors.

The Player update calls `BloodMoon.tick(player, delta)`; it checks once per accumulated second and announces rise/fall only when the active state changes. The ambient renderer values vary by time segment and return null when the event is inactive.

### Mechanical effects

- Enemy damage multiplier: 1.25 while active.
- XP adjustment: round(base XP × 1.5).
- Kill drops are evaluated only for a non-null NPC and Player, non-summoned NPCs, while Blood Moon is active.
- A candidate NPC is ignored if its level + 4 is below the Player level.
- Weak monsters and NPC race are excluded. Below level 10, no shards. Bosses drop 5 shards; minibosses 3; strong monsters at level 10+ drop 1 or 2 (60% chance of 2); other eligible monsters at level 12+ have a 25% chance of 1.
- Shard item ID is 8870 (`0x22A6`); the code creates a quantity list and sends it through the normal Ground Loot drop call at the NPC's position.

### Porting boundary

Blood Moon is comparatively self-contained at the rules level, but its full experience still depends on:
- the game-time scale and Player update tick;
- outdoor map state;
- enemy damage and XP award hooks;
- NPC kill attribution/drop path;
- ambient visual/color integration;
- item ID 8870 and its exact active item-data definition.

The schedule can be reproduced in a new helper, but the reward must not be copied until the active item database confirms the shard item and its intended identity/stackability. The current active Smali archive alone does not contain the active item text data.

## Dungeon Trials: per-dungeon challenge and boon progression

### Eligibility and persisted state

- A trial can be offered only on an indoor, non-house map with at least six eligible hostiles.
- Eligible hostiles are living, non-disabled NPCs that are not summoned, not companions, and whose `MobAbilities.ensure()` record is hostile.
- State is stored per area through GameVariables keys of the form `GL_dng_<key>_<area>`. State values are: UNSEEN=0, DECLINED=1, ACTIVE=2, DONE=3, FAILED=4.
- Trial kinds are selected from three options: clear, flawless/no death, and speed/time limit.
- The offer opens `DungeonDialog`, pauses the level, and includes a `DungeonTrials.Brief` snapshot of hostiles, average level and the quirks present in the dungeon.
- If the dialog cannot be shown because another MobIntro is active, the offer is delayed and retried.

### Trial rules

- Clear: eliminate at least 90% of the original hostile count. The threshold is calculated as a ceiling of total × 0.90; it does not require every last hostile to die.
- Flawless: any Player death while the trial is active marks the per-area failure flag; the next progress check fails the trial.
- Speed: complete the 90% clear threshold within `max(180 seconds, original hostile count × 30 seconds)`.
- Progress is checked during the global DungeonTrials tick. Leaving an area while active changes that area's state back to DECLINED/abandoned, allowing a later attempt. A failed attempt remains FAILED until the state flow offers another attempt.
- Completion sets DONE, increments the completed counter and schedules a reward dialog.

### Boons

The reward dialog offers three boon choices, selected from the dungeon's hostile-family composition. The ten boon slots are:
- general character modifiers: attack speed, HP, critical, armor and movement speed;
- damage bonuses against Undead, Beasts, People and Monsters.

Boon levels are stored per area as GameVariables and their values are multiplied by a per-boon STEP table. The effects are read from CharacterSheet hooks; the family-specific damage boons are applied in `DungeonTrials.outgoing()` only when the Player is the damage source and the target is an NPC with a resolved MobAbilities family. It increases outgoing damage by `(100 + boonValue) / 100`.

The trial reward is therefore a persistent, area-scoped progression layer, not a one-time chest reward.

### Porting boundary

Dungeon Trials depends on:
- a reliable definition of indoor dungeon vs house vs outdoor maps;
- hostile NPC classification and family data from MobAbilities;
- per-area GameVariables persistence;
- Player death and area-transition hooks;
- periodic global tick and time source;
- DungeonDialog/MobIntro UI arbitration;
- CharacterSheet recalculation and outgoing damage hooks.

The challenge state/progress engine is more separable than the family-based boon engine. The latter currently depends directly on Hybrid's MobAbilities family taxonomy and would need an active-mod mapping.

## World Events: data-driven event catalogue and dynamic instances

The Hybrid archive contains separate classes for the event definition catalogue and the live event instance:

- `WorldEvent` is a definition record: id, rarity, name table, primary/secondary spawn IDs, allowed locations, minimum/maximum Player level, drop table and localized title/text.
- `WorldEvents` holds the definition/location catalogues. `pickRandomEvent()` rolls a rarity, filters definitions by exact rarity and Player-level range, then picks a random eligible definition. If a rarity has no eligible entries, it falls back one tier at a time (Ultra Rare → Rare → Uncommon → Common).
- `DynamicEvent` is a generated instance with event_id, location_ID, generationDate, expirationDate, knowledge, generated name and loot seed. It exposes duplicate/location lookup helpers and spawn-ID accessors.
- `EventLocation` stores a location ID and localized knowledge text. `WorldEvents.describeLocation()` resolves region/local-area/event-location descriptions according to the requested knowledge tier.

The recovered `world/events.txt` uses the columns:
`id, rarity, nameTable, spawn_id, spawn_id_2, locations, minlevel, maxlevel, title, title_ES, text, text_ES`.
The recovered `world/event_locations.txt` contains location IDs and localized knowledge strings.

**Important boundary:** the inspected `WorldEvents.pickRandomEvent()` is a catalogue selector, not the complete scheduling/creation lifecycle. The exact active call chain that creates, persists, expires and resolves `DynamicEvent` instances still needs to be traced before deciding which part is suitable for porting.

## Comparative porting priority after this pass

| Hybrid system | Porting outlook | Main dependency/risk |
|---|---|---|
| Blood Moon | Relatively compact candidate | Game clock, outdoor detection, XP/damage/drop hooks, shard item data |
| Dungeon Trials | Medium/large feature candidate | Per-area state, death/leave lifecycle, UI, MobAbilities family taxonomy and boons |
| World Events | Catalogue/data layer understood; lifecycle still open | Need trace DynamicEvent creation, persistence, expiration and spawn/drop pipeline |
| Nemesis | Large integrated feature | Champion/quirk/ability model, persistent Player-scoped state, death/leave/area tick and UI |
| MobQuirks/MobTactics | Large integrated feature | MobAbilities record, damage/death/AI hooks, current active consumables and AI extensions |

No code, rules, graphics, TMX, APK or gameplay state was modified.


## Correction: World Events are already integrated in the active mod (2026-11-19)

The previous section described Hybrid's World Events architecture but left the active-mod status open. Direct comparison against the current 2026-11-19 active Smali resolves that question: **the active mod already contains the World Events catalogue and DynamicEvent runtime system. This is not a missing Hybrid feature to port.**

### Structural comparison

The active archive contains all four matching classes:
- `GameWorld/WorldEvents.smali`
- `GameWorld/WorldEvent.smali`
- `GameWorld/DynamicEvent.smali`
- `GameWorld/EventLocation.smali`

The active and Hybrid versions have matching field layouts and matching method counts for these classes. The active methods are obfuscated (`a()`, `b()`, etc.), but their class structure and inspected responsibilities correspond to the Hybrid named methods. Active WorldEvents loads the same two resource paths:
- `data/world/event_locations.txt`
- `data/world/events.txt`

### Active DynamicEvent generation lifecycle

The active implementation was traced beyond the catalogue selector:

1. Active `GameData.a(float)` advances game time and runs its hourly world-maintenance branch when at least 45 game-time minutes have elapsed.
2. That branch calls `GameData.f()`, the DynamicEvent generation routine.
3. `GameData.f()` first removes expired DynamicEvents.
4. A new event is considered only when Player level is at least 11, fewer than two DynamicEvents are active, and the 1–100 roll is <=3 (3% per eligible hourly check).
5. It creates a DynamicEvent candidate and retries while it is duplicate or its location is already occupied, with a maximum of 100 candidate attempts.
6. The constructor selects a level-eligible WorldEvent through the active WorldEvents catalogue, selects one of its allowed locations, generates a name from its name table, creates a loot seed in the 1–999 range, sets generationDate to current game time and expirationDate to 4–8 in-game days later (4–8 × 1,080 game-time minutes). Knowledge starts at zero.
7. Valid instances are stored in `GameData.dynamicEvents`. Separate GameData methods prune expired events and remove events by location.
8. Active `MonsterSpawn` reads event location/spawn selectors and resolves the DynamicEvent's primary/secondary spawn ID and generated name. The active Chronicle and event UI paths read the DynamicEvent's knowledge/title/text.

### Revised disposition

- **CONFIRMED: World Events catalogue and DynamicEvent lifecycle are already present in the active mod.**
- Do not port Hybrid WorldEvents/DynamicEvent classes or replace their active equivalents.
- The remaining legitimate comparison is the exact active `data/world/events.txt` and `event_locations.txt` dataset versus the recovered Hybrid dataset. The active rules/world data files are not part of the current Smali ZIP, so their values cannot be compared in this pass.
- Future work should inspect whether Hybrid's event definitions add new event records or location knowledge only, not reimplement the engine.

This supersedes the earlier “World Events lifecycle still open” wording in this volume. The engine lifecycle is now traced; only active-vs-Hybrid data differences remain unverified.


## WorldAnswer: equipment-power scaling, elite selection and enemy boons (2026-11-19)

### Difficulty power model

Hybrid `WorldAnswer.power()` is Player level plus an equipment-derived bonus:
- It scans equipped ItemPowers.
- Tier 1 powers contribute 10% × their power factor.
- Tier 2 powers contribute 20% × factor.
- Tier 3+ powers contribute 15% × factor, or 50% × factor when awakened.
- The rounded total bonus is clamped to 0–4.
- The result is cached by Player level and game time for two seconds.

Difficulty mode is derived from GameData's difficulty level. The helper maps the configured difficulty into numeric modes 0, 1 and 2; the corresponding localized mode names are in Hybrid strings. In the inspected calculations, mode 0 disables the level-gap HP/damage scaling, mode 1 uses factor 1.0, and mode 2 uses factor 1.15.

The level-gap term is:
`steps = clamp(power - enemyLevel - 2, 0, 10)`.

For a hostile Mob:
- extra HP is approximately `steps × 10%`, multiplied by the mode factor; tier-0 mobs receive one third of that amount.
- extra damage is approximately `steps × 8%`, multiplied by the mode factor; tier-0 mobs receive one third.
- separate carried-item boons can add further HP/damage/defense effects.

This is a player-power-versus-enemy-level scaling system, not simply a global difficulty multiplier.

### Elite generation and affixes

`MobAbilities.ensure()` handles elite assignment during lazy Mob initialization. It only attempts ordinary elite assignment for eligible hostile mobs:
- tier 2 mobs are eligible by default;
- tier 1 mobs become eligible when `WorldAnswer.ordinaryElites()` is true (power >=12);
- summoned, companion, forced/special and plain-beast cases are excluded by the surrounding initialization conditions.

Elite chance is based on WorldAnswer power:
- power >=25 uses a 20% base;
- power >=20 uses a 17% base;
- lower power delegates to `MobAbilities.eliteChance(power)`;
- mode 0 scales the chance to 60%; mode 2 scales it to 140%.

A stable per-spawn roll selects one of seven affixes. The current code stores affix IDs 1–7 and assigns an HP-percent modifier of 40 for affixes 1–6, or 100 for affix 7. It also raises visual scale to 1.12 relative to the Spawn's configured size.

Hybrid UI descriptions identify the seven affixes as:

| ID | Name | Player-facing behavior |
|---:|---|---|
| 1 | Furious | Hits much harder |
| 2 | Armored | Takes less damage |
| 3 | Swift | Moves much faster |
| 4 | Vampiric | Heals itself with every hit |
| 5 | Frost-touched | Hits can slow the Player |
| 6 | Blazing | Hits can set the Player on fire |
| 7 | Brutal | Giant with much more health |

The executable affix modifiers are distributed through MobAbilities damage, defense, speed and on-hit paths; the names/descriptions are localized UI strings, not the complete implementation.

### Item-power carriers and boons

`WorldAnswer.setUp()` can assign an eligible hostile NPC a carried ItemPowers item, which it drops on death if `NPC.rewardsLoot()` is true.

Carrier setup requires:
- WorldAnswer power >=3;
- ItemPowers not disabled;
- a permitted MobAbilities family;
- the mob is not a summoned NPC or companion;
- a stable per-spawn `carry` roll below its tier/champion-based chance.

Base carry chances are 1% for tier 0, 3% for tier >=1, 25% for an Elite, 40% for tier >=3, 60% for tier >=4, and 100% for Champion/Nemesis. Difficulty mode 0 multiplies by 0.8; mode 2 multiplies by 1.25; the result is capped at 100%.

The carrier selects an ItemPowers entry whose item value falls between roughly one fifth of the value cap and the cap. Higher-tier powers are restricted to stronger mob classes; caster families are matched to staff/wand items, and non-casters to the corresponding non-caster item categories. The selected item ID is stored in `MobAbilities$Mob.carry`; the selected ItemPowers rules are translated into a mob boon.

Observed boon categories include:
- elemental retaliation (a proc DamageData sent back to the attacker);
- leech/healing based on incoming damage;
- slowing the Player;
- guard/damage reduction;
- extra damage;
- extra HP.

The boon strength is increased for high-tier carried powers (`boonGreat`). The NPC announces its carried item when struck by the Player/party; on death, the item is dropped through the normal Ground Loot path and logged.

### Additional WorldAnswer combat hooks

- **Wound:** in non-easy modes, eligible hostile mobs can apply a temporary healing reduction to the Player/party. Chance varies by Nemesis/Champion/tier/Elite/family and difficulty mode. The reduction is applied through `SkillRuntimeV5.healingReduction(..., 6 seconds, "wa_wound")`.
- **Tenacity:** tracks repeated crowd-control effects per Mob, with per-effect counters and expiry windows; repeated CC duration is progressively reduced. Higher tiers, elites, champions and Nemesis have stronger resistance factors.
- **Call for help:** in eligible modes, when a mob drops below 50% HP, it can call up to two allies (four in mode 2) within 448 units. It only affects living, non-summoned, non-companion, not-yet-aggressive NPCs in the same tactical group that are hostile to the Player. It marks the caller as having called help once.
- **On-hit boon:** avoids recursive processing with a static `inHit` guard and ignores proc DamageData. It handles elemental retaliation, leech and slow boon cases in the inspected branches.
- **On-death carrier drop:** clears the stored carry item first, checks `rewardsLoot()`, then uses the ordinary GameLevel drop path.

### Active-mod compatibility blocker: ItemPowers is only a stub

The current active archive contains a class named `Rules/ItemPowers`, but it is not Hybrid's ItemPowers engine:
- Hybrid `ItemPowers.smali`: 602,446 bytes, with a large API for power definitions, rules, active states, equipment scanning, proc execution, healing, stats and persistence.
- Active `ItemPowers.smali`: 1,368 bytes, with only a small set of presentation/accessor methods (`awake`, `awakenText`, `bondText`, `factor`, `lines`, `of`, `tierName`).
- Hybrid `ItemPowers$Power` has fields for itemId, tier, rules, price, tags, classes, bond, lore and trial metadata.
- Active `ItemPowers$Power` is 633 bytes and exposes only a `tier` field plus minimal methods.
- Active `SkillRuntimeV5` is a 411-byte stub; active `SkillStatusV5` is absent.

Thus the WorldAnswer carrier/boon system cannot be ported by copying only `WorldAnswer.smali`. It depends on Hybrid's much larger ItemPowers definitions/rules and several V5 runtime hooks. A level-gap-only enemy scaling subset could be separated from those dependencies, but exact Hybrid item-power bonuses and carried-item boons cannot.

### Porting assessment

- **Elite/affix selection and level-gap scaling:** plausible as a new helper subsystem if the MobAbilities state record is designed for the active mod and the current AI/combat hooks are preserved.
- **WorldAnswer carried-item boons:** high dependency; requires ItemPowers data/runtime compatibility and a MobAbilities record.
- **Wound/tenacity:** requires the missing V5 runtime/status support or a replacement status implementation.
- **Call for help:** potentially separable, but must integrate with the active mod's existing PatrollerAI tactical groups and MobBrain hooks rather than replacing them.
- **Do not import Hybrid ItemPowers wholesale** as part of this research. The active mod's item-power stub and the project's existing plans for equipment systems must be treated as separate scope decisions.

No Smali, rules, graphics, TMX, APK or gameplay state was modified.

## World Events follow-up: active and Hybrid event data reconciled (2026-11-20)

This pass closes the remaining data comparison left open in the 2026-11-19 correction above. It uses Python to inspect the active and Hybrid world/rules archives directly.

### Archive provenance

- Active world: `world(6).zip`, SHA-256 `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8`.
- Hybrid world: `world_EK_Hybrid.zip`, SHA-256 `902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910`.
- Active rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.
- Hybrid rules: `rules_EK_Hybrid.zip`, SHA-256 `6e48b1dd46bbd214a593d8447ffe6a360c2786f282095db88952901874a79193`.

### Event catalogue data: byte-identical

The following files are byte-identical between active and Hybrid world archives:

| File | Bytes | SHA-256 |
|---|---:|---|
| `world/events.txt` | 5,703 | `17a2fc28fd001607c562681091a3c54a22437e4533286054d651ac471ff38478` |
| `world/event_locations.txt` | 6,126 | `42405ae69f4160591f21374193d5108febf7e001197310966b5c206b0d6d7e3a` |

Parsed catalogue facts:
- 17 event definitions: raw rarity codes `co` = 9, `un` = 7, `ra` = 1.
- 38 event-location rows; 37 distinct location IDs are referenced by the event definitions. `H8_tomb_1` is present in the location catalogue but unused by the current event definitions.
- No duplicate event IDs or event-location IDs were found.
- The 17 definitions reference 18 distinct Spawn IDs after splitting the semicolon-delimited secondary-spawn column.
- All 18 Spawn IDs resolve in both active and Hybrid bestiary data. No missing event Spawn references were found.

### Secondary spawn semantics

The `spawn_id_2` field is not a single alternative selector. `DynamicEvent.getSecondarySpawnIds()` (active obfuscated counterpart `DynamicEvent.c()`) splits the field on semicolons. The corresponding `MonsterSpawn` loop iterates every returned entry and creates an NPC for each non-empty ID.

Five event definitions use secondary entries. Repeated values are meaningful multiplicity, not accidental duplicate data: for example, `skeleton_archer;skeleton_archer`, `troll_shaman;troll_shaman` and `ursan;ursan` create two secondary NPCs of the same Spawn type. The minotaur entry contains two different secondary Spawn IDs.

### Event Spawn records differ even though event definitions do not

The active and Hybrid rules archives contain different overall bestiary sizes (607 active Spawn records versus 412 Hybrid records), but every Spawn ID used by the 17 shared World Events exists in both.

For all 18 event-related Spawn records, the active `maxlevel` is exactly five levels higher than the Hybrid `maxlevel`. This is a systematic data difference and affects the Spawn definitions used by generated events; it is not a change in the event catalogue itself.

Additional differences among those 18 Spawn records:
- 10 have different `loot` strings. Several active records add a `rel_*` relic entry; some records replace a Hybrid `boss_ya1`/relic entry with a different table composition.
- 17 have different `onAggroSound` values, reflecting the active archive's sound-set choices.
- The six apparent `resist` differences in the raw TSV comparison are quoting/serialization differences around comma-containing values; the parsed resistance values are equivalent.

The event definitions' own `minlevel`/`maxlevel` ranges are byte-identical because the full `events.txt` file is identical. Do not replace active bestiary Spawn rows with Hybrid rows to reproduce the event catalogue.

### Code comparison and disposition

- Active and Hybrid `WorldEvents`, `WorldEvent`, `EventLocation` and `DynamicEvent` have matching field layouts and corresponding method sets. Active method names are obfuscated, but the inspected constructor, rarity/Player-level selection, fallback to lower rarity, location knowledge selection, date initialization and secondary-spawn resolution match the Hybrid behavior.
- Both versions load `data/world/events.txt` and `data/world/event_locations.txt`.
- The active DynamicEvent hourly generation, duplicate/location checks, expiration pruning and MonsterSpawn integration were already traced in the preceding correction; this data pass found no reason to reimplement or port that engine.
- `WorldEvent.drop_table` is declared in both class versions but no read/reference to that field was found in either Smali archive. Do not infer that it is an active event-loot control.

### CONFIRMED

- World Events catalogue and location data are byte-identical between the inspected active and Hybrid world archives.
- All event Spawn references resolve in both inspected rules archives.
- Active event Spawn maxlevel values are +5 versus Hybrid for all 18 referenced Spawn IDs.
- Secondary Spawn strings are expanded into one NPC per semicolon-delimited entry; repeated IDs intentionally create repeated NPCs.
- Active World Events engine is already present and does not need to be ported.

### UNRESOLVED

- Runtime validation of generated event groups, loot outcomes and expiry timing in the active game has not been performed.
- The reason for the systematic +5 active Spawn maxlevel shift is not established by this comparison alone; treat it as an observed data difference, not a proven design rationale.

### Research disposition

World Events engine and event catalogue data comparison are closed for the current archive pair. Preserve the active event engine and active bestiary data. No code or data integration is authorized or implied by this research finding.
