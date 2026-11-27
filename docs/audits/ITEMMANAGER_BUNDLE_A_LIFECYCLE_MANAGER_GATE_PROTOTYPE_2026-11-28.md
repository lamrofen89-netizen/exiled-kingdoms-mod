# ItemManager Bundle A — Lifecycle Diagnostic canonical gate prototype v4 (2026-11-28)

## Artifact
`ItemManager_BundleA_COMBINED_scratch_v4_20261128.zip`
- 12 changed-only Smali files.
- SHA-256: `e4c92f905364de3c36b7937c7972edb17bbb33bf867f31bafc598fbdb88ef1bc`
- Combines v3 Persistence Manager gate with LifecycleDiagnostic routing.

## Transformation
- Public `ItemManagerLifecycleDiagnostic.dump(String)` retained.
- Original live traversal moved to non-synchronized `dumpCore(String)`.
- Compatibility `dump()` delegates to Manager synchronized facade `dumpItemManagerLifecycle(String)`.
- All existing direct callsites are source-compatible and route through the facade.

## Why this interim step
All LifecycleDiagnostic callsites (GameLevelData, GameData, Serializer, Persistence restore paths) now acquire the canonical Manager gate before traversing Manager/Registry structures. In combined scratch, Registry mutations are also routed through M, and Manager mutation APIs already use M. This makes the current live traversal gate-coherent for canonical structures, subject to callsite/field-write audit.

## Still not detached
- Diagnostic traversal still reads physical Items and writes log output while M is held.
- Output is not yet a detached snapshot.
- Lock hold time remains long and may create contention.
- This is an interim coherence gate, not the planned snapshot optimization.

## Static checks
- Targeted checker: 0 errors; 1 expected missing target warning for patch-only archive.
- Broader combined baseline+overlay preflight: 177 changed-file methods; 0 structural errors.
- Internal invoke resolution: 0 warnings.
- ZIP CRC passed; 12 entries.
- No Apktool assembly/build/runtime testing.

## Status
Scratch v4 only. LifecycleDiagnostic is now routed through the canonical Manager gate; next: detached diagnostic DTO and split physical sampling/log output, followed by audit of OwnerMigrationDiagnostic.
