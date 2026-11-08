# ItemManager Companion / Sale / Slot Move patch v2

**Status:** Installed by the project owner. Partial runtime confirmation only.

## Base

- Smali archive: `smali.zip`
- SHA-256: `a5254b6e57e6d17835d97257415938d803ebb28c37f6abd8227dbc339d6328b6`
- Size: 5,566,318 bytes
- 4,681 Smali files; 4,898 ZIP entries.

## Archive

SHA-256 of patch ZIP: `b8cdf323727cb75927098dbc20885fbc1bfbc5378262ec6591284fc1018c89b7`

Files:
- `smali/net/fdgames/mod/CompanionBagTransferBridge.smali`
- `smali/net/fdgames/GameEntities/Helpers/Items.smali`
- `smali/e/a/d/e/h.smali`
- `smali/net/fdgames/mod/ShopSaleItemRecordBridge.smali`
- `smali/net/fdgames/mod/ItemSlotMoveBridge.smali`
- `smali/e/a/d/e/i.smali`

## Runtime evidence

Two non-stackable Companion → Hero transfers preserved the same InstanceId:
- itemId 2502, Companion slot 6 → Hero slot 10, InstanceId 329 → 329.
- itemId 181, Companion slot 8 → Hero slot 15, InstanceId 35 → 35.

Drop tests also preserved separate InstanceIds for non-stackable items from hero and companion bags.

## Not confirmed / known gaps

- Ground Loot TAKE ALL bypassed the single-item pickup bridge and resulted in InstanceId=0 for the received hero inventory items in the observed log.
- Hero → Companion STORE_TO_CONTAINER moved the physical item but did not preserve its ItemManager record in the observed log.
- Shop sale and internal drag/swap paths were not proven by that runtime log.
- Companion equipment equip/unequip is not runtime-confirmed.

## Important

This note does not claim APK build verification. Do not infer that every bridge included in the archive is runtime-validated. Use only against the exact base above or re-audit first.
