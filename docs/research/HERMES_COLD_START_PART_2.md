# Hermes cold-start audit — Part 2

Lifecycle, identity and persistence (passes 33–66)

Split from the original cold-start on 2026-11-30. Research notes only; hypotheses are not confirmed findings or implementation decisions.

## Pass 33: transitions, follower snapshots and runtime-ID churn

Level transition saves the current level (GameLevelData.i() then Serializer.f()), records player area, updates Party follower snapshots via GameLevelData.o(), clears level collections (k()), changes CurrentLevel and loads/initializes the target. Follower records are partial snapshots: spawn_id + serialized tag/conversation/name/portrait/wander/conditions, missing HP, dismiss time and last level. o() matches live NPCs by spawn_id+tag and refreshes missingHP/dismissTime/lastLevel.

Follower restore (GameLevelData.m()) either matches an existing NPC by spawn_id+tag and removes the duplicate follower restore record, or constructs a fresh NPC from copied Spawn plus overrides, assigns tag, player coordinates, spawner ID 0, faction, registers and initializes it. Fresh runtime uniqueID. It restores missingHP/lastLevel; if dismissTime>0 it restores dismissTime and flags respawned/summoned/outsider. This is reconstruction, not object continuity.

Active Party companion is relocated during level setup, gets NPC.v(0) and GameObject.o() (new runtime ID), then faction/AI/register/init/recovery setup. Other observed o() callers: Party NPC reuse/relocation in MonsterSpawn.y(), duplicate-ID repair in GameLevelData.b(), duplicate-ID repair in GameLevel.a(F). Runtime IDs are therefore mutable and level-local, not durable identity.

Identity policy: profiles must distinguish ordinary marker spawn, Party follower reconstruction, active companion relocation, summons, event-child NPCs. Stable marker identity is map/area + marker identity/descriptor with collision handling and final definition/context. Follower requires separate persistent Party/follower identity. Runtime key remains area + uniqueID + lifecycle generation and must be rebound after restore/reallocation. Source audit only; no patch/build/game test.


## Pass 34: Party registration identity keys

NPC.z0() sets companion AI/faction and timing. If companionSpawn is true it registers in Party companions; otherwise, if NPC.P() is false, it creates a Party follower snapshot from spawn_id and NPCSerializedSpawnData (conversation/name/portrait/tag etc.). Party active-companion registry and lookups/dedup use spawn_id only. Party follower snapshot dedup uses spawn_id + tag + name (with permissive null/name handling). These are vanilla Party bookkeeping keys, not robust Hermes identity IDs.

Follower fields are reconstruction data and not guaranteed unique: tag can be empty/randomized on ordinary marker spawn; name may be localized/overridden. Several Party helper paths use tag-only matching, and summon cleanup/expiry checks tag contains "summon" then looks up by tag. Hermes must not inherit these broad lookup semantics as profile identity. Keep logical profile separate from Party membership and runtime actor binding. Source audit only; no patch/build/game test.


## Pass 35: persistence envelope and independent state layers

Serializer.SaveGame creates SaveGameData containing GameData (Party follower/companion records), GameLevelData (live NPCs/objects) and MessageRouter queue, then serializes the envelope. LoadGame restores GameData first, initiates transition to saved CurrentLevel, applies saved leveldata, then revalidates/initializes level state. Level-only Serializer.f() serializes GameLevelData separately; transition sequence saves level, updates Player remembered area and Party follower snapshots via GameLevelData.o(), then unloads/clears the level and switches CurrentLevel. Do not assume level-only save commits Party follower snapshots into the main save file. Hermes must reconcile Party records and level NPC state explicitly and idempotently; they are independent sources, and restored actors can receive new IDs. Source audit only; no patch/build/game test.


## Pass 36: correction on marker IDs and saved-level durability

Bundled LibGDX Json reflection walks class hierarchy and serializes non-static, non-synthetic, non-transient fields after making fields accessible. Thus protected GameObject.uniqueID and GameLevelData.lastID are included in level JSON. Serializer.f() writes full GameLevelData; saved-area load restores the object including allocator and object IDs. Fresh map initialization/reset calls GameLevelData.C() to set lastID=1, and construction allocates IDs in order through GameLevel.d(). Marker IDs are therefore construction-order-dependent across fresh reconstruction/reset, but preserved inside a saved-level snapshot. Correction to earlier broad wording: marker IDs are save-local durable, not globally durable. Hermes can use marker IDs for association while restoring the same saved area snapshot, but persistent profiles need area + stable marker descriptor/unique_tag with collision handling; runtime actor IDs remain separate. Source audit only; no patch/build/game test.


## Pass 37: spawn marker fingerprint and mutable fields

Map parser populates marker coordinates, tag, conditions, quest/event location/spawn, explicit unique_tag, faction, name/facing and spawn-table context. Marker unique_tag is separate from tag and copied to NPC only when non-empty; strongest optional persistent hint, collision-check in area. Empty tag is randomized to hex by MonsterSpawn.y() and written back, so not stable across fresh reset. Marker spawn_id mutates for rare/uncommon selection and dynamic quest/event variants; do not use current spawn_id alone as original definition.

Fallback profile fingerprint: area/map ID + coordinates + marker type + original/base/variant spawn descriptor + quest/event context, with collision handling. unique_tag primary when present; tag/name/faction only supporting evidence because mutable/overridden. Source audit only; no patch/build/game test.


## Pass 38: load reconciliation removals are not deaths

GameLevelData.a(savedData) installs saved level data then filters NPCs. In normal load mode it removes records matching Party followers by spawn_id+tag OR NPC.I0() (AI instanceof CompanionAI). In Serializer loading mode, active companion saved duplicate is removed by spawn_id, then current Party companion is re-IDed/rebound and initialized. These are Party restoration/reconciliation filters, not death/despawn. Hermes needs a PARTY_RESTORATION/SAVED_LEVEL_RECONCILIATION lifecycle class and must not infer death from saved NPC absence until Party reconstruction is accounted for. Source audit only; no patch/build/game test.


## Pass 39: saved-area validity and reset

Ordinary transition restoration (Serializer.e=false) checks NPC lastTick range: max lastTick must not be ahead of current gameTime; oldest positive lastTick + 1080 game-time units must not be strictly less than current gameTime (24 game-hours on verified 45 units/hour scale). Empty spawn list can also be invalid when map loader reports expected spawn markers. Invalid state sets GameLevelData.c and transition resets/reconstructs the area. Full save/load (Serializer.e=true) bypasses this age check and follows active-Party companion reconciliation. Treat area-state expiration/reset as LEVEL_RESET/AREA_SAVED_STATE_EXPIRED, not death or profile deletion. Source audit only; no patch/build/game test.


## Pass 40: downed follower snapshot ordering

Transition runs GameLevelData.i() before level serialization and later GameLevelData.o() captures Party follower snapshots. i() removes exact ActorState.e NPCs; o() resets missingHP and dismissTime to 0 before matching live NPCs by spawn_id+tag, but does not reset lastLevel. If a downed follower was removed first, snapshot fields remain zero and lastLevel may remain stale. Restore applies missingHP/dismissTime only when >0. Source suggests downed followers can be reconstructed without prior HP deficit/dismiss timer; runtime behavior not tested. Hermes should observe/capture before vanilla cleanup, not trust post-cleanup Party snapshot. No patch/build/game test.


## Pass 41: random tag / follower restore duplicate risk (unconfirmed)

Empty marker tag is randomized by MonsterSpawn.y() and written to marker/NPC. Party spawn suppression checks spawn_id+tag; follower reconstruction matches existing NPC by spawn_id+tag; follower snapshot retains old tag. Fresh marker reconstruction can generate a different random tag, so if marker activation and follower restore overlap, matching/suppression can fail and duplicate logical NPC instances may occur. Activation ordering is not yet proven. Required test: recruit empty-tag marker NPC, transition, force area reset/fresh map reconstruction, inspect NPC count/tags through marker spawn and follower restore. This is a hypothesis, not a confirmed vanilla bug. No patch/build/game test.


## Pass 42: spawnerID origin association

NPC.H0() getter and v(int) setter expose spawnerID. Positive ID resolves map object and stores marker coordinates as spawnPos; zero/nonpositive uses NPC coordinates. Ordinary MonsterSpawn.y() assigns marker uniqueID. Follower reconstruction explicitly sets spawnerID=0; active companion relocation also clears marker link. Summons/event children are independent creation paths. spawnerID is private but serialized by bundled Json reflection. Treat positive marker link as saved-area association only; lifecycle source classes: MARKER_BOUND, PARTY_RECONSTRUCTED, SUMMON, EVENT_CHILD, INDEPENDENT. No patch/build/game test.


## Pass 43: Party hidden state

Party.k() sets hiddenFollowers=true, saves activeCompanion into hiddenCompanion if present, then clears activeCompanion. Party.p() clears hiddenFollowers, restores activeCompanion from hiddenCompanion, then clears hiddenCompanion. GameLevelData.m() skips normal follower restore while hiddenFollowers=true; active companion restore also skipped because activeCompanion is blank. Both Party hide/unhide methods are ScriptedAction-driven. This is scripted suppression, not death/despawn/profile removal; retain profiles and rebind after unhide/reconstruction. No patch/build/game test.


## Pass 44: spawnPos lifecycle

NPC.v(markerID>0) resolves marker and copies marker coordinates to spawnPos. NPC.v(0) refreshes NPC coords and uses its own position. Follower reconstruction and active-companion relocation place NPC near Player then clear marker link with v(0), making spawnPos their restored/player position. Private spawnPos is JSON-persisted in level snapshots but overwritten in these reconstruction paths. It is behavioral leash/reset state, not logical profile identity. No patch/build/game test.


## Pass 45: initial spawn marker activation order is a source gap

Direct MonsterSpawn.y() paths confirmed: SPAWN/RESPAWN message handling, ScriptedAction NPCSpawn, and GameLevelData.q() on day/night transition when cycle/conditions allow and no linked NPC exists. Map parser adds markers but inspected code has no direct y() call; MapItem.E() only updates collision grids. Map assets/trigger scripts are absent from current source archive, so initial spawn activation order relative to follower reconstruction is unknown. Random-tag duplicate remains a possible test case, not a confirmed bug. No patch/build/game test.


## Pass 46: unique_tag semantics correction

NPC death appends non-empty unique_tag to GameData.deadNPCs via GameData.l(String); GameData.g(String) checks contains. Map parser and Conditions use this global GameData list to suppress/recreate static NPC and spawn markers based on persistent death flags. Append is not deduplicated. unique_tag is explicit map property but assets unavailable to assess uniqueness; duplicate tags can couple vanilla death suppression. Hermes may use it as strong supporting identity evidence after area collision-check, but not as UUID; vanilla deadNPCs and Hermes lifecycle/death must remain separate. No patch/build/game test.


## Pass 47: deadNPCs save scope

GameData constructor initializes deadNPCs. Singleton reset/new game creates a fresh GameData, resetting list. SaveGameData serializes GameData, so deadNPCs persists save/load and transitions. GameData.l(tag) appends without dedup; g(tag) contains-check. Scope is save/game-global, not map. Treat vanilla persistent death suppression as separate signal from Hermes profile lifecycle/death/revival; never delete profile solely because vanilla suppresses spawn. No patch/build/game test.


## Pass 48: follower snapshot loses marker unique_tag

NPC.z0() builds follower spawn data from conversationTag/name/portrait/tag and other fields, but NPCSerializedSpawnData contains no unique_tag or spawnerID. Follower reconstruction uses this snapshot and explicitly sets spawnerID=0; original marker unique_tag/provenance are not restored. A recruited marker NPC with explicit unique_tag may therefore reconstruct without that tag, potentially changing vanilla permanent-death flag behavior if it dies after reconstruction (source hypothesis, not runtime-tested). Hermes should preserve origin metadata in its own profile before Party conversion and rebind separately. No patch/build/game test.


## Pass 49: follower snapshot field audit

GameLevelData.m() reconstructs Spawn from Rules.Spawn, applies follower conversation_id, wander_range, optional name, portrait and tag, then places NPC near Player, sets spawnerID=0, player faction, registers/initializes, calls NPC.z0(), applies missingHP if >0, dismiss/temporary flags if dismissTime>0, and lastLevel if >0. NPC.z0() follower snapshot uses conversationTag/name/portrait/tag with fixed empty values for other data fields. Marker conditions/shop/faction overrides, unique_tag, spawnerID and original marker origin are not preserved in follower snapshot. Existing NPC reconciliation is spawn_id+tag only. Hermes should retain its own provenance/profile snapshot across Party conversion. No patch/build/game test.


## Pass 50: Party follower records are not refreshed/merged

Party.a(spawn_id, spawnData) deduplicates by spawn_id + tag + name and returns without updating existing snapshot; otherwise appends a new Follower. GameLevelData.o() refreshes only missingHP/dismissTime/lastLevel. Name changes may fail the dedup key and create another record instead of update. Party records are partial reconstruction data, not a profile DB. Hermes needs its own identity merge/version policy. No patch/build/game test.


## Pass 51: follower removal and dismiss paths

NPC.O0() restores AI/faction from Rules.Spawn and calls Party removal by spawn_id+tag+name (clears activeCompanion on spawn_id match or removes follower record). NPC.F0() shows DISMISSED, calls Party.b(), marks destroy and schedules cleanup. Party.b() removes only follower snapshots whose tag contains "summon" and dismisses matching live NPCs by tag. Party.a(tag) is a separate tag-only follower-record removal. Keep STOP_FOLLOWING/PARTY_DISBANDED, TEMP_SUMMON_DISMISSED, SCRIPTED_TAG_REMOVAL and DESTROY_CLEANUP separate from death. No patch/build/game test.


## Pass 52: DisbandAll membership vs roster

Party.a() marks current active companion destroy, clears activeCompanion, marks current live NPCs with P() true destroy, and clears Party.followers. It does NOT clear Party.companions roster. Therefore DisbandAll removes current membership/follower records/live actors but leaves registered companion roster. Hermes must separate profile, roster, active designation, follower snapshot and live actor; disband is not death/profile deletion. No patch/build/game test.


## Pass 53: companion roster object semantics

Party.a(NPC) sets activeCompanion by spawn_id and deduplicates companions roster by spawn_id only. If an entry already exists, incoming NPC is not replaced; Party.n() upkeep/UI update runs. Otherwise the full NPC object is added. SaveGameData serializes roster NPC objects; level load filters saved level duplicate by active spawn_id and relocates/re-ID/reinitializes Party roster object. Same-spawn_id logical instances cannot be represented separately and incoming instance does not refresh roster object. Hermes must not use this roster key as universal identity. No patch/build/game test.


## Pass 54: direct NPC constructor inventory

Archive-wide Python scan confirms 4 direct NPC constructors: MonsterSpawn.y() primary marker NPC, MonsterSpawn.y() secondary event child, GameLevelData.m() Party follower reconstruction, SkillActions summon. Map parser StaticNPC uses separate StaticNPC class. Saved NPCs are JSON-deserialized; active companion relocation reuses Party roster object. Lifecycle classes: MARKER_BOUND, EVENT_CHILD, PARTY_RECONSTRUCTED, SUMMON, JSON_RESTORED, ACTIVE_COMPANION_RELOCATED. Avoid global NPC constructor hook; use narrow verified lifecycle hooks. No patch/build/game test.


## Pass 55: inactive roster IDs are not live actor IDs

Party.companions stores NPC objects; nonactive roster entries can retain old area-local uniqueIDs and are not current-level actors. GameLevelData.m() active-companion relocation moves Party.c() object to Player, clears spawner link and GameObject.o() assigns fresh current-level ID before init/register. Hermes must separate persistent companion profile/roster from live actor binding; exclude inactive roster from current-level ID indexes and rebind on activation. No patch/build/game test.


## Pass 56: lifecycle identity synthesis and verification matrix

Architecture: Persistent Profile (logical identity/evolution/origin/death history) separate from Party/world membership (roster/active companion/follower snapshot/hidden/summon) separate from Runtime Actor Binding (area + runtime ID + lifecycle generation).

Origin classes: MARKER_BOUND, EVENT_CHILD, SUMMON, PARTY_RECONSTRUCTED, ACTIVE_COMPANION_RELOCATED, JSON_RESTORED; STATIC_NPC separate hierarchy. Events: SPAWNED, OBSERVED, DEATH, RECOVERED, MARKER_CONDITION_REMOVED, AREA_RESET, LEVEL_STATE_EXPIRED, PARTY_HIDDEN, PARTY_RESTORED, STOP_FOLLOWING, SUMMON_DISMISSED, PARTY_DISBANDED, RUNTIME_ID_REALLOCATED. Never collapse removal/suppression/reset/dismiss/disband/death.

Required test matrix: same-area save/load rebind; area transition; expired level reset; unique_tag death flag separate; follower conversion/reconstruction preserves Hermes origin; downed follower captured before vanilla cleanup; active companion re-ID; hide/unhide; DisbandAll membership vs roster; summon expiry; event-child; duplicate ID repair; same spawn_id roster collision; empty-tag marker reset risk; follower reconstruction loses unique_tag. These are test-plan items, not game results. Synthetic tests cover policy/invariants; random tag/marker activation/save-load behavior needs in-game verification. No patch/build/runtime test.


## Pass 57: StaticNPC lifecycle distinction

StaticNPC extends MapSprite, not MapActor/NPC; no AI/combat/ActorState death-recovery and its frame update `a(F)` is empty. It stores display/shop/conversation/script-tag/spawnConditions. Map parser creates it only when conditions pass and a separate persistent-death-tag check (GameData.deadNPCs) does not suppress it; permanent-death tag is checked before construction and not retained on instance. The instance tag is script matching, distinct from death tag. GameLevelData.a() checks saved staticNPC conditions and destroy-marks failures; only one caller found, in saved-area restore, so not per-frame reevaluation. Scripted NPCDespawn calls StaticNPC.y() (no-op override) then explicitly destroy-marks tagged instances; composite-list rebuild removes them. GameLevelData.k() clears staticNPCs on reset/unload. IDs allocated by GameObject constructor are area-local. Keep static residents separate from mobile NPC profiles/tactics/death/recovery. Source audit only; no patch/build/game test.


## Pass 58: StaticNPC renderer visibility and activation

Renderer grid assigns MapSprite.visibleToPlayer and draws StaticNPC via a(Batch). Activable UI includes StaticNPC only when visibleToPlayer=true. StaticNPC.z() returns 18; interaction scan uses axis-wise abs(X/Y) <= z()+2 (20), square threshold, not a proven Euclidean radius. Dialogue panel resolves StaticNPC by script tag and uses runtime ID/name/portrait/Coords. These are UI target handles and renderer/interaction state, not tactical AI or combat observation. Hermes should separate dialogue/resident interaction from mobile tactical behavior. Source audit only; no patch/build/game test.


## Pass 59: StaticNPC profile identity metadata gap

Map parser reads StaticNPC unique_tag and checks GameData.deadNPCs before construction, but unique_tag is not passed to StaticNPC constructor or stored on instance. Constructed object stores coordinates, region/sprite, facing, conversationTag, portrait/gender/name, shop, script tag, ConditionsSet. Instance hook cannot recover unique_tag without parser-boundary capture/map descriptor. Profile identity: area + explicit unique_tag when available with collision checks; fallback descriptor coordinates+region/sprite/facing+conversation+script tag+name+portrait/gender. Runtime uniqueID is area-local only. Map assets unavailable to check uniqueness. No patch/build/game test.


## Pass 60: StaticNPC condition evaluation cadence

Parser evaluates conditions before creating StaticNPC. Saved-area restore invokes GameLevelData.a(), which reevaluates each saved StaticNPC.spawnConditions and destroy-marks false results; only one caller found in GameScreen saved-area restore. StaticNPC frame update is empty and no other condition evaluation references found. Conditions therefore are not continuously reevaluated during active area from observed source. Distinguish CONDITION_FALSE_AT_PARSE, CONDITION_FALSE_ON_SAVED_RESTORE, SCRIPT_REMOVED and AREA_RESET; Hermes should not continuously reevaluate/mutate vanilla presence. Cleanup deferred via composite-list rebuild. No patch/build/game test.


## Pass 61: possible StaticNPC unique_tag suppression gap on saved-area restore (hypothesis)

Fresh map parser checks StaticNPC unique_tag against GameData.deadNPCs before construction. Saved-area restore GameLevelData.a(savedData) rechecks only ConditionsSet; instance does not retain unique_tag. If tag becomes dead after area snapshot, saved restore may retain StaticNPC while fresh parse would suppress it, provided Conditions still pass. Map data and scenario not available; unconfirmed. Required test: save resident area, add tag to deadNPCs, restore area and compare fresh parse/restore. No patch/build/game test.


## Pass 62: StaticNPC script-tag removal scope

NPCDespawn trims requested and StaticNPC MapObject.tag then exact case-sensitive compares; invokes StaticNPC.y() (no-op override), then explicitly destroy-marks every matching instance. No unique_tag/runtime ID/name/coordinates used; duplicate script tags can remove multiple StaticNPCs in current area. Cleanup deferred to composite-list rebuild. Classify as SCRIPT_TAG_REMOVAL, not individual death/profile deletion. No patch/build/game test.


## Pass 63: StaticNPC runtime IDs and persistence

StaticNPC inherits GameObject; constructor allocates area-local uniqueID through GameLevel.d(). ID is used by activable/dialogue UI. Bundled Json reflection serializes non-static/non-synthetic/non-transient inherited fields, so StaticNPC uniqueID and fields are in saved GameLevelData. Saved-area snapshot can preserve old IDs; fresh map parse allocates in construction order. Do not treat ID as profile identity; binding is area+ID+generation and rebind after fresh parse/repair. Profile key: parser-captured unique_tag (if available, collision checked), else descriptor. No patch/build/game test.


## Pass 64: deadNPCs writer call-site inventory

Python archive scan found one GameData.l(String) writer call: NPC.E() death/reward method. ScriptedAction/map object branches inspected do not write deadNPCs. StaticNPC unique_tag parser gate is thus driven by a prior mobile NPC death tag (or external/save data, not found). Pass 61 hypothesis refined: saved StaticNPC snapshot may survive restore after a mobile NPC death adds a matching global tag because restore rechecks ConditionsSet only. Actual map-data coupling unknown; test affected map only, no patch/build/game test.


## Pass 65: StaticNPC destroy cleanup timing

GameLevelData.y() composite sprite-list builder removes destroy=true StaticNPC entries from staticNPCs before appending remaining entries. GameLevel frame rebuild uses this composite list. StaticNPC.a(F) and StaticNPC.y() are no-ops; removal is by list cleanup. GameLevelData.a() condition prune only marks destroy; restore sequence p() only processes mapItems, so resident removal waits until composite rebuild. A save before rebuild may serialize destroy=true; restored rebuild should remove it. Source audit only; no patch/build/game test.


## Pass 66: NPCTryToDespawn StaticNPC behavior

Ordinal 59 NPCTryToDespawn maps pswitch_2b (verified in pass 30). MapActors receive MapSprite.y() distance logic. StaticNPC.y() is a no-op, then a second exact trimmed tag scan marks every matching StaticNPC destroy=true unconditionally. Thus NPCTryToDespawn's distance behavior does not apply to StaticNPCs; duplicate tags are group removed. Source-confirmed, runtime untested. Classify SCRIPT_TAG_REMOVAL, not death/profile deletion. No patch/build/game test.
