# ItemManager Java Migration — Source Audit and Phase Plan

Date: 2026-11-27
Branch: `forge-java-migration`
Status: Source architecture audit completed against the current user archive. No implementation changed.

## Verified source baseline

User archive: `EK ENB 3.0_src(1).zip`
- SHA-256: `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`
- Size: 5,707,203 bytes
- ZIP entries: 5,001
- Smali files: 4,778
- ZIP integrity: PASS

This is the source base for this audit. It is not a claim that the Java candidate has been DEX-packaged or APK-built.

## Architecture inventory

### ItemStatusManager — identity and per-instance status store
Current public API includes:
- Read identity/record: `getInstanceIdIfExists`, `getRecordIfExists`, `getRecordAtSlot`, `getInstanceId`
- Status operations: `setStatus`, `hasStatus`, `isStatusActive`, `getStatusValue`, `getStatusExpiry`, `removeStatus`
- Slot/owner operations: `clearSlot`, `clearOwner`, `swapSlots`, `moveSlot`, `swapSlotsAcrossOwners`, `swapSlotsAcrossOwnersValidated`, `transferSlot`, `transferSlotIfMatches`, `resetForNewGame`
- Item eligibility/rules helpers: `isStackableItem`, `isIdentityExcluded`, `isKnownItem`, `isEquipmentItem`, `shouldSkipInstanceId`

Verified data model:
- Weak owner-keyed map of slot → `ItemRecord`
- `ItemRecord`: immutable itemId + InstanceId + status map
- `ItemStatus`: value + expiresAt
- Monotonic `nextInstanceId`
- `getRecord(owner,slot,itemId,create)` resolves owner token, validates identity eligibility, returns existing matching record, replaces mismatched slot record only on create path, and creates a new InstanceId only when requested.
- Stackables and identity-excluded/non-equipment cases are guarded by the current rules helper; physical stackability must not be conflated with identity eligibility.

### ItemOwnerRegistry — stable logical owners and object binding
Verified APIs: `getOwner`, `bindItems`, `resolveOwner`, `findBoundObject`, `clearOwner`, `resetForNewGame`, `unbindItems`, `clearOwnerType`.
- Stable logical token is identified by ownerType + ownerId.
- Physical Items objects are weakly bound to owner tokens.
- Binding can trigger owner migration; unbind/clear paths can clear associated ItemStatusManager records.
- Owner registry and ItemStatusManager are mutually coupled. Their lifecycle and transaction boundaries must be migrated together or behind a deliberately thin compatibility facade.

### Persistence
`ItemManagerPersistence.capture/restore` stores a versioned snapshot:
- nextInstanceId
- owner type/id
- per-owner slot records
- itemId, InstanceId and status values/expiry
Restore rebuilds the in-memory owner/slot state and performs lifecycle diagnostics/container seed cleanup. `ItemManagerSaveBridge` coordinates Hero sync, Companion binding, Ground Loot binding and save/load hooks.

### Game-facing adapters and bridges
The current ItemManager is not a single isolated class. Verified current-source components include:
- `HeroItemManagerBridge` — Hero owner binding, physical slot mapping, sync and physical-object lookup.
- `CompanionOwnerBindingBridge` — companion binding (existing source; not included in the narrow method inventory above).
- `ItemManagerPhysicalResolver` — resolve physical itemId for a canonical owner/slot.
- `ItemManagerSaveBridge` — save/load orchestration.
- Transfer/identity bridges — Hero/Companion, Ground Loot, containers, TAKE ALL, equipment and inventory transactions.
- Diagnostics and audits — preserve targeted diagnostics during migration; do not port verbose logging as part of core state logic.

## Usage footprint

A Python source census against the current archive shows the public ItemStatusManager APIs are referenced across UI, gameplay, Forge, Hero/Companion inventory, Ground Loot and transfer bridges. Examples:
- `getInstanceId`: 19 Smali files
- `clearSlot`: 19 files
- `transferSlot`: 12 files
- `shouldSkipInstanceId`: 11 files
- `transferSlotIfMatches`: 9 files
- `getInstanceIdIfExists`: 8 files
- `isStackableItem`: 8 files

This makes an API-breaking rewrite inappropriate. Keep the public Smali-compatible façade and migrate behind it in small, verifiable steps.

## Migration order (recommended)

### Phase IM-J1 — Pure Java state/data core
Create a Java module that owns the ItemManager's deterministic state model and can be unit-tested without Android/libGDX/game classes. First define the exact adapter contract and DTO compatibility strategy for existing ItemRecord/ItemStatus and persistence types. Do not duplicate class names across Smali and DEX. Tests should cover:
- read-only lookup never creates identity
- create path only for eligible item + resolved owner
- itemId mismatch behavior
- InstanceId monotonicity and snapshot restore
- status CRUD and expiry semantics
- same-owner move/swap and cross-owner transfer
- validated transfer against physical owner/slot/itemId/InstanceId
- stackable/excluded identity guard
- reset/new-game lifecycle
- weak-owner behavior and persistence capture/restore

### Phase IM-J2 — Compatibility facade and adapter integration
Retain existing public Smali call signatures while routing only the migrated state operations through Java. The game/rules adapter remains responsible for exact Rules.Item eligibility, owner resolution, physical itemId checks and game-specific objects. Keep UI/presentation reads non-creating. No new identity creation from display paths.

### Phase IM-J3 — Persistence and lifecycle
Port snapshot DTO/capture/restore semantics only after J1/J2 are proven. Preserve version compatibility and save/load ordering: bind owners, sync physical inventories, capture/restore, then rebind Hero/Companion/Ground Loot as required by existing flow. Never use a migration as an opportunity for broad stale-record cleanup.

### Phase IM-J4 — Physical inventory/transfer adapters
Keep physical operations in thin Smali/game adapters. Java core should not directly mutate game Items/CharacterInventory or duplicate transfer logic. Migrate one bridge at a time only when API contracts and runtime tests are clear.

### Phase IM-J5 — Diagnostics reduction
Retain error/actionable diagnostics and opt-in deep scans. Do not carry verbose diagnostic instrumentation into the new core by default; preserve the ability to trace exact owner/slot/InstanceId boundaries during acceptance.

## Non-negotiable invariants

1. InstanceId remains per eligible physical item instance, not itemId.
2. Identity/status survives transfers, reorder, equipment changes and save/load.
3. Exact physical slot and owner validation precedes mutation.
4. Read-only APIs and UI paths do not create identity.
5. Stackability, non-stackability and InstanceId eligibility remain separate concepts.
6. No broad reset, owner cleanup or stale-record purge without a proven lifecycle contract.
7. Public Smali API compatibility is maintained until every consumer is migrated.
8. Java logic remains testable without game classes; game calls are adapters.
9. Existing accepted runtime behavior is not reopened absent regression.
10. DEX/APK/runtime statuses are tracked separately.

## Immediate next task

Start Phase IM-J1 by defining the Java state model and adapter contract, then create unit tests from the verified Smali semantics. Before replacing any Smali class or creating a delegate, inspect exact current consumers and all direct accesses to nested ItemRecord/ItemStatus fields. This audit does not authorize an implementation that changes public signatures or storage behavior.

## Test/build status

- Python archive integrity and source inspection: PASS.
- Public API/consumer census: performed.
- Java implementation: not started.
- Java unit tests: not run.
- D8/classes4.dex: not produced.
- Apktool/APK build: not performed.
- Installation/runtime: not performed.


## IM-J1 state-core prototype update — 2026-11-27

A first isolated Java prototype was created in `java-migration/src/net/fdgames/mod/itemmanager/ItemManagerStateCore.java` with smoke tests in the corresponding test folder. It models weak owner keys, explicit identity eligibility, read/create mismatch behavior, status CRUD/expiry, clear, move, swap, transfer and reset. The tests passed **30 checks** with `javac -source 8 -target 8`. This remains a prototype and is not connected to the production Smali ItemStatusManager. Persistence, owner resolution, physical validation, cross-owner validated transfer, complete snapshot compatibility and public facade integration are not implemented.

### Semantic correction and expanded test coverage

The first prototype review found a subtle current-source rule and corrected it before acceptance: non-positive itemId returns null without clearing an existing slot record; a positive but identity-ineligible item clears the slot record even on a read-only lookup. The test suite now passes **30 checks** and covers both branches. This is a test-driven prototype correction, not production integration.

### Transfer semantics test update

The J1 test now also verifies the current simple `transferSlot` behavior when the destination already contains a record: the caller is responsible for physical destination emptiness, and the state operation replaces/displaces the destination record while moving the source record unchanged. The test still passes 30 checks. Complex validated transfer remains excluded from the prototype.

## IM-J1 validated-transfer progress — 2026-11-27

The prototype now includes `transferSlotIfMatches`, modeled from the current Smali implementation. The adapter must pass stable/resolved owner tokens and the physical destination itemId. Verified behavior in tests:
- Reject null owner, missing source map/record, or source itemId mismatch.
- Reject a destination record whose itemId matches the expected transferred item (occupied).
- A destination record with a different itemId is treated as stale only when the adapter confirms the physical destination now contains the expected itemId; otherwise reject without mutation.
- On success, move the exact source record, preserving InstanceId and statuses; source is removed.

Local compilation: PASS. Smoke tests: **44 checks PASS**. This is still a prototype. Owner resolution and physical item lookup remain adapter responsibilities; validated cross-owner swap, persistence and production Smali façade are not yet implemented.

## IM-J1 validated swap progress — 2026-11-27

The Java prototype now also models `swapSlotsAcrossOwnersValidated` from current Smali:
- Resolve-owner work is deliberately outside the pure core; callers pass stable owner tokens.
- The physical itemIds observed after the game mutation determine whether each record is valid for the exchange.
- Both old slot records are removed first. Each matching record is moved independently; mismatched/stale records are cleared.
- Same-owner exchange is supported by the core map semantics.

Local compile: PASS. Smoke suite: **51 checks PASS**. Tests cover both-record exchange, one-sided match/stale clearing, and same-owner exchange. This remains isolated prototype code.

## IM-J1 → compatibility-boundary audit (current archive)

Python field-reference census against the verified archive:
- `ItemRecord.itemId`: 20 direct field references across 7 Smali files.
- `ItemRecord.instanceId`: 9 references across 7 files.
- `ItemRecord.statuses`: 11 references across 5 files.
- `ItemStatus.value`: 4 references across 4 files.
- `ItemStatus.expiresAt`: 5 references across 4 files.

Direct field consumers outside the state manager/DTOs include `ItemStatusDebugLog`, `ItemManagerPersistence`, `ItemManagerPhysicalAudit`, `LostInventoryIdentityBridge`, `ItemManagerTraceDiagnostic`, `ItemManagerLifecycleDiagnostic`, and `ContainerWindowDebugLog`. These are not all gameplay consumers; several are diagnostics, but their descriptors/field names still form a compatibility surface.

### Exact persistence contract from current Smali

- Snapshot `Data.version=1`; `nextInstanceId`; list of owners.
- Owner rows persist `ownerType` + `ownerId` only for `OwnerToken` keys.
- Record rows persist slot, itemId, InstanceId and statuses.
- Capture skips items for which `shouldSkipInstanceId` is true; outside an active trace operation it verifies physical slot/itemId. Physical `-1` (unbound/unverified) is included; physical `<=0` is skipped; mismatched positive physical itemId is skipped. During active trace mutation, physical filtering is bypassed.
- Capture is read-only and stores the statuses map reference in RecordData (not a defensive copy in this source).
- Restore accepts only version 1; clears current owner state; clears container identity seed state; resolves stable owner tokens by ownerType/ownerId; skips unknown owner resolution, stackable/excluded item, nonpositive itemId and nonpositive InstanceId; reconstructs records and copies statuses via putAll; recomputes nextInstanceId as max(valid restored ID+1, saved counter, 1).
- Null snapshot is a no-op on owner state except ContainerIdentitySeed.clearSeeded(); unknown version is also not imported.

### Compatibility recommendation (not yet implementation)

Do not replace the public Smali API in the first integration. Keep `ItemStatusManager` as a compatibility facade and retain exact external descriptors for `ItemRecord` and `ItemStatus` DTOs. The Java core should operate on compatible DTOs or an adapter that returns the exact DTO references; avoid duplicating state in two maps. Before removing the Smali DTO classes, verify the Java output creates exact class descriptors and field modifiers/types. Migration of capture/restore must preserve version-1 behavior and physical validation through an adapter; it must not silently turn capture into a cleanup operation or copy statuses in a different lifecycle point.

The Java prototype remains a state-operation proof only. Persistence implementation and production DTO/facade integration are still pending.