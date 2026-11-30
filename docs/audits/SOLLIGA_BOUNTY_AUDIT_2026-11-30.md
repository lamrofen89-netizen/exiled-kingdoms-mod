# Solliga Dynamic Bounty Candidate Audit — 2026-11-30

## Status

- Current candidate v1.3 prepared locally: `Solliga_Bounty_v1_3_candidate.zip`.
- SHA-256: `ed56394d7d140119db1b56f2484c2204951eeb41485b092143c9aea2840e92e2`.
- Static data/XML/register checks: PASS.
- Smali assembly, APK build, install and runtime tests: NOT performed. This is not a release patch.
- v1.1 is superseded because its spawn-table reading was wrong. v1.2 is superseded because it created a geographic selection-frequency skew.

## v1.3 balanced location distribution

The source audit confirmed native selection behavior:

- `DynamicQuest` chooses a variation row uniformly with `FDUtils.a(0, size-1)`.
- `FDUtils.d(locations)` chooses a location uniformly from the semicolon-separated list.
- The variation `rarity` column is not used to weight this constructor's selection.

v1.2 had four I13_2 variations, two variations for most other zones, and two Yeti variations sharing both H13 locations. Therefore v1.2 location probabilities were uneven: I13_2 28.6%, H13_1 and H13_2 7.1% each, and the remaining single locations 14.3% each.

v1.3 changes only the variation table and README, keeping 14 rows while balancing the pool:

| Location | Variation rows | Probability |
|---|---:|---:|
| H12_1 | 2 | 14.3% |
| H12_2 | 2 | 14.3% |
| H13_1 | 2 | 14.3% |
| H13_2 | 2 | 14.3% |
| I13_1 | 2 | 14.3% |
| I13_2 | 2 | 14.3% |
| K11_1 | 2 | 14.3% |

The two H13 locations are split into separate variation rows. I13_2 uses two named primary targets (Ice Shaman and Ice Drake), with native common secondary species. The native table still contains Hobgoblin Warrior and Ice Wolf, but they are not selected as named primary targets in this balanced pool.

v1.3 static checks:

- 14 variation records, 19 columns, unique variation IDs.
- Exactly two variation rows per location; seven locations, equal 14.3% selection probability.
- All primary/secondary IDs exist in Bestiary; I13_2 primary/secondary IDs exist in the native `hobgoblin_ice` table.
- All 87 location rows have unique IDs; all candidate location references resolve.
- All Russian target/location text and EN/RU placeholders verified.
- ZIP CRC PASS; exactly 11 entries/no duplicates.
- TMX XML PASS; only marker-property additions; object-property diff counts remain H12=9, H13=10, I13=12, K11=3.
- One primary marker and at least one secondary marker for every location.
- Smali static register/label scan PASS.

v1.2 remains documented as the superseded candidate that used four I13_2 target variants and shared the two H13 locations. v1.3 has not been assembled, built, installed, or runtime-tested.

### Bounty parameter audit — PASS (static)

- Quest template matches native bounty structure: stages 0, -5, 10, 50, 100; type `B`; required placeholders are present.
- Variation profile: reward table `gold`, duration 8, top faction 70, faction gain 3, faction loss 0, rival-faction field 0. This matches the common native `bounty_varsilia` profile; native bounties also use `gold`/top faction 70, while duration and faction gain/loss vary by bounty.
- Difficulty values are 0, 1 and 2, within the common native bounty range.
- Every candidate minlevel/maxlevel pair matches the referenced target's Bestiary min/max range.
- The `rarity` column is parsed but is not used to weight variation selection in the inspected DynamicQuest constructor. Selection is uniform, as described above.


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

