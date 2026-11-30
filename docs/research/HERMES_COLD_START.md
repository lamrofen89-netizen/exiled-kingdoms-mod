# Hermes research cold start

Last updated: 2026-11-30 (continued audit).
Status: reconstructed source/test audit continues; implementation and active-mod integration have NOT started.

## Start here

1. Read [Reconstructed Audit](HERMES_RECONSTRUCTED_AUDIT_2026-11-29.md) for source archive, tests and limitations.
2. The long cold-start/audit notes are split into four files:
   - [Part 1: Foundation and active Smali seams, passes 1–32](HERMES_COLD_START_PART_1.md)
   - [Part 2: Lifecycle, identity and persistence, passes 33–66](HERMES_COLD_START_PART_2.md)
   - [Part 3: Production wiring, memory and evolution, passes 67–95](HERMES_COLD_START_PART_3.md)
   - [Part 4: Area/session lifecycle risks and corrections, passes 96–126](HERMES_COLD_START_PART_4.md)
3. Existing Hermes patch/results bundle is still missing from this session. Recover/re-upload it before declaring reconstructed audit complete.
4. Verified headless arena: 40 scenarios × 25 seeds = 1,000 battles, 924 wins (92.4%), 0 timeouts, 39/39 families; 777 invariants passed. Not APK/game testing.
5. Candidate build is not self-contained; no APK build or Hermes implementation has been performed.

## Project constraints

- Java implementation target directly in smali_classes2 / classes2.dex; Smali hooks remain narrow.
- D8 migration abandoned.
- Use Python for Smali/archive auditing.
- Verify signatures and current active Smali; do not invent descriptors or hooks.
- Preserve vanilla logic; patch archives include only changed/new files.
- Mark findings confirmed / interpretation / unresolved.

## Current continuation point

Part 4 now includes passes 113–123: active Framework fault-test registration, corrected post-restore lifecycle timing, verified hook contracts, first-tranche event contracts, acceptance gates, and a standalone observation-core candidate with passing Java tests. Next: review actor-origin evidence and exact spawn/damage/death adapter payloads, then review the DEX2 integration pipeline and narrow Smali call sites. Passes 124–126 clarify successful-hit source/target semantics, conservative primary-marker spawn classification, and DEAD-state dedup requirements. The core candidate is not yet integrated. Existing Hermes patch/results bundle remains missing and must be recovered before claiming audit reconstruction complete.