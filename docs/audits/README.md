# Audit index

Current audits and historical records for the Exiled Kingdoms Android/Smali project.

## Forge roadmap

- [Forge expansion roadmap — 2026-11-26](FORGE_ROADMAP_2026-11-26.md) — planned expansion sequence; elemental damage/resistance integration is next, with the remaining features explicitly not yet specified.

## Current

- [Solliga Dynamic Bounty Candidate Audit — 2026-11-30](SOLLIGA_BOUNTY_AUDIT_2026-11-30.md) — native bounty `#LOCATION#` mechanism confirmed; v1.3 balances all seven locations at 14.3% each after uniform-selection audit; static data/TMX/Smali checks PASS. No assembly/build/runtime test.

- [Forge Upgrade UI Display Audit — 2026-11-25](FORGE_UPGRADE_UI_DISPLAY_2026-11-25.md) — Forge UI audit; runtime TEST 01 Hero card PASS, TEST 02 Companion card PASS, TEST 03 transfer preservation PASS/CLOSED, TEST 04 Shop Sale grouping + selected quantity PASS/CLOSED, TEST 05 containers/ground items PASS/CLOSED, TEST 06 Hero equipped tooltip + elemental icons PASS/CLOSED. Remaining runtime checklist: Hero/Companion badges, Quickbar, CharacterWindow tooltip contexts, ForgeWindow, custom Exchange display.

- [ItemManager physical consistency and HeroEquipmentItemBridge VerifyError — 2026-11-21](ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md) — one-file correction integrated byte-for-byte in current source; cumulative ItemManager patch changes owner-confirmed as previously tested.
- [Independent ItemManager restart validation, logs 16/17 — 2026-11-21](ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md) — save/full-stop/fresh-load succeeds; stale ItemRecords in physically empty Companion bag slots remain an open reconciliation issue.
- [Deepfrost Cognac Ground Loot / InstanceId eligibility — 2026-11-17](ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md) — resolved and runtime-confirmed by the project owner.

## Historical

- [ItemManager Logs 67, 69 and 73 — 2026-11-13](ITEMMANAGER_LOG67_69_73_2026-11-13.md) — tied to the 2026-11-13 Smali baseline; retain as evidence history, not current source truth.
- [Stackable InstanceId guard v1](ITEMMANAGER_NO_STACKABLE_INSTANCEID_GUARD_v1.md) — historical patch audit; consult current source before reusing implementation details.

Historical audits must not be silently rewritten. When new evidence supersedes an old conclusion, update the current status documents and add a new dated audit.

Current-source note (2026-11-21): the project owner confirms that the ItemManager changes represented in the latest `smali.zip` were already validated in the preceding project conversations. See [source baseline matrix](../SOURCE_BASELINE_MATRIX.md) and [patch change ledger](../itemmanager-audit/PATCH_CHANGE_LEDGER.md). Do not reopen completed patch tests without new evidence.

Current-source note (2026-11-21): the project owner confirms that the ItemManager changes represented in the latest `smali.zip` were already validated in the preceding project conversations. See [source baseline matrix](../SOURCE_BASELINE_MATRIX.md) and [patch change ledger](../itemmanager-audit/PATCH_CHANGE_LEDGER.md). Do not reopen completed patch tests without new evidence.

- [F-005 RestoreNull / Unknown-Version audit](ITEMMANAGER_RESTORE_NULL_UNKNOWN_2026-11-21.md): prior multi-save legacy-load test recovered and reconciled; one-file cleanup candidate prepared, pending user build/runtime acceptance.

- [ItemManager Log 21 final physical consistency — 2026-11-22](ITEMMANAGER_LOG21_FINAL_PHYSICAL_CONSISTENCY_2026-11-22.md): compact closure record for F-016 after save/restore and all-owner physical inventory checks.

- [Forge Badge System v1.2 — 2026-11-26](FORGE_BADGE_AUDIT_2026-11-26.md) — all badge contexts user-confirmed working; central equipment literal correction and red badge standard verified in-game; test stage closed.

- [ItemManager transaction audit / Java migration preparation — 2026-11-27](ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md): transaction matrix, bridge lifecycle risks, exact-slot capture concerns and Java migration boundary.

- [ItemManager Transfer Primitive and Caller Contract Audit — 2026-11-27](ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md) — source policy matrix for strict/legacy transfer, move/swap primitives, caller contracts and migration risks; 12 Python model tests PASS, no production changes.

- [ItemManager Transfer Primitive and Caller Contract Audit — 2026-11-27](ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md) — updated with strict bridge failure matrix, Companion swap validation and ClearSlot caller audit.

- [ItemManager Owner Binding and Rebind Audit — 2026-11-27](ITEMMANAGER_OWNER_BINDING_REBIND_2026-11-27.md) — caller identity schemes, Registry rebind hazard and lifecycle cleanup; 12 Python model tests PASS, no production changes.

- [ItemManager Legacy Save Load — Stale Static State Audit — 2026-11-27](ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md) — exact Serializer/restore lifecycle and Main Menu same-process reachability; current null/unknown contamination plus candidate clean-load reset model (10 + 17 checks PASS separately), no production changes.

- [ItemManager Lifecycle State Matrix — 2026-11-27](ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md) — Save/Load/New Game/Main Menu, Ground Loot and level reset domains, Companion object/bag lifecycle, legacy/unknown restore, owner-specific stale-object binding guard coverage and validator API availability; 12 + 13 + 17 + 8 + 24 model checks PASS in separate models, no production changes.

- [ItemManager exact Smali lock/API audit — 2026-11-27](ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md) — confirmed M/R and M/T/R cycles, shared-state synchronization violations, two-phase cleanup candidate; refined lifecycle contract to M-first with seed S subordinate; graph model 12 PASS, no production changes.

- [ItemManager Java-to-DEX integration readiness — 2026-11-27](ITEMMANAGER_JAVA_TO_DEX_READINESS_2026-11-27.md) — classes2 cross-dex precedent, verified IMJ8 v2 307 tests, toolchain unavailable here; production integration deferred.

- [ItemManager Lifecycle Lock Contract — 2026-11-27](ITEMMANAGER_LIFECYCLE_LOCK_CONTRACT_2026-11-27.md) — exact-source M/R/T/Mi/P/S lock mapping and M-first candidate contract; new Java concurrency model 28 deterministic assertions + 3,000 stress operations, repeated runs PASS.

- [ItemManager Owner Membership Caller Matrix — 2026-11-27](ITEMMANAGER_OWNER_MEMBERSHIP_CALLER_MATRIX_2026-11-27.md) — exact binding caller matrix for Hero/Companion/containers/GroundLoot/Lost Inventory; Ground Loot constructor merge exception; 32 membership-guard model checks PASS.

- [ItemManager Lifecycle Bridge Implementation Plan — 2026-11-27](ITEMMANAGER_LIFECYCLE_BRIDGE_IMPLEMENTATION_PLAN_2026-11-27.md) — staged implementation plan; production changes deferred pending hook checklist and read-only current-object helper APIs.

- [ItemManager Lifecycle Patch Hook Checklist — 2026-11-27](ITEMMANAGER_LIFECYCLE_PATCH_HOOK_CHECKLIST_2026-11-27.md) — exact source methods and phased hooks for reset/load/save, Registry, migration, seed, diagnostics and owner validation; implementation deferred.

- [ItemManager Implementation Bundle Sequence — 2026-11-27](ITEMMANAGER_IMPLEMENTATION_BUNDLE_SEQUENCE_2026-11-27.md) — atomic Bundle A lock foundation, B lifecycle reset, C membership guards, D transaction Core; partial A is not deployable.

- [ItemManager Canonical Diagnostic Reader Audit — 2026-11-27](ITEMMANAGER_CANONICAL_DIAGNOSTIC_READERS_2026-11-27.md) — direct unsynchronized LifecycleDiagnostic/MigrationDiagnostic readers and Trace T→R issue; candidate detached snapshots/logging outside canonical locks.

- [ItemManager Bundle A Exact Lock Patch Design — 2026-11-27](ITEMMANAGER_BUNDLE_A_EXACT_LOCK_PATCH_DESIGN_2026-11-27.md) — file-by-file design for M→R, two-phase Registry cleanup, Migration/Seed/Persistence/Trace/diagnostic changes and Bundle A acceptance gates; design-only, no production edits.

- [ItemManager Bundle A Facade/Monitor Mechanics — 2026-11-27](ITEMMANAGER_BUNDLE_A_FACADE_MONITOR_MECHANICS_2026-11-27.md) — exact source-derived method descriptors/caller counts and Manager facade design to avoid manual monitor-enter/exit; bind, cleanup, migration, seed, persistence, trace and diagnostic routing; design-only.

- [ItemManager Cleanup Source Semantics Correction — 2026-11-27](ITEMMANAGER_CLEANUP_SOURCE_SEMANTICS_CORRECTION_2026-11-27.md) — source re-read corrects generic cleanup plan: clearOwner preserves Items bindings; unbindItems and clearOwnerType have distinct binding semantics.

- [ItemManager TraceDiagnostic Concurrency Audit — 2026-11-27](ITEMMANAGER_TRACE_DIAGNOSTIC_CONCURRENCY_2026-11-27.md) — global operation nesting, T→R, canonical reads/file I/O under T, unsynchronized writer; candidate snapshot/state-only monitor design.

- [ItemManager Bundle A Facade API Map — 2026-11-27](ITEMMANAGER_BUNDLE_A_FACADE_API_MAP_2026-11-27.md) — proposed Manager synchronized facade methods, preserved external descriptors, Registry internal locked APIs and reset scope.

- [ItemManager Bundle A Facade Caller Review — 2026-11-27](ITEMMANAGER_BUNDLE_A_FACADE_CALLER_REVIEW_V2_2026-11-27.md) — exact caller monitor scan; public bind/cleanup callers have no explicit synchronized/monitor-enter, reentrant paths and exception unwind reviewed; facade model 21 checks PASS (model-only).

- [ItemManager Bundle A Register Budget Review — 2026-11-27](ITEMMANAGER_BUNDLE_A_REGISTER_BUDGET_REVIEW_2026-11-27.md) — source-derived existing register counts, proposed small Manager facade budgets, invoke/register acceptance rules, and diagnostic work moved outside locks; design-only.

- [ItemManager Bundle A Exception Semantics Review — 2026-11-27](ITEMMANAGER_BUNDLE_A_EXCEPTION_SEMANTICS_REVIEW_2026-11-27.md) — source-order/failure-state review for bindItems, clearOwner, unbindItems, clearOwnerType and reset; injected-failure model 9 checks PASS (model-only).

- [ItemManager Bundle A Facade Implementation Blueprint #1 — 2026-11-27](ITEMMANAGER_BUNDLE_A_FACADE_IMPLEMENTATION_BLUEPRINT_1_2026-11-27.md) — exact M-first facade sequences, Registry R-only internals, Migration/Seed/Persistence/Trace splits, diagnostics relocation and acceptance gates; design-only.

- [ItemManager Bundle A Public Read Facade Audit — 2026-11-27](ITEMMANAGER_BUNDLE_A_PUBLIC_READ_FACADE_AUDIT_2026-11-27.md) — exact getOwner/resolveOwner/findBoundObject caller counts and why all public reads must be M-first to hide two-phase cleanup intermediate states; 14 model checks PASS; direct caller monitor scan: 12 synchronized M callers, 14 unmonitored resolveOwner callers, no monitor-enter.

- [ItemManager Bundle A Trace Snapshot API — 2026-11-27](ITEMMANAGER_BUNDLE_A_TRACE_SNAPSHOT_API_2026-11-27.md) — exact logSlot field schema and detached M→R snapshot, short T state read, physical sample and output outside locks; diagnostic-only, no production changes.

- [ItemManager Bundle A Registry Public/Internal API Split v2 — 2026-11-27](ITEMMANAGER_BUNDLE_A_REGISTRY_API_SPLIT_V2_2026-11-27.md) — exact public descriptors retained, M-first wrapper mapping, R-only internal descriptors, lookup-vs-create semantics, caller counts and lock ordering.

- [ItemManager Bundle A Lifecycle Diagnostic Detached Snapshot Audit — 2026-11-27](ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_SNAPSHOT_2026-11-27.md) — exact direct Registry field access scan, LifecycleDiagnostic output schema, M→R detached snapshot and temporary physical worklist; 12 model checks PASS.

- [ItemManager Bundle A Canonical/Registry Lock Coverage Matrix — 2026-11-27](ITEMMANAGER_BUNDLE_A_LOCK_COVERAGE_MATRIX_2026-11-27.md) — exact 19 owners/6 counter method scans, external canonical/Registry readers, proposed lock domains and acceptance scan.
