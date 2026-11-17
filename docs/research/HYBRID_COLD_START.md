# Cold Start: Hybrid Mod Research

Last updated: 2026-11-17.
Current state: first-pass inventory and active-project comparison completed; no port has been started.

## Purpose

Continue the isolated research of the Hybrid mod for the Exiled Kingdoms Android mod project. Hybrid is based on the original Exiled Kingdoms version. The objective is to inventory its modifications, explain them briefly, and port only features explicitly selected by the project owner.

## Repository

- GitHub: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod
- Branch: main
- Research journal: [HYBRID_RESEARCH.md](HYBRID_RESEARCH.md)

## Start here

1. Read this file.
2. Read `HYBRID_RESEARCH.md` in full.
3. The seven Hybrid archives are recorded in the journal with SHA-256 and structure. If the user uploads replacements, calculate fresh hashes and treat them as new snapshots.
4. Review the first-pass findings, especially the Hybrid V5 skill engine and Hero Grimoire divergence.
5. Do not port anything until the project owner names the feature(s) to port.

## Key known context

The project owner confirms that the Hero Grimoire in the active mod originated from Hybrid. Direct comparison shows that current Grimoire classes have diverged from the Hybrid versions. Do not assume the current grimoire is a byte-identical copy.

## Active comparison bases

At the time of the first-pass comparison:
- Smali: `smali(20261117-044445).zip`, SHA-256 `ba88953d179f5b6e37980cc89bf252a437253ece5ea6bebbd8d470c8dcdbb3de`.
- Rules: `rules(8).zip`, SHA-256 `074de4cae16660f4cc78d9f7cd464e488cc991267be2804b81c71992c3bf7218`.

These are comparison snapshots, not a permanent compatibility guarantee. Before any code edit, inspect the latest user-provided target Smali archive and calculate its SHA-256.

## Comparison rules

- Search the current Project files for active Smali, rules, UI, graphics, quest, and world archives whenever comparison data is needed.
- Never silently substitute historical archives or GitHub reference sources for the current project source.
- The project's deobfuscation and decompiled GitHub repositories are reference material only. Verify every relevant signature against the exact target archive.
- Use Python for archive inspection and Smali analysis.
- Prefer new helper classes and narrow hooks when porting. Minimize changes to original classes.
- Keep patches limited to newly added or modified files.

## Scope separation

Hybrid research is its own workstream. Do not merge its notes into ItemManager, School XP, dungeon-generation, or other subsystem documentation. Cross-reference those systems only when a concrete dependency is found.

## Known limitations of supplied material

- Conversation, music, and sound folders were not supplied.
- Quest files are available, but complete dialogue branching cannot be studied until the conversation data is supplied.
- No APK build or runtime test has been performed as part of this research.

## Reporting

For each selected feature, record:
- What it changes and the player-visible effect.
- Relevant files/classes/resources.
- Call path and hooks, where traceable.
- Dependencies and assumptions.
- Differences from the active mod.
- Porting complexity and compatibility risks.
- Evidence level and unresolved questions.

Never claim an APK build or runtime test unless actually performed.
