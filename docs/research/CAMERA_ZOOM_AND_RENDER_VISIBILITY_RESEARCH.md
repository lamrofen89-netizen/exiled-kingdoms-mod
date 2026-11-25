

## Runtime hostility predicate and faction relationship dynamics (2026-11-25)

Further inspection of current Smali:

- `GameObject.i()Z` checks its `worldfactions` array against `WorldFaction.a` (player faction code, initialized as 100) through `WorldFactions.a([I,Integer)`.
- The array predicate checks both faction slots when present, so the hostile predicate is not restricted to the first assigned faction.
- `WorldFaction` contains a runtime `hostileFactions` set; faction relationships are data/runtime relationship state, not a fixed mapping from Bestiary label.
- The Bestiary spawn faction string can be changed/reapplied through NPC update paths; faction relationship values also have runtime reputation/relationship adjustment paths.

Therefore `GameObject.i()Z` is a current hostility-to-player predicate, not a permanent monster classification. It could be useful as one filter for render-only distant candidates if the design intentionally wants currently hostile NPCs, but it would omit neutral/temporarily non-hostile monsters and include any hostile NPC type. It must not be used as the sole classifier if the goal is “all monsters at distance.”

No code changes or runtime tests performed.
