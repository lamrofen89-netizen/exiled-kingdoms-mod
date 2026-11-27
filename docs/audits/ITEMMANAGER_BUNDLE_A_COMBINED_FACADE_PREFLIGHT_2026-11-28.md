# ItemManager Bundle A — Combined facade integration preflight (2026-11-28)

## Exact baseline
- `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Combined scratch artifact
`ItemManager_BundleA_COMBINED_scratch_v2_20261128.zip`
- Changed-only archive, 11 Smali files.
- Combines Registry, Seed, Trace, Forge diagnostic facade prototypes.
- Adds Migration Manager route.
- Combines Persistence detached-copy correction with Seed facade call.
- Not installable/release patch.

## Combined changes
1. Registry: public compatibility methods route to Manager synchronized facades; Registry implementations moved to Core methods without Registry monitor.
2. Seed: public compatibility methods route to Manager synchronized facades; Seed implementations moved to Core methods.
3. Trace: `logSlot` routes through Manager facade; Trace core retains its internal Trace synchronization.
4. Forge: `logSelection` routes through Manager facade; separate Forge monitor removed.
5. Migration: public `migrate` routes through Manager synchronized facade; merge algorithm retained in non-synchronized `migrateCore`.
6. Persistence: deep detached copy of status map and mutable status objects in capture/restore; restore's seeded-cache clear routes through Manager facade.

## Static checks
- ZIP CRC: PASS.
- Changed-only entries: 11.
- Targeted Smali preflight: 82 methods, 0 checker errors. Two target files are absent from this changed-only patch, expected for patch-only archive.
- Broader static validation against baseline+overlay: 169 changed-file methods checked; 0 duplicate method headers, 0 duplicate labels, 0 missing branch labels, 0 explicit register-range errors.
- Internal invoke resolution: 0 warnings for internal classes in the overlay.
- Artifact SHA-256: `b0f41b2994a1d4fd15a562c5549287f0fefab10c1d87a2f255b7ed324fa4f8a7`.

## Important unresolved areas
- Persistence.capture/restore still retain their Persistence synchronized monitor (P). This prototype does not yet implement canonical Manager snapshot capture or the physical-validation split.
- LifecycleDiagnostic and ItemOwnerMigrationDiagnostic remain unsynchronized live traversals.
- Diagnostic file output and physical sampling still occur in several critical sections.
- Registry, Seed, Trace, Forge, Migration, Persistence prototypes have only been combined structurally; no Apktool assembly or runtime test.
- Static checks do not prove Smali verifier acceptance, thread safety, behavior, or compatibility.

## Conclusion
The separate facade prototypes can be merged without structural conflicts at the checked level. This is a first combined scratch integration checkpoint, not proof that the lock architecture is complete.
