# ItemManager audit update — F-019 Patching grant path

## Control baseline

- Input archive: `/mnt/data/smali.zip`
- SHA-256: `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`
- Static analysis only. No Smali source was modified in this audit note; no APK was assembled or run.

## F-019 residual path: `Patching.a(I)` grants Green Card

### Exact condition and item

`Patching.a(I)` checks:

- save version `p0 < 0x3f9` (decimal 1017);
- `GameVariables["know_lifeextension"] == 1`.

When both conditions are true, it sets `know_lifeextension` to `0`, then calls `CharacterSheet.a(0xa3d)`.

Item `0xa3d` = decimal `2621`, **Green Card**, from the supplied `items.txt`. Its `stack` column is empty. The current `Rules` parser sets `Item.stackable=true` only when column index `0x18` contains the literal `1`; therefore Green Card is non-stackable and belongs to the individual-identity scope.

### Actual grant behavior

`CharacterSheet.a(I)` obtains `GameData.backpack` and calls `Items.a(itemId)` directly.

- If insertion succeeds, it returns true. No `RewardItemIdentityBridge` or other ItemManager registration is called from this method.
- If insertion fails, it spawns a ground `Loot` at the player's coordinates through `GameLevel.a(III)`. `GameLevelData.a(Loot)` binds the Ground Loot owner and calls `GroundLootIdentitySeed.onLootBound()`, so the full-backpack/drop branch has an existing identity-seed path.

The uncovered branch is therefore the successful insertion into Hero backpack.

### Load-order conflict

`Serializer.a(II)` calls `Patching.a(version)` at line 513.

The same load method calls `ItemManagerPersistence.restore(itemManagerData)` later, at line 664. The restore path clears `ItemStatusManager.owners` for a valid version-1 payload and imports only records from that payload. Any identity record created immediately by a hook at the Patching insertion point would be removed by the later restore.

After restore, the current method emits `LOAD_SUCCESS` and a lifecycle snapshot. There is no Hero backpack/equipment sync at this point.

`HeroItemManagerBridge.syncCurrentHero(GameData)` already exists and is not called by any external callsite in the current archive. It binds the current Hero backpack/equipment and runs the normal sync loops. This is a plausible post-restore hook for both F-019 and F-012, but it must be paired with a safe policy for `ItemManagerPersistence.restore(null)` and unknown versions.

### Dependency on F-005

`ItemManagerPersistence.restore()` calls `clearSeeded()`, then branches to `RESTORE_NULL` or `RESTORE_UNKNOWN_VERSION` before clearing `ItemStatusManager.owners`. Thus old/unknown persistence payloads can leave pre-load ItemRecords in memory. A blind post-restore `syncCurrentHero()` could preserve a stale record if the current physical item has the same itemId in the same slot.

Do not add the post-restore sync hook alone until F-005 is resolved. The combined lifecycle correction should:

1. preserve imported records for a valid version-1 payload;
2. discard stale in-memory records when the payload is null or unsupported;
3. then bind/sync the current Hero backpack and equipment, creating records only for eligible physical items that lack valid records.

This combined hook would also address the Hero rebind timing concern in F-012.

## F-019 disposition

- Successful Patching → Hero backpack insertion without immediate identity registration: statically confirmed.
- Green Card is eligible non-stackable: confirmed from `items.txt` plus current Rules parser.
- Full-backpack drop branch: existing Ground Loot identity hooks are present.
- Runtime reproduction: not performed.
- Patch: deferred because the correct post-restore fix depends on resolving F-005; no isolated Patching hook should be added before that.

## Recommended next work

1. Resolve F-005 restore-null/unknown-version semantics against the exact load lifecycle.
2. Implement a narrow post-restore lifecycle hook that preserves valid imported records, clears invalid stale state, then calls `HeroItemManagerBridge.syncCurrentHero(GameData)`.
3. Test an old save satisfying the Patching condition with free backpack space; verify Green Card receives exactly one InstanceId after restore.
4. Test the same save with a full backpack; verify the dropped Green Card is tracked by Ground Loot and not duplicated.
5. Test a current save with existing non-stackable Hero items and statuses; verify their InstanceIds/statuses survive the new post-restore sync unchanged.

---

## Addendum — 2026-11-17 revalidation against current Smali and latest supplied item table

This addendum supersedes the earlier Green Card eligibility conclusion above for the current project baseline. The earlier note used a different Smali archive and treated non-stackable GENERAL items as eligible; the current InstanceId policy is equipment-only.

### Current baseline

- Current `smali.zip` SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.
- Latest supplied Library item table inspected: `items(2).txt`, dated 2026-11-16.
- Conversation data inspected: `conversations.zip`, SHA-256 `5324b973506202c65cf2dab7de7938c62d89cc8aebd6dcb5d23fb18bcd45105e`.
- No APK build or runtime test was performed.

### Green Card correction

The latest supplied `items(2).txt` identifies item 2621 as `Green Card`, category `general`. The current ItemManager policy is restricted to non-stackable equipment; a GENERAL item is outside InstanceId scope regardless of its blank stack field. Therefore the old report's claim that Green Card requires an InstanceId is not valid under the current policy.

The `Patching.a(I)` call remains a direct grant without an identity bridge, but this is not an ItemManager defect for item 2621 under the current category policy.

### Remaining ScriptedAction GainItems path

The current Smali has two distinct ScriptedAction paths:
- singular `GainItem`: after successful `CharacterSheet.a(I)Z`, it calls `RewardItemIdentityBridge.onRewardAdded()`;
- plural `GainItems`: loops over `CharacterSheet.a(I)Z` but does not call the identity bridge.

A scan of the supplied `conversations.zip` found 12 `GainItems` actions. The referenced item IDs are:
`1002, 2015, 5000, 5003, 5005, 5021, 5038, 7609, 7610, 7612`.

The latest supplied `items(2).txt` classifies these IDs as either `general` or `POTION`; none is equipment. The current InstanceId policy therefore skips all of them. The missing bridge in the plural command is real as a code difference but does not leave an eligible equipment item untracked in the supplied data set.

### Other direct grant paths rechecked

- `Reward.b()` calls `RewardItemIdentityBridge.onRewardAdded()` after a successful Dynamic Quest reward insertion.
- `Player.C0()` and `Player.y0()` contain initialization/reset grants; the GameData new-player initialization path calls `HeroItemManagerBridge.sync()` after constructing the Player.
- `Player.q(I)` is called from the wrapped `Items.h()` TAKE ALL flow, which invokes `TakeAllIdentityTransfer.beginItem/finishItem`.
- `Shop.b(I)` inserts into the Shop's own `items` inventory, not the Hero backpack.
- `Patching.a(I)` item 2621 is GENERAL and outside InstanceId scope.

### Revised F-019 disposition

**CLOSED for the current Smali baseline and the latest supplied conversation/item data.**

The historical F-019 concern is resolved for all currently identified eligible grant paths:
- singular GainItem has a post-success bridge;
- Dynamic Quest Reward has a post-success bridge;
- new-player/reset grants are followed by Hero sync;
- TAKE ALL is wrapped by its transfer bridge;
- the remaining GainItems IDs and Green Card are outside equipment InstanceId scope.

This closure is limited to the current checked code/data set. It is not a claim that every possible future mod-added GainItems action is safe; if a future action grants non-stackable equipment, its path must register identity.

