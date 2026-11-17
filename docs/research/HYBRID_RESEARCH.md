# Hybrid Mod Research Journal

Status: initialized; no Hybrid archive has been inspected yet.
Last updated: 2026-11-17.

## Purpose

Research the Hybrid mod, which is based on the original Exiled Kingdoms version and contains multiple changes. The goal is to identify its modifications, explain their behavior briefly, and later port only the components explicitly selected by the project owner into the active Exiled Kingdoms: Enhanced Edition Android mod.

## Confirmed context

- The project owner states that the Hero Grimoire currently used in the active mod was taken from Hybrid.
- This establishes provenance, not compatibility or correctness of any other Hybrid component.
- Hybrid archive contents, exact game version, file layout, and modification list are not yet known.
- No code or porting decision is authorized by this initial research setup.

## Research rules

1. Treat each uploaded Hybrid archive as a separate evidence snapshot. Record its filename, size, SHA-256, archive structure, and relevant version markers.
2. Inspect archives read-only first. Do not modify the active project or prepare a port until the owner selects a feature.
3. Use Python for archive inspection, Smali parsing, checksums, and file-level comparison.
4. For comparisons with the active mod, search the current Project files and user-provided active Smali archives. Do not assume an older archive or a reference repository matches the active build.
5. GitHub deobfuscation/decompiled repositories are references only. Verify classes, methods, fields, and signatures against the exact target Smali archive.
6. Classify findings as:
   - Confirmed modification: directly demonstrated by file diff or code.
   - Behavioral interpretation: supported by traced code path.
   - Hypothesis: plausible but not yet verified.
7. For each feature, record affected files/classes, entry points/hooks, dependencies, UI/resources, behavior, compatibility risks, and likely porting scope.
8. Keep this research independent from ItemManager, School XP, dungeon generation, and other subsystem documentation.
9. Do not claim a build or runtime test unless it was actually performed.
10. Publish incremental journal updates to this repository and read them back to verify publication.

## Archive intake ledger

| Snapshot | Filename | SHA-256 | Status |
|---|---|---|---|
| H-001 | Awaiting upload | — | Not inspected |

## Findings

No technical findings yet. The only confirmed fact is that the active mod's Hero Grimoire originated from Hybrid, as reported by the project owner.

## Pending

- Receive the first Hybrid archive.
- Identify version/build markers and archive structure.
- Produce a concise feature inventory.
- Trace the Hero Grimoire implementation as a known provenance case.
- Compare relevant files with the active project source only when the necessary current files are available.
