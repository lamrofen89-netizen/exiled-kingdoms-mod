# Hybrid Mod Research Journal

This file is the index for the multi-volume Hybrid-vs-active-mod research. Detailed evidence and chronological findings are preserved in the numbered volumes.

## Volumes

- [Volume 1 — Initial research, feature systems, AI, world events, dungeon generation, UI and broad architecture](HYBRID_RESEARCH_1.md)
- [Volume 2 — Combat feedback, rendering, damage processing, HitFlash, CameraShake and death attribution](HYBRID_RESEARCH_2.md)
- [Volume 3 — Recovered Hybrid archives, enemy AI/quirks, Nemesis, WorldAnswer and global events](HYBRID_RESEARCH_3.md)
- [Volume 4 — Active AI extension seams, MobBrain, consumable preservation, Nemesis and Blood Moon](HYBRID_RESEARCH_4.md)
- [Volume 5 — Dungeon Trials mechanics, family classifier, active rules/world data, damage integration and UI arbitration](HYBRID_RESEARCH_5.md)

## Research rules

- Hybrid archives are reference material, not drop-in compatible code.
- All candidate integrations must be checked against the latest active Smali and data archives available in the Project Library.
- Preserve active-mod mechanics and existing hooks; prefer small hooks and new helper classes.
- Clearly distinguish confirmed Smali facts, interpretation and unverified behavior.
- No implementation or APK testing is implied by research-only findings.

## Active continuation

Volume 4 is the current AI/Nemesis/Blood Moon journal. Volume 5 is the current Dungeon Trials journal. Volume 3 contains the recovered Hybrid archive inventory, MobQuirks/MobTactics, Nemesis, WorldAnswer and World Events research. The World Events engine and catalogue-data comparison are now closed: active and Hybrid event catalogue files are byte-identical. Volume 2 preserves the earlier combat feedback, damage/death and rendering audit.

Current threads:
1. Map Hybrid tactical actions onto active MobBrain callbacks without replacing PatrollerAI. Tactical scope is PatrollerAI-only in both versions; active NPC.a(Coords,int)/AI.retarget/pathfinding APIs exist, while awayFrom/surroundSpot/weakestEnemy logic and MobAbilities/MobQuirks state are missing. The 2026-11-20 MobAbilities/MobQuirks audit confirms that Hybrid caches a transient per-NPC Mob record in CharacterEffects.mob, a field absent in active CharacterEffects. The family/ability classifier uses Spawn ID, attributes, spriteName and characterclass. A direct active-vs-Hybrid bestiary comparison found 169 blank active attributes: 75 shared Spawn IDs are also blank in Hybrid, and 94 have no Hybrid counterpart. Active AttributesSet flags affect gameplay (kill counters, NPC death/reward handling, growth, combat and defenses), so no mass-fill is justified; any additions must be per-Spawn and checked against all active consumers. Applying Hybrid familyOf branches to the 169 blank rows still yields specific Spawn-level results (Soldier 118, Bandit 29, Monk 8, Batrax 5, Construct 5, Wyvern 4) using Spawn ID/class. Hybrid abilitiesFor separately checks shield/fire/ice/toxic attributes with some ID fallbacks, so family and ability inputs need separate audits. A static hostile-faction + PatrollerAI filter narrows these blanks to 32 candidate Spawn records; see Volume 4 for the exact list. The Hybrid ability branches for those candidates were also checked; no current source-backed reason to add a tag was found. See Volume 4's 2026-11-20 blank-attributes audit. MobQuirks has 39 traits integrated across combat, defense, movement, stats, hit/death and XP paths. First-pass active seams are mapped: attack speed `CharacterSheet.H()`/`SheetBonus.b()`, movement `Character.I()`, combat `PatrollerAI.update()`/`MobBrain`, death/loot/XP `NPC.E()`, and target-side HIT entry through the Character message handler. Hybrid defense/post-contact routes use SetEffects methods absent from active. Exact component insertion points and state cleanup remain open; see Volume 4.
2. Preserve active AIWrapper's configured, quantity-backed consumable system; Hybrid's free direct-heal potion branch remains explicitly disabled.
3. **Nemesis:** ordinary lethal damage dispatch is traced through the common Character resolver into Player/NPC overrides. Blood Contract's normal UI route guards against lethal cost. Remaining gaps: runtime validity of Projectile/Trap/MapEffect owner IDs, ScriptedAction's context-dependent sender and safe per-table spawn additions. All 29 Hybrid Champion Spawn IDs and all 29 `champ_*` sprite PNGs are absent from inspected active data/assets; see Volume 4.
4. **Blood Moon:** active item ID 8870 is absent from `rules/items.txt`; active obfuscated RayHandler/GameLevelRenderer ambient setter is identified. Active Spawn race categories match Blood Shard eligibility. Damage and XP multiplier hook points are mapped; the XP boost must not affect the separate eventSpawnLocation bonus, and the damage boost includes all non-Player attackers. Remaining: decide whether to import the missing `blood_shard` atlas region or reuse an active icon, and runtime-validate the ambient override against map lights/time boundaries.
5. **Dungeon Trials:** source mechanics, active lifecycle hooks, global fail-marker persistence (`global.sav`), slot-scoped active key, state/reward flow, family classifier, target-aware damage boundary and UI arbitration are mapped. Active rules data is classified; family counts are Undead 80, Beasts 84, People 322, Monsters 121 across 607 Spawn records. Active world and TMX data are materially different from Hybrid. The active TMX archive has 173 maps, 91 indoor/non-house, 69 with at least six total spawn objects, 64 with at least six potential hostile spawn objects after applying active factions, and 58 with at least six hostile spawn objects without object-level conditions; all 34 referenced spawn tables resolve. Runtime hostile counts remain unverified. Hybrid's eight `setProc=true` write sites exclude generated secondary strikes/ability hits; Mage Barrier is explicitly unmarked. Variant B is selected as a future design policy only: exclude the active-only 25% Lightning Bolt Shock splash (`MyMod.stormStrike`) while retaining primary Lightning Bolt and normal skill hits. This is not implementation authorization; no Dungeon Trials code has been modified.
6. **World Events — CLOSED for current archive pair:** active and Hybrid event definitions and event-location files are byte-identical. All 18 Spawn IDs referenced by the 17 event definitions resolve in both rules archives; active event Spawn `maxlevel` is +5 versus Hybrid for all 18. The active WorldEvents/DynamicEvent engine is already present. Do not port or replace this subsystem; preserve active bestiary records. Full evidence is in Volume 3.

## Latest active baselines

- Smali: `smali(20261119-083834).zip`, SHA-256 `f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd`.
- Rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.
- World: `world(6).zip`, SHA-256 `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8`; active `world/factions.txt` SHA-256 `78a39dfaaa437ddfe4e5c12e2e60428e6e37f44ea146fcb3e03f54cd944e741f`.
- TMX: `tmx(4).zip`, SHA-256 `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8`.
- Hybrid TMX: `tmx_EK_Hybrid.zip`, SHA-256 `1bac8f23e8d0d77a8138295d4a213a046f7d7b22023e42ade546c03a6b40ccd0`.
- Hybrid Smali: `smali_EK_Hybrid.zip`, SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.
- Hybrid world: `world_EK_Hybrid.zip`, SHA-256 `902a9a7ffd3ed333301e62e690ec5371368eb91f5be3b4caf3b94d6c0bd89910`.

The rules archive is the latest available as of 2026-11-16 and the world archive as of 2026-11-17. The latest Smali archive is 2026-11-19. Check the Library again before any implementation or new source edit.



## Latest active HIT dispatch audit (2026-11-19)

Volume 5 now records a complete archive-wide census of 15 direct GameObject HIT-dispatch callsites against active Smali f3bb034ab7e9c8a58e0bd1137f361cebbba7e07cd22c74f73dababb75b7f03cd. Kick, Bash, Whirlwind, Charge and both Sacred Fire packets are ordinary active-skill damage events; Mage Barrier reflection is unmarked and eligible under Hybrid's visible predicate. The active-only MyMod.stormStrike secondary Shock event remains the sole identified policy decision. DamageData(DamageType,int,boolean) stores its boolean as Damage.projectile, not as a proc marker. Exact details and the identity-tag feasibility evidence are in Volume 5.

- Helper feasibility: active mod already uses WeakHashMap for per-object metadata; DamageData currently inherits Object identity equality. A separate helper-owned WeakHashMap tag plus synchronous try/finally dispatch can suppress only stormStrike without changing DamageData. This remains design-only pending the user's policy choice.


## Dungeon Trials Variant B design decision (research only)

The project owner selected Variant B as the intended family-damage policy: exclude only the active-only `MyMod.stormStrike` secondary Shock splash. Normal Player-originated skill hits, both Sacred Fire packets, primary Lightning Bolt and unmarked Mage Barrier remain eligible.

This is a design decision only. It does not authorize implementation and does not mean that mod merging has begun. A small exploratory foundation patch was generated prematurely in the previous discussion; it is not adopted, not part of the active source baseline and must not be installed. Its identity and SHA are documented in Volume 5 only to preserve the audit trail.

## Phase status

The project remains in Hybrid-vs-active source/data research. No active Smali source has been modified, no approved patch has been produced, no APK has been built and no runtime test has been performed. Do not create further patches or begin integration until the research is complete and the project owner explicitly authorizes that phase.


- The 18 shared Spawn attribute differences include 15 shared active `[human]` tags absent in Hybrid (plus 5 active-only Spawn IDs carrying `[human]`); the project owner confirms `[human]` is a live custom target marker for the weapon attribute `pizdarez`, although that custom implementation is absent from the inspected Smali/rules baseline and three active-only `[toxic_elemental]` tags. The latter are gameplay-critical: Toxic damage is converted into HP restoration by the active Character damage path. Preserve them rather than normalizing to Hybrid. Family differences are also checked: only neutral `stormknight_captain` changes Soldier→Acid; hostile `zombie_dragon` and `ancient_mummy` retain Dragon/Zombie due to earlier classifier branches. See Volume 4.


- Hybrid `MobAbilities.familyOf(Spawn)` does not inspect `[human]`; the 20 active tagged records classify separately as Bandit 14, Caster 4, Soldier 2. Preserve `[human]` as the user-confirmed `pizdarez` target marker, but do not treat it as a MobAbilities family. Exact evidence in Volume 4.


- Active damage handling contains a related weapon-target modifier path (`orc_slayer`, `holy`, `banishing`, `beast_slayer`) using `CharacterSheet.c(String)` and adding damage. It is an architectural analogue for `pizdarez`, not proof of its custom parser or formula; the inspected active archive lacks the `pizdarez` field/token. See Volume 4.
