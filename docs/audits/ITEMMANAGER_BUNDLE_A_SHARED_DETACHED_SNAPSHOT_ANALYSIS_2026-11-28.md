# ItemManager Bundle A — Shared detached snapshot DTO analysis (2026-11-28)

## Source inventory verified
Exact baseline: `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

Existing detached DTO family:
- `ItemManagerPersistence$Data`: version, nextInstanceId, owners ArrayList
- `OwnerData`: ownerType, ownerId, records ArrayList
- `RecordData`: slot, itemId, instanceId, statuses HashMap
- `ItemStatusManager$ItemStatus`: mutable value and expiresAt fields

These DTOs contain scalar identity plus collection containers. After the deepcopy correction, RecordData.statuses can be detached at both map and ItemStatus-object level.

## Decision: reuse persistence DTO as canonical owner/record/status snapshot
Avoid a second Owner/Record/Status snapshot class family. The existing Data/OwnerData/RecordData hierarchy already represents the canonical state needed by both persistence and most lifecycle diagnostics.

Proposed shared capture API:
- Canonical capture runs under the sole Manager monitor.
- Capture returns detached Data DTO.
- No physical Items sampling, diagnostic file writes, or external callbacks inside capture.
- Persistence consumes Data directly.
- LifecycleDiagnostic consumes Data for Manager owner/record/status sections.

## Lifecycle-specific Registry snapshot
Persistence DTO does not contain Registry owners/bindings. Do not force those into persistence schema.

Instead, LifecycleDiagnostic should obtain Registry-only diagnostic lines/scalars in the same Manager-gated snapshot phase, or a small separate immutable diagnostic DTO only if a line/scalar array cannot be represented safely without it. Registry owner/binding snapshots must contain strings and identity hashes only, not live OwnerToken or Items references.

## Physical sampling
Physical Items slots are outside canonical data and should be sampled after releasing Manager monitor. Snapshot can capture scalar sampling descriptors (owner type/id, record slot/itemId/instanceId) but should not retain live Items objects. If sampling requires Items references, use a transient request list that exists only across the sampling phase and is not persisted or exposed as DTO state.

## Lock integration
The canonical capture API must be invoked through a Manager synchronized facade. Do not retain Persistence monitor P or Lifecycle/Trace diagnostic monitors around capture. This avoids P->M and diagnostic->M reverse edges.

## Sequence
1. Manager facade acquires M.
2. Capture detached Data owner/record/status structure.
3. Capture Registry diagnostic scalars/strings while the same canonical gate protects all integrated Registry mutation.
4. Release M.
5. Physical sampling (best effort; separately labelled time/phase).
6. Build output and write logs.
7. Persistence serialization/save path uses detached Data without a second canonical lock.

## Limitations / integration gate
This plan assumes Registry and all canonical Manager mutations have been integrated under M. Existing scratch Registry, Seed, Trace, Forge, and Persistence prototypes are separate and are not a unified patch. Snapshot coherence cannot be claimed until integration and callsite/lock audits pass.

## Status
Source inventory and reuse decision documented. No new Smali implementation or build claim.
