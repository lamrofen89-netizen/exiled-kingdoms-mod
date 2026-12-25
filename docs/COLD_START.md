# Cold-start handoff: Exiled Kingdoms Android mod

## Active investigation — ENB_new source forensic audit (2026-12-25)

A separate audit workstream has been opened on branch [`audit/enb-new-deobfuscation-2026-12-25`](https://github.com/lamrofen89-netizen/exiled-kingdoms-mod/tree/audit/enb-new-deobfuscation-2026-12-25). Start with [ENB_new source forensic audit](audits/ENB_NEW_SOURCE_FORENSIC_AUDIT_2026-12-25.md).

- Investigation baseline: `ENB_new.zip`, SHA-256 `ba96544745ddc6aeeee2ba08d89fe1ed25b6f7173775ac6f67c07c9e6c86c36a`; 5,113 ZIP entries; 2,125 Smali files; ZIP CRC passed; no DEX files in this source archive.
- First-pass descriptor/path check: 0 mismatches. First-pass internal `Lnet/...` references: 0 unresolved within the archive. Raw unresolved references include Android/framework/external types and must not be interpreted as missing game classes.
- User clarified that some heavy assets (music, sound, locations) were intentionally omitted. Their absence is not a code-integrity finding.
- The uploaded `classes2.dex` is from the **old APK**, not the new ENB APK. It is only the old APK's second DEX and cannot establish the new APK's class inventory.

- **Unresolved source-scope discrepancy:** the prior documented source had 4,852 Smali files; `ENB_new.zip` has 2,125 (2,727 fewer, ~56.2%). Intentional asset omissions do not explain this. Not proof of damage; exact prior archive and confirmation that ENB_new includes all DEX Smali are needed.
- No code changes or patches have been made in this investigation. The old/new full class and method comparison remains pending.


**Last updated:** 2026-12-25 (ENB_new audit: old custom DEX mapping, lifecycle hooks, user runtime evidence and Hybrid/SimCore research cross-links)
**Poison v0.1 implementation baseline (historical):** EK ENB 3.0_src(1).zip (SHA-256 21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0; recovered from the original first upload and verified). This exact source was used for the Poison source audit and patch.
**Source SHA-256:** `21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0`
**Archive:** 5,080 ZIP entries; 4,852 Smali files; ZIP CRC passed. This is the exact source inspected for the WeaponFX Shock closure and Poison v0.1 implementation; it is not byte-identical to earlier archives.


## Latest runtime evidence — 2026-12-16

User-supplied runtime logs confirm that Light Diagnostic Collector v0.1 executed in game. It wrote 98 snapshots over approximately 100 seconds, continued across map transitions, and stopped with `SESSION_STOP reason=MAIN_MENU`. This supersedes the earlier candidate-only status for runtime execution; the APK/build was not independently reproduced here.

Key findings are in [WeaponFX Light Diagnostic Runtime Capture Review](weaponfx/WEAPONFX_LIGHT_DIAGNOSTIC_RUNTIME_CAPTURE_REVIEW_2026-12-16.md):
- 750 captured MapLight records all had their associated PointLight identity in RayHandler array F; G remained empty.
- A WeaponFX-owned PointLight remained registered across the tested Lannegar ↔ Northwest Sagar Forest transition.
- The captured FX log contains Fire and Cold diagnostics but no Spirit runtime marker. No champagne-gold Spirit environment PointLight was observed. Do not tune Spirit radius/alpha yet; first run with a Spirit-profile weapon and confirm the Spirit draw marker.
- Fire's separate FX log contains one later null-RayHandler message after a successful PointLight construction/position/distance sequence. Treat this as a separate lifecycle observation, not proof of permanent light loss.
- `ArbenosDiag.txt` and the owner-migration log are not useful for diagnosing RayHandler lighting.

**Immediate next step:** perform a dedicated Spirit-profile test and verify the Spirit runtime marker and expected champagne-gold environment PointLight. No code change is justified by the current capture alone.

## WeaponFX handoff update — 2026-12-15

## Source-audit continuation — 2026-12-15

The current source archive was re-opened and statically audited:
- `EK ENB 3.0_src.zip`, SHA-256 `7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c`
- 5,101 ZIP entries, 4,873 Smali files, CRC passed.
- Static Smali inspection only; no assemble/build/install/runtime test.

Read `docs/weaponfx/WEAPONFX_ADAPTIVE_LIGHTING_AND_FIRE_DIRECTION_2026-12-15.md` under “Static source audit checkpoint” before changing WeaponFX. Critical corrections:
- Live path is `Character -> WeaponFXLayerProbe -> WeaponFXGenericLayerRenderer`.
- Fire's live PointLight and Spirit's environment spill call `WeaponFXLightingProfile.worldLightScale()`.
- `WeaponFXSpiritLightRuntime.updateFromMask()` has no caller; its lights are not active in this source. Spirit's active environment light comes from `WeaponFXSpiritRuntime.draw()`; six particle spark lights and three burst-light slots are separate.
- RayHandler local sampler returns the maximum per-array brightness score, despite its “nearest” comment, and only excludes lights within 0.2 units of the weapon centroid. Offset Spirit sparks can therefore contaminate the next adaptive sample; this is a static risk requiring confirmation, not a proven runtime defect.
- RayHandler reset is called before the known disposal path; all registered WeaponFX light runtimes are reset before the handler reference is cleared.
- Do not reconnect legacy green `ProceduralFireRuntime`; do not delete any apparently unused class until indirect use and rollback safety are checked.

Next: inspect RayHandler light-array semantics and coordinate units, trace spark/burst light expiry and location transitions, then finish the live Fire call-chain audit. No code patch yet.


Read this section before continuing WeaponFX. The current owner-confirmed effect status and architectural direction are recorded in [WeaponFX Adaptive Lighting & Fire Direction](weaponfx/WEAPONFX_ADAPTIVE_LIGHTING_AND_FIRE_DIRECTION_2026-12-15.md).

### Owner-confirmed effect status
- **Shock: closed/accepted.**
- **Cold: closed/accepted.**
- **Poison: closed/accepted.** These three effects predate the adaptive-lighting system; do not claim they already use `WeaponFXLightingProfile`.
- **Spirit: existing effect accepted as a strong base; adaptive/environment-light behavior remains under refinement.** Preserve golden weapon light and six golden spark lights unless a specific regression requires change.
- **Fire: open for lighting/depth and visual refinement.** Keep ParticlePool, WFXM Surface Sheath and Fire PointLight as distinct layers.
- **Decay: pending.**

### Adaptive Lighting & Depth — next major task
The user clarified that the next priority is the shared layer that connects weapon effects to world lighting and adds depth. Do not start by rewriting effect visuals.

Audit first: `WeaponFXLightingProfile`, `WeaponFXDynamicLight`, Fire/Spirit environment-light runtimes, RayHandler hooks/lifecycle, and the current light routes of Poison/Shock/Cold. Build a call graph and responsibility matrix before changing code.

Target architecture:
1. Preserve each effect's self-rendering and palette.
2. Keep weapon/environment PointLight separate from decorative glow/cloud.
3. Use ambient and nearby RayHandler sources for adaptive environment response, avoiding self-light feedback.
4. Add a distinct soft depth/diffusion layer with spatial falloff.
5. Use one shared adaptive-light core with per-effect profiles/adapters. Do not retrofit or rewrite Poison/Shock/Cold visuals without a concrete reason.
6. Verify equip/unequip, weapon changes, location transitions and renderer reset lifecycle.

### Fire diagnostic and rejected candidate
The user installed diagnostic A (ParticlePool only), B (Surface Sheath only), and C (PointLight only). None of the isolated layers reproduced the previously observed large orange cloud. The native orange sprite coloration of the test sword is not evidence of generated Fire light. Do not infer a single root cause from these isolated tests.

A later combined candidate incorrectly reused the legacy `ProceduralFireRuntime`, producing an obsolete hard-edged green first-alpha visual. The user rejected it. **Do not use or reconnect that legacy implementation.** New Fire cloud work must be based on current accepted techniques from Poison, Shock, Spirit and Fire's own warm palette, with the decorative cloud kept separate from PointLight.

### Cleanup milestone
After Fire and Decay are complete and all effect profiles pass regression tests, perform a dedicated WeaponFX cleanup audit: dead classes/dispatch branches, duplicate render/light systems, unused assets, RayHandler lifecycle, diagnostic hooks, draw calls and allocations. Prove non-use before deleting anything and preserve rollback checkpoints.

### Source and patch discipline
Use the exact newest user-supplied Smali archive and record SHA-256 before every patch. Use Python for Smali extraction/editing/validation. Check v0-v15, invoke operands/range windows, signatures, method boundaries, duplicate/unresolved labels, branch targets and ZIP CRC. Patch ZIPs contain only changed/new files plus README. Static validation, assembly, APK build/install and user runtime confirmation are separate statuses.

This is the first document to read when resuming work. It describes the current accepted state, not a chronological dump of every intermediate patch. Historical findings and patch details remain in their dated audit documents and ledgers.


## WeaponFX Spirit environment-light control — v0.5.9 candidate (2026-12-15)

- Exact user-supplied source: `EK ENB 3.0_src.zip`, SHA-256 `dffba838d561e435fbb401ff74b7aad51b4ad2987d136d90481a8a7d9b08605c`; 5,100 ZIP entries; CRC passed.
- The supplied source already contains the v0.5.8 environment-light class and integration hooks. `WeaponFXSpiritRuntime.smali` calls `WeaponFXSpiritEnvironmentLightRuntime.updateFromMask(FFFF[I)V`; `WeaponFXDynamicLight.smali` calls its `tick()` and `reset()`. Do not reapply those hooks.
- Audit finding: Fire's environment light uses `WeaponFXLightingProfile.worldLightScale(x,y)` to scale radius and alpha against ambient and nearby local brightness. Spirit environment light did not use this profile and had a wider fixed size formula.
- Candidate patch: `WeaponFX_Spirit_v0.5.9_Environment_Control.zip`, SHA-256 `1751e5d7cd18441630385115557a63f119d0439b211bb1f8ce7b915e04dcb69b`.
- Patch payload is isolated to `WeaponFXSpiritEnvironmentLightRuntime.smali` plus README. Radius formula changes from `72 + 0.55 * max(abs(width),abs(height))`, clamp `88..144`, to `54 + 0.35 * max(abs(width),abs(height))`, clamp `64..104`. Keeps 16 rays, champagne-gold RGB, base alpha 0.14; radius and alpha now use the existing Fire-compatible `worldLightScale(x,y)`.
- No edits to `WeaponFXSpiritRuntime.smali`, `WeaponFXDynamicLight.smali`, six golden spark lights, particle pool/motion, Fire, Cold, or Shock.
- Python static validation PASS: method boundaries, duplicate/unresolved labels, physical register bounds, compact invoke register bounds, ZIP CRC. Apktool/Smali assembler unavailable in this environment; no Smaling, APK build/install, or device test was performed.
- Status: **candidate only, not runtime-accepted**. Install only after retaining a backup of the current EnvironmentLightRuntime. If Smaling fails, revert that single file; do not touch the Spirit/Fire hooks.
- Patch and audit are not yet a user-confirmed final release. Record runtime feedback before changing any other Spirit component.


## Current side task: Solliga bounty candidate (2026-11-30)

- Native bounty mechanism confirmed: variations choose location IDs; `quests/variations/quest_locations.txt` supplies localized `#LOCATION#`; TMX `quest_spawn=1` is primary and `quest_spawn=2` uses secondary spawn. This is native bounty behavior, not the separate dynamic-event rumor system.
- Current local candidate v1.3: `Solliga_Bounty_v1_3_candidate.zip`, SHA-256 `ed56394d7d140119db1b56f2484c2204951eeb41485b092143c9aea2840e92e2`. v1.1 is superseded due to an incorrect spawn-table reading; v1.2 is superseded due to geographic probability skew.
- Native variation selection is uniform and location selection is uniform within each variation. v1.3 has exactly 2 rows for each of 7 locations, yielding equal 14.3% location probability.
- Static checks PASS: 14 variations / 19 columns, unique IDs, all primary/secondary IDs exist, all locations resolve, RU target fields populated, TMX XML parses and only marker properties are added. `QuestVariation.smali` register/label audit PASS.
- Not performed: Smali assembly, APK build/install, or runtime test. Candidate is not accepted/release-ready.
- Detailed audit and source hashes: [Solliga bounty audit 2026-11-30](audits/SOLLIGA_BOUNTY_AUDIT_2026-11-30.md).
- Reward/difficulty/selection parameter audit is complete: gold, duration 8, faction profile 70/3/0, difficulty 0–2, min/max match target Bestiary ranges; variation selection is uniform and rarity is not weighted.
- Next: user-side build and runtime tests (contract acceptance, primary/secondary spawns, localization, kill/reward, repeat generation and transitions).

## 1. Project scope and working rules

- Project: Exiled Kingdoms: Enhanced Edition, Android, Smali-level modding.
- Use Python for Smali extraction, analysis, editing, diffs, register checks, hashes and ZIP validation.
- Before every code change, inspect the newest user-provided `smali.zip`; never assume a historical archive is current.
- Prefer new helper classes and narrow hooks. Keep edits to original game classes minimal.
- Verify every class, field, method and invoke signature against the exact current archive. Do not invent signatures.
- Preserve vanilla logic and all previously confirmed scenarios.
- Check registers, parameter/local boundaries, invoke forms, labels and branch targets.
- Patch ZIPs contain only changed/new files plus a concise README. Do not package the full project unless explicitly requested.
- Separate static inspection, static validation, APK build, installation and user-reported runtime confirmation. Never claim a build or test that was not performed.
- Do not publish raw logs, APKs, proprietary assets, saves, credentials or signing keys.
- GitHub repository: https://github.com/lamrofen89-netizen/exiled-kingdoms-mod (private; default branch `main`).
- Deobfuscation and decompiled references are lookup aids only: https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/deobf and https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/decompiled. Verify compatibility against the current archive.

## 2. Current accepted ItemManager state

ItemManager is the identity/ownership foundation for eligible individual equipment items. It is not the Forge upgrade system.

Core invariants:
- Physical stackability and InstanceId eligibility are separate decisions.
- Not every physically non-stackable item is InstanceId-eligible. Use `ItemStatusManager.shouldSkipInstanceId(I)Z` only for the identity-eligibility decision, never as a substitute for physical merge rules.
- One eligible physical equipment item has one InstanceId. Preserve it through transfers, owner binding, reorder and save/load; do not regenerate it.
- Capture the source record before physical mutation and validate the exact destination slot afterward.
- Use exact-slot removal where identity depends on position. Removing by itemId can select the wrong duplicate.
- Keep Hero, Companion, Ground Loot and container owners distinct.
- Ground pickup remains Hero-only. Do not turn `GroundLootPickupBridge` into a universal transfer bridge.
- Do not add broad registry resets or cleanup without direct evidence.

Primary architecture/status references:
- [ItemManager architecture and current audit status](ITEM_MANAGER.md)
- [Project rules](PROJECT_RULES.md)
- [Patch change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md)
- [Finding status crosswalk](itemmanager-audit/FINDING_STATUS_CROSSWALK.md)
- [ItemManager audit archive and protocol](itemmanager-audit/README.md)

These current summaries supersede older snapshot-only status statements where newer Smali or runtime evidence is available. Historical audit documents remain historical and should not be silently rewritten.

## 3. Latest resolved regression: Hero → monster Ground Loot transfer

**User runtime confirmation on 2026-11-25:** the issue is resolved in game. Improved-item names in the loot window show the `+1` suffix. Forge upgrade data survives both single-item transfer and `TAKE ALL`.

The corrected path uses the selected physical source slot, rather than treating the itemId as a slot index. `ContainerItemIdentityTransfer` now participates in the Ground Loot destination path, validates the exact source slot/itemId, and transfers the existing identity/status record to the destination. This is a targeted correction; ItemManager's identity policy and Forge storage were not redesigned.

### Runtime log review

Latest supplied diagnostic: `item_manager_debug_7.txt` (2,408,752 bytes; 40,079 lines; SHA-256 `2a146f7789411926b28843d8760b2a73914e912def141e767515212b1b0c3ba9`). The log was inspected with Python.

Relevant evidence includes:
- `CONTAINER_IDENTITY_TRANSFER_SUCCEEDED` for Ground Loot `H10:107`, destination slot 6, itemId 592, InstanceId 14.
- `RECORD_TRANSFER_DEST_AFTER` records the same itemId/InstanceId under owner `GROUND_LOOT:H10:107`.
- The exact Hero source slot 15 is subsequently removed (`INV_REMOVE_SLOT slot=15`, itemId 592), rather than removing by itemId-as-slot.
- The final container-window event is `STORE_TO_CONTAINER_END` for the Loot destination.
- Later status snapshots and persistence snapshots retain Ground Loot records and Forge status entries, including `FORGE_UPGRADE_LEVEL=1`.

The user separately confirmed the visual `+1` suffix and successful single transfer and TAKE ALL roundtrips in game. Do not describe this as an independently built APK or as a complete proof of every possible transfer route.

## 4. ItemManager debug logging

Current source file: `smali/net/fdgames/mod/ItemStatusDebugLog.smali`.

To disable all logging routed through this class, change the static initializer:

```smali
.method static constructor <clinit>()V
    .locals 1
    const/4 v0, 0x1
    sput-boolean v0, Lnet/fdgames/mod/ItemStatusDebugLog;->enabled:Z
    return-void
.end method
```

Change only `const/4 v0, 0x1` to `const/4 v0, 0x0`. This initializes the existing `enabled` switch to false. The public `setEnabled(Z)V` method can still turn it back on when deliberately needed. This disables logging through `ItemStatusDebugLog`; it does not automatically disable unrelated diagnostics that write to other loggers/files.

## 5. Other workstreams and boundaries

- Companion Grimoire: final accepted UI checkpoint and runtime confirmations are recorded in the dated Grimoire updates. Do not reopen completed behavior without a new regression report.
- Quickbar and cooldown: user-confirmed working behavior is documented in the corresponding patch notes and checkpoint sections.
- Passive School XP: preserve the established XP rules and update `SchoolXPDescriptions.smali` when adding a passive skill description. Do not create one class per skill.
- Hybrid research and Dungeon Generator work are separate workstreams. Read their own cold-start documents before continuing them; do not mix them into ItemManager changes.

## 6. Immediate continuation protocol

1. Start from the exact latest user-provided archive. The 2026-11-25 SHA above is the latest inspected baseline at the time of this handoff; replace it only after inspecting a newer upload.
2. For new ItemManager reports, read the latest relevant log with Python and correlate runtime evidence with the current Smali call path.
3. Check the ItemManager ledger and finding crosswalk before proposing a patch. Do not reapply old candidates blindly.
4. Keep fixes narrow, reuse existing bridges where appropriate, and preserve exact-slot semantics.
5. If a patch is needed, include only changed/new files and a README with base SHA, file list, validation and unperformed tests.
6. After user runtime confirmation, update this handoff and the relevant dated audit. Summarize evidence and hashes; do not commit raw logs.

## 7. Repository maintenance

Follow [GitHub maintenance policy](GITHUB_MAINTENANCE.md). Keep the repository private, preserve historical evidence, verify committed content after writes, and keep this handoff synchronized with the accepted source and latest user-confirmed behavior.


## 9. WeaponFX Spirit Sacred Atlas Runtime v2 (2026-12-10)

- Current inspected source for this patch: `EK ENB 3.0_src.zip`, SHA-256 `01dc6ee44bcd468fe3f73e42ed871bd9f96de047ea9f324a75ea6bdba0d77b27` (5,094 ZIP entries).
- Root cause of square-looking Spirit particles confirmed in `WeaponFXSpiritRuntime.smali`: all particle kinds were drawn through the same `shock_pixel_1x1.png` TextureRegion.
- Patch `WeaponFX_Spirit_Sacred_Atlas_Runtime_v2_2026-12-10.zip`, SHA-256 `884e3386b4f5268996c23391dc2ccd2f8ac20862a331066a43ad461919d9c776`.
- Adds `WeaponFXSpiritSacredPrimitiveAssets.smali`, modifies `WeaponFXSpiritRuntime.smali`, and adds `assets/weaponfx/spirit_sacred_primitives_64x64.png`.
- Existing Spirit pool (108 slots), spawn cadence, motion, kind selection, palette, WFXM coordinates, SpiritGlow and light runtimes are preserved. Existing kinds 0/1/2 now draw Sacred Mote/Wisp/Star. Fourth Burst cell is reserved and not yet connected to attack bursts.
- Static checks PASS: TextureRegion constructor and Batch.draw signature verified in supplied libGDX Smali; local/parameter bounds, narrow invoke registers, invoke-range windows, duplicate labels, const/high16 values and ZIP CRC checked.
- NOT performed: Smali assembly, APK build/install or runtime test. Apktool/smali assembler was not available in the authoring environment. User must copy the PNG into decoded APK `assets/weaponfx/` and apply both Smali files.
- Detailed patch note: [Spirit Sacred Atlas Runtime v2](weaponfx/WEAPONFX_SPIRIT_SACRED_ATLAS_RUNTIME_V2_2026-12-10.md).
- Next: build with Apktool M; verify asset loading and sprite readability at normal gameplay scale. Only then connect Burst tile 3 to the attack burst runtime. Do not modify Fire, Poison or Shock during this test.

## 8. Forge Upgrade UI display audit (2026-11-25)

The current user-uploaded `smali.zip` was inspected for Forge UI presentation. Its SHA-256 is `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`, with 4,971 ZIP entries and 4,754 Smali files; ZIP CRC passed. This differs from the baseline hash documented above (`784e859...`) by SHA and 39 bytes, although entry/file counts match. Use the uploaded archive as the current inspected source; do not claim it is byte-identical to the documented baseline.

Initial static findings and open tasks are recorded in [Forge Upgrade UI Display Audit — 2026-11-25](audits/FORGE_UPGRADE_UI_DISPLAY_2026-11-25.md), indexed in `docs/audits/README.md`. Forge presentation bridges, CharacterWindow Tooltip modes 1/2/4, ItemPreviewTable suffix builder, Hero equipment badge resolver, and Companion card/bag/equipment/quickbar badge paths were found. Full caller/context map is incomplete. A separate custom `GrimoireExchangeV5` section was also found: icon/count-only slots, no Forge name/badge/Tooltip calls in its class or SlotListener (potential display gap; runtime not tested). Distinguish it from standard CharacterWindow exchange, which opens with `NPCBagLootable` and uses mode 1 Hero bag / mode 4 companion bag; both modes are supported by the Forge Tooltip bridge + ItemPreviewTable. Shop sale selection uses the same CharacterWindow Hero-bag mode 1 and a `ShopSaleItemRecordBridge` status-removal hook (static only). Hero Grimoire selected-card and Companion selected-card custom builders both statically append Forge suffixes and feed Forge level into stat presentation. ForgeWindow shows base name plus a separate `+N` badge/current-upgrade line. Caller scan also mapped Shop, NPCBagLootable exchange, MapContainer, Loot, Activable, scripted windows and vault containers to the CharacterWindow; mode 4 is the selected Lootable-side Tooltip path. CharacterWindow Tooltip widget `e/a/d/e/s` statically adds Forge level to positive armor/damage bonuses and to both weapon damage endpoints; level 0 leaves base values unchanged. Direct UI name-builder scan found ItemPreviewTable, ForgeWindow, Hero Grimoire card and Companion Grimoire card. Hero Quickbar badge resolver statically supports Quickbar binding source Hero bag/equipment with itemId validation. First runtime scenario: **TEST 01 Hero Grimoire selected item card — user-confirmed runtime PASS on all points**. Correct `+N` suffix, Forge-adjusted min/max damage, selected-card values match actual equipped stats, backpack reorder preserves Forge status, vanilla item remains unchanged/no suffix, and no crash/regression observed. No patch was needed. Next runtime scenario: Companion Grimoire selected bag card. No APK build performed by assistant.



### Forge UI audit runtime checkpoint (2026-11-25)

**TEST 01 — Hero Grimoire selected item card: PASS, user-confirmed.** Correct Forge suffix; min/max damage adjustment; selected-card values match actual equipped stats; Forge status preserved after backpack movement/reordering; unupgraded item remains unchanged with no suffix; no crash/regression. See the dated audit for the full checklist. Next: Companion Grimoire selected bag card.


### Forge UI audit update — runtime TEST 02/03 (2026-11-25)

- TEST 02 Companion Grimoire selected-card presentation: user-confirmed PASS.
- TEST 03: Forge names/descriptions/status remain correct in tested Hero/Companion backpack/equipment contexts; single transfer PASS. Hero → Companion mass transfer FAIL: companion receives the selected quantity while the source Hero item remains in the tested log. The log records five successful destination additions (slots 14–18) from repeated operations opId 13–17, all with Hero source slot 16 / itemId 503 / InstanceId 246 still present after removal. A stale ItemRecord is also visible at physically empty Hero slot 19 (record itemId 503, InstanceId 248).
- Reverse Companion → Hero has no quantity selector; only single-item transfer is available. This is unavailable functionality, not a failed mass-transfer test.
- Current source path: `smali/e/a/d/e/h.smali`, private `a(I)`. In the ordinary exchange branch it invokes `Lootable.b(itemId)`, then `ContainerItemIdentityTransfer.finish()`, then `Items.j(Y0)`, then `HeroToCompanionTransferBridge.finish()`. `ContainerItemIdentityTransfer.begin()` does not arm for Companion NPCBagLootable, so its finish returns true without acting. `HeroToCompanionTransferBridge` captures the physical source slot by itemId and logs that the captured source remains present.
- Root cause is NOT yet proven. Do not claim exact Y0 value/mapping or infer it from uncorrelated REMOVE_SLOT mutation events. The WorldContainer-only `ShopSaleItemRecordBridge.removeSoldItem()` / `Items.i(itemId)` branch is not the tested ordinary Companion exchange path; keep branches separate.
- Immediate next work: trace Grimoire exchange callback and X0/Y0 semantics; correlate mutation events by timestamp and snapshots, not assumed opId; localize why `Items.j(Y0)` fails to remove the captured source; investigate stale record slot 19; only then design a narrow exact-slot correction. No patch, APK build, or new runtime test performed by assistant.
- Current inspected archive SHA-256: `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147` (same as audit source).


### Log re-analysis correction (2026-11-25)

Do not treat `opId 13–17` as one continuous mass-transfer loop: op13/op14 are only 156 ms apart, but op15 starts roughly 7 seconds later after a window refresh and a fresh read of Hero slot16. Exact user batch boundaries are not logged. Current `CharacterWindow.l()` maps Hero Backpack UI indices 0..19 directly to physical `Items.e(i)`. Static `Y0` is written by callback `b(II)` (plus constructor reset), not by mass handler `a(I)`; `NPCBagLootable.b(itemId)` simply adds to Companion Items, and `Items.j(slot)` does not mutate selection. The earlier claim that adding to Companion necessarily changes Y0 within one mass loop is unsupported. The logged removal indices (2 for op13/op14; 19 for op15–17) remain evidence of removal calls at those slots, while HTC bridge independently captures source slot16/item503/InstanceId246. The root cause of the mismatch remains unresolved; next trace exact UI selection mode/callback state and batch boundaries, without assuming Y0 changes during the loop.


### Mass-transfer defect localized (2026-11-25; static source + op15–17 log)

`CharacterWindow.a(I)` repeats the same selected `Y0` slot for every requested quantity: destination add(itemId), then `Items.j(Y0)`. It does not advance to another source slot or stop if the selected source slot becomes empty. For op15–17 the log shows `REMOVE_SLOT arg1=19` each time; after op15 slot19 is empty while Hero slots16 and17 still contain item503. Later iterations add to Companion slots17/18 and call removal again on empty slot19.

`HeroToCompanionTransferBridge.begin(backpack,destination,itemId)` independently calls `Items.f(itemId)`, which scans slots0..19 and returns the first matching physical slot. In this case it captures Hero slot16/InstanceId246 even when selected removal slot is19. Therefore the bridge identity check and physical removal target different duplicate instances. This explains the source-still-present diagnostics and stale-record risk. This is localized by current source plus op15–17 evidence; no patch design/build/runtime validation has yet been performed.

Required fix direction: for each transfer iteration, resolve an available concrete physical source slot for that itemId, use that exact slot for Identity capture and physical removal, and handle failed add/remove without duplicating items. Preserve Forge status, InstanceId, Quickbar bindings. Recheck relevant bridge APIs before designing patch.


### Mass Hero → Companion transfer fix candidate prepared (2026-11-25)

A narrow candidate patch was prepared against the exact current upload `smali.zip` (SHA-256 `2812c629d416dcd9da6caba1439b73892a6c7a791618622ec4386b9d02b53147`). Patch ZIP: `HeroToCompanion_MassTransferFix_v1.zip` (SHA-256 `f4ae881abd7d1f84052ff0dc1a4578d7b3a7f19328b3b6e5ff077fb8971f5fe0`).

Changes:
- `HeroToCompanionTransferBridge`: new exact-source-slot 4-argument `begin(items,destination,itemId,sourceSlot)`; old 3-argument method retained as compatibility wrapper; added `resolveSourceSlot(items,preferredSlot,itemId)`.
- `e/a/d/e/h.smali`, private `a(I)`: for non-stackables, each mass-transfer iteration resolves the preferred selected physical slot if it still contains the item, otherwise the first remaining matching physical slot. The resolved slot is passed to both identity bridge setup and physical removal. Stackables remain bound to the selected slot so the loop does not spill into another stack. If no source slot is available, that iteration skips the destination add.
- The selected exact source slot is saved across diagnostic register reuse before physical removal.

Static validation performed with Python: patch ZIP CRC passes; only two Smali files plus README are included; local-register bounds and method-local branch labels checked for both changed files; exact method/call signatures checked against the current archive. **No Smali assembler/APK build was available, and no runtime test has been performed.** Treat this as a candidate pending user build/runtime test. Test duplicate non-stackable itemIds with distinct InstanceIds/Forge levels, transfer quantity, stackables, and failed destination insertion; verify source/destination counts, Forge status, InstanceId and Quickbar bindings.


### TEST 03 — Forge upgrades through exchange and ground-loot transfer: CLOSED (2026-11-25)

User confirms candidate patch `HeroToCompanion_MassTransferFix_v1` works correctly for all planned test points. Hero↔Companion transfer in the Exchange window works correctly. Transfer in the ground-loot pickup window also works correctly. Forge status/InstanceId handling and the tested transfer behavior are accepted. TEST 03 is CLOSED. No further changes requested for this test.


### Forge UI audit runtime update — TEST 04 Shop Sale: CLOSED (2026-11-25)

User confirms the Shop Sale patch works correctly. Forge-level grouping is preserved, and the selected sale quantity is respected after the v2 quantity fix. TEST 04 is CLOSED.

Accepted patch: `ShopSale_ExactSlot_ForgeGroupFix_v2_quantity_patch.zip`. The v1 candidate had a quantity bug that overwrote the requested quantity with the full Forge-group count; v2 corrects this by preserving the requested quantity and clamping only when it exceeds the available group count. User runtime confirmation supersedes the prior candidate status.

Latest user-uploaded `smali.zip` SHA-256: `bc3404250f9d513a2dbfc4bf8e53c8da1861d107e20c22b96d07233db3179f8a`. ZIP integrity check passed; 4,971 entries and 4,754 Smali files. This archive is the new source baseline for future work.


## Forge UI audit checkpoint — TEST 05/06 closed; new baseline (2026-11-26)

Latest user-uploaded source: `smali.zip`, SHA-256 `7a8cdc2665f29d152de5d28b4c492154415626152e90df3763ca2882dccf4883`. ZIP integrity checked with Python: 4,971 entries; targeted files present. This supersedes the prior 2026-11-25 baseline for future work.

- **TEST 05 — Loot/Vault/map containers and ground-dropped items: PASS, CLOSED.** User runtime confirmation: Forge-upgraded names/status and tooltip display are correct in tested contexts.
- **TEST 06 — Hero Grimoire equipped Forge-upgraded item tooltip: PASS, CLOSED.** User confirms all changes are applied and the Hero Grimoire tooltip works correctly, including equipped item context.
- The v1 candidate previously crashed due to an incorrect invoke opcode for `getBackpackForForge()`; v2 corrected `invoke-direct` to `invoke-virtual`. The current uploaded source contains the corrected call. Do not reopen unless a new regression appears.
- Broken elemental/damage icons in the Hero Grimoire weapon tooltip were corrected in the current source; user confirms the tooltip now works correctly. Static inspection shows `GrimoireGearV5` calls `GrimoireIconV5.damageIcon()` and icon/markup helpers. Do not assume every other tooltip UI path has runtime verification.

### Remaining Forge UI audit tasks (next dialogue)
1. Test Hero equipment Forge badges (armor, weapon, ring/other supported slots), including correct item/slot identity and no badge on vanilla items.
2. Test Hero Quickbar Forge badges, including bindings to backpack/equipment and stale/mismatched binding handling.
3. Test Companion Grimoire Forge badges: bag, equipment, Quickbar; verify Forge level and item identity.
4. Test standard CharacterWindow tooltip contexts not yet runtime-closed: Hero↔Companion exchange, shop selection/sale display, NPC/lootable containers, vault and other mode-4 contexts as applicable. Completed TEST 03 transfer preservation and TEST 04 sale behavior stay closed; only visual tooltip/icon contexts remain to be checked.
5. Test ForgeWindow presentation (base name, +N badge, current upgrade line, parameter preview).
6. Decide whether custom `GrimoireExchangeV5` compact icon/count-only slots intentionally omit tooltip/name/badge or whether a display enhancement is desired. Treat as a potential gap, not a confirmed defect.
7. Keep a test matrix with static evidence vs runtime PASS clearly separated; patch only if a concrete defect is reproduced.

**Current status:** TEST 01 Hero selected card PASS; TEST 02 Companion selected card PASS; TEST 03 transfer preservation PASS/CLOSED; TEST 04 Shop Sale grouping/quantity PASS/CLOSED; TEST 05 containers/ground items PASS/CLOSED; TEST 06 Hero equipped tooltip + elemental icons PASS/CLOSED. No APK build or runtime testing by assistant.


## ForgeUpgradeData Java Port v3 — Production Clean accepted (2026-11-27)

- **Status: closed/stable; user built, installed, and runtime-confirmed.** User reports: “Все работает.”
- Production patch: `ForgeUpgradeData_JavaPort_v3_PRODUCTION_CLEAN.zip`. It removes temporary Runtime Probe logging while preserving the tested Java-backed Forge upgrade facade and adapter.
- Probe v2 was runtime-tested first: reducing per-call diagnostic writes eliminated Grimoire lag. Probe logging is not part of the accepted production patch.
- Runtime log `forge_debag_3.txt` confirmed item capture/InstanceId, level reads and writes: item InstanceId 117 upgraded 0→1; InstanceId 204 upgraded 2→3→4→5→6, then correctly stopped at max level 6. Readback confirmed each write.
- Source baseline supplied 2026-11-27: `EK ENB 3.0_src.zip`, 5,707,203 bytes; 5,001 ZIP entries; 4,778 Smali files; ZIP CRC passed; SHA-256 `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`.
- Production patch payload is exact in this source for `ForgeUpgradeData.smali` and `ForgeItemStatusAdapter.smali`; Java Core `ForgeUpgradeState` and its nested `ItemStatusAccess` are already present and probe-free in the source.
- Patch ZIP SHA-256: `b5a64a180734ba806cb41f9c477e4cbd138a2a0547863b7be5b20f7f9fb1050b`.
- Runtime confirmation is user-reported. Maintainer static inspection and archive validation are recorded separately; no independent Apktool assembly is claimed.
- See [ForgeUpgradeData Java Port v3 audit](audits/FORGE_UPGRADE_DATA_JAVA_PORT_V3_2026-11-27.md).
## ItemManager transaction audit / Java migration preparation — 2026-11-27- Latest current-dialogue source: `EK ENB 3.0_src.zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`; ZIP CRC passed, 5,004 entries, roots `smali/` and `smali_classes2/`. This is the archive used for the current static transaction research.- MoveSlot, ClearSlot and SwapSlot quiet behavior are user-confirmed runtime checkpoints carried forward; not independently reproduced in this pass.- Validated transfer contract statically reviewed: same ItemRecord reference, source validation, destination occupancy/physical stale validation, no InstanceId regeneration, source preservation on failure.- TAKE ALL lifecycle appears to reset state on begin/item/end and terminal failures. Potential exact-destination risk remains because destination capture uses an itemId scan; verify duplicates and call order.- Container transfer lifecycle is statically sound in the inspected paths: begin/reset, exact destination capture, physical validation, transfer, exact-slot rollback, cancel/reset.- Drop diagnostic not-found/unavailable branches may leave active state until finish or next begin/reset; static risk only. Verify hook order before any patch.- Transaction matrix and Java boundary are documented in [the audit](${auditLink}).- Prototype validation carried forward: StateCore 51 checks, SharedStateAdapter 11, validated transfer 44, validated swap 51; these are prototypes/static checks, not a completed Java-to-DEX integration. MoveSlot behavior was runtime-tested, but its accepted helper integration was Smali-injected; do not label full Java migration.
- Next: complete exact physical ordering and failure-policy audits for Companion Bag transfer, Hero→Companion, Ground Loot Pickup, Lost Inventory, Hero Equip/Unequip and legacy Exchange; then finalize Transaction Contract before Java Transfer/Core implementation.
- No source patch, APK assembly or runtime test was performed during this audit pass.


## ItemManager transaction follow-up — 2026-11-27

Static follow-up completed on Companion Bag→Hero, Hero→Companion STORE, Ground Loot Pickup, Lost Inventory recovery, Hero Equip/Unequip and legacy GrimoireExchangeV5 using the same source SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
- Companion Bag→Hero validates exact source and existing InstanceId; after source removal, identity-transfer failure clears source record (potential identity/status-loss risk if destination physical item exists). Static only.
- Hero→Companion resolves exact source slot for non-stackables; adds destination first, captures exact slot, validates Container transfer, removes exact source slot, then commits identity. Failure policies preserve source or cancel before removal. Static path consistent with accepted mass-transfer fix.
- Ground Loot Pickup: source removal precedes validated transfer; source record preserved on transfer failure, cleared only when source empty and destination unavailable/mismatched.
- Lost Inventory tracked recovery uses exact destination validation and rollback; overflow uses exact Loot object rollback on failed transfer. No defect found in static flow.
- Hero Equip uses snapshot-based exact slot and validated cross-owner swap after physical mutation. Hero Unequip remains legacy `transferSlot` after physical unequip; migration debt, not confirmed defect.
- GrimoireExchangeV5 remains legacy transfer path with remembered free slot; migration debt, no reproduced failure.
- Updated full findings and operation-specific failure policies in [transaction audit](audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md).
- No source patch, APK assembly or runtime test in this pass. Next: inspect validated swap failure semantics and exact physical hooks for Unequip/legacy Exchange; finalize Transaction Contract before Java Transfer/Core implementation.


## ItemManager transaction audit update — 2026-11-27 (validated swap + legacy paths)

- Validated cross-owner swap is synchronized; it conditionally moves records by expected post-mutation itemId, removes both old bindings, and drops mismatched bindings. It does not physically resolve slots internally; caller snapshot/current-slot IDs are the trust boundary.
- Hero Equip hook: snapshot → physical equipment/backpack mutation → current-slot/snapshot comparison → validated identity swap → reconciliation; static ordering coherent.
- Hero Unequip: snapshot → physical backpack insertion → clear equipment field → hook → legacy transfer. Exact destination slot is passed by game method, but legacy `transferSlot` does not validate source itemId, physical destination or destination record occupancy; migration debt.
- GrimoireExchangeV5: `Items.b()` captures first empty; non-stackable `Items.a(itemId,units)` also inserts into first empty slot. `Items.i()` only initializes stackUnits, no compaction. Thus slot drift not indicated statically. Legacy transfer still trusts source/destination and overwrites destination record.
- Transaction Contract draft added to the detailed audit. Java Core should expose validated move/swap results, while physical rollback and clear/preserve-source policies remain caller-specific. Stackables never receive InstanceId records.
- Details: [transaction audit](audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md).
- Static-only pass: no Smali patch, APK assembly or runtime validation.


## ItemManager transaction audit update — 2026-11-27 (swap + Java Core API draft)

- Validated cross-owner swap audited: synchronized; conditional record moves based on caller-supplied expected post-mutation itemIds; mismatched records are discarded; no physical resolver inside Core method. Caller snapshot/current slot derivation is trusted boundary.
- Hero Equip order confirmed statically: snapshot → physical mutation → bridge detects changed slot → validated swap → reconcile.
- Hero Unequip uses legacy `transferSlot`; exact destination slot is passed by game caller, but legacy API does not validate source itemId/destination physical state or return result. Migration debt, not reproduced bug.
- GrimoireExchangeV5 destination slot pre-capture is statically sound: `Items.b()` first-empty; non-stackable add also first-empty; `Items.i()` only initializes units, no compaction. Stackables merge and identity is cleared.
- Added Java Transfer/Core API draft: validated move/swap result types, Adapter boundaries, Bridge responsibilities, migration order. Design only, no implementation.
- Full details: [audit](audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md).
- No Smali patch, APK build or runtime test in this pass.


## Latest checkpoint: IMJ4 strict Java Transfer Core prototype (2026-11-27)

- Prototype archive created locally: `ItemManager_TransferCore_IMJ4_Prototype.zip`; SHA-256 `f840445751b6b08da24e87dbd07c86008757b7449b077cfa722c8dec9616de70`.
- Contains StateCore v3 dependency plus `ItemManagerTransferCore`, `TransferResult`, inherited StateCore test, new transfer test.
- Strict `moveValidated`: source record/itemId exact; physical destination must exactly match expected item (0/unknown rejects); matching destination record blocks; stale mismatching destination record clears only after exact physical evidence; all failures preserve source; success moves same record, InstanceId/status preserved.
- JDK 21 compile `javac -Xlint:all` PASS; transfer checks 19 PASS; StateCore checks 51 PASS.
- Not integrated: no Smali/DEX/APK build or runtime test. Core does not handle physical mutation/rollback, stackables, Owner canonicalization, hooks.
- Audit updated with prototype design and results. Next: edge-case review, then validated swap API with structured results; integration remains deferred until static acceptance.
- Latest detailed audit: `docs/audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md`.


## IMJ4 follow-up: edge cases (2026-11-27)

- TransferCore test count updated to 25 PASS; StateCore remains 51 PASS.
- Added same-owner different-slot move test (success, InstanceId preserved, source clears) and same-owner stale-destination proof test (stale record clears only after exact physical destination confirmation).
- Updated prototype archive SHA-256: `b833f8291368a3c32c492f4e5f0db1d901b6487667eae6ab06cb66b1e6af5007`.
- Still not integrated; no DEX/Smali/APK/runtime validation.


## Latest checkpoint — IMJ5 structured Swap prototype (2026-11-27)

- Archive: `ItemManager_TransferCore_IMJ5_Prototype.zip`; SHA-256 `e099a6fbfa37d9e95e45dba854c62960a631713251b0f3aa7ef7814c224175c4`.
- Extends IMJ4 strict move with `swapValidated` and explicit results: BOTH_RECORDS_MOVED, SOURCE_RECORD_MOVED, DESTINATION_RECORD_MOVED, NO_RECORDS_MATCHED, INVALID_ARGUMENT.
- State operation synchronized/atomic; supports same-owner and cross-owner; moves same ItemRecord objects preserving InstanceId/statuses; mismatch records cleared according to existing validated-swap policy.
- JDK 21 compile PASS. Transfer tests 42 PASS; StateCore 51 PASS; total 93 PASS. ZIP integrity PASS, 33 entries.
- Research prototype only: no DEX/Smali integration, APK build, or runtime test.
- Detailed audit: `docs/audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md`.
- Next: compare swap argument derivation with exact Hero Equip callsite, clarify expected-record-ID contract, then edge-case tests before integration design.


## IMJ5 callsite contract clarification

Latest exact Hero Equip callsite was re-opened: source expected record ID is newly equipped itemId from current equipment; destination expected record ID is displaced pre-mutation equipment itemId. The Java swap parameters therefore validate/move expected identity records, not post-mutation slot physical IDs. This clarification is recorded in the detailed audit; test setup uses this contract. Prototype remains isolated research-only.


## Latest checkpoint — IMJ6 atomic strict Move refinement (2026-11-27)

- Prototype archive: `ItemManager_TransferCore_IMJ6_Prototype.zip`; SHA-256 `f5360539bfb3eeb7079a8dcde6f5756f9ffde4e3d0051576070742b3391114a6`.
- Strict Move validation+commit now lives in one synchronized StateCore method `transferSlotStrict()`; closes check/commit window between separately synchronized StateCore calls.
- Legacy `transferSlotIfMatches()` boolean semantics retained for old empty-destination callers/regression.
- Tests: TransferCore 49 PASS; StateCore 51 PASS; total 100 PASS. JDK 21 compile `-Xlint:all` PASS; ZIP integrity PASS.
- Additional invariants: repeated same-owner swap reversible; statuses follow records; Move/Swap do not allocate InstanceIds; missing source does not create Owner map.
- Research only: no DEX/Smali/APK/runtime integration.
- Audit updated: `docs/audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md`.


## IMJ7 checkpoint — concurrency tests (2026-11-27)

- Archive: `ItemManager_TransferCore_IMJ7_Prototype.zip`; SHA-256 `4ac126c02458309a0525bacc973a47122b5c248b8973220d4624e7a32c2f66f9`.
- 50 concurrent same-source/two-destination Move races: exactly one commit and one NO_SOURCE_RECORD each time; InstanceId preserved at one destination only.
- Added no-match Swap absent-owner/no-InstanceId-allocation regression.
- TransferCore 102 PASS, StateCore 51 PASS, total 153; JDK 21 compile lint PASS; ZIP PASS.
- Research-only. No DEX, Smali integration, APK build, or runtime test.
- Next focus: Android/DEX/toolchain compatibility and reliable Java-to-DEX conversion path.


## IMJ8 — integration architecture corrected (2026-11-27)
- Prototype: `ItemManager_TransactionCore_IMJ8_Prototype.zip`; SHA-256 `858370c9d8cce649ea2921da437e10d121ee867f6f32edce262441a1474abdb4`.
- Key finding: StateCore prototypes IMJ1–IMJ7 own a second ItemRecord/map/InstanceId counter and cannot be directly integrated. Production canonical state is ItemStatusManager.owners + ItemStatusManager$ItemRecord + ItemOwnerRegistry OwnerToken.
- IMJ8 is stateless over canonical owners map and record references, synchronizes on ItemStatusManager.class, and never allocates ItemRecord/InstanceId/status objects.
- Tests 55 PASS (25 functional + 30 concurrency races), JDK21 lint PASS, ZIP PASS.
- Test stub is compile-only and must not be included in APK.
- Research only: no DEX/Smali/APK/runtime test. Next: verify exact facade API/callsites and Java-to-DEX route.


## Toolchain checkpoint
- This environment has JDK21 only; D8/dx/Apktool/smali/baksmali unavailable locally. Java-to-DEX conversion remains unverified.
- Official D8 route: Android SDK Build Tools 28.0.1+; https://developer.android.com/tools/d8
- Java2Dex on-device is a candidate, not tested: https://github.com/ModderTools/Java2Dex
- Latest static scan: 11 old transfer API callsites across 9 files. Next integration focus is central ItemStatusManager facade, preserving diagnostics and passing exact physical destination evidence to IMJ8 helper.


## ItemManager IMJ8 exact API follow-up — 2026-11-27
- Revalidated control archive: `EK ENB 3.0_src(5).zip` and `(4)` hash exactly `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`; 5,004 entries, CRC PASS. Un-suffixed archive is a different source (5,000 entries, SHA `61e23223bccf8ad7e82493d6fdf3856c92e7e623cbbb69cdb8d5e17e57c3e15e`) and must not be used.
- Exact API verified: `owners` WeakHashMap; `nextInstanceId:J`; `transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z`; ItemRecord fields and constructor; OwnerToken fields/constructor; OwnerRegistry resolver; PhysicalResolver descriptor.
- Newly found: current transfer creates destination owner map before commit, so failed paths may leave empty map. IMJ8 should avoid this.
- Newly found potential lock inversion: transfer holds ItemStatusManager monitor then OwnerRegistry monitor, while OwnerRegistry clear/unbind/type-clear hold registry monitor then ItemStatusManager monitor. Runtime deadlock not reproduced. IMJ7 Java model tests do not cover production monitor graph.
- IMJ8 source exact compatibility remains pending because prototype archive could not be materialized; attach source/ZIP again. No integration patch, DEX, APK or runtime tests.
- Next: resolve lock-order design, then facade contract while preserving 11 callsites, diagnostic boundaries and caller-specific failure policies.


## Additional physical-evidence and lock-order findings — 2026-11-27
- Current PhysicalResolver generic path uses ItemOwnerRegistry.findBoundObject, which scans a WeakHashMap and returns the first bound physical object matching OwnerToken and slot-domain type. If multiple live physical objects are bound to the same token, evidence may be nondeterministic/stale (conditional static risk, no runtime reproduction).
- All 11 transfer callers provide a physical destination object plus exact destination slot to the existing method. Prefer direct raw-object evidence over OwnerToken-to-object lookup. Proposed adapter reads exact Items slot via existing Items.d(I)I or equivalent slot itemID; unsupported/unavailable remains -1, never empty.
- Lock-normalization proposal only: shared ItemStatusManager.class monitor for both Manager and Registry maps, with a full audit of all Registry synchronized methods and diagnostics. A facade-only hook cannot eliminate the current Manager→Registry / Registry→Manager inversion.
- No code patch or runtime test. Exact IMJ8 Java source remains unavailable for API review.


## 9. ItemManager Java migration — exact source resumed (2026-11-27)

Current user-uploaded source: `EK ENB 3.0_src(5).zip`.

- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- ZIP CRC: passed; 5,004 entries; 4,781 Smali files; roots `smali/` and `smali_classes2/`.
- Exact ItemStatusManager/ItemOwnerRegistry API and adapter files have now been inspected.
- Structural lock-order inversion confirmed: ItemStatusManager synchronized paths call ItemOwnerRegistry synchronized `resolveOwner` (M→R), while Registry synchronized `clearOwner`, `unbindItems`, and `clearOwnerType` call ItemStatusManager synchronized `clearOwner` (R→M). This is a potential deadlock if these paths overlap on separate threads; runtime deadlock is **not reproduced**, and thread context still needs inspection.
- Existing transaction adapters in `smali_classes2` mutate the canonical live map and rely on the caller's ItemStatusManager monitor; they are not independent locking boundaries.
- IMJ8 v2 swap safety was independently reproduced: compilation succeeds when the baseline compile-only ItemStatusManager stub is supplied; test output is **307 checks PASS**. A corrected verified ZIP now includes that stub under test-only paths. Never include it in APK/DEX output.
- New audit: [exact API and lock inversion](audits/ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md). Swap review: [IMJ8 Swap Safety](audits/ITEMMANAGER_IMJ8_SWAP_SAFETY_2026-11-27.md).

**Next:** inspect thread context of GroundLoot reset/destruction, LostInventory cleanup/unbind and Player cleanup; design a two-phase Registry cleanup to avoid R→M nesting; add concurrency tests. No production Smali changes, DEX conversion, APK build, install or runtime test were performed.


## 10. Two-phase Registry cleanup model — 2026-11-27

- Research model ZIP: `ItemOwnerRegistry_TwoPhaseCleanup_Model_2026-11-27.zip`, SHA-256 `46d3e01f235ee3e3d1a1329f21724e06ac188d16e8b96359dafe063dd2467547`.
- Java compile with `javac -Xlint:all`: PASS. Model tests: **16 checks PASS**.
- Tested canonical token reuse, shared-binding record retention, last-unbind cleanup, same-key rebind with delayed old-token cleanup, stale unbind after rebind, simultaneous last-unbind race, `clearOwnerType`, and concurrent bind/resolve/unbind/clear stress.
- This is a model only, not production code and not proof of real-game threading/deadlock behavior.
- Detailed audit: [two-phase cleanup model](audits/ITEMMANAGER_TWO_PHASE_CLEANUP_MODEL_2026-11-27.md).
- Verified source hash: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`. A wrong hash appended in the earlier checkpoint has been corrected.
- Next: strengthen race tests and inspect exact lifecycle/reset ordering before implementing Registry changes in Smali. No production edits/build/runtime tests.


## 11. Shared ItemManager map-lock audit — additional finding

The exact source review found more than the Registry cleanup inversion:

- `ItemOwnerMigration.migrate` is synchronized on its own class and directly mutates `ItemStatusManager.owners`; called while Registry monitor is held by `bindItems`.
- `ItemManagerPersistence.capture/restore` uses its own class monitor while directly reading/clearing/rebuilding the shared owners map and nextInstanceId.
- Lifecycle/migration diagnostic methods read shared maps/records without a common lock.
- Move/Swap adapters are direct map mutators but their production callsites are within synchronized ItemStatusManager methods.

Candidate global contract: canonical state under M (`ItemStatusManager.class`); any dual-lock operation uses M→R; cleanup detaches under R then releases R before clearing under M; persistence/migration use M; diagnostics snapshot under locks without nested R→M. **Not implemented.**

Model ZIP now reflects bind M→R and cleanup R-detach→M-clear; compilation PASS, 22 checks PASS. Current ZIP SHA-256: `d5d857e5b78f7011c196b787da0b6d02175a9ba212e011c2aca4f9c8f74d840d`. See lock/API audit.


## 12. Shared-map lifecycle/callsite review — 2026-11-27

- `ItemManagerSaveBridge.beforeSave`: binds Hero/Companion then Persistence.capture. `afterLoad`: Persistence.restore, then party binding, Hero sync, Ground Loot binding.
- Serializer load method `a(II)V` is not synchronized; its actual thread context is not established.
- New Game sequentially calls ItemStatusManager reset then Registry reset, without nesting their monitors.
- Ground Loot reset uses Registry `clearOwnerType`; loot destruction uses `unbindItems`.
- Candidate bind contract: wrapper acquires M (`ItemStatusManager.class`) first, performs migration under M, then enters a Registry helper under R and binds; never R→M.
- Persistence capture/restore should protect shared state with M, and restore may then enter R (M→R). Diagnostics should snapshot manager and registry state separately, under their own locks, with no simultaneous R→M nesting.
- No production change. Thread context, weak map races, reset/restore interleavings and exact Smali/register implementation remain unverified.


## 13. Expanded ItemManager lock graph — Trace monitor cycle

Exact-source review found a three-lock cycle: M (ItemStatusManager)→T (ItemManagerTraceDiagnostic) from synchronized moveSlot/transferSlotIfMatches logging; T→R (ItemOwnerRegistry) because synchronized logSlot calls resolveOwner; R→M from synchronized Registry cleanup calling ItemStatusManager.clearOwner. This is a confirmed monitor graph cycle, but runtime deadlock has not been reproduced. Direct M↔R inversion also remains.

Additional state-lock domains: ItemOwnerMigration writes owners under its own class monitor; ItemManagerPersistence capture/restore reads/writes owners and nextInstanceId under Persistence monitor P; Trace logSlot reads owners under T. These do not protect canonical shared state with M.

New detailed audit: [expanded lock graph](audits/ITEMMANAGER_EXPANDED_LOCK_GRAPH_2026-11-27.md). Next: audit R→T callsites, complete M/R/T/P lock graph, test model with T/P, then propose implementation. No production Smali changes, DEX/APK/runtime testing.


## 14. Trace lock redesign candidate and broader monitor scan
A scan of synchronized classes in the mod package found ItemStatusManager, ItemOwnerRegistry, Persistence, Migration, VerifyDiagnostic, ContainerIdentitySeed, ItemManagerTraceDiagnostic, ForgeDebugLog, ForgeTooltipDiagnostic, ModRuntime and ModuleRegistry. In the ItemManager graph, no reverse cycle involving ContainerIdentitySeed/VerifyDiagnostic was identified in this pass.Candidate Trace refactor: make public logSlot a non-synchronized snapshot wrapper using canonical M→R discipline, gather physical slot data outside locks, then call a short synchronized Trace append helper that never resolves Owners or reads canonical maps. Avoid file/log I/O under M/R. This is design only; transaction callers may already hold M, so exact callsite boundaries and reentrancy need careful implementation.
Detailed report: [expanded lock graph](audits/ITEMMANAGER_EXPANDED_LOCK_GRAPH_2026-11-27.md). Production Smali remains unchanged.

## 15. Static monitor graph model — 2026-11-27
Python static graph test ZIP: `ItemManager_LockGraph_Model_2026-11-27.zip`; **12 checks PASS**. It confirms current monitor edges/cycle and candidate acyclic order. SHA-256: `a236c5be9c5af12a47bd25e22a7e84ae6d4acfe2fbfd9d898448e8d7dc361dbb`. Static only, no runtime simulation.
## Trace lock correction
A non-synchronized Trace wrapper does not itself release M when invoked from current synchronized ItemStatusManager callers. Narrow deadlock fix: canonical snapshot under M→R, then no T→R or live-map reads; logging/file I/O may still occur while caller M is held. Moving I/O outside M requires splitting transaction mutation and post-lock diagnostics, a broader change. Do not conflate cycle removal with lock-duration/performance improvement.
## Lifecycle reset and container seeding review
- New Game sequence is currently M reset → separate R reset → S seed-registry clear; caller is not synchronized, so the sequence is not atomic across the monitor domains. A concurrent bind/transaction interleaving is a potential race (not reproduced).
- Candidate: one reset helper acquires M→R and clears canonical ItemManager + Registry state atomically, then handles ContainerSeedRegistry under a documented order. Do not merely add M acquisition to the existing R reset without addressing the gap/repeated reset semantics.- `ContainerIdentitySeed.seed` currently holds S and calls R resolution then M instance-ID operations sequentially; it does not nest R→M, but under a standardized M→R policy should validate/seeding atomically or define stale-owner race handling.
- Detailed findings in expanded lock graph audit. No production change.


## 16. Migration / persistence interleaving audit — 2026-11-27

Exact source confirms migration moves nonconflicting ItemRecord references, but canonical slot-key conflicts always keep canonical record without comparing itemId/InstanceId or physical contents; legacy conflicting Record is discarded after logging. This is a review risk, not yet a bug claim.

Persistence restore holds P, not M, while clearing owners and rebuilding maps/counter. A deterministic model interleaving (restore clear → concurrent transaction writes owner map → restore puts same owner map) loses the concurrent write. Source-supported race window, not runtime reproduction. Capture also aliases Record.statuses HashMap rather than copying; save timing impact remains unverified.

Model ZIP: `ItemManager_Migration_Persistence_Interleaving_Model_2026-11-27.zip`; 24 tests PASS; SHA-256 `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`. Audit: [Migration/Persistence Interleavings](audits/ITEMMANAGER_MIGRATION_PERSISTENCE_INTERLEAVINGS_2026-11-27.md).

Next: serializer timing, legacy-owner provenance/physical evidence, and deterministic restore/bind/transaction/reset tests. No production Smali changes or APK/runtime tests.


## 17. Save timing and bind caller provenance — 2026-11-27

Serializer save path: `beforeSave` immediately precedes `Json.prettyPrint(SaveGameData)` and file write; capture is not queued. Capture aliases each Record.statuses HashMap, so concurrent mutation before/during prettyPrint remains a possible snapshot race (not observed). Load deserializes, performs level setup, then calls afterLoad synchronously in the inspected method; thread context unknown.

Bind caller audit (partial): Hero Player.y0 binds backpack and CharacterInventory to HERO:PLAYER; companion bridge binds equipment Inventory and bag to COMPANION:spawn_id; also NPCBagLootable constructor, Items.ekPurge, GrimoireCompanionGearV5, identity-transfer and reward paths. Legacy migration receives the physical Items/Inventory object and canonical OwnerToken. Full caller timing/physical evidence audit remains open.


## 18. Direct bind rebind semantics — additional risk

Direct bindItems does not guard owner-token mismatch. It migrates only records keyed by the physical object, not records keyed by the previous OwnerToken. If a bound object is rebound to a different canonical key, old-token records may remain orphaned and the object resolves to the new token. Current stable IDs are intended to prevent this; actual caller rebind not observed. Model added coverage, final **24 tests PASS**, ZIP SHA `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`. Detailed audit updated.


## 19. Physical reconciliation / seed audit — 2026-11-27

Capture physical decision matrix confirmed: stackable skip; active transaction bypasses physical filter; resolver -1 includes unverified; physical <=0 skips; physical itemId mismatch skips; match includes. Seed only correctly bound positive nonstackable equipment. Matching record preserves original object/InstanceId; missing or mismatched itemId creates/replaces record with next ID and does not merge old statuses. Physical audit diagnostic statuses: EMPTY_NO_RECORD, MISSING_IDENTITY_RECORD, ORPHAN_RECORD_EMPTY_SLOT, RECORD_ITEM_MISMATCH, INVALID_INSTANCE_ID, RECORD_MATCH.

Caller audit: Hero Player.y0 binds backpack and current CharacterInventory, clears the resolved inventory owner map, replaces CharacterInventory and resets state; this looks like a reset path but exact intent/call contexts remain to be reviewed. Companion bag and equipment are bound/seeding/audited through their lifecycle/UI bridges. Ground loot binds by stable owner id and unbinds on destruction. Map/world containers derive stable IDs and reject owner mismatch via bindIfNeeded, then seed. Hero transfer/reward/sale/lost-inventory paths bind operation-specific owners.

Model ZIP ItemManager_PhysicalReconciliation_Model_2026-11-27.zip; 29 tests PASS; SHA-256 14b4deba2d1d409f2d6153b08680cd596f1b65da041578bee9948e484d8b2361. Audit: [Physical Reconciliation](audits/ITEMMANAGER_PHYSICAL_RECONCILIATION_2026-11-27.md). No production changes or APK/runtime tests.


## 20. GroundLoot owner lifecycle audit — 2026-11-27

GroundLoot owner key: `CurrentLevel:Loot.uniqueID`. GameObject uniqueID is assigned by GameLevel.d(), which increments GameLevelData.lastID. GroundLoot binds on creation and level bind/load; level bind runs fallback identity seed. Destroy cleanup unbinds; level reset clears GROUND_LOOT owners. Merge binds both endpoints, transfers eligible identity, and marks source destroyed on complete merge; unbind is deferred to cleanup.

Model ZIP `ItemManager_GroundLoot_Lifecycle_Model_2026-11-27.zip`; **13 tests PASS**; SHA-256 `2f9b756159efd6d50fca190068243348e9459f033c2974428542033c15a63adc`. Save/load stability of inherited uniqueID and lastID is still unverified; do not assume owner-key stability across reconstruction. Detailed audit updated.


GroundLoot serializer follow-up: custom Json field cache walks inherited classes, uses declared fields, and excludes transient/static/synthetic; GameObject.uniqueID is protected but eligible, and GameLevelData.lastID public/eligible. Prototype/default-value omission and reconstruction order are still not checked against an actual save. GroundLoot save/load owner-key stability is therefore source-supported but not empirically confirmed.


## 21. ItemManager transfer primitive/caller audit — 2026-11-27

- Exact primitive policies mapped: strict `transferSlotIfMatches`, legacy unconditional `transferSlot`, validated cross-owner swap, overwrite-style `moveSlot`, and reference `swapSlots`.
- Caller contracts statically checked for Hero Grimoire empty-slot move/three-step swap, Companion bag swap, Hero Equip validated swap, Companion equipment/quickbar swaps, Hero Unequip, and GrimoireExchangeV5.
- Potential migration debt: direct legacy `transferSlot` does not validate source itemId and overwrites destination record. Both inspected production callers use first-free physical destination, but stale destination records can be silently overwritten. This is static risk, not reproduced runtime bug.
- Companion equipment/quickbar occupied-slot swaps use unvalidated record swaps; stale/mismatched records may follow the wrong physical item. Not reproduced.
- Python model: **15 tests PASS**. ZIP `ItemManager_TransferPolicy_Model_2026-11-27.zip`, SHA `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`.
- Details: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes, DEX/APK/runtime tests.
- Next: route-by-route matrix of strict transfer bridges, then direct swap caller reconciliation policy.


## 22. Strict bridge transfer failure-path audit — 2026-11-27

- Route-by-route static matrix completed for GroundLoot merge/pickup, Companion→Hero, Hero→Companion, Hero→container, container→Hero TAKE, TAKE ALL, and Lost Inventory recovery/overflow.
- Strong rollback/source gating found in merge, Hero→container, container→Hero TAKE, TAKE ALL, and recovery copy/overflow paths.
- Weak post-removal failure paths: Ground Loot pickup and Hero→Companion preserve source ItemRecord but leave destination physical item after failed identity transfer; Companion→Hero clears source record and also leaves destination physical item. These are static failure-edge risks, not reproduced runtime bugs.
- Detailed matrix and policy conclusion: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md).
- No production edits or APK/runtime tests. Next: direct swap/equipment caller validation matrix and decide route-specific failure actions for Java Core adapters.


## 23. Companion direct swap validation audit — 2026-11-27

- Static caller review completed for Companion bag movement, equip/equip-at-slot, quickbar equip, unequip and drag-unequip.
- Physical source/target validation exists, and empty equipment/bag destinations explicitly clear orphan records. Occupied Companion equipment/quickbar and bag swaps use pure Record-reference swaps without comparing Record.itemId to the physical pre-state. Stale records can therefore move incorrectly; risk not reproduced.
- Hero Equip's validated cross-owner swap is stricter. Candidate Java Core contract: structured validated swap with expected itemIds, including expected-empty clearing policy.
- Detailed audit: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production edits/runtime tests.


## 24. ItemRecord clear/removal caller audit — 2026-11-27

- Direct `clearSlot` cleanup paths classified: identity-ineligible item cleanup, exact Hero backpack/equipment pre-removal hooks, post-removal Shop Sale, Ground Loot merge source/destination rollback, transfer bridge source/destination cleanup, Lost Inventory old-owner bulk cleanup and reconciliation.
- Most cleanup is exact-slot and physically conditioned or lifecycle-discard cleanup. Hero backpack/equipment removal hooks clear before the vanilla mutation but statically mirror its first-match/backpack-first field order; no rollback is present if original removal fails.
- `ItemTransferEngine.clearSlot` has no discovered production callsite.
- Details: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes/runtime tests.


## 25. Ground Drop strict identity transfer audit — 2026-11-27

- Drop identity route traced statically: source capture → Loot creation/owner bind → identity transfer into new Loot → fallback seed → original source removal → finish diagnostic.
- If strict transfer fails, the new Ground Loot item is not rolled back; source physical item is removed afterward. Source Record remains stale until reconciliation/cleanup, and fallback seed may create/reconcile destination identity. Failure outcome is not runtime-reproduced.
- Add Ground Drop to route-specific failure policy review. Details: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production edits/runtime tests.


## 26. Java Core structured-result contract review — 2026-11-27

- Verified IMJ8 v2 prototype recompiled/reran: **307 checks PASS**, JDK21 `javac -Xlint:all`; ZIP CRC PASS. Structured Move/Swap results and strict partial-swap no-commit policy confirmed.
- Migration mapping reviewed: Core commit result must remain separate from bridge physical rollback/reconciliation policy. Existing production validated-swap mismatch semantics differ from IMJ8 strict partial-preservation; empty-slot stale cleanup and mismatch policy must be explicitly decided before integration.
- Proposed adapter boundary documented in [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No DEX/Smali/APK/runtime integration.


## 27. Lost Inventory copy identity-failure risk — 2026-11-27

- Exact Player.F0() caller re-opened. It ignores boolean returns from backpack/equipment copy helpers, then replaces Hero backpack/inventory and clears old source maps.
- In tracked non-stackable identity-transfer failure, helper rolls back destination physical copy, clears source records and returns false; caller has no fallback retry. The old physical source is discarded when inventory is replaced. Static risk: item may be lost from Lost Inventory if transfer failure occurs. No runtime reproduction.
- No-slot and untracked/stale-source branches physically add items; risk is isolated to the strict-transfer failure branch.
- Detailed audit and candidate recovery behavior: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production edits/runtime tests.


## 28. Transfer policy model update — Lost Inventory copy failure — 2026-11-27

- Python transfer-policy model expanded to **15 tests PASS**. It now explicitly models the current Lost Inventory copy identity-failure path (physical destination rollback, false return, source lifecycle replacement) and candidate retain-untracked fallback.
- ZIP `ItemManager_TransferPolicy_Model_2026-11-27.zip`, SHA `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`; ZIP integrity PASS.
- This is a policy model only, not a game reproduction. No production changes or runtime tests.


## 29. ItemManager Owner Binding/rebind audit — 2026-11-27

- Exact source Registry semantics verified: `bindItems` migrates RAW records to the requested canonical OwnerToken, then unconditionally overwrites the object binding. Existing canonical records under a previous token are not migrated. Rebind can orphan old records; no production caller demonstrably changes a live object owner in this audit.
- Caller families reviewed: Hero, Companion, map/world containers, Ground Loot, Lost Inventory, Hero purge, New Game lifecycle. Map/world containers have explicit mismatch guard. Ground Loot unbinds on destroy. Lost Inventory helper avoids rebinding already canonical objects.
- Owner Binding Python model: **12 tests PASS**, ZIP integrity PASS, SHA `ec9103df5bf0d2dfb661de7a945f6b95274d5c8c21e80392d341f5e0e0ee6c8a`. Model-only.
- Details: [Owner Binding and Rebind Audit](audits/ITEMMANAGER_OWNER_BINDING_REBIND_2026-11-27.md). No production changes/runtime tests.


## 30. ItemManager legacy-save load stale-state risk — 2026-11-27

- Serializer load replaces global GameData, completes game/level load, then ItemManagerSaveBridge.afterLoad calls restore before binding Party/Hero/Ground Loot.
- Exact restore(null) and unknown-version branches return without clearing ItemStatusManager owners or resetting nextInstanceId. Valid v1 restore does clear/reconstruct state.
- Static risk: loading a legacy save after a modded save in the same process can retain previous canonical records. Same owner/slot/itemId may reuse old InstanceId/statuses; previous companions may remain in static owners. Runtime reproduction not performed.
- Python model: **10 PASS**, ZIP integrity PASS, SHA `2a6e6a8cb6cae5025bb46ec9bf2ea5f9f661894c539bb857fd6af4c8560ae8f3`. Detailed audit: [Legacy Load Stale State](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md). No production edits/runtime tests.


## 31. ItemManager save snapshot lifecycle follow-up — 2026-11-27

- Save path exact order: SaveGameData construction/field assignment → beforeSave (Hero sync, Party bind, capture, itemManagerData assignment) → Json.prettyPrint. Load path: restore snapshot → bind Party → Hero sync → Ground Loot level bind.
- Capture stores live statuses HashMap references. Synchronous Serializer prettyPrint immediately follows capture and no intervening ItemManager mutation call was found; concurrent mutation remains unverified, not a demonstrated defect.
- Added to [Legacy Load Stale State Audit](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md). No production edits/runtime tests.


## 32. ItemManager Lifecycle State Matrix — 2026-11-27

- Exact Save/Load/New Game order reviewed. Valid restore clears/rebuilds canonical owners and counter but retains Registry token cache/object bindings. Null/legacy and unknown-version restore preserve owners and counter while clearing seed cache.
- New Game performs separate M, R, S resets, then Hero sync, then GameLevelData.k() GroundLoot reset. Static interleaving between M reset and R reset can leave a record after bindings are cleared; no runtime concurrency reproduction.
- Valid restore can retain weak bindings from old physical objects; stable OwnerToken cache is reused. Potential stale old-object access to newly restored owner records if old objects remain reachable; no runtime reproduction.
- Lifecycle model: **12 PASS**, ZIP integrity PASS, SHA `8cd83b5af32aafdd373923e2bf182634e1e95f1141cc1d1c244e386682cefad`.
- Detailed audit: [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/runtime tests.


## 33. Same-process save-slot load caller confirmation — 2026-11-27

- Serializer load has multiple UI callers: main Load menu callback, confirmation dialog callback, and Save/Load UI direct branches. Inspected caller branches do not reset ItemStatusManager/Registry before load.
- Same-process loading a legacy/null ItemManagerData save after modded ItemManager state is populated is therefore source-supported by UI flow. Conditional stale record reuse remains static/unreproduced.
- Caller note added to [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/runtime tests.


## 34. Ground Loot and location reset lifecycle follow-up — 2026-11-27

Exact source re-opened in `EK ENB 3.0_src(5).zip` (SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`):

- `GroundLootBridge.resetAll()` delegates to `ItemOwnerRegistry.clearOwnerType("GROUND_LOOT")`. That method clears matching canonical ItemStatusManager owner records, Registry token entries and all weak object bindings of the type; other owner types remain intact.
- `GameLevelData.C()` resets Ground Loot identity then sets level-local `lastID=1`. Callers: GameLevel initialization and map respawn.
- `GameLevelData.k()` resets Ground Loot before clearing level entity/container lists. It is called by New Game and level reset/cleanup paths. It does not reset `lastID` or global `nextInstanceId`.
- New Game performs M→R→S resets separately, then later invokes `k()`; the latter Ground Loot cleanup is redundant after the full Registry reset but preserves level lifecycle behavior.
- Ground Loot ID reuse after reset is protected by owner-type cleanup: rebinding the reused key creates a new token with no previous record.

Model archive: `ItemManager_LifecycleReset_Model_2026-11-27.zip`, SHA `108a087e53a6f671d65cecc9a3eaa8025bc949958403aaa578212d58713717cc`; ZIP integrity PASS; **13 checks PASS**. Model only, no Android runtime reproduction.

Detailed audit: [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production patch, DEX conversion, APK build or runtime test.

**Next:** continue auditing object lifecycle boundaries (NPC/companion replacement and container recreation), then finalize a lifecycle reset contract for Java Core. Do not implement a combined reset until the R→M lock inversion is resolved.


## 35. Companion owner object lifecycle follow-up — 2026-11-27

- `Party.a(NPC)` rejects duplicate roster entries by `spawn_id`; a newly appended NPC is bound to ItemManager. Duplicate-ID candidate is not appended/bound.
- `CompanionOwnerBindingBridge.bindNpc` binds existing inventory and bag only; `bindParty` rebinds current roster during save/load preparation.
- `NPC.bag()` lazily creates an Items object. `NPCBagLootable` constructor binds and seeds the actual bag under COMPANION:<spawn_id>. Companion Grimoire `buildBag` binds before physical audit/slot traversal. Quickbar use binds the resolved live companion before use; `setSlotIndex` relies on its Grimoire UI caller path having already bound the bag.
- Party source review found add/lookup/active-companion operations, no direct companion-list removal operation. Removal outside Party was not exhaustively ruled out. No live rebind or bag replacement path demonstrated.
- Old object weak bindings can coexist with replacement objects sharing spawn_id; physical companion resolver searches the live Party roster. No runtime stale-object scenario reproduced.
- Details appended to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). Static-only, no production edits/build/runtime tests.


## 36. Lifecycle lock contract refinement — 2026-11-27

- Newly re-opened exact `ContainerIdentitySeed.seed`: static synchronized on S and holds S while calling Registry resolveOwner (R), then Manager getInstanceId (M). R and M are sequential, but S spans both. `clearSeeded` also uses S.- Therefore combined reset M→R→S would create S→M/M→S inversion if seed remains unchanged. Candidate contract refined: canonical M first; Registry M→R; seed M→R/state seeding then brief S cache bookkeeping; never S→M/R. Trace, Persistence and Migration must not hold independent monitors over canonical-state operations.
- Lock graph model: `ItemManager_LifecycleLockContract_Model_2026-11-27.zip`, SHA `82e758692d0f205d45f7ddf428d911746851ff7c9d4a35c3d31346bfc5732d46`; integrity PASS, **12 checks PASS**. Graph-only model, not runtime proof.
- Details: [Exact lock/API audit](audits/ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md) and [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes.
**Next:** model the combined M/R/S reset and seed-once behavior together with two-phase Registry cleanup before proposing code.

## 37. Main-menu transition ItemManager reset gap — 2026-11-27
- MainMenuScreen show calls `GameLevelData.E()` then `GameData.N()`. These clear static game/level pointers but do not call ItemStatusManager reset, Registry reset, GroundLoot reset or ContainerSeed clear. Scan of the MainMenuScreen class found no direct ItemManager reset references.
- Canonical ItemStatusManager records/counter, Registry OwnerToken cache and seed cache therefore survive until another lifecycle path resets/restores them. Weak physical object bindings may GC; canonical owner records/tokens do not automatically disappear with the physical objects.
- Main-menu Load is a source-supported same-process path. Valid ItemManager v1 restore clears/rebuilds canonical state; New Game resets; legacy/null/unknown restore leaves prior canonical state, strengthening the previously identified conditional stale-state reuse risk.- Exact detail appended to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). Static-only; no runtime stale reuse reproduced, no production changes.

## 38. Candidate clean ItemManager state before every Load — 2026-11-27

- Proposed policy: before any ItemManagerData version/null branch, clear canonical records/counter, Registry OwnerToken cache/object bindings and ContainerSeed cache. Valid current-version snapshot then rebuilds state/counter; null/legacy and unknown leave clean baseline rather than prior static data.- Main Menu transition does not reset ItemManager; Load UI is same-process, so legacy/null contamination is reachable by source-supported UI flow.
- Candidate policy model: `ItemManager_LoadResetPolicy_Model_2026-11-27.zip`, SHA `22a902d723284c83da94f9df566091857cf7d75bae880713b01c08e16681846d`; ZIP PASS, **17 checks PASS**.
- Residual: retained old physical object can be passed to direct bind after reset and rebind to the same stable owner key/current token; generation rejection is not present. Reset-only policy is not a complete stale-object guard. Static model only; no runtime reproduction or production change.- Details: [Legacy Load audit](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md) and [Lifecycle Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md).

## 39. Owner-specific stale-object binding coverage — 2026-11-27

- Binding guard matrix added to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md): Hero/Companion/MapContainer/WorldContainer/GroundLoot/Lost Inventory stable-key paths and whether current-object membership is checked.- Ground Loot risk: `ownerId` derives current CurrentLevel + old Loot.uniqueID. `GameLevelData.C()` clears Ground Loot owner type and resets level-local ID to 1. `bindLoot` has no current-loot-list membership check. A retained old Loot passed after reset could share token with a new Loot using a reused ID; physical resolution is generic Registry lookup. Conditional static risk; no runtime reproduction.
- Normal inspected callers bind after current-list insertion, current-level bind, or current destination transfer/merge. No stale old Loot caller demonstrated.
- Candidate guard: owner-specific live membership validation at bridge boundaries, not generic Registry; validate Hero current GameData, Companion current roster, map/world current containers, Ground Loot current list, Lost Inventory current fields/captured recovery objects.- No production changes/build/runtime tests.


## 40. Ground Loot stale-binding collision model — 2026-11-27

- Model ZIP: `ItemManager_GroundLootStaleBind_Model_2026-11-27.zip`, SHA `01962de980725f94058926d71ec40627cc20a8cfdad48d0d8e6d8667d54bf2ac`; ZIP PASS; **8 checks PASS**.
- Simulates Ground Loot owner key `CurrentLevel:uniqueID`, `GameLevelData.C()` owner cleanup + lastID reset, then new Loot and conditional stale old Loot binding. Both physical objects can share token; generic Registry bound-object resolution can be ambiguous. Current-list membership guard rejects stale object in model.
- No source callsite passing old Loot after reset was demonstrated. Conditional static risk, not runtime reproduced. Details in [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md).


## 41. Live-membership validator API availability — 2026-11-27

- Exact existing read-only APIs: `GameData.O()` current global GameData; `Party.b(String)` NPC by spawn_id; `GameLevelData.r()` current MapContainer list; `GameLevelData.t()` current Loot list. These can validate object identity without creating state.
- `GameData.d(String)` WorldContainer is lookup-or-create and creates/inserts on miss. It is not a safe validator. The backing `worldContainers` list is private; a read-only helper is needed for stale-object validation.
- Lost Inventory current fields are `GameData.lostBackpack` and `lostEquipment`; recovery bridges capture old objects, so guard must allow explicitly captured recovery transaction objects.
- Detailed API matrix appended to [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/runtime tests.


## 42. Integrated lifecycle coordinator candidate model — 2026-11-27

- Model ZIP: `ItemManager_LifecycleCoordinator_Model_2026-11-27.zip`, SHA `cb49dfddc7ee6bb27a1b3410149e67ce135e89ef417b3b9d92ad60513ab439b0`; ZIP PASS; **24 checks PASS**.
- Combines candidate M-first reset, clean load/New Game baseline, generation/token freshness, owner-specific live membership validation, Map/World/Companion seed semantics, Ground Loot reset/ID reuse, stackable skip and shared-owner cleanup.
- Model assumes bridges supply current-membership evidence; WorldContainer requires a read-only helper. Does not model Java monitor/Android scheduling, WeakHashMap, DEX/Smali or runtime.
- Details in [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes.


## 43. Java-to-DEX integration readiness — 2026-11-27

- Current source already has Java-backed helpers under `smali_classes2`: ForgeUpgradeState/ItemStatusAccess/ForgeItemStatusAdapter and ItemManager Move/Clear/Swap adapters; root Smali calls them. Cross-dex integration precedent is source-confirmed.
- Verified IMJ8 v2 ZIP `ItemManager_TransactionCore_IMJ8_Prototype_v2_SwapSafety_verified.zip`, SHA `b9088ba31dec1b8bbffc1706ac96e48d174177ad35c469a054748ff5655079fa`; compile/lint PASS with compile-only stub; **307 checks PASS**, including 250 deterministic swap scenarios. Stub must not enter APK.
- Container has JDK21 but no D8/DX/Smali/Baksmali/Apktool. Java-to-DEX/disassembly cannot be performed here. Exact user toolchain used for existing Forge port is not documented/recovered.
- Production integration remains deferred until lifecycle M-first contract, clean Load reset, owner membership guards, cleanup/seed races and swap semantics are accepted.
- Details: [Java-to-DEX readiness audit](audits/ITEMMANAGER_JAVA_TO_DEX_READINESS_2026-11-27.md). No production changes/build/runtime tests.


## 44. Cold-start package generated — 2026-11-27

- Local handoff archive: `ItemManager_ColdStart_2026-11-27.zip`, SHA-256 `2073ee73e93ff9105c2febbb9c9908ec9fa57f28ff8f1fee045d36a7d4472bba`; ZIP integrity PASS; 5.6 MB.
- Contains README_START, exact current source archive, verified IMJ8 v2 prototype, and the lifecycle/lock/legacy-load/owner-binding/physical-reconciliation/transfer policy model archives needed to resume without relying on this dialogue.
- It is a research handoff archive, not a production patch. No APK or proprietary game assets beyond the user-supplied Smali source archive.



## 45. Lifecycle lock contract + concurrency model — 2026-11-27

- Exact-source lock/API contract audit created: [Lifecycle Lock Contract](audits/ITEMMANAGER_LIFECYCLE_LOCK_CONTRACT_2026-11-27.md). It maps M/R/T/Mi/P/S monitors, source-supported cycles, proposed M-first order, cleanup detachment, seed/cache synchronization, persistence, reset and owner-membership requirements.
- New model ZIP: `ItemManager_LifecycleConcurrency_Model_2026-11-27.zip`; SHA-256 `ae5e7eea73263ec2aaf89b937c01718cb8eb866b222f2c9b3baf7cbd3febac28`; ZIP integrity PASS.
- Java compile/lint PASS. **28 deterministic assertions PASS**; 6-worker stress ran 3,000 operations plus invariant PASS. Delayed cleanup race confirmed old-token cleanup does not erase new same-key token. Repeated five runs PASS.
- Model only. No production code, DEX/APK build or runtime testing.
- Next: map exact production caller families to the candidate coordinator/owner-validation contract; identify hooks that can enforce membership without rejecting valid creation/load/transfer paths; then prepare implementation files only after this matrix is complete.


## Refreshed cold-start package — 2026-11-27

- Archive rebuilt to include lifecycle lock/concurrency model and updated README_START.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`.
- ZIP integrity PASS.



## 46. Owner membership caller matrix — 2026-11-27

- Exact source caller-family matrix created: [Owner Membership Caller Matrix](audits/ITEMMANAGER_OWNER_MEMBERSHIP_CALLER_MATRIX_2026-11-27.md), covering Hero, Companion, MapContainer, WorldContainer, GroundLoot and Lost Inventory direct bindings/transaction callers.
- Newly important Ground Loot exception: `GameLevelData.D()` constructs a fresh merge destination Loot and merges source loots through `GroundLootBridge.mergeSlot` before destination is inserted into current `loots`. A current-list guard would reject it. `GameObject` constructor allocates uniqueID before insertion. Proposed explicit constructor-scoped fresh-destination binding exception; ordinary binding remains current-list validated. Cleanup/unbind must not require list membership.
- Owner membership model: `ItemManager_OwnerMembershipGuard_Model_2026-11-27.zip`, SHA `b7a8022a64b507f9f3cc41fb6a25dd76fd0965c40607db63146f41164acb8797`, integrity PASS, **32 deterministic checks PASS**.
- No production edits/build/runtime tests. Next: decide bridge API shape, then draft patch plan with exact callsite hooks and regressions.


## Cold-start package refreshed with owner-membership model — 2026-11-27

- Added `ItemManager_OwnerMembershipGuard_Model_2026-11-27.zip` (32 checks) and refreshed lifecycle concurrency model archive.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.



## 47. Lifecycle/owner bridge implementation plan — 2026-11-27

- Plan created: [Lifecycle Bridge Implementation Plan](audits/ITEMMANAGER_LIFECYCLE_BRIDGE_IMPLEMENTATION_PLAN_2026-11-27.md). It stages lock contract, Registry cleanup/migration, lifecycle coordinator, owner-specific validators, exact caller groups, snapshot/load semantics and regression tests.
- Notable owner-validation APIs needed: safe current GameData identity check (avoid lazy getter side effect); current Party identity lookup; MapContainer and GroundLoot list identity; read-only WorldContainer membership helper; bounded Lost Inventory capture context.
- Ground Loot merge constructor remains an explicit exception: freshly constructed destination has uniqueID before insertion and merges current-list sources before list insertion. Ordinary bind must still require current list; cleanup is membership-exempt.
- No production changes. Next: hook-by-hook patch checklist with exact methods and guard contracts, then decide targeted read-only helpers in GameData/GameLevelData.


## Cold-start archive refreshed with offline docs — 2026-11-27

- Added offline copies of the Lifecycle Bridge Implementation Plan and Owner Membership Caller Matrix.
- Archive SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; ZIP integrity PASS.



## 48. Exact lifecycle patch hook checklist — 2026-11-27

- Created [Lifecycle Patch Hook Checklist](audits/ITEMMANAGER_LIFECYCLE_PATCH_HOOK_CHECKLIST_2026-11-27.md): exact current methods for reset/load/save, Registry cleanup, Migration, Seed, Trace, owner binding and transfer families.
- Hook order verified for New Game: GameData resets M/R/S separately, then constructs current Hero and later calls GameLevelData.k() Ground Loot cleanup. Keep latter semantics; coordinator reset can make it idempotent but do not remove without caller review.
- Load: Serializer installs loaded GameData/Level, then afterLoad restores ItemManager and binds Party/Hero/GroundLoot. Candidate clean reset belongs inside restore before version branch; separate pre-JSON reset is not needed and could discard save state.
- Next: turn checklist into patch sequence, starting with lock-safe Registry cleanup and lifecycle coordinator. No production edits/build/runtime tests.


## Cold-start archive refreshed with lock contract and hook checklist — 2026-11-27

- Added offline copies of exact-source Lifecycle Lock Contract and Patch Hook Checklist.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.



## 49. Atomic implementation bundle sequence — 2026-11-27

- Created [Implementation Bundle Sequence](audits/ITEMMANAGER_IMPLEMENTATION_BUNDLE_SEQUENCE_2026-11-27.md): Bundle A lock-safe canonical foundation (all-or-nothing); Bundle B clean lifecycle boundary; Bundle C owner membership validators; Bundle D IMJ8 Core integration after A–C and Swap semantics.
- Bundle A cannot be partially deployed because Registry, Migration, Seed, Persistence and Trace lock domains interact. Diagnostics reading canonical state also require snapshot review.
- Bundle D is blocked by missing D8/DX/Smali/Baksmali/Apktool in this environment. No production changes/build/runtime tests.


## Cold-start package refreshed with implementation bundle sequence — 2026-11-27

- Added offline bundle sequence document (A–D, all-or-nothing lock foundation and toolchain gate).
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.



## 50. Canonical diagnostic reader audit — 2026-11-27

- New audit: [Canonical Diagnostic Readers](audits/ITEMMANAGER_CANONICAL_DIAGNOSTIC_READERS_2026-11-27.md). Direct readers enumerated: Persistence, Migration, LifecycleDiagnostic, MigrationDiagnostic, TraceDiagnostic, classes2 Move/Swap adapters and ForgeTooltipDiagnostic.
- New precise issue: `ItemManagerLifecycleDiagnostic.dump` is unsynchronized and reads nextInstanceId, Registry maps, canonical owners/records/statuses and physical Items; callers include Main Menu, LoadGame and restore. It can observe mixed state or race map iteration.
- `ItemOwnerMigrationDiagnostic.dump` runs under Mi but Mi does not protect canonical Manager writers. `Trace.logSlot` holds T while resolving Registry; called from synchronized and non-synchronized paths. Move/Swap adapters are safe under current synchronized Manager callers.
- Candidate: deep detached canonical snapshot under M; Registry snapshot M→R; physical evidence after locks; diagnostic logging/file I/O after release. No production changes/build/runtime tests.


## Cold-start archive refreshed with diagnostic reader audit — 2026-11-27

- Added offline canonical diagnostic reader audit.
- ZIP SHA-256: `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.


## 51. Bundle A exact lock patch design — 2026-11-27

- New audit: `audits/ITEMMANAGER_BUNDLE_A_EXACT_LOCK_PATCH_DESIGN_2026-11-27.md`.
- File-by-file design: Registry bind under M→R; two-phase exact-token cleanup; Migration under M without Mi; seed cache under M; Persistence detached capture/deep-copy statuses and clean baseline restore; Trace no T→R; diagnostic snapshots/logging after lock release.
- Bundle A acceptance gates enumerated. No production changes/build/runtime tests. Partial Bundle A is explicitly unsafe.
- GitHub commits: audit `0bd3b1c33f1beecae8914d8916cdecd161db5d03`, audit index `5ff307f5ce613491966b625e25ca2e8e915651c8`, status `903f39d047f81dce5efa872f2e574455c4270135`.


## 53. Bundle A facade/monitor mechanics — 2026-11-27

- Exact source baseline re-inspected: `EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
- New audit `audits/ITEMMANAGER_BUNDLE_A_FACADE_MONITOR_MECHANICS_2026-11-27.md` documents practical Manager facade strategy, exact public descriptors and caller counts: Registry bindItems 26, migration 1, persistence capture/restore 1 each, seed 3, trace logSlot 86.
- Candidate Manager synchronized facade establishes M→R without hand-written monitor-enter/exit. Registry internals bind/detach only; migration under M after R release. Persistence and Seed use M wrappers. Trace snapshot under M then output after all locks.
- No production Smali changes/build/runtime tests. Bundle A still atomic.


## 54. Cleanup API semantics correction — 2026-11-27

- Exact source/caller re-read corrected Bundle A cleanup plan. `clearOwner` removes owner map + canonical records but preserves `Items→OwnerToken` bindings; LostInventory onLoseBegin retains old Items references after calling it.
- `unbindItems` removes only requested binding; canonical records and owner map are removed only if no other binding to exact Token remains. `clearOwnerType` clears owner-map tokens of the type and removes all matching-type bindings, including binding tokens absent from owners map.
- New audit `audits/ITEMMANAGER_CLEANUP_SOURCE_SEMANTICS_CORRECTION_2026-11-27.md`. Do not unify cleanup APIs into one identical detach behavior. Source-derived correction; no production patch/build/runtime test.


## 55. Cleanup semantics model — 2026-11-27

- Model archive: `ItemManager_CleanupSemantics_Model_2026-11-27.zip`; SHA-256 `fba3d015e77ef33ba2d9ad3a02fd430180d0c55868def1b7c266587bb06d98ee`; ZIP integrity PASS; 43 deterministic checks PASS.
- Tested source-preserving semantics: clearOwner leaves Items bindings; shared unbind preserves canonical state; last unbind clears exact owner; clearOwnerType clears canonical owner-map tokens and detaches all type bindings; delayed old token cleanup preserves fresh same-key owner.
- Model only. No production Smali/build/runtime tests.


## 56. TraceDiagnostic concurrency audit — 2026-11-27

- Audit `audits/ITEMMANAGER_TRACE_DIAGNOSTIC_CONCURRENCY_2026-11-27.md`: Trace uses global active operation state; synchronized but not thread-owned, so concurrent operations could be misgrouped. Actual parallel caller behavior unproven.
- `logSlot` holds T while resolving Registry and reading canonical/physical state, then performs file output; `snapshotItems` loops 20 slots; writer is unsynchronized. Candidate detached snapshot/state-only T and output after lock release.
- No production changes/build/runtime tests.

## 57. ForgeTooltipDiagnostic caller verification — 2026-11-27

- Exact descriptor scan: zero direct current-baseline callsites for `ForgeTooltipDiagnostic.logSelection`. Method internally has F→R/M access but is dormant; not an active source-supported lock edge. Low-priority diagnostic review.

## 58. Direct canonical reader caller verification — 2026-11-27

- Source-wide scan: 19 methods reference canonical owners; 6 reference nextInstanceId. External readers are Persistence, Migration, LifecycleDiagnostic, MigrationDiagnostic, TraceDiagnostic, and classes2 Move/Swap adapters.- `getRecord` has 9 callers, all synchronized ItemStatusManager methods. Move/Swap adapters each have one callsite from synchronized Manager transaction methods; already under M. No extra adapter lock injection planned.


## 59. Diagnostic I/O lock scope — 2026-11-27
- VerifyDiagnostic.probe runs under Registry R in bindItems; one-time reflection + file logging. Candidate move outside M/R.
- Source scan: ItemStatusManager 12 synchronized methods log, Registry 4, Seed 1, Persistence 2, Trace 4. Bundle A focuses lock inversion/live canonical traversal; boundary marker I/O under M may remain as temporary latency risk, not lock-order edge.

## 60. Bundle A facade API map — 2026-11-27

- New audit `audits/ITEMMANAGER_BUNDLE_A_FACADE_API_MAP_2026-11-27.md`: proposed static synchronized Manager facade methods and Registry internal locked API; preserves existing public descriptors. Cleanup semantics correction incorporated. New Game atomicity remains Bundle B. Design-only.
## ItemManager Bundle A facade caller review — 2026-11-27

- Exact caller scan against `EK ENB 3.0_src(5).zip` (SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`): direct `bindItems`, `clearOwner`, `unbindItems`, `clearOwnerType` callsites have no synchronized declaration and no explicit `monitor-enter` before these API calls. Runtime thread context remains unknown.- Reentrant API paths reviewed: bind/migration; clearOwner preserving Items binding; shared-token unbind; clearOwnerType including orphan bindings; reset.
- Deterministic model ZIP: `ItemManager_BundleA_Facade_Model_2026-11-27.zip`, SHA `4c1c70e33cdff41ba5adaffb1dd4feba6566b5d6ca5e1447f1d85c191e7f0ff5`; ZIP PASS; `PASS checks=21`. Model only.
- Audit: [Facade Caller Review](audits/ITEMMANAGER_BUNDLE_A_FACADE_CALLER_REVIEW_V2_2026-11-27.md). Proposed order refined: Manager M facade first; Registry internal methods R-only and return detached data; Migration/Seed canonical work under M; Persistence canonical capture/restore under M; Trace/diagnostics snapshot then output.
- No production Smali changes, DEX/APK build, or runtime test.
## ItemManager Bundle A register budget and diagnostic scope — 2026-11-27
- Source-derived inventory of existing locals/method sizes and proposed facade register budgets: [Register Budget Review](audits/ITEMMANAGER_BUNDLE_A_REGISTER_BUDGET_REVIEW_2026-11-27.md). Budgets are planning estimates, not assembled code.- Bind path scope refined: current bind runs Verify probe, owner resolution, Migration diagnostics and binding insertion under R; candidate M facade enters, R binds, R releases, M-only migration then detached diagnostics after M release.
- Register rules: invoke >5 words requires `/range` or smaller descriptor; high literals not `const/4`; preserve p-register values; wide pairs counted; Python verify descriptors/labels/branches/registers.
- Design only. No production changes, Smali assembly, DEX/APK build or runtime tests.
## ItemManager Bundle A exception/commit-order review — 2026-11-27

- Exact source ordering preserved in facade design: bind migration before Items binding install; clearOwner canonical clear before owner-key removal and preserves bindings; unbind detaches requested binding before last-token clear; clearOwnerType clears canonical and removes owner key per token, then detaches all type bindings including orphan tokens.
- Injected-failure model: `ItemManager_BundleA_ExceptionSemantics_Model_2026-11-27.zip`, SHA `e7bca8972859bda37602fa8d5a6df9eee0828d692d97d894323b311868190944`; ZIP PASS; `PASS checks=9`. Abstract model only.- Audit: [Exception Semantics Review](audits/ITEMMANAGER_BUNDLE_A_EXCEPTION_SEMANTICS_REVIEW_2026-11-27.md). Bulk detach before canonical clear would change exception/failure states and is rejected.
- No production changes, Smali assembly, DEX/APK build or runtime test.

## ItemManager bindItems return contract — 2026-11-27

- 26 direct callsites; five consume OwnerToken/null return and 21 ignore it. Consuming callsites: GrimoireGearV5.refresh, ShopSaleItemRecordBridge.removeSoldItem, ContainerToHeroTransferBridge.begin, TakeAllIdentityTransfer.onBackpackNewSlot, RewardItemIdentityBridge.onRewardAdded.
- Public descriptor, exact returned token and null gating are mandatory; all 26 callsites must remain valid after facade conversion. See [Facade Caller Review](audits/ITEMMANAGER_BUNDLE_A_FACADE_CALLER_REVIEW_V2_2026-11-27.md).
- No production changes/build/runtime tests.

## ItemManager Bundle A Facade Implementation Blueprint #1 — 2026-11-27

- Added source-specific implementation blueprint: [Facade Implementation Blueprint #1](audits/ITEMMANAGER_BUNDLE_A_FACADE_IMPLEMENTATION_BLUEPRINT_1_2026-11-27.md).
- Public Registry methods become unsynchronized forwarding wrappers; Manager M facade owns orchestration. Registry internal methods are R-only and never call Manager while R is held.
- Bind order is mandatory: resolve under R → release R → migrate under M → install Items binding under R. This preserves failure behavior and token/null return contract.
- Cleanup order is source-semantics preserving: clearOwner canonical clear before exact-key removal while retaining bindings; unbind detaches requested binding before shared-token test and last-token clear; clearOwnerType clears/removes per token, then detaches all type bindings including orphan tokens.
- Migration canonical mutation is M-only; Seed uses M→S; Persistence canonical capture/restore moves to M; Trace snapshots canonical data before short T state access and writes outside locks.
- Verify probe/reflection, migration dumps, canonical diagnostics and Trace output move outside M/R/T where feasible. Existing public descriptors preserved.
- Acceptance gate: Python source checker for descriptors/registers/invoke words/labels/branches/wide pairs; user Apktool build; then runtime tests. No production changes/build/runtime tests yet.

## ItemManager Bundle A public read facade correction — 2026-11-27

- Exact source caller scan: `getOwner` 2 calls; `resolveOwner` 26; `findBoundObject` 1.
- Two-phase cleanup creates observable intermediate states for R-only readers. Public read APIs must also route M-first: proposed Manager `getRegistryOwner`, `resolveRegistryOwner`, `findRegistryBoundObject` facades. Registry public read descriptors remain but become unsynchronized forwarding wrappers; internals remain R-only.
- Model: `ItemManager_BundleA_ReadFacade_Model_2026-11-27.zip`, SHA-256 `0f4b8e66c2e6b0a933e8aa467e82b9b9709d0c3f92596702aa14f340d962ea13`; ZIP PASS; `PASS checks=14`. Model-only.
- Dormant caveat: ForgeTooltipDiagnostic has zero direct callsites but is synchronized and will create a potential F→M edge if activated; redesign its broad monitor before adding a caller. Trace is planned non-synchronized before M reads.
- Audit: [Public Read Facade Audit](audits/ITEMMANAGER_BUNDLE_A_PUBLIC_READ_FACADE_AUDIT_2026-11-27.md). No production changes/build/runtime tests.

## Public Registry read facade semantics correction — 2026-11-27

- `getOwner(String,String)` is lookup-or-create, not a pure read. M-first facade must preserve stable OwnerToken creation/reuse. The read facade model includes this identity assertion; current result `PASS checks=14`.

## ItemManager Bundle A Trace detached snapshot API — 2026-11-27

- Exact `logSlot` field schema documented: operation ID/stage/time, owner identity/type/id or RAW/NULL, object identity/class, slot/caller physical ID, bag physical ID/units, canonical record itemId/instanceId or NONE.
- Proposed Manager detached snapshot under M→R; no live token/Items/ItemRecord/status refs. Short T-only operation-state snapshot, physical read/format/output after locks. `logSlot` non-synchronized.
- Remaining caveat: caller may already hold M across diagnostic output; this does not remove caller's lock. Global Trace operation grouping remains not thread-owned.
- Audit: [Trace Snapshot API](audits/ITEMMANAGER_BUNDLE_A_TRACE_SNAPSHOT_API_2026-11-27.md). No production changes/build/runtime tests.

## Public Registry read caller monitor-context scan — 2026-11-27

- `getOwner`: 2/2 direct callers are synchronized wrappers (bindItems and Persistence.restore); both become non-synchronized wrappers routing to M.
- `resolveOwner`: 26 direct callers; 12 synchronized ItemStatusManager M callers (reentrant), 14 with no explicit monitor. No `monitor-enter` in direct callers.
- Seed `seed` (S) and Trace `logSlot` (T) synchronized callers will become non-synchronized wrappers; ForgeTooltipDiagnostic (F) is dormant, zero callsites, and must be redesigned before activation.
- `findBoundObject`: 1 caller, PhysicalResolver, no monitor.
- Source scan confirms caller monitor conversion is feasible; runtime thread ownership remains unknown.

## ItemManager Bundle A Registry API split v2 — 2026-11-27

- Public Registry descriptors preserved; public methods become unsynchronized wrappers to static synchronized M facades. Registry internal methods are R-only and never call M.
- Exact internal descriptor map added in audit `ITEMMANAGER_BUNDLE_A_REGISTRY_API_SPLIT_V2_2026-11-27.md`.
- `getOwner` lookup-or-create; `clearOwner` uses lookup-only helper. Bind order: token lookup/create under R, M-only migration, then binding install under R. Public reads also M-first.
- Cleanup partial/failure semantics retained. `unbindItems` internal returns token only when valid and last exact-token binding; `clearOwnerType` snapshots tokens and clears/removes each before final type-binding detach.
- No production changes/build/runtime tests.

## ItemManager Bundle A LifecycleDiagnostic detached snapshot — 2026-11-27

- Direct Registry field scan: external direct traversal of owners/itemsOwners is only ItemManagerLifecycleDiagnostic.dump; unsynchronized. Registry methods otherwise own map access.
- Diagnostic schema: counts/counter, owner token key/identity, Items binding identity/class/token, physical bag slots, canonical owner/record/status data.
- Proposed detached M→R snapshot deep-copies record/status values and uses temporary strong Items worklist for post-lock physical sampling. No ItemRecord/ItemStatus/OwnerToken references retained. Existing caller may hold M across output; diagnostic I/O-under-M latency risk.
- Model: `ItemManager_BundleA_LifecycleDiagnosticSnapshot_Model_2026-11-27.zip`, SHA-256 `e6a6409c74eedeca2f5de7e40959ff0d34f539422be9f55ca2ef1dd81aca95a1`; ZIP PASS; `PASS checks=12`, model-only.
- Audit: [LifecycleDiagnostic Snapshot](audits/ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_SNAPSHOT_2026-11-27.md). No production changes/build/runtime tests.

## ItemManager Bundle A final lock coverage matrix — 2026-11-27

- Exact direct scan: ItemStatusManager.owners 19 methods; nextInstanceId 6. External canonical domains: Persistence (P), Migration (Mi), LifecycleDiagnostic (unsynchronized), MigrationDiagnostic (called under Mi), TraceDiagnostic (T); classes2 Move/Swap adapters already execute under M.
- Registry owners/itemsOwners direct external access only LifecycleDiagnostic. After conversion, Registry class must own all direct Registry field accesses.
- Acceptance: canonical direct accesses M-owned except initialization; Registry public wrappers non-sync M-first; internals R-only; no P/Mi/S/T→M/R reverse edge. Audit: [Lock Coverage Matrix](audits/ITEMMANAGER_BUNDLE_A_LOCK_COVERAGE_MATRIX_2026-11-27.md).
- No production changes/build/runtime tests.


## Bundle A implementation checkpoint — 2026-11-27

**Implementation has begun; this is no longer audit-only.** Local checkpoint changed seven Smali files:
- ItemStatusManager
- ItemOwnerRegistry
- ItemOwnerMigration
- ContainerIdentitySeed
- ItemManagerPersistence
- ItemManagerLifecycleDiagnostic
- ItemManagerTraceDiagnostic

Public Registry read/bind/cleanup/reset facades are M-first. Migration no longer uses a separate Mi monitor; cleanup semantics are preserved with exact-token guards and shared-binding behavior. Seed and Persistence public APIs route through M. LifecycleDiagnostic and Trace logSlot are M-first wrappers. Persistence capture copies status HashMaps into detached RecordData snapshots.

Static checker v2: 85 targeted methods, 0 errors (registers, p-register bounds, invoke word counts, labels/branches, duplicate methods). Facade acceptance 32 checks PASS; cleanup model 12 checks PASS; ZIP integrity PASS. The earlier migration/persistence interleaving suite has 24 tests, but its capture-alias expectation needs updating for the new detached-copy behavior before rerunning as a full suite.

Checkpoint ZIP SHA-256: `28f9a84fdb3b5a77c68a670f3045666e3ffa6833a8e801e0f8e2afceb2a17160`. **Not installable and not a final Bundle A patch.** No Smali assembly, Apktool build, installation, or runtime tests have occurred.

Next: finish remaining Bundle A diagnostics/concurrency review and caller scan, then produce one final patch ZIP containing only changed Smali files. Do not revert to broad exploratory audits unless a concrete implementation blocker is found.


## Bundle A implementation checkpoint revision 2 — 2026-11-27

Checkpoint now contains eight changed Smali files, including removal of the dormant ForgeTooltipDiagnostic synchronized monitor. Static checker v2: 87 targeted methods, 0 errors. Facade acceptance 32 PASS; cleanup model 12 PASS; migration/persistence interleaving suite 24 tests PASS after updating the capture-status alias expectation to detached-copy behavior; internal helper caller matrix 16 entries / 0 mismatches; ZIP integrity PASS.

Checkpoint ZIP SHA-256: `19b83f22553ca8d0b12ec4cd6ed8f3e5b006eac453b9702f2d6eb1c95ed610c2`. This remains local implementation checkpoint, not installable/final Bundle A. No Smali assembly, APK build, install, or runtime test.


## Bundle A implementation checkpoint revision 3 — 2026-11-27

Correction: `clearOwner` now uses lookup-only Registry helper, preserving source semantics and preventing token creation for a missing owner. Static checker v3: 88 targeted methods, 0 errors (register bounds, p-registers, literal ranges, wide pairs, invoke word counts, labels/branches, duplicate methods). Facade acceptance 32 PASS; cleanup model 13 PASS; migration/persistence interleaving suite 24 PASS; internal helper caller matrix 17 entries / 0 mismatches; ZIP integrity PASS.

Checkpoint ZIP SHA-256: `00c8db808f3beeffcb3e4d9d3ba7ef0be06b135480f28ca54a74edc699d53e8c`. Still not installable/final Bundle A. No Smali assembly, APK build, installation, or runtime test.


## Bundle A implementation checkpoint revision 4 — 2026-11-27

Added M-gated OwnerMigrationDiagnostic, bringing the local patch checkpoint to nine changed Smali files. Static checker v3: 92 targeted methods, 0 errors. Facade acceptance 32 PASS; cleanup model 13 PASS; migration/persistence interleaving 24 PASS; internal helper caller matrix 18 entries / 0 mismatches. Public diagnostic callsite scan: LifecycleDiagnostic 8, Trace logSlot 86, OwnerMigrationDiagnostic 4 occurrences, all M-first. ZIP integrity PASS.

Checkpoint ZIP SHA-256: `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c`. Still not installable/final Bundle A. No Smali assembly, APK build, installation, or runtime tests.


## Bundle A candidate patch ready — 2026-11-27

The nine-file candidate patch is prepared for the user's Apktool build. ZIP SHA-256: `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c`. Static checker v3: 92 methods / 0 errors; candidate acceptance 31 PASS; cleanup model 13 PASS; migration/persistence model 24 PASS; internal helper caller matrix 18 / 0 mismatches; ZIP integrity PASS. Diagnostic file I/O/physical reads under M/T are accepted as a latency limitation for this candidate, not a reverse lock edge.

No Smali assembly, Apktool build, installation, or runtime test has been performed. Next is the user's build, then focused smoke tests; fix concrete build/runtime failures rather than reopening broad audits.


## Continuity correction — Bundle A reconstruction and combined scratch progress (2026-11-28)

**Important correction to the 2026-11-27 “candidate patch ready” entry above:** the referenced nine-file ZIP with SHA-256 `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c` was not available in the current working session or repository when resumed. Its existence/content was not verified; do not treat it as a recovered installable patch. The exact baseline archive `EK ENB 3.0_src(5).zip` (SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`) remains available and was used to reconstruct scratch prototypes from source.

Combined scratch v5 is now available locally: `ItemManager_BundleA_COMBINED_scratch_v5_20261128.zip`, 14 changed-only Smali entries, SHA-256 `93ffe5f65791f7fb7a519f997ea71a032c6bf2d8da324c88737e8740555e632e`. It combines Registry/Seed/Trace/Forge facades, Migration Manager routing, Persistence deep-copy and canonical Manager gate, LifecycleDiagnostic Manager gate, and classes2 Move/Swap adapter Manager gates. Static preflight: 185 changed-file methods; zero structural errors; zero internal invoke-resolution warnings; ZIP CRC passed. The scratch is **not installable/release-ready**. No Apktool assembly, APK build, installation or runtime test was performed. Persistence physical sampling/logging and LifecycleDiagnostic traversal/output remain inside M and still require detached snapshot/phase separation. OwnerMigrationDiagnostic and remaining canonical-field access paths require further review.

Recent audit checkpoints (2026-11-28):
- `ITEMMANAGER_BUNDLE_A_COMBINED_FACADE_PREFLIGHT_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_COMBINED_LOCK_ROUTE_MATRIX_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_PERSISTENCE_CANONICAL_MANAGER_GATE_PROTOTYPE_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_LIFECYCLE_MANAGER_GATE_PROTOTYPE_2026-11-28.md`
- `ITEMMANAGER_BUNDLE_A_ADAPTER_CANONICAL_GATE_PROTOTYPE_2026-11-28.md`

Immediate continuation: audit every remaining direct read/write of Manager/Registry canonical fields against the combined overlay, finish detached Persistence/Lifecycle diagnostics, validate all call routes and exception semantics, then produce one integrated patch only after structural and lock-route checks. Keep historical candidate entries above as chronology; this correction supersedes their “patch available” assumption.


## Combined scratch v5 correction and v9 checkpoint — 2026-11-28

**Correction:** a source-backed internal invoke scan found a missing helper in combined v5: Persistence invoked `copyStatuses(HashMap)` but the helper body was not present. The earlier v5 “0 internal invoke warnings” claim was therefore incomplete; v5 is not a structurally complete integration.

Corrected combined scratch v9:
- Archive: `ItemManager_BundleA_COMBINED_scratch_v9_20261128.zip`
- 15 changed-only Smali files.
- SHA-256: `ab036365fbfaac0e2ff6ccd3ec385e52f361c4385b67a9528142cc256a2a0e39`.
- Restored verified deep-copy helper `copyStatuses(HashMap)`.
- Added M-gated `ItemOwnerMigrationDiagnostic.dump` compatibility route; core is package-private.
- Targeted checker: 94 methods / 0 errors, 1 expected missing target warning.
- Expanded overlay structural checker: 190 methods / 0 errors.
- Internal mod invoke resolution: 0 unresolved.
- ZIP CRC: PASS.
- No Apktool assembly/build/install/runtime test.

New audit: `audits/ITEMMANAGER_BUNDLE_A_COMBINED_V5_CORRECTION_V9_CHECKPOINT_2026-11-28.md`.

Remaining: detached Persistence physical validation/output; detached Lifecycle and OwnerMigration diagnostic snapshots; direct canonical-field and lock-route review. v9 remains scratch only.


## Canonical field coverage v9 — 2026-11-28

A direct field-reference scan of combined baseline+v9 overlay found: Manager owners 24 references; nextInstanceId 8; Registry owners 8; Registry itemsOwners 9. Runtime external paths are M-first through the reviewed facades; Manager private getRecord's nine callers are synchronized Manager methods. Registry/Seed/Migration/Persistence/Lifecycle/OwnerMigrationDiagnostic/adapter Core paths are facade-gated. Trace logSlotCore route is M->T; Trace begin/end/isOperationActive do not acquire M or traverse canonical maps in the audited methods.

Audit: `ITEMMANAGER_BUNDLE_A_CANONICAL_FIELD_ACCESS_COVERAGE_V9_2026-11-28.md`.

Remaining debt is explicit: Persistence physical sampling/logging and Lifecycle/OwnerMigrationDiagnostic live traversal/output still happen under M. These are interim gate-coherent routes, not detached snapshots. No build/runtime validation.


## Persistence two-phase capture model — 2026-11-28

A Python model compared old capture filtering with proposed Phase A detached-copy + Phase B physical validation. 500 random generated cases passed: identical include/skip decisions, output records and owner preservation, assuming physical resolver results remain stable between phases. This is model-only; no Smali split is implemented yet. Audit: `ITEMMANAGER_BUNDLE_A_PERSISTENCE_TWO_PHASE_CAPTURE_MODEL_2026-11-28.md`. Next: implement transient Work/Candidate DTOs in Smali and validate statically; keep live ItemRecord/ItemStatus/maps out of detached state.


## Persistence capture v11 three-phase scratch — 2026-11-28

Implemented a new scratch capture split in combined v11: Phase A detached canonical copy under M; Phase B physical validation outside M; Phase C synchronized canonical owner/record identity revalidation plus current status/counter refresh; Phase D diagnostic output outside M. Added transient CaptureWork/CaptureCandidate DTO classes. Removed OwnerData for tokens no longer canonical and rejects removed/replaced records. Physical state remains best-effort/non-atomic between B and C.

Artifact: `ItemManager_BundleA_COMBINED_scratch_v11_20261128.zip`, 17 changed-only Smali files, SHA-256 `c0428c1eca9551ce72aff6eaa0f36eac606badfba0b5fd98088417e780324eda`. Targeted checker 99 methods / 0 errors (one expected missing-file warning); expanded checker 197 methods / 0 errors; internal invoke resolution 0 unresolved; ZIP CRC PASS. Model tests: stable-state equivalence 500/500, canonical mutation revalidation 300/300. No Apktool assembly/build/install/runtime test. Audit: `ITEMMANAGER_BUNDLE_A_PERSISTENCE_THREE_PHASE_CAPTURE_V11_2026-11-28.md`.


## v11 Capture route/semantics audit — 2026-11-28

Verified direct routes: captureWorkCore only through M-synchronized captureWork facade; finalizeCaptureWorkCore only through M-synchronized finalization facade; finishCaptureWork only from Persistence capture after Phase A returns; logCaptureCandidate only inside finish after finalization. Model: stable 500/500, canonical mutation 300/300, owner removal/empty-owner 100/100. Phase B physical resolver fallback may briefly reacquire M through Registry; HERO/COMPANION bridge paths bypass fallback. Physical remains best-effort and can change between B and C. Audit: `ITEMMANAGER_BUNDLE_A_CAPTURE_V11_CALLSITE_SEMANTICS_2026-11-28.md`.


## LifecycleDiagnostic v11 overlay correction and next implementation target — 2026-11-28

The prior audit/model notes describe the intended detached snapshot API, but inspection of the actual combined v11 overlay shows that `ItemManagerLifecycleDiagnostic.dumpCore(String)` still traverses Registry and Manager live maps, reads physical Items slots, formats strings and writes diagnostics inside the synchronized Manager facade. This is coherent under M but can create substantial global lock latency. It is not yet a detached snapshot implementation. The detailed source-backed audit and implementation/validation plan are recorded in `docs/audits/ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_V11_IMPLEMENTATION_AUDIT_2026-11-28.md`. v11 remains scratch-only; no production edit/build/runtime test has been made for this lifecycle split.


## LifecycleDiagnostic output-detached scratch v12 — 2026-11-28

Implemented a conservative first split: `dump()` obtains detached diagnostic lines through synchronized Manager capture and performs `ItemStatusDebugLog.logText()` output after M is released. Record/status/owner identity data is formatted into strings; no live ItemRecord/ItemStatus references escape capture. Physical `Items.e(slot)` sampling and formatting still occur under M, so this is an interim reduction of lock-held I/O, not the fully detached physical snapshot. Artifact `ItemManager_BundleA_COMBINED_scratch_v12_20261128.zip`, SHA-256 `4fbe78df93a3c6ec7daa8203748381f37544b351959e5b89afac6a8603118d5e`; 2 Smali files + README; ZIP CRC PASS; Lifecycle 4 methods/0 register-label errors, Manager 49 methods/0 targeted register-label errors, Lifecycle invoke check 0 errors. No Smali assembly/APK build/install/runtime test. Audit: `ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_OUTPUT_DETACHED_V12_2026-11-28.md`.


## Lifecycle v12 final overlay preflight and patch-candidate gate — 2026-11-28

The exact v12 Lifecycle delta has now been overlaid onto the full baseline archive and passed Bundle A checker v2: 86 targeted methods, 0 errors, 0 warnings. Baseline and patch ZIP CRC passed; changed classes have no duplicate method descriptors; direct dump/capture/Manager route reviewed. Changed-only patch candidate: `ItemManager_BundleA_Lifecycle_v12_patch_candidate_20261128.zip` (README + exactly 2 changed Smali files). This is patch-candidate-ready for assembly/build, not a tested APK and not the full Bundle A release integration. No Smali assembly, Apktool build, installation or runtime test performed. Detailed audit: `ITEMMANAGER_BUNDLE_A_LIFECYCLE_V12_FINAL_OVERLAY_PREFLIGHT_2026-11-28.md`. Optional v13: move physical slot sampling outside M using transient worklist; not a blocker for v12 candidate.


## Integrated Bundle A patch candidate v12 — 2026-11-28

The integrated candidate now combines the 17 changed Smali files from combined v11 with LifecycleDiagnostic v12 replacements. Archive: `ItemManager_BundleA_COMBINED_PATCH_CANDIDATE_v12_20261128.zip`; SHA-256 `565b413485bfe70c2b042111243a309ee29a05074b86c13ab964e1968a069adf`. Contents: README + 17 Smali files. Applied to the exact baseline overlay: Bundle A checker v2 reports 101 targeted methods / 0 errors / 1 expected missing optional target warning; expanded checker reports 199 methods, 0 duplicate class/method, 0 register errors, 0 branch errors, 0 duplicate labels, 0 unresolved internal mod invokes; ZIP CRC PASS. This is a static patch candidate, not an APK. Apktool is not available in the current analysis environment and no decoded build project/APK was supplied, so Smali assembly/APK build/install/runtime testing remains unperformed. Next: user applies to exact baseline and builds with Apktool M; fix concrete build errors only. No more broad audits planned before this build gate. Audit: `ITEMMANAGER_BUNDLE_A_INTEGRATED_PATCH_CANDIDATE_V12_STATIC_GATE_2026-11-28.md`.


## Bundle A v12 runtime regression — missing CaptureWork field (2026-11-28)

User-built APK assembled and launched, but location transition/save crashes during ItemManager persistence capture with `NoSuchFieldError: CaptureWork.traceActive:Z`. Exact cause: Persistence accesses `traceActive:Z`, but the v12 DTO declared only data/candidates/ownerTokens. Hotfix ZIP `ItemManager_BundleA_v12_traceActive_FIELD_FIX_20261128.zip`, SHA-256 `271514739a5cb27bd40afb47ed9baea3ab0ae0edbc76e74ec017ca109eb85186`, replaces only `smali/net/fdgames/mod/ItemManagerPersistence$CaptureWork.smali` and adds `.field public traceActive:Z`. ZIP CRC PASS; all CaptureWork field references now declared. User must apply hotfix, rebuild, and retest location transition/save. No hotfix APK build/runtime confirmation yet. Audit: `audits/ITEMMANAGER_BUNDLE_A_V12_TRACEACTIVE_FIELD_RUNTIME_HOTFIX_2026-11-28.md`.

Process gate added: future static candidate checks must cross-validate field references against declarations for changed/new DTO classes, in addition to registers, labels, invoke resolution and duplicate methods. The prior v12 static gate missed this runtime field mismatch.


## Ground Loot level persistence candidate v1 — 2026-11-28

Concrete regression: upgraded equipment dropped into Ground Loot loses its upgrade/status after leaving and returning to the location. Exact current source upload `EK ENB 3.0_src.zip`: SHA-256 `6c867ae6d95747346aa01798785e96d91b4603cfb6eed4decef8a340395ad237`; 5,010 ZIP entries; CRC passed. Bundle A v12 and traceActive hotfix are present.

Static source confirms Ground Loot owner IDs are `CurrentLevel:Loot.uniqueID`; level JSON is serialized separately by `Serializer.f()`; global SaveGame captures ItemManager data in `ItemManagerSaveBridge.beforeSave()`; global LoadGame restores/binds through `afterLoad()`. Existing Persistence DTOs already carry identity/status fields.

Candidate prepared: `GroundLoot_LevelPersistence_PATCH_candidate_v1.zip`, SHA-256 `a17fbef89261e73ee970744b672781bdfdb2627e9af2263759c77a7c1b204776`, README + 5 Smali files (new `GroundLootPersistence`, modified `GameLevelData`, `ItemStatusManager`, `ItemManagerSaveBridge`, `Serializer`). Design: location-local authoritative Ground Loot snapshot embedded in GameLevelData; scoped physical validation/merge only for current location; empty snapshot clears only current-location Ground Loot records; null field in old saves skips local restore for compatibility; nextInstanceId never decreases.

Static checks: ZIP CRC PASS; register bounds PASS; duplicate labels 0; branch-target errors 0; exact net/fdgames method/field references 0 unresolved. No assembler/Apktool available and no APK build/install/runtime tests. This remains a candidate, not an accepted fix. User runtime tests are required for transitions, Save/Load, multiple Loot containers, pickup/no-resurrection, and Hero/Companion preservation.

Audit: [Ground Loot Level Persistence Candidate v1](audits/GROUND_LOOT_LEVEL_PERSISTENCE_CANDIDATE_V1_2026-11-28.md).


## Ground Loot persistence candidate v2 correction — 2026-11-28

Review of candidate v1 against exact Serializer method boundaries found the per-location restore hook was missing from `Serializer.f(String)`; candidate v1 only restored through global LoadGame paths and therefore was incomplete for the leave/return location regression. Candidate v2 adds the scoped restore call immediately after `GameLevelData.b()` in `Serializer.f(String)`, using existing v0 and no new registers. Candidate v2 ZIP: `GroundLoot_LevelPersistence_PATCH_candidate_v2_transition_restore_FIX.zip`, SHA-256 `c95494e6ecfb186e8c1104b7d7d45c0a8c5aa730dea36ee9a0f935ed0ed7f091`, 6 entries (5 Smali + README), CRC PASS, no duplicate entries. No APK build/runtime test. Candidate v1 is superseded for the transition regression test. Audit: [v2 transition restore fix](audits/GROUND_LOOT_LEVEL_PERSISTENCE_CANDIDATE_V2_TRANSITION_FIX_2026-11-28.md).


### Candidate v1 status correction
Candidate v1 is **superseded**: the restore hook was absent from `Serializer.f(String)`, the per-location load path. Do not use v1 for the location-transition regression test. Candidate v2 is the current patch candidate.


### Ground Loot level persistence v2 — primary runtime scenario PASS (2026-11-28)

**User-confirmed:** upgraded equipment dropped on the ground retains its upgrade/status after travelling to another location and returning. Candidate v2's per-location restore hook in Serializer.f(String) is validated for this primary scenario. Patch: GroundLoot_LevelPersistence_PATCH_candidate_v2_transition_restore_FIX.zip, SHA-256 c95494e6ecfb186e8c1104b7d7d45c0a8c5aa730dea36ee9a0f935ed0ed7f091. Candidate v1 remains superseded. This runtime confirmation does not yet cover broader Save/Load, multiple containers, pickup/no-resurrection, or preservation of Hero/Companion records in separate scenarios. Audit: [v2 transition restore fix](audits/GROUND_LOOT_LEVEL_PERSISTENCE_CANDIDATE_V2_TRANSITION_FIX_2026-11-28.md).


# COLD START UPDATE — 2026-11-28: ItemManager Java Transfer Core

## Current exact Smali baseline
User supplied `EK ENB 3.0_src.zip` for this continuation. SHA-256: `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`. ZIP has 5,011 entries; CRC passed; `smali_classes2/` exists with 24 entries. This exact archive is now the current baseline for further migration work. Do not silently reuse older source hashes.

## Ground Loot Persistence workstream — CLOSED
User confirmed tests 1–4 work without restarting the game: location transitions, multiple piles, pickup, and no resurrection scenarios were reported as correct. Full game restart makes Ground Loot piles disappear, which is original game behavior. Decision: do not implement persistent Ground Loot pile recreation. Ground Loot status persistence across location transitions remains accepted and closed.

## Migration work started: strict transfer primitive
Current source method selected: `ItemStatusManager.transferSlotIfMatches(Object,int,int,Object,int):boolean`. Python source scan found direct callers in GroundLootBridge, GroundLootPickupBridge, CompanionBagTransferBridge, HeroToCompanionTransferBridge, ContainerItemIdentityTransfer, ContainerToHeroTransferBridge, TakeAllIdentityTransfer, LostInventoryIdentityBridge (4 call sites), and DropIdentityDiagnostic.

Java source-only prototype:
- `ItemManagerTransferCore_JavaPrototype_20261128.zip`
- SHA-256: `b6ab94e5a0b209638e35900619880aa90e66b341427199055bbef39854ec9228`
- 13 assertions PASS.
- Preserves source/destination null checks, source map/record/itemId validation, destination occupied policy, physical proof for stale destination replacement, source-preservation on failure, and same-record-reference transfer on success.
- Owner resolution, physical probe, diagnostics, and Manager synchronization are intentionally left to Smali.
- Prototype uses a minimal ItemStatusManager test stub. No D8 integration, Smali hook, APK build, install, or runtime test yet.

Audit committed: `docs/audits/ITEMMANAGER_TRANSFER_CORE_JAVA_PROTOTYPE_2026-11-28.md`.

## Immediate next task
Prepare a bounded D8 integration candidate for `transferSlotIfMatches` only: compile the Java core against verified descriptors, add its DEX class in classes2, replace only the mutation logic in the existing synchronized Smali facade with a Java-core call, retain Owner resolution and diagnostics, and verify exact success/failure semantics plus static structural checks. Do not migrate other transaction primitives or broad caller behavior yet. User must build the APK and run focused runtime tests after the candidate is prepared.

## Ground Loot runtime checkpoint
User confirmed upgraded item/status persists after dropping Ground Loot, leaving the location, and returning. Candidate v2 is runtime-confirmed for that primary scenario. Full restart pile disappearance is expected game behavior, not a mod regression.


## D8 integration preflight — 2026-11-28 (current session)

The exact uploaded baseline and prototype were re-opened and verified by SHA-256. Baseline: 709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12; 5,011 entries; CRC PASS; smali/ 4,982 entries; smali_classes2/ 29 entries. Prototype SHA remains b6ab94e5a0b209638e35900619880aa90e66b341427199055bbef39854ec9228; its Java source was extracted and compiled with javac, and its test rerun: PASS 13 assertions.

Verified descriptors from this baseline:
- ItemStatusManager.owners: WeakHashMap (package-visible static field).
- ItemStatusManager$ItemRecord.itemId: I; instanceId: J; statuses: HashMap.
- ItemManagerPhysicalResolver.getPhysicalItemId(Object,int): I.
- transferSlotIfMatches remains public static synchronized with descriptor (Object; I; I; Object; I)Z. The existing monitor boundary can be retained while invoking the Java core.

Integration preflight remains incomplete: D8/dx/r8 is not installed or discoverable in this analysis environment, and no Android build toolchain is present. No DEX integration or Smali edit was made. Do not treat a source-only candidate as installable. Next action: obtain/use D8, compile the core against exact descriptor stubs or game classes, then continue the single-method candidate and structural checks.


## Transfer Core Smali candidate v1 — 2026-11-28

Prepared changed-only patch candidate from the exact current baseline, translating the Java prototype semantics directly into Smali text (no D8/Java-to-DEX pipeline). Candidate: `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v1_20261128.zip`, SHA-256 `7dcc71251189be704c5657b4e8e899e386f7eb9f1264eefefea75f4740c8053b`. Files: new `ItemManagerTransferCore.smali`, replacement of only synchronized `ItemStatusManager.transferSlotIfMatches`, README.

Static gate: exact field/method descriptors verified against baseline; ZIP CRC PASS; changed/new labels, branch targets, register bounds and facade Core invoke descriptor/range checked; independent Python comparison of original transfer behavior vs Core model 20,000 randomized cases PASS (outcome/state/metadata/reference move). Existing physical resolver remains unchanged and is called by Core only after source checks and only for stale-destination proof, preserving conditional call order. Existing synchronized facade/monitor remains unchanged. No Smali assembler/Apktool build, APK install or runtime test performed. Candidate is static-only and awaits user Apktool M build + focused transfer tests. Detailed audit: `docs/audits/ITEMMANAGER_TRANSFER_CORE_SMALI_CANDIDATE_V1_2026-11-28.md`.


## Transfer Core Smali candidate v1 build failure and v2 correction — 2026-11-28

User attempted Apktool M build of v1 and reported:
`Invalid register: v16. Must be between v0 and v15, inclusive.` in `ItemStatusManager.smali`.

Root cause: facade declared `.locals 12`; with five parameter registers, p4 mapped to v16, which is not encodable in the affected instruction/register format. This was a static candidate defect; v1 is superseded.

Candidate v2:
- `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v2_20261128.zip`
- SHA-256: `78456c42d07629209a7c28bef9d103c241fbd8307ef2562adb41d2933e50c3a8`
- Changed-only entries: `smali/net/fdgames/mod/ItemStatusManager.smali`, `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`, `README.md`.
- Facade locals reduced to 11, so p4 maps to v15. Source-record snapshot is retained in v0 only after Core invocation, when the owners map register is no longer needed.
- New Core is deliberately placed in classes2.dex.
- Added unique execution markers directly inside Core through existing ItemStatusDebugLog: `[IM_TRANSFER_CORE_V2] ENTER`, `SUCCESS`, and categorized `FAIL_*`. Seeing ENTER in the runtime log proves the new Core entry point executed for that transfer attempt.

Python static validation: ZIP CRC PASS; exactly 3 entries/no duplicates; method-only overlay check PASS; register/local boundary check PASS; Core markers present. No Smali assembler, Apktool assembly, APK build/install, or runtime test has been performed for v2. User should build this candidate and run focused transfer checks. v1 must not be used.


## Transfer Core v2 VerifyError and v3 correction — 2026-11-28

User runtime report for candidate v2: game startup crashed with `java.lang.VerifyError` in `ItemStatusManager.transferSlotIfMatches`, verifier message `copy-reference v0<-v2 type=Integer`. Exact defect: v2 reused v2 as the integer source-slot argument in the Core invoke, then attempted `move-object v0, v2` to restore the source-record snapshot. v2 was therefore an integer at that point, not the ItemRecord reference.

Candidate v3 prepared:
- `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v3_VerifyErrorFix_20261128.zip`
- SHA-256: `92b477c2cbe5a7425aaa02ab35da060154327e35dfc90c56baa1fe82cb52bac3`
- Exactly 3 entries: replacement `ItemStatusManager.smali`, Core in `smali_classes2`, README.
- Saves the diagnostic source-record snapshot in v6 before contiguous Core argument setup, and restores it from v6 after Core invocation. v6 is subsequently reused for diagnostic strings.

Static checks: ZIP CRC PASS; 3 entries/no duplicates; method locals=11; explicit registers remain v0..v10; branch targets resolved; snapshot save occurs before Core invoke; restoration reads v6; erroneous `move-object v0,v2` removed; Core remains in DEX2; unique runtime markers remain present. No assembler, Apktool build, APK install, or runtime validation performed. v2 is superseded; use v3 only.


## Transfer Core candidate v3 runtime VerifyError and v4 correction — 2026-11-28

User built and launched candidate v3, but runtime still crashed during class verification. Crash report:

`java.lang.VerifyError` in `ItemStatusManager.transferSlotIfMatches`, verifier: at bytecode offset `0x56`, register `v8` has type `ItemRecord` but expected `String`.

Root cause confirmed by inspecting the exact v3 method: `v8` stores the destination-slot ItemRecord snapshot, but six failure branches subsequently pass `v8` to `ItemStatusDebugLog.logText(String)`. The register type is incompatible.

Candidate v4 prepared:
- Archive: `ItemManagerTransferCore_Smali_JavaMigrationCandidate_v4_RegisterTypeFix_20261128.zip`
- SHA-256: `1a72f3e6a23f12d1002e37522ca6d29e7d8bfb7807a568c97b0b89b5f5aa1335`
- Changed-only archive entries: `smali/net/fdgames/mod/ItemStatusManager.smali`, `smali_classes2/net/fdgames/mod/ItemManagerTransferCore.smali`, `README.md`.
- Corrects all six failure-branch `logText` calls to use `v6`, which each branch assigns a String diagnostic before the call. Destination snapshot remains in `v8` for record-object diagnostics.
- Source snapshot restoration to `v0` after Core remains intact.

Static checks: ZIP CRC PASS; exactly 3 entries/no duplicates; `.locals 11`; no `logText` call uses `v8`; eight `logText` calls use `v6`; Core still in DEX2. This candidate has **not** been assembled, built, installed, or runtime-tested. v3 is superseded; use v4 for the next test.

## WeaponFX dynamic-light removal fix — accepted runtime checkpoint (2026-12-03)

- **Accepted:** user confirmed the dynamic-light unequip/removal fix works (“Все отлично. Фиксируем.”); follow-up source archive and gameplay video supplied.
- Current supplied source: `EK ENB 3.0_src.zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00` (5,046 ZIP entries). This supersedes older source hashes for future WeaponFX work.
- Root cause: `Lc/b;->dispose()V` only disposed meshes and left the Light linked in RayHandler's active/inactive collection. RayHandler could render a disposed PointLight after unequip, consistent with the native crash.
- **Accepted correction:** `WeaponFXDynamicLight.clearPointLight()` must call `invoke-virtual {v0}, Lc/b;->b()V`. This is the box2dlights removal path: unlink first, then dispose. Do not replace it with direct `dispose()`.
- Lifecycle order in current source: `e/a/a/a.f()V` calls `WeaponFXDynamicLight.reset()` before RayHandler disposal; `a(F)V` calls `tick()`; `c()V` registers the newly created RayHandler.
- Visual checkpoint: spiral particles retained; Stage 1 glow accepted at alpha 0.04 and 12×12; Stage 2 broad dual halo discarded. Dynamic light is a real PointLight, distinct from the decorative glow sprite.
- Runtime status is user-confirmed; assistant did not independently build or test an APK. The Logcat capture diagnostic v1 produced zero-byte files on the user's Android 16 device and is not accepted. Use host-side ADB capture for future native-crash diagnostics.
- Detailed record: [WeaponFX Dynamic Light removal fix — accepted checkpoint](audits/WEAPONFX_DYNAMIC_LIGHT_REMOVE_FIX_ACCEPTED_2026-12-03.md).


# COLD START UPDATE — 2026-12-04: WeaponFX Termux full geometry generation

Read the detailed record first: [WeaponFX Termux full mask generation and validation](weaponfx/WEAPONFX_TERMUX_FULL_GENERATION_2026-12-04.md).

## Accepted offline generation checkpoint

- The Windows `WeaponFX_Mask_Generator_v2` was preserved; a separate Termux adaptation was run on Android.
- Composite input used: `~/WeaponFX/assets/composite`; full output: `~/output`; control samples retained in `~/output/weaponfx`.
- Full generation command used explicit paths:
  ```bash
  COMPOSITE_DIR="$HOME/WeaponFX/assets/composite" OUT_DIR="$HOME/output" ./generate.sh
  ```
- Full-run summary: 60 selected registry families; 49 processed/generated; 161 sheets; 11 unsupported/excluded; 0 errors.
- Authoritative full-run reports: `output/generation_report.json` and `output/generation_report.csv`. CSV contains 49 `generated` and 11 `excluded` rows. The nested `output/weaponfx/generation_report.json` is only the earlier GEO-032 control-run report; do not mistake it for the full-run report.
- Full-run PNG/TXT pairs are at the root of `output/` (161 each); 161 matching contact sheets are in `output/preview_full/`.
- The preview wrapper defaults to `output/weaponfx`; full preview therefore required explicit `MASKS_DIR="$HOME/output"` and `PREVIEW_DIR="$HOME/output/preview_full"`. No generator script or registry was modified for this.
- Earlier control results remain under `output/weaponfx/` and `output/preview/` (16 PNG/TXT pairs and 16 JPG previews).
- Delivered archive: `WeaponFX_full_results.zip`; SHA-256 `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`; 545 entries; ZIP CRC/integrity PASS; 31,803,740 uncompressed bytes.
- Python archive audit: all 161 full-run PNGs open successfully as RGBA; all 161 have same-basename TXT and JPG contact-sheet partners; no PNG decode errors. The two TXT entries beyond the 161 geometry pairs are the full/control `index.txt` files.
- This is an **offline EWW geometry generation checkpoint only**. All-161 visual sign-off, EWW-to-WFXM conversion, runtime mapping, APK build/install and in-game validation are NOT complete. Do not copy these PNG/TXT directly into runtime WFXM assets.

## Next concrete action

Perform visual review of all 161 contact sheets grouped by family/type. Flag empty, clipped, detached, or misaligned geometry and review non-standard silhouettes. Approve representative families before designing/using the EWW-to-WFXM conversion bridge. Do not rerun generation unless a specific defect is found; preserve the full result archive and original composite source.


## WeaponFX semantic review checkpoint — 2026-12-04

- Targeted source-overlay review completed for four representative sheets: male shortbow (65 active frames), male dagger (48), male offhand shortsword (50), female battleaxerd (57).
- Review method reconstructed each frame crop from the generated TXT metadata, overlaid mask coverage and emission points on the original composite sprite, and inspected the generator's semantic classification code.
- Confirmed generator behavior: blade/axe/blunt direction uses saturation-derived classification; bow coverage is intentionally symmetric across both limbs; emission points are sampled from coverage >0.22, max 32 per frame; exact-alpha family variants share geometry while per-variant brightness is recalculated.
- Findings: shortbow often has two separated coverage components (could be both limbs, but string inclusion needs an explicit decision); dagger coverage is sparse but generally follows the silhouette; offhand shortsword has small secondary components in some frames; female battleaxerd has low-density poses and maximum 49.2 px adjacent active-cell tip movement. These are review flags, not confirmed defects.
- No masks modified. No WFXM conversion, runtime integration, APK build, or device test performed.
- Detailed report: [WEAPONFX_SEMANTIC_REVIEW_2026-12-04.md](weaponfx/WEAPONFX_SEMANTIC_REVIEW_2026-12-04.md).
- Generated local visual overlays: `composite_male_mainhand_shortbow_semantic.jpg`, `composite_male_mainhand_dagger_semantic.jpg`, `composite_male_offhand_shortsword_semantic.jpg`, `composite_female_mainhand_battleaxerd_semantic.jpg`.

## Next concrete action

Continue overlay and tip-continuity triage across the remaining families, prioritizing axe/blunt, staff/rod, and ranged sheets. Resolve whether bowstring pixels should receive emission before approving bow families for WFXM.


## WeaponFX semantic review stage 2 — 2026-12-04

- Completed source-frame overlays for representative axe, blunt, staff, rod and ranged-bow sheets. Overlays reconstruct each per-frame crop from TXT metadata and display the mask A channel in red over the original 140x140 composite frame.
- Representative metrics: male battleaxe 65 frames / 26.5 mean points; male warhammer 65 / 24.5; male greatstaff 65 / 30.1; male wand 62 / 10.2; male longbow ranged 20 / 30.8; female greatbow ranged 20 / 31.8.
- Axe/maul masks generally concentrate on the striking head; plain hammer is sparser. Greatstaff focuses on the saturated head/crystal. Plain staff/rod/wand remain semantically less certain because the generator's plain rod/wand direction is heuristic; plain wand explicitly treats the hand end as a guess.
- Bow masks intentionally cover both limbs symmetrically. Bowstring emission remains a design decision, not a proven defect.
- Adjacent atlas-cell centroid jumps are only triage signals until playback order is confirmed; do not treat row-major cell adjacency as proof of temporal discontinuity.
- No masks or generator code changed. No WFXM conversion, runtime integration, APK build or device test performed.
- Detailed report: [WEAPONFX_SEMANTIC_REVIEW_STAGE2_2026-12-04.md](weaponfx/WEAPONFX_SEMANTIC_REVIEW_STAGE2_2026-12-04.md).- Local overlays are under `/mnt/data/WeaponFX_semantic_stage2/` in the working session; they are visual audit artifacts, not runtime assets.

## Next concrete action

Inspect plain rod/wand in-hand geometry and decide whether the desired emission covers the full shaft or only the tip. Continue representative audit for remaining axe/blunt/staff sheets, then plan the EWW-to-WFXM bridge after semantic sign-off.


## WeaponFX full geometry visual/structural audit — 2026-12-04

- Reopened the exact supplied `WeaponFX_full_results.zip` and `composite.zip`; both SHA-256 values match the expected cold-start hashes and both ZIP CRC tests pass.
- All 161 root `output/` geometry PNGs have matching TXT metadata, matching `preview_full/` JPGs, and matching source composite PNGs. Source dimensions split into 139 main 9×11 sheets and 22 ranged 4×5 sheets.
- Python mapped all 228,938 TXT emission points to source composite alpha: 192,715 exact pixel hits (84.18%); 228,938/228,938 lie within a 1-pixel alpha neighborhood; zero points fall outside that tolerance.
- All 32 multi-member geometry families have identical normalized frame geometry records after ignoring packed-atlas placement coordinates.
- First-pass contact-sheet triage found no general spatial leakage. Main semantic outlier is GEO-007 `female_mainhand_battleaxerd`: 57 frame records / 392 points / 6.9 average points, despite source alpha occupancy comparable to ordinary female battleaxe. This is a review candidate, not a confirmed defect. The previously noted 49.2 px tip jump has not been independently recalculated.
- Important format detail: generated root PNGs are compact packed atlases with variable dimensions, not source-sized 1260×1540 / 560×700 sheets. TXT frame records must be decoded for source-cell and packed offsets before WFXM conversion.
- No generator files, masks, Smali, Java, or runtime assets were modified. No WFXM bridge, APK build, install, or device test was performed.
- Full evidence and next actions: [WeaponFX visual audit 2026-12-04](weaponfx/WEAPONFX_VISUAL_AUDIT_2026-12-04.md).
- Next: manually resolve GEO-007 semantic density, then finish semantic sign-off for staff/rod/wand/dagger and proceed to a validated EWW PNG/TXT → WFXM bridge.


## WeaponFX update — 2026-12-04 visual audit and WFXM bridge

Latest verified work:
- Full input archives were rechecked against their expected SHA-256 values.
- 49 representative geometry contact sheets were visually reviewed; 6,471 within-family frame-pairs confirm identical point/tip/light and A/G/B geometry across variants, with R brightness recalculated per variant.
- The original Eww `masks.py` was rerun on the same composite source: 2,705 comparable active frames; point coordinate sets and counts match 2,705/2,705.
- All 228,938 TXT points and all 456,169 nonzero A-coverage pixels remain inside source-composite alpha.
- GEO-007 female battleaxerd remains on hold due to a cross-gender exact-alpha family split and low-density red-variant weighting. Shortbow string/secondary-component policy remains on hold.
- An offline zweihander WFXM v1 candidate was generated from EWW A>=56. It is 242,562 bytes, 65 active frames, 2,839 set bits, and retains all 1,693 TXT sample points. It is not device-tested and is substantially sparser than the documented legacy WFXM.
- Preserve the original EWW RGBA PNG/TXT as the semantic source; WFXM v1 is only a binary runtime compatibility projection.

Follow-up documents:
- [Full visual audit follow-up](weaponfx/WEAPONFX_VISUAL_AUDIT_FOLLOWUP_2026-12-04.md)
- [Zweihander WFXM bridge candidate](weaponfx/WEAPONFX_WFXM_BRIDGE_ZWEIHANDER_CANDIDATE_2026-12-04.md)

Next: compare the candidate against the legacy WFXM in the existing runtime before scaling conversion to more families. No generator or Smali source was modified; no APK build or device test was claimed.


## WeaponFX EWW → WFXM v1 batch — 2026-12-04

- The user accepted the in-game Zweihander A>=56 mask. This establishes the conversion threshold for the first batch.
- Converted all 161 root-level EWW PNG/TXT pairs into WFXM v1: 139 main (9×11) and 22 ranged (4×5). The 16 files under `output/weaponfx/` are byte-identical control-run duplicates and were not double-counted.
- Automated validation: 161/161 PASS, zero review failures/errors. All mask bits remain within source sprite alpha; all 228,938 TXT sample points are retained; headers, frame sizes, MSB-first packing and WFXM file lengths validated.
- Aggregate: 9,298 active frames, 339,031 set bits. The batch Zweihander file is byte-identical to the user-tested candidate (SHA-256 `1b869c5eb3f2c0ac10512be85b5a30f722c8c9db2add02167833ed1420744846`).
- Patch archive: `WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip`; SHA-256 `c25e8aaee1f832c63aab05426febb1e845fa9b0ec33f12974e150f6d2f5430d6`. Local artifact includes 161 WFXM assets, converter, manifest, summary and contact sheet.
- Important: automated PASS is not per-weapon in-game visual sign-off. Only Zweihander is currently user-confirmed in-game. No Smali/renderer changes, APK build or device test were performed.
- Detailed record: [WeaponFX WFXM batch 161 A56 — 2026-12-04](weaponfx/WEAPONFX_WFXM_BATCH_161_A56_2026-12-04.md).
- Next: map the 161 filenames to actual runtime weapon/equipment identifiers and verify which masks are loaded by the current runtime before replacing the full asset set. Then test representative bow, blade, blunt, staff/rod and offhand variants.



### WeaponFX batch integration boundary — clarification

The 161-mask A>=56 archive is an offline asset batch, not a 161-weapon runtime patch. Latest documented runtime is Stage18B: it has Zweihander and isolated male Shortbow branches, not a universal dispatcher. Stage18B Shortbow assets use source-alpha >=32, while the new EWW batch uses coverage A>=56; do not overwrite the Stage18B Shortbow candidates without comparison and runtime test. Known Stage18B baseline: `EK ENB 3.0_src(20261203-153045).zip`, SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`. Reopen that exact archive or a newer user upload before any Smali changes. Next: inspect Probe/MaskCache and asset-index signatures, then add narrow family/mask dispatch. See the updated [161-mask batch audit](weaponfx/WEAPONFX_WFXM_BATCH_161_A56_2026-12-04.md).


### WeaponFX source baseline uploaded and inspected — 2026-12-04

- Exact uploaded `EK ENB 3.0_src.zip` SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`; 5,052 ZIP entries; 4,825 Smali files; ZIP CRC PASS.
- This differs from the previously documented Stage18B source SHA `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`; use the newly uploaded archive as the exact baseline for subsequent WeaponFX edits.
- Current Probe supports only male mainhand Zweihander and Shortbow. `CharacterSheet.A()` returns `mainhand_` + equipped main-hand sprite name. `WeaponFXMaskCache` is fixed to Zweihander 9×11; Shortbow has separate main/ranged caches selected by texture width. There is no universal 161-mask dispatch yet.
- Source archive contains no WFXM asset files; the generated WFXM batch must be overlaid separately into the decoded APK assets tree.
- Offhand is not exposed by `CharacterSheet.A()`; inspect its separate draw path before integrating offhand masks. Preserve the existing Shortbow path until its A>=32 vs EWW A>=56 candidates are compared.
- Detailed inspection: [WeaponFX runtime baseline audit 2026-12-04](weaponfx/WEAPONFX_RUNTIME_BASELINE_AUDIT_2026-12-04.md).


## WeaponFX asset resolver audit — 2026-12-04

Detailed report: [WeaponFX asset mapping and resolver audit](weaponfx/WEAPONFX_ASSET_RESOLVER_MAPPING_AUDIT_2026-12-04.md).

- Cross-checked the 161 WFXM manifest basenames against the actual `composite.zip` PNG entries: 161/161 exact matches; 139 source atlases are 1260×1540 (9×11), 22 are 560×700 (4×5); zero dimension mismatches.
- Exact uploaded Smali baseline remains `EK ENB 3.0_src.zip`, SHA-256 `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`.
- Offhand path is source-confirmed: `CharacterSheet.F()` returns `offhand_<sprite>` when a non-two-handed mainhand is equipped; `Player.W()` inserts offhand before head and mainhand after head into `Character.spriteIndex`. Both can use the existing post-draw hook with side-specific resource resolution.
- Critical resolver finding: `GameAssets.b(String)` is not a pure lookup. On a missing AnimationLoader entry it constructs an AnimationSet but returns -1 on that first lazy-load path. A per-frame FX resolver must scan already-loaded `AnimationLoader.a` names without side effects.
- Generic frame mapper must validate live Texture dimensions (1260×1540 or 560×700), region 140×140, grid alignment, UV cell and flip flags. Destination rectangle signs remain independent of UV flips.
- No Smali changes or APK build/test yet. Next: implement/test pure resolver and frame mapper, then wire generic mainhand while preserving accepted Zweihander and Stage18B Shortbow branches.


## 17. WeaponFX Stage 19A — frame mapper helper (2026-12-04)

Current WeaponFX source baseline is the separately uploaded `EK ENB 3.0_src.zip`, SHA-256 `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c` (5,052 entries; 4,825 Smali files; CRC passed). This is a separate WeaponFX baseline and does not replace the historical ItemManager source baseline recorded above.

- New helper candidate: `WeaponFX_FrameMapper_Helper_Candidate_2026-12-04.zip`, SHA-256 `8520269c76e2c2af22f6b0abeb2cf396322ac16827074f25727c6c78e5df118c`.
- Adds `WeaponFXFrameMapper.map(TextureRegion)I`, a pure mapper returning frame index and UV flip bits; ranged layout is separately flagged.
- Accepts only 1260x1540 (9x11) and 560x700 (4x5) atlases with 140x140 regions and grid-aligned one-cell UV spans.
- Static branch/register/API checks PASS. No Smali assembler, APK build, install, or device test.
- Not yet wired into Probe. Existing Shortbow and Zweihander branches remain untouched.
- Detailed contract and limitations: [WeaponFX Stage 19A frame mapper](weaponfx/WEAPONFX_STAGE19A_FRAME_MAPPER_2026-12-04.md).
- Next: side-effect-free resolver against already-loaded AnimationLoader entries, then generic mainhand integration. Offhand only after mainhand regression is clean.


## WeaponFX universal asset lookup — Stage 19A/19B (2026-12-04)

Current exact Smali input for this WeaponFX workstream:
- User-uploaded `EK ENB 3.0_src.zip`
- SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`
- 5,052 ZIP entries; 4,825 Smali files; ZIP integrity passed.

Completed candidates:
- Stage19A `WeaponFXFrameMapper.smali`: maps a live TextureRegion to frame index, UV flip flags and 9x11/4x5 layout bit. Candidate archive: `WeaponFX_FrameMapper_Helper_Candidate_2026-12-04.zip`.
- Stage19B `WeaponFXAssetResolver.smali`: resolves the exact already-loaded composite AnimationSet key from Character.spriteIndex slot, checking mainhand and offhand identifiers. Candidate archive: `WeaponFX_AssetResolver_Candidate_2026-12-04.zip`.

Stage19B resolver contract:
- `WeaponFXAssetResolver.resolve(Character, int slot): String`
- Returns the exact `composite/<gender>_<hand>_<spriteId>` key only if the AnimationSet index stored in that exact spriteIndex slot resolves to a matching AnimationSet.name.
- Reads CharacterSheet.A()/F(), Character.j0(), Character.spriteIndex, AnimationLoader.a and AnimationSet.name.
- Does not call `GameAssets.b()`, create AnimationSet objects, or mutate loader state.
- Mainhand and offhand are distinguished by the exact key and slot match.

Static validation:
- All referenced fields/methods checked against the uploaded baseline.
- Branch targets resolve; register references fit declared locals.
- No APK build, install, launch, or device test was performed.
- Neither helper is yet wired into WeaponFXLayerProbe. Existing Zweihander and Shortbow paths remain unchanged.

Next:
1. Add a narrow generic mainhand dispatch in WeaponFXLayerProbe using AssetResolver + FrameMapper.
2. Implement a per-asset WFXM cache that validates header/grid/frame count and never shares mutable mask state across different equipment keys.
3. Implement UV flips in local mask coordinates while preserving signed destination rectangle transforms.
4. Keep Shortbow's specialized renderer and accepted Zweihander path until generic regression checks pass.
5. Add offhand dispatch after generic mainhand is stable.

Detailed Stage19A/19B audit: `docs/weaponfx/WEAPONFX_STAGE19B_ASSET_RESOLVER_2026-12-04.md`.


## WeaponFX runtime development — Stage 20A (2026-12-04)

Exact current source for this workstream remains the user-uploaded `EK ENB 3.0_src.zip`, SHA-256 `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c` (5,052 ZIP entries; 4,825 Smali files; CRC passed).

Candidate helpers now prepared:
- Stage19A `WeaponFXFrameMapper.smali`: live TextureRegion → frame index + UV flip flags + atlas layout.
- Stage19B `WeaponFXAssetResolver.smali`: read-only exact AnimationSet lookup for current Character.spriteIndex slot; no GameAssets.b() lazy-load side effect.
- Stage20A `WeaponFXGenericMaskCache.smali`: per-resource WFXM byte cache and per-resource/frame/grid decoded point cache; validates 9×11 and 4×5 WFXM v1 assets.

Stage20A validation:
- 161/161 WFXM assets passed exact header/layout/file-length checks.
- 14,201 total frame slots decoded; 339,031 opaque points recovered, matching batch aggregate.
- 139 9×11 assets; 22 4×5 assets.
- Static branch/register/API checks passed.
- No Smali assembler was available, so Stage20A is not assembler-verified.
- No APK build, install, launch or device test.

**None of the Stage19A, Stage19B or Stage20A helper-only candidates should be installed alone.** They are not yet wired into `WeaponFXLayerProbe` or a generic renderer. Existing Zweihander and Shortbow paths remain unchanged.

Detailed audit: [WeaponFX Stage20A generic mask cache](weaponfx/WEAPONFX_STAGE20A_GENERIC_MASK_CACHE_2026-12-04.md).

Next implementation:
1. Build the generic renderer around AssetResolver + FrameMapper + GenericMaskCache.
2. Apply UV flips to local mask coordinates while preserving signed destination rectangle transforms.
3. Keep DynamicLight disabled for the generic branch until centroid transforms use the same UV mapping.
4. Integrate a narrow mainhand branch only; add offhand after mainhand regression checks.
5. Produce one combined patch with only changed/new files and clearly label it as installable only after assembler validation.


### WeaponFX Stage 20A correction (2026-12-04)

A review of the Stage20A generic WFXM cache candidate found a local-register lifetime bug in `getOpaquePoints()`: the validated WFXM byte-array reference was overwritten by the point-cache lookup result. On a point-cache miss, the decoder could therefore read from null.

Corrected candidate:
- `WeaponFX_GenericMaskCache_Stage20A_R1_Correction_2026-12-04.zip`
- SHA-256: `141a2bdaefe57d6304a9b9fb6763c2824c8c2c766cfe593958dadcd31505f533`
- Keeps WFXM bytes in v5 and point-cache lookup/result in v6 throughout decode.
- Does not change WFXM format, keys, bit order, or renderer behavior.

Do not install this helper by itself. It is not integrated into WeaponFXLayerProbe. No Smali assembly, APK build, install, launch, or device test was performed. The prior Stage20A candidate is superseded by this correction.

Next: create a generic renderer that consumes AssetResolver + FrameMapper + corrected GenericMaskCache; preserve the existing Zweihander and Shortbow branches. DynamicLight remains disabled in the generic path until its centroid transform is verified against UV flips.


## WeaponFX Shortbow mask replacement — Stage18B asset update (2026-12-04)

The user reported that the existing Shortbow mask appearance is poor and chose to replace it with the newer A56-generated masks. The current Stage18B runtime already references the exact paths, so this is an asset-only replacement:
- `assets/weaponfx/male_mainhand_shortbow.wfxm` — 9x11, 99 frames, A56, 65 active frames, 1,053 set bits.
- `assets/weaponfx/male_mainhand_shortbow_ranged.wfxm` — 4x5, 20 frames, A56, 20 active frames, 403 set bits.
- Patch: `WeaponFX_Shortbow_Mask_Replacement_A56_2026-12-04.zip`
- SHA-256: `43457cba9362496669a4b87d7a406953842428fdc22707ac3c71e415bf4fc73a`
- No Smali changes; only two WFXM files plus README.
- Existing paths verified in `ShortbowMaskCacheMain.smali` and `ShortbowMaskCacheRanged.smali`.
- No APK build or device test yet. This is the next appropriate asset-only candidate to test. Female masks are not included because current Stage18B dispatch is male-only.
- Detailed audit: `docs/weaponfx/WEAPONFX_SHORTBOW_MASK_REPLACEMENT_A56_2026-12-04.md`.


### WeaponFX Shortbow ranged mask loader fix (2026-12-04)

Root cause found after the user reported that the draw/shot mask did not connect: `ShortbowMaskCacheRanged.load()` expected WFXM columns=9 and rows=11, copied from the main atlas, while the actual ranged A56 mask header is 4x5. The existing ranged `frameIndex()` already maps 4x5 correctly, but the loader rejected the asset before decoding.

Fix:
- Patch: `WeaponFX_Shortbow_RangedMask_HeaderFix_2026-12-04.zip`
- SHA-256: `3f75a5a3667c50ba82dbffb790807d7ad785a11621abe3bbf55322eb92b84d4d`
- Only `ShortbowMaskCacheRanged.smali` plus README.
- Changes expected columns 9→4 and rows 11→5. Main cache, renderer and A56 masks unchanged.
- Must be applied together with the previously supplied A56 Shortbow asset replacement.
- Static label/register checks and ZIP CRC pass. No assembly/build/device test.
- Detailed audit: `docs/weaponfx/WEAPONFX_SHORTBOW_RANGED_HEADER_FIX_2026-12-04.md`.

## WeaponFX mass mask integration — latest checkpoint (2026-12-04)

**Previous active WeaponFX source at 2026-12-09:** user-provided `EK ENB 3.0_src.zip`, SHA-256 `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c` (5,052 ZIP entries; 4,825 Smali files; CRC PASS). This was the previous WeaponFX baseline; it is superseded for current Spirit work. Do not replace the ItemManager source/hash recorded at the top of this document.

**Latest active WeaponFX source inspected for Spirit v0.1 (2026-12-10):** user-provided `EK ENB 3.0_src.zip`, SHA-256 `9edd07541aae8fbf2a7086733ed52fb77c53c42930db38824e3e36813c75777e` (5,085 ZIP entries; 4,857 Smali files; CRC PASS). This exact archive is the base for the Spirit v0.1 patch.

- Mass batch: `WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip`, SHA-256 `c25e8aaee1f832c63aab05426febb1e845fa9b0ec33f12974e150f6d2f5430d6`. 161 masks structurally PASS: 139 Main 9×11, 22 Ranged 4×5; all 161 exact same-stem composite PNG mappings; 9,298 active frames and 339,031 set bits.
- Candidate helpers: `WeaponFXAssetResolver` SHA `497c92f39d0dc0cf834bf0149c7d0d6d0a6baa4722af60d9035242b10df39de0`; `WeaponFXFrameMapper` SHA `8520269c76e2c2af22f6b0abeb2cf396322ac16827074f25727c6c78e5df118c`; GenericMaskCache Stage20A R2 SHA `3ba52d691988d1cd32311aaa6eef4311dfcd06cfeba0e24662c5945e5b8e8b95`.
- Python UV/layout model: 56,804 cell/orientation cases across all 14,201 cells and four UV orientations; 0 failures. This does not execute Smali.
- Shortbow R1 HeaderFix was user-tested successfully. Latest supplied log confirms Main and Ranged masks load, Ranged cache hits, and nonzero points on Ranged frames 8–11. Earlier header-validation failure in the same log is pre-fix history. Do not modify the working combat/movement state switching.
- Generic runtime integration is NOT complete. Existing Probe only dispatches dedicated Shortbow and Zweihander paths; existing LayerRenderer is coupled to the old fixed Zweihander cache. Next: generic coordinate transform + renderer, then minimal Probe fallback, initially test male mainhand battleaxe. Offhand follows after mainhand.
- Keep Shortbow and Zweihander specialized paths unchanged until generic regression tests pass. Do not claim all 161 masks are runtime-integrated.
- Dynamic-light centroid cache uses point-array identity; generic transformed arrays must be stable/cached per resource+frame+flip or use a centroid-only transform to avoid per-frame recalculation. No generic Smali assembly, DEX/APK build, install or device test has been performed.
- Full checkpoint: [WeaponFX generic mask integration status](weaponfx/WEAPONFX_GENERIC_MASK_INTEGRATION_STATUS_2026-12-04.md). Reproducible batch validator: [weaponfx_validate_wfxm_batch.py](../tools/weaponfx_validate_wfxm_batch.py).



## WeaponFX Stage 21 — stable UV mask transform helper (2026-12-04)

- Added candidate helper `WeaponFXMaskTransform.getPoints(path, frame, columns, rows, flipX, flipY)`, packaged in `WeaponFX_MaskTransform_Helper_Stage21_2026-12-04.zip`.
- Patch SHA-256: `21c98d4b7ca9a75110553253e796a68d15c43b7a5b2e9c541ff37392ee4ec707`.
- Applies UV flips independently to packed 140×140 mask points while preserving `(y << 16) | x`. Destination rectangle signs remain independent.
- Transformed point arrays are cached by resource/frame/grid/flip tuple and remain reference-stable for DynamicLight centroid caching. Cache is bounded to 256 entries and clears when full.
- Python model check: all four flip combinations across 19,600 coordinates each passed (78,400 coordinate cases). Static source review passed.
- Helper-only candidate: no Smali assembly, DEX/APK build, install or device test. Not wired into Probe; do not install alone as a generic WeaponFX integration.
- Detailed contract: [WeaponFX Stage 21 mask transform](weaponfx/WEAPONFX_STAGE21_MASK_TRANSFORM_2026-12-04.md).
- Next: implement generic layer renderer consuming AssetResolver + FrameMapper + GenericMaskCache + MaskTransform; preserve existing Shortbow/Zweihander branches; then test only male mainhand battleaxe.


## WeaponFX Stage 22 — Generic Layer Renderer candidate (2026-12-04)

- Added `WeaponFXGenericLayerRenderer.smali` as a separate candidate; archive `WeaponFX_GenericLayerRenderer_Stage22_Candidate_2026-12-04.zip`, SHA-256 `de554633894cac54c0060fc8c4b22096a1b9bc3c5be99be679e1288166948ff4`.
- Entry point: `draw(Batch, TextureRegion, dstX, dstY, dstWidth, dstHeight, compositeKey)`. It derives `weaponfx/<basename>.wfxm` relative to LibGDX internal assets. Do not prefix with `assets/`.
- Uses FrameMapper + MaskTransform + GenericMaskCache; retains the 108-particle fire_small animation and sends stable transformed points to DynamicLight.
- Static structural validation: branch labels resolved, no duplicate labels, `.locals 16` with max local v15, helper descriptor and asset path checked; ZIP CRC passed.
- Requires AssetResolver, FrameMapper, GenericMaskCache Stage20A R2, MaskTransform Stage21 and existing renderer dependencies.
- Candidate only: no Smali assembly, DEX/APK build, install, launch or device test. Not wired into Probe; not installable alone. Existing Shortbow/Zweihander branches unchanged.
- Detailed contract: [WeaponFX Stage 22 generic layer renderer](weaponfx/WEAPONFX_STAGE22_GENERIC_LAYER_RENDERER_2026-12-04.md).
- Next: review the complete helper chain, then add a narrow Probe fallback for male mainhand battleaxe only.


## WeaponFX Stage 23 — first generic mainhand integration candidate (2026-12-04)

- Combined helper-chain + narrow Probe candidate: `WeaponFX_Generic_Mainhand_Battleaxe_Stage23_Candidate_2026-12-04.zip`.
- SHA-256: `8ba36004233ba154b927b70564cb8e1e9ca1056df3523b6935230c026e91df13`.
- Base remains user-uploaded `EK ENB 3.0_src.zip`, SHA-256 `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`.
- Adds AssetResolver, FrameMapper, GenericMaskCache Stage20A R2, MaskTransform Stage21, GenericLayerRenderer Stage22, and one Battleaxe-only WFXM asset. Modifies Probe with exact male mainhand Battleaxe dispatch and resolver-key equality check.
- Existing Shortbow/Zweihander branches and old renderer are unchanged; no offhand or other weapon is activated.
- Static branch/register/path checks and ZIP CRC pass. No Smali assembly, DEX/APK build, install, launch or device test. Candidate only.
- Detailed audit and test plan: [WeaponFX Stage 23 Battleaxe integration candidate](weaponfx/WEAPONFX_STAGE23_BATTLEAXE_INTEGRATION_CANDIDATE_2026-12-04.md).
- Next: user-side assembler/APK build, then main menu launch and male Battleaxe idle/attack visual checks before widening dispatch.


### WeaponFX Stage 23 R1 — Apktool M register correction (2026-12-04)

- User's Apktool M 2.4.0-261120 build reported invalid v16 in `WeaponFXGenericLayerRenderer.smali` and `WeaponFXMaskTransform.smali`.
- Root cause: high parameter aliases were used in ordinary fixed-format invoke operands (35c).
- Corrected archive: `WeaponFX_Generic_Mainhand_Battleaxe_Stage23_R1_RegisterFix_2026-12-04.zip`, SHA-256 `06c6dd1e44ea025be43141a5eaa9fc8b4d1524d1163db66fadbb86a9799084be`.
- GenericLayerRenderer now copies p6 to a low local before String.substring; MaskTransform copies p0..p5 to low locals using move/from16.
- Static checks: ZIP CRC, unique/resolved labels and physical register bounds for ordinary invoke operands PASS.
- No assembler or APK build was run here. User must rebuild with R1; no runtime validation yet.
- Detailed record: [Stage23 R1 register fix](weaponfx/WEAPONFX_STAGE23_R1_REGISTER_FIX_2026-12-04.md).


### WeaponFX Stage 23 R2 — signed lit16 correction (2026-12-04)

- User's Apktool M build reported `Invalid literal value: 65535. Must be between -32768 and 32767` in `WeaponFXMaskTransform.smali`.
- Root cause: `and-int/lit16 ..., 0xffff` used an unsigned 65535 value outside signed 16-bit literal range.
- R2 replaces it with `const v15, 0xffff` + `and-int/2addr v15, v13`; coordinate and flip semantics are unchanged.
- Patch: `WeaponFX_Generic_Mainhand_Battleaxe_Stage23_R2_LiteralFix_2026-12-04.zip`, SHA-256 `29dfbe60d7ce72dfbb6d371b457c8380a574ab1f6043d0c589f0ea70336fb4df`.
- Static checks PASS: ZIP CRC, labels, fixed-list invoke register bounds and signed lit16 bounds.
- No assembler/APK/device validation by assistant. Replace R1 with R2 and rebuild.
- Detailed report: [Stage 23 R2 literal fix](weaponfx/WEAPONFX_STAGE23_R2_LITERAL_FIX_2026-12-04.md).


## WeaponFX Stage 24 — ranged mask path correction (2026-12-05)

- New effective source baseline supplied in this dialogue: `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`.
- Matching WFXM resource archive: `weaponfx.zip`, SHA-256 `9c9933c2ccbb62797ba977d5efa847f65e980ef084f974ef6386a5fcedc94101`.
- Confirmed ranged-path bug: `CharacterSheet.A()` returns the equipped `mainhand_<weapon>` key; `WeaponFXFrameMapper` detects 4×5 ranged atlas layout, but `WeaponFXGenericLayerRenderer` did not append `_ranged` when constructing the WFXM resource path. The cache then tried to validate a 9×11 main mask as 4×5 and rejected it.
- Candidate patch: `WeaponFX_RangedMaskPath_Fix_v1.zip`, SHA-256 `5904f04e616c5a39676657588310f49cdd63a13ce7b597b7902fc06ff56b79a2`. Contains exactly one replacement: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`.
- Fix appends `_ranged` only when the decoded layout has 5 rows (4×5); 9×11 main paths remain unchanged. Existing ranged aliases for Longbow, Greatbow, and Shortbow are reused.
- Clarification: male Longbow main alias to male Arba is not a defect in the supplied resources: `male_mainhand_longbow.wfxm` and `male_mainhand_arba.wfxm` are byte-identical.
- Static checks PASS: six canonical ranged aliases and their WFXM headers/sizes, main Longbow header/size, exact one-file ZIP contents.
- No Smali assembler was available; no DEX/APK build, install, launch, or device test was performed. Candidate awaits user-side build and gameplay verification.
- Full audit and test plan: [WeaponFX Stage 24 ranged mask path correction](weaponfx/WEAPONFX_STAGE24_RANGED_MASK_PATH_FIX_2026-12-05.md).
- Next: test Longbow idle vs ranged pose, then Greatbow and female Shortbow regression. Continue Wand frame-by-frame shadow-point review separately.


## WeaponFX Stage 24 runtime confirmation + Wand shadow cleanup v1 (2026-12-05)

- User confirmed in-game: Longbow ranged/combat mode works perfectly after `WeaponFX_RangedMaskPath_Fix_v1.zip`. Stage24 ranged path issue is now user-confirmed fixed. Preserve the working renderer path.
- Wand issue remains separate: fire particles are visible over the character shadow.
- WFXM v1 stores only 1 bit per pixel. `WeaponFXGenericMaskCache.getOpaquePoints()` emits a particle sample for every set bit; EWW intensity/weight are not retained by WFXM.
- Conservative asset-only candidate created: `WeaponFX_Wand_ShadowCleanup_Candidate_v1.zip`, SHA-256 `7c78203c6beafe66045e00fce7efc5fb93b26441a60b893d583dc286d1e5d72c`.
- Contains exactly two replacements: `weaponfx/male_mainhand_wand.wfxm` and `weaponfx/female_mainhand_wand.wfxm`.
- Filter: remove only TXT points with local Y >=115 and intensity <0.15. Removed 71 male bits (637→566) and 130 female bits (950→820). All 62/65 active frames remain non-empty; no retained high-intensity TXT point shares a removed pixel.
- WFXM headers and file sizes remain unchanged (9×11, 140×140, 242,562 bytes each). ZIP CRC and structural checks PASS.
- Candidate has not been installed or tested in-game. It may also remove some legitimate dim edge points; treat it as a conservative test candidate, not final approved geometry.
- Detailed report: [Wand shadow cleanup candidate v1](weaponfx/WEAPONFX_WAND_SHADOW_CLEANUP_CANDIDATE_V1_2026-12-05.md).
- Current uploaded source baseline used for this Wand candidate: `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`; WFXM archive SHA-256 `9c9933c2ccbb62797ba977d5efa847f65e980ef084f974ef6386a5fcedc94101`.
- Next: install only the two Wand WFXM replacements, test male/female idle and movement. If shadow sparks remain, identify remaining points from runtime screenshot/log; do not increase a global Y or intensity cutoff without frame evidence.

## WeaponFX Wand shadow issue — CLOSED by user-provided corrected masks (2026-12-05)

**User confirms:** shadow sparks are removed in the corrected male and female Wand masks. The issue is closed. Treat these two user-uploaded files as the accepted reference assets; do not continue the earlier speculative cleanup or reopen the issue unless a new regression is reported.

Accepted files:
- `male_mainhand_wand.wfxm` — 242,562 bytes; SHA-256 `0d39f13edf961a1711bc72054990865cdf3455939fa6f47b4784a09c0e385116`.
- `female_mainhand_wand.wfxm` — 242,562 bytes; SHA-256 `d1978d999d02a6cea710a259ab387bfc6bf9440a120dce7573a4a06fed3e1aae`.

Both retain the WFXM v1 9×11 header/layout. These hashes identify the user's corrected final assets. No Smali change, APK build, or independent device test was performed by the assistant. The visual/runtime confirmation is the user's report.

The earlier `WeaponFX_Wand_ShadowCleanup_Candidate_v1` and manual `FemaleWand..._v2` attempts did not resolve the visible issue and are superseded. Do not use them as the accepted Wand masks.

Detailed history: [Wand shadow cleanup candidate v1 and closure](weaponfx/WEAPONFX_WAND_SHADOW_CLEANUP_CANDIDATE_V1_2026-12-05.md).


## WeaponFX elemental motion continuation — 2026-12-05

- Current inspected WeaponFX source: user-provided `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`; 5,063 ZIP entries / 4,836 Smali files; Python ZIP CRC PASS.
- The existing `WeaponFXParticleMotion.horizontal(String,int,float)` and `vertical(String,int,float)` are generic sinusoidal trajectory functions with Shortbow/Battleaxe amplitude adjustments. They do not accept an element ID.
- `WeaponFXMotionProfile.scale(String,int)` provides deterministic per-weapon/per-particle/channel multipliers (global angular speed and phase/X/Y/size channels). It is a variation generator, not an elemental physics/lifecycle generator. Preserve and reuse it.
- `WeaponFXGenericLayerRenderer` currently selects `GameAssets.s[12]` (`fire_small`) and calls the generic motion functions. Its entry point has no DamageType/profile argument. Therefore, motion changes alone cannot enable non-Fire elements; element classification and effect-source selection must also be wired.
- Current DamageType enum order verified in this source: Normal=0, Fire=1, Cold=2, Shock=3, Death=4, Toxic=5, Spirit=6. `Damage.a(String)` token mapping verified: f→Fire, c→Cold, s→Shock, d→Death, t→Toxic, sp/p→Spirit; unknown→Normal.
- Design decision: preserve Fire's current behavior and the confirmed Longbow path. Add element-specific motion laws above the existing deterministic variation helper; independently add per-element effect-source selection. Do not infer element from sprite color/name.
- Motion design targets: Cold = crystal drift/rotation and sliding fragments; Shock = sparse abrupt impulses/branching arcs; Toxic = slow buoyant expansion/curl/dispersion; Death = intermittent inward pull and unstable releases; Spirit = smooth orbital arcs and luminous pulses. These are design targets, not implemented code.
- Detailed audit: [WeaponFX elemental motion architecture audit](weaponfx/WEAPONFX_ELEMENTAL_MOTION_ARCHITECTURE_AUDIT_2026-12-05.md).
- No Smali edits, assembler, APK build/install or device test in this checkpoint.
- Next: trace exact WeaponStats primary/secondary damage classification at the generic renderer call site; define a backwards-compatible element-profile input; then implement and Python-simulate distinct motion laws while reusing `WeaponFXMotionProfile`. Do not modify the working Fire/Longbow paths.


### WeaponFX elemental classification hook trace — 2026-12-05

- Further source trace confirms `CharacterSheet.L():WeaponStats` returns `hardcoded_weapon` if present, otherwise `CharacterInventory.j()`. The latter reads `slot_mainhand`, resolves the Item through `Rules.c(itemId)`, and returns its `weaponStats`.
- `WeaponFXLayerProbe.inspect(...)` is called from two render-loop sites in `Character.smali`; it already validates the mainhand sprite key and exact AnimationSet slot. It currently passes geometry/key only to GenericLayerRenderer.
- `WeaponEnchantmentFXSmaliRuntime.draw()` already demonstrates the mainhand classification path: primary `damageType`; if not Fire, a valid secondary is accepted only when `has_secondary_damage=true` and `secondary_Damage>0`. That runtime path is Fire-only.
- Preferred integration seam: extend the dedicated Probe/helper path and add a backwards-compatible GenericLayerRenderer overload/helper accepting primary plus valid secondary damage IDs. Avoid modifying the original Character render loop if possible. Do not discard secondary damage; whether both element layers render simultaneously or follow a priority rule remains undecided and must be designed/tested explicitly.
- Detailed source trace appended to [elemental motion architecture audit](weaponfx/WEAPONFX_ELEMENTAL_MOTION_ARCHITECTURE_AUDIT_2026-12-05.md).
- No Smali changes, assembly, APK build/install or device test.


### WeaponFX pixel atlas loader checkpoint — 2026-12-05

- Rechecked the current source baseline: `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`.
- Audited `GameAssets.b()`: it loads internal assets through `Gdx.files.internal("data/...")` and constructs LibGDX `Texture` objects from `FileHandle`. This is the verified asset-loading convention for a separate WeaponFX atlas.
- Audited `GameAssets.c()`: it disposes owned textures. The new atlas helper must own and dispose only its own Texture; its lifecycle hook must be attached only after Gdx/files initialization and before/at game asset disposal. The exact safe lifecycle callsite is not yet integrated.
- Added standalone Java helper `WeaponFXPixelParticleAssets`: loads `data/weaponfx/particles_pixel.png`, sets Nearest filtering, validates the 13 region rectangles, exposes a 13-entry TextureRegion array, and supports idempotent load/dispose.
- Added the exact 256x256 RGBA atlas and region manifest from PixelParticle Prototype v2. Region IDs match Runtime v2 core order.
- Loader test with minimal LibGDX API stubs: PASS. Java compilation: PASS. Atlas region count/dimensions: 13/13 PASS.
- Patch archive: `WeaponFX_PixelAtlasLoader_v1.zip`; SHA-256 `0fe7d4185780ce211bf7186fd41bfb941e2df5dfda0f07068ae412bf08d07696`.
- This is a helper/asset package only. No Smali lifecycle hook, renderer integration, APK build/install or device test has been performed.
- Next: inspect the game's actual asset init/dispose call graph and select a safe one-time hook. Then add guarded Cold-only rendering through the existing Probe seam. Preserve Fire and Longbow paths unchanged.


### WeaponFX atlas lifecycle callsite trace — 2026-12-05 (continued)

- Rechecked the same baseline SHA-256: `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`.
- Exact callsites found by Python scan across all Smali entries:
  - `net/fdgames/ek/ExiledKingdoms.c()V` calls `GameAssets.b()V` at line 897, after `Assets.l()` and after game-world initialization. This is the initial load path.
  - `net/fdgames/ek/ExiledKingdoms.dispose()V` calls `GameAssets.c()V` at line 1156. This is the app-level disposal path.
  - `e/a/b/e.resume()V` calls `GameAssets.b()V` at line 3724 when the main menu resumes.
- Proposed hooks (not yet applied): call `WeaponFXPixelParticleAssets.load()Z` immediately after each of the two `GameAssets.b()` calls; call `WeaponFXPixelParticleAssets.dispose()V` immediately after `GameAssets.c()`.
- The loader is idempotent, so repeated main-menu resume should reuse its existing texture. The load method is fail-soft and validates exact 256x256 dimensions; the lifecycle hook must ignore its boolean result so an absent optional atlas cannot block startup.
- Created `WeaponFX_PixelAtlasLifecycle_v2.zip`: hardened loader, atlas, manifest, and expanded tests. Java compile PASS; loader tests PASS (pre-init fail-soft, exact dimensions, 13 regions, idempotent load, idempotent dispose, failed-candidate cleanup). SHA-256: `a65da38ff56f717587f622562b8d4d34b7c49ba546a8ace85d347abf07f42271`.
- No Smali lifecycle hooks, DEX assembly, APK build/install, or device test have been performed. Current tool environment has javac but no d8, smali, or apktool executable; do not claim a runnable integration patch.
- Next: prepare the minimal lifecycle hook patch and verify its register/try-catch placement against the current Smali baseline; then integrate the Cold-only renderer path. Preserve Fire and Longbow unchanged.


## WeaponFX Cold bow coverage, non-spiral motion and cold light — 2026-12-05

Candidate: `WeaponFX_Cold_BowMotion_Light_v1_candidate.zip`
SHA-256: `41c7428c1069aebb0809f338814521c74f505cd0a3763691ffde785e71f90c80`

Baseline: `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`.

### Large bow masks

- Added 9 WFXM resources: male/female Longbow normal+ranged, male/female Greatbow normal+ranged, plus an explicit `male_mainhand_longbow.wfxm` direct alias copy.
- Normal masks use 9x11 (99 cells); ranged masks use 4x5 (20 cells).
- Male normal Longbow aliases resolve to `male_mainhand_arba.wfxm`; this is the existing byte-identical template family, not a geometry shift. The direct Longbow alias copy is included for compatibility.
- Longbow variants within each gender resolve to canonical masks; Greatbow remains its own family.
- All WFXM payloads are copied byte-for-byte from `WeaponFX_TemplateLibrary_49_Patch_2026-12-05_2.zip` or the exact alias copy. No mask pixels were rewritten.
- `WeaponFXTemplateResolver.smali` already contains the required alias mappings; no resolver change was needed.

### Cold motion

- Fire's existing `horizontal()` / `vertical()` functions remain unchanged.
- Cold remains in the same WFXM particle loop, using the same elapsed clock, mask points, deterministic per-particle profile and 108-particle cap.
- New Cold-only `coldHorizontal()` / `coldVertical()` methods in `WeaponFXParticleMotion.smali` provide staggered directional drift and small lateral flutter. The old paired sine trajectory is bypassed only for Cold; Fire retains its previous motion.

### Cold dynamic light

- Reuses `WeaponFXDynamicLight` and its existing RayHandler lifecycle.
- Adds a separate Cold point light attached to the transformed WFXM centroid.
- RGBA approximately (0.28, 0.70, 1.0, 0.55), fixed radius 16 world units.
- Separate 150 ms stale-render cleanup; reset removes both Fire and Cold lights. Fire's warm light and radius remain unchanged.

### Patch contents and validation

- Replacements: `WeaponFXGenericLayerRenderer.smali`, `WeaponFXParticleMotion.smali`, `WeaponFXDynamicLight.smali`.
- Adds 9 WFXM paths plus `BOW_MASK_MANIFEST.md` and README.
- Python checks: per-method branch labels resolved; local register bounds pass; no invalid `const/high16` literals; WFXM headers/sizes valid and payloads byte-identical to source templates (one direct alias copy).
- No Smali assembler, Apktool build, APK install or device test was run. Candidate only; not accepted as runtime-complete.
- Keep existing dependencies: SharedFireMotion v1 Probe/ElementProfile, PixelParticle atlas helper/assets, TemplateResolver, GenericMaskCache, MaskTransform and FrameMapper.
- Do not replace Fire's specialized `WeaponFXLayerRenderer`, Glow or Longbow Stage24 ranged path.

## 49. WeaponFX Cold motion v1 device review — 2026-12-05

- Current WeaponFX source baseline for this workstream: `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`, 5,063 ZIP entries / 4,836 Smali files. This is the exact baseline used for the Cold/Bow candidate, and is distinct from older ItemManager source hashes above.
- Candidate under user review: `WeaponFX_Cold_BowMotion_Light_v1_candidate.zip`, SHA-256 `41c7428c1069aebb0809f338814521c74f505cd0a3763691ffde785e71f90c80`. It changed GenericLayerRenderer, ParticleMotion and DynamicLight and added nine WFXM resources. It was not assembled or independently runtime-tested by the assistant.
- Follow-up candidate: `WeaponFX_Cold_NewMotion_v1_candidate.zip` (user installed and supplied video `787257.mp4`). It introduces a separate Cold motion helper and changes the Cold motion call path in GenericLayerRenderer. Do not mark accepted: user reports problems; no APK build was performed by the assistant.
- Video review (14.7 s, sampled gameplay frames): the cold particles are visible, but their distribution is too broad and detached from the weapon. They form a loose, almost circular cloud around the character/weapon area; the weapon itself has a concentrated blue sprite while the tiny particles remain spread around it. The desired result remains a compact, dense, weapon-anchored pixel aura with independent restrained drift, not a character-centered halo or spiral.
- Current diagnosis is visual, not yet a proven coordinate bug. Need compare particle source coordinates and final transformed draw coordinates in the actual installed v1 Smali. Specifically verify that per-particle offsets are applied in weapon-local space before the existing WFXM-to-world transform, and that no world-space center/character anchor is added a second time.
- Do not revert to Fire's motion as the final design. Keep a separate Cold motion helper, but first model and visualize trajectories in Python against real WFXM points. Keep Fire's methods and Longbow Stage24 path unchanged.
- Next: inspect the exact installed `WeaponFX_Cold_NewMotion_v1_candidate.zip` and the previously working `WeaponFXGenericLayerRenderer.smali` supplied by the user; compare call-site coordinate conventions; prepare a corrected motion-only candidate. Keep the cold light change isolated until particle attachment is correct.
- Runtime status: Cold particles visibly render in the supplied clip; quality/attachment is not accepted. No claim of successful APK assembly by the assistant.



## 50. WeaponFX Cold motion v2 compact displacement candidate — 2026-12-05

- Inspected the exact installed candidate `WeaponFX_Cold_NewMotion_v1_candidate.zip` (SHA-256 `1f2bccb3401976e8b3e18ffaca94c1d28c29a5cf765a01f0593af5dd709ee8d3`), its `WeaponFXColdMotion.smali`, the user-supplied prior `WeaponFXGenericLayerRenderer.smali`, and the active baseline `WeaponFXLayerProbe.smali` from `EK ENB 3.0_src.zip` (SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`).
- Root cause of the broad cloud is now source-confirmed: Cold helper displacement itself is excessive, not a second application of the weapon/world transform. Horizontal offset reaches ±0.30 of frame width; vertical offset reaches about 0.28125 of frame height. Renderer first maps packed WFXM points into the supplied weapon frame rectangle, then adds helper offsets multiplied by frame width/height. Probe forwards the same x/y/width/height parameters directly; no extra character-center addition occurs in this path.
- Prepared motion-only candidate `WeaponFX_Cold_NewMotion_v2_CompactMotion_candidate.zip`, SHA-256 `77140a168defba9686638670011b951af0f7f0606388f0a1a00bbed04d687688`. It replaces only `WeaponFXColdMotion.smali` and adds README. Horizontal scale reduced from 0.30 to 0.012; vertical scale from 0.25 to 0.012 (the existing vertical phase expression now peaks at roughly 0.0135 of frame height).
- No Renderer, WFXM, atlas, dynamic-light, Fire motion, or Longbow Stage24 changes.
- Python checks: exact source diff reviewed; both helper methods' local-register bounds pass; ZIP CRC PASS. No Smali assembler, APK build, install or device test was performed. Candidate is not accepted until user-side build and visual test.
- Next: user tests this isolated motion-only candidate. Compare particle footprint against v1. If still too broad, adjust only the two amplitude constants; do not touch mask coordinates or Fire.


## WeaponFX Shock continuation override — 2026-12-06

This section is the current Shock continuation handoff and takes precedence over older Shock status snapshots below/above where they conflict. The general `Current audit source` at the top of this document refers to the historical ItemManager audit context; it is **not** the WeaponFX source baseline.

- Exact user-supplied WeaponFX source inspected on 2026-12-06: `EK ENB 3.0_src.zip`, SHA-256 `d4419d89df0c371a91384050506a084fce20ecc337c9cd53042475869a60dcfb`; 5,073 ZIP entries; CRC PASS.
- Detailed Shock handoff: [WeaponFX Shock branch geometry cold start — 2026-12-06](weaponfx/WEAPONFX_SHOCK_BRANCH_GEOMETRY_COLD_START_2026-12-06.md).
- Verified: `WeaponFXShockRuntime` draws region 3 (`px_arc_segment`) at sampled opaque mask points and region 4 (`px_arc_node`) at alternating points. The current method does not connect samples into a polyline and does not rotate segments.
- Verified: `WeaponFXGenericMaskCache.getOpaquePoints()` emits points in row-major Y-then-X order. The array is **not** a contour. Never connect adjacent returned entries directly.
- Verified: `WeaponFXGenericLayerRenderer` already dispatches to `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V`; keep this hook unless inspection proves otherwise.
- Verified: the exact source `Batch.smali` declares `draw(TextureRegion;FFFFFFFFF)V`, suitable for rotated/scaled segments when called with a correctly constructed register window.
- Important correction: the source `WeaponFXShockRuntime.draw` declares `.locals 10` with seven parameter words and accesses v14/v15, which alias p4/p5. Treat the source method as register-unsafe for further extension; do not copy it unchanged.
- Atlas regions: index 3 `px_arc_segment` at 127,1 size 72×36; index 4 `px_arc_node` at 201,1 size 24×24.
- v3.7.2 candidate ZIP SHA-256: `277f60b83c39e5e9d7800291f0f3f2e94b9c3d06ab45033bc7b4d94e33b84f38`. Static candidate only; assistant did not run Smali assembly/Apktool build.
- v3.8 candidate ZIP SHA-256: `7b8e9f62ab8ccc0e93a4b7866c890472b84e4e0e7526911ae681c7c2cef49d43`. Python byte comparison confirmed its `WeaponFXShockRuntime.smali` is identical to v3.7.2; it did not implement connected branch geometry. User reported v3.8 looked worse and main lightning branches remained static. Do not treat v3.8 as the new visual baseline.
- Next implementation: a separate `WeaponFXShockBranchRenderer.smali` that derives actual boundary pixels, chooses separated emission anchors, creates ordered animated polylines, draws rotated/scaled segments, and adds limited secondary branches. Use stable time-based phases; do not randomize every frame.
- Preserve Cold and Fire. Do not modify their runtimes/motion profiles.
- No branch renderer patch has been created yet. No Smali assembly, APK build, install or new device test has been performed by the assistant.



## WeaponFX Shock continuation override — 2026-12-07 (latest uploaded Smali)

This section supersedes the older Shock baseline and the 2026-12-06 branch-geometry status wherever they conflict. The general ItemManager audit source at the top remains historical for that workstream; it is not the current WeaponFX source.

- Latest user-uploaded archive: `EK ENB 3.0_src.zip`
- SHA-256: `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`
- 5,076 ZIP entries; Python `ZipFile.testzip()` PASS.
- Detailed audit: [WeaponFX current Smali source audit — 2026-12-07](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).
- Current `WeaponFXShockRuntime` already calls `WeaponFXShockBranchRenderer.getBoundaryPoints([I)[I`, then samples boundary points and draws isolated region-3 segments and alternating region-4 nodes under one shared periodic visibility gate (idle 760 ms / attack 360 ms; visible window 145 ms).
- `WeaponFXShockBranchRenderer.smali` is already present, but currently implements boundary extraction only. It does not construct or animate connected branches.
- `WeaponFXShockArcBurstRuntime` is already called separately by `WeaponFXGenericLayerRenderer`. It schedules short bursts and emits 3–8 particles from atlas region 2 with independent burst timing. It is the existing attack-particle path to inspect/reuse, not an idle branching network.
- `WeaponFXShockMotion` provides sinusoidal point offsets used by the burst runtime; it does not manage branch topology.
- Current Cold reference is `smali/net/fdgames/mod/weaponfx/particles/WeaponFXColdParticleRuntime.smali`: 108 particle slots, individual position/velocity/age/lifetime/size, per-particle alpha, mask-based spawn and Batch color save/restore.
- Fire reference is `smali_classes2/net/fdgames/mod/weaponfx/procedural/ProceduralFireRuntime.smali`; note its `smali_classes2` root. Preserve Fire and Cold unchanged.
- User-provided screenshots/runtime report: Shock pixels are visible on the weapon, but all points appear and disappear synchronously. Treat this as a timing/activation problem, not a missing effect.
- Agreed direction: idle mode should grow a small cyan/blue/white pixel network progressively from boundary roots. Child nodes/branches activate after their parent; each node/branch has its own phase and fade. Attack mode should use short-lived blue/cyan/white pixel bursts because attack windows are too brief for full branch growth. Do not require smooth long lightning sprites in the first experiment.
- Keep the existing GenericLayerRenderer dispatch and Fire/Cold untouched. Use a separate Shock state/runtime. Python static audit and ZIP validation required; user performs Apktool/DEX build and device testing.
- No Smali modification or patch ZIP was made during the 2026-12-07 source audit. No assembly/build/install was performed by the assistant.


### WeaponFX Shock idle pixel stagger v1 candidate — 2026-12-07

- Candidate ZIP: `WeaponFX_Shock_IdlePixelStagger_v1_candidate.zip`
- SHA-256: `120332069b9e0425e0fd076c2ab4512f0f75541dc022c8bda107216a272c0384`
- Based on latest uploaded archive SHA-256: `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`.
- Replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockRuntime.smali`.
- Idle effect: up to 72 boundary pixels, region 2 (`px_frost_pixel)) tinted cyan/blue with occasional white glints; deterministic per-coordinate phase advances every 48 ms; individual fade windows replace the shared global idle flash.
- Attack: idle renderer exits immediately when attack flag is set; existing `WeaponFXShockArcBurstRuntime` remains called next by the unchanged GenericLayerRenderer.
- Python static validation passed: archive/hash/CRC, verified method signatures, local-register bounds, branch labels and six-word Batch.draw range. Patch ZIP contains only replacement Smali + README.
- This is a candidate for visual testing, not finished explicit branch growth. No assembler/Apktool build/install/device test was performed by the assistant.
- Preserve Fire, Cold, masks, GenericLayerRenderer and ShockArcBurstRuntime.
- Detailed implementation notes: [Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).


### WeaponFX Shock v3.10 — disable legacy synchronous flash (2026-12-07)

- Latest source remains `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`.
- Root cause confirmed: GenericLayerRenderer calls both `WeaponFXShockRuntime.draw` (legacy full-contour synchronous flash) and `WeaponFXShockArcBurstRuntime.draw` (independent short micro-arcs). v3.9 only filtered the legacy layer to boundary points; it did not remove its shared timing gate.
- Candidate: `WeaponFX_Shock_v3_10_DisableLegacySynchronousLayer_candidate.zip`, SHA-256 `925e9e4e0d27e9ef81d8b4a0974f240ab856a31184a686c805a8263e1db5e207`.
- Replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockRuntime.smali` with a no-op draw method. The dispatch and `WeaponFXShockArcBurstRuntime` remain untouched; expected result is removal of the old synchronized flash while retaining the detached micro-arcs.
- Python verified the exact dispatch sites, source signature, base archive hash, and patch ZIP CRC. No assembler, Apktool/DEX build, APK installation, or device test was performed. This is a candidate pending user-side build and visual confirmation.
- Detailed source evidence: [WeaponFX Shock current source audit — 2026-12-07](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).


### WeaponFX Shock v3.11 — denser/longer micro-arcs (2026-12-07)

- Candidate: `WeaponFX_Shock_v3_11_DenseLongerMicroArcs_candidate.zip`, SHA-256 `26578f3c21bca61e90faf8f9e62d48f204273d7ca60413418c73e1369109e3aa`.
- Apply v3.10 first (disables legacy synchronous full-contour layer). v3.11 replaces only `WeaponFXShockArcBurstRuntime.smali` and leaves the v3.10 no-op ShockRuntime in place.
- Idle burst interval 0.42–0.68 s -> 0.22–0.38 s; particles per burst 3–5 -> 7–11; particle capacity 8 -> 12; lifetime 0.24 -> 0.32 s; travel multiplier 22 -> 26; sprite size approx. 1.8% -> 2.75% of weapon frame.
- Python static validation passed (targeted replacements, capacity, registers, labels, ZIP CRC). No Smali assembly, Apktool/DEX build, install or device test. Pending user-side test; adjust only after normal-scale visual review.
- Detailed notes: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).


### WeaponFX Shock persistent core + gradient underlay requirement (2026-12-07)

- User reviewed video `787468.mp4`: detached micro-arcs from v3.11 are accepted. New requirement is a persistent saturated cyan/blue branching electrical layer running along the weapon itself, plus a soft elongated blue/cyan gradient underlay beneath it.
- Keep the detached micro-arcs as a separate layer. Do not modify the v3.11 `WeaponFXShockArcBurstRuntime` while implementing the weapon core.
- Verified integration seam: GenericLayerRenderer already calls `WeaponFXShockRuntime.draw(Batch,[I,FFFF,Z)V` immediately before `WeaponFXShockArcBurstRuntime.draw(...)`. Replace the v3.10 no-op ShockRuntime implementation; no additional GenericLayerRenderer hook is currently needed.
- Existing atlas regions: 3 = `px_arc_segment` (72x36), 4 = `px_arc_node` (24x24), 2 = `px_frost_pixel` (24x24). Existing `WeaponFXShockBranchRenderer.getBoundaryPoints` returns row-major boundary points only, not an ordered contour; never connect adjacent returned entries as a path.
- `WeaponFXIceGlow` currently draws one additive radial glow at the mask centroid. Its texture path is `weaponfx/weapon_glow_radial_ice_128.png`, but that PNG is not inside the inspected Smali ZIP; verify the installed asset package before relying on it. New underlay should be multiple overlapping radial stamps along the weapon's major axis, not one central spot.
- Detailed source findings and implementation requirements: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).
- Status: source audit/design only; no new branch-core/gradient patch yet, no Smali assembly, Apktool/DEX build, install or device test. Next: verify the radial PNG and Batch rotated-draw argument order, then implement the persistent core and elongated underlay as isolated helpers. Preserve v3.11 bursts, Fire and Cold.


#### Shock core implementation prep — verified details (2026-12-07)

- Verified exact SpriteBatch rotated draw signature: `Batch.draw(TextureRegion;FFFFFFFFF)V` argument order is `x,y,originX,originY,width,height,scaleX,scaleY,rotationDegrees`.
- The inspected Smali source archive contains no PNG/JPG/atlas resources. The IceGlow class references `weaponfx/weapon_glow_radial_ice_128.png`, but its presence in the installed APK is unverified; do not rely on it.
- Generated radial cyan gradient prototype `weaponfx_shock_glow_radial_128.png`, SHA-256 `79a12b2e24f376823b0ded3a1d4b4a1631725f9f731b2dd71239689fa8452463`. It is not integrated yet. If used, package at internal asset path `weaponfx/shock_glow_radial_128.png`.
- Next: implement dedicated Shock core branches from stable mask geometry and draw rotated atlas segments; implement multiple gradient stamps along the weapon's major axis using the new asset. Keep v3.11 burst renderer unchanged. No assembly/build/install/device test has been done.
- Detailed verification: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).


### Shock core follow-up source finding (2026-12-07)

- Reopened exact WeaponFX baseline `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`; ZIP CRC PASS.
- Important correction: `WeaponFXColdContour.sample([I)[F` is a random single-boundary-point sampler. It returns one normalized point and an axis-aligned normal; it is not an ordered contour and cannot generate stable connected branches. Do not use it as the Shock core path generator.
- `WeaponFXIceGlow.drawFromMask` lazily loads `weaponfx/weapon_glow_radial_ice_128.png` and draws one centroid stamp. The PNG is absent from the source ZIP and user confirms it does not yet exist. Ship the new gradient PNG with the eventual patch.
- `WeaponFXIceGlow.dispose()V` currently has no callsites in this archive. A new texture owner needs a verified disposal hook or a managed texture lifecycle; avoid an unmanaged GL texture.
- Correct next design: build one deterministic ordered path/skeleton from the occupancy mask, then reuse it for both the persistent branching core and multiple elongated glow stamps. Keep v3.11 burst runtime unchanged.
- Detailed inspection: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md). No code patch, assembler, APK build/install or device test in this checkpoint.


### Shock geometry prerequisite: WFXM samples absent from Smali source archive (2026-12-07)

- Rechecked `EK ENB 3.0_src.zip`: zero `.wfxm` entries. WFXM files are external runtime resources loaded by `WeaponFXGenericMaskCache` through `Gdx.files.internal(path)`. The source archive is enough to verify the loader, but not to validate branch placement on real weapon silhouettes.
- Confirmed `SpriteBatch.draw(TextureRegion;FFFFFFFFF)V` argument order: x, y, originX, originY, width, height, scaleX, scaleY, rotation (degrees). Do not confuse it with the overload that adds a flip boolean.
- For reliable branch-core tuning, obtain current composite/mask archive or selected WFXM samples (e.g. dagger, staff, longbow and ranged bow frames). Until then, no claim of mask-specific geometry validation.
- Detailed source note: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).


### WeaponFX external asset archive received (2026-12-07)

- User supplied `weaponfx.zip`; SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e`; 60 entries; ZIP CRC PASS.
- Contains 57 WFXM masks and two 128×128 RGBA glow textures: `weaponfx/weapon_glow_radial_128.png` (warm/orange) and `weaponfx/weapon_glow_radial_ice_128.png` (cyan/ice). This resolves the prior missing-mask prerequisite and supplies an existing cyan glow asset; do not generate a replacement texture before testing this one.
- Includes male/female dagger, staff, wand, longbow and ranged longbow, greatbow and ranged greatbow, zweihander, shortsword, and many other weapon masks. Normal bow masks use 9×11 frames; ranged masks use 4×5 frames.
- Detailed inventory and next steps: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md). Next: parse masks using the known WFXM generator format; prototype stable weapon-local branch skeletons on dagger/staff/longbow/ranged masks and reuse the supplied ice glow texture for elongated underlay tests. Preserve v3.11 burst runtime.


### WFXM binary format inspection update (2026-12-07)

- User asset archive `weaponfx.zip` rechecked: SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e`; 60 entries; CRC PASS.
- WFXM header is 12 bytes: `WFXM`, version, frame rows, frame columns, 16-bit little-endian width=140, height=140, 16-bit big-endian frame payload length=2450. Each frame is a 140×140 one-bit plane (2,450 bytes). Standard 9×11 sheets are 242,562 bytes; ranged 4×5 sheets are 49,012 bytes.
- Initial decoded previews are very sparse point masks, not filled silhouettes. Verify the exact decoder bit order, row orientation and semantic meaning in `WeaponFXGenericMaskCache` and generator encoder before constructing branch topology. Do not treat these masks as opaque filled silhouettes based on filename alone.
- Detailed note: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).


### WFXM decoder semantics confirmed (2026-12-07)

- Inspected exact `WeaponFXGenericMaskCache.getOpaquePoints(String,III)[I` Smali implementation. Decoder is MSB-first: linear index `i=y*140+x`, bit `7-(i&7)` in byte `i>>3`; x advances fastest; set bits pack as `(y<<16)|x`.
- Optional mask flips in `WeaponFXMaskTransform` are applied as `x=139-x` and/or `y=139-y` before points reach renderers. Do not flip again in Shock geometry.
- Smali describes points as “opaque pixels”. Sample WFXM frames are sparse, but do not assume they are emission points absent generator evidence.
- 8-neighbour component counts in frame 0: male dagger 6 points/1 component; staff 15/1; longbow 33/3 (18,14,1); ranged longbow 53/2 (29,24). Keep disconnected components separate; do not connect distant clusters accidentally.
- Detailed source note: [WeaponFX Shock current source audit](weaponfx/WEAPONFX_SHOCK_CURRENT_SOURCE_AUDIT_2026-12-07.md).


### WeaponFX Shock identity bridge candidate — 2026-12-07

- Reopened the earlier uploaded `EK ENB 3.0_src.zip`; SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`, 5,076 entries, ZIP CRC PASS.
- Verified `Character.sheet.inventory.slot_mainhand`, ItemManager mainhand slot key 100, `shouldSkipInstanceId(I)Z`, and read-only `getInstanceIdIfExists(Object;II)J`.
- Candidate `WeaponFX_Shock_ItemIdentityBridge_v1_candidate.zip`, SHA-256 `2c5437e3e7eca4b5c9b0afb9084a177fe45d172de826cb692eb6cb4966d90d60`. Adds only `WeaponFXItemIdentityBridge.smali` and README. It returns 0 when identity is unavailable/ineligible and never creates an InstanceId. Not yet wired into renderer.
- Important exact-source correction: `WeaponFXLayerProbe.inspect(Character,...)` receives Character but does not pass InstanceId; `WeaponFXGenericLayerRenderer.draw(...)` has no identity parameter. Exact `:diag_empty_points` path logs and returns, so Shock needs a separate fade/update on valid empty frames. Null decode must remain distinct.
- Detailed audit: [Shock identity bridge candidate audit](weaponfx/WEAPONFX_SHOCK_ITEM_IDENTITY_BRIDGE_2026-12-07.md).
- Python source/descriptor/ZIP checks passed. No Smali assembler, Apktool/DEX build, APK install or device test was performed.
- Next: wire identity into Shock without mutable global current-item state; implement empty-frame fade and deterministic connected branch geometry. Preserve Fire, Cold and accepted v3.11 detached bursts.


### WeaponFX Shock Core skeleton masks v1 candidate — 2026-12-07

- Generated a 57-mask geometry-preprocessing candidate from the current `weaponfx.zip`. ZIP: `WeaponFX_ShockCore_SkeletonMasks_v1_candidate.zip`, SHA-256 `fece250aae8eecb0453f9f228f4328f8678c1f4d665674e49fc2515734fc9d1a`.
- For each frame, original 8-neighbour components were isolated, independently dilated by one pixel, skeletonized and encoded back into the verified WFXM format. Disconnected components are not merged. Python checked every output point lies inside the one-pixel dilation of its original frame; output ZIP CRC PASS (58 entries including README).
- Representative frame-0 skeleton counts: dagger 5, staff 7, longbow 23 (3 original components), ranged longbow 35 (2), zweihander 28, shortsword 8. The output point arrays are still row-major/unordered; runtime must traverse the skeleton graph into ordered paths.
- Short weapons need restrained local branch extension. Do not bridge separate components.
- Exact GenericLayerRenderer empty-frame branch logs and returns without dispatching Shock. A Shock-only fade/update call is needed for valid empty masks; null decode remains an error.
- Detailed audit: [Shock Core skeleton-mask preprocessing](weaponfx/WEAPONFX_SHOCKCORE_SKELETON_MASKS_2026-12-07.md).
- No Smali runtime integration, Smali assembly, Apktool/DEX build, APK install or device test yet. Preserve Fire, Cold and accepted v3.11 detached bursts.


### WeaponFX ShockCore ordered-path topology audit — 2026-12-07

- Ran a Python 8-neighbour graph/path-tracing prototype over all frames of six skeleton masks. Ordered paths are traced from vertices with degree !=2; residual cycle edges are traced separately. Disconnected components remain independent; WFXM row-major order is never treated as path order.
- All-frame scan: dagger 99 frames, avg 2.9 nodes, 0 junction frames; staff 99, avg 4.5 nodes, 2 junction frames; longbow 99, avg 16.3 nodes, 3 junction frames; ranged longbow 20, avg 29.2 nodes, 2 junction frames; zweihander 99, avg 14.7 nodes, 30 junction frames; shortsword 99, avg 6.9 nodes, 3 junction frames.
- Consequence: skeletons mostly provide a primary backbone, not a naturally branched network. Add only a small number of deterministic secondary branches, with bounded local length. Short weapons need restrained extension. Keep disconnected components separate.
- Preview: `shock_ordered_paths_frame0.png`, SHA-256 `7ed0dea65521526e5bba0de81537c20c13ef5e6111d22b8f7910008fbfbfc336`.
- Exact source correction: `WeaponFXLayerProbe.inspect(Character,...)` is Player-gated and writes static request flags before calling GenericLayerRenderer. GenericLayerRenderer receives no Character/InstanceId. Any identity handoff must be scoped/restored; avoid an unscoped global current-item field. Its valid empty-points branch skips Shock, so add Shock-only fade/update there; null decode remains distinct.
- Detailed audit: [ShockCore ordered-path topology audit](weaponfx/WEAPONFX_SHOCKCORE_ORDERED_PATHS_AUDIT_2026-12-07.md).
- No runtime patch, Smali assembly, Apktool/DEX build, APK installation or device test yet. Preserve Fire, Cold and accepted v3.11 detached bursts.


### WeaponFX ShockCore Ordered Paths WFXP v1 candidate — 2026-12-07

- Generated `WeaponFX_ShockCore_OrderedPaths_v1_candidate.zip`, SHA-256 `0cc985a3d51a7b2c1c2e86f345478a04ab5552094d7c84b5a11d7500c225a0fa`; 57 per-weapon path files plus README; ZIP CRC PASS.
- Custom WFXP v1 format: 13-byte header (`WFXP`, version, rows, columns, width=140, height=140, uint16 BE frame count, 2 reserved zero bytes). Each frame contains uint16 BE path count; each path is uint8 node count followed by x,y byte pairs. Coordinates remain in 140x140 mask-local space.
- Python independent parser audit PASS for all 57 files / 5,169 frames / 9,573 paths / 57,727 nodes. Every coordinate is within 0..139, every consecutive path edge is 8-neighbour adjacent, every file ends exactly after its declared records, header frame counts match rows*columns, and reserved bytes are zero. ZIP CRC PASS.
- This is still a geometry-data candidate only. No Smali WFXP decoder or renderer integration yet. No Smali assembly, Apktool/DEX build, APK installation or device test.
- Detailed format/audit: [ShockCore Ordered Paths format v1](weaponfx/WEAPONFX_SHOCKCORE_ORDERED_PATHS_FORMAT_2026-12-07.md).
- Next: build and test a small Smali WFXP decoder in isolation, then use it to draw the persistent core. Preserve WFXM cache, Fire, Cold and accepted v3.11 detached bursts.


### WeaponFX Shock Path Decoder v1 candidate — 2026-12-07

- Isolated Smali decoder candidate: `WeaponFX_ShockPathDecoder_v1_candidate.zip`, SHA-256 `f359c3a804cf2cfacb181ba82d87e0279c1cc15da6111cdd8c452afae006c6cb`. Adds only `WeaponFXShockPathDecoder.smali` and README.
- API `load(String,int,int):byte[]` reads WFXP using verified `Gdx.files.internal(String)` / `FileHandle.readBytes()`, validates header/layout and caches bytes by resource path. `getFrameRecord(byte[],int,int):byte[]` extracts one bounded frame record (path count + node counts + x/y pairs).
- Python independently parsed all 57 WFXP files / 5,169 frames; no truncated or trailing frame data. Static Smali checks: labels resolve; explicit register references stay within declared locals. ZIP CRC PASS.
- Not yet wired into Shock Runtime. Runtime decoder currently does not validate each coordinate or graph edge; Python validates supplied assets. No Smali assembly, Apktool/DEX build, APK installation or device test.
- Detailed audit: [Shock Path Decoder v1](weaponfx/WEAPONFX_SHOCK_PATH_DECODER_V1_2026-12-07.md).
- Preserve Fire, Cold, existing WFXM cache and accepted v3.11 detached bursts. Next: connect decoder to isolated Shock geometry/runtime, then implement identity context and empty-frame fade.


### WeaponFX ShockCore integration audit — 2026-12-07

- Completed a cross-component integration audit against the exact Smali baseline `EK ENB 3.0_src.zip` (SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`) and external `weaponfx.zip` (SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e`).
- Confirmed the live integration seam: GenericLayerRenderer resolves the canonical WFXM template, maps frame/layout/flip metadata, obtains transformed WFXM points, then dispatches ShockRuntime followed by ShockArcBurstRuntime.
- Confirmed WFXP ordered geometry audit: 57 files / 5,169 frames / 9,573 paths / 57,727 nodes; bounds, adjacency, frame counts and exact EOF pass independent Python validation.
- Skeleton masks, WFXP data, Decoder v1.2 and Path Resolver v1 remain useful; decoder/resolver are static candidates and are not wired into runtime. No assembly/build/device test.
- Integration hazards: WFXP coordinates need the same X/Y flip applied exactly once; ranged 4x5 must resolve its own WFXP; canonical resolver input must be the output of WeaponFXTemplateResolver; valid empty masks need Shock-only fade/update while null decode remains an error.
- Preserve Fire, Cold and ShockArcBurstRuntime v3.11 byte-for-byte. Core geometry must be pixel primitives, not the rejected atlas arc artwork.
- Detailed audit: [WeaponFX ShockCore integration audit](weaponfx/WEAPONFX_SHOCKCORE_INTEGRATION_AUDIT_2026-12-07.md).
- Next deliverable: integrated ShockCore runtime and minimal WFXP asset/runtime patch. No integration patch or APK build is claimed at this checkpoint.


### WeaponFX ShockCore integration candidate v0.1 — 2026-12-07

- Candidate ZIP: `WeaponFX_ShockCore_Integration_v0_1_candidate.zip`, SHA-256 `7cf73cfb17e6468e45f977c2e1851641c55cc04306277946480eb5d3e3cb6032`.
- Integrates a new pixel-only ShockCore runtime with the live GenericLayerRenderer frame metadata: canonical WFXM template, frame index, 9x11/4x5 layout, and X/Y flips. WFXP ordered paths are loaded through the decoder and rendered as cyan-tinted 1x1 pixel nodes.
- Includes 57 WFXP assets, PathResolver, hardened PathDecoder cache-grid validation, the 1x1 pixel asset, modified GenericLayerRenderer, and a disposal hook from the existing PixelParticleAssets.dispose() lifecycle.
- Includes accepted ShockArcBurstRuntime v3.11 as a separate layer. The legacy ShockRuntime dispatch is removed from GenericLayerRenderer; no separate v3.10 no-op patch is required.
- Fire and Cold runtime classes are not changed. WFXP flips are applied exactly once. Ranged assets are resolved separately via canonical `_ranged` WFXM names.
- Python static checks PASS: local register bounds, method-local branch labels, required method signatures, WFXP resource inventory (57), and ZIP CRC. Exact baseline descriptors checked for Texture(String), TextureRegion(Texture), Batch.draw/getColor/setColor and Color.cpy.
- Limitations: v0.1 draws the validated ordered skeleton paths but does not yet add secondary procedural branch growth or the elongated cyan radial underlay. The current fade method is stateless; empty frames simply draw no core pixels. Per-instance ItemManager identity is not wired.
- No Smali assembly, Apktool/DEX build, APK installation, or device test was performed. Treat as a candidate pending user-side build and visual testing.
- Next: verify assembly/build, then tune the pixel core at normal game scale; implement restrained secondary branches and elongated radial underlay without altering Fire, Cold, or v3.11 bursts.
- Detailed implementation notes: [ShockCore integration audit](weaponfx/WEAPONFX_SHOCKCORE_INTEGRATION_AUDIT_2026-12-07.md).


### WeaponFX ShockCore v0.1.3 literal-encoding hotfix — 2026-12-07

- User-side Apktool M 2.4.0-261120 build of v0.1.2 failed in `WeaponFXShockCoreRuntime.smali`: `Invalid literal value: 139. Must be between -128 and 127`.
- Exact cause: two `rsub-int/lit8` instructions used immediate `0x8b` (139) to flip WFXP X/Y coordinates around 139. The signed 8-bit literal cannot represent 139.
- v0.1.3 changes only those two instructions to `rsub-int/lit16`; the signed 16-bit literal supports 139. No coordinate logic or other runtime behavior was changed.
- Candidate: `WeaponFX_ShockCore_Integration_v0_1_3_candidate.zip`, SHA-256 `aae7a22e520a0f302f1111c4d30437d5fe6afea0731b26cbb41bbf957c19280f`; 65 entries, retaining 57 WFXP resources.
- Python static scan across all six Smali files: no out-of-range `/lit8`, `/lit16`, `const/4`, or `const/16` immediates; method-local labels pass; prior register checks retained; ZIP CRC pass.
- No Smali assembler, Apktool M, DEX/APK build, install or device test was performed by the assistant. Candidate remains pending user-side build.
- Detailed audit: [ShockCore v0.1.2/v0.1.3 register and literal audit](weaponfx/WEAPONFX_SHOCKCORE_REGISTER_AUDIT_2026-12-07.md).
- Next: build v0.1.3. If Smali assembly passes, validate in-game core pixel rendering and alignment while preserving Fire, Cold and detached Shock bursts v3.11. Do not start branch-growth/gradient work until this base integration builds and renders.


### WeaponFX ShockCore v0.1.4 runtime confirmation and v0.2.0 visual pass — 2026-12-07

- User confirmed v0.1.4 builds/launches in game. The reported earlier Smali syntax/register/literal errors were resolved sufficiently for this user-side run.
- User supplied video `787987.mp4` (~30.2 s). Review shows the WFXP marks broadly track the weapon-local geometry during the sampled pose changes, but look like sparse thin cyan dots/fragments, with insufficient visual thickness/glow and no convincing branches.
- v0.1.4 root cause: each 1x1 pixel stamp used exactly one 140th of the renderer weapon rectangle, making the result subpixel/thin at normal game scale. Its old flicker code also changed green rather than alpha.
- Prepared visual candidate `WeaponFX_ShockCore_Integration_v0_2_0_visual_candidate.zip`, SHA-256 `fca8319819ebea8e55da3313940cea2d9ce56e9267b988825464a343e1f2c934`.
- v0.2.0 keeps WFXP geometry and the existing renderer dispatch; increases core stamps to 5x5 mask-cell units, adds a radial cyan underlay stamp per ordered path node using `weaponfx/weapon_glow_radial_ice_128.png`, adds white-hot accents every fourth node, preserves/restores Batch color, and disposes the radial texture through the existing lifecycle. The radial PNG is included at the exact `Gdx.files.internal` path.
- Python static checks: six Smali files; method register directives present; new ShockCore method labels resolved; no invalid 35c high-register operands, 12x move-object operands or /lit8 values; ZIP CRC PASS; 57 WFXP assets retained.
- Not implemented: procedural secondary branches, travelling pulse, stateful fade or per-instance identity.
- No assistant-side Smali assembly/Apktool build/APK install is claimed. v0.2.0 is a visual candidate pending user-side build and runtime review.
- Detailed audit: [ShockCore v0.2.0 visual pass](weaponfx/WEAPONFX_SHOCKCORE_VISUAL_PASS_V0_2_0_2026-12-07.md).
- Next: build v0.2.0; test one short and one long weapon. Tune line thickness/glow based on normal game scale, then add bounded branches and travelling pulses. Preserve Fire, Cold and detached ShockArcBurstRuntime v3.11.


### WeaponFX ShockCore v0.2.1 contour glow correction — 2026-12-07

- User rejected the v0.2.0 per-WFXP-node radial underlay: the glow followed the lightning paths instead of softly covering the weapon silhouette.
- v0.2.1 removes that per-node glow from `WeaponFXShockCoreRuntime`.
- New `WeaponFXIceGlow.drawContourFromMask(Batch,FFFF,[I)` samples the full transformed WFXM opaque silhouette, targeting ~32 radial stamps per frame. Stamp footprint is 28% of the live weapon draw bounds, cyan-blue tint, alpha 0.07, additive blend.
- It saves/restores Batch color and all four blend factors using the same state-management pattern as the existing Cold glow.
- GenericLayerRenderer calls the contour glow once before drawing ShockCore paths. Existing Cold `drawFromMask` behavior is unchanged.
- `WeaponFXIceGlow.dispose()` is added to the existing PixelParticleAssets disposal hook.
- Fire, Cold particles, WFXP geometry, ShockCore core pixel path and detached Shock v3.11 bursts are unchanged.
- Patch: `WeaponFX_ShockCore_ContourGlow_v0_2_1_patch.zip`, SHA-256 `03d199d3468fa2da6eecd83a382b92f5f8ecd5645132cb0b1e92644ad5a7c262`. Contains only four changed Smali files and README; apply over v0.2.0.
- Static checks: ZIP CRC, method headers, branch labels, 35c register bounds, 12x register bounds and `/lit8` literal bounds all PASS.
- No assistant-side Smali assembler/Apktool build/APK install/device test is claimed. Await user-side build and visual check.
- Detailed audit: [ShockCore v0.2.1 contour glow correction](weaponfx/WEAPONFX_SHOCKCORE_CONTOUR_GLOW_V0_2_1_2026-12-07.md).
- Next: build v0.2.1 and inspect the halo on short and long weapons. Adjust contour coverage/opacity from the actual game capture before adding any further visual layers.


## 9. Historical WeaponFX ShockCore checkpoint (2026-12-07; superseded by closed checkpoint in section 10)

**Current WeaponFX source inspected:** user-provided `EK ENB 3.0_src.zip`  
**SHA-256:** `2806f13c602c46a7f202f0263dfa1c42577e1bfaea8835d01b5d291f8c7569a7`

The user confirmed the cyan block artifact is still present in an APK with v0.2.5 installed. v0.2.5 only made `WeaponFXIceGlow.drawContourFromMask()` a no-op; the other Shock layers remain dispatched.

### Current diagnosis

- `WeaponFXShockCoreRuntime.draw()` still draws each WFXP node as a 5×5 WFXM-cell stamp.
- Every fourth node also receives a 2×2 white accent.
- The WFXP geometry audit records adjacent 8-neighbor nodes. Overlapping 5×5 stamps are therefore the primary source-supported explanation for the broad cyan blocks.
- `WeaponFXShockArcBurstRuntime` remains a separate layer and is preserved. If v0.2.6 does not remove the blocks, isolate this layer next.
- Do not rewrite WFXP decoding, WFXM transforms, or the weapon coordinate mapping without new evidence.

### Prepared patch

- `WeaponFX_ShockCore_v0_2_6_CompactPixelStamp.zip`
- SHA-256: `2d1ed0e6db3ce91881c14214cee0d2642ea96022c5c2e15f1573555997fbb2b0`
- Contains only `WeaponFXShockCoreRuntime.smali` and `README_SHOCKCORE_V0_2_6.txt`.
- Core stamp reduced from 5×5 to 2×2 cells; white accent reduced from 2×2 to 1×1.
- Static ZIP/label/method checks passed. Apktool assembly, APK build, install and device test have NOT been performed by the assistant.
- Detailed audit: [ShockCore v0.2.6 compact pixel-stamp diagnostic](weaponfx/WEAPONFX_SHOCKCORE_PIXEL_STAMP_DIAGNOSTIC_V0_2_6_2026-12-07.md).

### Immediate next step

Apply v0.2.6 over v0.2.5, build with Apktool M, and test the same weapon/pose. If broad blocks disappear, the overlapping 5×5 WFXP node stamps were the cause. If they remain, isolate `WeaponFXShockArcBurstRuntime` as a separate diagnostic while preserving Fire, Cold and ShockCore.


## 10. WeaponFX Shock — CLOSED (2026-12-08)

**User runtime confirmation:** the project owner confirmed the Shock effect works after the RayHandler Micro-Arc light lifecycle fix and explicitly declared Shock closed. Do not reopen without a reproducible regression.

**Latest inspected source:** user-provided `EK ENB 3.0_src(1).zip`  
**SHA-256:** `21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0`  
**Archive:** 5,080 entries; 4,852 Smali files; ZIP CRC PASS.

### Accepted full light chain

- `GameLevelRenderer` -> `WeaponFXDynamicLight.setRayHandler(Lc/f;)V`.
- `WeaponFXDynamicLight.getRayHandler()Lc/f;` supplies the current RayHandler to `WeaponFXShockArcLightRuntime`.
- `WeaponFXGenericLayerRenderer.draw()` dispatches `WeaponFXShockArcBurstRuntime.draw(...)`.
- `WeaponFXShockArcBurstRuntime` updates the three Micro-Arc light slots and ticks the controller.
- `WeaponFXDynamicLight.tick()` independently calls `WeaponFXShockArcLightRuntime.tick()` so expiry proceeds even when the weapon renderer is not drawing.
- `WeaponFXDynamicLight.reset()` calls `WeaponFXShockArcLightRuntime.reset()` before clearing the old RayHandler reference.
- Replacing the RayHandler calls reset before storing the new handler, preventing stale PointLights from the old handler remaining in the three-slot pool.

The three-slot Micro-Arc PointLight pool and the separate bow OneLight path are distinct. Preserve both. ShockArcBurst geometry/runtime v3.11 is accepted. Fire and Cold remain unchanged. Preserve current visual settings: reduced axe/sword underlay, existing dagger and bow appearance.

Detailed closure audit: [WeaponFX Shock — closed checkpoint](weaponfx/WEAPONFX_SHOCK_CLOSED_2026-12-08.md).

### Next workstream: Poison, Spirit and Decay

The current source enum `Damage$DamageType` defines `Death` ordinal 4, `Toxic` ordinal 5 and `Spirit` ordinal 6. The requested effects are Poison, Spirit and Decay/Tlen. Treat Poison as Toxic and Spirit as Spirit. Confirm that the user's intended Decay effect corresponds to the game's `Death` damage type before implementation; do not add invented enum values.

Start with a source audit of `WeaponFXElementProfile`, `WeaponFXGenericLayerRenderer`, the existing Fire/Cold/Shock helper contracts, and the primary/secondary `WeaponStats` damage-type fields. Check existing damage/resistance/item data before adding visual dispatch. Implement each new effect in an isolated helper/runtime with narrow hooks. Preserve Fire, Cold and closed Shock behavior. Work one effect at a time.

Python archive inspection and CRC validation were performed. User runtime confirmation is recorded; no assistant-side Apktool build or device test is claimed.


## 11. WeaponFX Poison kickoff — 2026-12-08

- User started the next elemental effect: Poison first, then Spirit, then Decay. Poison must be procedural individual pixels, not a ready-made gas sprite or recolored Fire.
- New design/implementation handoff: [WeaponFX Poison design and implementation plan](weaponfx/WEAPONFX_POISON_DESIGN_AND_IMPLEMENTATION_PLAN_2026-12-08.md).
- Current additional visual-engine reference archive: `EK_Visual_Engine_Skill_Unrestricted.zip`, SHA-256 `e6eb58c9a2552a4ce66dd21304375407d1d04b3a0f7d6037d1220998a066cc3b`, 16 entries, ZIP CRC PASS. Relevant techniques: zero-GC preallocated pools, independent particle lifetimes, two-pass alpha body + sparse additive highlights, bounded curved motion, Batch state restoration and lifecycle discipline.
- Current external `weaponfx.zip`: SHA-256 `920c67f51a9bb00366630e2bff547095caa55eec025ad9731c2dd0221696b226`, 119 entries, ZIP CRC PASS; 57 WFXM masks, 57 WFXP files, 3 PNGs. Includes `weaponfx/shock_pixel_1x1.png` (1×1 RGBA), a possible tintable pixel primitive after verifying current loader/texture ownership.
- Reuse Cold's independent particle-state architecture without modifying Cold; reuse `WeaponFXMotionProfile` for deterministic variation, not as the Poison motion law. Poison's own runtime/pool/palette/lifecycle is required.
- Poison motion target: attached acid-green beads + slow buoyant curling/spiral vapour + rare independently moving droplets. Vapour rises and disperses; liquid droplets detach briefly and follow a heavier short arc. Preserve weapon readability and keep all particles in weapon-local transformed mask space.
- Damage contract documented by earlier source audits: `Damage$DamageType.Toxic` ordinal 5; `Damage.a(String)` token `t` maps to Toxic. The UI icon named `poison` is not an animation asset. Recheck active rules/parser for separate `poison` and `toxic` identifiers; keep primary/secondary damage and `proc_type` separate.
- Current session cannot access the named Smali baseline file in the runtime filesystem. Do not edit code or claim a fresh source audit until the user re-uploads the baseline. Exact archive hash is recorded at the top of this document.
- No Poison Smali code, patch ZIP, assembly, APK build, install or device test has been performed at this checkpoint.


## 9. WeaponFX Poison v0.1 implementation (2026-12-08)

**Status:** implementation patch prepared; Python static checks PASS; no APK build or device test yet.

- Source baseline: EK ENB 3.0_src(1).zip, SHA-256 21c7071a24d40848795df82acc7f383a472d3312b76faff23a320223c98bebd0. Recovered from the original first upload and re-verified.
- Patch: WeaponFX_Poison_v0.1_patch_2026-12-08.zip, SHA-256 636d91accd4cd69b73ae36e44fb86bdc3bed5b0d0b165e4f2f95e026abfccce2.
- Patch contains only seven Smali files plus README. No new PNG; it reuses the existing white 1×1 weaponfx/shock_pixel_1x1.png.
- Asset dependency: separate weaponfx.zip SHA-256 920c67f51a9bb00366630e2bff547095caa55eec025ad9731c2dd0221696b226; it contains the white 1×1 weaponfx/shock_pixel_1x1.png primitive. The Smali baseline contains no PNG assets, so keep the existing WeaponFX asset package integrated.
- New isolated WeaponFXPoisonRuntime: 36 mask-bound core pixels, 108-slot static particle pool, delta-time updates, one-particle-per-renderer-pass emission cadence matching ColdParticleRuntime, per-weapon WeaponFXMotionProfile.scale(), upward drift, sinusoidal curl, separate vapour/drop/bubble pixel silhouettes, and an attack emission burst.
- Routing covers generic WFXM weapons plus existing special shortbow and zweihander paths. Poison-only bypasses Fire particles and clears the warm Fire point light. Fire + Poison keeps both layers; generic routing also supports Poison overlay after Cold or Shock.
- Damage enum confirms Toxic ordinal 5; Damage.a(String) maps t to Toxic. Literal weapon-data poison is not yet proven to be an alias for toxic; do not bulk-edit weapon data until its parser path is verified.
- Python checks passed: register bounds, 4-bit operand constraints, literal bounds, labels/branches, helper declarations/references and ZIP CRC.
- Not performed: Smali assembly, Apktool M build, DEX verification, installation or device testing.
- Next: user builds the patch, tests Poison-only and mixed Fire/Toxic, checks shortbow/zweihander and sends logs/screenshots. Do not start Spirit until Poison is visually accepted.
- Full record: [WeaponFX Poison v0.1 implementation](weaponfx/WEAPONFX_POISON_IMPLEMENTATION_V0_1_2026-12-08.md).


**Poison v0.1 limitation:** its particle pool follows the existing ColdParticleRuntime shared-pool model and does not isolate particles by Character owner. If simultaneous Toxic weapons on multiple actors create cross-actor artifacts, add owner-specific pool partitioning in a later revision.


## 2026-12-08 — Poison v0.3.0 green dynamic light (experimental, untested)

- New incremental patch: `WeaponFX_Poison_v0.3.0_green_pointlight_2026-12-08.zip`.
- SHA-256: `4beef606349b73fb7a0c334dde667e28ca9a04529935de673d57587d328065ba`.
- Adds one shared soft acid-green PointLight for the active Poison weapon render path, positioned from the current WFXM opaque-point centroid and weapon transform. Droplets, bubbles and gas do not create individual lights. Simultaneous Poison renders from multiple actors are not independently lit in this singleton revision.
- New helper: `WeaponFXPoisonLightRuntime.smali`.
- Modified hooks: `WeaponFXGenericLayerRenderer.smali` (clears stale warm Fire light, then updates Poison light), `WeaponFXDynamicLight.smali` (tick expiry and reset before RayHandler replacement).
- Initial tuning: 8 rays, radius 22 world units, subtle +/-0.5 radius pulse, 150 ms no-render expiry.
- Requires already installed Poison v0.1.2 register-fix and v0.2.0 gravity/droplet patches. Apply v0.3.0 last; do not roll back the Poison particle runtime.
- Python structural checks and ZIP CRC passed. **Not yet assembled with Apktool, DEX-verified, or tested in-game.**
- Test: verify one light follows the weapon, disappears on unequip/level transition, does not leak across RayHandler replacement, and leaves Fire/Cold/Shock unchanged.
- Full record: [Poison v0.3 green light](weaponfx/WEAPONFX_POISON_GREEN_LIGHT_V0_3_2026-12-08.md).


## 2026-12-08 — Poison v0.3.1 green-light diagnostics (instrumentation only)

- User reported v0.3.0 Poison PointLight is not visible in-game; Poison particles remain visible.
- Diagnostic incremental patch: `WeaponFX_Poison_v0.3.1_light_diagnostics_2026-12-08.zip`.
- SHA-256: `ced765001f15fe35d122f64fd88a459e9f6ddba5b1184adb03a0e2363f4800dc`.
- Apply on top of v0.3.0. Only changes `WeaponFXGenericLayerRenderer.smali` and `WeaponFXPoisonLightRuntime.smali`; adds one-shot logs for branch entry, helper entry, null RayHandler, PointLight construction start/success.
- No visual tuning or runtime behavior changes intended.
- Python structural checks and ZIP CRC passed. Not Apktool-assembled or device-tested.
- After test, retrieve `Download/Log_ek/WeaponEnchantmentFX_log.txt` and follow the diagnostic marker sequence.
- Full record: [Poison v0.3.1 light diagnostics](weaponfx/WEAPONFX_POISON_LIGHT_DIAGNOSTICS_V0_3_1_2026-12-08.md).


## 2026-12-08 — Poison v0.3.1.1 diagnostics assembler fix

- User's Apktool M build of v0.3.1 failed at `WeaponFXPoisonLightRuntime.smali`: `Invalid literal value: 8. Must be between -8 and 7, inclusive.`
- Root cause: marker ID 8 was encoded with `const/4`, outside its signed 4-bit range.
- Corrected patch: `WeaponFX_Poison_v0.3.1.1_const_literal_fix_2026-12-08.zip`.
- SHA-256: `77d15e271b16394f8a87b717faf3f03227f1882a4c6dbfdd19dfcac0ad088541`.
- Only changed instruction: `const/4 v2, 0x8` → `const/16 v2, 0x8` in `WeaponFXPoisonLightRuntime.smali`.
- Python ZIP CRC and const/4 literal range checks passed. Apktool assembly/device test pending.
- Apply v0.3.1.1 over v0.3.1 (which itself is applied over v0.3.0). Do not apply the original broken v0.3.1 archive again.


## 2026-12-08 — Poison v0.3.2 dynamic-light exception diagnostics

- Latest log confirms the Poison branch is reached, WFXM mask points are available, and the Poison procedural runtime is entered; the dynamic-light update still throws and is caught.
- The latest log has 27,824 lines. Its 1,959 earlier `VerifyError` messages belong to the historical `drawCore()` register-type failure earlier in the same log; no later VerifyError appears after the final renderer path resumes.
- The log has no `POISON LIGHT:` helper markers, so the installed helper version cannot be inferred from the renderer branch marker alone.
- Root cause of missing detail in the current diagnostic path: `WeaponFXGenericLayerRenderer` catches the light-update `Throwable` but logs only a generic message. The project already has `WeaponFXDiagnostic.logThrowable(String, Throwable)`, which writes a full stack trace through `WeaponEnchantmentFXLog`.
- New incremental diagnostic patch: `WeaponFX_Poison_v0.3.2_exception_trace_diagnostics_2026-12-08.zip`.
- SHA-256: `61a2d0c0a9a9ced9b519c7135974223abc068770b6211e20d85eae36faba4b45`.
- Contains only `WeaponFXGenericLayerRenderer.smali`, `WeaponFXPoisonLightRuntime.smali`, and README. Adds full Throwable stack trace logging and one-time checkpoints around RayHandler acquisition, PointLight construction, setPosition, and setDistance. Retains the v0.3.1.1 const/16 correction.
- ZIP and source-level structural checks passed. Not Apktool-assembled, DEX-verified, or device-tested.
- Apply v0.3.2 over v0.3.1.1. After rebuilding, trigger Poison once and retrieve `Download/Log_ek/WeaponEnchantmentFX_log.txt`. Do not rewrite the PointLight logic until the exception trace identifies the failing operation.
- Full record: [Poison v0.3.2 light exception diagnostics](weaponfx/WEAPONFX_POISON_LIGHT_EXCEPTION_DIAGNOSTICS_V0_3_2_2026-12-08.md).


## 2026-12-08 — Poison v0.3.3 clearPointLight access fix

- Latest user log: `WeaponEnchantmentFX_log.txt`, 4,942,648 bytes / 50,735 lines. The final repeated failures are `IllegalAccessError`, not the earlier Poison `drawCore()` VerifyError.
- Latest runtime evidence: `WeaponFXGenericLayerRenderer.draw()` reaches the Poison light branch, WFXM mask points are available, then the light update fails because the renderer invokes `WeaponFXDynamicLight.clearPointLight()V` while that method is declared `private static`.
- Exact caller in the supplied renderer source uses `invoke-static {}` with descriptor `()V`. Exact declaration in supplied `WeaponFXDynamicLight.smali` is `.method private static clearPointLight()V`.
- Minimal fix candidate: change only the declaration to `.method public static clearPointLight()V`. Method body, static nature, descriptor, PointLight removal and Shock/Cold/Bow lifecycle are unchanged.
- Patch: `WeaponFX_Poison_v0.3.3_clearPointLight_access_fix_2026-12-08.zip`, SHA-256 `805d0e13f5ec2aadca7099efb9d14786cb317600e8109e40d69a57cad8133c00`. Contains only `WeaponFXDynamicLight.smali` and README. ZIP CRC PASS; source diff is one access-modifier token.
- Apply over v0.3.2 diagnostics, preserving all prior Poison patches. Rebuild and test Poison light. If the light helper then reports another exception, use the v0.3.2 Throwable diagnostics to identify it.
- Not performed by assistant: Apktool assembly, DEX verification, APK build/install, or device test. Treat v0.3.3 as a candidate until user confirms runtime behavior.
- Do not reopen accepted Shock; `clearPointLight()` body and Shock light lifecycle are not modified.
- Detailed audit: [Poison v0.3.3 clearPointLight access fix](weaponfx/WEAPONFX_POISON_CLEAR_POINT_LIGHT_ACCESS_FIX_V0_3_3_2026-12-08.md).


## 2026-12-08 — WeaponFX diagnostic log deduplication v1.0

- Latest inspected log `WeaponEnchantmentFX_log.txt`: 50,946 lines. Python counts: 1,959 renderer-catch headers with repeated Poison `VerifyError`; 1,631 occurrences of the historical `IllegalAccessError` text; 240 `FXPROJECTILE` lines; 51 `WFXMOTION_PROFILE` lines; 24 `POISON LIGHT:` diagnostic lines. Repeated stack traces account for most of the file volume.
- Existing `WeaponFXDiagnostic.smali` already contains synchronized `HashSet`-based `logOnce(String,String)`; probe and resolver diagnostics already use it.
- Root logging gap: `logThrowable(String,Throwable)` bypassed `logOnce` and wrote a complete stack trace every time the renderer catch was entered.
- Prepared `WeaponFX_Diagnostics_v1.0_ThrowableDedup_2026-12-08.zip`, SHA-256 `b894edb93a7abbc535a53f1dcc9f4ebdc878f3e6f8a89144441ca28bc73359f6`. Replace only the existing `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXDiagnostic.smali`; do not add a duplicate class.
- New dedupe key: caller tag + exception class name + exception message. First occurrence keeps the full stack trace; identical repeats are suppressed for the process lifetime.
- Python source-level checks and ZIP CRC PASS. No Apktool assembly, DEX verification, APK build/install or device test has been performed.
- This is diagnostic-only: no renderer/effect/PointLight/RayHandler code changed; Poison location-transition light loss remains a separate unresolved issue. Accepted Shock stays closed.
- Detailed record: [WeaponFX Diagnostics v1.0 — Throwable deduplication](weaponfx/WEAPONFX_DIAGNOSTICS_V1_0_THROWABLE_DEDUP_2026-12-08.md).
- Next: user-side build and reproduce the same exception; verify only one stack trace is emitted and distinct exceptions still log independently. Add periodic counters/levels only after this first low-risk change is confirmed.


## 2026-12-08 — Poison RayHandler lifecycle comparison and diagnostics v0.3.4

- Inspected latest user-provided `WeaponFXDynamicLight.smali`, `WeaponFXPoisonLightRuntime.smali`, `WeaponFXGenericLayerRenderer.smali`, `WeaponFXDiagnostic.smali`, and the 8,708-byte / 97-line latest log.
- Reopened recovered `EK_ENB_baseline.zip` (5,080 entries; 4,852 Smali files) and traced the shared handler lifecycle:
  - `e/a/a/a.f()V` calls `WeaponFXDynamicLight.reset()` before disposing the old RayHandler.
  - The `e/a/a/a` constructor creates a new `Lc/f;` and registers it through `setRayHandler(Lc/f;)V`.
  - Full reference scan found no other external caller of `reset()` or `setRayHandler()` in the inspected baseline.
- Fire/Cold read the shared static field directly. Poison and Shock both use `getRayHandler()`, which returns that same field. Since Shock also uses the getter, the getter itself is not a Poison-specific incompatibility.
- Poison owns a separate PointLight/timer/clear path. Its 150 ms timeout clears only the Poison light and timestamp, not the shared RayHandler. The generic Poison branch clears the warm Fire light, then updates Poison's own light.
- Latest log proves one successful Poison PointLight creation/positioning sequence and a later null observation, but has no timestamps or lifecycle markers; exact relation to location teardown/recreation remains unproven.
- Prepared diagnostic-only patch `WeaponFX_Poison_v0.3.4_RayHandler_lifecycle_diagnostics_2026-12-08.zip`, SHA-256 `ff1983f3cb481a7c942098295d7e4480f452477377f9528e70aa3bded4668df9`. Replaces only `WeaponFXDynamicLight.smali`; adds `DYNAMIC_LIGHT: RESET`, `SET_HANDLER`, and one-shot-per-null-interval `GET_HANDLER_NULL` events. Existing lifecycle/effect behavior is unchanged.
- Python source/register/literal checks and ZIP CRC PASS. No Apktool assembly, DEX verification, APK build/install or device test performed.
- Detailed audit: [Poison RayHandler lifecycle diagnostics v0.3.4](weaponfx/WEAPONFX_POISON_RAYHANDLER_LIFECYCLE_DIAGNOSTICS_V0_3_4_2026-12-08.md).
- Next: apply over Poison v0.3.3, reproduce location transition, then inspect event order. This patch diagnoses handler registration timing; it does not yet fix the disappearing Poison light. Preserve Fire, Cold and closed Shock.


## 2026-12-08 — Poison v0.3.4.1 restores clearPointLight access in lifecycle diagnostics

- Latest user log: `WeaponEnchantmentFX_log.txt`, 11,557 bytes / 141 lines.
- At lines 98–99 the log records `DYNAMIC_LIGHT: RESET` then `DYNAMIC_LIGHT: SET_HANDLER`. The Poison renderer branch is reached at line 113, but line 115 immediately reports `IllegalAccessError` for `WeaponFXDynamicLight.clearPointLight()V` from `WeaponFXGenericLayerRenderer.draw()`.
- This exception occurs before PoisonLightRuntime is reached; therefore this log does not prove a later RayHandler-null failure. `GET_HANDLER_NULL` is not reached in the failing render pass.
- Root cause: original v0.3.4 diagnostic archive accidentally restored `clearPointLight()` from public to private, undoing the v0.3.3 access fix. This was a patch composition error.
- Corrected patch: `WeaponFX_Poison_v0.3.4.1_RayHandler_access_preserved_2026-12-08.zip`, SHA-256 `34531205b81d84e698172137120fa6816997cc65d4e49b574df92601d50f50b3`. Replaces only `WeaponFXDynamicLight.smali` and README. It retains v0.3.4 lifecycle markers and restores `.method public static clearPointLight()V`.
- Python checks: exact modifier correction, lifecycle markers, absence of private declaration and ZIP CRC PASS. No Apktool assembly, DEX verification, APK build/install or device test.
- Apply v0.3.4.1 as the final replacement; do not apply original v0.3.4 afterward. Rebuild and confirm IllegalAccessError is gone before interpreting any later RayHandler-null diagnostic.
- Detailed audit: [Poison RayHandler diagnostics v0.3.4.1 access fix](weaponfx/WEAPONFX_POISON_RAYHANDLER_DIAGNOSTICS_V0_3_4_1_ACCESS_FIX_2026-12-08.md).

## 2026-12-08 — Poison PointLight cleanup on RayHandler disposal: runtime confirmed

- User confirmed that the Poison dynamic light now works across location transitions after installing the narrow RayHandler disposal hook.
- Patch: `WeaponFX_Poison_RayHandler_dispose_hook_v0.1_2026-12-08.zip`, SHA-256 `5d69c9e14282bab1c9131339dbbde728827d2aa2ca2d1b8ceb59d8eb0dda3a6a`.
- Hook location: `smali/c/f.smali`, method `dispose()V`. At method entry, before the original RayHandler disposal body, it calls `WeaponFXPoisonLightRuntime.reset()V`.
- Purpose: remove the Poison PointLight while the old RayHandler is still valid, before RayHandler releases its light resources. This avoids changing the shared Fire/Cold/Shock lifecycle.
- User-supplied post-patch log: `WeaponEnchantmentFX_log.txt`, 24,592 bytes / 304 lines. The final line 304 records `DYNAMIC_LIGHT: RESET`, consistent with the disposal cleanup hook being invoked. The log still contains an earlier `IllegalAccessError` at line 115 and earlier RayHandler-null diagnostics; these are historical entries in the supplied log and do not override the user's runtime confirmation of the installed fix.
- Runtime status: **user-confirmed working** across location transitions. Preserve this hook and do not remove it during later Poison work.
- Scope: only Poison PointLight cleanup is added at RayHandler disposal. Fire, Cold, Shock, and the original RayHandler disposal body remain unchanged.
- Patch ZIP contains the changed Smali file and README only. Do not claim assistant-side Apktool assembly or independent device testing.
- Detailed record: [Poison RayHandler dispose hook v0.1](weaponfx/WEAPONFX_POISON_RAYHANDLER_DISPOSE_HOOK_V0_1_2026-12-08.md).


## 2026-12-08 — WeaponFX global gate cleanup and module optimization audit

- Latest inspected user source for this checkpoint: `EK ENB 3.0_src.zip`, SHA-256 `c5f5346142de5aaefad65b4cd49b2e740c8e3dd8f1a30246142e5ada2a89b48e`; 5,082 ZIP entries, 4,854 Smali files; ZIP CRC PASS. This is a distinct source archive from the earlier Poison implementation baseline recorded above. Preserve both records; do not silently substitute hashes.
- Audited all 43 classes in `smali/net/fdgames/mod/weaponfx/runtime/` and searched the full Smali tree for `fireEnabled`.
- Finding: `WeaponEnchantmentFXSettings.load()` already reads and caches `ek_weapon_fx/master_enabled`, mirroring it to `WeaponEnchantmentFXSmaliRuntime.masterEnabled`. `fireEnabled` had no separate settings preference and was incorrectly used as a second global gate, with special bypasses for some non-Fire effects.
- Prepared patch `WeaponFX_Remove_fireEnabled_Keep_master_v0.2.zip`, SHA-256 `ae86ca3c1b6ca464ef6f55db3853cc2c6d23b105a1dcd76b6016e074dd98cc54`.
- Patch removes the `fireEnabled` field and all reads/branches. `masterEnabled` remains the only global switch. Effect-specific request flags continue to select Fire/Cold/Shock/Poison; future Spirit/Decay must follow this pattern.
- `WeaponFXLayerProbe.inspect()` now returns early after clearing per-frame request flags when cached master settings are disabled. The fixed zweihander asset key is a `const-string`, removing one per-frame StringBuilder allocation.
- Static validation: no `fireEnabled` references remain in the full Smali tree after overlaying the patch; changed classes have no duplicate labels or unresolved branch labels; `.locals` declarations unchanged; ZIP CRC PASS.
- Not performed: Apktool assembly, DEX verification, APK build/install, or device testing. Treat as a candidate until user build/runtime confirmation.
- Full static optimization review: [WeaponFX module audit 2026-12-08](weaponfx/WEAPONFX_MODULE_AUDIT_2026-12-08.md).
- Highest-priority optimization candidates: per-frame StringBuilder/cache-key creation plus synchronized lookups in `WeaponFXMaskTransform.getPoints()` and `WeaponFXGenericMaskCache.getOpaquePoints()`; inconsistent cache bounds (transform cache clears at 256, raw/point caches have no visible bound); repeated generic asset-key resolution. Particle draw-call counts and dynamic-light update cost require runtime profiling before changing visuals.
- Preserve accepted Fire/Cold/Shock/Poison behavior, Poison-specific RayHandler disposal reset, and Shock arc-light cleanup. Next effect is Spirit; do not add another global switch.

## 2026-12-08 — H10 elemental WeaponFX test stock retired

- User explicitly discontinued the H10 Alchemist Marelle elemental test stock. It was a temporary visual test harness from 2026-12-05, not a permanent gameplay feature.
- Data cleanup patch prepared: `H10_Elemental_Test_Stock_Removal_v0.1.zip`, SHA-256 `22e4f4a4a0192d4e23b7600421a55dca8d02a7aade90abaa4e86968b26b9baa4`. It changes only `items.txt`, restoring IDs 370, 380, 501, 502, 582, 591, 603 and 737 to base names and existing WeaponStats keys. All restored keys exist in the supplied `weapons.txt`; zero `ekmod_h10_fire_*` references remain. No `weapons.txt` change is needed.
- Historical pre-test H10 `shop_items` list: `5000,5002,5006,5008,5009,5010,6002,301,302,370,380,300,440,5015`. Test additions to remove: `501,502,603,372,381,571,582,591,595,708,737`.
- **H10 map cleanup remains pending:** current `H10.tmx` was not included in the supplied Smali archive or mounted files. Do not overwrite a full map snapshot; restore only the current map's `shop_items` property after obtaining that file.
- Preserve the WeaponFX engine, legitimate vanilla elemental weapons, masks, Fire/Cold/Shock/Poison effects, ItemManager, InstanceId and Java bridge. Historical 2026-12-05 docs remain immutable history and must not be treated as active requirements.
- Full record: [H10 elemental test stock removal](weaponfx/WEAPONFX_H10_TEST_STOCK_REMOVAL_2026-12-08.md).


## 2026-12-08 — H10/Marelle incident closed; dedicated test location and experiment safety rules

- User confirmed after installing the H10 cleanup: **equipment crashes are gone**. This is runtime confirmation of the cleanup outcome.
- The temporary H10 elemental stock was mistakenly placed in a production shop and persisted beyond its test purpose. Equipping the Oaken Bow exposed the problem; investigation initially followed several unrelated technical hypotheses until GitHub history revealed the item's experimental origin.
- H10 cleanup v0.2: `H10_Elemental_Test_Stock_Removal_v0.2.zip`, SHA-256 `2792c4f3f1ff3e247d11596a0c225da2ebb947a870eb88fb23cd84121531d9bf`. It changes only Marelle's `shop_items` property in `H10.tmx`, restoring `5000,5002,5006,5008,5009,5010,6002,301,302,370,380,300,440,5015` and removing temporary IDs `501,502,603,372,381,571,582,591,595,708,737`. User reports crashes gone.
- H10 test stock retirement v0.1 also restored eight item records in `items.txt` from custom `ekmod_h10_fire_*` keys to their ordinary names/WeaponStats keys. See [H10 cleanup record](weaponfx/WEAPONFX_H10_TEST_STOCK_REMOVAL_2026-12-08.md).
- **Dedicated test location is `C1_test.tmx`**, whose current map metadata displays the name **Lannegar Tract**. The supplied map has chests/containers, test NPCs, NPC shop inventories and test fixtures. It is approved for controlled temporary item placement in chests and designated NPC inventories/shops. Do not use ordinary production maps or Marelle's H10 shop as test stock.
- Mandatory experiment lifecycle: unique experiment ID; purpose and touched-file/ID/tag/NPC/container inventory; rollback plan before edits; isolated test data; recorded scenarios/evidence; complete removal after acceptance/cancellation; full-data search for experiment IDs, item IDs, custom WeaponStats keys and tags; verify production data restored; update journals and cold start.
- Before diagnosing crashes/regressions, inspect recent GitHub history/commits and recent data changes before changing code. Keep confirmed facts separate from hypotheses.
- Preserve Java Bridge, ItemManager, InstanceId allocation/ownership and accepted subsystems unless direct evidence proves they are responsible. No speculative resets or unrelated cleanup.
- New policy: [Project rules](PROJECT_RULES.md), [Dedicated test location C1_test.tmx](TEST_LOCATION_C1_TEST.md).
- Next effect remains Spirit, then Decay/Tlen. Before implementation, inspect the latest user-provided source and verify the actual Death damage-type ordinal. Do not disturb accepted Fire/Cold/Shock/Poison behavior.


## WeaponFX Fire v2 — Stage 1 candidate (2026-12-09)

User-selected visual direction: **magical flame**, medium environmental glow. Target appearance: restrained white-hot/golden points, amber flame, sparse rising embers and short mask-bound flame flickers. Avoid a solid orange blade overlay or excessive bloom.

### Audited baseline
- Exact current archive inspected: `EK ENB 3.0_src.zip`
- SHA-256: `38337518fe6b7bcd7fa33e15367c40c28341caba59d2ac1c7756343a3dd243ab`
- Existing Fire path: `WeaponFXGenericLayerRenderer.draw()` uses `GameAssets.s[12]` (`fire_small`) and a 108-point mask-bound particle loop.
- Fire currently uses `WeaponFXDynamicLight.updateFromMask(FFFF[ILjava/lang/String;)V` and the shared legacy `pointLight`.
- Fire light position is already derived from the opaque WFXM centroid and current weapon transform. Preserve this centering behavior.
- Poison has a separate `WeaponFXPoisonLightRuntime`; Shock uses `WeaponFXShockArcLightRuntime` with three independently expiring PointLight slots.
- `WeaponFXDynamicLight.tick()` is the active expiry dispatcher; `reset()` runs before RayHandler replacement/clearing. These are the verified lifecycle integration points.
- Cold, Poison and Shock have distinct branches in `WeaponFXGenericLayerRenderer`; do not merge them into the Fire runtime.

### Stage 1 candidate
Archive: `WeaponFX_Fire_v2_LightRuntime_Stage1_v0.1.zip`
SHA-256: `82210978517e3e3106e5259ea0b3e29db3a1d7062d867b10ca59d1209d00748e`

Files:
- New `WeaponFXFireLightRuntime.smali`
- Modified `WeaponFXGenericLayerRenderer.smali`
- Modified `WeaponFXDynamicLight.smali`

Behavior:
- New Fire-only PointLight runtime computes its position from the WFXM opaque-point centroid and weapon transform.
- Initial tuning: 8 rays, 24 world-unit base radius, warm amber-gold color, gentle +/-0.7 radius pulse.
- Fire light expires after 150 ms without a matching Fire render.
- Fire runtime is ticked and reset before the old RayHandler is replaced/cleared.
- Only the Fire light dispatch is redirected. The existing Fire particle loop is deliberately unchanged in Stage 1.
- Cold, Poison and Shock dispatch calls remain present in the modified Generic renderer.

### Static validation and limitations
- Patch ZIP CRC passed; exactly three Smali files plus README are included.
- Method boundaries and method-scoped labels checked.
- New helper public API and all three call sites checked against the exact source archive.
- Confirmed Generic renderer no longer calls the legacy Fire updater; Cold, Poison and Shock light calls remain.
- No Apktool assembly, DEX verification, APK build, install or in-game test performed. Candidate is not accepted until user builds and tests it.
- Next: test Fire light position/intensity, equip/unequip expiry, location transition and RayHandler replacement. Only after Stage 1 is stable should the Fire particle loop be moved into a dedicated pool/runtime.


## WeaponFX Fire v2 — Stage 2 candidate (2026-12-09)

User-confirmed Stage 1 runtime result: Fire v2 Light Runtime installed and tested; no regressions reported for Fire/Cold/Poison/Shock. User reports the Fire light radius is too small and requests torch-like illumination. Stage 2 candidate increases the dedicated Fire PointLight radius from 24 to 72 world units, with gentle +/-2.5 radius breathing. This is a candidate tuning value, not yet user-confirmed in game.

Stage 2 patch: `WeaponFX_Fire_v2_ParticleRuntime_Stage2_v0.1.zip`, SHA-256 `4718d637673d9636877462daebddd7ef3ee7b14671fd40622e5ec9bd25b37c31`. Incremental patch; apply on top of Stage 1 `WeaponFX_Fire_v2_LightRuntime_Stage1_v0.1.zip` (SHA-256 `82210978517e3e3106e5259ea0b3e29db3a1d7062d867b10ca59d1209d00748e`). Base source archive inspected: `EK ENB 3.0_src.zip`, SHA-256 `38337518fe6b7bcd7fa33e15367c40c28341caba59d2ac1c7756343a3dd243ab`.

Stage 2 changes:
- Adds `WeaponFXFireParticleRuntime.smali` and routes Fire-only particle drawing through it.
- Uses sampled WFXM opaque points (existing sampler cap) as stable mask-bound particle slots, reuses verified `WeaponFXParticleMotion` and `WeaponFXMotionProfile` APIs, and performs no per-frame particle object/array allocation.
- Cold remains on its legacy shared particle path. Poison and Shock dispatch paths are retained.
- Updates Fire light radius to torch-like candidate scale and keeps Fire light tick/reset lifecycle.

Static checks: ZIP CRC passed; method boundaries balanced; helper API signatures verified against the source archive; Fire dispatch and Cold/Poison/Shock paths checked in the patched renderer. No Apktool assembly, DEX verification, APK build/install, or Stage 2 in-game test has been performed. Treat Stage 2 as an unverified candidate until user build/runtime testing.

Next validation: Fire on greatsword/Cruelty, ordinary sword, bow, staff/wand; confirm flame particles remain mask-bound and centered; verify torch-like light radius; unequip and transition locations; regression-check Cold, Poison and Shock. Do not modify accepted Shock/Poison implementations during this work.

## WeaponFX Fire v2 — remove legacy Fire loop from GenericLayerRenderer (2026-12-09)

- User confirmed Fire v2 light and particle placement are working in-game after Stage 2 v0.3.2 Center Alignment.
- Current source archive re-inspected: `EK ENB 3.0_src.zip`, SHA-256 `520e3a2b8e18d75dc5ef6699c4dee5fcfb907e2b4994ee103bfbc1228fc24c03`; 5,084 entries; ZIP CRC PASS.
- Created incremental patch `WeaponFX_Fire_v2_RemoveLegacyFireLoop_v0.1.zip`, SHA-256 `593ffc5b42287b378876efd9bbbb89e9974b7ed9effd92cf388caef7e74be040`. It replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali` plus README.
- Removed the now-dead legacy Fire particle motion block (`WeaponFXParticleMotion`) and Fire-only `WeaponFXGlow.draw`/8-unit sprite-size branch from the shared particle loop.
- The shared loop is now explicitly Cold-only. Preserved Cold's elapsed-time base, `WeaponFXMotionProfile` scaling, `WeaponFXColdMotion.horizontal/vertical`, sampler, per-particle size variation, weighted 1:2:5 crystal/shard/pixel selection, pixel atlas lookup and Batch draw. Preserved Cold light, `WeaponFXIceGlow.drawFromMask`, and `WeaponFXColdBurstRuntime`.
- Fire setup still loads the `fire_small` animation frame and dispatches to `WeaponFXFireParticleRuntime.draw`; Fire light still dispatches to `WeaponFXFireLightRuntime.updateFromMask`. Poison and Shock paths remain present and unchanged.
- Static checks: exact helper descriptors checked in current source; all 34 branch targets resolve to unique labels; Fire/Cold/Poison/Shock dispatches verified; removed `WeaponFXParticleMotion` and `WeaponFXGlow.draw` references from GenericLayerRenderer; ZIP CRC PASS.
- No Smali assembler, Apktool build, DEX verification, APK install or device test was performed. Treat as a candidate until user builds and tests. First verify Cold idle/attack and then regression-check Fire, Poison and Shock.


## WeaponFX Fire v2 — legacy loop cleanup accepted (2026-12-09)

User has now built and tested the incremental cleanup patch in-game and explicitly confirmed: **no regressions; everything works correctly**. This supersedes the earlier candidate-only status below.

Accepted patch:
- `WeaponFX_Fire_v2_RemoveLegacyFireLoop_v0.1.zip`
- SHA-256: `593ffc5b42287b378876efd9bbbb89e9974b7ed9effd92cf388caef7e74be040`
- Replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali` plus README.

Accepted behavior:
- Fire particle rendering is fully routed through `WeaponFXFireParticleRuntime`; Fire light is owned by `WeaponFXFireLightRuntime`.
- Obsolete Fire particle motion and old `WeaponFXGlow.draw` branch have been removed from the shared GenericLayerRenderer loop.
- The shared loop is Cold-only. User confirmed Cold remains correct and there are no regressions.
- Cold sampler, elapsed-time base, MotionProfile scaling, ColdMotion horizontal/vertical motion, particle-size variation, weighted 1:2:5 crystal/shard/pixel selection, pixel atlas draw, Cold light, IceGlow underlay and ColdBurstRuntime remain intact.
- Poison and Shock paths remain intact and passed the user's regression check.
- Fire v2 light and centered particle rendering had already been accepted in-game after Stage 2 v0.3.2 Center Alignment.

Status: **Fire v2 migration to dedicated particle and light runtimes is accepted.** The obsolete shared Fire particle loop is removed. Do not reopen or retune accepted Fire/Cold/Poison/Shock code without a concrete regression or a separately scoped feature request.

Remaining distinction: FireParticleRuntime currently uses stable procedural mask-bound particle slots with per-slot motion/size variation; it is not yet a persistent particle pool with independent birth/death lifetimes. Do not describe it as such. Any future persistent-pool work must be a separate optional stage and must preserve the accepted behavior.

## WeaponFX Fire v3 Visual Replacement v0.3 — active candidate (2026-12-09)

- Latest exact source inspected: EK ENB 3.0_src.zip, SHA-256 `4263c051bf5bbe1e53edb84967c9f1ee32a1b154536d48ede3eeb80ba349cbf5`; 5,085 entries; 4,857 Smali files; ZIP CRC PASS.
- Companion archives: weaponfx.zip SHA-256 `920c67f51a9bb00366630e2bff547095caa55eec025ad9731c2dd0221696b226`; EK_Visual_Engine_Skill_Unrestricted.zip SHA-256 `e6eb58c9a2552a4ce66dd21304375407d1d04b3a0f7d6037d1220998a066cc3b`. Both CRC PASS.
- Important source finding: WeaponFXFireParticlePoolRuntime.smali already existed, but WeaponFXFireParticleRuntime.draw() still rendered the old mask-bound loop before reaching its pool dispatch. The pool therefore did not own all visible Fire.
- Prepared patch: WeaponFX_Fire_v3_Visual_Replacement_v0.3.zip, SHA-256 `9e0ec28d7fd23c7ebffb3a124b30e51f035d9bc1a6dfae0f8d9a0b83464a5962`.
- Patch contains only four Smali replacements plus README: WeaponFXGenericLayerRenderer.smali, WeaponFXFireParticleRuntime.smali, WeaponFXFireParticlePoolRuntime.smali, WeaponFXPixelParticleAssets.smali.
- Fire visual dispatch now bypasses the old fire_small particle sprite setup. The persistent 72-slot pool is the sole visible Fire particle renderer; WFXM opaque points remain spawn coordinates. Particle types: embers, hot motes and short white-gold sparks. A 1x1 white pixel primitive is loaded from the already-supplied weaponfx/shock_pixel_1x1.png.
- WeaponFXFireLightRuntime.smali is unchanged. Fire v2 lighting is deliberately preserved. Cold shared loop was compared byte-for-byte and is unchanged. Shock and Poison implementations are unchanged.
- Python static validation PASS: archive CRC, branch-label audit, register bounds / 4-bit operand audit, relevant Batch/Texture descriptors and Fire-light hash. No Smali assembler was available; no Apktool/DEX build, APK install or device test was performed.
- Status: **static-validated candidate; not runtime accepted**. User-side build and visual testing are required.
- First checks: build with Apktool M; verify no old fire_small particle cloud; check independent ember/spark lifetimes on sword, zweihander, axe, staff/wand and bow; confirm Fire light remains unchanged; regression-check Cold, Shock and Poison.
- Full audit and implementation details: [WeaponFX Fire v3 Visual Replacement v0.3](weaponfx/WEAPONFX_FIRE_V3_VISUAL_REPLACEMENT_2026-12-09.md).


## WeaponFX Fire v3.4 Soft Radial Particles — active candidate (2026-12-09)

- User installed v0.3.3 and supplied gameplay video `790885.mp4`; visible hard-edged square particles were observed.
- Root cause in v0.3.3: `WeaponFXFireParticlePoolRuntime` stretched a 1x1 white pixel texture to particle dimensions, so square edges were inherent to the primitive.
- New patch: `WeaponFX_Fire_v3_Soft_Radial_Particles_v0.3.4.zip`, SHA-256 `976f222ef71a038da8c1a6b10020b5da2b4df136944d774316accecf9123c1e2`.
- Adds `weaponfx/fire_particle_radial_48.png` (48x48 RGBA white radial sprite with soft alpha falloff and transparent edges); runtime uses Linear filtering and smaller particle scale/size classes.
- Persistent pool, independent particle lifetimes, motion and WFXM spawn coordinates are retained. Fire v2 Light, Cold, Shock and Poison remain untouched.
- Archive has four Smali files, one new PNG asset and README. The PNG must be copied to the game's asset root at exactly `weaponfx/fire_particle_radial_48.png`, beside the existing WeaponFX assets.
- Static checks: ZIP CRC PASS; no duplicate Smali labels or unresolved branch targets; PNG 48x48 RGBA with transparent edges. No Apktool/DEX build or device test is claimed.
- Status: **static-validated candidate; not runtime accepted**. User-side build and visual test required.
- Details: [Fire v3.4 soft radial particle audit](weaponfx/WEAPONFX_FIRE_V3_SOFT_RADIAL_PARTICLES_2026-12-09.md).


## WeaponFX Fire v3.5 Weapon Sheath + Visible Particles — active candidate (2026-12-09)

- User tested v0.3.4 and supplied screenshot/video: square artifacts were gone, but Fire still looked like a thin energy line; particles were too small/sparse and the weapon surface did not look like it was burning.
- New patch: `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.zip`, SHA-256 `65cd6e74d836f8ea9bb443f65aeb0c03dd73de03f83b75fad3e070c57e6ad74c`.
- Adds a mask-following `drawSurface()` pass: up to 24 sampled WFXM points per frame, each with a soft amber halo and a smaller hot yellow core. Increases free-particle draw scale from 4% to 12% of the weapon's larger dimension.
- Retains the persistent pool, independent particle lifetimes and radial 48x48 RGBA asset `weaponfx/fire_particle_radial_48.png`.
- Fire v2 Light, Cold, Shock and Poison remain untouched; old mask-bound `fire_small` loop is not restored.
- Static checks: ZIP CRC PASS; no duplicate labels/unresolved branches; new helper 4-bit register audit PASS. No Apktool/DEX build or device test is claimed.
- Status: **static-validated candidate; not runtime accepted**. Test sword/zweihander for a warm sheath attached to the blade, visible upward particles, and regressions.
- Details: [Fire v3.5 weapon sheath audit](weaponfx/WEAPONFX_FIRE_V3_WEAPON_SHEATH_PARTICLES_2026-12-09.md).


## WeaponFX Fire v3.5.1 Invoke-Range Build Fix — active candidate (2026-12-09)

- User's Apktool M build of v0.3.5 failed in `WeaponFXFireParticlePoolRuntime.smali`: `Invalid register count: 6`.
- Root cause: both `Batch.draw(TextureRegion, FFFF)` calls passed six argument words including the receiver through the 35c `invoke-interface`, whose maximum is five.
- Fix: both calls now use contiguous `v10..v15` and `invoke-interface/range`. Locals expanded to v0..v18 to stage args and preserve the mask sample loop counter and blade anchor.
- Patch: `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.1.zip`; SHA-256 `d32c023124df7dd48531876ce7b0737d01f8528ac38a25c7d41b33da23416e70`.
- Contains the complete four-file Fire v3 Smali set, radial PNG asset and README.
- Static checks: ZIP CRC PASS; no non-range invoke exceeds five words; no duplicate labels or unresolved branch labels. No Apktool/DEX build or device test is claimed.
- Status: **static-validated build-fix candidate; awaiting user-side build**.
- Details: [Fire v3.5.1 invoke-range fix](weaponfx/WEAPONFX_FIRE_V3_5_1_INVOKE_RANGE_FIX_2026-12-09.md).


## WeaponFX Fire v3.5.2 Mask Coordinate Fix — active candidate (2026-12-09)

- User tested v0.3.5.1 and supplied `790900.jpg` / `790898.mp4`; a detached orange spot appeared away from the weapon.
- Exact v0.3.5.1 Smali inspection found the cause in `WeaponFXFireParticlePoolRuntime.drawSurface()`: packed mask x/y were normalized by 1/65535 (`0x37800080`) instead of the established WeaponFX mask scale 1/140 (`0x3bea0ea1`).
- Existing decoders in `WeaponFXGenericLayerRenderer`, `WeaponFXLayerRenderer` and `WeaponFXFireLightRuntime` use 1/140. The bad scale collapsed sheath samples toward the weapon rectangle origin.
- Patch: `WeaponFX_Fire_v3_Weapon_Sheath_and_Flame_Particles_v0.3.5.2.zip`; SHA-256 `22a76b2d2ab5c0b987985ef0071be1497569a8b5234ccead2c01845c13d0cb5f`.
- Replaces both wrong constants in drawSurface with 1/140. Other v0.3.5.1 files and radial PNG are carried forward unchanged.
- Static checks: ZIP CRC PASS; exactly two incorrect constants removed; modified pool has no duplicate or unresolved labels. No Apktool/DEX build or device test is claimed.
- Status: **static-validated candidate; awaiting user-side build and gameplay confirmation**.
- Details: [Fire v3.5.2 mask coordinate audit](weaponfx/WEAPONFX_FIRE_V3_5_2_MASK_COORDINATE_FIX_2026-12-09.md).


## WeaponFX Fire v3 — Local Surface Scale v0.1 (2026-12-09)

- Exact source archive inspected: `EK ENB 3.0_src.zip`, SHA-256 `fb4eb78c3f1a0e67d7c9469a5ab728de826ceb43f11d96e59af2dada73d15c1f`; 5,085 ZIP entries; CRC PASS.
- Confirmed `WeaponFXTemplateResolver` maps male/female `mainhand_macerd.wfxm` aliases to base `mainhand_mace.wfxm`.
- Root cause candidate: `WeaponFXFireParticlePoolRuntime.drawSurface()` uses a fixed 12% of the full weapon draw dimension for the outer amber glow (16.8 px on a 140 px frame), regardless of the much smaller local WFXM emission-point cloud. The localized WFXM geometry is already present; do not regenerate Eww masks or family duplicates.
- Candidate patch: `WeaponFX_Fire_v3_Local_Surface_Scale_v0.1.zip`, SHA-256 `a24a0747cfedd6989ddfe2fb1011c9ece2e48fb3e67bae67d0a52c266b5b619a`. Contains only `WeaponFXFireParticlePoolRuntime.smali` and README.
- Adds `surfaceDimension([IFF)F`, which derives the surface size from the larger axis-aligned extent of the local WFXM point cloud (65% effective outer diameter; 4 px minimum extent; capped by weapon draw dimension).
- Static geometry estimates: median candidate outer diameters: mace 6.5 px; hammer 3.2 px; maul 9.1–9.8 px; warhammer 6.5–7.2 px. Previous fixed diameter: 16.8 px.
- Static checks: ZIP CRC PASS; changed-method branch targets resolve; 4-bit register audit PASS. No Smali assembler/DEX/APK build or device test is claimed.
- Status: static-validated candidate, not runtime accepted. Test Crushing Ember (585), all blunt families, then regressions on sword/axe/staff/bow.
- Full report: [WeaponFX Fire v3 Local Surface Scale](weaponfx/WEAPONFX_FIRE_V3_LOCAL_SURFACE_SCALE_2026-12-09.md).


## WeaponFX FrameMapper atlas-coordinate correction candidate (2026-12-09)

- Re-inspected the current upload `EK ENB 3.0_src.zip`, SHA-256 `fb4eb78c3f1a0e67d7c9469a5ab728de826ceb43f11d96e59af2dada73d15c1f`.
- Found a concrete mismatch: current `WeaponFXFrameMapper.map()` derives atlas row/column from min(U/U2, V/V2); supplied Eww reference documents and uses integer `TextureRegion.getRegionX()/140` and `getRegionY()/140` addressing.
- The mapper is shared by every family in `WeaponFXGenericLayerRenderer`; wrong frame selection can affect all mask-driven effects. This is a candidate root cause for the common mace alignment issue, not yet proven as the sole runtime cause.
- Candidate patch: `WeaponFX_FrameMapper_AtlasCoordinates_v0.1.zip`, SHA-256 `e39ecbf04f70900ec19f8e85a615ab51d1ce1df2213cafd8397f0cffe694b4b3`. Replaces only `WeaponFXFrameMapper.smali` plus README.
- New mapper uses integer atlas cell coordinates, validates 140px cell alignment/bounds, computes row-major WFXM frame index and retains UV ordering for per-cell flip flags.
- Static checks: ZIP CRC PASS; branch targets resolve; register references within v0..v15; required TextureRegion method descriptors present. No Smali assembly, DEX verification, APK build or device test performed.
- Status: **static-validated candidate; not runtime accepted**. Test mace both directions, then sword/axe/staff/wand/bow/ranged bow and at least one non-Fire mask-driven effect.
- Full report: [WeaponFX FrameMapper atlas-coordinate audit](weaponfx/WEAPONFX_FRAMEMAPPER_ATLAS_COORDINATES_2026-12-09.md).


### FrameMapper v0.1.1 assembler-register correction (2026-12-09)

- User's Apktool M build of `WeaponFX_FrameMapper_AtlasCoordinates_v0.1.zip` failed with `Invalid register: v16`.
- Root cause: `.locals 16` placed the single parameter `p0` at physical register v16, which is not encodable by the 4-bit register fields used by the method's ordinary invokes.
- Corrected patch: `WeaponFX_FrameMapper_AtlasCoordinates_v0.1.1.zip`, SHA-256 `04db4bd9e83f980b6b69bc17c47772ba607ccc4402f10a7b6f5c0146a446591e`.
- Changes only `WeaponFXFrameMapper.smali`: reduces locals to 15 so p0 maps to v15 and reuses v11 as the float-comparison temporary. Frame-index logic, integer atlas addressing and UV flip logic are unchanged.
- Python static checks: ZIP CRC PASS; explicit local registers are v0..v14; p0 is v15; all 18 branch targets resolve. No Smali assembler, DEX verification, APK build or device test performed.
- Status: **static-validated build-fix candidate; awaiting user-side Apktool build**.


## WeaponFX Spirit v0.1 implementation candidate (2026-12-10)

- Exact source archive re-inspected: `EK ENB 3.0_src.zip`, SHA-256 `9edd07541aae8fbf2a7086733ed52fb77c53c42930db38824e3e36813c75777e`; 5,085 ZIP entries; 4,857 Smali files; ZIP CRC PASS.
- Patch: `WeaponFX_Spirit_v0.1_2026-12-10.zip`, SHA-256 `b58c52c9c30398805ac647f9bbd4ea43ac2c06e7a21c27139c65d2d9be6f40f2`.
- Patch contains only five Smali files plus README: new `WeaponFXSpiritRuntime.smali`; modified `WeaponFXElementProfile.smali`, `WeaponFXLayerProbe.smali`, `WeaponFXGenericLayerRenderer.smali`, and `WeaponFXPixelParticleAssets.smali`.
- DamageType Spirit ordinal 6 and parser tokens `sp`/`p` were already present. No enum/parser changes were needed. `isSpirit(Character)` reuses the existing `hasType(character, 6)` path, including primary and positive secondary damage classification.
- The active route is the generic path: Character → WeaponFXLayerProbe → AssetResolver → WeaponFXGenericLayerRenderer. The generic renderer passes transformed WFXM points to the new runtime. No Character hook, FrameMapper, MaskTransform or mask edits were required.
- Spirit v0.1 uses an independent 108-slot procedural pixel pool. Motes follow smooth elliptical/orbital paths with phase offsets, restrained violet/ivory/lilac color and gentle alpha pulses. The purple `fire_medium_purple` source strip is a visual reference only; the runtime does not draw that strip. It uses the already-present `weaponfx/shock_pixel_1x1.png` pixel primitive.
- Mixed dispatch is additive: Spirit-only, Poison+Spirit, Fire+Spirit, Cold+Spirit and Shock+Spirit each retain their existing effect layers. Spirit has no PointLight in v0.1; defer lighting until particles are built and visually accepted.
- The Spirit runtime is included in the existing PixelParticleAssets disposal lifecycle. Fire, Cold, Shock, Poison, DynamicLight and legacy unused renderers are otherwise untouched.
- Python static validation PASS: register/parameter bounds, 4-bit operand and invoke argument-width audit, method-local branch labels, classifier/dispatch/disposal references and patch ZIP CRC. No Smali assembler was available; no Apktool M build, DEX verification, APK build/install or device test was performed.
- Status: **static-validated candidate; not runtime accepted**.
- First checks: Apktool M build; confirm the `WeaponFX SPIRIT v0.1.0 orbital pixel runtime reached` log; test Spirit primary and secondary damage; check idle/attack and sword/axe/staff/wand/bow/zweihander; regression-check Fire, Cold, Shock and Poison including location transitions.
- Full implementation record: [WeaponFX Spirit v0.1](weaponfx/WEAPONFX_SPIRIT_IMPLEMENTATION_V0_1_2026-12-10.md).



## WeaponFX Fire + Spirit Light Rework v1 (2026-12-10)

- Latest inspected user source: `EK ENB 3.0_src.zip`, SHA-256 `8fc8782048d6c534b1a5b1a606f1e805200fb0579a29d617bc9c666a32f31e09` (5,086 entries; ZIP CRC PASS).
- Candidate patch: `WeaponFX_Fire_Spirit_Light_Rework_v1_2026-12-10.zip`, SHA-256 `6f3c70f6d983f2f95363bf47c8b7bc95eecad8833a303690f6485b3307ce582c`.
- Fire: restore nominal PointLight radius 72, retain softened alpha, and reintroduce the existing `WeaponFXGlow.draw` pass in the active Generic renderer. Fire v3 particle pool remains intact.
- Spirit: replace lilac/blue particle palette with ivory/pale gold/white-gold; add dedicated radial glow texture `weaponfx/weapon_glow_radial_spirit_128.png`, Spirit PointLight runtime (nominal radius 44), and DynamicLight tick/reset/disposal hooks.
- Ambient adaptation: both world-light radii scale against RayHandler global ambient Color through a narrow public bridge in `c/f.smali`. Nearby individual torch/lantern PointLights are not yet sampled; particle/sprite brightness is not yet ambient-modulated.
- Static checks: ZIP CRC, branch-label audit and 4-bit register/invoke audit PASS. No Smali assembly, Apktool M build, DEX verification, APK build/install or device test performed. Candidate only.
- Full details and test matrix: [WeaponFX Fire + Spirit Light Rework v1](weaponfx/WEAPONFX_FIRE_SPIRIT_LIGHT_REWORK_V1_2026-12-10.md).


## WeaponFX Fire + Spirit Adaptive Rework v2 (2026-12-10)

- Latest user source inspected for this candidate: `EK ENB 3.0_src.zip`, SHA-256 `8fc8782048d6c534b1a5b1a606f1e805200fb0579a29d617bc9c666a32f31e09`.
- User confirms patch `WeaponFX_Fire_Spirit_Light_Rework_v1` (SHA-256 `6f3c70f6d983f2f95363bf47c8b7bc95eecad8833a303690f6485b3307ce582c`) correctly attached the Spirit PointLight to the Spirit effect.
- User confirms `WeaponFX_Fire_v3_Local_Surface_Scale_v0.1` (SHA-256 `a24a0747cfedd6989ddfe2fb1011c9ece2e48fb3e67bae67d0a52c266b5b619a`) is the Fire v3 patch that produced the desired visual result. It does NOT repair incorrect handle/grip mask points; those were corrected separately by recalculating the WFXM mask points. Do not conflate mask geometry repair with Local Surface Scale.
- Candidate patch: `WeaponFX_Fire_Spirit_Adaptive_Rework_v2_2026-12-10.zip`, SHA-256 `8b975ce2f47e3492d9961fb5c83f0b8302d0552d705d2ae560d598b5376fb528`.
- Fire: keeps Fire v3 persistent pool/physics; carries Local Surface Scale v0.1 `WeaponFXFireParticlePoolRuntime.smali` byte-for-byte; restores Fire PointLight radius 72 with ambient/local-source adaptive radius and alpha. The accepted local sheath alpha is not dimmed.
- Spirit: keeps the confirmed Spirit light route/lifecycle; replaces fixed frame-center radial glow with a compact glow sized/centered from transformed WFXM bounds; adds a white/ivory/gold radial texture; uses distinct sacred-gold, warm-ivory and white-hot particle colors; Spirit PointLight radius 56 with adaptive radius/alpha.
- Adaptive lighting: reads RayHandler ambient color and samples the strongest distance-attenuated nearby positional light from RayHandler active/static light arrays. WeaponFX lights at the queried weapon origin are skipped to avoid self-feedback. Runtime coordinate/list behavior still needs user verification.
- Patch includes only changed/new Smali, the Spirit radial PNG and README. Copy the PNG to `weaponfx/weapon_glow_radial_spirit_128.png` in the game asset root.
- Python static checks PASS: ZIP CRC; register totals; narrow 4-bit operands; non-range invoke limits; method-local labels; Spirit light lifecycle and glow dispatch references. The Local Surface Scale file is byte-identical to the supplied v0.1 patch.
- No Smali assembly, Apktool M build, DEX verification, APK install or in-game test was performed by the assistant. **Candidate only; awaiting user-side build/test.**
- Full report and test matrix: [WeaponFX Fire + Spirit Adaptive Rework v2](weaponfx/WEAPONFX_FIRE_SPIRIT_ADAPTIVE_REWORK_V2_2026-12-10.md).


## 9. WeaponFX Spirit visual particle audit — 2026-12-10

- Latest user capture `791618.mp4` shows Spirit particles as detached square chips at normal gameplay scale.
- Exact uploaded source inspected: `EK ENB 3.0_src.zip`, SHA-256 `01dc6ee44bcd468fe3f73e42ed871bd9f96de047ea9f324a75ea6bdba0d77b27`, 5,094 ZIP entries, CRC PASS.
- Confirmed root cause in `WeaponFXSpiritRuntime.drawParticles()`: all three particle kinds call the same `drawPixel()`, whose TextureRegion comes from `weaponfx/shock_pixel_1x1.png` with Nearest filtering. Kind currently changes tint/size, not shape. Do not try to solve this by simply increasing particle size or alpha.
- Fire v3.4 provides the relevant proven pattern: keep the persistent particle pool/simulation and replace the stretched 1x1 primitive with a 48x48 RGBA soft radial sprite, Linear filtering and smaller size classes. Fire's wide sheath is a separate layer and should not be copied wholesale into Spirit.
- Poison provides multi-stamp geometry: droplets use a short offset tail; bubbles use a separate highlight mark. Poison still uses 1x1 marks, so it is a geometry reference, not a finished Spirit sprite solution.
- Shock's accepted visual is built from directional micro-arcs and node/halo layers plus a separate three-slot PointLight pool. Shock-specific segment/node assets must not be reused as Spirit art.
- Existing project tools: Python/Termux WeaponFX Mask Generator creates WFXM geometry and previews, not particle artwork. Pixel Particle Prototype v2 documents a 256x256 RGBA atlas with 13 regions and a Java loader; its historical note says the exact game lifecycle hook was not integrated. Do not assume it is active.
- Decision: preserve Spirit's 108-slot pool, delta-time motion, WFXM spawn anchors and attack cadence. Replace only the drawing primitive selection with a dedicated Spirit atlas: elongated Sacred Mote, curved Sacred Wisp, four-point Sacred Star and a rare compact attack flash. Each kind must use its own TextureRegion/geometry; color tint alone is insufficient.
- Next gate: produce atlas/contact sheet and normal-game-scale previews over sword, axe/hammer, zweihander and staff/wand masks; then integrate an isolated Spirit asset owner with validated region bounds, fail-soft loading and explicit disposal. Confirm the decoded APK asset root and lifecycle hook before relying on any PNG path.
- Full audit: [WeaponFX Spirit visual particle audit](weaponfx/WEAPONFX_SPIRIT_VISUAL_PARTICLE_AUDIT_2026-12-10.md).
- Repository audit commit: `9254e0219c0e8de4ed71032a9d30b78468604db9`.
- No new runtime patch, Smali assembly, Apktool M build, DEX verification or device test is claimed in this audit.


### Spirit procedural primitive prototype v2 — 2026-12-10

- Deterministic Pillow generator committed: `tools/weaponfx/generate_spirit_sacred_primitives.py` (commit `b0722ae81e7d3ba3217869843ebe0a38c3ee0c75`).
- Generated atlas: 256×64 RGBA, four 64×64 regions (Sacred Mote, Sacred Wisp, Sacred Star, Sacred Burst).
- Atlas SHA-256: `dc2863637bc8098da09d8fdb817d44c08b129598db94bdb494701c9edb08c5ee`.
- Package SHA-256: `8abb62b140194eec96773de2c6a64447096ff8a5eadf76712b5f30683123c836`.
- This is an art prototype, not a runtime patch. Do not install it as if the existing Spirit runtime could automatically resolve the atlas. Asset owner, region selection by particle kind, fail-soft load and disposal hooks are still pending.
- Detailed audit and generator notes: [Spirit visual particle audit](weaponfx/WEAPONFX_SPIRIT_VISUAL_PARTICLE_AUDIT_2026-12-10.md).


## WeaponFX Spirit Sacred Atlas Cleanup v0.2 (2026-12-10)

- Latest uploaded source re-inspected: `EK ENB 3.0_src.zip`, SHA-256 `7f86415fe0264f8ba556e43014bbbe381a90925750cfb69e6c6eba53da64ecf0`, 5,095 ZIP entries.
- Patch: `WeaponFX_Spirit_Sacred_Atlas_Cleanup_v0_2_2026-12-10.zip`, SHA-256 `1e192c7b06479f126dd7c23be498e86b14ca5205bc38c05d6184562001d783fb`.
- Confirmed square sources: active legacy `drawCore()` sampled up to 36 mask points and drew 1x1 pixel stamps; the Sacred Atlas helper fell back to the legacy pixel if the atlas was missing; Sacred Core glints and Sacred Burst flashes also drew the pixel region. The required atlas PNG was absent from the uploaded source archive.
- v0.2 removes the active legacy core draw call, removes the pixel fallback, adds atlas-load diagnostics, routes Sacred Core glints to Star and Sacred Burst flashes to Burst, and packages the PNG at `assets/weaponfx/spirit_sacred_primitives_64x64.png`.
- Atlas: 256×64 RGBA, four 64×64 cells: Mote (0), Wisp (1), Star (2), Burst (3). Runtime internal path: `weaponfx/spirit_sacred_primitives_64x64.png`.
- Static checks PASS: archive contains only four changed Smali files, one required PNG and README; PNG dimensions/path; removed legacy draw dispatch; atlas dispatch for Core/Burst; no fallback to pixel; edited local-register bounds.
- NOT performed: Smali assembly, DEX verification, Apktool M build, APK installation or game test. This patch is a static-validated candidate awaiting user-side build and visual confirmation.
- Full report: [WeaponFX Spirit Sacred Atlas Cleanup v0.2](weaponfx/WEAPONFX_SPIRIT_SACRED_ATLAS_CLEANUP_V0_2_2026-12-10.md).
- Do not modify Fire, Cold, Poison or Shock during the Spirit visual test.


## WeaponFX Spirit Scaled Readability v0.3 — 2026-12-11

- Current incremental patch: `WeaponFX_Spirit_Scaled_Readability_v0_3_2026-12-11.zip`.
- SHA-256: `6078c3361a6fe986ec9497a0dd34e9df4cf8665811e4dd4d5fe99f717bf66085`.
- Apply over `WeaponFX_Spirit_Sacred_Atlas_Cleanup_v0_2_register_fix_2026-12-10.zip`. This v0.3 archive is incremental and expects the v0.2 register-fixed baseline.
- Main change: Spirit particle emission count now scales with max rendered weapon dimension: `clamp(floor(maxDim * 0.06) + 1, 1, 3)`. The original emitter logic remains in `spawnOne`.
- Particle sprite size multiplier: 1.25x after existing motion-profile scaling.
- Sacred contour glint target count: `clamp(floor(maxDim * 0.45), 6, 18)`; helper computes point stride. Star footprint: `clamp(avgDim * 0.024, 0.22, 0.90)`.
- Sacred Burst: dimension-scaled spread, 4–9 rays, 1.45x atlas primitive footprint; existing burst scheduling and pooled-light lifecycle retained.
- New helper: `WeaponFXSpiritScale.smali`.
- Static checks PASS: method balance, branch labels, 4-bit register operands, invoke 35c word counts, const/high16 low bits, wrapper argument mapping and call descriptors.
- NOT performed: Smali assembly, DEX/APK build, install or device gameplay test. User-side build and visual check are still required.
- Detailed report: [WeaponFX Spirit Scaled Readability v0.3](weaponfx/WEAPONFX_SPIRIT_SCALED_READABILITY_V0_3_2026-12-11.md).
- Test small dagger/short sword, one-handed sword/axe/hammer and zweihander. Verify no square fallback and no excessive solid aura.
- Do not modify Fire, Cold, Poison or Shock during this Spirit test.


### Spirit v0.3 register fix — 2026-12-11

- User-side Apktool M reported `Invalid register: v20` in `WeaponFXSpiritSacredBurstRuntime.smali`.
- Cause: `.locals 16` makes p4/p5 physical v20/v21; the 35c `invoke-static {p4, p5}` register list only supports v0-v15.
- Fixed by copying p4/p5 to v13/v14 using `move/from16`, then invoking `WeaponFXSpiritScale.burstSpread(FF)F` with `{v13, v14}`.
- Replacement archive: `WeaponFX_Spirit_Scaled_Readability_v0_3_register_fix_2026-12-11.zip`.
- SHA-256: `c2aa86274eb20a6cdc41c190785644022892669d6baecf49faf1b8a05d967102`.
- This is a replacement for the v0.3 archive, not a new feature patch. Apply it over the same v0.2 register-fixed baseline.
- Static check confirms the offending invoke no longer contains p4/p5 and the new invoke uses v13/v14.
- No APK build or game test claimed.
- Full note: [Spirit v0.3 Register Fix](weaponfx/WEAPONFX_SPIRIT_V0_3_REGISTER_FIX_2026-12-11.md).


## Spirit v0.3.1 Core Stride Correction — 2026-12-11

- User reported visual regression after Spirit v0.3 and uploaded a fresh source archive (SHA-256 `b316aae653b04585da4828e77612fbbe46473746c53c78b359d765b8f02a3869`).
- Confirmed bug: `WeaponFXSpiritSacredCoreRuntime.draw()` stored the contour stride in v2, then reused v2 as an X coordinate in the atlas draw argument setup. The next `rem-int` read the overwritten float bits as a divisor.
- Correction: preserve stride in v13 and use v13 for the modulo test.
- Patch: `WeaponFX_Spirit_Scaled_Readability_v0_3_1_CoreStride_Fix_2026-12-11.zip`, SHA-256 `3a91846d21524b9211e5cb01cbc4e2fe02df0daf229f53972ee692718e291a2b`. Single-file replacement over v0.3 Register Fix.
- This is a confirmed logic defect, but it does not independently explain every sprite artifact in the screenshot. If the issue persists, capture a fresh WeaponEnchantmentFX log after installing the correction.
- No Smali assembly, Apktool M build or device test has been performed here.
- Immediate rollback option: restore the last user-confirmed v0.2 Register Fix baseline and remove v0.3 changes until validated.
- Detailed report: [Spirit v0.3.1 Core Stride Correction](weaponfx/WEAPONFX_SPIRIT_SCALED_READABILITY_V0_3_1_CORE_STRIDE_FIX_2026-12-11.md).
- Do not modify Fire, Cold, Poison or Shock.


## Spirit v0.3 regression audit and rollback — 2026-12-11

- User supplied baseline: `EK ENB 3.0_src_back.zip`, SHA-256 `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94`, 5,095 entries.
- Full ZIP comparison with later `EK ENB 3.0_src.zip`: exactly three changed Smali files (`WeaponFXSpiritRuntime`, `WeaponFXSpiritSacredCoreRuntime`, `WeaponFXSpiritSacredBurstRuntime`) and one added helper (`WeaponFXSpiritScale`). No non-Spirit files differed.
- Confirmed v0.3 Core bug: v2 held contour stride, then was overwritten by X coordinate in the primitive draw argument setup; next loop iteration used the overwritten value as divisor. v0.3.1 fixes only this register lifetime defect.
- v0.3 also increased spawn multiplicity (1–3 per pass, potentially a second spawn on attack cadence), particle size, burst count and burst primitive size. Do not layer v0.3/v0.3.1 onto the backup baseline.
- Rollback patch: `WeaponFX_Spirit_v0_3_Rollback_to_User_Backup_2026-12-11.zip`, SHA-256 `0abc35c68ff0392a05cd8b5e1523165062410cb6809c7993c0c1a4591fd76b69`. Replaces the three changed classes with exact backup versions and instructs deleting `WeaponFXSpiritScale.smali`.
- Detailed report: [Spirit v0.3 regression audit and rollback](weaponfx/WEAPONFX_SPIRIT_V03_REGRESSION_AUDIT_AND_ROLLBACK_2026-12-11.md).
- Recommended: re-establish backup stability first; then introduce only one isolated visual adjustment at a time. No build/device verification claimed.


## WeaponFX Spirit recovery and controlled v0.2.1 test — 2026-12-11

### Confirmed working baseline
- User applied rollback to supplied `EK ENB 3.0_src_back.zip` and confirmed: "Откат вернул работоспособность".
- Backup SHA-256: `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94` (5,095 entries).
- Treat this backup state as the working Spirit baseline.
- Spirit v0.3 and v0.3.1 are rejected experiments. Do not layer either over the working baseline.
- Full comparison found only three modified Spirit classes and one added helper in the later source archive. No non-Spirit Smali files differed.

### Current isolated experiment
- Patch: `WeaponFX_Spirit_Sacred_Primitive_Size_v0_2_1_2026-12-11.zip`.
- SHA-256: `5ff73bf59d4fb11554f8698a8f9e0fc4d8746f637bb0649cb46f54f9d978d640`.
- Replaces only `WeaponFXSpiritSacredPrimitiveAssets.smali`.
- Existing Sacred primitive width and height increased by 30%; shape ratios remain unchanged.
- Particle count, pool, cadence, motion, WFXM point sampling, Core stride, Burst count/scheduling, lighting, Fire, Cold, Poison and Shock remain unchanged.
- Static validation passed. No Smali assembly, Apktool build, APK build or device test was performed.
- This is not yet a user-confirmed working release; compare same weapon and scene with the backup baseline.

### Next steps
1. Keep the confirmed backup and rollback patch.
2. Apply only v0.2.1 over the confirmed backup state.
3. Build and test a dagger, one-handed sword and zweihander in the same scene.
4. If the visual improvement is good and no regression appears, only then plan a separate weapon-size-aware contour-density change.
5. Never combine particle count, contour stride and Burst changes in one patch.
6. Detailed docs: `weaponfx/WEAPONFX_SPIRIT_V03_REGRESSION_AUDIT_AND_ROLLBACK_2026-12-11.md` and `weaponfx/WEAPONFX_SPIRIT_SACRED_PRIMITIVE_SIZE_V0_2_1_2026-12-11.md`.


## WeaponFX Spirit Sacred Flow v0.3 — 2026-12-11

- New incremental patch: `WeaponFX_Spirit_Sacred_Flow_v0_3_2026-12-11.zip`.
- SHA-256: `f15be5885def65cad481cd5dcbb0c6bfb19e104f6134018114c3ab8c95168fd8`.
- Baseline: restored, user-confirmed working state from `EK ENB 3.0_src_back.zip` (SHA-256 `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94)); requires existing Spirit v0.2 Sacred Atlas resources.
- Bridge replaces static `WeaponFXSpiritSacredCoreRuntime.draw()` with new `WeaponFXSpiritSacredFlowRuntime.draw()`. Old Core source remains unchanged but is no longer called by the bridge.
- Flow uses transformed WFXM points, detects the dominant bounding-box axis, and moves 3–6 Sacred stars along that axis. Star count = `clamp(floor(span/24),3,6)`. Motion loops over 10 seconds, with evenly spaced phase offsets. Each star snaps to the nearest opaque transformed point.
- Star size = 1.8% of average rendered weapon dimensions. Batch packed color is saved/restored. Existing Burst call remains after Flow.
- Files: modified `WeaponFXSpiritSacredBridge.smali`; added `WeaponFXSpiritSacredFlowRuntime.smali`; README.
- Static checks PASS: labels, method balance, 35c register lists <=v15, range v9..v14, argument order, parameter moves. No APK/DEX build or device test performed.
- Risks: nearest dominant-axis point selection may pick guard/handle regions for unusual silhouettes; mask-pixel quantization may cause slight stepping. Test dagger, sword, axe/hammer, zweihander, plus horizontal/vertical/diagonal orientations.
- Keep rejected v0.3/v0.3.1 scaled-emission experiments off the working branch. Do not modify Fire, Cold, Poison or Shock.
- Detailed report: [Spirit Sacred Flow v0.3](weaponfx/WEAPONFX_SPIRIT_SACRED_FLOW_V0_3_2026-12-11.md).


## WeaponFX Spirit Sacred Flow visibility v0.3.2 — 2026-12-11

- User-tested v0.3.1 result: moving Sacred stars are visible only at maximum camera zoom.
- Cause identified in SacredFlowRuntime: star size used `average(scaleX, scaleY) * 0.018`; the values are renderer scale factors, not weapon pixel dimensions, so the resulting world-space primitive was too small.
- v0.3.2 changes only the star size multiplier from 0.018 to 0.09 (5x). Motion path, count, speed, point lookup, bridge, burst, particle pool and lighting remain unchanged.
- Patch: `WeaponFX_Spirit_Sacred_Flow_v0_3_2_Visibility_2026-12-11.zip`.
- SHA-256: `262381390c27396ea1eaab8c6affe30534a2dd67de0f8a02f5793901fb84b0f4`.
- Static checks passed; no Smali assembly, APK build or device test performed.
- User should compare normal and maximum zoom. If still too small, next step is a measured minimum world-space footprint, not an arbitrary multiplier escalation.
- Detailed report: [Sacred Flow Visibility v0.3.2](weaponfx/WEAPONFX_SPIRIT_SACRED_FLOW_VISIBILITY_V0_3_2_2026-12-11.md).


## WeaponFX Spirit v0.4.0 — procedural surface aligned with Poison (2026-12-11)

- User rejected the Sacred Flow / enlarged star visual direction as visually poor. Do not continue increasing star sizes or tuning Sacred Flow as the main Spirit effect.
- Compared user videos: `791688.mp4` (Spirit) and `791691.mp4` (Poison).
- Compared `WeaponFXPoisonRuntime.smali` and `WeaponFXSpiritRuntime.smali` from known-good backup `EK ENB 3.0_src_back.zip` (SHA-256 `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94`).
- Poison looks alive because of its procedural-pixel pipeline: up to 36 low-alpha points on the transformed WFXM surface, a 108-slot particle pool, three particle kinds with distinct vertical movement and size, sinusoidal lateral drift, fade, droplet tails and bubble highlights.
- Found Spirit divergence: surface core was disabled; particles were rendered as atlas stars/motes with orbiting movement; SpiritGlow and SacredBridge/Sacred Flow were added to the active draw path. Spirit.drawPixel() calculated centered x/y but passed original p2/p3 to Batch.draw, discarding the centering calculation.
- New incremental patch: `WeaponFX_Spirit_Procedural_Surface_Poison_Parity_v0_4_2026-12-11.zip`, SHA-256 `9410f6d73d2a30f5afe9e32c1a937b3366214a292674a5e08f81c7cee725d1eb`.
- Patch replaces only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritRuntime.smali`.
- v0.4 restores the 36-point low-alpha surface core in warm ivory/gold, Poison-style three-kind procedural pixel particles, kind-specific vertical motion/size, particle tails/highlights, and correct centered pixel drawing.
- Spirit draw path no longer calls SpiritGlow or SacredBridge/Sacred Flow. Sacred Flow/Atlas/Burst classes remain in the project but are dormant; do not delete until v0.4 gameplay is confirmed.
- Existing Spirit spawn cadence, 108-slot pool, WeaponFXMotionProfile and SpiritLightRuntime are retained. Poison/Fire/Cold/Shock/Death are untouched.
- Static checks PASS: method balance, labels, 35c register/word bounds, range invokes, 4-bit move/branch operands and literal ranges.
- Not performed: Smali assembly, Apktool/DEX/APK build, install or device test.
- Test normal zoom, idle surface, movement, attack, dagger, sword, hammer and zweihander. Confirm no oversized stars or detached star train.
- Detailed audit: [Spirit Procedural Surface Poison Parity v0.4](weaponfx/WEAPONFX_SPIRIT_PROCEDURAL_SURFACE_POISON_PARITY_V0_4_2026-12-11.md).


## WeaponFX Spirit Light Field — current source checkpoint (2026-12-11)

- Latest uploaded source: `EK ENB 3.0_src.zip`, SHA-256 `9f37a7c543ab348ee67a41e2a24ecca8e542128edc2ffe7ecf6e9e752f5ed69c`, 5,097 entries, ZIP CRC PASS.
- This is the source containing the user's v0.5.2 diagnostic build. In `WeaponFXSpiritRuntime.draw()`, `drawCore()` is not called; `drawParticles()` remains active. Attack latch and four-spark spawn loop are present.
- `WeaponFXGenericLayerRenderer` dispatches Spirit to `WeaponFXSpiritRuntime` and independently calls `WeaponFXSpiritLightRuntime.updateFromMask()` when Spirit is requested, including mixed profiles.
- `WeaponFXSpiritLightRuntime` computes the transformed WFXM centroid and owns a separate RayHandler PointLight. Its lifecycle is already integrated into `WeaponFXDynamicLight.tick/reset`; preserve this ownership.
- `WeaponFXSpiritGlow` contains `drawFromMask()` and loads `weaponfx/weapon_glow_radial_spirit_128.png`, but this PNG is ABSENT from the exact uploaded source archive. The active Spirit draw path does not call SpiritGlow. Do not simply re-enable the call until the asset is supplied/generated and packaged at the expected APK asset path.
- Existing SpiritGlow draws one centered radial stamp from transformed mask bounds. It is a primitive to extend into a multi-lobe spatial field, not a finished Light Field.
- WFXM point arrays are transformed opaque points, not ordered contour paths. Never connect adjacent array entries as a polyline. Family identity is available from the canonical resource key passed by GenericLayerRenderer through WeaponFXTemplateResolver.
- Canonical family coverage includes dagger, mace, maul, hammer/warhammer, wand, rod, staff/greatstaff/spiritstaff, swords, axes and bows. Include dagger, mace and wand as required profiles; bows need curved geometry sampling rather than a straight centerline.
- Architecture decision: separate (1) stable world PointLight anchor, (2) multi-lobe visual glow field with slow envelope/pulses, (3) detached ambient motes, and (4) independent short-lived attack burst pool. Do not copy Poison vertical motion or revive the orbiting star train.
- Proposed helpers: `WeaponFXSpiritLightFieldRuntime`, `WeaponFXSpiritMoteRuntime`, `WeaponFXSpiritBurstRuntime`; keep `WeaponFXSpiritRuntime` as dispatcher and preserve `WeaponFXSpiritLightRuntime` as PointLight owner. Avoid one global previous-centroid state for swing velocity; current draw API does not provide explicit weapon velocity.
- No new Smali patch, assembler run, Apktool build, APK build or device test was performed in this audit.
- Detailed source audit/design: [WeaponFX Spirit Light Field Architecture Audit](weaponfx/WEAPONFX_SPIRIT_LIGHT_FIELD_ARCHITECTURE_AUDIT_2026-12-11.md).
- Next: generate/restore and validate the missing 128x128 radial PNG; implement only the static multi-lobe glow first; test dagger, mace, wand, sword and bow before adding motes and attack bursts. Keep Fire, Cold, Poison and Shock untouched.


---

## WeaponFX Spirit update — Light Field v0.6.0 (2026-12-11)

Current working patch prepared from the exact uploaded `EK ENB 3.0_src.zip` (SHA-256 `9f37a7c543ab348ee67a41e2a24ecca8e542128edc2ffe7ecf6e9e752f5ed69c`).

### v0.6.0 patch contents
- Modified `WeaponFXSpiritGlow.smali`: added `drawLightField(Batch,FFFF,[I,String)`, which draws eight small radial stamps sampled across transformed WFXM opaque points. The point array is not treated as an ordered contour.
- Modified `WeaponFXSpiritRuntime.smali`: calls the light field before the existing detached particle pool. Existing ambient/attack particles are retained; surface core remains disabled.
- Added `assets/weaponfx/weapon_glow_radial_spirit_128.png`: generated 128x128 RGBA ivory/gold radial texture with transparent falloff.
- Existing `WeaponFXSpiritLightRuntime` PointLight and DynamicLight tick/reset wiring were not changed.
- Family key is passed to the helper, but family-specific stamp count/size is NOT implemented yet.

Patch archive: `WeaponFX_Spirit_LightField_v0.6.0_patch.zip`  
SHA-256: `7cc6fa578ddb7a375db7d549582e235d34f454d8f25e373c40ae1a1e6a02cf95`.

### Validation status
- Patch ZIP integrity: PASS.
- Static Smali structure: method/end-method counts, duplicate labels, branch targets and local register bounds PASS.
- PNG: 128x128 RGBA.
- Apktool/smali assembler was unavailable. No assembly, APK build or device test is claimed.
- Important: copy the PNG to the decoded APK asset root at exactly `assets/weaponfx/weapon_glow_radial_spirit_128.png`; otherwise the new visual field will fail-soft and detached particles will remain active.

### Next
1. Add family-specific profiles for dagger, mace/maul/hammer, wand/rod, staff, swords, axes and bows.
2. Tune stamp placement/size and brightness in-game at normal zoom.
3. Only after the static field is accepted, add slow field deformation/pulsation.
4. Then split ambient motes and attack sparks into dedicated runtimes if needed.

Detailed implementation audit: [WEAPONFX_SPIRIT_LIGHT_FIELD_ARCHITECTURE_AUDIT_2026-12-11.md](weaponfx/WEAPONFX_SPIRIT_LIGHT_FIELD_ARCHITECTURE_AUDIT_2026-12-11.md).


### Spirit v0.6.1 build correction — 2026-12-11
Apktool M 2.4.0-261209 rejected `WeaponFXSpiritRuntime.smali` with `Invalid register: v25`. Cause: compact `move-object v10, p0` in a method with `.locals 25`; physical p0 is v25 and the compact move format cannot encode it. Fixed to `move-object/from16 v10, p0`. Runtime behavior is unchanged.

Use `WeaponFX_Spirit_LightField_v0.6.1_register_fix_patch.zip` (SHA-256 `98bb4f1e66df3e42c3975ddd207e9d868331e729ee7c1ba4b4f98134a42b1298`). Static check found no other compact direct parameter copies above v15 in the two patched classes. Re-run Apktool M; assembly has not yet been independently verified.


---

## WeaponFX Spirit v0.7.0 — depth lighting and soft sheath (2026-12-11)

User review of gameplay capture: Spirit PointLight lacked depth and radius; requested a wider light plus a semi-transparent gold underlay following weapon shape without obscuring other effects.

### Patch
`WeaponFX_Spirit_LightField_v0.7.0_depth_and_sheath_patch.zip`  
SHA-256: `6f67d45ce2d023a071c212865d45db70b3d61adbff49a48a77cc177d6dc37912`.

### Changes
- `WeaponFXSpiritLightRuntime.smali`: core PointLight radius baseline 78 (breathes ±4), alpha 0.38; added a broad secondary gold PointLight radius 112, alpha 0.12. Both follow the WFXM centroid and are scaled by the ambient light profile. Both are explicitly removed by `clear()`; reset also clears both Color objects.
- `WeaponFXSpiritGlow.smali`: soft mask-following underlay now uses 16 radial stamps, alpha 0.09, diameter 20% of weapon size clamped to 8%-24%. This samples transformed opaque mask points; it is not a mathematically extracted contour path.
- `WeaponFXSpiritRuntime.smali`: retains the v0.6.1 fix `move-object/from16 v10, p0`.
- Detached particle pools and other elemental runtimes are unchanged.

### Static checks
ZIP CRC, Smali method structure, labels/branches, register-window bounds and non-range invoke register limits PASS. PNG is 128x128 RGBA. No assembler is installed in this environment, so no Smali assembly, APK build or device test is claimed.

### Device validation required
Check total light intensity and FPS, whether the secondary PointLight overlaps cleanly with other lights, cleanup after unequip/location changes, visibility of the weapon sprite under the faint underlay, and mixed Spirit+Poison rendering. If over-bright, reduce the wide-light alpha first. Do not modify Fire/Cold/Poison/Shock during this test.

Detailed audit: [Spirit Light Field v0.7.0 architecture and validation](weaponfx/WEAPONFX_SPIRIT_LIGHT_FIELD_ARCHITECTURE_AUDIT_2026-12-11.md).


---

## WeaponFX Spirit v0.8.0 — direct weapon illumination (2026-12-11)

The key finding from Fire source inspection: Fire's weapon illumination is not only its RayHandler PointLight. `WeaponFXFireParticlePoolRuntime.drawSurface()` draws a two-pass radial sheath directly from WFXM mask samples over the weapon sprite. This is the technique Spirit needed to make the weapon art itself glow.

Spirit v0.8.0 reworks `WeaponFXSpiritGlow.drawLightField()` to draw up to 24 transformed WFXM sample stamps, each with a soft amber outer halo (alpha 0.16) and a smaller ivory-gold core (alpha 0.22). It uses the Spirit-specific radial texture and restores Batch color. Spirit's v0.7.0 PointLights and detached sparks are unchanged. Fire classes are untouched.

Patch: `WeaponFX_Spirit_SurfaceIllumination_v0.8.0_patch.zip`  
SHA-256: `d2b9bad3e19a8a40baef49b73e06d4c12809bd3e865bf035c4f3a61f9a85ea7c`.

Static Smali checks passed (method counts, labels, register bounds, Batch.draw range). Apktool/smali assembly, APK build and device validation have NOT been performed. First device targets: staff/greatstaff/spiritstaff and mace/hammer/warhammer.


---

## WeaponFX Spirit v0.8.1 — geometry fix (2026-12-11)

The v0.8.0 visual test showed no meaningful difference. Source audit found a register-clobber bug in `WeaponFXSpiritGlow.drawLightField()`: the WFXM point-array length was overwritten by the float stamp diameter before the sampling loop. This corrupted sample indexing and could reduce the intended 24 radial stamps to one.

v0.8.1 replaces that method:
- Preserves WFXM array length and evenly samples up to 24 points with `i * length / count`.
- Uses Fire's `surfaceDimension()` principle: 65% of the smaller WFXM extent, capped at 42% of the larger weapon draw dimension.
- Family size multipliers: staff/greatstaff x1.5; mace/hammer/warhammer/maul x1.7; wand/rod x1.2.
- Retains amber outer halo + ivory-gold core and restores Batch packed color.
- Only `WeaponFXSpiritGlow.smali` is changed; current source already contains the required Spirit radial PNG.

Patch: `WeaponFX_Spirit_SurfaceIllumination_v0.8.1_geometry_fix_patch.zip`  
SHA-256: `d0e2da1719df043a79f3b1601ab9c7fcd3deb2af8c0f286c0e5660098408d39e`.

Static Smali checks passed: register bounds, non-range invoke register limits, labels, and Batch invocation windows. Apktool assembly, APK build, and device test have NOT been performed.


---

## WeaponFX Spirit v0.8.2 — register fix (2026-12-11)

Apktool M rejected v0.8.1 with `Invalid register: v16` in `WeaponFXSpiritGlow.smali`. v0.8.2 keeps all arithmetic/comparison and 4-bit conditional branch operands in v0-v15, uses low locals for sample index/counter, and uses `move/from16` for the packed Batch color restore. The visual algorithm is unchanged.

Patch: `WeaponFX_Spirit_SurfaceIllumination_v0.8.2_register_fix_patch.zip`  
SHA-256: `494bea0107481389e38e8ed398ef512a08d92701b5f94a1d5b8204ec71a1c1ca`.

Static register-format checks passed. Awaiting Apktool M assembly confirmation.


---

## v0.8.2 test result: patch not present in newly uploaded source (2026-12-11)

After the user reported no visible gold illumination, the newly uploaded `EK ENB 3.0_src.zip` was inspected. It still contains the old `WeaponFXSpiritGlow.drawLightField()` implementation with `.locals 16`, not the v0.8.2 method with `.locals 22`. The two files are not identical.

The Spirit call chain is present (GenericLayerRenderer → SpiritRuntime → SpiritGlow.drawLightField), and the radial PNG exists at `assets/weaponfx/weapon_glow_radial_spirit_128.png`. The immediate issue is that the latest uploaded decoded source does not contain the v0.8.2 patch. This alone does not prove which APK is installed on the device.

Reapply `WeaponFX_Spirit_SurfaceIllumination_v0.8.2_register_fix_patch.zip`, verify the method body, rebuild and retest. If still invisible, inspect Spirit dispatch and texture-load logs.


---

## WeaponFX Spirit v0.8.3 — coordinate fix (2026-12-11)

After confirming v0.8.2 was present in the user's latest decoded source, the Spirit sheath still rendered invisibly. Source audit found the world-space center in `drawLightField()` was overwritten by RGBA color values before both `Batch.draw()` calls. v0.8.3 saves center X/Y in v5/v6 and uses those values for both radial layers.

Patch: `WeaponFX_Spirit_SurfaceIllumination_v0.8.3_coordinate_fix_patch.zip`  
SHA-256: `a09ecfee8936ad9957f6af01dff74be2d04fbeffbf068a36417c16ad8e645553`.

Static checks: ZIP CRC, register bounds, invoke register windows, labels/branches and saved center usage PASS. Apktool assembly, APK build and device test have NOT been performed. Replace only `WeaponFXSpiritGlow.smali`; keep the existing Spirit radial PNG.


---

## WeaponFX Spirit — EWW semantic sidecar research (2026-12-11)

**Read next:** [EWW semantic sidecar audit](weaponfx/WEAPONFX_SPIRIT_EWW_SEMANTIC_SIDECAR_AUDIT_2026-12-11.md).

- User supplied `WeaponFX_by_Eww.zip`, SHA-256 `4487544901eca1f9a29906092f863f1b14efe41972a8b1157f987b52ee66ad04` (208 ZIP entries).
- The archive documents 90 weapon-sheet datasets and includes `README.md`, `HOW_IT_WORKS.md`, `index.txt`, matching EWW PNG/TXT data, generator scripts and integration examples.
- Eight requested mainhand datasets (female/male Greatstaff, Mace, Staff, Wand) were parsed: 516 frame records, 11,567 emission samples, 0 malformed records, 0 sample coordinates outside 140×140, and no frame above 32 samples.
- EWW TXT includes original source-sheet frame coordinates (`col,row`), compact atlas crop coordinates (`ax,ay,w,h`), crop origin (`ox,oy`), working-end anchor (`tip`), light anchor (`light`) and per-frame emission samples (`x,y,t,weight`).
- EWW's own `tools/verify.py` validates the 12-character `src=` MD5 prefix against the original game composite PNG. The eight 1260×1540 PNGs separately uploaded in the dialogue are diagnostic/contact-sheet images, not those original source sheets. Exact source identity against the target APK remains unverified.
- **Integration gate remains open:** obtain the eight original composite source PNGs from the exact target asset build, validate their MD5 prefixes, then confirm frame mapping. Do not copy the EWW coordinates into runtime before that.
- **WFXM invariant:** all existing WFXM files remain immutable. EWW is an additive semantic sidecar only; do not merge it into, regenerate, rename or replace WFXM.
- Proposed Spirit architecture: current WFXM geometry remains the fallback/runtime geometry; validated EWW anchors and emission samples are consumed through a separate read-only sidecar loader.
- No EWW runtime sidecar, Smali patch, APK build or device test was performed in this research step.
- Audit details, per-family counts and exact next steps: [WEAPONFX_SPIRIT_EWW_SEMANTIC_SIDECAR_AUDIT_2026-12-11.md](weaponfx/WEAPONFX_SPIRIT_EWW_SEMANTIC_SIDECAR_AUDIT_2026-12-11.md).



### Correction — eight Spirit weapon PNGs already uploaded (2026-12-11)

The user had already supplied all eight `female/male_mainhand_{greatstaff,mace,staff,wand}.png` files in the prior dialogue. They are present in the working runtime and each is 1260×1540 RGBA, matching a 9×11 grid of 140×140 frames. Do not ask the user to upload them again.

The previous statement that they were merely diagnostic images and therefore not the relevant source sheets was too strong. EWW `src=` MD5 prefixes hash exact source-file bytes; a mismatch against a platform-normalized upload does not prove pixel/source mismatch. Continue with pixel/frame correspondence analysis using the eight existing attachments. If exact original byte identity cannot be established from normalized images, mark only the byte-MD5 check inconclusive; do not treat the files as absent.

Full filenames and SHA-256 values are recorded in [the EWW semantic sidecar audit, correction section](weaponfx/WEAPONFX_SPIRIT_EWW_SEMANTIC_SIDECAR_AUDIT_2026-12-11.md#9-correction--original-dialogue-pngs-are-available-2026-12-11). Existing WFXM remains immutable.


---

## WeaponFX Spirit Environment Light Balance v0.5.8 (2026-12-15)

- User compared captures 856001.mp4 and 856007.mp4; v0.5.7 environment illumination visually overpowers/competes with the golden weapon light.
- v0.5.8 candidate reduces only the independent environment PointLight alpha from 0.38 to 0.14 and increases its ray count from 8 to 16. The six golden spark lights, WFXM centroid placement, size-aware radius formula (88..144 clamp), and lifecycle hooks remain unchanged.
- Patch: `WeaponFX_Spirit_v0.5.8_Ambient_Balance.zip`; SHA-256 `49f41015970e1de2f73bc8bfa33ba3e26fe628426902a1dab43f27ca10b5fc42`. It replaces only `WeaponFXSpiritEnvironmentLightRuntime.smali` and includes a README.
- Python static checks PASS: method structure, method-local labels, branch targets, compact invoke/register bounds, expected constants and ZIP CRC.
- No Smali assembly, Apktool build, APK installation or device test was performed. Await user-side build and visual acceptance.
- Important source boundary: this patch is incremental on the user-supplied v0.5.7 register-fix class. A full current decoded Smali archive was not supplied in this step; verify compatibility before merging with any other/newer Spirit implementation branch.
- Detailed record: [Spirit Environment Light Balance v0.5.8](weaponfx/WEAPONFX_SPIRIT_ENVIRONMENT_LIGHT_BALANCE_V0_5_8_2026-12-15.md).


---

## WeaponFX Spirit v0.5.10 — Spark Polish (2026-12-15)

- User requested to freeze geometry until additional tests on weapons with other elemental effects. The historical mace handle/head placement issue remains open; do not alter WFXM, MaskTransform, FrameMapper, centroids, environment-light geometry or family profiles in this patch.
- Reviewed GitHub records:
  - `WEAPONFX_FIRE_V3_LOCAL_SURFACE_SCALE_2026-12-09.md`: Crushing Ember (item 585, family mace) had an oversized Fire surface glow because full weapon-frame dimensions were used instead of the localized WFXM point-cloud extent. This was a renderer scale issue, not missing WFXM points.
  - `WEAPONFX_FRAMEMAPPER_ATLAS_COORDINATES_2026-12-09.md`: a possible normalized-UV vs integer-region-coordinate frame-address mismatch was identified, but not proven as the sole cause. Keep it separate pending broad device tests.
  - `WEAPONFX_SPIRIT_LIGHT_FIELD_ARCHITECTURE_AUDIT_2026-12-11.md`: WFXM point arrays are opaque pixels, not contour-ordered polylines; never connect adjacent row-major points.
- Exact baseline supplied in this dialogue: `EK ENB 3.0_src.zip`, SHA-256 `dffba838d561e435fbb401ff74b7aad51b4ad2987d136d90481a8a7d9b08605c`, 5,100 entries.
- v0.5.10 patch: `WeaponFX_Spirit_v0.5.10_Spark_Polish.zip`, SHA-256 `742b7cf8c231ddca2da97c60cc182d3dd57ea36297e1a46d1e510d7e71798869`.
- Patch files only: `WeaponFXSpiritSparkLightRuntime.smali`, new `WeaponFXSpiritSurfaceSparkRuntime.smali`, and `WeaponFXSpiritRuntime.smali`.
- Six spark PointLights: rays 6→8; RGB (1.00, 0.68, 0.24)→(1.00, 0.74, 0.18); alpha 0.28→0.32. Six slots, positions, lifetime/expiry and ownership remain.
- New helper draws eight small animated ivory-gold glints sampled from existing transformed opaque WFXM points. It advances the sample window across the point array, draws pixels only, creates no PointLights, and never joins points into a line. It is called inside SpiritRuntime's existing Batch color save/restore try block; reset is forwarded from SpiritRuntime.reset().
- The supplied SparkLightRuntime had six missing `.end method` terminators for update0..update5; v0.5.10 closes each before the matching expireN method.
- EnvironmentLight, DynamicLight, MaskTransform, FrameMapper, GenericLayerRenderer, all WFXM/EWW assets, detached particle pool, Fire, Cold, Poison and Shock are untouched.
- Static Python checks PASS: changed/new method delimiters, local labels/branch targets, compact invoke register bounds, helper has no explicit local v16+, helper Batch.draw signature matches existing Spirit pixel draw, no PointLight/RayHandler calls in helper, ZIP CRC PASS.
- Not performed: Smali assembly, Apktool/DEX/APK build, install or device test. Await Apktool M 2.4.0-261209 and device validation.
- Detailed record: [WeaponFX Spirit v0.5.10 Spark Polish](weaponfx/WEAPONFX_SPIRIT_SPARK_POLISH_V0_5_10_2026-12-15.md).


## WeaponFX Fire v3.6 — Controlled Flame trial (2026-12-15)

- Exact source: user-supplied `EK ENB 3.0_src.zip`, SHA-256 `dffba838d561e435fbb401ff74b7aad51b4ad2987d136d90481a8a7d9b08605c` (5,100 entries).
- Candidate patch: `WeaponFX_Fire_v3.6_Controlled_Flame_Trial.zip`, SHA-256 `be4a50c4debfc5f9ea7712041ad2b1fab7d68d7e52c7af39e093be2677715574`.
- One Smali file only: `WeaponFXFireParticlePoolRuntime.smali`.
- Trial changes: detached particle emission every second renderer pass (surface still draws every pass); surface glow samples 24→16; sample indices distributed over the complete WFXM point array with `i * pointCount / sampleCount`.
- Preserved: 72-slot pool, particle kinds/colors/lifetimes/velocities, existing local WFXM surface-dimension clamp, FireLightRuntime and lifecycle, WFXM/MaskTransform/FrameMapper, Spirit/Cold/Shock/Poison/Decay.
- GitHub historical Fire v3 local surface scale note reviewed; current supplied source already contains its localized extent helper. No mask regeneration or geometry edits.
- Python static validation PASS: method boundaries, unique labels, resolved branches, compact invoke bounds, explicit register window checks, ZIP CRC. Exactly two methods changed within the one Smali class.
- Not performed: Apktool M Smaling, DEX/APK build, install or device runtime test.
- Status: **experimental candidate, not release accepted**. User-side build and comparison required. Rollback: restore only `WeaponFXFireParticlePoolRuntime.smali`.
- Detailed report: [WeaponFX Fire v3.6 Controlled Flame trial](weaponfx/WEAPONFX_FIRE_V3_6_CONTROLLED_FLAME_TRIAL_2026-12-15.md).


---

## WeaponFX Fire — Layer-Isolation Diagnostics (2026-12-15)

- Latest exact Smali baseline supplied by user: `EK ENB 3.0_src.zip`, SHA-256 `7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c`, 5,101 ZIP entries.
- Companion assets baseline: `assets.zip`, SHA-256 `1d398cddcadac9d139d2032107dee002b0c52eb5083d888d31b720b505aff5aa`, 123 entries.
- Uploaded Smali already includes Fire v3.6 pool changes and v3.7 light containment: every-second-render-pass detached spawn gate, 16 WFXM surface samples, base PointLight radius 48, breathing amplitude 1.5, alpha 0.16, and `WeaponFXLightingProfile.worldLightScale()`.
- Important finding: particle births are still gated by renderer-pass count, not elapsed time. This makes emission rate FPS-dependent; do not silently treat this as fixed by the elapsed-time particle update.
- Three mutually exclusive diagnostic patches were prepared:
  - A Particles only: disables Fire PointLight and Surface Sheath, leaves detached particles.
  - B Surface only: disables PointLight and detached particles, leaves WFXM Surface Sheath.
  - C PointLight only: disables ParticlePool dispatcher, leaves Fire PointLight.
- Patch SHA-256: A `67706488008d4c7e50985cc21626b5536dd80cf8178649e3441f367eee9247c4`; B `d790320ba0bdc37728277a78ef598831f1adcb6b4d5c7ddedc0244d1f6feb142`; C `55c10568e310aa99d0eefc428d8e458b18f686ce09dcee2aba6ab998f064027b`.
- Python static validation PASS for all three: method balance, local labels, branch targets, compact invoke bounds, ZIP CRC. No Apktool/Smali assembly or APK/device test performed.
- Tests must be run one at a time with a game restart and exact baseline restoration between variants. Do not change WFXM, MaskTransform, FrameMapper, local surface geometry, Spirit, Cold, Shock or Poison during this cycle.
- Detailed report: [Fire Layer-Isolation Diagnostics](weaponfx/WEAPONFX_FIRE_LAYER_ISOLATION_DIAGNOSTICS_2026-12-15.md).


### Adaptive-lighting ownership audit addendum — 2026-12-15

Repository documentation search mapped distinct existing light owners: Fire uses `WeaponFXFireLightRuntime` with `WeaponFXLightingProfile.worldLightScale`; Spirit has core/spark lights plus a separate environment-light runtime (v0.5.9 is a candidate pending runtime acceptance); Shock owns three pooled Micro-Arc PointLights; Poison owns one centroid-anchored PointLight with its own 150 ms expiry; Cold's exact direct/indirect light contribution remains unverified from source.

**Architecture correction:** do not centralize ownership of all PointLights in one manager. Share only scene-light sampling/response; preserve per-effect light owners and lifecycle. Keep the depth/diffusion renderer as a separate visual channel. Preserve the accepted RayHandler unlink-before-dispose path, Shock independent tick/reset, Poison own timeout/reset, and Spirit environment-light hooks. See [the detailed ownership audit](weaponfx/WEAPONFX_ADAPTIVE_LIGHTING_AND_FIRE_DIRECTION_2026-12-15.md).

This addendum is based on repository documentation/search, not a fresh inspection of the exact current Smali archive. Before code changes, inspect the newest user-supplied archive and verify RayHandler arrays, coordinate space, self-light exclusion and all exact signatures. The adaptive profile's nearby-light sampling remains a static hypothesis until runtime evidence confirms its coordinate relationship and response.


## WeaponFX RayHandler audit update — 2026-12-16

Read the current [Adaptive Lighting & Fire Direction audit](weaponfx/WEAPONFX_ADAPTIVE_LIGHTING_AND_FIRE_DIRECTION_2026-12-15.md) before touching lighting code.

Verified against `EK ENB 3.0_src.zip` SHA-256 `7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c` (5,101 ZIP entries; 4,873 Smali files; CRC passed):

- `Lc/b;->c:Z` is only assigned `true` in the constructor; no other Smali writes were found.
- The `Lc/b` constructor adds lights to `Lc/f;->f`; no Smali add-to-`g` site was found.
- `Lc/b;->b()` has an `f`/`g` removal branch, but the `g` branch is not reachable for ordinary instances under the observed Smali writes.
- The adaptive sampler checks both lists and returns the maximum contribution. The purpose and possible non-Smali population of `g` are unresolved.
- Withdraw the earlier migration hypothesis: no evidence in this archive shows WeaponFX lights migrating from `f` to `g`.
- Self-light rejection is based on squared distance <= `0.04` (0.2 units), not source ownership. This does not reliably exclude Spirit sparks away from the weapon centroid.

No code patch was made. Do not alter RayHandler or remove the `g` scan until external/native population is ruled out. Next audit: trace RayHandler lifecycle and all WeaponFX PointLight create/update/expire/reset paths.


## WeaponFX development direction — 2026-12-16 (authoritative)

**This section is the current owner-confirmed plan and supersedes older open-ended audit checklists.** Read it before continuing WeaponFX. Detailed historic findings remain in the linked reports; do not repeat those audits without new evidence.

- **Primary workstream: shared Adaptive Lighting & Depth.** Define one shared scene-light response/profile and a separate spatial depth/diffusion renderer. Keep decorative particles/clouds, actual RayHandler PointLights and depth rendering as distinct responsibilities.
- **Spirit:** visually good overall; no standalone redesign. Complete remaining environment interaction only through the shared lighting/depth work. Preserve golden weapon glow, six golden spark lights, particles, cadence and motion.
- **Fire:** retain ParticlePool, WFXM Surface Sheath and Fire PointLight as separate accepted layers. Continue visual refinement using current techniques. The rejected legacy green first-alpha `ProceduralFireRuntime` must not be reconnected.
- **Decay:** pending implementation.
- **Poison/Shock/Cold:** closed/accepted; do not rewrite or retrofit without a concrete reason and separate regression testing.

### Shared architecture rules
1. Shared sampler/profile; per-effect PointLight ownership remains with each effect runtime.
2. Exclude WeaponFX-owned light from its own adaptive sample. Current 0.2-unit distance filter is only a heuristic, not owner-aware filtering.
3. Keep depth/diffusion separate from particles and RayHandler PointLights.
4. Preserve effect color identity/brightness floors, lifecycle reset and unlink-before-dispose ordering.

### Execution order
1. Consolidate existing docs into a single responsibility/call map; do not repeat completed RayHandler/Spirit/Shock audits.
2. Define sampler/profile and depth-renderer contracts.
3. Implement shared layer with narrow hooks/helper classes and Python static Smali validation.
4. Integrate Spirit only through shared lighting; preserve particles and gold identity.
5. Refine Fire on the accepted base; never reconnect legacy green renderer.
6. Implement Decay.
7. Perform cleanup/performance audit after effect completion.

Before any code patch, obtain/verify the newest user-supplied Smali archive SHA-256. Static risks are not runtime-proven defects. Never claim assembly/build/install/runtime tests unless performed. See [the detailed Adaptive Lighting & Fire direction](weaponfx/WEAPONFX_ADAPTIVE_LIGHTING_AND_FIRE_DIRECTION_2026-12-15.md).


## WeaponFX patch candidate — scene-light ownership v0.1 (2026-12-16)

Patch archive: WeaponFX_Scene_Light_Ownership_v0.1.zip (11 Smali files + README).

Baseline source SHA-256: 7d881c24e1fbf4e419fd6a80222ce68a429116d57fa2d5c411c64585f367ec3c.

Purpose: replace positional-only self-light rejection in the shared RayHandler sampler with explicit ownership marking. A new WeaponFXLightOwnership.mark(Lc/b;) marks all 20 WeaponFX PointLight constructor sites; Lc/f;->sampleWeaponFXLightArray ignores marked lights while retaining normal world-light sampling and attenuation.

Python static validation passed (ZIP CRC, changed-file method/label checks, .locals structure and marker register operands). No Smali assembler/Apktool was available; this is NOT assembled, APK-built, installed or runtime-accepted. Apply only to the exact baseline SHA above, then build and test before treating it as stable.

Detailed implementation notes: weaponfx/WEAPONFX_ADAPTIVE_LIGHTING_AND_FIRE_DIRECTION_2026-12-15.md.


## WeaponFX Fire cloud render/lifecycle fix v1 (2026-12-16)

Latest source inspected: `EK ENB 3.0_src.zip`, SHA-256 `ccd72aa8e3b0faaf9856eb0458a250253be444317d12301a4e846692725d07b8` (5102 entries, CRC passed).

Patch: `WeaponFX_FireCloud_RenderLifecycle_Fix_v1.zip` (2 Smali files + README).
- Fixed procedural cloud Batch tint setup: `v13` previously held the template String but was reused as float RGB. Cloud tint now uses neutral white RGB; adaptive `worldLightScale()` remains alpha input.
- Added idempotent disposal of ProceduralFireRuntime Texture/Pixmap and connected it to FireParticlePoolRuntime.dispose().
- Python static checks passed: .locals register bounds, compact invoke windows, literal ranges, branch labels, duplicate method signatures, ZIP CRC.
- Not assembled with Smali/Apktool and not APK/device tested. This is a correctness/lifecycle candidate, not runtime-accepted.

Do not change cloud geometry/intensity in the same test. First apply/build/test this fix. Then tune existing procedural cloud volume and glow separately. No legacy green fire renderer.
Details: [Fire cloud render/lifecycle fix](weaponfx/WEAPONFX_FIRE_CLOUD_RENDER_LIFECYCLE_FIX_2026-12-16.md).


## Fire legacy procedural renderer removal v1 (2026-12-16)

Patch: `WeaponFX_Fire_Legacy_Runtime_Removal_v1.zip` (3 Smali files + README).
Baseline source SHA-256: `ccd72aa8e3b0faaf9856eb0458a250253be444317d12301a4e846692725d07b8`.

Confirmed two active calls to `ProceduralFireRuntime.draw(Batch,FFF)V`: in `WeaponFXFireParticlePoolRuntime.draw()` and `WeaponEnchantmentFXSmaliRuntime.draw()`. Both are disabled. The modern ParticlePool loop and WFXM Surface Sheath remain unchanged.

`ProceduralFireRuntime.smali` is replaced by a no-op compatibility stub retaining `draw(Batch,FFF)V` and `dispose()V`; it allocates no Pixmap/Texture and performs no drawing. Keeping the stub is safer for incremental installs and stale references than deleting the class immediately.

Python static checks: ZIP CRC, full source call-site scan, .locals register bounds, branch targets, exception-handler labels, stub signatures passed. No Smali assembler/Apktool/APK/device test claimed.

Details: [Fire legacy procedural runtime removal](weaponfx/WEAPONFX_FIRE_LEGACY_RUNTIME_REMOVAL_2026-12-16.md).


## WeaponFX Light Diagnostic Source Audit — 2026-12-16

The latest user-supplied source archive was re-opened and verified:
- `EK ENB 3.0_src.zip`, SHA-256 `908727cf6c2689356fa095435c6d616c394cbebc33bae963020538579926ec3b`
- 5,102 ZIP entries; ZIP CRC passed.
- Static Python inspection only. No diagnostic Smali patch has been created; no assembly/APK/device test.

Read [WeaponFX Light Diagnostic Source Audit](weaponfx/WEAPONFX_LIGHT_DIAGNOSTIC_SOURCE_AUDIT_2026-12-16.md) before continuing.

Key verified facts:
- `Le/a/c/b;` is the map class; `q()Le/a/c/b;` returns the current map, `F:Ljava/util/ArrayList;` stores MapLight entries, and `a(Ljava/lang/String;)V` loads a TMX.
- `MapLight` fields include `destroy`, `destructionTime`, `light:Lc/d;`, `nocturnal`, `owner`, `owner_id`, `radius`, `targetradius`, `type`, `x/y`, `isoX/isoY`, and `lastUpdate`. Several are package-private, so a WeaponFX-package helper cannot read all of them directly.
- `Lc/f;` stores RayHandler arrays `f/g` as package-private libGDX arrays and exposes `getWeaponFXAmbientColor()` and `getWeaponFXLocalLightBrightness(FF)F`. A minimal same-package diagnostic bridge is needed for raw membership snapshots.
- `Le/a/b/e;` contains `a()V` and `b()V`, but their exact lifecycle roles and the definitive main-menu transition still require complete body/caller tracing. Do not treat the earlier `a()V = show()` claim as fully verified yet.
- The user-selected stop criterion remains return to the main menu. Map/location transitions must not stop the session.

Next: inspect active gameplay screen/update context, confirm main-menu transition call chain, inspect exact PointLight fields/lifecycle and verify the existing file logger path/flush semantics. Then implement the helper and narrow bridges/hooks, validate with Python, and package only changed/new files plus README.


## WeaponFX Light Diagnostic Collector v0.1 — 2026-12-16

- Exact source archive SHA-256: `908727cf6c2689356fa095435c6d616c394cbebc33bae963020538579926ec3b` (5,102 entries; CRC passed).
- Candidate patch: `WeaponFX_Light_Diagnostic_Collector_v0.1.zip`, SHA-256 `4d01df0b7f5df5df8efb3bf7096d9775fdd3251129caebe8686557737e0c9784`.
- Six Smali files plus README: three modified (GameScreen render, MainMenuScreen show, ItemStatusDebugLog) and three new diagnostic classes/bridges.
- Starts when Player and current map are available in gameplay render; persists across map transitions; stops only in MainMenuScreen.show() while active.
- Logs player x/y and MapLight-compatible iso coordinates; map identifiers; MapLight owner/state/associated PointLight; PointLight RGBA/radii/raw flags; RayHandler f/g membership; ambient RGBA; local brightness; WeaponFX profile outputs.
- Uses the existing `Download/Log_ek/item_manager_debug_N.txt` append/UTF-8/flush writer through a dedicated diagnostic gate. Ordinary ItemManager logger settings and Lite filter remain unchanged.
- Sampling: once per second; writes full state changes and a five-second heartbeat; writes final snapshot before main-menu stop.
- Python static validation PASS: method boundaries, duplicate/unresolved labels, register bounds, v0-v15 compact invokes, custom signatures/fields, ZIP CRC.
- Not performed: Smali assembly, Apktool/DEX/APK build, install or device test. This is a candidate, not runtime-accepted.
- Detailed implementation report: [WeaponFX Light Diagnostic Collector v0.1](weaponfx/WEAPONFX_LIGHT_DIAGNOSTIC_COLLECTOR_V0_1_2026-12-16.md).


## Forge + ItemManager handoff (2026-12-16)

Для продолжения этих подсистем сначала прочитать [Forge + ItemManager cold start](COLD_START_FORGE_ITEMMANAGER_2026-12-16.md), затем [Forge decisions](../Кузница/README_DECISIONS_2026-12-16.md) и [ItemManager decisions](ITEMMANAGER_DECISIONS_2026-12-16.md). Эти документы фиксируют принятые контракты, тесты, запреты на регрессии и текущие границы задач.


## Fire diagnostic log filtering — 2026-12-21

The user supplied a new EK ENB 3.0_src.zip with SHA-256 869eb2142b97ea6eab1a4e46e793f80e410b9a4ccf40bee8a7d3e24505f1f95f (5,107 entries; ZIP CRC passed). This is a different archive from the previously used Fire baseline 5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4; do not cross-apply patches.

A Fire-only log filter candidate was prepared: WeaponFX_Fire_Log_Filter_v0.1.zip, SHA-256 40db24e2a643dd6f99bf848330ea31a24765d32e3b0db3109c552d7a5e8c289e.
- Generic ItemManager logging is held disabled through ItemStatusDebugLog.setEnabled(Z), while logDiagnostic(String) and the independent diagnosticEnabled gate remain intact for Fire FIRE_TRACE records.
- ItemManagerLifecycleDebugLog.append/flushIfSafe are no-op.
- ArbenosMightDiag.log is no-op, suppressing irrelevant EFFECT_STATE.
- WeaponEnchantmentFXLog.log retains only messages beginning with FIRE.

Expected output: Fire FIRE_TRACE in item_manager_debug_N.txt; Fire-only messages in WeaponEnchantmentFX_log.txt; no new ItemManager lifecycle or Arbenos diagnostic output. No visual Fire parameters or gameplay behavior were changed.

Python static checks and ZIP CRC passed. Smali assembly, Apktool build, APK install and device runtime tests were NOT performed. Candidate only, not runtime-accepted. Detailed report: [Fire Log Filter v0.1](weaponfx/WEAPONFX_FIRE_LOG_FILTER_V0_1_2026-12-21.md).
## Latest Fire runtime trace incident — 2026-12-20 (v0.2.4 root cause isolated)

The user supplied both runtime logs: `WeaponEnchantmentFX_log.txt` and `item_manager_debug_1.txt`. The item-manager diagnostic contains six Fire dispatch snapshots. The Fire dispatcher receives WFXM masks (40–76 points), and the WeaponFX-owned warm PointLight is created and updated in RayHandler. ParticlePool counters remain `active=0`, `spawn=0/0`, `surface=0/0`, `poolFrame=0`. The companion FX log reports ART VerifyError at `[0x84] copy-reference v8<-v0 type=Conflict`. Since ART rejects the class, zero spawn counters do not establish a spawn-algorithm failure.

**Root cause identified by full Smali control-flow inspection:** `draw()` stores the Batch reference in `v0`, but the `:template_changed` branch overwrites `v0` with integer `1` for `recordPoolReset(I)`. Later, `v0` is copied as a Batch reference. The branch merge therefore produces the exact primitive/reference conflict reported by ART. The v0.2.3 move of the nanoTime wide pair to `v23/v24` did not fix this separate clobber.

**v0.2.4 candidate:** replace that one temporary with `v2`, which is dead at the branch and reinitialized later. Preserve `.locals 25` and the `v23/v24` timestamp pair. Patch archive SHA-256: `d9dccb4efcaca857224d3f2611bbb7236db95dac8baac8ccaf816b3b332a96a3`. Payload: one modified `WeaponFXFireParticlePoolRuntime.smali` plus README. Python static checks and ZIP CRC pass. No Smali assembly, Apktool build, install or device test has been performed.

Read [Fire Runtime Trace v0.2.4 Batch Register Verifier Fix](weaponfx/WEAPONFX_FIRE_RUNTIME_TRACE_V0_2_4_BATCH_REGISTER_VERIFIER_FIX_2026-12-20.md). Next: apply only to the exact baseline SHA `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`, build, and confirm the VerifyError disappears and pool/surface counters become nonzero. Keep visual parameters, WFXM geometry and PointLight tuning unchanged during this acceptance test. Never reconnect legacy `ProceduralFireRuntime`.

## Latest Fire runtime trace incident — 2026-12-20

The latest user-supplied post-v0.2.2 logs still show `VerifyError` in `WeaponFXFireParticlePoolRuntime.draw(...)`: `[0x84] copy-reference v8<-v0 type=Conflict`. The exception is caught by `WeaponFXGenericLayerRenderer`. Fire dispatch and mask resolution work (`maskPoints=76` in later snapshots); the Fire PointLight is present in RayHandler, while particle counters remain `active=0`, `spawn=0/0`, `surface=0/0`. Thus v0.2.2 did not restore the visual ParticlePool/Surface Sheath class.

Exact source re-opened: `EK ENB 3.0_src.zip`, SHA-256 `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4` (5,105 entries; CRC passed).

Candidate v0.2.3 moves the `System.nanoTime()J` wide pair from `v8/v9` to `v23/v24` and raises `.locals` from 23 to 25. Only `WeaponFXFireParticlePoolRuntime.smali` is changed. Patch SHA-256: `b4873016ad646e191a26be2f12c215045679859a7a5b091589b2fd92789f7b25`. Python static register/encoding checks and ZIP CRC pass. No Smali assembler, Apktool build, install or device test was performed. This is a candidate, not runtime-accepted.

Read [Fire Runtime Trace v0.2.3 Wide Register Isolation](weaponfx/WEAPONFX_FIRE_RUNTIME_TRACE_V0_2_3_WIDE_REGISTER_ISOLATION_2026-12-20.md) before continuing. Next: user-side build/test on the exact source SHA; verify VerifyError disappears and FIRE_TRACE particle/surface counters become nonzero. Do not treat the old Dec 19 captures as evidence for any later build.


## WeaponFX Fire adaptive lighting curve v0.1 — 2026-12-21

Latest exact source re-opened: `EK ENB 3.0_src.zip`, SHA-256 `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`. The alternate uploaded copy SHA is `908727cf6c2689356fa095435c6d616c394cbebc33bae963020538579926ec3b`, so it is not the same baseline.

Candidate patch: `WeaponFX_Fire_Lighting_Curve_v0.1.zip`, SHA-256 `4f81a0403cdf8015b30cdbdb9356da964ef77456651c43a11e104077a935b183`.

- New Fire-only curve uses ambient luminance plus accumulated external PointLight contributions at the weapon centroid: `clamp(1 - 0.72 * max(ambientLuminance, localLightSum), 0.28, 1.0)`.
- New RayHandler methods sum external PointLight contributions across arrays F/G, saturate at 1.0, and exclude `weaponFXOwned` lights. The Fire-only sampler removes the old arbitrary 0.2-unit near-origin skip.
- Only `WeaponFXFireLightRuntime` is redirected. Shared `WeaponFXLightingProfile` and Spirit call sites are unchanged.
- The Fire PointLight radius and alpha retain a 28% floor in maximum illumination. ParticlePool and Surface Sheath are unchanged; visible flame particles are not disabled by daylight.
- Python structural/register checks and ZIP CRC passed. No Smali assembly, Apktool build, APK install or device runtime test was performed. Status is candidate only, not accepted.
- Test in darkness, near one torch, among overlapping torches, and in daylight. Confirm gradual halo contraction while the visible flame remains.

Detailed report: [Fire adaptive lighting curve v0.1](weaponfx/WEAPONFX_FIRE_ADAPTIVE_LIGHTING_CURVE_V0_1_2026-12-21.md).


## Latest Fire Surface Sheath finding and contour candidate — 2026-12-21

User runtime-tested `WeaponFX_Fire_Surface_Sheath_Off_v0.1.zip`: the large orange cloud disappeared completely in the supplied gameplay screenshot. This confirms the old Surface Sheath as the cause of the cloud in that tested scene. It does not establish that all Fire lighting behavior is solved.

A replacement candidate is prepared: `WeaponFX_Fire_Surface_Contour_v0.2.zip`, SHA-256 `e4479d1385cb9d101cc6d6d00e034ff028667b94998a24a2c0a7e1055ae15d95`. Baseline is the latest supplied `EK ENB 3.0_src.zip`, SHA-256 `869eb2142b97ea6eab1a4e46e793f80e410b9a4ccf40bee8a7d3e24505f1f95f`.

The old two-layer large-square sheath is replaced by one compact warm marker per sampled mask point (up to 16; 7.5% of the larger weapon dimension). ParticlePool and Fire PointLight remain unchanged. No other effect or shared lighting code is changed. Python structural, label, compact-register and ZIP CRC checks passed. No Smali assembler, APK build/install or runtime test was performed for v0.2. It is a candidate pending user-side build and device acceptance.

Test the same weapon in darkness and near a campfire. Confirm the broad cloud stays absent while small warm contour accents remain. Also check weapon switch, location transition and main-menu cleanup. Do not tune ParticlePool or Fire PointLight in this test. Detailed report: [Fire Surface Contour v0.2](weaponfx/WEAPONFX_FIRE_SURFACE_CONTOUR_V0_2_2026-12-21.md).



## ENB_new audit — latest findings (2026-12-25)

The old uploaded `classes2.dex` was parsed: it contains 39 custom-mod class definitions under the old `net/fdgames/mod` namespace. None retains its exact descriptor in `ENB_new.zip`, but 25/39 have same-basename counterparts under `net/enb/`. After package normalization, 105/107 method signatures across those 25 classes match exactly. This strongly indicates a package migration rather than wholesale deletion of the custom layer.

Open differences:
- `ForgeParameterCore.describe(IZIIIIZ)Ljava/lang/String;` changed to `describe(IIZ)Ljava/lang/String;`; the new ForgeWindow caller uses the new signature through ForgeParameterBridge. Old caller and method-body semantics still need comparison.
- `ModuleRegistry.dispatch(...,ModuleRegistry$Callback;)V` and the old Callback plus synthetic `$1`…`$5` classes are absent. Lifecycle methods remain.
- Five old ItemManager debug classes appear consolidated into `ItemStatusDebugLog`; verify semantics before calling them equivalent.
- `ItemOwnerMigrationCore` has a probable successor in `ItemOwnerMigration` / `ItemOwnerRegistry`; its new path is referenced by ItemStatusManager and ItemOwnerRegistry.
- `FrameworkFaultTestModule` has no same-name counterpart; likely test-only removal, not yet confirmed.
- Legacy `ProceduralFireRuntime` is absent; the modern WeaponFX Fire pipeline exists. Do not reconnect the rejected legacy implementation.

First-pass hook map: bootstrap in ExiledKingdoms before Main Menu; new-game hook in GameData; level-loaded hook in GameLevel; beforeSave/afterLoad in Serializer; onFrame in GameScreen. Read the audit report for caveats and exact evidence. No behavior/build/runtime conclusion has been made.


### New ENB runtime evidence and revised priorities (2026-12-25)

Owner-reported runtime observations:
- Elemental weapon effects work.
- Weapon sharpening/upgrades work.
- Unique item IDs are frequently lost during transfers between containers.
- The APK experiences crashes; exact stack traces are pending.

Interpretation: at least part of the custom WeaponFX and Forge paths is active. The ItemManager identity/ownership transfer path is independently suspect; do not treat Forge upgrade persistence and unique-ID ownership as one failure. Highest priority is tracing exact container routes through `ItemManagerTransferCore`, move/swap adapters, `ItemOwnerMigration`, `ItemOwnerRegistry` and `ItemStatusManager`. Preserve the working elemental effects and sharpening behavior.

Prior research by the same developer (developer identity is user-provided context, not independently verified):
- Hybrid: [research index](research/HYBRID_RESEARCH.md), [cold start](research/HYBRID_COLD_START.md), five numbered volumes.
- Hermes/SimCore: [reconstructed audit](research/HERMES_RECONSTRUCTED_AUDIT_2026-11-29.md), [cold start](research/HERMES_COLD_START.md), four continuation parts.
Use these as historical architecture references. Hybrid tends to extend original game seams; SimCore uses a separate state/component/rules/AI contract graph. Neither archive is drop-in proof of ENB_new behavior.

Read the detailed [ENB_new forensic audit](audits/ENB_NEW_SOURCE_FORENSIC_AUDIT_2026-12-25.md) for runtime evidence, old/new class mappings, unresolved source-count discrepancy and next steps.
