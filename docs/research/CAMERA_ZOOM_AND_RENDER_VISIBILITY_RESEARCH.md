

## Follow-up audit: existing faction-hostility predicate as a possible far-actor filter (2026-11-25)

Current source exposes a verified existing hostility query:
- `GameObject.i()Z` reads the object's `worldfactions` array and asks `WorldFactions.a([I, Integer)` whether those factions are hostile to `WorldFaction.a`.
- `WorldFaction.a` is initialized to faction code **100** in this archive.
- `WorldFactions` checks the relevant faction's `hostileFactions` set, including the two faction slots where applicable.

This is a source-supported faction-hostility predicate and may be useful if future research needs a hostile-only actor category. It is **not** a proven monsters-only predicate: hostile NPCs, summons, scripted actors, faction changes/reputation effects, and actor faction arrays may make it broader or narrower than the desired monster set. The exact current usage and safety of this predicate for render-only filtering need runtime and gameplay audit.

- **2026-11-25 follow-up:** Located existing `GameObject.i()` hostility-to-faction-100 predicate; recorded it as a possible filter, not a monster classification.
