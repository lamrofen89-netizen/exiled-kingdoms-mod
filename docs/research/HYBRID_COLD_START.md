# Cold Start: Hybrid Mod Research

Last updated: 2026-11-20.
Current state: source/data research only. Hybrid analysis is not complete; mod integration has NOT started. No active source Smali has been modified, no APK has been built and no runtime test has been performed.

## Purpose and scope

Continue the isolated Hybrid-vs-active-mod research for Exiled Kingdoms Android. Hybrid code and the deobfuscation/decompiled GitHub repositories are reference material only. Port only features explicitly selected by the project owner; preserve active-mod behavior and use narrow hooks/new helper classes.

Start here:
1. Read this file.
2. Read `HYBRID_RESEARCH.md`.
3. Read the current feature volumes: Volume 3 for World Events/WorldAnswer and recovered Hybrid systems, Volume 4 for AI/Nemesis/Blood Moon, Volume 5 for Dungeon Trials.
4. Before any implementation, re-check the latest Smali, rules and world archives in the Project Library and calculate hashes.

## Latest active baselines

| Archive | Latest available file | SHA-256 |
|---|---|---|
| Smali | `smali(20261119-083834).zip` | `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd` |
| Rules | `rules(8).zip` | `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218` |
| World | `world(6).zip` | `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8` |
| TMX maps | `tmx(4).zip` | `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8` |
| Graphics | `graphics(1).zip` | `412a87c776ef963bf82c1baa93c48d7129cd7ba36ca69d374cdd9462c231683d` |
| Sprites | `sprites.zip` | `25fdb2a9b470210137eab3e2bf1958ecb941ac67c91402c5800da7351304e6e9` |

Active `world/factions.txt` SHA-256: `78a39dfaaa437ddfe4e5c12e2e60428e6e37f44ea146fcb3e03f54cd944e741f`.

Additional references:
- Hybrid Smali: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Hybrid world: `world_EK_Hybrid.zip`, SHA-256 `902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910`.
- Hybrid maps: `tmx_EK_Hybrid.zip`, SHA-256 `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`.
- Active standalone `bestiary(2).txt` is byte-identical to `rules(8).zip!/rules/bestiary.txt`, SHA-256 `0f27ec1c812c6c6f0bb2c779751bdcce27aae3fd8533a2196b2ad0604a39a6e5`.

The latest Smali archive differs from the previously analyzed `smali.zip` only by one added debug helper and three changed Grimoire UI files. Dungeon Trials-critical files (Character, NPC, GameObject, Spawn, Rules, HUD singleton, DamageData, MyMod) are byte-identical, so the earlier method-level Dungeon Trials audit remains valid. Rules/world archives are the latest available Library snapshots; check again before any future implementation.

## Project rules

- Use Python for Smali and archive analysis.
- Never invent class, method or field signatures. Verify them in the latest active archive.
- Prefer new helper classes and narrow hooks; minimize edits to original classes.
- Preserve existing mechanics. Do not rewrite broad systems when a small hook is enough.
- Patch ZIPs must contain only new/modified files, but do not create patches during the research phase.
- Do not claim an APK was built or tested unless it actually was.
- Do not move from analysis to implementation until the Hybrid-vs-active research is complete and the project owner explicitly authorizes integration.
- Clearly label findings as confirmed, interpretation or unresolved.

## Current research status

### AI, Nemesis and Blood Moon

Volume 4 contains:
- Active `MobBrain` callback seam and its existing PatrollerAI integration. Hybrid tactical calls are also confined to PatrollerAI; other AI subclasses need no parity hooks. Active AISkillUsage skill sets differ from Hybrid; MobBrain.onCombatTick runs between active skill phases, while Hybrid tactics run before both. Preserve active skills and do not reorder them without a separate design decision. Active NPC.a(Coords,int) and AI.retarget APIs already provide path movement; Hybrid-specific coordinate/tactic state and MobAbilities/MobQuirks data are the missing pieces.
- Active `AIWrapper` consumable behavior: configured item IDs/quantities, HP/mana thresholds, quantity decrement and 3-second cooldown.
- Explicit project decision: do not port Hybrid's free direct-heal potion branch; keep active AIWrapper authoritative.
- Hybrid Nemesis lifecycle and active death/area-exit hooks are mapped. Ordinary lethal damage reaches Player/NPC overrides through the common Character damage resolver. Blood Contract's normal UI route guards against lethal cost. Projectile, Trap and MapEffect owner propagation is mapped, with runtime ID validity and ScriptedAction context still open. Critical content gap: all 29 Hybrid Champion Spawn IDs are absent from active bestiary/world spawn tables, and all 29 `champ_*` sprite PNGs are absent from the inspected active `sprites.zip`. The Hybrid sprite source archive is not available. See the 2026-11-20 follow-ups in Volume 4.
- Hybrid Blood Moon timing and damage/XP modifiers are mapped. Active item ID 8870 and the `blood_shard` atlas region are absent, but active Spawn race fields/enums cover all Blood Shard eligibility categories. Active damage multiplier point (CharacterSheet.a(FIZZ), primary damage before Fury) and XP multiplier point (NPC.E, after respawn penalty before Player.k) are mapped. Ambient setter/common `:goto_3` override point is mapped; runtime validation remains open.

### Dungeon Trials

Detailed evidence: [HYBRID_RESEARCH_5.md](HYBRID_RESEARCH_5.md).

**Hybrid mechanics confirmed**
- Dungeon eligibility: current map is indoor, not a house, and has at least six eligible hostile NPCs.
- Per-area state: UNSEEN, DECLINED, ACTIVE, DONE, FAILED.
- Challenge types are selected and persisted per area.
- Progress uses population difference, not individual kill attribution: `required = ceil(total * 0.90)`.
- Leaving while active declines; Player death fails on the next check; speed failure uses `max(180, total * 30)`.
- Completion grants three boons: the most common eligible MobAbilities family plus two distinct general boons.
- Family damage is applied per positive Damage component, after the proc marker check.

**Active integration points confirmed**
- GameVariables and actor-list APIs exist.
- House/outdoor checks use active GameMap properties.
- Active Spawn parser maps bestiary columns 0/2/9/11 to `spawn_ID`, `characterclass`, `attributes`, `spriteName`.
- Active HUD gate: `Le/a/d/y.J().p() == 0`, Player not DEAD/DISABLED via `MapActor.N()`, and no visible attached top-level Scene2D `Window` on the existing Stage.
- Active family-damage hook boundary: outer `Character.a(String,int,String)V` loop over `receivedDamage.damages`, before the critical/non-critical branch. Current method has `.locals 14`; `v0` is Damage, `v13` can hold sender ID, and `v5` is free in the loop for DamageData. No locals increase is needed, subject to rechecking before edits.
- Do not hook the shared low-level `Character.a(Damage,...)` method: the active HIT handler also uses it later for `receivedDamage.procs`, whereas Hybrid's family hook runs only for the original `DamageData.damages` list.

**Active family data**
- Active `rules(8).zip` contains 607 Spawn records, all with unique non-empty IDs.
- Exact Hybrid classifier on active records: Undead 80, Beasts 84, People 322, Monsters 121.
- Compared with the GitHub ENB reference (559 records), active data has 48 additional IDs and 28 shared records with changed classifier inputs; only `familiar_2` changes boon category (Beasts → Monsters) because active data has corrected `[shock_elemental]`.
- Hybrid assigns a real family only if the NPC is not summoned, not a companion, and hostile to Player. Otherwise the initialized Mob retains `Family.NONE`, which maps to the Monsters boon. Active equivalents are confirmed: `MapActor.N()` is true exactly for DEAD/DISABLED; `NPC.summoned` is the summoned flag; `NPC.P()` checks actual Party membership by spawn_id + tag and AI.b(); `NPC.I0()` only checks CompanionAI type and is too narrow; `GameObject.i()` checks current worldfactions against Player code 100.

**Damage/proc policy**
- Active `DamageData` has no Hybrid `setProc` boolean.
- Mage Barrier reflection is **not** excluded by Hybrid: its fresh DamageData does not set `setProc`; Player-originated reflection against an NPC remains eligible for the family boon.
- Hybrid's eight `setProc=true` write sites exclude generated secondary strikes/ability hits, including a 20% Shock retaliation and Shell reflection. Mage Barrier reflection is explicitly unmarked and remains eligible. Project-owner decision: Variant B is selected as a future design policy. Exclude only the active-only 25% Lightning Bolt Shock splash (`MyMod.stormStrike`); retain primary Lightning Bolt and normal skill damage. This is not implementation authorization.
- Sacred Fire's second Undead-only packet is a separate intended skill-damage event, not a confirmed proc. Do not suppress it automatically.
- A separate FamilyDamageProcTag helper can use WeakHashMap<DamageData,Boolean>: DamageData currently has no equals/hashCode override, and zero-delay HIT dispatch is synchronous. Recheck this before implementation; use try/finally cleanup and do not repurpose Damage.projectile.
- Latest active direct HIT-dispatch census: 15 callsites. Kick, Bash, Whirlwind, Charge and both Sacred Fire packets are ordinary active-skill damage events; Mage Barrier remains unmarked/eligible. Only MyMod.stormStrike is the active-only secondary Shock event under policy review. The DamageData(DamageType,int,boolean) boolean means Damage.projectile, not proc.

- Player-owned Trap/MapEffect events can satisfy the visible Hybrid predicate; do not blanket-exclude them by source type.

**Active world and map data**
- `world(6).zip` contains 162 areas and 44 spawn tables; Hybrid world has 130 areas and 27 tables.
- `tmx(4).zip` contains 173 maps; Hybrid TMX has 137. There are 131 shared filenames, 42 active-only and 6 Hybrid-only; 61 shared maps are byte-identical and 70 differ.
- 91 active maps are indoor/non-house; 64 have at least six potential hostile spawn objects after applying the active faction matrix, and 58 have at least six without object-level conditions. All 34 referenced spawn-table names resolve in `world(6).zip`; all 487 unique explicit Spawn IDs resolve in `rules(8).zip`.
- Active has 34 area IDs and 17 table filenames not in Hybrid; no Hybrid-only table filenames. Of 27 shared tables, 25 differ.
- Active candidate dungeon tables include `skeletons` (6 Undead rows), `skeletons2` (4 Undead), `troll_caves` (3 Monsters), `jabal_spider` (4 Beasts), `mirmek` (4 Beasts), and `ptroll_caves` (3 Monsters). Spawn-table rows are not actual mob counts.
- Active map-to-area and map-to-spawn-table mapping is now available from `tmx(4).zip` + `world(6).zip`. The TMX loader maps root `outdoor` to `GameMap.j` and `house` to `GameMap.m`. There are 91 indoor/non-house maps. Of these, 69 have at least six total spawn objects, 64 have at least six potential hostile spawn objects, and 58 have at least six hostile spawn objects without object-level conditions. Runtime hostile counts still require in-game verification because spawn objects/tables are conditional and faction-dependent. Active `world/factions.txt` is present in `world(6).zip`; hostile-to-Player factions are `enemy` 101, `bandits` 102, `beasts` 103, `angrynpc` 104 and `arenah6` 108.

**Suggested runtime test maps:** Undead `C13_pits` / `D9_crypt`; Beasts `J9_cave` / `G6_cave`; People `D8_castle` / `J9_castle`; Monsters `E10_maze_2`; mixed `H10_mine_3` / `D11_abbey`. `NG_dungeon` has 18 faction-hostile spawn objects, but all 19 map spawn objects are quest-conditioned.

**Persistence:** Keep trial state/type/start/total/rewards in save-bound `GameData.gameVariables`. Keep the flawless-failure marker in global Settings: active `Settings.a(String)I` reads and `Settings.b(String,int)V` writes the global variable map, saved to `data/saves/global.sav` via `Settings.t()`. Hybrid's randomSkillSeed is absent in active Smali; use a slot-scoped key based on `GameData.O().slot` to isolate characters and survive save reloads. Do not use the `Settings.a(String,int)V` overload for this global marker.

**Lifecycle hooks now mapped:** `Player.E()V` is the Player death override reached through virtual `MapActor.E()` from the common Character damage method; `e/a/b/b.a(Transition)V` receives old `CurrentLevel` and new `Transition.area_id` before assignment, making it the central area-exit hook. Same-area reloads can be distinguished by comparing old/new IDs.

**Remaining Dungeon Trials research**
1. Variant B is selected as a design policy only: exclude the active-only `MyMod.stormStrike` secondary Shock splash; retain primary Lightning Bolt, ordinary skill hits, Sacred Fire and unmarked Mage Barrier eligibility.
2. The outer `Character` HIT damage loop is mapped as the candidate target-aware damage boundary. It has not been modified.
3. Remaining source questions include edge cases in hostile/companion classification, runtime hostile counts on conditional maps, and the final UI pause/arbitration lifecycle.
4. General boon calculation seams are mapped, but attack-speed direction and Player-only movement-speed behavior remain unresolved.
5. Do not implement or port Hybrid `SetEffects` until the entire Hybrid research phase is complete and integration is explicitly authorized.

## World Events disposition

- Active and Hybrid `world/events.txt` and `world/event_locations.txt` are byte-identical.
- The 17 event definitions reference 18 distinct Spawn IDs; all resolve in both active and Hybrid rules archives.
- The active event Spawn `maxlevel` is +5 versus Hybrid for all 18 referenced Spawn IDs. Keep active bestiary records; do not replace them with Hybrid data.
- The active WorldEvents/DynamicEvent engine is already present. No World Events port is required.
- Full evidence: `HYBRID_RESEARCH_3.md`, section “World Events follow-up: active and Hybrid event data reconciled”.

## Variant B decision and patch clarification

- Variant B is a design policy selected for a future Dungeon Trials family-damage implementation. It is not authorization to implement and does not mean mod merging has begun.
- An exploratory archive `FamilyDamageProcTag_variantB_foundation_patch_v1.zip` was generated prematurely in the previous discussion (SHA-256 `47ea7831df09146167fb7edb583ab83fd30d1c9dcaf0bbf3a78391778ce0c544`). It is not adopted, not part of the active source baseline and must not be installed. It was not APK-built or runtime-tested.

## Current phase gate

Research remains active. Continue auditing Hybrid features and comparing their data/runtime dependencies against the active version. Do not create further patches, modify active Smali, build an APK or begin merging until the research is complete and the project owner explicitly authorizes the implementation phase.

## Implementation/test status

No active source Smali has been modified. No approved patch has been produced. No APK has been built and no runtime test has been performed.

 
### MobAbilities / MobQuirks architecture (2026-11-20)
- First-pass active hook map: attack speed `CharacterSheet.H()` via `SheetBonus.b()`; movement speed `Character.I()`; tactical combat `PatrollerAI.update()` via `MobBrain.onCombatTick`; death/loot/XP `NPC.E()`; target-side HIT contact enters through `Character.a(String,int,String,DamageData)` and is handled by the shared message handler. Hybrid defensive and post-contact quirks are routed through separate `SetEffects.modifyIncomingSets` and `afterContactSets` methods, but active has no SetEffects class. Full distinctions and unresolved insertion points are in Volume 4.

- Hybrid `MobAbilities.ensure(NPC)` owns a transient per-NPC `MobAbilities$Mob` record cached in `CharacterEffects.mob`. The record holds family/tier/abilities, quirk state, cooldowns, combat timers, shields, resurrection and other runtime state.
- Active `CharacterEffects` has no Mob field; active `MobBrain` callbacks are only a PatrollerAI extension seam and do not reproduce the broader system.
- Both Spawn schemas expose classifier inputs `spawn_ID`, `attributes`, `spriteName`, `characterclass`; neither has a family/quirk field. Active bestiary: 607 unique records, 169 blank attributes, so attributes-only classification is invalid.
- Hybrid defines 39 named quirks plus NONE. Ordinary assignment is deterministic and normally selects one trait; family thresholds are 10%, 12% or 20%. MobQuirks spans combat, defense, stats, movement, hit/death and XP paths.
- Full evidence and unresolved active hook mapping: Volume 4, “MobAbilities / MobQuirks: runtime state, classifier inputs and integration surface”.


### MobAbilities/MobQuirks — active Spawn.attributes audit (2026-11-20)
- Active `rules(8).zip` has 607 Spawn records; 169 have blank `attributes`. Compared against Hybrid's 412 records, 75 of those blank active records have a matching Hybrid Spawn ID and all 75 are also blank in Hybrid. The remaining 94 have no matching Hybrid Spawn ID.
- Active `AttributesSet(String)` recognizes 26 exact bracketed tags. `[human]` is present in some active rows but is not recognized by this parser.
- `attributes` is gameplay data, not just a MobAbilities label: active consumers include GameStats kill categories, NPC death/reward handling, NPC growth initialization, CharacterSheet robot/shadow/giant/shield checks, and Character vampire/beast/shapechanger/silver combat paths.
- **Disposition:** do not mass-fill the 169 blanks. Hybrid supplies no replacement tags for the 75 shared blanks and no corresponding rows for the other 94. Keep the MobAbilities classifier multi-input (`spawn_ID`, `attributes`, `spriteName`, `characterclass`). Any future attribute correction must be per-Spawn, justified against Hybrid classifier/ability branches and audited against all active consumers.
- Detailed evidence: Volume 4, “MobAbilities/MobQuirks follow-up: audit of blank Spawn.attributes”.

- Applying the inspected Hybrid `MobAbilities.familyOf(Spawn)` branches to those 169 blank active records yields: Soldier 118, Bandit 29, Monk 8, Batrax 5, Construct 5, Wyvern 4. These are Spawn classifier outputs, not live mob counts; Spawn ID/class branches resolve all 169 without requiring attributes.
- Hybrid `abilitiesFor(Family, Spawn)` separately reads `[shield]`, `[fire_elemental]`, `[ice_elemental]`, and `[toxic_aura]`, with some Spawn-ID fallbacks. Family classification and ability parameters must therefore be audited separately.

- Static filter of blank-attribute rows for `AI=patroller` plus hostile active faction names leaves 32 likely MobAbilities candidates. Runtime summoned/companion exclusion and actual map/quest spawn conditions still apply. Their family breakdown: Soldier 14, Construct 5, Wyvern 4, Batrax 3, Bandit 3, Monk 3. Exact Spawn IDs are listed in Volume 4's blank-attributes audit.

- For the 32 likely hostile Patroller candidates, Hybrid `abilitiesFor()` maps families to Palm Strike (Soldier), no added family ability (Construct), Stone Fist (Wyvern), Tongue (Batrax), Curse + Repel (Monk), or Bandit's Shield Bash only when `[shield]` is present, otherwise Cleave. The three Bandit candidates' weapon IDs are iron_shortsword, iron_dagger and medium_bow2; no source-backed evidence currently justifies adding `[shield]`. No blank candidate in this subset currently has a demonstrated need for a new attribute tag.

- Three shared active Spawn records add `[toxic_elemental]` absent in Hybrid: `zombie_dragon`, `stormknight_captain`, `ancient_mummy`. Active code maps Toxic DamageType to this flag; the common Character damage resolver then calls `Character.l(int)`, which restores HP. Thus Toxic damage heals these flagged characters. Preserve these active tags; do not normalize them to Hybrid. Family results: Zombie Dragon remains DRAGON, Ancient Mummy remains ZOMBIE, Stormknight changes Soldier→Acid but its active faction is neutral and it fails the hostile MobAbilities gate. Detailed call chain: Volume 4.

### Correction: `[human]` custom weapon-target tag (2026-11-20)
- Project owner confirms custom weapon attribute `pizdarez` acts on targets carrying bestiary tag `[human]`. Therefore `[human]` is a live custom target marker and must be preserved, not removed because vanilla `AttributesSet` does not parse it.
- Active rules contain 20 `[human]` Spawn records: 15 IDs shared with Hybrid (tag absent there) and 5 active-only IDs (`bandit_mage`, `bandit_mage_fire`, `bandit_mage_light`, `bandit_male_bow`, `outlaw_mag`).
- Current inspected Smali baseline `smali(20261119-083834).zip` and `rules(8).zip` do not contain the literal `pizdarez`; active `ItemAttributes.smali` has no such field and vanilla `CharacterSheet.c(String)` delegates to `AttributesSet.a(String)`, which has no `human` branch. This is a source/version coverage gap, not evidence that the user-reported feature is invalid.
- Preserve all 20 tags. Do not add `human` to vanilla AttributesSet speculatively. When the source containing `pizdarez` is available, trace item parser -> weapon modifier -> target-tag check -> Spawn attributes.
- Detailed correction and exact Spawn IDs: Volume 4.

- Hybrid `MobAbilities.familyOf(Spawn)` never checks `[human]`. Applying its branch order to the 20 active `[human]` rows gives Bandit 14, Caster 4, Soldier 2. This confirms the marker is orthogonal to MobAbilities family: keep it for `pizdarez`, but do not use it to assign family.

- Active damage code has a related weapon-vs-target modifier pattern: `Character` reads `Item.attributes` and checks `orc_slayer`/orc, `holy`/undead, `banishing`/outsider and `beast_slayer`/beast, adding modifier damage to `Damage.hp`. Active `ItemAttributes` parses fixed `[...slayer,n]` tokens but the inspected archive has no `pizdarez` token/field. This is an architectural analogue, not proof of the custom property's exact implementation/formula. See Volume 4.


### Correction: `pizdarez` is planned, not implemented (2026-11-21)

The project owner clarified that the current active build does **not** implement `pizdarez`. Treat it only as a future custom weapon-target mechanic requirement. The 20 active bestiary records carrying `[human]` remain unchanged and must be preserved as data, but their presence does not prove that a runtime consumer currently exists. Do not count `pizdarez` among implemented active mechanics. The previous 2026-11-20 wording in Volume 4 that described `pizdarez` as active is superseded by the correction appended to Volume 4 on 2026-11-21.


### MobQuirks defensive audit — Volume 6 (2026-11-21)
- Volume 6 begins the incoming-defense audit and separates confirmed Hybrid behavior from unresolved formulas and active insertion points.
- Hybrid incoming defense (`MobAbilities.defense`) and post-contact effects (`MobAbilities.onHit`) are separate phases. Defensive dispatch includes Fading/ethereal avoidance, Battle-reader, damage modifiers and Mana Shield.
- Mana Shield is a separate shield-HP pool (20% max HP, minimum 5) that absorbs damage before normal HP loss. Battle-reader reads Player/companion DamageData, ignores proc-generated DamageData and tracks repeated move keys. Exact thresholds, timing and remaining formulas still require direct method-level extraction.
- Active ordinary HIT applies primary Damage components and calculates its aggregate missingHP delta before processing secondary procs. The active shared Damage method also receives MapEffect and ScriptedAction direct damage, so route coverage must be decided per quirk.
- Active has no Hybrid SetEffects wrapper or Mob state slot. No defensive hook is selected or implemented yet.
- Volume 6 records the 2026-11-21 correction: `pizdarez` is not implemented in the current active build; `[human]` is retained as data only and does not prove a current runtime effect.


- Volume 6 follow-up: Hybrid MobTactics separately implements damage-type adaptation for tier 2+ mobs: after four hits of the same positive non-Normal DamageType, subsequent damage of that type is reduced to 75%. This is distinct from MobQuirks defense. The exact counter granularity/reset behavior and ordering against Mana Shield/Fading/Shell remain unresolved.
- Hybrid MobQuirks state uses two primary slots plus an extra bitmask for IDs 30–39; ordinary mobs usually receive one trait, while Champion mappings can assign two and sometimes three. Assignment uses stable rolls over Spawn ID, area, NPC unique ID and spawn coordinates; active cross-reload identity stability has not been established.
- Volume 6 also records exact confirmed values for Fast Heal (2% max HP once per second when permitted), Hardy (+30 HP percentage points), Ancient (+25), Mana Shield (20% max HP, minimum 5) and the unresolved exact formulas for Fading, Shell, Reflector and Battle-reader.

- Volume 6 now includes the active damage-source coverage matrix from Volume 2: ordinary HIT, projectile types b/c, unresolved projectile type d -> AreaEffects, traps (owner vs triggering actor), owned/ownerless MapEffects, static environment MapEffects with owner ID 0, ScriptedAction direct Damage and internal proc damage. HIT-only observation is insufficient; sender ID 0 must remain unknown, not Player. Older direct-call census is explicitly version-qualified pending current-archive revalidation.


### Active damage-route census refresh — 2026-11-21 15:58
- Revalidated against `smali(20261121-155808).zip`, SHA-256 `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`, 4,942 ZIP entries.
- Direct `GameObject.a(String,int,DamageData)V` callsites remain 15: Character 7, Sacred Fire helper `e/a/d/m1.smali` 2, Projectile 2, Trap 2, MapEffect 1, MyMod stormStrike 1.
- Direct `Character.a(Damage,boolean,int,int)V` callsites remain 13: NPC/Player delegations 2, MapEffect fallback 1, internal Character 4, ScriptedAction 6.
- Therefore HIT-only observation still misses ownerless MapEffect and ScriptedAction direct damage. Trap owner vs triggering actor remains distinct; sender ID 0 remains unknown, never Player. Projectile type d -> AreaEffects is still unresolved.
- Full details and exact source locations are in Volume 6 §12. Hybrid MobQuirks method-body formulas remain blocked pending access to the exact Hybrid source archive.


### Hybrid defense extraction update — Volume 6 §13
- Recovered and revalidated `smali_EK_Hybrid.zip` (SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`).
- Exact order per Damage component: ethereal dodge (Normal only, cached per DamageData) -> guard/family/WorldAnswer modifiers -> Battle-reader -> MobQuirks defense -> Nemesis defense/recordHit -> MobTactics adaptation -> combined multiplier -> Mana Shield.
- Fading makes ethereal chance at least 40%; Shell applies -0.50 against the exact detected enemy and +0.25 against other attackers; Reflector returns same-type max(1, HP/4) as setProc HIT, excluding summoned NPC attackers.
- Battle-reader uses animation ID or fallback damage-type/projectile key; normal trigger is fourth occurrence, known Nemesis move second occurrence; 10s cooldown; one DamageData cannot inflate count across its components, and a successful read suppresses remaining components in that packet.
- Adaptation is per positive non-Normal Damage component, not per attack/HIT: tier 2+, fourth component marks type adapted, later components of that type are multiplied by 0.75 and rounded.
- Exact trait formulas and caveats are in Volume 6 §13. No implementation authorized or performed.


### Active component-damage seam refresh — 2026-11-21 15:58
- `Character.a(Damage;IZI)V` begins at Character.smali:8807; calls `CharacterSheet.a(Damage)I` at Character.smali:9578.
- `CharacterSheet.a(Damage)I` (CharacterSheet.smali:1663) applies active armor/resistance/projectile mitigation and calls `CharacterStats.a(I)V`; that method adds to `missingHP`.
- Candidate per-component seam is before CharacterSheet.a(Damage), but CharacterSheet lacks attacker/DamageData context. Character's `receivedDamage` field is not guaranteed fresh for direct MapEffect/ScriptedAction routes.
- Full details in Volume 6 §14. Candidate only, not an approved hook. No code changed.


### Projectile type-d path closed at source level — 2026-11-21
- Active `Projectile` type d calls `AreaEffects.b(x,y,ownerId,explosionID)`, not a direct single-target HIT.
- AreaEffects creates multiple MapEffectEntity instances carrying owner ID and effect ID. Their embedded MapEffect applies periodic damage to actors in its collision rectangle.
- Each periodic tick sends HIT through the resolved owner when possible; otherwise it directly calls Character damage with no resolved attacker context.
- Full trace in Volume 6 §15. Runtime/effect-data timing remains open.


### Hybrid Mob-record lifecycle audit — Volume 6 §16
- Archive-wide scan found six direct `CharacterEffects.mob` accesses: lazy create/reuse in `MobAbilities.ensure`, read-only accessor, and one `Character.r0()` path that copies the same Mob reference into a newly created CharacterEffects.
- No explicit clear/cleanup write found. Existing Mob records are returned without Spawn/family/tier revalidation. The `r0()` method had no direct literal invoke callsites, so execution frequency is unknown.
- Mob state persists while the same record remains attached; NPC destruction/reuse and save/load lifecycle remain unresolved.


### Hybrid post-contact / lethal / death audit — Volume 6 §§17–19
- Post-contact chain: `Character.finishSkillContact` -> `SetEffects.afterContact` -> `afterContactSets` -> `MobAbilities.onHit` -> `MobQuirks.onHit` -> `WorldAnswer.onHit`. Requires positive resolved damage, non-null attacker/sheet, living NPC target; `setProc=true` packets are rejected.
- Family and quirk on-hit effects now have exact chance, damage scaling and duration records in Volume 6 §17. Thief state is persisted in GameVariables with current-level + NPC-unique-ID key.
- `CombatPassives.afterDamageComponent` calls `MobAbilities.afterDamage` after `CharacterSheet.computeDamageTaken` has applied the damage. Undying (trait 36) precedes Skeleton baseline reassembly and Loose Bones; successful recovery restores exactly 1 HP and collapses the NPC for 3 seconds.
- Loose Bones initializes 1 charge for tier 1/2 and 2 otherwise; its recovery path is gated to tier <=3. Tier 1/2 Skeleton has a separate free baseline reassembly.
- Normal `NPC.die()` calls `MobTactics.onDeath` after requesting DEAD and before loot/XP. The death hook order, partial `deathHandled` guard, Bloated/Unstable burst, Thief gold return, loot rolls and XP multipliers are detailed in Volume 6 §§18–19.
- No code changed. Active compatibility and runtime behavior remain unverified.


- Additional §18.4 finding: `receiveDamage` reuses the active skill-contact context and checks target alive per component. If a component kills and Undying/reassembly restores 1 HP, a later component in the same contact can kill again and consume another recovery charge. No packet-level recovery guard exists in `MobAbilities.afterDamage`.


### Death side systems expanded — Volume 6 §20
- MobQuirks.avenge dismisses tracked minions; Pack Leader (34) sends nearby faction-friendly Coward non-Champions fleeing for 4s (Manhattan <=240); Avenger (33) heals nearby faction-friendly Avenger NPCs by max(1, 8% maxHP), adds one vengeance stack up to 3, and each stack adds +12% offense (Manhattan <=260).
- WorldAnswer death carry clears Mob.carry before checking NPC.rewardsLoot(); if reward gate fails, the carried item is not dropped. If allowed, it drops at NPC coordinates +32/+32.
- Nemesis death clears active Nemesis state, increments slain, and if Player exists awards rank*400 + (kills+fled)*150 gold plus item ID 0x2288 when defined. It has no explicit rewardsLoot() check.
- TraitGrowth death awards 40 points for tier>=4, 20 for Champion, 8 for Elite or tier>=3, only for hostile Mob within Manhattan distance 600 of Player.
- Combined callback order and the partial deathHandled guard are detailed in Volume 6 §20.


### Shared on-hit helper semantics — Volume 6 §21
- DoT uses one active slot per target; a weaker proposed total (perTick*ticks) is rejected, otherwise it replaces the current DoT. Ticks occur once per second; source falls back to the victim if the original actor no longer resolves alive. Tick HIT packets use setProc=true.
- Armor shred stacks to 3, each stack subtracts 2 defense, refreshes a shared 6s timer; maximum -6 defense.
- Mana burn spends up to current mana; heal requires a living target; secondary strike uses setProc=true and is excluded from recursive after-contact effects.
- Corrected family on-hit thresholds in Volume 6 §17: Spider DoT is unconditional; Ice slow is 25%; Shock proc is 25%.


### Mob affix and WorldAnswer on-hit audit — Volume 6 §22
- Mob affixes: value 4 heals NPC by damage/4; value 5 has 30% chance to slow target 2.0f; value 6 always applies Fire DoT max(1,damage/5) for 3 ticks.
- WorldAnswer wound requires active mode, hostile Mob, positive damage and Player/companion target; proc packets excluded. Base chance/reduction pairs: Nemesis/Champion 40%/50%; tier>=3 30%/40%; Elite 35%/35%; eligible cutter tier>=1 with power>=8 10%/25%. Mode 2 raises chance by one third. Wound reduces healing for 6s.
- WorldAnswer carried boon requires Mob.carry and party target: boon1 proc damage 20% contact damage (great x1.5), boon2 heals NPC 25% (great x1.5), boon4 20%/30% chance to slow 1.5f/2.25f with 6s cooldown.
- Complete after-contact order and proc/reentrancy guards in Volume 6 §22.


### NPC.die early recovery and reward gates — Volume 6 §23
- Before normal death callbacks, NPC.die sends DISABLED + AI DEAD + RECOVER and returns if companionSpawn, immortal attribute, or regeneration attribute with no Fire in receivedDamage.
- This early branch skips MobTactics.onDeath, MobQuirks/WorldAnswer death callbacks, loot and XP.
- Normal death callbacks run before killedByNPC/alwaysReward reward suppression. WorldAnswer carry and ordinary loot also reject respawned NPCs; respawned XP is reduced to 10%.
- Nemesis reward has no explicit rewardsLoot gate. Full conditions in Volume 6 §23.


- Correction to Volume 6 §19: helper MobQuirks.hostilesAround is not faction-filtered despite its name. It selects all active Characters within Euclidean radius 80 except the dying NPC and NPC companions; Player and friendly/unrelated NPCs can be hit by Bloated/Unstable death DoT.


### WorldAnswer wound status details — Volume 6 §24
- Wound applies a 6s healing-reduction status keyed heal:wa_wound. Reapplication extends expiry; same-key percentage is replaced by the latest application.
- Active healing reductions do not add; strongest active percentage wins. Adjusted heal is round(base*(1-percent/100)), min 0; status percentages cap at 95.
- Wound announcement is suppressed when a healing reduction was already active before this application, though the new status is still applied.


### Per-contact versus per-component semantics — Volume 6 §25
- SkillContactResolution.addComponent accumulates resolved damage across all Damage components; finishSkillContact calls SetEffects.afterContact once with the aggregate positive damage.
- MobAbilities/MobQuirks/WorldAnswer onHit therefore runs once per completed skill contact, using aggregate damage. Incoming defense and MobAbilities.afterDamage remain per Damage component.
- This distinction is relevant to multi-component attacks and any future active-side integration.


### Updated Hybrid-to-active event matrix — Volume 6 §26
- Incoming defense/adaptation/shield: per Damage component; active candidate Character component resolver before final HP/death dispatch, with HIT packet context handled separately.
- Post-contact onHit: once per completed contact with aggregate positive damage, living target, proc excluded; active candidate central HIT handler after primary component aggregate and before secondary procs. Direct ownerless MapEffect/ScriptedAction routes are outside normal contact.
- Undying/Loose Bones: after each component HP mutation but before virtual MapActor.E; distinct from NPC death callbacks.
- Death effects/rewards: active NPC.E normal death branch after regeneration/immortal/companion recovery exits and before ordinary rewards.
- Five implementation decisions remain open: direct-damage onHit coverage, environmental/proc eligibility for recovery, active per-NPC state lifecycle, strict separation of recovery vs death effects, and per-callback idempotence. No code changed.
