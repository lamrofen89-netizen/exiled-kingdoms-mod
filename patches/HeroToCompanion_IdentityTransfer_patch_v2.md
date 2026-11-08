# Hero → Companion Identity Transfer patch v2

**Status: Static correction prepared; APK build and runtime test pending. Not confirmed.**

## Base and dependency

- Base archive: `smali.zip`
- SHA-256: `a5254b6e57e6d17835d97257415938d803ebb28c37f6abd8227dbc339d6328b6`
- Requires `ItemManager_Companion_Sale_SlotMove_patch_v2.zip`.
- Supersedes `HeroToCompanion_IdentityTransfer_patch_v1.zip`; install v2 files over v1, not alongside it.

## Archive

- ZIP: `HeroToCompanion_IdentityTransfer_patch_v2.zip`
- Size: 26,036 bytes
- SHA-256: `cca0d843d216c111ee93b71fa3b2a68be5da14a7bf5209851c7742a144ae06bb`

Files:
- `smali/net/fdgames/GameEntities/Helpers/Items.smali`
- `smali/e/a/d/e/h.smali`
- `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali`

## Finding that motivated v2

In runtime log 2, itemId 2502 moved Hero slot 10 → Companion slot 6 and preserved InstanceId 329. The bridge logged the complete accepted/captured/succeeded sequence.

A later itemId 151 transfer physically moved Hero slot 0 → Companion slot 7 but arrived with InstanceId 0. There was no `HTC_BEGIN_ACCEPTED` marker. The source hero slot had no ItemManager record before the transfer, so v1's `getInstanceIdIfExists` returned zero and deliberately rejected the transaction.

## v2 change

After verifying the source/destination owner types, non-stackable status, and exact physical source slot, `begin` now calls the verified `ItemStatusManager.getInstanceId(Object, int, int)` method instead of `getInstanceIdIfExists`.

The create-capable method creates a record when the physical source item has no record yet. This gives the existing transfer transaction a source identity to move. Existing records are read unchanged. The subsequent destination capture and `transferSlotIfMatches` logic remains unchanged.

This is intentionally narrow: it does not add global record creation to `Items.a`, does not change `Items.i`, and does not broaden Ground Loot handling.

## Static validation

- ZIP integrity passed.
- Exactly three expected Smali files are present.
- New bridge call target `getInstanceId(Object, int, int): long` exists in the supplied base.
- Local label-reference check passed; no duplicate or missing labels found in the bridge.
- The bridge's existing local register allocation remains sufficient.
- No APK build or runtime test has been performed for v2.

## Required runtime test

1. Install the v2 patch over the existing ItemManager v2 + Hero→Companion v1 setup.
2. Transfer a tracked non-stackable item (e.g. itemId 2502) and verify same InstanceId.
3. Transfer a non-stackable item with no source record (reproduce itemId 151 case); expect a `CREATE` record on HERO source, then `HTC_BEGIN_ACCEPTED`, `HTC_DEST_CAPTURE`, and `HTC_TRANSFER_SUCCEEDED`; verify the same InstanceId at COMPANION destination.
4. Test a full companion bag / rejected add: source item must remain in the hero bag and no destination record should be committed.
5. Retest Companion → Hero to guard the previously confirmed path.

