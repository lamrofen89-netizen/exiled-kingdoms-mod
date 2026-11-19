# Hybrid Mod Research Journal

This file is the index for the multi-volume Hybrid-vs-active-mod research. Detailed evidence and chronological findings are preserved in the numbered volumes.

## Volumes

- [Volume 1 — Initial research, feature systems, AI, world events, dungeon generation, UI and broad architecture](HYBRID_RESEARCH_1.md)
- [Volume 2 — Combat feedback, rendering, damage processing, HitFlash, CameraShake and death attribution](HYBRID_RESEARCH_2.md)
- [Volume 3 — recovered Hybrid archives, enemy AI/quirks, Nemesis, WorldAnswer and global events](HYBRID_RESEARCH_3.md)
- [Volume 4 — active AI extension seams, MobBrain, consumable preservation and tactical integration](HYBRID_RESEARCH_4.md)

## Research rules

- Hybrid archives are reference material, not drop-in compatible code.
- All candidate integrations must be checked against the current active Smali archive.
- Preserve active-mod mechanics and existing hooks; prefer small hooks and new helper classes.
- Clearly distinguish confirmed Smali facts, interpretation and unverified behavior.
- No implementation or APK testing is implied by research-only findings.

## Active continuation

Volume 4 is the current working journal. It establishes `MobBrain` as the preferred active AI extension seam and records the exact callback order, while preserving the existing quantity-backed `AIWrapper` consumable system. Volume 3 contains the recovered Hybrid archive inventory and the broader MobQuirks, MobTactics, Nemesis, WorldAnswer, Blood Moon, Dungeon Trials and World Events research. Volume 2 preserves the earlier combat feedback, damage/death and rendering audit.

Current threads:
1. Map Hybrid tactical actions onto active `MobBrain` callbacks without replacing `PatrollerAI`.
2. Define a minimal active-compatible per-NPC MobRuntime record instead of copying Hybrid `MobAbilities` wholesale.
3. **Disable Hybrid `MobTactics` direct-heal potion behavior; use the active `AIWrapper` configured, quantity-backed potion system and its 3-second cooldown instead.**
4. Continue HitFlash/CameraShake integration analysis.
5. **Nemesis state transitions audited:** Hybrid promotion, rank, adaptation, hero death/retreat, Champion escape, ambush and Nemesis death are mapped; active Player/NPC death and area-exit hook candidates are identified (`Player.a(F)V` for area transition). Exact lethal-call coverage and safe attacker attribution remain open.
6. **Blood Moon source mechanics audited:** cycle, outdoor gate, damage/XP modifiers and shard-drop rules mapped; active game clock and outdoor flag exist. The active base kill-XP award hook is identified; shard item definition and renderer tint integration remain unresolved.
7. **Dungeon Trials source audit completed:** per-area state, eligibility, three challenge types, 90% population threshold, flawless/speed failure, retry flow and boon rewards mapped. Active GameVariables and actor-list APIs exist; pause is controlled by `GameLevel.b(Z)V` (read by `l()Z`, not `a(Z)V`); `NPC.P()Z` is the full companion predicate (AI companion state plus Party membership); narrower `NPC.I0()Z` only checks the CompanionAI type. `GameObject.i()` checks hostility against the Player faction, and `MapActor.N()` returns true for DEAD or DISABLED. House/outdoor detection is resolved through active `GameMap` properties (`m`/`j`). General boon seams are mapped to active max HP (`CharacterSheet.B()`), armor (`h()`), crit (`o()`), attack speed (`H()`/`SheetBonus.b()`) and movement (`Character.I()`); exact Hybrid STEP formulas are documented. Active Spawn fields support the Hybrid family-classifier inputs, but active data parity remains open. Hybrid assigns a classified family only when an NPC is not summoned, not a companion, and hostile to Player; other initialized Mob objects retain `Family.NONE`, which `kindOf()` maps to Monsters (`BOON_KEYS[9]`). Active equivalents are `NPC.summoned`, `NPC.P()Z`, and `GameObject.i()Z`. The family-damage insertion boundary is the outer active `Character` HIT loop over `receivedDamage.damages`, immediately before each `Character.a(Damage,senderId,...)` call. Hybrid `SetEffects.modifyIncoming()` invokes `DungeonTrials.outgoing()` once per positive Damage component after its `setProc` check; do not hook the shared low-level `Character.a(Damage,...)` method: the active HIT handler also uses it later for `receivedDamage.procs`, whereas Hybrid's `SetEffects.modifyIncoming()` runs only for the original `DamageData.damages` list. Active `Character.a(String,int,String)V` has `.locals 14`; the single hook can be placed in the outer `:cond_39` loop before the critical/non-critical branch using `v0` (Damage), `v13` (sender ID copied from `p2`) and free `v5` (receivedDamage), with `p0` as target. All registers stay within v0-v15; no `.locals` increase is needed, subject to rechecking the exact archive before edits. Active `DamageData` lacks Hybrid's `setProc` marker. Mage Barrier is **not** a Hybrid proc exclusion: Hybrid creates a fresh reflection DamageData without setting `setProc`, so Player-originated reflection against an NPC remains eligible for the family boon. Active `MyMod.stormStrike` has no verified Hybrid counterpart; suppressing it is an unresolved design choice, not a confirmed parity rule. If chosen, its zero-delay dispatch is synchronous and a helper-owned identity tag can cover the event. SkillButton's two-packet AoE path also needs classification. Dialog arbitration is fully mapped: active Stage, HUD mode `Le/a/d/y.p()==0`, Player alive state, and visible top-level Window scan all have verified equivalents.
8. Compare active-vs-Hybrid World Event data tables when the active world data archive is available.
9. **Dungeon Trials family classifier, active HIT census and UI arbitration:** active Spawn fields and `Rules.d(String)` lookup match the Hybrid classifier inputs, and the four-way boon grouping is mapped. Active rules data has now been recovered from Library `rules(8).zip` (SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`): `rules/bestiary.txt` has 607 rows and matches the active Spawn parser fields. Applying Hybrid's exact classifier gives Undead 80, Beasts 84, People 322, Monsters 121. Compared with the GitHub ENB reference (559 rows), active data has 48 additional IDs, 28 shared records with changed classifier inputs, and one category change (`familiar_2`, Beasts → Monsters via corrected `[shock_elemental]`). The GitHub reference remains non-authoritative. The exact active `GameObject.a(String,int,DamageData)V` census is 15 invokes. Mage Barrier retaliation is not proc-excluded in Hybrid and remains eligible when Player-originated against an NPC. `MyMod.stormStrike` is active-only with no verified Hybrid counterpart; suppression remains a user design choice. Active `GameObject.a(String,int,DamageData)` routes synchronously through `MessageRouter` for these zero-delay sends, preserving the exact DamageData object reference into `Character.receivedDamage`; a helper-owned `IdentityHashMap` marker can therefore be marked before send and consumed once at the central HIT receiver, with sender-side cleanup fallback. This avoids editing DamageData or misusing `procs`/projectile fields; Sacred Fire's Undead-only second packet is intentional skill damage and should not be automatically suppressed. UI arbitration is now mapped: Hybrid defers offers/rewards when an intro/dialog is active, and active conversations/dialogs inherit Scene2D `Window`, detectable by scanning visible attached Stage actors. Active Player inherits `MapActor.N()` for DEAD/DISABLED. The active equivalent of Hybrid HUD mode-zero is resolved: `Le/a/d/y.p()I` returns HUD mode field `a`, initialized to zero; `c(I)V` changes it. The complete active-compatible gate is Stage exists, `p()==0`, Player not DEAD/DISABLED via inherited `MapActor.N()`, and no visible attached top-level `Window` on the Stage. Next: obtain actual active Spawn data, implement/test the per-component family hook and proc marker when authorized, and settle the Sacred Fire policy. Do not port Hybrid `SetEffects` wholesale.

## Archive provenance

Volume 1 is an exact copy of the original journal before the split. Its content SHA was verified against the former main file: `9c160504895404b50737029c4a0c8236545ef3bb`.

Volume 2's original active Smali baseline was `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.

Volumes 3 and 4 use the latest active `smali.zip`, SHA-256:
`48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d` (2026-11-19 upload).

The Hybrid Smali archive is `smali_EK_Hybrid.zip`, SHA-256:
`02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

The numbered volumes are append-oriented research journals. Keep this index concise; add new detailed findings to the current volume rather than expanding previous volumes.
