# Cold Start: Hybrid Mod Research

Last updated: 2026-11-17.

## Purpose

Continue the isolated research of the Hybrid mod for the Exiled Kingdoms Android mod project. Hybrid is based on the original Exiled Kingdoms version. The objective is to inventory its modifications, explain them briefly, and port only features explicitly selected by the project owner.

## Repository

- GitHub: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod
- Branch: main
- Research journal: [HYBRID_RESEARCH.md](HYBRID_RESEARCH.md)

## Start here

1. Read this file.
2. Read `HYBRID_RESEARCH.md` in full.
3. Inspect the latest uploaded Hybrid archive. Never infer its contents from an older snapshot.
4. Record archive filename, byte size, SHA-256, entry count, file types, and version markers.
5. Build a concise inventory of modifications, grouping related files into features.
6. Mark evidence separately as confirmed modification, behavioral interpretation, or hypothesis.
7. Do not port anything until the project owner names the feature(s) to port.

## Key known context

The project owner confirms that the Hero Grimoire in the active mod was taken from Hybrid. Treat this as a useful known provenance point. It does not prove that Hybrid's other code is compatible with the active Enhanced Edition build.

## Comparison rules

- Search the current Project files for the active mod's Smali, patches, READMEs, and audit notes whenever comparison data is needed.
- If a current source archive is attached, inspect that exact archive and calculate its SHA-256 before comparing or editing.
- Do not silently substitute historical archives or GitHub reference sources for the current project source.
- The project's deobfuscation and decompiled GitHub repositories are reference material only. Verify every relevant signature against the exact target archive.
- Use Python for archive inspection and Smali analysis.
- Prefer new helper classes and narrow hooks when porting. Minimize changes to original classes.
- Keep patches limited to newly added or modified files.

## Scope separation

Hybrid research is its own workstream. Do not merge its notes into ItemManager, School XP, dungeon-generation, or other subsystem documentation. Cross-reference those systems only when a concrete dependency is found.

## Reporting

For each feature, record:
- What it changes and the player-visible effect.
- Relevant files/classes/resources.
- Call path and hooks, where traceable.
- Dependencies and assumptions.
- Differences from the active mod.
- Porting complexity and compatibility risks.
- Evidence level and unresolved questions.

Never claim an APK build or runtime test unless actually performed.
