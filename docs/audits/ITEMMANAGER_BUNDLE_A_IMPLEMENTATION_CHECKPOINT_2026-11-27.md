# ItemManager Bundle A candidate patch — 2026-11-27

## Source baseline
- `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`

## Candidate patch
Nine changed Smali files, only replacement files in the ZIP:
- ItemStatusManager
- ItemOwnerRegistry
- ItemOwnerMigration
- ContainerIdentitySeed
- ItemManagerPersistence
- ItemManagerLifecycleDiagnostic
- ItemManagerTraceDiagnostic
- ForgeTooltipDiagnostic
- ItemOwnerMigrationDiagnostic

ZIP SHA-256: `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c`.

## Implementation
- Public Registry APIs retain descriptors and forward through M-first synchronized ItemStatusManager facades.
- Registry internal synchronized methods are R-only and only called from M-first paths.
- Bind migration runs under M without Mi, and binding is installed only after migration.
- clearOwner uses lookup-only helper and does not create tokens for missing owners.
- Cleanup preserves clearOwner binding retention, shared-token unbind, exact-token cleanup, clearOwnerType partial progress and orphan binding cleanup.
- Seed and Persistence public APIs are M-first. Capture status maps are detached copies.
- LifecycleDiagnostic, Trace logSlot, and OwnerMigrationDiagnostic public entry points are M-first.
- Dormant ForgeTooltipDiagnostic has zero baseline callsites; synchronized modifier removed.

## Validation
- Static checker v3: 92 targeted methods, 0 errors for registers/p-registers, literal ranges, wide pairs, invoke word counts, labels/branches and duplicate methods. This is not a Smali assembler.
- Final candidate acceptance: 31 checks PASS.
- Cleanup model: 13 checks PASS.
- Migration/persistence interleaving model: 24 tests PASS.
- Internal helper caller matrix: 18 entries, 0 mismatches.
- Diagnostic public-call scan: LifecycleDiagnostic 8 occurrences; Trace logSlot 86 occurrences; OwnerMigrationDiagnostic 4 occurrences, all M-first.
- ZIP integrity PASS.

## Known limitation / accepted for candidate
Diagnostic formatting, file I/O, and physical sampling still happen under M/T in some paths. This is a latency risk, not a reverse lock edge in the audited source call graph. Further detached-snapshot refactoring is deferred rather than extending the audit cycle.

## Validation boundary
No Smali assembly, DEX/APK build, installation, or runtime tests. Candidate is ready for the user's Apktool build and should not be considered game-tested. If the build fails, address the concrete assembler error; if build succeeds, run the focused runtime smoke tests.
