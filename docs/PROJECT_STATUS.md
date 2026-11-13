# Project status and handoff

**Last consolidated:** 2026-11-13  
This is the current handoff snapshot. It distinguishes static findings, user-provided runtime evidence, and work not yet tested.

## Current ItemManager source baseline

- Archive: `smali(20261113-044839).zip`
- Size: 5,598,642 bytes
- ZIP entries: 4,918
- SHA-256: `6d4e0a1a1a747f42862a5954ade8a037d3785825f7e78d909dff7fbe6fee6700`
- ZIP CRC: passed (`testzip() == None`)

The archive was supplied by the user. It is the source baseline used for the Log 73 review. It is not an APK build.

## Latest ItemManager audit

- [Detailed journal: Logs 67, 69 and 73](audits/ITEMMANAGER_LOG67_69_73_2026-11-13.md)
- Log 73 confirms that a fresh spider drop, itemId 575 (Dagger of Poison), entered Ground Loot without an ItemRecord / InstanceId and then reached the Hero backpack through TAKE ALL without an InstanceId.
- Root cause: GroundLootBridge.bindLoot(Loot) only binds the owner; it does not create missing records. TakeAllIdentityTransfer only transfers an existing source record.
- The proposed lazy identity pass is not present in the exact current Smali baseline. The patch ZIP exists in the user's Library, but its contents and runtime status have not been independently verified.
- Logs 67 and 69 contain 23 and 7 MOVE_EMPTY_SLOT events respectively. They are recorded in the journal as observed path coverage, not blanket proof of all reorder scenarios.

## Confirmed behavior retained

- Central non-stackable-only InstanceId creation guard.
- STORE and single-item container TAKE in previously tested scenarios.
- MapContainer TAKE ALL with Hero backpack capacity and overflow into Ground Loot, including persistence evidence.
- Ground Loot TAKE ALL identity fix in the previously tested scenario.
- Manual Ground Loot drop guard at 20 occupied slots; user confirmed warning and refusal in game.
- Automatic TAKE ALL overflow remains independent of the manual drop guard.

## Remaining actionable blockers

1. Fresh Ground Loot non-stackable drop identity creation.
2. Ankh of Life consumption (itemId 2613): exact-slot ItemRecord cleanup before destructive removal.
3. Black Shard cleanup (itemIds 2600 and 2601): exact per-slot ItemRecord cleanup for WorldContainer, Hero backpack and lostBackpack.

Do not globally patch Items.i(I)V; it is shared by identity-transfer paths. Do not broaden GroundLootPickupBridge beyond non-stackable Ground Loot → Hero backpack pickup.

## Next work

1. Inspect the Library patch `TakeAll_GroundLoot_LazyIdentity_patch_v1.zip` against this exact source baseline; verify exact Smali signatures, register counts and ZIP contents.
2. If valid, install a minimal helper/hook patch and run a fresh spider-drop → Ground Loot → TAKE ALL → Hero → save/load test. Verify the same non-zero InstanceId at each stage and ensure stackable items remain without records.
3. Address Ankh of Life and Black Shard cleanup with narrow exact-slot bridges/hooks.
4. Keep the audit journal current after each test.

## Repository policy

- Keep this repository private.
- Do not commit original APKs, game assets, save files, credentials or raw debug logs.
- Publish summarized audit evidence and SHA-256 hashes.
- Every patch must identify its exact Smali base and SHA-256.
- Static validation, APK build and runtime confirmation are separate claims.
