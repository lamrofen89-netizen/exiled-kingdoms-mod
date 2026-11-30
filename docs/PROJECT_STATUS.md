# Project status and handoff

**Last consolidated:** 2026-11-30. This is the current handoff snapshot. It distinguishes source inspection, static validation, and user-reported runtime confirmation.

## Solliga bounty candidate status — 2026-11-30

- Native bounty `#LOCATION#` mechanism and quest-location localization confirmed; no new rumor mechanic.
- Current local candidate v1.3: `Solliga_Bounty_v1_3_candidate.zip`, SHA-256 `ed56394d7d140119db1b56f2484c2204951eeb41485b092143c9aea2840e92e2`.
- v1.1 superseded due to incorrect spawn-table reading; v1.2 superseded due to location probability skew. Native variation and location selection are uniform; v1.3 has exactly two rows per location, equal 14.3% probability across all seven zones.
- Static checks PASS: 14 variations, unique IDs, all primary/secondary spawn IDs valid, all location IDs valid, 19-field RU target support, TMX XML and marker-only diffs, QuestVariation Smali register/label scan. Reward/difficulty profile, min/max levels, native quest stages/type and uniform selection behavior are also statically audited.
- No Smali assembly, APK build/install, or runtime test. Candidate remains unaccepted.
- Detailed audit: [Solliga bounty candidate audit 2026-11-30](audits/SOLLIGA_BOUNTY_AUDIT_2026-11-30.md). Cold-start recovery entry: [COLD_START](COLD_START.md).

## Current supplied source baseline (2026-11-21 20:35)

User-supplied archive: `smali.zip`, after the radial cooldown and Grimoire updates.

- Size: **5,645,526 bytes**
- ZIP entries: **4,943**
- Smali files: **4,726**
- ZIP CRC: passed.
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`

This supersedes the earlier same-day `smali.zip` baseline SHA `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876`. The current archive contains the exact HeroEquipmentItemBridge VerifyError correction payload byte-for-byte. Four additional ItemManager classes were modified alongside HeroEquipmentItemBridge, and ItemManagerPhysicalResolver.smali was added in the same update. The maintainer verified source/archive integrity, not an APK build.

## Grimoire interaction unification — active work 2026-11-18

- Prior Hero Grimoire interaction research was performed in the conversation “Аудит холодного старта”. The repository does not yet contain a complete standalone transcription of that audit. Do not interpret the missing standalone document as missing research or restart the Hero audit from zero. Continue from the recovered conversation findings and reconcile them with the current source.
- Historical patch-preparation baseline: `smali(20261117-201522).zip`, SHA-256 `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`. The latest 2026-11-19 upload is a newer source snapshot; the v2 patch has not been independently rebuilt or runtime-tested against it.
- At the historical patch-preparation baseline, Companion had bag↔bag and bag↔quickbar drag only. The latest 2026-11-19 archive now contains the equipment drag target codes and the `dragEquipFromBag`, `dragEquipFromQuickbar`, and `dragUnequipToBag` routes described by v2. Exact patch-ZIP payload equality was not checked in this pass.
- Corrected patch: `Grimoire_Companion_Equipment_Drag_patch_v2.zip`, SHA-256 `8f9e742a1c386b7d5f1c1399cd4979f83071e66f0554ac3ac50433af4945d540` (see [implementation update and build-fix notes](grimoire-unification/updates/2026-11-18_companion_equipment_drag_v1.md)). v1 failed Apktool M because one six-word invoke used the non-range form; v2 stages contiguous `v0..v5` and uses `invoke-direct/range`.
- Patch changes only `GrimoireCompanionGearV5.smali` and `GrimoireCompanionGearV5$BagDrag.smali`. It adds equipment drag sources/targets, bag→explicit equipment-slot drop, and equipment→chosen empty bag-cell drop via existing companion operations.
- Static checks passed: ZIP CRC, method balance, branch-label validation, in-archive method-reference validation, register-range scan, and scan for non-range invokes with more than five register words.
- Not independently assembled with Apktool and not runtime-tested against the latest uploaded archive. Equipment→occupied bag swaps and Hero-equivalent accepted-target highlighting remain pending.
- The earlier `Grimoire_Unified_Bag_Movement_patch_v1.zip` is superseded/abandoned; do not install or combine it.

## Patch/source history

- [ItemManager patch registry and Smali change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md) now records the 2026-11-19 source archive and exact post-restore patch match.
- The current source contains exact file payloads from the GainItem/Companion patch, equipment-only InstanceId eligibility patch, Cognac Ground Loot patch, and post-restore hooks as recorded in the ItemManager audit docs.
- The latest uploaded source independently confirms an exact `Helpers/Serializer.smali` match for `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip`; F-012/F-017 hooks are source-integrated. Runtime status remains tied to the exact APK tested.
- The F019 and combined lifecycle candidate ZIPs remain subject to the status recorded in the ItemManager change ledger; do not apply candidates blindly.

## Latest ItemManager audit and runtime result

- [Deepfrost Cognac Ground Loot audit — 2026-11-17](audits/ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md)
- Deepfrost Cognac (itemId 5037) previously produced an empty/unusable Ground Loot bag. The cause was conflating physical non-stackability with InstanceId eligibility.
- The patch separated physical merge rules from InstanceId eligibility using `ItemStatusManager.shouldSkipInstanceId(I)Z`.
- User runtime confirmation (Log 10) reported that Cognac appeared and tested operations worked.

## Latest runtime transfer confirmation — Logs 12/13 (2026-11-17)

- [Detailed journal](audits/ITEMMANAGER_LOG12_LOG13_GROUND_LOOT_ROUNDTRIP_2026-11-17.md).
- Runtime evidence confirms itemId 206 / InstanceId 22 moved from Hirge equipment → backpack → Ground Loot → save/load → Hero backpack → Hero equipment in the logged route.
- Exact APK/source identity for those logs is not independently established; do not treat this as current-source build verification.

## Audit status and boundaries

- Continue ItemManager audit independently from Grimoire interaction work.
- Keep Hybrid research separate from ItemManager and other subsystem documentation.
- Keep raw debug logs, APKs, proprietary assets and save files out of the repository.

## Mandatory workflow

- Inspect the latest user-provided Smali archive before every code change.
- Use Python for Smali analysis and patch preparation.
- Prefer helper classes and narrow hooks; verify exact signatures and register bounds.
- Patch ZIPs contain only changed/new files.
- Never claim build or runtime testing unless performed.


## Continuity correction — 2026-11-19

The detailed recovery state is maintained in [COLD_START.md](COLD_START.md). Key corrections:

- Latest source baseline remains the 2026-11-19 `smali.zip`, SHA-256 `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d` (5,629,305 bytes; 4,936 ZIP entries; 4,719 Smali files; ZIP CRC passed).
- The prior conversation “Аудит холодного старта” contains earlier Hero Grimoire interaction research. The statement in the Grimoire README that no complete prior Hero/Companion audit was found is incomplete and must not be used to restart that research from zero.
- User correction: Hero equipment → Quickbar works. It is confirmed working and is explicitly out of scope for fixes.
- Open Grimoire work is Companion equipment selection/double-tap and empty-slot behavior, plus runtime verification of the conditional Companion consumable Quickbar binding flow and its bag-mutation synchronization. Current source limits Companion Quickbar to eligible consumables (ItemType `j` + non-null `OnEquip`), so weapon/armor→Quickbar rejection is not a defect under the existing design. “Привязать” exists conditionally after selecting an eligible bag item and a Quickbar cell.
- Companion accessor crash fix was user-confirmed resolved; Log 16 showed unequip commits/InstanceId preservation; Log 19 showed slot/ItemManager record alignment. These logs do not prove the remaining UI interactions are fixed.
- `Grimoire_Companion_Equipment_Drag_patch_v2.zip` remains static-validated only, not independently built or runtime-tested against this baseline. `Grimoire_Unified_Bag_Movement_patch_v1.zip` remains abandoned.
- See [cold-start recovery protocol](COLD_START.md#recovery-protocol-after-a-lost-or-truncated-dialogue) for mandatory patch/test lineage and per-stage documentation updates.


## Continuity recovery checkpoint — 2026-11-19

- GitHub private-repository read/search/write access was rechecked. The canonical [COLD_START.md](COLD_START.md) was refreshed in commit `280e98ee7023499a5170324f34427eba2b54a60a`.
- For lost-dialogue recovery, use `COLD_START.md` as the primary handoff and the subsystem journals as evidence. Its newest addendum supersedes stale historical wording.
- Hybrid research has advanced through Volume 5. The Hybrid cold-start and Volume 5 contain Dungeon Trials mechanics, active data mapping, candidate hooks and unresolved runtime decisions. Research only; no implementation/build/runtime test.
- Hybrid potion behavior in `MobTactics` remains explicitly excluded: disable that Hybrid behavior and use the mod's own potion-use mechanics. Preserve active `AIWrapper`.
- Grimoire: Hero equipment → Quickbar is confirmed working and out of scope. Continue only the unresolved Companion Quickbar/selection/highlighting cases after checking the recovered audit and current Smali.


## Companion Grimoire source audit checkpoint — 2026-11-19

- Exact source-level findings and recovery state: [Companion selection and Quickbar source audit](grimoire-unification/updates/2026-11-19_companion_selection_quickbar_source_audit.md).
- Current Companion `showSlotTooltip(I)V` returns immediately for empty slots and unequips immediately on repeated same-slot selection, without the Hero 450 ms timing rule.
- A tap on a different occupied equipment slot should update selection in the source's normal branch. The user's Log 19 report says it did not; Scene2D listener registration/arbitration is the unresolved contradiction to inspect next.
- “Привязать” exists but is conditional on selecting an eligible consumable (ItemType `j` + non-null `OnEquip`) and first selecting a Quickbar cell. Companion Quickbar is not a weapon/armor quickbar.
- The historical DoubleTap patch remains static-only; installation/application is unconfirmed. Do not claim it was tested.
- Hero equipment → Quickbar remains confirmed working and out of scope.


## Companion Grimoire input arbitration — 2026-11-19

- Current source attaches both `SlotTap` and `BagDrag` to each equipment Table. Occupied equipment cells are therefore handled by overlapping tap/drag listeners; `BagDrag` starts after squared pointer movement exceeds 50.0. This is a plausible cause of tap inconsistency, not yet runtime-proven.
- Empty equipment cells have `SlotTap`, but `showSlotTooltip(I)V` exits immediately when the physical slot is empty.
- The historical DoubleTap patch SHA `9b7d018d7d39dfb79865a83330546ed752bbb48a8826872ca253726756545604` remains static-only and is not integrated in current source.
- Detailed evidence and next diagnostic step: [2026-11-19 Companion selection and Quickbar source audit](grimoire-unification/updates/2026-11-19_companion_selection_quickbar_source_audit.md). The cold-start was refreshed in commit `212c5a1131473ddd792adc0eead1af009e9fd6d3`.


## Companion Grimoire input arbitration — 2026-11-20

- New source baseline: user-uploaded `smali.zip`, SHA-256 `593a6bd44d472214b820ccfc2bcee827e85e19c2a46080824206ed0101d7543f`; ZIP CRC passed; 4,937 entries / 4,720 Smali files.
- Prepared `Companion_Equipment_DragTap_Order_patch_v1.zip`, SHA-256 `057f84f3d4c5a6da727d0bc37e6f30f3d7adae6797493301855cb71edf704b0a`; exactly three changed Smali files.
- Patch changes equipment listener order to BagDrag → SlotTap and makes drag suppression visible before SlotTap handles touchUp; it also clears stale suppression after normal gesture completion and at the next equipment touchDown.
- Static ZIP, labels, register bounds and inherited callback signatures checked. No assembler/Apktool build, APK install, launch or runtime test has been performed.
- DoubleTap remains unresolved (timestamp is still held in a listener destroyed by render); empty-slot selection remains separate; Log 19 occupied-slot switching symptom remains unexplained.
- Runtime matrix and exact implementation evidence: [2026-11-20 patch audit](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).


## Companion DragTap patch build correction — 2026-11-20

- Apktool M 2.4.0-261111 rejected patch v1 due to two six-register non-range `invoke-super` instructions in `GrimoireCompanionGearV5$SlotTap.smali`.
- Corrected replacement v1.1 uses `invoke-super/range {p0 .. p5}` for both inherited callbacks.
- v1.1 SHA-256: `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`; same three-file payload; ZIP CRC passed.
- Build/runtime status remains pending user's retry. See [patch journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).

## Companion Equipment DragTap Order v1.1 — runtime checkpoint (2026-11-20)

- v1.1 patch SHA-256: `b4f5757dcf45905064128aa40efaf3e45d59734c5f39badadbfec4418577279d`; three-file payload matches byte-for-byte in the user's latest `smali(20261120-042606).zip` archive (SHA-256 `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`).
- User reports test cases 1–6 passed.
- Case 7 (InstanceId preservation on companion unequip) is confirmed by Log 20: Adaon's `itemId=101`, `instanceId=85` moved from equipment slot 105 to backpack slot 5 with the same ID; slot 105 was cleared and the operation committed.
- This confirms only the tested unequip transaction, not every equipment category.
- **Scope correction:** v1.1 fixes Drag/Tap ordering only. It does not solve the main Companion Grimoire problems. DoubleTap persistence, empty equipment-slot selection/highlighting, and broader selection behavior remain separate open tasks. Do not mark Companion Grimoire as complete or claim Hero parity.
- Keep ItemManager transaction logic untouched while continuing the UI investigation. No new APK build claim.
- Detailed evidence: [2026-11-20 DragTap patch journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).

## Companion Grimoire follow-up source audit — 2026-11-20

Against `smali(20261120-042606).zip` (SHA-256 `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`; ZIP CRC passed):

- **DoubleTap root cause confirmed:** Companion already has a 450 ms timer, but stores `lastTapTime/hasLastTap` on each `SlotTap` listener. First-tap selection calls parent `render()`, which clears/rebuilds the equipment tables and constructs new listeners. The second tap therefore sees fresh state and is treated as a first tap. Hero stores equivalent tap state on the persistent `GrimoireGearV5` controller.
- **Empty-slot behavior mismatch confirmed:** Companion returns early from `showSlotTooltip()` when the physical slot is empty. Hero explicitly handles an empty-slot tap by equipping a compatible selected backpack item or otherwise clearing selection and showing localized empty-slot feedback.
- Companion already highlights compatible empty equipment targets when a backpack item is selected. Preserve the current class, item-slot, ring, and two-handed/offhand eligibility checks. Hero does not keep an empty slot selected/highlighted after an ordinary empty-slot tap; parity means matching its feedback/selection behavior, not lighting every empty slot.
- Occupied-slot switching is covered by the user's passed DragTap test matrix cases 1–6; treat that tested behavior as confirmed unless later runtime evidence contradicts it.

No code changed and no APK build was performed in this audit stage. Implementation direction: parent-owned stable DoubleTap state and Hero-equivalent empty-slot handling. Keep ItemManager/InstanceId transactions, Hero Grimoire and Quickbar unchanged. Detailed analysis appended to [the DragTap patch journal](grimoire-unification/updates/2026-11-20_companion_equipment_drag_tap_order_patch.md).



## Current source override — 2026-11-20 (register-crash investigation)

The following source baseline and active issue supersede older source dates and stale Grimoire status above.

### Current user-provided archive

- Archive: `smali.zip` (uploaded for the new dialogue on 2026-11-20).
- Size: 5,632,848 bytes; ZIP entries: 4,938; Smali files: 4,721.
- ZIP CRC: passed.
- SHA-256: `647aeaec9eef2320a6ab81f28b0a63a1de89131b090536177987dee2c515a86b`.
- Supersedes the previous `smali(20261120-042606).zip` baseline SHA `81da027dbd9d3383a02bae2f2d5af2590cb9bbfdb06f1459960f8342c1cce107`.

### Active Companion Grimoire crash

- User reports a crash when opening Companion Grimoire. The cause was already established in the preceding dialogue as a **Smali register problem**.
- Do not reopen logging, listener-order, DoubleTap, or empty-slot behavior as competing explanations for this crash. Those are separate UI concerns.
- Next action: recover the exact offending method/register from the prior build/crash evidence, inspect that method in this exact archive, and make a minimal register correction. This status note does not invent an offending method or register number.
- Keep DragTap v1.1's user-confirmed behavior unchanged. ItemManager, InstanceId, transfer transactions, Hero Grimoire and Quickbar remain out of scope.
- No source edit, APK build, install or runtime test has been performed against this new archive yet.

The cold-start handoff contains the full startup protocol and archive details.


## Companion Grimoire EquipmentLongPress recovery — 2026-11-20

- New authoritative user-uploaded source: `smali.zip`, 5,637,419 bytes, 4,940 ZIP entries, 4,723 Smali files, ZIP integrity passed, SHA-256 `ddc7e6a0e28ac76e0d50319cce9e8a3e20305bf8ae8c6a3f045fc787e30b8a9a`.
- User confirmed hotfix v6 was not applied.
- Current source already contains `GrimoireCompanionGearV5$EquipmentLongPress` with `longPress(Actor, FF)Z`, matching the parent ActorGestureListener signature. `BagDrag.startLongDrag()V` exists and the listener is registered on the equipment Table with the same BagDrag instance.
- Equipment Table listener order: BagDrag → EquipmentLongPress → SlotTap. Both long-press listeners have separate GestureDetectors; both callbacks return true. EquipmentLongPress starts the ghost; SlotTap sets its longPressed flag, clears the pending double-tap candidate, and invokes the slot tooltip/render path.
- Scene2D lifecycle inspection does not confirm that render cancels the drag: Group.clearChildren() detaches children without calling Stage.unfocus/cancelTouchFocus, and Stage retains registered touch-focus records.
- No source edit or patch was made. No Apktool build, install, launch or runtime test was performed. Next step is the focused in-game long-press/drag matrix in the linked audit.
- Full evidence: [EquipmentLongPress recovery audit](grimoire-unification/updates/2026-11-20_equipment_long_press_recovery.md).


## Companion Grimoire drag feedback — 2026-11-21

- Current work baseline: user-uploaded `smali.zip`, SHA-256 `ad57b3770d7b3c7839e0bfa9f47e1e4dc77fbae949832e5f2effed24c6426145` (5,637,752 bytes; 4,940 ZIP entries; 4,723 Smali files; ZIP CRC passed). Supersedes prior 2026-11-20 baseline for this workstream.
- Runtime report: equipment→backpack drag unequip works; no accepted-target highlighting and no Ghost icon.
- Source-confirmed Ghost defect: saved `InputEvent` is pooled/released by `Stage.touchDown()` before `startLongDrag()` uses it. Store Stage and scalar coordinates instead.
- Source-confirmed highlight gap: `makeSlot()` only uses normal selection state; drag state is private to `BagDrag` and never drives equipment slot backgrounds.
- Next implementation: visual-only drag state + target frame refresh + stable Ghost coordinates. Do not modify the confirmed movement or ItemManager transfer routes.
- Candidate patch prepared locally: `Companion_Grimoire_Drag_Feedback_patch_v1.zip`, SHA-256 `7cc0f2d78152ccd1a665a8f5568704bf16981133e1404e34f5208b358169d05a`; static checks passed, but no Apktool build or runtime validation. See [audit](grimoire-unification/updates/2026-11-21_companion_drag_feedback_audit.md) and [patch notes](../patches/Companion_Grimoire_Drag_Feedback_patch_v1.md).


## Companion Grimoire regression review — 2026-11-21

- User runtime feedback on drag feedback v1: Ghost, movement, cancellation and bag→equipment feedback work; equipment→backpack drop does not unequip; highlight is too faint; bag→bag movement by drag/tap fails.
- Current Smali baseline verified: `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`.
- Source diagnosis: release target hit-test currently occurs after `endDragFeedback()` rebuilds tables; tap-to-move is not implemented in `BagTap`; hero uses explicit `hover`/`accept` visuals absent from companion path.
- Next patch will address target hit-test ordering, tap-to-move parity, and highlight contrast while preserving transfer/InstanceId logic. No patch yet.
- Details: [regression review](grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md).


## Companion Grimoire drag/drop regression patch v2 — 2026-11-21

- Active source baseline: `smali(20261120-214248).zip`, SHA-256 `a44306846176ab7335a8b77600f63819f2ed28d27448aa602f86b664fb703133`. This corrects stale 2026-11-19 baseline references for this Grimoire task.
- `Companion_Grimoire_Drag_Feedback_patch_v1` is already integrated byte-for-byte in the active source. User runtime test confirmed Ghost/follow/cancel and bag→equipment feedback, but exposed equipment→bag release, bag→bag drag/tap, and weak highlight issues.
- Static candidate `Companion_Grimoire_DragTap_Regression_patch_v2.zip`, SHA-256 `593cf13d09344c381a82db03821c60a0959439178c3a3d1f6815ad85685da309`, contains only BagDrag and BagTap. It moves hit-test before render/rebuild and adds tap-to-move using existing moveBagSlot. Static checks passed; build/runtime pending.
- Hero-style halo rendering remains open and is explicitly not included in v2. No claim of full regression closure.
- See [v2 patch notes](../patches/Companion_Grimoire_DragTap_Regression_patch_v2.md) and [regression review](grimoire-unification/updates/2026-11-21_companion_drag_feedback_regression_review.md).


## Companion Grimoire v2 crash and v3 access fix — 2026-11-21

- Confirmed v2 runtime crash from `crash_1795253490762.txt`: `IllegalAccessError` in `BagTap.tap()` on private parent field `selectedFromSlot` (and the listener also directly accessed private `selectedItemId` / `selectedSlot`).
- v3 candidate `Companion_Grimoire_DragTap_AccessFix_patch_v3.zip`, SHA-256 `efd127d1806526e12ea1f6cbb9a66881903348d1710c774f64b722dbd01e8b7d`, moves selection inspection into owner method `handleBagTapTarget(I)V`. BagTap no longer reads private selection fields.
- Static ZIP/CRC and code-reference checks passed; build/runtime pending. v2 must not be installed as-is.
- Separate older NPE in `cancelEquipmentSlotTap()` has a null receiver from `SlotTap.tap()`; not included in v3 pending source/patch-stack verification.
- See [v3 notes](../patches/Companion_Grimoire_DragTap_AccessFix_patch_v3.md).


## Companion Grimoire occupied-slot tap correction — 2026-11-21

- Latest active source inspected: `smali(20261121-094209).zip`, SHA-256 `2cb1dd8857aa91bc80ba36c729aea4ec0e8c895f86e263617d7c9d94c0860a53`.
- Log 13 confirms unintended `moveBagSlot → Items.swapSlots` on taps to occupied destination slots; no fatal exception was present.
- Prepared `Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.zip` (SHA-256 `e427b3c2d0882b070b6ea7ed84d6c097c78670ca28b6822efec0aa324f3acd76`), one modified file. Occupied destination now changes selection; empty destination retains tap-to-move.
- Static validation only. Apktool build and runtime confirmation pending.
- [Patch notes](../patches/Companion_Grimoire_TapSelection_EmptySlotMove_patch_v1.md).


## Independent ItemManager restart validation — 2026-11-21

- Logs 16/17 cover a different character context (Amarisa), with a save, full game stop, fresh load, and further companion item operations.
- `LOAD_SUCCESS` and `SAVE_WRITTEN` are present in both logs; no fatal/error markers were found.
- Log 16 had two Companion stale-record mismatches in bag slots 1/2, cleared when those slots were mutated. Log 17 has no mismatch marker but still persists ItemRecords in physically empty companion bag slots 2, 4, 14, 16, 18 and 19. This is an open cleanup issue, not a persistence failure.
- [Detailed audit](audits/ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md).

## Companion Grimoire labels and halo candidate — 2026-11-21

- Current baseline: `smali.zip`, SHA-256 `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`.
- Candidate `Companion_Grimoire_Labels_Halo_patch_v1.zip`, SHA-256 `ab4dacfc76385b01e33e34bc00b7413e5126e639b6b1881082c561b54d380b39`, contains three files. It aligns the Companion slot names with Hero terminology and adds Hero-style pulsing accepted/hover halo rendering through a Drawable wrapper and live Stage hit-testing.
- Static validation only; no Apktool build or runtime test. [Patch notes](../patches/Companion_Grimoire_Labels_Halo_patch_v1.md).


## Companion Grimoire final runtime checkpoint — 2026-11-21

User confirmed: **“Супер. Все работает.”** after installing the final bag-label suppression patch.

Confirmed runtime behavior:
- Halo works for both Hero and Companion.
- Companion equipment-slot labels are visible and legible in white.
- Backpack cells no longer draw equipment-slot captions over item icons.
- Hero Quickbar occupied-cell selection followed by tapping another occupied cell swaps the two bindings rather than unbinding one.
- Companion Quickbar swap behavior also works.
- The final current source contains the exact one-file payload from `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip`.
- The three non-drawable files from `Companion_Hero_Quickbar_Swap_and_Slot_Labels_patch_v3.zip` also match the current archive byte-for-byte.

Current source file SHA-256:
- `GrimoireGearV5.smali`: `708312a85cd45441bd05f81bebafc5445a1ff6d7452132824d7814a1148c41c0`
- `GrimoireCompanionGearV5.smali`: `080322e280d99de8c2c44e03bbac61e1fc6c2f75ba3865073a35b07e4d250af6`
- `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`: `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b`
- `CompanionQuickbarHooks.smali`: `616c56a93ec59576823cb977c8a5871180260a035126080566eb921a498fcf00`

Patch lineage:
- `Companion_Hero_Quickbar_Swap_and_Slot_Labels_patch_v3.zip`: SHA-256 `1aaa751af35732cdd0019a377ef0f0346dd52964acef221067af040ba5413426`; its three unaffected payload files match current Smali. The drawable was subsequently revised by later label patches.
- `Companion_Grimoire_White_Slot_Labels_patch_v2.zip`: SHA-256 `ca57af381006ad359c5e0290959135af9216a373727a1027bd0802e2833d5273`; user reported no visible change. Treat as superseded, not as the final fix.
- `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip`: SHA-256 `cc7ced894dad3ee71c02eab8eea4485f9e34af2f145fdfeb38a9cc3d12ff9af0`; one-file payload exactly matches the current archive. User confirmed the result in game.

Validation boundary: archive CRC and exact patch-payload comparisons passed. User confirmed runtime behavior. No APK build is claimed by this checkpoint.

Detailed record: [Companion Grimoire runtime checkpoint](grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md).


## Consumable radial cooldown — user runtime-confirmed (2026-11-21)

- User reports: **“Все работает. Я доволен.”**
- Frozen source: `smali.zip`, 5,642,730 bytes, 4,943 ZIP entries, 4,726 Smali files, ZIP CRC passed, SHA-256 `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876`.
- Patch: `Consumable_Radial_Cooldown_patch_v1_1_register_fix.zip`, SHA-256 `d6234866dbef2c3cf7e5bddcd92e7acb9814ec7a90d6c0e2b84f25f39c242293`.
- Preparation base: `smali(20261121-132513).zip`, SHA-256 `2c987ccee0a5768fd604d28e33da7802f3ac0c40777305bd096f8850a0f6d3bf`.
- All four patch payload files are byte-for-byte identical to the corresponding files in the frozen source archive. The archive has one new Smali file relative to the prior Grimoire base.
- Confirmed behavior: independent Hero/Companion consumable cooldowns, four in-game seconds, radial icon reveal instead of numeric timers, display in Grimoire and Quickbar, progress based on game time, visual-only overlay.
- ZIP integrity passed. The v1.1 register fix was prepared after the v1 build error; user confirms the resulting feature works in game. No independent APK build is claimed.
- Detailed record: [patch notes](../patches/Consumable_Radial_Cooldown_patch_v1_1_register_fix.md).


## ItemManager physical consistency correction — 2026-11-21

- Patch: `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`, SHA-256 `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`; one-file payload `HeroEquipmentItemBridge.smali`.
- It corrects the `onEquip` verifier type conflict (register `v1`, offset `0x52`) and fixes the equipment identity transaction to use the actual target inventory and validated cross-owner swap/transfer operations.
- The user reports successful build/install and in-game testing. Log: [2026-11-21 physical consistency audit](audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md).
- The 20:35 archive contains the exact patched file payload; source integration is confirmed. No need to reapply the patch.
- Historical follow-up concerning inactive Grissenda/Amarisa ItemRecords: the project owner confirms that the related persistence changes and their effects were checked in the preceding project conversations. This is no longer a request to repeat the same test. Do not add blanket record cleanup; reopen only if a new data-loss symptom or contradictory log appears.


## ItemManager source delta review — 2026-11-21 20:35

The latest archive differs from the 15:58 archive in six paths: five modified classes (`HeroEquipmentItemBridge`, `ItemManagerPersistence`, `ItemManagerTraceDiagnostic`, `ItemOwnerRegistry`, `ItemStatusManager`) and one new helper (`ItemManagerPhysicalResolver`). Exact hashes and archive details are in [the source baseline matrix](SOURCE_BASELINE_MATRIX.md).

The persistence capture now resolves a stable OwnerToken to its bound physical object and filters records when the physical slot is empty or contains a different itemId. This is intended to prevent stale records from being serialized, but creates an unresolved inactive-companion risk: if a valid companion inventory is not bound while the companion is inactive, its records may be omitted from the save. The project owner subsequently confirmed that the patch behavior and its tests were covered in the preceding project conversations. This older proposed test is superseded as a pending action; do not repeat it without new regression evidence.


## Current accepted source baseline and cumulative patch status — 2026-11-21

- Current archive: `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`, 5,645,526 bytes, 4,943 ZIP entries, 4,726 Smali files; ZIP CRC passed.
- The ItemManager VerifyError patch payload is integrated byte-for-byte.
- The other ItemManager source changes in this archive and the added physical resolver are the cumulative results of patches discussed in this and preceding project conversations. The project owner confirms their changes and effects were already tested there.
- These changes are accepted current-source state. Do not request duplicate tests or reapply their patches unless a new regression appears.
- Historical notes that described these paths as awaiting separate review are superseded by this owner clarification.
- No independent maintainer APK build is claimed.

See [source baseline matrix](SOURCE_BASELINE_MATRIX.md), [ItemManager change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md), and [ItemManager status](ITEM_MANAGER.md).


## Companion Grimoire final accepted checkpoint — supersedes earlier pending notes (2026-11-21)

The final user-confirmed checkpoint supersedes earlier sections that described Companion selection, drag/tap, halo and labels as pending. Confirmed behavior: Hero and Companion halo work; Companion equipment labels are white and legible; backpack cells no longer show equipment captions over item icons; occupied-cell Quickbar tap-to-tap swaps work for Hero and Companion. The intermediate Drag Feedback, DragTap v2/v3, TapSelection and Labels/Halo candidate statuses must not be treated as current open tasks or independently reapplied. See [final runtime checkpoint](grimoire-unification/updates/2026-11-21_companion_grimoire_runtime_checkpoint.md) and the [patch index](../patches/README.md).

Current source hashes for the principal Companion files are recorded in the patch index. The current archive is later than the earlier Grimoire checkpoint; use the current file hashes rather than carrying forward old snapshot hashes.


## Next ItemManager task — F-005 RestoreNull cleanup candidate (2026-11-21)

The prior user multi-save test is recovered and documented. `item_manager_debug_1(5).txt` records six same-process legacy loads with `RESTORE_NULL`; Hero records for slot 103 / itemId 100 / ID 2 and slot 105 / itemId 101 / ID 3 persist across the loads. This confirms retention but does not prove different physical instances inherited those IDs. Do not repeat the old test.

A one-file candidate is prepared: `ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip`. It clears only `ItemStatusManager.owners` in null/unsupported-version branches, preserving canonical owner tokens, physical bindings and `nextInstanceId`. The already-integrated post-restore Hero sync and Ground Loot bind then rebuild records. Static checks passed; patch is not yet integrated, APK-built or runtime-tested. See [audit](audits/ITEMMANAGER_RESTORE_NULL_UNKNOWN_2026-11-21.md) and [patch notes](../patches/ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.md).


## F-016 read-only diagnostic checkpoint — 2026-11-21

- Current source remains `smali.zip`, SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
- Prepared [ItemManager F-016 diagnostics v1.1](../patches/ItemManager_F016_Consistency_Diagnostics_patch_v1_1.md), ZIP SHA-256 `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`, one replacement file `ItemManagerPhysicalAudit.smali`.
- The overlay enables existing read-only scans for 20 bag slots and 12 equipment slots and classifies record match, orphan empty slot, itemId mismatch, missing eligible record and invalid InstanceId. Existing Hero/Companion hooks are reused; no new hooks or mutation logic.
- Python static validation passed for current method/field references, callsites, method-scoped labels, register bounds, branch logic and ZIP CRC. No Apktool assembly or APK build was performed.
- The initial v1 archive is withdrawn due to inverted InstanceId branching. Install v1.1 only.
- Historical pre-Log-21 status: F-016 was OPEN while the user prepared runtime diagnostics. This was superseded by the Log 21 all-owner reconciliation; F-016 is now CLOSED for the accepted state.
- [Detailed F-016 audit](audits/ITEMMANAGER_F016_DIAGNOSTICS_PATCH_V1_1_2026-11-21.md) · [Finding crosswalk](itemmanager-audit/FINDING_STATUS_CROSSWALK.md) · [Patch ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md).


## ItemManager final physical consistency checkpoint — Log 21 (2026-11-22)

- Log 21 follows the Log 20 save/load sequence and checks the Hero plus all four companions.
- `LOAD_SUCCESS` restored 60 records across PLAYER, Amarisa, Grissenda, Adaon and Hirge. All restored InstanceIds were positive and unique.
- Physical bag/equipment scans reconciled with the corresponding ItemRecords; no invalid IDs, empty-slot orphan records, itemId mismatches or missing eligible records were reported.
- Logs 19/20 already established exact equality between the 60-record save capture and restore snapshot. Log 21 completes the physical post-load check.
- **F-016 CLOSED** for the accepted state. Do not add more ItemManager patches or repeat broad scans unless a new reproducible defect appears.
- Compact acceptance record: [Log 21 final physical consistency](audits/ITEMMANAGER_LOG21_FINAL_PHYSICAL_CONSISTENCY_2026-11-22.md).

### Diagnostic output policy

Normal logs should contain lifecycle success/failure, meaningful item operations and actionable errors. Per-slot scans, repeated record-match traces and full snapshots are temporary opt-in diagnostics only. Do not remove safeguards or transaction checks to reduce log volume. Any Smali logging change must be based on the latest supplied archive and retain a targeted diagnostic path.

### Superseded historical next-step note

The three-step plan above is historical and no longer active. F-016 is closed by Log 21, and the logging reduction is prepared as patch v1. The next feature workstream is the Equipment Upgrade Module. Hybrid research is deferred by explicit user decision.


## Project direction and ItemManager logging reduction — 2026-11-22

The next development workstream is the **Equipment Upgrade Module**, the feature for which ItemManager was originally planned. Hybrid research is explicitly deferred and is not the next task.

The uploaded source baseline is `smali.zip`, SHA-256 `d36ea6a35033669396bff99f53dec82f48ff2c3edb93b916d34b6601c145abf9` (4,946 ZIP entries; 4,729 Smali files; ZIP CRC passed).

Prepared [ItemManager lightweight logging patch v1](../patches/ItemManager_Logging_Lightweight_patch_v1.md), ZIP SHA-256 `28170d2f033d45bddedbe27a28abab047219b6a4c03e9076597e3afb926cf78e`. It changes only `ItemStatusDebugLog.smali` and `ItemManagerTraceDiagnostic.smali`: verbose file logging is off by default, expensive diagnostic string construction is skipped, and operation nesting bookkeeping remains intact. The physical audit was already disabled and is unchanged. The patch is documented and stored in `patches/`; it has not yet been integrated into the user's working source, Apktool-built or runtime-tested.

**Next sequence:** install/build and smoke-test the logging reduction; then open a new design/audit dialogue for the Equipment Upgrade Module. Keep ItemManager stable as its identity/ownership foundation. Do not start Hybrid work unless the user explicitly reopens it.


### Historical-plan supersession

Any older PROJECT_STATUS entry that lists Hybrid as the next workstream or F-016 as awaiting a full physical scan is superseded by the 2026-11-22 decisions: Log 21 closed F-016; lightweight logging patch v1 is prepared; the next feature is the Equipment Upgrade Module. Hybrid remains deferred.

## Equipment Upgrade Module — selection workflow update (2026-11-22)

The user tested the first Forge Grimoire-selection prototype. Confirmed behavior is limited to opening Hero Grimoire from the Forge button; selecting an item from its tooltip and returning it to the Forge panel are not yet working/confirmed.

The user-defined target flow is documented in [Forge Upgrade design](../Кузница/UPGRADE_ITEMMANAGER_DESIGN.md): replace the item's normal “Equip” action with “Select” only while Forge selection mode is active; close Grimoire and show the selected physical item in the existing upper-left reputation panel; show upgrade stat deltas and test costs (zero for now); Cancel returns the item to Hero backpack; Upgrade applies +1, charges costs, and draws a yellow +1 badge; Finish returns the upgraded item to backpack.

Use the latest user-supplied `smali.zip` for all implementation work. Preserve ItemManager identity: owner + slot + itemId + InstanceId. Do not use the historical `item_upg_<itemId>` storage because it merges identical item instances. The old EkFeat/EkUpgradeButton source is a historical reference from a different archive; verify all callsites and signatures against the current Smali before porting.

The Forge window's existing layout remains unchanged by explicit user instruction. Next implementation task: hook the Hero Grimoire item-card action in selection mode and complete the selection → Forge panel handoff. No new patch/build/runtime success is claimed for this next stage.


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


## ItemManager transaction audit / Java migration preparation — 2026-11-27

Static research checkpoint added: [ItemManager transaction audit](audits/ITEMMANAGER_TRANSACTION_AUDIT_JAVA_MIGRATION_2026-11-27.md). TAKE ALL and Container transaction lifecycle look structurally sound in inspected paths; destination exact-slot capture and Drop diagnostic stale-active branches remain unverified risks. Java prototypes are not a completed Java-to-DEX migration. No source patch/build/runtime test was performed in this pass. Continue bridge mutation-order audit and finalize Transaction Contract before Java Transfer/Core implementation.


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


## IMJ7 — latest Java prototype checkpoint (2026-11-27)
- IMJ7 archive SHA-256: `4ac126c02458309a0525bacc973a47122b5c248b8973220d4624e7a32c2f66f9`.
- Added 50 concurrency race regressions for one source identity/two destination Owners; exactly one commit each race. No-match Swap absent-owner and InstanceId-counter check.
- TransferCore 102 PASS, StateCore 51 PASS, total 153; javac JDK21 lint PASS; ZIP integrity PASS.
- Prototype only; not DEX/Smali integrated and not APK/runtime tested.
- Next: determine supported Android Java/API/DEX toolchain from actual game/build workflow and validate conversion before integration.


## IMJ8 architecture checkpoint
- IMJ8 stateless helper archive SHA-256: `858370c9d8cce649ea2921da437e10d121ee867f6f32edce262441a1474abdb4`.
- Corrected integration architecture: preserve production ItemStatusManager.owners, ItemRecord descriptor, ItemOwnerRegistry and InstanceId counter. Java helper operates directly on canonical maps/record references and synchronizes on ItemStatusManager.class.
- 55 PASS (25 functional + 30 concurrency); JDK21 lint and ZIP PASS.
- No DEX, Smali, APK or runtime integration.


## Java-to-DEX / migration scope
- JDK21 local compile is available; D8, dx, Apktool, smali, baksmali are not installed in this environment. DEX conversion is not yet validated.
- Official D8 standalone conversion route documented: Android SDK Build Tools 28.0.1+ (https://developer.android.com/tools/d8). Java2Dex is a possible on-device candidate but untested (https://github.com/ModderTools/Java2Dex).
- Latest Smali scan: 11 `transferSlotIfMatches` invocation sites across 9 files; central facade is the narrow migration target. Must preserve trace/debug diagnostics and add exact physical destination proof.


## ItemManager IMJ8 exact API follow-up (2026-11-27)
- Control archive confirmed via exact hash; use `EK ENB 3.0_src(5).zip` (or byte-identical (4)); un-suffixed archive is a different 5,000-entry source and is excluded.
- Exact fields/descriptors and canonical OwnerToken behavior verified from Smali. Existing transfer descriptor remains `(Ljava/lang/Object;IILjava/lang/Object;I)Z`.
- Current production transfer allocates absent destination owner map before final commit; IMJ8 design should not allocate maps on failed transaction.
- Potential real lock-order inversion confirmed statically: ItemStatusManager → ItemOwnerRegistry during transfer vs ItemOwnerRegistry → ItemStatusManager during owner clear/unbind. Runtime reproduction pending; do not assume Java model concurrency tests cover it.
- IMJ8 prototype source could not be materialized from Library in this session; exact Java API review is still pending. No DEX, integration patch, APK or runtime test.


## Additional physical evidence and lock findings (2026-11-27)
- OwnerToken-based PhysicalResolver generic fallback scans itemsOwners and chooses first matching bound object; multiple live bindings could make physical evidence stale/nondeterministic. Conditional static risk only.
- Transfer callers already pass exact physical destination object/slot. Central facade should use direct destination evidence adapter rather than resolving an object back from OwnerToken.
- Lock inversion requires broader normalization; candidate is one shared ItemStatusManager.class monitor for Manager and Registry state, not a facade-only synchronization change. Full callgraph review required.
- IMJ8 exact source/API, DEX conversion, integration, APK and runtime remain pending.


## ItemManager Java migration continuation — 2026-11-27

- Exact source upload `EK ENB 3.0_src(5).zip`: SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`; ZIP CRC passed; 5,004 entries; 4,781 Smali files.
- Exact ItemStatusManager/ItemOwnerRegistry API and existing classes2 adapters audited.
- Confirmed structural lock inversion: synchronized ItemStatusManager paths resolve Owner through synchronized Registry (M→R), while Registry cleanup paths call synchronized ItemStatusManager.clearOwner (R→M). Runtime deadlock not reproduced; threading context/exposure remains unknown.
- Existing Move/Clear/Swap adapters rely on ItemStatusManager callers holding the class monitor; they are not standalone lock boundaries.
- IMJ8 v2 independently compiled and ran **307 checks PASS** when supplied the baseline compile-only ItemStatusManager stub. The original v2 ZIP omitted that stub; corrected verified ZIP now includes it test-only. Do not package stub into DEX/APK.
- New detailed audit: [ItemManager exact API/lock audit](audits/ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md).
- No production Smali edits, DEX conversion, APK build, install or runtime testing performed in this checkpoint.
- Next: inspect threading/call context for GroundLoot and LostInventory cleanup; prototype two-phase Registry cleanup and deterministic concurrency tests before considering a patch.


## ItemManager Registry cleanup model checkpoint — 2026-11-27

- Two-phase cleanup research model created; compilation PASS; **16 checks PASS**.
- Main semantic safety test: detached old OwnerToken cleanup after same-key rebind cannot clear the fresh token's status records.
- Shared Owner binding, last-unbind, stale unbind after rebind, simultaneous last-unbind race, clearOwnerType, and concurrency stress passed in the model.
- Detailed audit: [two-phase cleanup model](audits/ITEMMANAGER_TWO_PHASE_CLEANUP_MODEL_2026-11-27.md). ZIP: `ItemOwnerRegistry_TwoPhaseCleanup_Model_2026-11-27.zip`, SHA-256 `46d3e01f235ee3e3d1a1329f21724e06ac188d16e8b96359dafe063dd2467547`.
- Model-only validation; no production Smali changes, DEX conversion, APK build/install/runtime test.


## ItemManager synchronization contract research — 2026-11-27

New exact-source finding: shared `ItemStatusManager.owners` is also accessed directly by `ItemOwnerMigration` (its own class monitor), `ItemManagerPersistence` (Persistence class monitor), and diagnostic readers (unsynchronized). The transaction adapters remain safe only through their current synchronized callers. Candidate global lock contract is M→R with cleanup's Registry detach phase separated from Manager cleanup. No production change yet. Model ZIP updated to M→R bind and R-detach→M-clear cleanup: 22 checks PASS, SHA `d5d857e5b78f7011c196b787da0b6d02175a9ba212e011c2aca4f9c8f74d840d`.


## ItemManager expanded lock graph — 2026-11-27

New confirmed monitor edges: M→T (synchronized transaction logging), T→R (Trace logSlot resolves Owner), R→M (Registry cleanup). This forms M→T→R→M in addition to direct M↔R. Runtime deadlock not reproduced. Trace logSlot also reads shared owners under T instead of M. Persistence P and migration's own monitor are additional incorrect lock domains for canonical state. Detailed audit: `ITEMMANAGER_EXPANDED_LOCK_GRAPH_2026-11-27.md`. No production edits.


## ItemManager broader monitor scan — 2026-11-27

- Synchronized class scan completed for the mod package. Current ItemManager lock cycle remains M↔R and M→T→R→M.
- No additional cycle involving ContainerIdentitySeed or ItemManagerVerifyDiagnostic was identified in this pass.
- Candidate Trace split documented: canonical snapshot under M→R, physical data outside locks, short synchronized append helper with no Owner resolution/map reads. No production patch.
- Detailed audit: `ITEMMANAGER_EXPANDED_LOCK_GRAPH_2026-11-27.md`.


## ItemManager lock graph model — 2026-11-27

Python static graph test: **12 checks PASS**. Current source graph cyclic; candidate M-first/no R→M/no T→R graph acyclic. ZIP `ItemManager_LockGraph_Model_2026-11-27.zip`, SHA `a236c5be9c5af12a47bd25e22a7e84ae6d4acfe2fbfd9d898448e8d7dc361dbb`. Static graph only; no runtime deadlock test.


## Trace lock correction

A non-synchronized Trace wrapper does not itself release M when invoked from current synchronized ItemStatusManager callers. Narrow deadlock fix: canonical snapshot under M→R, then no T→R or live-map reads; logging/file I/O may still occur while caller M is held. Moving I/O outside M requires splitting transaction mutation and post-lock diagnostics, a broader change. Do not conflate cycle removal with lock-duration/performance improvement.


## Lifecycle reset and container seeding review

- New Game sequence is currently M reset → separate R reset → S seed-registry clear; caller is not synchronized, so the sequence is not atomic across the monitor domains. A concurrent bind/transaction interleaving is a potential race (not reproduced).
- Candidate: one reset helper acquires M→R and clears canonical ItemManager + Registry state atomically, then handles ContainerSeedRegistry under a documented order. Do not merely add M acquisition to the existing R reset without addressing the gap/repeated reset semantics.
- `ContainerIdentitySeed.seed` currently holds S and calls R resolution then M instance-ID operations sequentially; it does not nest R→M, but under a standardized M→R policy should validate/seeding atomically or define stale-owner race handling.
- Detailed findings in expanded lock graph audit. No production change.


## Migration/Persistence interleaving checkpoint — 2026-11-27

- Migration conflict behavior confirmed: canonical wins by slot key alone; legacy conflicting record discarded; nonconflicting original references move. Risk needs physical/lifecycle review.
- Persistence restore uses P rather than M and performs clear/rebuild/counter update without atomicity relative to Manager transactions. Deterministic model reproduces lost-write interleaving; 24 tests PASS.
- Capture stores statuses HashMap by reference; serializer timing impact not established.
- Model ZIP `ItemManager_Migration_Persistence_Interleaving_Model_2026-11-27.zip`, SHA `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`.
- Detailed audit: `ITEMMANAGER_MIGRATION_PERSISTENCE_INTERLEAVINGS_2026-11-27.md`. No production edits, DEX/APK/runtime testing.


## Save timing / bind caller provenance

- `beforeSave` immediately precedes Json.prettyPrint and file write in Serializer; capture not queued.
- Capture aliases status HashMap; concurrent mutation before/during prettyPrint is a potential consistency race, not observed.
- Load calls afterLoad after deserialization/level setup in inspected method; thread context unknown.
- Bind caller audit partial: Hero backpack/equipment Inventory→HERO:PLAYER; companion equipment/bag→COMPANION:spawn_id; NPCBagLootable, Items.ekPurge, companion gear UI, reward and identity-transfer bridges. Legacy migration takes physical legacy object + canonical token. Caller lifecycle/physical evidence audit still open.
- Details in migration/persistence audit.


## Direct bind rebind review

A bound physical object rebound to a different owner key is not migrated from its previous OwnerToken by current bindItems; migration only probes the physical object as legacy key. Potential orphan old-token state, not observed in current callers. Model now 24 tests PASS, SHA `c9c51416f3e112e448aa481f4b8fa1e614feb43b840b4efcac7ec0b067b1aea5`.


## Physical reconciliation audit checkpoint — 2026-11-27

- Capture filter and seed mismatch semantics source-audited; seed replaces itemId-mismatched records without merging statuses; matching Record references preserved.
- Physical audit statuses enumerated; diagnostic is read-only.
- Caller lifecycle partially reviewed: hero reset path, companion bag/equipment, ground loot, map/world containers, operation-specific hero transfers.
- Python model: 29 tests PASS, ZIP SHA 14b4deba2d1d409f2d6153b08680cd596f1b65da041578bee9948e484d8b2361.
- Detailed audit ITEMMANAGER_PHYSICAL_RECONCILIATION_2026-11-27.md. No production edits or runtime test.


## GroundLoot lifecycle checkpoint

- Owner key source-derived: CurrentLevel + Loot.uniqueID; uniqueID generated through GameLevel.d() / GameLevelData.lastID.
- Bind creation/load; fallback seed after level bind; destruction cleanup unbind; level reset clears GROUND_LOOT owner type.
- Merge binds both source/destination, identity transfer and source destruction; cleanup later unbinds.
- Model 13 tests PASS; ZIP SHA `2f9b756159efd6d50fca190068243348e9459f033c2974428542033c15a63adc`.
- Unresolved: serializer behavior and reconstruction order for uniqueID/lastID across save/load; lifecycle model does not cover this.


GroundLoot serializer stability question narrowed: custom Json includes inherited non-transient/non-static/non-synthetic fields; uniqueID is eligible, lastID eligible. Actual JSON/default-prototype omission and load reconstruction remain unverified. No runtime save file checked.


## ItemManager transfer primitive/caller audit — 2026-11-27

- Exact API policies and caller contracts mapped against `EK ENB 3.0_src(5).zip` SHA `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.
- `transferSlotIfMatches` is strict and preserves source on failure. Legacy `transferSlot` is source-itemId-unvalidated and overwrites destination records; callers must establish destination empty. Two inspected production callers (Hero Unequip and GrimoireExchangeV5) use physically first-free destinations, but stale destination ItemRecords may be overwritten.
- Hero Grimoire move/swap and Companion bag swap caller-side physical contracts statically checked. Companion occupied equipment/quickbar record swaps remain unvalidated against expected itemIds, so stale record mismatch is a potential reconciliation risk.
- Transfer policy model: 15 tests PASS; ZIP SHA `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`. Detailed audit: [Transfer Primitive and Caller Contract](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md).
- No production edits, DEX conversion, APK build/install or runtime tests. Next: route-by-route matrix of strict bridge transfer callsites and failure cleanup semantics.


## ItemManager strict bridge failure-path matrix — 2026-11-27

- Source-order review of eight transfer bridge families completed. Strong local rollback/source gating in GroundLoot merge, Hero→container, container→Hero TAKE, TAKE ALL and Lost Inventory recovery.
- Three weaker post-removal failure routes identified statically: Ground Loot pickup and Hero→Companion preserve source identity record without destination rollback; Companion→Hero clears source record without destination rollback. Destination physical item can remain without transferred identity if strict transfer fails. No failure reproduced in runtime.
- Route-specific failure actions should be represented in Java adapter results; do not assume one universal rollback policy.
- Details in [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes or APK/runtime tests.


## ItemManager Companion direct swap audit — 2026-11-27

- Companion bag/equipment/quickbar caller paths statically reviewed. Physical selected-item and destination checks exist, and empty destinations clear orphan records. Occupied swaps still exchange Record references without itemId validation.
- This is a potential stale-record misbinding/reconciliation gap, not a reproduced runtime defect. Candidate Java Core API should use expected physical itemIds and route-specific mismatch policy.
- Detailed audit: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes or runtime tests.


## ItemManager clear/removal caller audit — 2026-11-27

- Direct clearSlot callers classified. Exact-slot post-removal cleanup, rollback cleanup and discarded old-owner lifecycle cleanup are physically or lifecycle-supported.
- Hero backpack/equipment hooks clear before vanilla removal, but mirror the source search order statically. Exception/failure rollback is not implemented; no failure observed.
- Detailed findings in [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes/runtime tests.


## ItemManager Ground Drop transfer failure path — 2026-11-27

- Ground Drop route statically traced: transfer into newly created Loot occurs before original source physical removal. Failed strict transfer does not rollback the new Loot item; source removal still follows. Fallback seed runs after transfer hook; resulting identity behavior on failure is not runtime-confirmed.
- This is a weaker failure path and should receive explicit route policy in Java migration.
- Details in [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes/runtime tests.


## ItemManager Java Core structured-result mapping — 2026-11-27

- IMJ8 v2 verified prototype rerun: **307 checks PASS**, JDK21 lint compile PASS, ZIP integrity PASS.
- Structured Move/Swap result types reviewed against source caller matrix. Core result should not dictate physical rollback; route-specific bridge policy remains separate. IMJ8 strict partial Swap behavior differs from production validated swap mismatch-clearing semantics; decide explicitly before integration.
- Details in [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No DEX, Smali, APK or runtime integration.


## Lost Inventory copy failure-path risk — 2026-11-27

- Player.F0() ignores LostInventoryIdentityBridge copy return values, then replaces Hero backpack/CharacterInventory and clears old source records.
- If strict identity transfer fails after the tracked non-stackable destination add, copy helper rolls back destination physical item and returns false. Caller does not retry untracked copy, so physical item may be lost from Lost Inventory. Static risk only; not reproduced.
- Candidate: ensure destination physical copy is retained/retried independently from identity transfer, and clear old source only after destination presence is confirmed.
- Details: [Transfer Primitive and Caller Contract Audit](audits/ITEMMANAGER_TRANSFER_PRIMITIVE_CALLER_AUDIT_2026-11-27.md). No production changes/runtime tests.


## ItemManager transfer policy model update — Lost Inventory failure — 2026-11-27

- Transfer policy model expanded: **15 tests PASS**. Includes modeled current Lost Inventory copy identity-failure branch and candidate retain-untracked fallback.
- ZIP SHA `90ada0f6c822c9c6a38bf015906659e46e7258378703ff0314b314e07c4166eb`, integrity PASS. Model only; no runtime reproduction or production changes.


## ItemManager Owner Binding/rebind audit — 2026-11-27

- Registry `bindItems` is unconditional after RAW migration. If an object already has canonical token A and is rebound to B, existing records remain under A and object resolves to B. Source semantics/model confirm hazard; no inspected production caller demonstrably changes a live object owner identity.
- Map/world container binding uses mismatch guard. Hero, Companion, Ground Loot, Lost Inventory and purge binding caller families reviewed. Identity schemes are stable in inspected paths; Ground Loot lifecycle unbinds, Lost Inventory avoids canonical rebind.
- Python model: **12 PASS**, ZIP SHA `ec9103df5bf0d2dfb661de7a945f6b95274d5c8c21e80392d341f5e0e0ee6c8a`. Static semantics only.
- Detailed audit: [Owner Binding and Rebind Audit](audits/ITEMMANAGER_OWNER_BINDING_REBIND_2026-11-27.md). No production edits/DEX/APK/runtime testing.


## ItemManager legacy-load stale static state — 2026-11-27

- Exact Serializer/SaveBridge order confirms post-load restore then bind/sync. `restore(null)` and unknown version exit before clearing canonical ItemStatusManager owners or resetting counter; valid v1 clears/reconstructs.
- Potential cross-save contamination if a legacy save loads in the same process after ItemManager state was populated: matching owner/slot/itemId can reuse prior InstanceId/status; previous owner records can survive. Static source-supported, runtime not reproduced.
- Model: **10 PASS**, ZIP SHA `2a6e6a8cb6cae5025bb46ec9bf2ea5f9f661894c539bb857fd6af4c8560ae8f3`, integrity PASS.
- Details: [Legacy Load Stale State Audit](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md). No production changes/DEX/APK/runtime testing.


## ItemManager Save Snapshot Lifecycle — 2026-11-27

- Save bridge captures Hero/Party canonical owners and assigns Data to public SaveGameData.itemManagerData before synchronous Json.prettyPrint. Load bridge restores data before Party/Hero/Ground Loot rebinding.
- RecordData.statuses is a live HashMap reference at capture, but Serializer prettyPrint immediately follows in inspected path; no intervening ItemManager mutation found. Concurrent mutation remains unverified.
- Detailed sequencing added to [Legacy Load Stale State Audit](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27.md). No production changes.


## ItemManager Lifecycle State Matrix — 2026-11-27

- Save/Load/New Game sequence statically reviewed. Valid restore resets canonical owners but leaves Registry token/object-binding caches; null/unknown restore retains canonical owner map/counter. Old object weak bindings can resolve restored canonical owner records if old objects remain live.
- New Game reset calls M→R→S separately; deterministic interleaving model shows a record can be created between M and R reset and survive after Registry binding clear. Source-supported potential race; runtime exposure unverified.
- Python lifecycle model: **12 PASS**, ZIP SHA `8cd83b5af32aafdd373923e2bf182634e1e95f1141cc1d1c244e386682cefad`, integrity PASS.
- Details: [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production edits/DEX/APK/runtime tests.


## ItemManager same-process load caller confirmation — 2026-11-27

- Multiple in-game Load UI caller branches invoke Serializer load without a preceding ItemManager reset. Same-process legacy-save-after-modded-save scenario is source-supported/reachable through UI. Stale record reuse remains conditional and not runtime-reproduced.
- Details in [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/runtime tests.


## ItemManager Ground Loot/location reset follow-up — 2026-11-27

- `GroundLootBridge.resetAll()` calls `clearOwnerType("GROUND_LOOT")`, which clears canonical records/token entries and all weak bindings for that owner type. Other owner types remain.
- `GameLevelData.C()` clears Ground Loot identity and resets location `lastID=1`; called from level initialization and map respawn. `GameLevelData.k()` clears Ground Loot before entity lists and is used by New Game and cleanup/reset paths. `k()` does not reset level ID or global InstanceId counter.
- Reused Ground Loot owner keys after cleanup create a fresh token/empty record set. The lifecycle cleanup is source-consistent; no production defect identified here.
- New Game M/R/S resets remain separate and non-atomic. Do not add combined reset under a naive lock while R→M inversion remains.
- Source-derived model: **13 PASS**, ZIP SHA `108a087e53a6f671d65cecc9a3eaa8025bc949958403aaa578212d58713717cc`, integrity PASS. No production changes, DEX/APK build or runtime tests.
- Detailed audit: [ItemManager Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md).


## ItemManager Companion owner lifecycle review — 2026-11-27

- Companion canonical owner key is stable `spawn_id`. Party adds only new IDs and binds the appended NPC; save/load `bindParty` binds existing roster objects. No direct Party companion removal operation found in inspected source.
- Bag is lazy-created by `NPC.bag()`. NPCBagLootable constructor binds+seeds the real bag; Companion Grimoire buildBag binds before physical audit/traversal; Quickbar use binds the live companion before using bag/equipment. UI slot assignment relies on its Grimoire path having bound the bag.
- Old live objects may remain weak-bound to the same owner token when a replacement NPC shares spawn_id; physical companion resolver searches the live Party roster. No actual rebind/replacement scenario reproduced.
- Details: [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). Static review only; no production changes/build/runtime tests.


## ItemManager lifecycle lock contract refinement — 2026-11-27

- `ContainerIdentitySeed.seed` currently holds S while calling Registry (R) then Manager (M). This is sequential R/M access but S remains held. A combined M→R→S reset would introduce S→M inversion unless seed is redesigned.
- Refined candidate contract: M canonical first; Registry operations M→R; seed M-first and S only for short cache bookkeeping; no S→M/R; Trace/Persistence/Migration do not retain separate monitors around canonical-state access.
- Graph model **12 PASS**, ZIP SHA `82e758692d0f205d45f7ddf428d911746851ff7c9d4a35c3d31346bfc5732d46`, integrity PASS. Graph-only, no runtime proof or production edits.
- Details in [lock/API audit](audits/ITEMMANAGER_LOCK_API_AUDIT_2026-11-27.md) and [lifecycle matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md).


## ItemManager Main Menu transition reset gap — 2026-11-27

- MainMenuScreen show calls GameLevelData.E() and GameData.N() to clear static game/level references; neither resets ItemManager, Registry, Ground Loot owner type or seed cache. MainMenuScreen contains no direct ItemManager reset calls.
- Canonical OwnerToken/ItemRecord state survives the menu transition until valid restore or New Game. Weak physical bindings may GC but canonical records remain. Loading legacy/null/unknown ItemManagerData from the same-process menu can therefore preserve prior records/counter, reinforcing the conditional stale-load finding.
- Source-supported static path only; no runtime stale record reuse reproduced. Details in [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes.


## ItemManager candidate clean-load reset policy — 2026-11-27

- Candidate: establish a clean ItemManager lifecycle state before every restore branch. Clear canonical owners/counter, Registry tokens/weak bindings and seed cache; valid snapshot rebuilds saved records/counter, null/legacy/unknown leaves baseline.
- Main Menu clears GameData/level references but not ItemManager. Load UI is same-process, so stale legacy state is source-supported reachable.
- Candidate model **17 PASS**, ZIP SHA `22a902d723284c83da94f9df566091857cf7d75bae880713b01c08e16681846d`, integrity PASS. Model only.
- Residual: a retained old physical object can be rebound after reset to the same stable owner key and newly restored token; current API lacks generation guard. No runtime reproduction. No production changes/build/tests.
- Details: [Legacy Load audit](audits/ITEMMANAGER_LEGACY_LOAD_STALE_STATE_2026-11-27) and [Lifecycle Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27).


## ItemManager stale physical-object binding guard audit — 2026-11-27

- Reviewed current membership validation by owner type. Hero sync accepts supplied GameData without explicit global-current check; Companion bindNpc lacks roster membership check; map/world container bridge has stable-key mismatch guard but no explicit current-list check; GroundLoot bindLoot/ownerId has no current-list membership check; Lost Inventory normal paths use current GameData/captured objects.
- GroundLoot key uses current level + serialized uniqueID. Level C() clears GroundLoot owners and resets ID counter; stale old Loot rebinding after ID reuse could collide with new physical Loot and generic bound-object physical resolution. Static conditional risk only, not reproduced.
- Candidate: owner-specific live membership validation at bridge boundaries, caller contracts reviewed before implementation. Details in [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes/build/runtime tests.


## ItemManager Ground Loot stale-binding collision model — 2026-11-27

- Model: **8 PASS**, ZIP SHA `01962de980725f94058926d71ec40627cc20a8cfdad48d0d8e6d8667d54bf2ac`, integrity PASS.
- If retained old Loot is passed to bind after level reset/ID reuse, it can share `CurrentLevel:uniqueID` token with new physical Loot; generic Registry lookup may resolve either. Current-list membership guard prevents the modeled collision.
- No stale post-reset caller or runtime reproduction. Details in [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). No production changes.


## ItemManager live-membership validator API review — 2026-11-27

- Existing read-only validators are available: GameData.O() current object; Party.b(String) companion lookup; GameLevelData.r() map-container list; GameLevelData.t() GroundLoot list. Use object identity.
- WorldContainer GameData.d(String) lookup-or-create is unsuitable for validation because it creates/inserts on missing ID; a read-only helper is needed. Lost Inventory validation must allow captured recovery objects as well as current fields.
- Details: [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md). Static-only, no production changes/tests.


## ItemManager integrated lifecycle coordinator model — 2026-11-27

- Candidate model **24 PASS**, ZIP SHA `cb49dfddc7ee6bb27a1b3410149e67ce135e89ef417b3b9d92ad60513ab439b0`, integrity PASS.
- Combines clean reset, owner generation/token freshness, live membership binding contract, seeding, Ground Loot reset/ID reuse and shared-owner cleanup. Requires bridge membership evidence; WorldContainer read-only helper remains needed.
- Model only; no production changes, DEX/APK build or runtime tests. See [Lifecycle State Matrix](audits/ITEMMANAGER_LIFECYCLE_STATE_MATRIX_2026-11-27.md).


## ItemManager Java-to-DEX readiness — 2026-11-27

- Existing classes2 precedent confirmed: Java-backed Forge state/adapters and ItemManager Move/Clear/Swap adapters are called from root Smali. Cross-dex helper integration exists in source.
- Verified IMJ8 v2 prototype SHA `b9088ba31dec1b8bbffc1706ac96e48d174177ad35c469a054748ff5655079fa`; compile/lint PASS with compile-only stub; **307 checks PASS** (250 randomized swaps included). Stub is test-only.
- Environment: JDK21 present; D8/DX/Smali/Baksmali/Apktool unavailable. Conversion/disassembly unavailable here; existing Forge toolchain commands not recovered.
- Production integration deferred pending lifecycle reset/lock contract, membership validation, cleanup/seed races and production swap semantics.
- Details: [Java-to-DEX readiness audit](audits/ITEMMANAGER_JAVA_TO_DEX_READINESS_2026-11-27.md). No production changes or APK/runtime testing.


## Cold-start handoff archive — 2026-11-27

- `ItemManager_ColdStart_2026-11-27.zip`, SHA-256 `2073ee73e93ff9105c2febbb9c9908ec9fa57f28ff8f1fee045d36a7d4472bba`, integrity PASS, 5.6 MB. Includes README_START, exact source baseline, verified IMJ8 v2 prototype and research model archives. Research handoff only, not a patch.



## ItemManager lifecycle lock contract + concurrency model — 2026-11-27

- Exact-source audit: [Lifecycle Lock Contract](audits/ITEMMANAGER_LIFECYCLE_LOCK_CONTRACT_2026-11-27.md), mapping M/R/T/Mi/P/S and candidate M-first lifecycle contract.
- Model ZIP SHA `ae5e7eea73263ec2aaf89b937c01718cb8eb866b222f2c9b3baf7cbd3febac28`, integrity PASS. Java compile/lint PASS; **28 deterministic assertions + 3,000 stress operations + final invariant PASS**. Five repeat runs PASS.
- Delayed cleanup race validated in model: detached old token cleanup does not clear a fresh token with same owner key.
- Research model only; no production patch, DEX/APK build or runtime tests.
- Next: caller-family mapping against lifecycle coordinator/membership guard APIs before implementation.


## Refreshed cold-start archive — 2026-11-27

- Added LifecycleConcurrency model and updated start instructions.
- ZIP SHA-256 `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`; integrity PASS.



## ItemManager owner membership caller matrix — 2026-11-27

- Audit created: [Owner Membership Caller Matrix](audits/ITEMMANAGER_OWNER_MEMBERSHIP_CALLER_MATRIX_2026-11-27.md), exact direct binding callers and current validation coverage for Hero/Companion/MapContainer/WorldContainer/GroundLoot/Lost Inventory.
- GroundLoot merge-construction exception: GameLevelData.D creates fresh destination Loot and constructor merges source list before destination insertion. GameObject assigns uniqueID in constructor. Current-list validation needs an explicit constructor-scoped destination exception; ordinary bind stays list-validated, cleanup does not require membership.
- Model **32 PASS**, ZIP SHA `b7a8022a64b507f9f3cc41fb6a25dd76fd0965c40607db63146f41164acb8797`, integrity PASS. Research only.
- No production patch, DEX/APK build or runtime tests. Next: validated bridge API decision and patch callsite plan.


## Cold-start package refreshed — 2026-11-27

- Includes owner membership guard model (32 checks) and refreshed lifecycle concurrency model.
- ZIP SHA-256 `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`, integrity PASS.



## ItemManager lifecycle/owner bridge implementation plan — 2026-11-27

- [Lifecycle Bridge Implementation Plan](audits/ITEMMANAGER_LIFECYCLE_BRIDGE_IMPLEMENTATION_PLAN_2026-11-27.md) created: stages M-first lock contract, two-phase Registry cleanup, migration/persistence/seed synchronization, clean Load/New Game coordinator, owner-specific membership validation, exact caller groups and regressions.
- No production edits/build/runtime tests. Next: hook-by-hook patch checklist with exact source methods and minimal read-only helpers.


## Cold-start archive refreshed with offline docs — 2026-11-27

- Added offline lifecycle bridge plan and owner membership caller matrix.
- ZIP SHA-256 `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`, integrity PASS.



## ItemManager exact lifecycle patch hook checklist — 2026-11-27

- [Lifecycle Patch Hook Checklist](audits/ITEMMANAGER_LIFECYCLE_PATCH_HOOK_CHECKLIST_2026-11-27.md) now maps exact source methods for New Game, Load, Save, Registry, Migration, Seed, Trace, Hero/Companion/Container/GroundLoot/LostInventory binding.
- New Game reset is split M/R/S; later GameLevelData.k() clears GroundLoot. Load installs GameData/Level then afterLoad restore and binds current owners. Candidate clean reset should be inside restore before version branch, not an unrelated pre-load reset.
- No production changes/build/runtime tests. Next: patch sequence design.


## Cold-start archive refreshed — 2026-11-27

- Added offline Lifecycle Lock Contract and Patch Hook Checklist docs.
- ZIP SHA-256 `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`, integrity PASS.



## ItemManager atomic implementation bundle sequence — 2026-11-27

- [Implementation Bundle Sequence](audits/ITEMMANAGER_IMPLEMENTATION_BUNDLE_SEQUENCE_2026-11-27.md) defines A (lock-safe canonical foundation, all-or-nothing), B (clean lifecycle boundary), C (owner membership validation), D (IMJ8 transaction Core after A–C and Swap agreement).
- Bundle A includes Registry/Migration/Seed/Persistence/Trace and canonical diagnostics; partial migration is not safe. Bundle D toolchain-blocked here.
- No production changes/build/runtime tests.


## Cold-start package refreshed with implementation bundle sequence — 2026-11-27

- Added offline Bundle A–D implementation sequence.
- ZIP SHA-256 `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`, integrity PASS.



## ItemManager canonical diagnostic reader audit — 2026-11-27

- [Canonical Diagnostic Readers](audits/ITEMMANAGER_CANONICAL_DIAGNOSTIC_READERS_2026-11-27.md) enumerates direct map/counter readers.
- `ItemManagerLifecycleDiagnostic.dump` is unsynchronized and traverses Registry + Manager canonical maps/statuses and physical Items. Callers: Main Menu, LoadGame, Persistence restore. Mixed snapshot/concurrent iteration risk is source-supported.
- `ItemOwnerMigrationDiagnostic.dump` uses Mi but not canonical M; `ItemManagerTraceDiagnostic.logSlot` holds T while resolving Registry R; Move/Swap adapters are called under synchronized Manager methods.
- Candidate diagnostics deep-copy under M and Registry under M→R, then physical evidence/logging after release. Static only; no production changes/tests.


## Cold-start archive refreshed with diagnostic reader audit — 2026-11-27

- Added offline canonical diagnostic reader audit.
- ZIP SHA-256 `02649d3ee0010cb3a9d31d3bc13a24adb8bc746d09d8c6ade76e28cdf0d2e7bf`, integrity PASS.


## Bundle A exact lock patch design — 2026-11-27

- Added `audits/ITEMMANAGER_BUNDLE_A_EXACT_LOCK_PATCH_DESIGN_2026-11-27.md` with exact file-by-file plan for Registry M→R entry, two-phase cleanup, Migration, Seed, Persistence detached capture/clean restore, Trace snapshotting and diagnostic readers.
- Explicit gate: Bundle A remains all-or-nothing. No production Smali edits, DEX/APK build, or runtime tests performed. Toolchain remains unavailable here.
- GitHub audit committed: `0bd3b1c33f1beecae8914d8916cdecd161db5d03`; audit index update: `5ff307f5ce613491966b625e25ca2e8e915651c8`.


## Bundle A facade/monitor mechanics — 2026-11-27

- Exact baseline method/caller audit completed from `EK ENB 3.0_src(5).zip` (SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`).
- Candidate design: preserve public Registry descriptors and route bind/cleanup through synchronized ItemStatusManager facade (M), then Registry internal methods (R). Migration and Seed become M-only internals. Persistence public wrappers delegate to M, with detached capture/deep status copy and clean restore baseline. Trace `logSlot` becomes non-synchronized snapshot-then-output.
- Caller counts source-confirmed: bindItems 26, migrate 1, Persistence capture/restore 1 each, Seed 3, Trace logSlot 86.
- New audit `audits/ITEMMANAGER_BUNDLE_A_FACADE_MONITOR_MECHANICS_2026-11-27.md`. Design only; no production changes/build/runtime tests. Bundle A remains atomic.


## Cleanup API source semantics correction — 2026-11-27

- Exact source re-read corrected the generic cleanup design. `clearOwner` removes owner key/canonical records but **preserves Items bindings**; LostInventory onLoseBegin retains old Items refs after calling it. `unbindItems` removes one binding and clears only when last exact token binding is gone. `clearOwnerType` clears owners-map tokens and removes all matching-type bindings, including unmatched binding tokens.
- New audit `audits/ITEMMANAGER_CLEANUP_SOURCE_SEMANTICS_CORRECTION_2026-11-27.md`. Bundle A must preserve API-specific behavior; no generic identical detach routine.


## Cleanup semantics model — 2026-11-27

- Added deterministic model archive `ItemManager_CleanupSemantics_Model_2026-11-27.zip`; SHA-256 `fba3d015e77ef33ba2d9ad3a02fd430180d0c55868def1b7c266587bb06d98ee`; ZIP integrity PASS; 43 checks PASS.
- Model covers `clearOwner` binding preservation, shared/last `unbindItems`, `clearOwnerType` owner-map versus binding-only tokens, and delayed exact-token cleanup. Abstract model only; no production changes/build/runtime tests.


## TraceDiagnostic concurrency audit — 2026-11-27

- Source audit: Trace global activeOperationId/type/depth is synchronized but not thread-owned; concurrent operations could be grouped as nested. Actual concurrent caller behavior not proven.
- `logSlot` holds T while resolving Registry, reading canonical state and writing log; source T→R and long T-held I/O. `snapshotItems` loops 20 slots and calls it. Debug file writer is unsynchronized.
- Candidate: Manager detached slot snapshot; separate non-nested T accessor; state-only begin/end helpers returning strings; emit after locks; preserve global grouping semantics in Bundle A pending separate decision. No production changes/build/runtime tests.
- Audit: `audits/ITEMMANAGER_TRACE_DIAGNOSTIC_CONCURRENCY_2026-11-27.md`.


## ForgeTooltipDiagnostic callsite verification — 2026-11-27

- Exact scan found zero direct current-baseline callsites for `ForgeTooltipDiagnostic.logSelection`. Internal method has F→R/M reads, but it is dormant in the source call graph; potential, not active runtime lock edge. Low priority unless caller is added.


## Direct canonical reader caller verification — 2026-11-27

- Source scan: 19 methods reference ItemStatusManager.owners, 6 reference nextInstanceId. External direct readers: Persistence, Migration, LifecycleDiagnostic, MigrationDiagnostic, TraceDiagnostic, classes2 Move/Swap adapters.
- Private getRecord has 9 callers, all static synchronized Manager methods. Move/Swap adapters each have exactly one caller from synchronized Manager transaction methods, so they already run under M; no separate lock injection planned.


## Diagnostic I/O lock scope — 2026-11-27

- VerifyDiagnostic.probe currently runs from Registry.bindItems while R held; performs reflection + file log. Candidate move outside R/M.
- Source scan: ItemStatusManager 12 synchronized methods log; Registry 4 synchronized logging methods; Seed 1; Persistence 2; Trace 4. Bundle A should prioritize lock inversions and live canonical diagnostic traversal. Small boundary marker I/O under M may remain as a temporary latency risk, not a lock-order risk; track separately.


## Bundle A facade API map — 2026-11-27

- Added proposed API route map: preserve external Registry/Seed/Persistence/Trace descriptors, route canonical mutations through static synchronized ItemStatusManager facade (M), then Registry internal methods (R). Exact provisional descriptors and internal methods documented.
- Cleanup source semantics preserved; New Game atomicity remains Bundle B. No production changes/build/runtime tests.
- Audit: `audits/ITEMMANAGER_BUNDLE_A_FACADE_API_MAP_2026-11-27.md`.


## Bundle A facade implementation blueprint + public-read correction — 2026-11-27

- Blueprint #1 added: exact facade sequences for bind, cleanup, Registry internal/public split, Migration, Seed, Persistence, Trace, diagnostics, register/build gates.
- Critical correction: public Registry reads (`getOwner`, `resolveOwner`, `findBoundObject`) must also be M-first wrappers, not R-only. Exact callers: 2 / 26 / 1. Two-phase cleanup would otherwise expose transitional states to readers. Manager read facade descriptors proposed.
- Model archive `ItemManager_BundleA_ReadFacade_Model_2026-11-27.zip`, SHA-256 `0f4b8e66c2e6b0a933e8aa467e82b9b9709d0c3f92596702aa14f340d962ea13`; ZIP PASS; 13 checks PASS. Model-only.
- Dormant ForgeTooltipDiagnostic: zero callsites but synchronized F→M potential if public reads become M-first; review before activation. TraceDiagnostic planned non-synchronized before M.
- Cold start refreshed. Bundle A remains design-only and all-or-nothing; no production Smali, build, install or runtime test.

## Public Registry read facade semantics correction — 2026-11-27

- `getOwner(String,String)` is lookup-or-create, not a pure read. M-first facade must preserve stable OwnerToken creation/reuse. The read facade model includes this identity assertion; current result `PASS checks=14`.


## Bundle A Trace detached snapshot API — 2026-11-27

- Exact `logSlot` output schema audited: opId/stage/time, owner identity/type/id or RAW/NULL, object identity/class, slot/caller physical ID, bag physical ID/units, record itemId/instanceId or NONE.
- Proposed detached snapshot is scalar/string only; no live OwnerToken/Items/ItemRecord/status-map references. Canonical snapshot M→R; Trace operation-state snapshot short T-only; physical reads/format/output outside locks. `logSlot` non-synchronized.
- Remaining caveat: callers already holding M may retain M through diagnostic output; no T→M/R inversion remains. Global operation grouping is not thread-owned and remains unchanged/unproven.
- Audit: `audits/ITEMMANAGER_BUNDLE_A_TRACE_SNAPSHOT_API_2026-11-27.md`. No production changes/build/runtime tests.


## Public Registry read caller monitor-context scan — 2026-11-27

- `getOwner`: 2 direct callers, both synchronized public wrappers; route to M.
- `resolveOwner`: 26 direct callers; 12 synchronized Manager M callers, 14 without explicit monitor; no monitor-enter found.
- Seed and Trace synchronized wrappers will be removed before calling M-first reads. ForgeTooltipDiagnostic is dormant (zero callsites), synchronized F→M potential; redesign before activation.
- `findBoundObject`: one non-synchronized PhysicalResolver caller.
- No runtime thread ownership inferred.


## Bundle A Registry API split v2 — 2026-11-27

- Exact public descriptors retained; Registry public APIs become unsynchronized forwarding wrappers to M-first Manager facades. Internal Registry methods remain R-only.
- `getOwner` is lookup-or-create; clearOwner uses separate lookup-only internal to avoid creating tokens during cleanup. `bindItems` migrates before binding installation. unbind and clearType retain source exception/partial-progress semantics.
- Public reads (`getOwner`, `resolveOwner`, `findBoundObject`) also M-first to hide two-phase cleanup intermediate states. Proposed exact internal descriptors documented in audit.
- Audit: `ITEMMANAGER_BUNDLE_A_REGISTRY_API_SPLIT_V2_2026-11-27.md`. Design only.


## Bundle A LifecycleDiagnostic detached snapshot — 2026-11-27

- Direct Registry field scan: only external direct traversal of owners/itemsOwners is ItemManagerLifecycleDiagnostic.dump; unsynchronized. Registry itself otherwise owns field access.
- Diagnostic output schema audited: counts/counter, owner token keys/identities, Items bindings identity/class/token, physical bag slots, canonical owner/record/status details.
- Proposed detached M→R snapshot deep-copies record/status scalar fields; temporary strong Items worklist for physical sampling after lock; no ItemRecord/ItemStatus/OwnerToken references retained. Existing caller may hold M across output, temporary diagnostic I/O-under-M latency risk.
- Model ZIP `ItemManager_BundleA_LifecycleDiagnosticSnapshot_Model_2026-11-27.zip`, SHA-256 `e6a6409c74eedeca2f5de7e40959ff0d34f539422be9f55ca2ef1dd81aca95a1`; ZIP PASS; 12 checks PASS, model-only.
- Audit: `ITEMMANAGER_BUNDLE_A_LIFECYCLE_DIAGNOSTIC_SNAPSHOT_2026-11-27.md`. No production changes/build/runtime tests.


## Bundle A final canonical/Registry lock coverage matrix — 2026-11-27

- Exact direct scan: ItemStatusManager.owners 19 methods; nextInstanceId 6. External canonical domains are Persistence (P), Migration (Mi), LifecycleDiagnostic (none), MigrationDiagnostic (called under Mi), TraceDiagnostic (T); classes2 Move/Swap adapters already run under M.
- Registry owners/itemsOwners direct references external only LifecycleDiagnostic. After snapshot conversion, Registry class should own all direct Registry field accesses.
- Acceptance matrix requires all canonical direct accesses M-owned except initialization, public Registry wrappers non-sync M-first, internals R-only, no P/Mi/S/T→M/R reverse edge.
- Audit: `ITEMMANAGER_BUNDLE_A_LOCK_COVERAGE_MATRIX_2026-11-27.md`. No production changes/build/runtime tests.


## ItemManager Bundle A implementation checkpoint — 2026-11-27

- Production Smali implementation work has started in a local checkpoint (7 changed files), but the checkpoint is not installable/final.
- Registry public read, bind, cleanup, and reset wrappers now route through M-first ItemStatusManager facades; Registry internal methods retain R-only synchronized sections.
- Bind/migration order: probe outside M/R; M owner lookup; migration under M without Mi; install binding under R after migration.
- Cleanup facades preserve binding retention, shared-token unbind, exact-token key removal, clearOwnerType partial progress, and orphan binding cleanup.
- Seed and Persistence public methods are M-first. Persistence capture copies status HashMaps to detached RecordData.
- LifecycleDiagnostic and Trace logSlot public entry points are M-first. File I/O/physical reads still occur inside M/T in this checkpoint and are a known latency limitation.
- Static checker v2: 85 targeted methods / 0 errors. Facade assertions 32 PASS; cleanup model 12 PASS; ZIP integrity PASS.
- Checkpoint ZIP SHA-256: `28f9a84fdb3b5a77c68a670f3045666e3ffa6833a8e801e0f8e2afceb2a17160`.
- No DEX assembly, Apktool build, installation, or runtime tests.
- Next: final caller/lock review, remaining diagnostic work, checker/model reruns, then one final Bundle A patch ZIP with only changed Smali files.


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
