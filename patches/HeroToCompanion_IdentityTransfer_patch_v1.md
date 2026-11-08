# Hero → Companion Identity Transfer patch v1

**Status: Experimental / not confirmed. Do not treat as a validated fix.**

## Base and dependency

- Base archive: `smali.zip`
- SHA-256: `a5254b6e57e6d17835d97257415938d803ebb28c37f6abd8227dbc339d6328b6`
- Additive to `ItemManager_Companion_Sale_SlotMove_patch_v2.zip`.

## Archive

ZIP SHA-256: `b46111d24758198b7b7db157a21e563a56bde66916e9c05263af8c8e28a89c9c`

Files:
- `smali/net/fdgames/GameEntities/Helpers/Items.smali`
- `smali/e/a/d/e/h.smali`
- `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali`

## Intended behavior

The bridge captures a non-stackable hero source record before adding the item to a companion Lootable, records the exact newly-created companion slot, verifies the physical source and destination postconditions, then attempts to move the existing ItemRecord while preserving InstanceId.

## Runtime caveat

A later runtime log still showed a Hero → Companion STORE_TO_CONTAINER transfer where the physical item moved but the ItemManager identity was not preserved. Therefore this patch must remain experimental until its exact hook path is re-audited and a successful runtime test is recorded.

No APK build or full validation is claimed.
