# ItemManager audit update — F-022 reachability follow-up (2026-11-17)

## Control baseline

- Smali archive: smali.zip
- SHA-256: 229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9
- ZIP entries: 4,936; Smali files: 4,719; CRC check passed.
- Static analysis only. No Smali changes, patch ZIP, APK build, or runtime test.

## 1. Complete direct callsite census for GameData.d(String)

The exact invocation descriptor
Lnet/fdgames/GameWorld/GameData;->d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;
occurs at 15 callsites in the current Smali archive.

- 12 fixed vault references: vault, vault2, vault3, vault4 across the vault UI callbacks.
- 2 fixed bag_of_holding references in the bag UI callbacks.
- 1 data-driven call in GameLogic/ScriptedAction.a(), using the action payload string.

There is no direct Smali literal alchemy_chest outside the special-case implementation in GameData.d(String).

## 2. Data-driven route

The generic route is real:

1. ActionsSet(String) splits action records on semicolon and each record on #.
2. The command openworldcontainer maps to ScriptedAction.ActionType.OpenWorldContainer.
3. The OpenWorldContainer execution branch passes the payload string to GameData.d(String) and opens the returned Lootable.

The Smali constructors show the other ActionsSet sources:
- TMX triggers: TiledMap/Objects/Trigger.
- Conversation actions: GameLogic/ConversationSentence.
- Quest-state actions: GameWorld/QuestState, loaded from data/quests/<quest-id>.txt.
- Rumor actions: GameWorld/Rumor, loaded from data/world/rumors.txt.
- NPC death actions: NPC reads Rules.Spawn.onDieActions, sourced from bestiary rules data.
- Item rule data: current items.txt contains two OpenWorldContainer strings in the OnUse column. The current Item class exposes OnTake and OnEquip as ActionsSet fields but has no OnUse ActionsSet field, so these two strings are recorded as data evidence only; their separate OnUse execution path is not conflated with the generic ScriptedAction route.

## 3. Current user-supplied data checks

### TMX archive

Correct archive: tmx(4).zip, not tmx_EK_Hybrid.zip (the latter belongs to another mod and is excluded from this audit).

- SHA-256: 534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8
- 173 TMX files.
- 182 trigger objects across 76 maps.
- 321 trigger actions.
- No occurrence of alchemy_chest, OpenWorldContainer, or WorldContainer anywhere in the archive.
- No trigger action targets a WorldContainer.

### Conversation archive

- conversations.zip SHA-256: 5324b973506202c65cf2dab7de7938c62d89cc8aebd6dcb5d23fb18bcd45105e
- 1,305 text files.
- 10 OpenWorldContainer action records in 9 files.
- Targets: qwerty, tremadan_chest, tremadan_chest2, I10_house_chest_1, sumka (twice), NG_house_chest_1, NG_house_chest_2, NI_house_chest_1, NI_house_chest_2.
- No alchemy_chest occurrence.

### Item rules

- items.txt SHA-256: 880fd099e4575dc96c9ef72692feef9b83a2d4ee264ce4a0e95b126c822651c5.
- Two OpenWorldContainer action strings:
  - item 7700 Backpack: OpenWorldContainer#sumka.
  - item 10050 Backpack: OpenWorldContainer#backpack1.
- No alchemy_chest occurrence.

### Bestiary and loot

- Available bestiary(2).txt SHA-256: 0f27ec1c812c6c6f0bb2c779751bdcce27aae3fd8533a2196b2ad0604a39a6e5; no alchemy_chest or OpenWorldContainer string.
- Available loot.txt SHA-256: b44bff2223a65521bdd5d90921baa97522c72f4aea1c7ffe442c5a5d737a03ae; no alchemy_chest string. Loot tables are not themselves an ActionsSet source.

## 4. Missing exact-version sources and reference-only check

The current user-supplied set does not include the exact-version data/quests/*.txt files or data/world/rumors.txt loaded by the Smali code.

The public reference repository was checked as a secondary source:
- Repository code search for alchemy_chest returned no matches.
- Its recovered base data/world/rumors.txt contains neither alchemy_chest nor OpenWorldContainer.
- The reference is not treated as proof of compatibility with the current Smali/game-data version.

## 5. F-022 disposition

- Duplicate physical WorldContainer creation and duplicate canonical owner key remain statically confirmed.
- No invocation of GameData.d("alchemy_chest") was found in the supplied TMX, conversation, item, or bestiary data.
- The generic ScriptedAction route can accept arbitrary container IDs, but no current supplied source passes alchemy_chest.
- Exact-version quest and rumor files remain unverified; therefore this is DEPRIORITIZED / REACHABILITY NOT ESTABLISHED, not fully closed.
- Do not patch and do not run another in-game test without a concrete invocation path or runtime log.

### Next evidence needed

Only if F-022 must be fully closed: inspect the exact-version data/quests/*.txt and data/world/rumors.txt assets from the target APK, or capture a runtime trace showing a call with the exact key alchemy_chest. No forced failure injection is justified.
