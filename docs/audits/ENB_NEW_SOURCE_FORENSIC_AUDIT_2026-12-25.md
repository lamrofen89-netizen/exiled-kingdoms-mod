# ENB_new source forensic audit — 2026-12-25

## Status

**Workstream opened; preliminary static inventory only.** This is an investigation branch, not a patch branch. No game code has been modified.

- Repository: `lamrofen89-netizen/exiled-kingdoms-mod`
- Branch: `audit/enb-new-deobfuscation-2026-12-25`
- Branch base: `main` at `91930412f9a708dd9e2368d7b188d3b3b692eabe`
- Uploaded source archive: `ENB_new.zip`
- SHA-256: `ba96544745ddc6aeeee2ba08d89fe1ed25b6f7173775ac6f67c07c9e6c86c36a`
- Archive size: 82,004,271 bytes
- ZIP entries: 5,113
- ZIP CRC: PASS
- Smali files: 2,125
- DEX files inside this source archive: none

## User-provided context

The user reports that approximately 1% of obfuscation remains. This percentage is an owner estimate and has not been independently measured.

The user also clarified that some heavy `assets` content is intentionally omitted from the source archive, including music, sound and location resources. Their absence must not be reported as evidence of a broken or incomplete codebase. This audit focuses on executable code and code/resource references, not asset completeness.

The separately uploaded `classes2.dex` was subsequently identified by the user as belonging to the **old APK**, not the new ENB build. It is therefore a historical comparison artifact only and must not be used to claim that classes are missing from the new APK.

Historical file facts:
- `classes2.dex`: 24,156 bytes
- SHA-256: `0f628a5b62daf0dd215c5b411337da9f3a8467803f86fd86d842d8880fda79e7`
- The file represents only the old APK's second DEX. It is not a complete old-APK code inventory.

## Initial archive inventory

The archive contains 2,125 Smali files. The package distribution includes:
- `net/`: 1,090 classes
- `com/`: 1,007 classes
- `android/`: 14 classes
- Other roots: 14 classes

Within the project namespaces:
- `net/fdgames/`: 913 classes
- `net/enb/`: 177 classes

A first-pass descriptor/path check found zero mismatches: each parsed class descriptor matched its Smali file path.

A first-pass reference scan found 2,416 distinct class descriptors and 291 descriptors without definitions in this archive. This raw number is **not** a missing-class count: it includes Android framework and external-library types that are expected to be supplied by the platform or dependencies. After filtering to internal `Lnet/...` references, zero unresolved references were found in the current archive's `net/` namespace.

This is a useful structural baseline, not proof that the new APK is complete or that runtime behavior is intact. The source archive contains no DEX files, so the exact packaged DEX contents cannot be inferred from it.

## Questions still open

1. Which old game classes/methods were removed, renamed, merged or replaced during the developer's deobfuscation/refactoring?
2. Which new ENB hooks still target old methods or rely on old initialization/lifecycle behavior?
3. Which original game methods changed semantics or control flow even though their signatures survived?
4. Which old classes are absent from the new source by design, and which absences indicate a broken dependency?
5. Does the new APK package the same class definitions and method bodies as the supplied ENB source?
6. Which behavior changes are deliberate features, and which are regressions?

## Investigation plan

### Phase A — establish comparable baselines
- Obtain/identify the complete old source tree and both old DEX files, not only old `classes2.dex`.
- Establish the exact new APK and extract all of its DEX files.
- Record SHA-256, sizes, DEX versions, class counts and ZIP/APK integrity independently.
- Confirm whether the supplied `ENB_new.zip` is a full code export, a partial source tree, or a selected subset.

### Phase B — build class and method inventories
- Parse all Smali class descriptors, superclass/interface declarations, fields, methods and invoke targets.
- Compare old and new class inventories using descriptor normalization to account for deobfuscation.
- Detect likely renamed classes through method/field signatures, call neighborhoods, inheritance and string/resource fingerprints.
- Separate removed, renamed, moved, merged and newly introduced code.

### Phase C — trace integration and behavioral changes
- Trace every new ENB hook to its target method and inspect the surrounding original control flow.
- Audit initialization order, save/load, new-game creation, location transitions, renderer lifecycle and update loops.
- Flag unresolved calls, stale signatures, changed return/argument contracts, and hooks whose target method no longer runs.
- Treat each finding as confirmed, probable or unresolved; do not infer a regression from a name/count mismatch alone.

### Phase D — developer information intake
The user expects to provide additional explanations from the developer during the investigation. Preserve each explanation with its date and the exact code area it clarifies. Re-test the relevant hypothesis instead of treating informal explanations as proof.

## Validation rules

- Use Python for Smali extraction, parsing, comparison, editing and static checks.
- No patch until the new source baseline and target signatures are established.
- Prefer helper classes and narrow hooks; keep original game edits minimal.
- For any later Smali patch, check register encoding (including the v0-v15 limit for 4-bit operands), invoke forms/range windows, locals/parameters, signatures, labels, branch targets, method boundaries and ZIP CRC.
- Keep patch archives limited to changed/new files plus a README.
- Static analysis, Smali assembly, APK build, installation and user runtime confirmation are separate evidence levels.
- Do not commit APKs, proprietary assets, saves, credentials or raw logs.

## Current conclusion

The new archive is structurally readable at the class-descriptor level, and its internal `net/` references resolve within the archive. This does **not** establish compatibility with the old game code, prove that all required classes are present in the new APK, or prove runtime correctness.

The next decisive evidence is a complete old-code baseline plus the exact new APK (all DEX files). Until then, findings about removed original game code remain open hypotheses.

---
