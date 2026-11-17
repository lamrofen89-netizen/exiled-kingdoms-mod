# F-022 reachability audit: exact-version quest and world resources (2026-11-17)

**Finding:** F-022 — duplicate `alchemy_chest` WorldContainer identity key  
**Disposition:** DEPRIORITIZED / static anomaly remains; no supplied-data invocation found  
**Smali baseline:** `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`

## Scope and sources

This follow-up completes the missing quest/world resource check using the exact archives supplied for this project, rather than public reference resources or the unrelated Hybrid mod package.

| Source | SHA-256 | Contents checked | Result |
|---|---|---|---|
| `quests.zip` | `76393e771a1cda166cf46875a56d9a22a699485dec3ee5c2df2d3620d7977fb3` | 378 ZIP entries; 373 text files | No `alchemy_chest`, `OpenWorldContainer`, or `WorldContainer` strings |
| `world.zip` | `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8` | 61 ZIP entries; 59 text files, including `world/rumors.txt` | No `alchemy_chest`, `OpenWorldContainer`, or `WorldContainer` strings |
| `tmx(4).zip` | `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8` | 173 TMX maps; 182 triggers | No direct ID or container-opening action |
| `conversations.zip` | `5324b973506202c65cf2dab7de7938c62d89cc8aebd6dcb5d23fb18bcd45105e` | 1,305 text files | No `alchemy_chest`; 10 `OpenWorldContainer` calls in 9 files, all target other IDs |
| Current Smali | `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9` | 4,719 Smali files | 15 direct callsites of `GameData.d(String):WorldContainer` |

The unrelated `tmx_EK_Hybrid.zip` was explicitly excluded. Its contents do not belong to this mod's audit evidence.

## Current Smali callsite census

There are 15 direct callsites of `GameData.d(String):WorldContainer`:

- 12 UI callsites use literal vault IDs: four variants (`vault`, `vault2`, `vault3`, `vault4`) in the vault window callbacks and eight associated callbacks.
- 2 UI callsites use literal `bag_of_holding`.
- 1 generic callsite is in `GameLogic/ScriptedAction.smali`, where the ID is supplied dynamically through the parsed ScriptedAction data.

The 14 UI callsites therefore do not provide a route to `alchemy_chest`. The only generic route is `ScriptedAction`.

In `ActionsSet.smali`, the action token `openworldcontainer` maps to the ScriptedAction OpenWorldContainer action type. The action executes `GameData.d(data)` in `ScriptedAction.smali`. The exact-version quest and world archives contain no such token, and no `alchemy_chest` string. The same token is absent from the supplied TMX archive. Conversations and item data were checked separately in the prior audit.

## Duplicate-object behavior remains statically confirmed

In current `GameData.d(String)`:

1. A lookup first returns the first existing WorldContainer whose `id` equals the requested string.
2. If no object exists, it creates and stores a first WorldContainer.
3. For `alchemy_chest`, it then creates and stores a second WorldContainer with the same ID, populates the second object, and returns it.
4. A subsequent lookup returns the first object, which is the earlier empty instance.

The duplicate objects and duplicate `WORLD_CONTAINER:alchemy_chest` owner key remain a real static anomaly. This code behavior does not, by itself, prove that current game data reaches the special case.

## Disposition

- **Static duplicate creation:** CONFIRMED.
- **Duplicate owner key:** CONFIRMED.
- **Reachability through supplied TMX, conversations, items, quests, and world resources:** NOT FOUND.
- **Generic ScriptedAction route:** EXISTS in code, but no invocation using `alchemy_chest` exists in the supplied exact-version data.
- **Runtime impact:** NOT DEMONSTRATED.
- **Patch:** NOT RECOMMENDED.
- **Runtime test:** NOT RECOMMENDED unless a concrete caller, runtime log, or additional exact-version data source identifies `alchemy_chest`.

F-022 should remain DEPRIORITIZED / conditional rather than being marked fully closed: the source-level duplicate behavior is proven, but no supplied-data trigger is known. Reopen only if new evidence identifies an invocation or an actual orphan/duplicate container state.

## Verification notes

All three supplied ZIPs used in this follow-up passed ZIP CRC validation. Text scans were case-insensitive and covered all text files in each archive. A negative string search is evidence about these exact archives, not proof that no external, generated, downloaded, or save-derived action can ever supply the string.
