

## User-provided game data cross-reference: map effects and bestiary (2026-11-25)

The user supplied current data tables for `map_effects.txt` and a plant/resource ID table; Files search also surfaced `bestiary.txt`.

### map_effects.txt

Columns include `range`, `duration`, `sprite`, `effect`, and fade times. Values such as Blizzard range 64/80 and Tornado (`effect3`) range 400 are **effect gameplay parameters**, not evidence of camera/render distance. The table may help later when auditing MapEffectEntity visual footprint or map-effect gameplay behavior, but must not be used to infer actor render-distance.

### bestiary.txt

The supplied/search-indexed Bestiary rows include explicit faction text values (e.g. `enemy`, `neutral`, `player`, `beasts`, `arena1`, `npc3`) and sprite/size data. This is a better data source for validating candidate monster filters than the GameObject faction predicate alone. However, faction labels are data categories and must be cross-checked with how current Smali loads/maps faction values before using them in a render-only filter.

Bestiary `Size` values vary (examples in indexed rows include 0.5, 0.6, 0.75, 0.9, 1.0, 1.25, and 1.5), reinforcing the earlier finding that actor visual footprint is variable.

### Resource/plant IDs

The additional plant/resource ID table maps entries such as `blue_orchid`, `red_orchid`, `luminous_fungus`, `deadweed`, `merple`, and `tesur` to numeric IDs and values. It is not directly relevant to camera zoom or actor visibility, except as possible context when auditing category-specific candidate lists.

These user-provided files are reference data only. No implementation or runtime tests were performed.
