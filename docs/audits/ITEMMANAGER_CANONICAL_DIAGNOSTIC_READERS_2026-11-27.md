# ItemManager canonical diagnostic reader audit — 2026-11-27

## Source baseline
`EK ENB 3.0_src(5).zip`, SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`. Static review; no production edits/runtime tests.

## Direct canonical state readers

| Reader | Direct fields | Current synchronization | Assessment |
|---|---|---|---|
| ItemStatusManager | owners, nextInstanceId | static synchronized Manager methods, except class init/private helper inside synchronized callers | Canonical gate M. |
| ItemManagerPersistence.capture/restore | owners, nextInstanceId, record/status maps | independent P monitor | Direct canonical state without M; race/interleaving already modeled. |
| ItemOwnerMigration.migrate | owners | independent Mi monitor | Direct canonical map mutation without M; bind caller also holds Registry R. |
| ItemManagerLifecycleDiagnostic.dump | nextInstanceId, Registry owners/bindings, Manager owners/records/statuses | no monitor | Direct unsynchronized multi-map diagnostic read; can observe mixed state or race iteration. Called from MainMenu GameData/Level clear, Serializer Load, Persistence restore. |
| ItemOwnerMigrationDiagnostic.dump | owners and ItemRecord refs/status | no M; called while Mi held | Diagnostic read races canonical transaction/migration; Mi does not protect Manager writers. |
| ItemManagerTraceDiagnostic.logSlot | Registry resolveOwner | synchronized T | T→R; transaction callers can hold M then enter T, forming M→T→R→M with Registry cleanup. |
| ItemManagerMoveSlotAdapter | owners | called by synchronized ItemStatusManager.moveSlot | M is held; safe under current caller contract. |
| ItemManagerSwapSlotAdapter | owners | called by synchronized ItemStatusManager.swapSlots | M is held; safe under current caller contract. |
| ForgeTooltipDiagnostic | resolves Registry + queries Manager | synchronized F | No reverse F edge found in current source graph; still diagnostic should snapshot state and release locks before file I/O. |

## LifecycleDiagnostic exact callsites
- `GameLevelData.E()` Main Menu level reference clear.
- `GameData.N()` Main Menu data reference clear.
- `Serializer.a(int,int)` LoadGame flow.
- `ItemManagerPersistence.restore(Data)` restore.
It is not synchronized. Its dump traverses owner token map, WeakHashMap bindings, canonical records and status maps while also resolving physical Items. The logger is diagnostic-only and must not run concurrently with canonical mutations without a detached snapshot.

## MigrationDiagnostic exact callsite
- `ItemOwnerMigration.migrate(Object,Object)` emits legacy/canonical before/after dumps.
The migration method is synchronized on Mi, but canonical map mutations are performed by M methods and Persistence under other monitors. Mi therefore does not establish canonical-state consistency.

## TraceDiagnostic
`logSlot` is synchronized on T and resolves owner via Registry R while T is held. It is called from both synchronized Manager transaction methods and non-synchronized transfer/equipment/drop/pickup/diagnostic bridges. Removing only the M→T caller edge is insufficient; T→R must be removed. Preferred:
1. obtain immutable owner/slot/item/record snapshot under M→R;
2. release M/R;
3. append/log under T or file logger;
4. no diagnostic monitor can call canonical methods.

## Candidate diagnostic snapshot API
New helper/API design, not existing signature:
- canonical snapshot: under M copy owner-token metadata, owner slots, ItemRecord InstanceId/status maps, counter;
- Registry snapshot: under M→R copy tokens and object-binding identities/metadata;
- physical snapshot: after canonical locks release, resolve current physical item evidence through validated owner bridge;
- logging: after all state locks release.

The snapshot must deep-copy status map values; copying only ItemRecord references would not detach from concurrent status mutation.

## Acceptance
- Search after patch: direct canonical map access outside M only in explicit synchronized M coordinator/Manager methods.
- Registry map access outside R only in explicit Registry methods.
- Diagnostic snapshots are detached and cannot mutate canonical state.
- No diagnostic lock T/F/Mi/P/S is held while acquiring M/R.
- Logging/file I/O occurs after canonical lock release.
- Concurrent transaction/reset/capture/diagnostic stress does not deadlock or throw concurrent-modification exceptions.

No production changes, DEX/APK build or runtime testing.


## ForgeTooltipDiagnostic caller verification — 2026-11-27

- `ForgeTooltipDiagnostic.logSelection` internally holds its class monitor F and calls Registry resolve (R), ItemStatusManager getInstanceIdIfExists (M), and ForgeUpgradeData level read through the status adapter (M). However, exact descriptor scan of the current baseline found **zero direct callsites** for `Lnet/fdgames/mod/ForgeTooltipDiagnostic;->logSelection`.
- Therefore its internal F→R/M ordering is a potential dormant path, not a source-supported active runtime lock edge. It remains a low-priority diagnostic cleanup/review item; do not prioritize it as an active production hook unless a caller is added.


## Direct canonical access caller verification — 2026-11-27

- Source-wide field scan: 19 methods reference `ItemStatusManager.owners`; 6 methods reference `nextInstanceId`. Outside ItemStatusManager, direct canonical readers are Persistence capture/restore, ItemOwnerMigration, LifecycleDiagnostic, MigrationDiagnostic, TraceDiagnostic, and classes2 Move/Swap adapters.
- ItemStatusManager private `getRecord` has 9 source callsites, all in `static synchronized` methods. `ItemManagerMoveSlotAdapter.moveSlotRecord` and `ItemManagerSwapSlotAdapter.swapSlotRecords` each have exactly one source callsite, from synchronized ItemStatusManager transaction methods. This confirms their canonical access is under M in current source.
- This narrows the production direct-reader patch scope: Move/Swap adapters do not need separate lock acquisition; avoid double-lock/manual monitor changes. Persistence/Migration/diagnostic paths remain the principal external access audit targets.
