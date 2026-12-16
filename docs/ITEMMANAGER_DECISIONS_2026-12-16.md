# ItemManager: consolidated architecture decisions and handoff

**Consolidated:** 2026-12-16  
**Scope:** identity, ownership, transactions, persistence, lifecycle and the Forge integration contract.

## 1. Purpose

ItemManager is the universal identity/ownership foundation for eligible individual equipment. It tracks an `ItemRecord` / `InstanceId` for a physical item as it moves between supported owners and slots. Forge upgrade state is one consumer of this identity foundation, not a reason to fork or replace it.

## 2. Core invariants

- Physical stackability and InstanceId eligibility are independent.
- Not every physically non-stackable item is eligible for an equipment InstanceId. Deepfrost Cognac (itemId 5037) is the confirmed example.
- Use `ItemStatusManager.shouldSkipInstanceId(I)Z` when deciding identity eligibility. Do not use it as a substitute for physical merge/stackability checks.
- One eligible physical equipment item has one InstanceId. Preserve it through owner/slot transfer, reorder, save/load and owner rebind.
- Never regenerate a valid InstanceId during binding, migration, restore or transfer.
- Capture source record before physical mutation; verify the exact destination slot and itemId after mutation; transfer the existing record.
- Do not infer destination slot from an add method's boolean return value.
- Use exact-slot removal when identity depends on slot. Item-ID-only removal can remove the wrong matching copy.
- Physical stack merge must retain vanilla behavior and preserve the pre-existing destination stack.
- Companion ownership is distinct from `HERO:PLAYER`.

## 3. Owner model

Observed owner token families:
- `HERO:PLAYER`
- `COMPANION:<npc>` (exact owner ID format must be verified against current Smali)
- `GROUND_LOOT:<level>:<loot-id>`
- `MAP_CONTAINER:<level>:<x>:<y>`
- `WORLD_CONTAINER:<id>`

Ground Loot details:
- `GroundLootBridge.bindLevel()` registers loaded Loot owners.
- `GroundLootPickupBridge` transfers ItemRecord to the exact Hero backpack slot.
- Read a ground item through its bound `Items` object (`Loot.h()`), physical slot and verified itemId. Do not pass the `Lootable` UI object to ItemManager and do not create InstanceId from UI.
- `Loot.h()` alone does not perform binding. Freshly created Loot requires an explicit lifecycle bind.

## 4. Forge integration contract

- Forge level is per physical item and keyed by InstanceId via ItemManager/ForgeUpgradeData.
- Never key current Forge state only by itemId; copies of the same definition must have independent upgrade levels.
- UI reads are read-only: resolve owner + physical slot, verify itemId, then read Forge level.
- Rendering, diagnostics and tooltips must never create InstanceId.
- Forge presentation must not mutate `Rules.Item` or `WeaponStats`.
- Forge's currently accepted stat scope is Armor and Damage; HP/Mana/Resistance/Traits require separate explicit approval.
- ForgeUpgradeData Java Port v3 Production Clean is user-runtime-confirmed stable; per-instance read/write and level cap 6 were confirmed. Do not reopen without regression.

## 5. Transactions and lifecycle

- Centralize record mutations through ItemStatusManager transaction APIs; preserve existing Move/Swap semantics.
- Do not add blanket `clearSlot` to generic physical mutation methods: transfer callers may move the record with `swapSlots()`.
- `clearOwner` removes owner keys/canonical records but preserves Items bindings.
- `unbindItems` removes one exact binding and clears only when the last binding for that exact token is gone.
- `clearOwnerType` clears owner-map tokens and removes all matching-type bindings, including unmatched binding tokens. Preserve its partial-progress/source exception semantics.
- Public Registry reads and writes must respect the canonical monitor/facade design documented by Bundle A audits. Do not introduce reverse lock order or expose two-phase cleanup intermediate states.
- Persistence capture should use detached record/status data rather than leaking live mutable HashMaps across the save boundary.
- Restore/New Game cleanup must preserve the documented lifecycle order and API-specific cleanup semantics. Do not replace these with one generic detach routine.

## 6. Accepted test evidence and do-not-repeat policy

Previously accepted ItemManager checks include:
- MoveSlot
- SwapSlot Type B
- Hero Equip
- Transfer Core
- ClearSlot
- Lifecycle save/load
- Forge status read/write

Earlier independent evidence:
- Companion ↔ Ground Loot ↔ Hero roundtrip preserved itemId 206 / InstanceId 22 through Companion equipment, Companion backpack, Ground Loot, save/load, Hero backpack and Hero equipment.
- Log 21: 60 ItemRecords matched save capture and restore; all 60 restored InstanceIds were positive and unique; Hero and four companions were checked; no invalid IDs, empty-slot orphan records, itemId mismatch or missing eligible records were reported.
- Physical Consistency VerifyError correction was user-confirmed built/installed/scenario-tested and later integrated byte-for-byte in the source archive.
- F-016 was closed for the accepted state. Do not re-enable its diagnostic overlay as a permanent feature.
- The cooldown model is accepted and must not be changed absent regression: shared cooldown across all consumable-use items per character; Hero and Companion have separate timers; WAND is weapon/equip-only, SCROLL is consumable. User confirmed cooldowns work correctly.

Do not repeat accepted scenarios without new evidence, changed source or a concrete regression. The user performs device/game checks; automate technical routine and prepare focused test instructions.

## 7. Known open work and candidate-only work

- Owner Migration diagnostics: existing evidence from `OwnerMigration_log_3` showed 78 balanced BEGIN/END cycles, 78 legacy snapshots and 78 canonical snapshots, across 12 identity pairs. This proves diagnostic hook execution, not migration outcomes.
- The current migration diagnostics need outcome fields: no legacy map, map move/merge mode, initial sizes, moved records, conflicts (canonical wins), legacy removal confirmation and final canonical size.
- `OwnerMigration_OutcomeDiagnostics_v1.zip` was prepared as a source candidate. It has not been assembled, built into an APK or runtime-tested. Do not confuse this with an installed/accepted production patch.
- Java-Core migration ZIPs are candidate artifacts only; they are not proven installed. The current tested path is the direct-Smali migration implementation unless a newer user-supplied archive proves otherwise.
- Do not touch the accepted cooldown implementation absent regression.
- Any open historical finding must be checked against the exact current Smali baseline before being treated as an active defect. Do not revive blanket cleanup based on stale audit snapshots.

## 8. Workflow rules

- Inspect the exact current user-supplied archive before every Smali change and record SHA-256.
- Smali is authoritative for signatures and behavior; decompiled repositories are reference only.
- Use Python for Smali inspection, modification, ZIP creation and static validation.
- Prefer helper classes and narrow hooks; keep original game logic intact.
- Check register bounds, literal ranges, labels, method structure, invoke word counts, wide pairs and ZIP CRC.
- Do not use D8. Do not claim Smali assembly, APK build, install or runtime tests unless actually performed.
- Patch ZIPs contain only changed/new files plus README.
- Keep raw logs out of GitHub; commit summarized findings and hashes.
- After every meaningful patch/audit/test/decision, update the cold-start and relevant subsystem README.

## 9. Primary references

- [ItemManager architecture and audit status](ITEM_MANAGER.md)
- [ItemManager audit archive](itemmanager-audit/README.md)
- [Patch change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md)
- [Owner Migration diagnostics candidate](../patches/OwnerMigration_OutcomeDiagnostics_v1.md)
- [Forge decisions](../Кузница/README_DECISIONS_2026-12-16.md)
- [Combined Forge + ItemManager cold start](COLD_START_FORGE_ITEMMANAGER_2026-12-16.md)
