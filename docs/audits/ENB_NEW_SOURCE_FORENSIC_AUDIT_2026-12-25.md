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


## Old custom DEX comparison — first mapping pass (2026-12-25)

The uploaded old `classes2.dex` was parsed directly. Its DEX class_defs table contains exactly 39 definitions, all in the old custom namespace `Lnet/fdgames/mod/...`. This is a narrow historical slice of the old APK, not the complete game's class inventory.

Comparison against the 2,125 class descriptors in `ENB_new.zip`:

- 0 of the 39 old descriptors survive unchanged.
- 25 of the 39 classes have a same-basename counterpart under the new `net/enb/` namespace.
- After normalizing the package move (and the nested ItemStatusManager record type, which is not defined in this old second-DEX slice), 105 of 107 declared method signatures across those 25 counterpart classes match exactly.
- The two method-level differences found in this pass are:
  1. `ForgeParameterCore.describe(IZIIIIZ)Ljava/lang/String;` became `ForgeParameterCore.describe(IIZ)Ljava/lang/String;`. The new source has one observed caller in `ForgeWindow`, routed through `ForgeParameterBridge`. This is a real API/signature change; whether the reduced inputs preserve all old behavior requires comparison with the old caller in old `classes.dex` and inspection of the old/new method bodies.
  2. `ModuleRegistry.dispatch(ModContext,String,ModuleRegistry$Callback)V` is absent from the new class. The old `ModuleRegistry$Callback` and generated `ModuleRegistry$1`…`$5` classes are also absent. The new registry retains the lifecycle methods (initialize, beforeSave, afterLoad, onFrame, onLevelLoaded, onNewGame, register, state, moduleIds, initializedCount). This looks like a removed dispatch/callback path, but its old call graph has not yet been established.



### Confirmed same-basename package mappings

| Old DEX descriptor | New source descriptor |
|---|---|
| `Lnet/fdgames/mod/HeroEquipTransactionCore;` | `Lnet/enb/items/HeroEquipTransactionCore;` |
| `Lnet/fdgames/mod/ItemManagerClearSlotAdapter;` | `Lnet/enb/items/ItemManagerClearSlotAdapter;` |
| `Lnet/fdgames/mod/ItemManagerClearSlotCore;` | `Lnet/enb/items/ItemManagerClearSlotCore;` |
| `Lnet/fdgames/mod/ItemManagerLifecycleResetCore;` | `Lnet/enb/items/ItemManagerLifecycleResetCore;` |
| `Lnet/fdgames/mod/ItemManagerMoveSlotAdapter;` | `Lnet/enb/items/ItemManagerMoveSlotAdapter;` |
| `Lnet/fdgames/mod/ItemManagerMoveSlotCore;` | `Lnet/enb/items/ItemManagerMoveSlotCore;` |
| `Lnet/fdgames/mod/ItemManagerRecordCreateReplaceCore;` | `Lnet/enb/items/ItemManagerRecordCreateReplaceCore;` |
| `Lnet/fdgames/mod/ItemManagerStatusMutationCore;` | `Lnet/enb/items/ItemManagerStatusMutationCore;` |
| `Lnet/fdgames/mod/ItemManagerSwapSlotAdapter;` | `Lnet/enb/items/ItemManagerSwapSlotAdapter;` |
| `Lnet/fdgames/mod/ItemManagerSwapSlotCore;` | `Lnet/enb/items/ItemManagerSwapSlotCore;` |
| `Lnet/fdgames/mod/ItemManagerTransferCore;` | `Lnet/enb/items/ItemManagerTransferCore;` |
| `Lnet/fdgames/mod/forge/ForgeUpgradeState$ItemStatusAccess;` | `Lnet/enb/forge/ForgeUpgradeState$ItemStatusAccess;` |
| `Lnet/fdgames/mod/forge/ForgeItemStatusAdapter;` | `Lnet/enb/forge/ForgeItemStatusAdapter;` |
| `Lnet/fdgames/mod/forge/ForgeParameterCore;` | `Lnet/enb/forge/ForgeParameterCore;` |
| `Lnet/fdgames/mod/forge/ForgeUpgradeState;` | `Lnet/enb/forge/ForgeUpgradeState;` |
| `Lnet/fdgames/mod/forge/ModModule;` | `Lnet/enb/core/ModModule;` |
| `Lnet/fdgames/mod/forge/FrameworkDiagnosticModule;` | `Lnet/enb/debug/FrameworkDiagnosticModule;` |
| `Lnet/fdgames/mod/forge/ModBootstrap;` | `Lnet/enb/core/ModBootstrap;` |
| `Lnet/fdgames/mod/forge/ModContext;` | `Lnet/enb/core/ModContext;` |
| `Lnet/fdgames/mod/forge/ModContextImpl;` | `Lnet/enb/core/ModContextImpl;` |
| `Lnet/fdgames/mod/forge/ModHooks;` | `Lnet/enb/core/ModHooks;` |
| `Lnet/fdgames/mod/forge/ModModule$-CC;` | `Lnet/enb/core/ModModule$-CC;` |
| `Lnet/fdgames/mod/forge/ModRuntime;` | `Lnet/enb/core/ModRuntime;` |
| `Lnet/fdgames/mod/forge/ModuleRegistry$State;` | `Lnet/enb/core/ModuleRegistry$State;` |
| `Lnet/fdgames/mod/forge/ModuleRegistry;` | `Lnet/enb/core/ModuleRegistry;` |

### Classes without a same-basename counterpart

The remaining 14 old class definitions have these preliminary explanations/candidates:

- Five old per-operation debug loggers (`ItemManagerClearSlotDebugLog`, `ItemManagerCreateReplaceDebugLog`, `ItemManagerLifecycleDebugLog`, `ItemManagerMoveSlotDebugLog`, `ItemManagerStatusMutationDebugLog`) appear consolidated into the new `net/enb/debug/ItemStatusDebugLog` and related debug utilities. Treat as probable consolidation, not confirmed one-to-one replacement.
- `ItemOwnerMigrationCore` has a plausible renamed successor `net/enb/items/ItemOwnerMigration`; the new source also contains `ItemOwnerRegistry`, `OwnerMigrationFileLog` and persistence classes. Behavioral equivalence is not yet established.
- `FrameworkFaultTestModule` has no same-name counterpart. It may have been removed as a test-only module; verify registration/use before classifying it as intentional.
- `ModuleRegistry$Callback` and `ModuleRegistry$1`…`$5` accompany the removed `dispatch` method and are likely obsolete synthetic/callback artifacts. Old call graph still needs tracing.
- `ProceduralFireRuntime` has no counterpart. The new source instead contains the WeaponFX Fire pipeline (`WeaponFXFireParticleRuntime`, `WeaponFXFireParticlePoolRuntime`, `WeaponFXFireLightRuntime`, etc.). The old class is a legacy implementation and must not be reconnected; whether its removal was part of the developer's deliberate cleanup remains to be confirmed.

### What this comparison establishes — and what it does not

The zero exact-descriptor overlap is explained in large part by a package migration from `net/fdgames/mod` to `net/enb`, not by wholesale disappearance of our custom code. The 105/107 method-signature match is strong evidence that many classes were carried forward with their API shape preserved.

It does **not** prove method-body equivalence, correct runtime hooks, complete save/load compatibility, or that all old classes were safely replaced. It also says nothing about original vanilla game classes because the uploaded old `classes2.dex` contains only the 39 custom-mod definitions. The old APK's `classes.dex` and the complete new APK are still required for the full comparison.


## Integration hook map — first pass (2026-12-25)

The current source contains these concrete integration points:

| Hook location | New callback | Static observation |
|---|---|---|
| `net/fdgames/ek/ExiledKingdoms` | `ModBootstrap.initialize()` | Called in the final initialization path after settings initialization and before the Main Menu screen is installed. |
| `net/fdgames/GameWorld/GameData` | `ModHooks.onNewGame()` | Called at the end of the observed new-game initialization method, after several TIP flags are reset. |
| `net/fdgames/GameLevel/GameLevel` | `ModHooks.onLevelLoaded()` | Called after native reset/update calls for MobIntro, BossKit and DungeonTrials. |
| `net/fdgames/Helpers/Serializer` | `ModHooks.afterLoad()`, `ModHooks.beforeSave()` | Present in the observed load and save paths. Exact ordering relative to all native object restoration still requires full method review. |
| `net/fdgames/Screens/GameScreen` | `ModHooks.onFrame(F)` | Present in the frame/update path. Exact frequency and exception impact require method-level review. |

The bootstrap currently registers `FrameworkDiagnosticModule` only when `ModConfig.DEBUG` is true, then initializes the registry. The normal gameplay features are largely integrated through dedicated bridges/hooks rather than being registered as ModuleRegistry modules.

This map confirms that the new source did not simply remove the mod framework: it retains and relocates its lifecycle entry points. It does not yet prove that each hook is reached under all game states or that its ordering is safe.

## Owner migration successor — preliminary trace

The old DEX defines `ItemOwnerMigrationCore.migrateRecords(WeakHashMap,Object,Object)V`. The new source has `net/enb/items/ItemOwnerMigration` with `migrate(Object,Object)V` and `migrateCore(Object,Object)V`. The new wrapper delegates through `ItemStatusManager.migrateOwnerRecords`; the core reads the owner map from `ItemStatusManager.owners`, merges legacy records into the canonical owner map, preserves canonical values on key conflicts, and emits migration diagnostics.

The new migration path is referenced by both `ItemStatusManager` and `ItemOwnerRegistry`. This is a plausible architectural successor, not yet a proven byte-for-byte or behaviorally equivalent port. Compare conflict policy, map ownership and lifecycle call order before accepting it.

## Source-tree packaging observation

The supplied archive has one Smali root, `smali/`; it contains no `smali_classes2/` directory and no DEX binaries. Do not infer the final APK's multidex layout from this source export. The old `classes2.dex` remains only a historical second-DEX slice.


## Unresolved source-scope discrepancy

The current cold-start record documents a prior source archive with 4,852 Smali files (historical SHA-256 `21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0`). `ENB_new.zip` contains 2,125 Smali files: 2,727 fewer, a reduction of approximately 56.2%.

The user has clarified that heavy asset folders were intentionally omitted, but has not indicated that Smali code was intentionally excluded. Therefore this discrepancy remains a high-priority unresolved question. It is not proof of damage: the archives may represent different APK/build scopes, a filtered source export, different multidex extraction, code shrinking/removal, or a substantial refactor. Deobfuscation alone does not explain a reduction in class count.

Before labeling classes as deleted, obtain the exact prior source archive used for the 4,852-class count and confirm whether `ENB_new.zip` is intended to contain every DEX's Smali output. Compare the archives by class descriptor and normalized class fingerprint, not just file totals.


## User runtime evidence — current ENB build (2026-12-25)

The project owner reports the following behavior in the new APK:

**Working / observed**
- Elemental weapon effects work.
- Weapon sharpening/upgrades work.
- Therefore at least some custom WeaponFX and Forge functionality is present and executing in the new build. This is runtime evidence reported by the owner, not independently reproduced in this audit.

**Regressions / observed**
- Unique item IDs are frequently lost during transfers between containers.
- The APK also experiences crashes; exact crash causes and stack traces have not yet been supplied.

### Interpretation

The container-transfer symptom is directly relevant to the old ItemManager architecture. The old custom DEX contains the transaction/transfer, slot move/swap, status mutation and owner migration components. The new source contains package-migrated counterparts for most of these components, and a new ItemOwnerMigration path. The fact that Forge sharpening works while item identity is lost during container transfers suggests that Forge status/upgrade persistence and ItemManager identity ownership are not failing as one indivisible subsystem. The exact failing transfer route must be traced separately.

Priority audit targets:
1. Compare old and new implementations of `ItemManagerTransferCore`, `ItemManagerMoveSlotCore`, `ItemManagerSwapSlotCore`, `HeroEquipTransactionCore`, `ItemOwnerMigration`, `ItemOwnerRegistry` and `ItemStatusManager`.
2. Enumerate every container route (Hero ↔ container, Companion ↔ container, container ↔ Hero, ground loot, equipment/quickbar if applicable) and map its source-slot capture, physical mutation, destination validation and owner-record transfer.
3. Identify whether the new code preserves InstanceId through exact physical slot identity, or falls back to itemId/position after mutation.
4. Correlate crashes with the failing operation and obtain stack traces before assigning a root cause.

Do not rewrite the accepted ItemManager architecture based only on the symptom. First identify which bridge/call path is bypassed or which identity invariant is violated.

## Prior Hybrid and SimCore research — relevant historical context

The repository already contains extensive read-only research on both codebases. These are reference studies, not proof that their implementations are active in ENB_new:

- [Hybrid research index](../research/HYBRID_RESEARCH.md), with five volumes:
  - [Volume 1](../research/HYBRID_RESEARCH_1.md): archive inventory, V5 skill architecture, data and UI.
  - [Volume 2](../research/HYBRID_RESEARCH_2.md): combat feedback, rendering, damage processing, HitFlash, CameraShake and death attribution.
  - [Volume 3](../research/HYBRID_RESEARCH_3.md): recovered archives, AI/quirks, Nemesis, WorldAnswer and global events.
  - [Volume 4](../research/HYBRID_RESEARCH_4.md): MobBrain extension seams, consumable preservation, Nemesis and Blood Moon.
  - [Volume 5](../research/HYBRID_RESEARCH_5.md): Dungeon Trials, family classifier, active rules/world data, damage integration and UI arbitration.
  - [Hybrid cold start](../research/HYBRID_COLD_START.md).
- [Hermes/SimCore reconstructed audit](../research/HERMES_RECONSTRUCTED_AUDIT_2026-11-29.md) and [Hermes cold start](../research/HERMES_COLD_START.md), with four continuation parts.

Historical conclusions that may help identify the developer's design habits and code lineage:
- Hybrid generally extends/reuses the original game's mechanisms rather than replacing the entire game runtime. The research mapped extension seams such as `MobBrain`, `PatrollerAI`, `MobAbilities` and `MobQuirks`.
- SimCore is a much more independent state/component/rules/AI architecture. Its Java-only compilation boundary did not make its large internal contract graph drop-in portable. The prior audit classified pure rule/data helpers separately from adapter-heavy orchestration and lifecycle/persistence integrations.
- The earlier research explicitly distinguished source-level tests from actual game hook execution and recorded unverified integration seams. Preserve that distinction in the ENB_new audit.
- The user reports that the same developer authored Hybrid and SimCore. This is owner-provided provenance context; it has not been independently verified. Treat it as a useful hypothesis when comparing naming, architecture, lifecycle patterns and migration choices, not as evidence that the projects share code.

These earlier journals should be read before inferring that a new ENB subsystem is original, deleted or replaced. Search for shared class names, method signatures, state models, lifecycle hooks and adapter conventions across all three codebases.

## Revised investigation priorities

1. **Item identity and container transfer regression** — highest priority because it is a user-confirmed runtime defect affecting unique IDs.
2. **Crash triage** — collect exact stack traces and map each crash to the new call graph; do not group unrelated crashes under one root cause.
3. **Old/new ItemManager and Forge method-body comparison** — establish which logic was preserved, adapted or bypassed.
4. **WeaponFX and Forge runtime lineage** — preserve the working elemental effects and sharpening behavior; do not destabilize accepted paths while fixing item identity.
5. **Hybrid/SimCore lineage comparison** — use the existing research as a map of this developer's previous architecture, while verifying every claim against ENB_new source.

