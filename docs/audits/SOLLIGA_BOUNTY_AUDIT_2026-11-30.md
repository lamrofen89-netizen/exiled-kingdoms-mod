# Solliga Dynamic Bounty Candidate Audit — 2026-11-30

## Status

- Candidate v1.2 prepared locally: `Solliga_Bounty_v1_2_candidate.zip`.
- SHA-256: `40159d0bc944bfaf5951511d26fdc1fe7287307c433325a867ae1bd02f876541`.
- Static data/XML/register checks: PASS.
- Smali assembly, APK build, install and runtime tests: NOT performed. This is not a release patch.
- v1.1 is superseded. Its correction claiming the I13 native spawn table contained only Ice Shaman/Ice Drake was wrong.

## Sources inspected

User-supplied files on 2026-11-30:

| Source | SHA-256 |
|---|---|
| `EK ENB 3.0_src.zip` | `148a5abf31a454b2c8500b6c8c95538325dcf9be10b1b9c1ec6b7ca6a4b4be74` |
| `world.zip` | `f41c2b382bc6942b0f51eaeaca148c1df2582fa066e0246ddd63a2417e9645e8` |
| `quests.zip` | `76393e771a1cda166cf46875a56d9a22a699485dec3ee5c2df2d3620d7977fb3` |
| `rules.zip` | `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218` |
| `tmx.zip` | `ebd63a1023a20837d6cde7580961e1494808e162a8c247a055c7ff99c9b36a8a` |
| `conversations.zip` | `5324b973506202c65cf2dab7de7938c62d89cc8aebd6dcb5d23fb18bcd45105e` |
| `events.txt` | `17a2fc28fd001607c562681091a3c54a22437e4533286054d651ac471ff38478` |
| `event_locations.txt` | `42405ae69f4160591f21374193d5108febf7e001197310966b5c206b0d6d7e3a` |

The `EK ENB 3.0_src.zip` snapshot above is the source used for this bounty/QuestVariation audit. It is not claimed to be byte-identical to the separate ItemManager cold-start baseline.

## Native mechanism confirmed

This feature uses the existing bounty/quest-variation system, not a new rumor mechanic:

1. `QuestVariation` records are selected by the native DynamicQuest constructor from the quest's variation list.
2. The selected variation chooses one location ID from its semicolon-separated `locations` field.
3. `quests/variations/quest_locations.txt` supplies the localized description for `#LOCATION#`.
4. TMX spawn objects marked `quest_location` + `quest_spawn=1` are the primary target spawn; `quest_spawn=2` uses the variation's secondary spawn ID.
5. The native `QuestLocation` language mapping confirms Settings language code 3 selects Russian.

The separate `events.txt` / `event_locations.txt` dynamic-event rumor system is not required and is not modified. No new mechanics were added.

## Candidate scope

- Quest ID: `bounty_solliga`; already present in `quests/list.txt`.
- Solliga Town Hall reference corrected from unfinished `bounty_turam` to `bounty_solliga`.
- 14 variations across 7 locations:
  - H12_1 white wolves
  - H12_2 polar bears
  - H13_1 and H13_2 ordinary yetis
  - I13_1 polar bears
  - I13_2 hobgoblin-ice spawn table
  - K11_1 coastal beasts
- The Ancient Yeti `yeti_ancient` unique/story spawn on H13 is excluded from quest markers.
- English, Spanish and Russian quest text, location text and target names are included.
- RU target support appends field 19 (`target_RU`) and adds minimal support to `QuestVariation.smali`. Existing 18-column files fall back to their pre-existing target string; this preserves the original fallback behavior for other languages and old data.

## I13_2 correction

The exact native `world/spawntables/hobgoblin_ice.txt` contains all four entries:

- `hobgoblin_warrior`
- `ice_wolf`
- `ice_drake`
- `ice_shaman`

The corresponding bestiary entries also exist. v1.2 restores the four-target pool: Grask (Hobgoblin Warrior), Vesk (Ice Shaman), Rimeclaw (Ice Drake), Shadow (Ice Wolf). Primary and secondary spawn IDs for every row are present in the native table. Common secondary species are retained for the shaman, drake and wolf variants.

## Static validation

- 14 variation records; 19 columns each; unique IDs.
- All primary/secondary spawn IDs exist in Bestiary.
- All variation location IDs exist in the candidate `quest_locations.txt`; 87 total location rows, no duplicate IDs (80 original + 7 Solliga).
- I13_2 primary and secondary IDs all match native `hobgoblin_ice` table entries.
- All 14 Russian target fields are populated.
- English and Russian quest text contain the required `#TARGET#` / `#LOCATION#` placeholders.
- TMX XML parsing passes for H12/H13/I13/K11.
- TMX diff by object order confirms only marker properties were added, with object-property change counts H12=9, H13=10, I13=12, K11=3.
- Marker coverage: each of the 7 location IDs has exactly one `quest_spawn=1` and at least one `quest_spawn=2`.
- `QuestVariation.smali`: static branch/label/register review passes; constructor uses v0-v2 with .locals 3; target method uses v0-v1 with .locals 2. No duplicate labels within methods or unresolved branch labels. No Smali assembler was available, so syntax/DEX verification remains unconfirmed.

## Patch contents

Changed-only archive, 11 files:

- `data/quests/bounty_solliga.txt`
- `data/quests/RU/bounty_solliga.txt`
- `data/quests/variations/bounty_solliga_var.txt`
- `data/quests/variations/quest_locations.txt`
- `data/tmx/H12.tmx`
- `data/tmx/H13.tmx`
- `data/tmx/I13.tmx`
- `data/tmx/K11.tmx`
- `data/world/castles.txt`
- `smali/net/fdgames/GameWorld/QuestVariation.smali`
- `README_Solliga_Bounty_v1_candidate.md`

## Next gates

1. Finish static review of bounty reward, difficulty and selection parameters.
2. User-side Smali assembly/Apktool build; report any exact build error.
3. Runtime: contract acceptance at Solliga Town Hall, primary/secondary target spawning at each location, target name/localization, kill completion, reward collection, repeat generation, and area transitions.
4. Do not mark accepted until the user reports runtime results.

