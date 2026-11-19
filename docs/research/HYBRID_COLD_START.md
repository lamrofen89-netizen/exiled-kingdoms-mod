# Cold Start: Hybrid Mod Research

Last updated: 2026-11-19.
Current state: source/data research only. No Smali implementation, APK build or runtime testing has been performed.

## Purpose and scope

Continue the isolated Hybrid-vs-active-mod research for Exiled Kingdoms Android. Hybrid code and the deobfuscation/decompiled GitHub repositories are reference material only. Port only features explicitly selected by the project owner; preserve active-mod behavior and use narrow hooks/new helper classes.

Start here:
1. Read this file.
2. Read `HYBRID_RESEARCH.md`.
3. Read the current feature volume: Volume 4 for AI/Nemesis/Blood Moon, Volume 5 for Dungeon Trials.
4. Before any implementation, re-check the latest Smali, rules and world archives in the Project Library and calculate hashes.

## Latest active baselines

| Archive | Latest available file | SHA-256 |
|---|---|---|
| Smali | `smali(20261119-083834).zip` | `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd` |
| Rules | `rules(8).zip` | `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218` |
| World | `world(6).zip` | `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8` |
| TMX maps | `tmx(4).zip` | `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8` |

Active `world/factions.txt` SHA-256: `78a39dfaaa437ddfe4e5c12e2e60428e6e37f44ea146fcb3e03f54cd944e741f`.

Additional references:
- Hybrid Smali: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Hybrid world: `world_EK_Hybrid.zip`, SHA-256 `902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910`.
- Hybrid maps: `tmx_EK_Hybrid.zip`, SHA-256 `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`.
- Active standalone `bestiary(2).txt` is byte-identical to `rules(8).zip!/rules/bestiary.txt`, SHA-256 `0f27ec1c812c6c6f0bb2c779751bdcce27aae3fd8533a2196b2ad0604a39a6e5`.

The latest Smali archive differs from the previously analyzed `smali.zip` only by one added debug helper and three changed Grimoire UI files. Dungeon Trials-critical files (Character, NPC, GameObject, Spawn, Rules, HUD singleton, DamageData, MyMod) are byte-identical, so the earlier method-level Dungeon Trials audit remains valid. Rules/world archives are the latest available Library snapshots; check again before implementation.

## Project rules

- Use Python for Smali and archive analysis.
- Never invent class, method or field signatures. Verify them in the latest active archive.
- Prefer new helper classes and narrow hooks; minimize edits to original classes.
- Preserve existing mechanics. Do not rewrite broad systems when a small hook is enough.
- Patch ZIPs must contain only new/modified files.
- Do not claim an APK was built or tested unless it actually was.
- Clearly label findings as confirmed, interpretation or unresolved.

## Current research status

### AI, Nemesis and Blood Moon

Volume 4 contains:
- Active `MobBrain` callback seam and its existing PatrollerAI integration.
- Active `AIWrapper` consumable behavior: configured item IDs/quantities, HP/mana thresholds, quantity decrement and 3-second cooldown.
- Explicit project decision: do not port Hybrid's free direct-heal potion branch; keep active AIWrapper authoritative.
- Hybrid Nemesis lifecycle and active death/area-exit hook candidates; full lethal-route coverage remains open.
- Hybrid Blood Moon timing, damage/XP modifiers and shard rules; active shard item definition and renderer tint integration remain open.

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
- Hybrid's eight `setProc=true` write sites exclude generated secondary strikes/ability hits, including a 20% Shock retaliation and Shell reflection. Mage Barrier reflection is explicitly unmarked and remains eligible. Recommended interpretation: exclude the active-only 25% Lightning Bolt Shock splash (`MyMod.stormStrike`) with a helper-owned identity tag; Hybrid has no exact counterpart, so this remains a policy choice.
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

**Remaining Dungeon Trials work**
1. Variant B is selected: exclude only the active-only `MyMod.stormStrike` secondary Shock splash; retain primary Lightning Bolt, ordinary skill hits, Sacred Fire and unmarked Mage Barrier eligibility.
2. Foundation patch v1 adds `FamilyDamageProcTag` and routes `stormStrike` splash dispatch through its temporary identity tag. This stage is infrastructure only and has no gameplay effect until the family-bonus hook is added.
3. Next implementation: add the family-bonus calculation at the verified outer `Character` HIT damage loop, consult `FamilyDamageProcTag.isMarked(receivedDamage)`, and preserve all untagged damage events.
4. Then integrate the remaining Dungeon Trials lifecycle/reward/UI hooks and run build plus user-side tests on candidate family maps and same-area reload/death cases.
5. Preserve all confirmed active behaviors; do not port Hybrid `SetEffects` wholesale.

## No implementation/test claim

This research session only inspected archives and updated documentation. No Smali code was changed, no patch was generated, no APK was built, and no runtime test was performed.


### Variant B implementation status

- Selected policy: exclude only `MyMod.stormStrike` secondary Shock splash from family damage bonus.
- Foundation patch v1: `FamilyDamageProcTag_variantB_foundation_patch_v1.zip`, SHA-256 `47ea7831df09146167fb7edb583ab83fd30d1c9dcaf0bbf3a78391778ce0c544`.
- Base Smali: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- The patch only installs temporary identity tagging and changes the `stormStrike` dispatch call. It is infrastructure-only; no family bonus is applied yet. The next stage must add the outer Character HIT family-bonus hook and call `FamilyDamageProcTag.isMarked()` before modifying damage.
- ZIP CRC and static register/label checks passed. No APK build or runtime test.
