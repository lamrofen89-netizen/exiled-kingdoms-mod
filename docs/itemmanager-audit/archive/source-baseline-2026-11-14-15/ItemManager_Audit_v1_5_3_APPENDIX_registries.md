# ItemManager Audit — APPENDIX: автогенерируемые реестры из v1.5.3

Перенесено дословно из `ItemManager_Full_Technical_Audit_WORKING_v1_5_3.md` (§§9, 10, 11, 28, 29). Воспроизводимо Python-инвентаризацией по контрольному Smali (протокол §9). Не читать целиком; искать по классу/методу.

Контрольный Smali: `smali.zip`, SHA-256 `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.


## 9. Предварительный каталог ItemManager-классов

Ниже — автоматический список custom classes с их точными методами из текущего архива. Полное описание каждого метода и всех branch/call paths будет добавлено по мере завершения аудита.

### `smali/net/fdgames/mod/CompanionBagTransferBridge.smali`
- `private constructor <init>()V`
- `private static reset()V`
- `public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static cancel()V`

### `smali/net/fdgames/mod/ContainerIdentitySeed.smali`
- `private constructor <init>()V`
- `public static seed(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`

### `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali`
- `private constructor <init>()V`
- `private static reset()V`
- `public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V`
- `public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z`
- `public static cancel()V`

### `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali`
- `private constructor <init>()V`
- `private static bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- `public static bindMapContainer(Lnet/fdgames/GameEntities/Final/MapContainer;)V`
- `public static bindWorldContainer(Lnet/fdgames/GameWorld/WorldContainer;)V`

### `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali`
- `private constructor <init>()V`
- `private static reset()V`
- `public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z`
- `public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z`
- `public static cancel()V`

### `smali/net/fdgames/mod/ContainerWindowDebugLog.smali`
- `private constructor <init>()V`
- `public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`
- `private static appendItems(Ljava/lang/StringBuilder;Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;)V`

### `smali/net/fdgames/mod/DropIdentityDiagnostic.smali`
- `private constructor <init>()V`
- `private static reset()V`
- `public static beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V`
- `public static finishDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`

### `smali/net/fdgames/mod/GroundLootBridge.smali`
- `private constructor <init>()V`
- `private static ownerId(Lnet/fdgames/GameEntities/Final/Loot;)Ljava/lang/String;`
- `public static bindLoot(Lnet/fdgames/GameEntities/Final/Loot;)V`
- `public static bindLevel(Lnet/fdgames/GameLevel/GameLevelData;)V`
- `public static onLootDestroyed(Lnet/fdgames/GameEntities/Final/Loot;)V`
- `public static resetAll()V`
- `public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z`

### `smali/net/fdgames/mod/GroundLootCapacityGuard.smali`
- `public static canDropAtPlayer()Z`

### `smali/net/fdgames/mod/GroundLootIdentitySeed.smali`
- `private constructor <init>()V`
- `public static onLootBound(Lnet/fdgames/GameEntities/Final/Loot;)V`

### `smali/net/fdgames/mod/GroundLootPickupBridge.smali`
- `private constructor <init>()V`
- `private static reset()V`
- `public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static cancel()V`

### `smali/net/fdgames/mod/HeroBackpackRemovalBridge.smali`
- `private constructor <init>()V`
- `public static beforeRemove(Lnet/fdgames/GameEntities/Helpers/Items;I)V`

### `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali`
- `private constructor <init>()V`
- `public static snapshot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I`
- `private static currentSlot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)I`
- `private static findChanged(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;[IZ)I`
- `public static onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V`
- `public static onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V`
- `public static beforeRemoveByItemId(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V`

### `smali/net/fdgames/mod/HeroItemManagerBridge.smali`
- `private constructor <init>()V`
- `public static sheetIndexToSlotCode(I)I`
- `public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V`

### `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali`
- `private constructor <init>()V`
- `private static reset()V`
- `public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V`
- `public static onCompanionNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V`
- `public static cancel()V`

### `smali/net/fdgames/mod/ItemManagerFlowDebug.smali`
- `private constructor <init>()V`
- `public static logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`

### `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali`
- `private constructor <init>()V`
- `public static dump(Ljava/lang/String;)V`

### `smali/net/fdgames/mod/ItemManagerPersistence$Data.smali`
- `public constructor <init>()V`

### `smali/net/fdgames/mod/ItemManagerPersistence$OwnerData.smali`
- `public constructor <init>()V`

### `smali/net/fdgames/mod/ItemManagerPersistence$RecordData.smali`
- `public constructor <init>()V`

### `smali/net/fdgames/mod/ItemManagerPersistence.smali`
- `private constructor <init>()V`
- `public static synchronized capture()Lnet/fdgames/mod/ItemManagerPersistence$Data;`
- `public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V`

### `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali`
- `private constructor <init>()V`
- `public static auditBag(Lnet/fdgames/GameEntities/Helpers/Items;)V`
- `public static auditEquipment(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V`
- `private static sheetIndexToSlotCode(I)I`
- `private static auditSlot(Ljava/lang/Object;II)V`

### `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali`
- `private constructor <init>()V`
- `public static synchronized probe(Ljava/lang/Object;)V`
- `private static probeOne(Ljava/lang/String;Ljava/lang/ClassLoader;)V`

### `smali/net/fdgames/mod/ItemMutationTraceDebug.smali`
- `private constructor <init>()V`
- `public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`

### `smali/net/fdgames/mod/ItemOwnerMigration.smali`
- `private constructor <init>()V`
- `public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V`

### `smali/net/fdgames/mod/ItemOwnerMigrationDiagnostic.smali`
- `private constructor <init>()V`
- `public static dump(Ljava/lang/String;Ljava/lang/Object;)V`

### `smali/net/fdgames/mod/ItemOwnerRegistry$OwnerToken.smali`
- `public constructor <init>(Ljava/lang/String;Ljava/lang/String;)V`

### `smali/net/fdgames/mod/ItemOwnerRegistry.smali`
- `static constructor <clinit>()V`
- `private constructor <init>()V`
- `public static synchronized getOwner(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`
- `public static synchronized bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`
- `public static synchronized resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;`
- `public static synchronized clearOwner(Ljava/lang/String;Ljava/lang/String;)V`
- `public static synchronized resetForNewGame()V`
- `public static synchronized unbindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- `public static synchronized clearOwnerType(Ljava/lang/String;)V`

### `smali/net/fdgames/mod/ItemStatusDebugLog.smali`
- `static constructor <clinit>()V`
- `public static setEnabled(Z)V`
- `private constructor <init>()V`
- `public static logBoundary(Ljava/lang/String;II)V`
- `public static logRecord(Ljava/lang/String;Ljava/lang/Object;IIJ)V`
- `public static logRecordObject(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V`
- `public static logText(Ljava/lang/String;)V`
- `public static logStatusSnapshot(Ljava/lang/String;Ljava/lang/Object;ILjava/lang/String;Lnet/fdgames/mod/ItemStatusManager$ItemStatus;)V`
- `private static getSessionFile()Ljava/io/File;`
- `private static write(Ljava/lang/String;)V`

### `smali/net/fdgames/mod/ItemStatusManager$ItemRecord.smali`
- `public constructor <init>(IJ)V`

### `smali/net/fdgames/mod/ItemStatusManager$ItemStatus.smali`
- `public constructor <init>(JJ)V`

### `smali/net/fdgames/mod/ItemStatusManager.smali`
- `static constructor <clinit>()V`
- `private constructor <init>()V`
- `private static getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- `public static synchronized getInstanceIdIfExists(Ljava/lang/Object;II)J`
- `public static synchronized getRecordIfExists(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- `public static synchronized getRecordAtSlot(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- `public static synchronized getInstanceId(Ljava/lang/Object;II)J`
- `public static synchronized setStatus(Ljava/lang/Object;IILjava/lang/String;JJ)V`
- `public static synchronized hasStatus(Ljava/lang/Object;IILjava/lang/String;)Z`
- `public static synchronized isStatusActive(Ljava/lang/Object;IILjava/lang/String;J)Z`
- `public static synchronized getStatusValue(Ljava/lang/Object;IILjava/lang/String;)J`
- `public static synchronized getStatusExpiry(Ljava/lang/Object;IILjava/lang/String;)J`
- `public static synchronized removeStatus(Ljava/lang/Object;IILjava/lang/String;)V`
- `public static synchronized clearSlot(Ljava/lang/Object;I)V`
- `public static synchronized clearOwner(Ljava/lang/Object;)V`
- `public static synchronized swapSlots(Ljava/lang/Object;II)V`
- `public static synchronized moveSlot(Ljava/lang/Object;II)V`
- `public static synchronized transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V`
- `public static synchronized resetForNewGame()V`
- `public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z`
- `public static isStackableItem(I)Z`
- `public static isIdentityExcluded(I)Z`
- `public static isKnownItem(I)Z`
- `public static shouldSkipInstanceId(I)Z`

### `smali/net/fdgames/mod/ItemTransferEngine.smali`
- `private constructor <init>()V`
- `public static moveWithinOwner(Ljava/lang/Object;II)V`
- `public static swapWithinOwner(Ljava/lang/Object;II)V`
- `public static transferToEmptySlot(Ljava/lang/Object;ILjava/lang/Object;I)V`
- `public static clearSlot(Ljava/lang/Object;I)V`
- `public static getInstanceId(Ljava/lang/Object;II)J`

### `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali`
- `private constructor <init>()V`
- `private static ensureBoundItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- `public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V`
- `private static bindFreshLostItems(Lnet/fdgames/GameEntities/Helpers/Items;Ljava/lang/String;)V`
- `public static onLoseBackpackReady()V`
- `public static onLoseEquipmentReady()V`
- `public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z`
- `public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`
- `public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V`
- `public static beginRecover()V`
- `public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z`
- `public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V`
- `public static finishRecover()V`
- `private static reconcileLostItems(Lnet/fdgames/GameEntities/Helpers/Items;)Z`

### `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali`
- `private constructor <init>()V`
- `public static dump(Ljava/lang/String;Ljava/lang/Object;)V`
- `public static dumpSlot(Ljava/lang/String;Ljava/lang/Object;I)V`

### `smali/net/fdgames/mod/RewardItemIdentityBridge.smali`
- `public static onRewardAdded(Lnet/fdgames/GameEntities/Helpers/Items;II)V`

### `smali/net/fdgames/mod/ShopSaleItemRecordBridge.smali`
- `private constructor <init>()V`
- `public static removeSoldItem(Lnet/fdgames/GameEntities/Helpers/Items;III)V`

### `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali`
- `private constructor <init>()V`
- `private static resetItem()V`
- `private static resetAll()V`
- `public static beginBulk(Lnet/fdgames/GameEntities/Helpers/Items;)V`
- `public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V`
- `public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z`
- `public static endBulk()V`

### `smali/net/fdgames/mod/WorldContainerDebugLog.smali`
- `private constructor <init>()V`
- `public static log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`


## 10. Hook/call-site registry: every direct ItemManager invocation

По реконструированному overlay после helper-fix найдено **605** прямых invoke-ссылок на 33 верхнеуровневых audited ItemManager-класса в **50** caller-файлах. Это статический call-site census, а не runtime-подтверждение каждой ветви.

| Caller file | Line | Caller method | Exact opcode | Target class | Target method | Signature |
|---|---:|---|---|---|---|---|
| `smali/e/a/d/e/h.smali` | 1613 | `.method private a(I)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 1622 | `.method private a(I)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/e/a/d/e/h.smali` | 1630 | `.method private a(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/e/a/d/e/h.smali` | 1669 | `.method private a(I)V` | `invoke-static` | `ShopSaleItemRecordBridge` | `removeSoldItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;III)V` |
| `smali/e/a/d/e/h.smali` | 1685 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V` |
| `smali/e/a/d/e/h.smali` | 1686 | `.method private a(I)V` | `invoke-static` | `ContainerItemIdentityTransfer` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` |
| `smali/e/a/d/e/h.smali` | 1696 | `.method private a(I)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 1706 | `.method private a(I)V` | `invoke-static` | `ContainerItemIdentityTransfer` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` |
| `smali/e/a/d/e/h.smali` | 1711 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;I)V` |
| `smali/e/a/d/e/h.smali` | 1715 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 1719 | `.method private a(I)V` | `invoke-static` | `ContainerItemIdentityTransfer` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 1720 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 1734 | `.method private a(I)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 2573 | `.method private t()V` | `invoke-static` | `DropIdentityDiagnostic` | `beginDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 2602 | `.method private t()V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/e/a/d/e/h.smali` | 2605 | `.method private t()V` | `invoke-static` | `DropIdentityDiagnostic` | `finishDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4223 | `.method public a()V` | `invoke-static` | `GroundLootPickupBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4224 | `.method public a()V` | `invoke-static` | `CompanionBagTransferBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4226 | `.method public a()V` | `invoke-static` | `ContainerToHeroTransferBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` |
| `smali/e/a/d/e/h.smali` | 4235 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4246 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4250 | `.method public a()V` | `invoke-static` | `ContainerToHeroTransferBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` |
| `smali/e/a/d/e/h.smali` | 4263 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4266 | `.method public a()V` | `invoke-static` | `CompanionBagTransferBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4273 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4275 | `.method public a()V` | `invoke-static` | `GroundLootPickupBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4282 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4291 | `.method public a()V` | `invoke-static` | `ContainerToHeroTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 4292 | `.method public a()V` | `invoke-static` | `GroundLootPickupBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 4293 | `.method public a()V` | `invoke-static` | `CompanionBagTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 4388 | `.method public a(ILnet/fdgames/GameEntities/Helpers/Lootable;Lnet/fdgames/GameEntities/Character;)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4397 | `.method public a(ILnet/fdgames/GameEntities/Helpers/Lootable;Lnet/fdgames/GameEntities/Character;)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/e/a/d/e/h.smali` | 7767 | `.method public c()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 8590 | `.method public k()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 8607 | `.method public k()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 8915 | `.method public l()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/i.smali` | 133 | `.method public touchDown(Lcom/badlogic/gdx/scenes/scene2d/InputEvent;FFII)Z` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/e/a/d/e/i.smali` | 236 | `.method public touchDown(Lcom/badlogic/gdx/scenes/scene2d/InputEvent;FFII)Z` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 201 | `.method public a(I)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `snapshot` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 366 | `.method public a(I)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `onEquip` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 397 | `.method public a(IZ)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `snapshot` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 589 | `.method public a(IZ)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `onUnequip` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 891 | `.method public e(I)V` | `invoke-static` | `HeroBackpackRemovalBridge` | `beforeRemove` | `(Lnet/fdgames/GameEntities/Helpers/Items;I)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 900 | `.method public e(I)V` | `invoke-static` | `HeroEquipmentItemBridge` | `beforeRemoveByItemId` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V` |
| `smali/net/fdgames/GameEntities/Final/Loot.smali` | 120 | `.method public constructor <init>(IILjava/util/ArrayList;)V` | `invoke-static` | `GroundLootBridge` | `mergeSlot` | `(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` |
| `smali/net/fdgames/GameEntities/Final/MapContainer.smali` | 266 | `.method public h()Lnet/fdgames/GameEntities/Helpers/Items;` | `invoke-static` | `ContainerOwnerBindingBridge` | `bindMapContainer` | `(Lnet/fdgames/GameEntities/Final/MapContainer;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1203 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseBegin` | `(Lnet/fdgames/GameEntities/Final/Player;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1216 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseBackpackReady` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1257 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyBackpackSlot` | `(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1284 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseEquipmentReady` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1299 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1314 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1329 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1344 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1359 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1374 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1389 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1404 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1419 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1434 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1449 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1464 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1484 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseCopied` | `(Lnet/fdgames/GameEntities/Final/Player;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1640 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `beginRecover` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1686 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverAdd` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1702 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverOverflow` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1757 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverAdd` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1773 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverOverflow` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1826 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `finishRecover` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7205 | `.method public y0()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7208 | `.method public y0()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7209 | `.method public y0()V` | `invoke-static` | `ItemStatusManager` | `clearOwner` | `(Ljava/lang/Object;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7250 | `.method public y0()V` | `invoke-static` | `HeroItemManagerBridge` | `sync` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 65 | `.method public a()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 95 | `.method public a(II)Z` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 99 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 143 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 180 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 182 | `.method public a(II)Z` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 208 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 210 | `.method public a(II)Z` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 211 | `.method public a(II)Z` | `invoke-static` | `GroundLootPickupBridge` | `onBackpackNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 212 | `.method public a(II)Z` | `invoke-static` | `CompanionBagTransferBridge` | `onBackpackNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 213 | `.method public a(II)Z` | `invoke-static` | `HeroToCompanionTransferBridge` | `onCompanionNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 214 | `.method public a(II)Z` | `invoke-static` | `TakeAllIdentityTransfer` | `onBackpackNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 223 | `.method public a(Ljava/util/ArrayList;)Z` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 228 | `.method public a(Ljava/util/ArrayList;)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 362 | `.method public b(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 365 | `.method public b(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 495 | `.method public c(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 498 | `.method public c(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 649 | `.method public ekPurge()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 655 | `.method public ekPurge()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 679 | `.method public ekPurge()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 680 | `.method public ekPurge()V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 876 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `beginBulk` | `(Lnet/fdgames/GameEntities/Helpers/Items;)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 911 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `beginItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 931 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `beginItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 943 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `finishItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 965 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `endBulk` | `()V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1021 | `.method public i(I)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1025 | `.method public i(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1047 | `.method public i(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1106 | `.method public j(I)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1110 | `.method public j(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1126 | `.method public j(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1219 | `.method public swapSlots(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1222 | `.method public swapSlots(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1246 | `.method public moveSlot(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1249 | `.method public moveSlot(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/NPCBagLootable.smali` | 32 | `.method public constructor <init>(Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Helpers/NPCBagLootable.smali` | 33 | `.method public constructor <init>(Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ContainerIdentitySeed` | `seed` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 348 | `.method public static C()V` | `invoke-static` | `GroundLootBridge` | `resetAll` | `()V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 461 | `.method public static E()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 463 | `.method public static E()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 471 | `.method public static E()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 484 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `GroundLootBridge` | `bindLoot` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 485 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `TakeAllIdentityTransfer` | `onGroundLootCreated` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 487 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `DropIdentityDiagnostic` | `onGroundLootCreated` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 490 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `GroundLootIdentitySeed` | `onLootBound` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 495 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 786 | `.method public static a(Lnet/fdgames/GameLevel/GameLevelData;)V` | `invoke-static` | `GroundLootBridge` | `bindLevel` | `(Lnet/fdgames/GameLevel/GameLevelData;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 1314 | `.method public static y()Ljava/util/ArrayList;` | `invoke-static` | `GroundLootBridge` | `onLootDestroyed` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 3112 | `.method public k()V` | `invoke-static` | `GroundLootBridge` | `resetAll` | `()V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 319 | `.method public static N()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 321 | `.method public static N()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 334 | `.method public static N()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1226 | `.method public a(Lnet/fdgames/Rules/PlayerCreation;I)V` | `invoke-static` | `ItemStatusManager` | `resetForNewGame` | `()V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1227 | `.method public a(Lnet/fdgames/Rules/PlayerCreation;I)V` | `invoke-static` | `ItemOwnerRegistry` | `resetForNewGame` | `()V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1284 | `.method public a(Lnet/fdgames/Rules/PlayerCreation;I)V` | `invoke-static` | `HeroItemManagerBridge` | `syncCurrentHero` | `(Lnet/fdgames/GameWorld/GameData;)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1678 | `.method public d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1693 | `.method public d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1739 | `.method public d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 101 | `.method public b(I)Z` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 109 | `.method public b(I)Z` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 185 | `.method public getItem(I)I` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 216 | `.method public h()Lnet/fdgames/GameEntities/Helpers/Items;` | `invoke-static` | `ContainerOwnerBindingBridge` | `bindWorldContainer` | `(Lnet/fdgames/GameWorld/WorldContainer;)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 280 | `.method public removeItem(I)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 290 | `.method public removeItem(I)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 132 | `.method public static a(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 134 | `.method public static a(II)V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 664 | `.method public static a(II)V` | `invoke-static` | `ItemManagerPersistence` | `restore` | `(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 667 | `.method public static a(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 669 | `.method public static a(II)V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 2083 | `.method public static d(II)V` | `invoke-static` | `ItemManagerPersistence` | `capture` | `()Lnet/fdgames/mod/ItemManagerPersistence$Data;` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 2104 | `.method public static d(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 2158 | `.method public static d(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Rules/Reward.smali` | 100 | `.method public b()V` | `invoke-static` | `RewardItemIdentityBridge` | `onRewardAdded` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/CompanionConsumableBridge.smali` | 90 | `.method public static useBagSlot(Lnet/fdgames/GameEntities/Final/NPC;I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 604 | `.method private makeSlot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;IF)Lcom/badlogic/gdx/scenes/scene2d/ui/Table;` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 717 | `.method private buildSlots(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 720 | `.method private buildSlots(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditEquipment` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 1652 | `.method private buildBag(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 1655 | `.method private buildBag(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditBag` | `(Lnet/fdgames/GameEntities/Helpers/Items;)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 1836 | `.method private buildBag(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 2081 | `.method private equipItem(Lnet/fdgames/GameEntities/Final/NPC;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/Rules/Item;)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 2167 | `.method private useOnCompanion(Lnet/fdgames/GameEntities/Final/NPC;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/Rules/Item;)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 2251 | `.method public moveBagSlot(II)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3245 | `.method public dropBagSlotAmount(II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3312 | `.method private dropBagSlotOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `beginDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3323 | `.method private dropBagSlotOne(I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3330 | `.method private dropBagSlotOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `finishDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3403 | `.method public unequipSlot(I)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 386 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 392 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 412 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 428 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 437 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 442 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemStatusManager` | `transferSlot` | `(Ljava/lang/Object;ILjava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 445 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 447 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 584 | `.method public useSlot(I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8734 | `.method public dropAmount(II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8831 | `.method private dropOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `beginDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8872 | `.method private dropOne(I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8879 | `.method private dropOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `finishDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9532 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9558 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9563 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9568 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9686 | `.method refresh()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9695 | `.method refresh()V` | `invoke-static` | `HeroItemManagerBridge` | `sync` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 10863 | `.method unequip(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 33 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `CompanionBagTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 49 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 61 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `getInstanceIdIfExists` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 75 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 101 | `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 104 | `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 139 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 143 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 148 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 151 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `CompanionBagTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/CompanionBagTransferBridge.smali` | 158 | `.method public static cancel()V` | `invoke-static` | `CompanionBagTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerIdentitySeed.smali` | 21 | `.method public static seed(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerIdentitySeed.smali` | 49 | `.method public static seed(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/ContainerIdentitySeed.smali` | 54 | `.method public static seed(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 41 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ContainerItemIdentityTransfer` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 61 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 65 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 89 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ItemStatusManager` | `getRecordIfExists` | `(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 113 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 125 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 127 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 132 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 170 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 172 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 177 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 178 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ContainerItemIdentityTransfer` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 184 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 189 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 190 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ContainerItemIdentityTransfer` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 207 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 210 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` | `invoke-static` | `ContainerItemIdentityTransfer` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 224 | `.method public static cancel()V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali` | 225 | `.method public static cancel()V` | `invoke-static` | `ContainerItemIdentityTransfer` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali` | 21 | `.method private static bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali` | 44 | `.method private static bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali` | 48 | `.method private static bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali` | 89 | `.method public static bindMapContainer(Lnet/fdgames/GameEntities/Final/MapContainer;)V` | `invoke-static` | `ContainerOwnerBindingBridge` | `bindIfNeeded` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali` | 90 | `.method public static bindMapContainer(Lnet/fdgames/GameEntities/Final/MapContainer;)V` | `invoke-static` | `ContainerIdentitySeed` | `seed` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali` | 113 | `.method public static bindWorldContainer(Lnet/fdgames/GameWorld/WorldContainer;)V` | `invoke-static` | `ContainerOwnerBindingBridge` | `bindIfNeeded` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali` | 114 | `.method public static bindWorldContainer(Lnet/fdgames/GameWorld/WorldContainer;)V` | `invoke-static` | `ContainerIdentitySeed` | `seed` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 33 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ContainerToHeroTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 47 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 53 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ItemStatusManager` | `getRecordIfExists` | `(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 65 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 68 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 96 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 98 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 104 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 133 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 134 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` || `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 138 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 139 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ContainerToHeroTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 145 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 148 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 149 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ContainerToHeroTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 162 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 165 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 168 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ContainerToHeroTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 182 | `.method public static cancel()V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerToHeroTransferBridge.smali` | 183 | `.method public static cancel()V` | `invoke-static` | `ContainerToHeroTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/ContainerWindowDebugLog.smali` | 160 | `.method public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ContainerWindowDebugLog.smali` | 191 | `.method public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` | `invoke-static` | `ContainerWindowDebugLog` | `appendItems` | `(Ljava/lang/StringBuilder;Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;)V` |
| `smali/net/fdgames/mod/ContainerWindowDebugLog.smali` | 199 | `.method public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` | `invoke-static` | `ContainerWindowDebugLog` | `appendItems` | `(Ljava/lang/StringBuilder;Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;)V` |
| `smali/net/fdgames/mod/ContainerWindowDebugLog.smali` | 206 | `.method public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ContainerWindowDebugLog.smali` | 256 | `.method private static appendItems(Ljava/lang/StringBuilder;Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;)V` | `invoke-static` | `ItemStatusManager` | `getRecordIfExists` | `(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 41 | `.method public static beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `DropIdentityDiagnostic` | `reset` | `()V` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 52 | `.method public static beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `getInstanceIdIfExists` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 71 | `.method public static beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 116 | `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 124 | `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 127 | `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusManager` | `getInstanceIdIfExists` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 168 | `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 176 | `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 227 | `.method public static finishDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/DropIdentityDiagnostic.smali` | 230 | `.method public static finishDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `DropIdentityDiagnostic` | `reset` | `()V` |
| `smali/net/fdgames/mod/GameDebugLogger.smali` | 30 | `.method public static log(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 48 | `.method public static bindLoot(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `GroundLootBridge` | `ownerId` | `(Lnet/fdgames/GameEntities/Final/Loot;)Ljava/lang/String;` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 55 | `.method public static bindLoot(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 77 | `.method public static bindLevel(Lnet/fdgames/GameLevel/GameLevelData;)V` | `invoke-static` | `GroundLootBridge` | `bindLoot` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 78 | `.method public static bindLevel(Lnet/fdgames/GameLevel/GameLevelData;)V` | `invoke-static` | `GroundLootIdentitySeed` | `onLootBound` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 89 | `.method public static onLootDestroyed(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `GroundLootBridge` | `ownerId` | `(Lnet/fdgames/GameEntities/Final/Loot;)Ljava/lang/String;` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 95 | `.method public static onLootDestroyed(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemOwnerRegistry` | `unbindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 104 | `.method public static resetAll()V` | `invoke-static` | `ItemOwnerRegistry` | `clearOwnerType` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 115 | `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` | `invoke-static` | `GroundLootBridge` | `bindLoot` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 116 | `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` | `invoke-static` | `GroundLootBridge` | `bindLoot` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 164 | `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 175 | `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 181 | `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 186 | `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/GroundLootBridge.smali` | 207 | `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/GroundLootIdentitySeed.smali` | 31 | `.method public static onLootBound(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/GroundLootIdentitySeed.smali` | 36 | `.method public static onLootBound(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 34 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 35 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `GroundLootPickupBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 51 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 65 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 76 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 80 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 107 | `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 117 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 138 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 152 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 153 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 157 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 159 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 163 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 169 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 170 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 173 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `GroundLootPickupBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 183 | `.method public static cancel()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/GroundLootPickupBridge.smali` | 184 | `.method public static cancel()V` | `invoke-static` | `GroundLootPickupBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/HeroBackpackRemovalBridge.smali` | 19 | `.method public static beforeRemove(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/HeroBackpackRemovalBridge.smali` | 37 | `.method public static beforeRemove(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroBackpackRemovalBridge.smali` | 38 | `.method public static beforeRemove(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 123 | `.method private static findChanged(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;[IZ)I` | `invoke-static` | `HeroEquipmentItemBridge` | `currentSlot` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)I` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 153 | `.method public static onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 156 | `.method public static onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `HeroEquipmentItemBridge` | `findChanged` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;[IZ)I` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 160 | `.method public static onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `HeroItemManagerBridge` | `sheetIndexToSlotCode` | `(I)I` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 164 | `.method public static onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 167 | `.method public static onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 186 | `.method public static onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 189 | `.method public static onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `HeroEquipmentItemBridge` | `findChanged` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;[IZ)I` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 193 | `.method public static onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `HeroItemManagerBridge` | `sheetIndexToSlotCode` | `(I)I` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 197 | `.method public static onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 200 | `.method public static onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 232 | `.method public static beforeRemoveByItemId(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 311 | `.method public static beforeRemoveByItemId(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | 312 | `.method public static beforeRemoveByItemId(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 96 | `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 97 | `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 100 | `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditBag` | `(Lnet/fdgames/GameEntities/Helpers/Items;)V` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 101 | `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditEquipment` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 112 | `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 125 | `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `HeroItemManagerBridge` | `sheetIndexToSlotCode` | `(I)I` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 128 | `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/HeroItemManagerBridge.smali` | 150 | `.method public static syncCurrentHero(Lnet/fdgames/GameWorld/GameData;)V` | `invoke-static` | `HeroItemManagerBridge` | `sync` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 35 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 46 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 57 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 75 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 90 | `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 115 | `.method public static onCompanionNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 118 | `.method public static onCompanionNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 139 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 151 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 155 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 160 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 163 | `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/HeroToCompanionTransferBridge.smali` | 170 | `.method public static cancel()V` | `invoke-static` | `HeroToCompanionTransferBridge` | `reset` | `()V` |
| `smali/net/fdgames/mod/ItemManagerFlowDebug.smali` | 18 | `.method public static logSlot(Ljava/lang/String;Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusManager` | `getInstanceIdIfExists` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/ItemManagerFlowDebug.smali` | 27 | `.method public static logSlot(Ljava/lang/String;Ljava/lang/Object;II)V` | `invoke-static/range` | `ItemStatusDebugLog` | `logRecord` | `(Ljava/lang/String;Ljava/lang/Object;IIJ)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 49 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 82 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 126 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 161 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 201 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 222 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 242 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logStatusSnapshot` | `(Ljava/lang/String;Ljava/lang/Object;ILjava/lang/String;Lnet/fdgames/mod/ItemStatusManager$ItemStatus;)V` |
| `smali/net/fdgames/mod/ItemManagerLifecycleDiagnostic.smali` | 246 | `.method public static dump(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 80 | `.method public static synchronized capture()Lnet/fdgames/mod/ItemManagerPersistence$Data;` | `invoke-static` | `ItemStatusManager` | `shouldSkipInstanceId` | `(I)Z` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 88 | `.method public static synchronized capture()Lnet/fdgames/mod/ItemManagerPersistence$Data;` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 105 | `.method public static synchronized capture()Lnet/fdgames/mod/ItemManagerPersistence$Data;` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 119 | `.method public static synchronized capture()Lnet/fdgames/mod/ItemManagerPersistence$Data;` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 135 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 137 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 159 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemOwnerRegistry` | `getOwner` | `(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 186 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemStatusManager` | `shouldSkipInstanceId` | `(I)Z` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 231 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 239 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 246 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemManagerPersistence.smali` | 250 | `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 16 | `.method public static auditBag(Lnet/fdgames/GameEntities/Helpers/Items;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 24 | `.method public static auditBag(Lnet/fdgames/GameEntities/Helpers/Items;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 30 | `.method public static auditBag(Lnet/fdgames/GameEntities/Helpers/Items;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 41 | `.method public static auditEquipment(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 49 | `.method public static auditEquipment(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `sheetIndexToSlotCode` | `(I)I` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 53 | `.method public static auditEquipment(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 59 | `.method public static auditEquipment(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 147 | `.method private static auditSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusManager` | `getRecordIfExists` | `(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 168 | `.method private static auditSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusManager` | `isKnownItem` | `(I)Z` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 171 | `.method private static auditSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 174 | `.method private static auditSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusManager` | `isIdentityExcluded` | `(I)Z` |
| `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali` | 192 | `.method private static auditSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 30 | `.method public static synchronized probe(Ljava/lang/Object;)V` | `invoke-static` | `ItemManagerVerifyDiagnostic` | `probeOne` | `(Ljava/lang/String;Ljava/lang/ClassLoader;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 33 | `.method public static synchronized probe(Ljava/lang/Object;)V` | `invoke-static` | `ItemManagerVerifyDiagnostic` | `probeOne` | `(Ljava/lang/String;Ljava/lang/ClassLoader;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 36 | `.method public static synchronized probe(Ljava/lang/Object;)V` | `invoke-static` | `ItemManagerVerifyDiagnostic` | `probeOne` | `(Ljava/lang/String;Ljava/lang/ClassLoader;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 39 | `.method public static synchronized probe(Ljava/lang/Object;)V` | `invoke-static` | `ItemManagerVerifyDiagnostic` | `probeOne` | `(Ljava/lang/String;Ljava/lang/ClassLoader;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 42 | `.method public static synchronized probe(Ljava/lang/Object;)V` | `invoke-static` | `ItemManagerVerifyDiagnostic` | `probeOne` | `(Ljava/lang/String;Ljava/lang/ClassLoader;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 45 | `.method public static synchronized probe(Ljava/lang/Object;)V` | `invoke-static` | `ItemManagerVerifyDiagnostic` | `probeOne` | `(Ljava/lang/String;Ljava/lang/ClassLoader;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 76 | `.method private static probeOne(Ljava/lang/String;Ljava/lang/ClassLoader;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 97 | `.method private static probeOne(Ljava/lang/String;Ljava/lang/ClassLoader;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemManagerVerifyDiagnostic.smali` | 107 | `.method private static probeOne(Ljava/lang/String;Ljava/lang/ClassLoader;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemMutationTraceDebug.smali` | 66 | `.method public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigration.smali` | 24 | `.method public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V` | `invoke-static` | `ItemOwnerMigrationDiagnostic` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigration.smali` | 26 | `.method public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V` | `invoke-static` | `ItemOwnerMigrationDiagnostic` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigration.smali` | 41 | `.method public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V` | `invoke-static` | `ItemOwnerMigrationDiagnostic` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigration.smali` | 77 | `.method public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigration.smali` | 82 | `.method public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigration.smali` | 88 | `.method public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V` | `invoke-static` | `ItemOwnerMigrationDiagnostic` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigrationDiagnostic.smali` | 42 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemOwnerMigrationDiagnostic.smali` | 72 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 31 | `.method public static synchronized getOwner(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 75 | `.method public static synchronized bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 78 | `.method public static synchronized bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` | `invoke-static` | `ItemManagerVerifyDiagnostic` | `probe` | `(Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 79 | `.method public static synchronized bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` | `invoke-static` | `ItemOwnerRegistry` | `getOwner` | `(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 83 | `.method public static synchronized bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` | `invoke-static` | `ItemOwnerMigration` | `migrate` | `(Ljava/lang/Object;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 116 | `.method public static synchronized clearOwner(Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 141 | `.method public static synchronized clearOwner(Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusManager` | `clearOwner` | `(Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 148 | `.method public static synchronized clearOwner(Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 159 | `.method public static synchronized resetForNewGame()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 169 | `.method public static synchronized resetForNewGame()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 207 | `.method public static synchronized unbindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusManager` | `clearOwner` | `(Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | 258 | `.method public static synchronized clearOwnerType(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusManager` | `clearOwner` | `(Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/ItemStatusDebugLog.smali` | 50 | `.method public static logBoundary(Ljava/lang/String;II)V` | `invoke-static` | `ItemStatusDebugLog` | `write` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusDebugLog.smali` | 57 | `.method public static logRecord(Ljava/lang/String;Ljava/lang/Object;IIJ)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusDebugLog.smali` | 108 | `.method public static logRecord(Ljava/lang/String;Ljava/lang/Object;IIJ)V` | `invoke-static` | `ItemStatusDebugLog` | `write` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusDebugLog.smali` | 124 | `.method public static logRecordObject(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` | `invoke-static/range` | `ItemStatusDebugLog` | `logRecord` | `(Ljava/lang/String;Ljava/lang/Object;IIJ)V` |
| `smali/net/fdgames/mod/ItemStatusDebugLog.smali` | 135 | `.method public static logText(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `write` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusDebugLog.smali` | 165 | `.method public static logStatusSnapshot(Ljava/lang/String;Ljava/lang/Object;ILjava/lang/String;Lnet/fdgames/mod/ItemStatusManager$ItemStatus;)V` | `invoke-static` | `ItemStatusDebugLog` | `write` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusDebugLog.smali` | 232 | `.method private static write(Ljava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `getSessionFile` | `()Ljava/io/File;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 33 | `.method private static getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` | `invoke-static` | `ItemStatusManager` | `shouldSkipInstanceId` | `(I)Z` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 40 | `.method private static getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 69 | `.method private static getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 89 | `.method private static getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` | `invoke-static/range` | `ItemStatusDebugLog` | `logRecord` | `(Ljava/lang/String;Ljava/lang/Object;IIJ)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 96 | `.method private static getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 107 | `.method public static synchronized getInstanceIdIfExists(Ljava/lang/Object;II)J` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 122 | `.method public static synchronized getRecordIfExists(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 136 | `.method public static synchronized getRecordAtSlot(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 161 | `.method public static synchronized getInstanceId(Ljava/lang/Object;II)J` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 169 | `.method public static synchronized getInstanceId(Ljava/lang/Object;II)J` | `invoke-static/range` | `ItemStatusDebugLog` | `logRecord` | `(Ljava/lang/String;Ljava/lang/Object;IIJ)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 180 | `.method public static synchronized setStatus(Ljava/lang/Object;IILjava/lang/String;JJ)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 184 | `.method public static synchronized setStatus(Ljava/lang/Object;IILjava/lang/String;JJ)V` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 200 | `.method public static synchronized hasStatus(Ljava/lang/Object;IILjava/lang/String;)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 204 | `.method public static synchronized hasStatus(Ljava/lang/Object;IILjava/lang/String;)Z` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 218 | `.method public static synchronized isStatusActive(Ljava/lang/Object;IILjava/lang/String;J)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 222 | `.method public static synchronized isStatusActive(Ljava/lang/Object;IILjava/lang/String;J)Z` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 253 | `.method public static synchronized getStatusValue(Ljava/lang/Object;IILjava/lang/String;)J` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 258 | `.method public static synchronized getStatusValue(Ljava/lang/Object;IILjava/lang/String;)J` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 275 | `.method public static synchronized getStatusExpiry(Ljava/lang/Object;IILjava/lang/String;)J` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 280 | `.method public static synchronized getStatusExpiry(Ljava/lang/Object;IILjava/lang/String;)J` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 297 | `.method public static synchronized removeStatus(Ljava/lang/Object;IILjava/lang/String;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 301 | `.method public static synchronized removeStatus(Ljava/lang/Object;IILjava/lang/String;)V` | `invoke-static` | `ItemStatusManager` | `getRecord` | `(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 315 | `.method public static synchronized clearSlot(Ljava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 317 | `.method public static synchronized clearSlot(Ljava/lang/Object;I)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 334 | `.method public static synchronized clearSlot(Ljava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 346 | `.method public static synchronized clearOwner(Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 348 | `.method public static synchronized clearOwner(Ljava/lang/Object;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 362 | `.method public static synchronized swapSlots(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 364 | `.method public static synchronized swapSlots(Ljava/lang/Object;II)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 386 | `.method public static synchronized swapSlots(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 388 | `.method public static synchronized swapSlots(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 412 | `.method public static synchronized moveSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 414 | `.method public static synchronized moveSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 435 | `.method public static synchronized moveSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 441 | `.method public static synchronized moveSlot(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 455 | `.method public static synchronized transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 457 | `.method public static synchronized transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 459 | `.method public static synchronized transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 478 | `.method public static synchronized transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 498 | `.method public static synchronized transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 514 | `.method public static synchronized resetForNewGame()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 524 | `.method public static synchronized resetForNewGame()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 532 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 534 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 574 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 576 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 581 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 586 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 592 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 597 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 602 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 607 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 612 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 614 | `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 667 | `.method public static shouldSkipInstanceId(I)Z` | `invoke-static` | `ItemStatusManager` | `isKnownItem` | `(I)Z` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 670 | `.method public static shouldSkipInstanceId(I)Z` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/ItemStatusManager.smali` | 673 | `.method public static shouldSkipInstanceId(I)Z` | `invoke-static` | `ItemStatusManager` | `isIdentityExcluded` | `(I)Z` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 15 | `.method public static moveWithinOwner(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 17 | `.method public static moveWithinOwner(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 24 | `.method public static swapWithinOwner(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 26 | `.method public static swapWithinOwner(Ljava/lang/Object;II)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 33 | `.method public static transferToEmptySlot(Ljava/lang/Object;ILjava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 35 | `.method public static transferToEmptySlot(Ljava/lang/Object;ILjava/lang/Object;I)V` | `invoke-static` | `ItemStatusManager` | `transferSlot` | `(Ljava/lang/Object;ILjava/lang/Object;I)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 43 | `.method public static clearSlot(Ljava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 45 | `.method public static clearSlot(Ljava/lang/Object;I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/ItemTransferEngine.smali` | 52 | `.method public static getInstanceId(Ljava/lang/Object;II)J` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 21 | `.method private static ensureBoundItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 28 | `.method private static ensureBoundItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 45 | `.method public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `ItemOwnerRegistry` | `clearOwner` | `(Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 48 | `.method public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `ItemOwnerRegistry` | `clearOwner` | `(Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 70 | `.method public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 72 | `.method public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 76 | `.method public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 79 | `.method public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 90 | `.method private static bindFreshLostItems(Lnet/fdgames/GameEntities/Helpers/Items;Ljava/lang/String;)V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 96 | `.method private static bindFreshLostItems(Lnet/fdgames/GameEntities/Helpers/Items;Ljava/lang/String;)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 110 | `.method public static onLoseBackpackReady()V` | `invoke-static` | `LostInventoryIdentityBridge` | `bindFreshLostItems` | `(Lnet/fdgames/GameEntities/Helpers/Items;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 120 | `.method public static onLoseEquipmentReady()V` | `invoke-static` | `LostInventoryIdentityBridge` | `bindFreshLostItems` | `(Lnet/fdgames/GameEntities/Helpers/Items;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 132 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `LostInventoryIdentityTrace` | `dumpSlot` | `(Ljava/lang/String;Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 134 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `LostInventoryIdentityTrace` | `dumpSlot` | `(Ljava/lang/String;Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 140 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 149 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 155 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 164 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 168 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 171 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 173 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 189 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 199 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 206 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 209 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 215 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 218 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 225 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 228 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 234 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 237 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 244 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 247 | `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 268 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `LostInventoryIdentityTrace` | `dumpSlot` | `(Ljava/lang/String;Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 270 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `LostInventoryIdentityTrace` | `dumpSlot` | `(Ljava/lang/String;Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 276 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 285 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 289 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 295 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 311 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 321 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 328 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 331 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 337 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 340 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 344 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 347 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 356 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 359 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 365 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 368 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 373 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 376 | `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 395 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 398 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 410 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 420 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 433 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 443 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 458 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 459 | `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 485 | `.method public static beginRecover()V` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 487 | `.method public static beginRecover()V` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 490 | `.method public static beginRecover()V` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 495 | `.method public static beginRecover()V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 497 | `.method public static beginRecover()V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 502 | `.method public static beginRecover()V` | `invoke-static` | `LostInventoryIdentityBridge` | `ensureBoundItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 515 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `LostInventoryIdentityTrace` | `dumpSlot` | `(Ljava/lang/String;Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 517 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `LostInventoryIdentityTrace` | `dump` | `(Ljava/lang/String;Ljava/lang/Object;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 519 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 523 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 540 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 551 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 559 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 563 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 568 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 574 | `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 598 | `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 606 | `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 618 | `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 628 | `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 629 | `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 635 | `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 642 | `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` | `invoke-static` | `GroundLootBridge` | `onLootDestroyed` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 664 | `.method public static finishRecover()V` | `invoke-static` | `LostInventoryIdentityBridge` | `reconcileLostItems` | `(Lnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 676 | `.method public static finishRecover()V` | `invoke-static` | `ItemOwnerRegistry` | `unbindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 680 | `.method public static finishRecover()V` | `invoke-static` | `LostInventoryIdentityBridge` | `reconcileLostItems` | `(Lnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 692 | `.method public static finishRecover()V` | `invoke-static` | `ItemOwnerRegistry` | `unbindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 718 | `.method private static reconcileLostItems(Lnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 723 | `.method private static reconcileLostItems(Lnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 731 | `.method private static reconcileLostItems(Lnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/LostInventoryIdentityBridge.smali` | 739 | `.method private static reconcileLostItems(Lnet/fdgames/GameEntities/Helpers/Items;)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 21 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 66 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 72 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 75 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 85 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 88 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 101 | `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 109 | `.method public static dumpSlot(Ljava/lang/String;Ljava/lang/Object;I)V` | `invoke-static` | `ItemStatusManager` | `getRecordAtSlot` | `(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 112 | `.method public static dumpSlot(Ljava/lang/String;Ljava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logRecordObject` | `(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V` |
| `smali/net/fdgames/mod/LostInventoryIdentityTrace.smali` | 126 | `.method public static dumpSlot(Ljava/lang/String;Ljava/lang/Object;I)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/RewardItemIdentityBridge.smali` | 16 | `.method public static onRewardAdded(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/RewardItemIdentityBridge.smali` | 29 | `.method public static onRewardAdded(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/RewardItemIdentityBridge.smali` | 33 | `.method public static onRewardAdded(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/ShopSaleItemRecordBridge.smali` | 21 | `.method public static removeSoldItem(Lnet/fdgames/GameEntities/Helpers/Items;III)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/ShopSaleItemRecordBridge.smali` | 30 | `.method public static removeSoldItem(Lnet/fdgames/GameEntities/Helpers/Items;III)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/ShopSaleItemRecordBridge.smali` | 34 | `.method public static removeSoldItem(Lnet/fdgames/GameEntities/Helpers/Items;III)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 33 | `.method private static resetAll()V` | `invoke-static` | `TakeAllIdentityTransfer` | `resetItem` | `()V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 42 | `.method public static beginBulk(Lnet/fdgames/GameEntities/Helpers/Items;)V` | `invoke-static` | `TakeAllIdentityTransfer` | `resetAll` | `()V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 44 | `.method public static beginBulk(Lnet/fdgames/GameEntities/Helpers/Items;)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 70 | `.method public static beginBulk(Lnet/fdgames/GameEntities/Helpers/Items;)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 81 | `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `TakeAllIdentityTransfer` | `resetItem` | `()V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 87 | `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `isStackableItem` | `(I)Z` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 90 | `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `getRecordIfExists` | `(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 98 | `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemOwnerRegistry` | `resolveOwner` | `(Ljava/lang/Object;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 108 | `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 110 | `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusManager` | `getRecordIfExists` | `(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 120 | `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 141 | `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 151 | `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 178 | `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 200 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 201 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusManager` | `transferSlotIfMatches` | `(Ljava/lang/Object;IILjava/lang/Object;I)Z` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 205 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 206 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `TakeAllIdentityTransfer` | `resetItem` | `()V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 211 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 213 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 214 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `TakeAllIdentityTransfer` | `resetItem` | `()V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 219 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 220 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `TakeAllIdentityTransfer` | `resetItem` | `()V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 224 | `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` | `invoke-static` | `TakeAllIdentityTransfer` | `resetItem` | `()V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 234 | `.method public static endBulk()V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/mod/TakeAllIdentityTransfer.smali` | 236 | `.method public static endBulk()V` | `invoke-static` | `TakeAllIdentityTransfer` | `resetAll` | `()V` |
| `smali/net/fdgames/mod/WorldContainerDebugLog.smali` | 60 | `.method public static log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` | `invoke-static` | `ItemStatusManager` | `getInstanceIdIfExists` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/mod/WorldContainerDebugLog.smali` | 83 | `.method public static log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` | `invoke-static` | `ItemStatusDebugLog` | `logText` | `(Ljava/lang/String;)V` |


## 11. Прямые игровые и UI callsites (вне namespace mod)

Найдено **183** прямых вызовов в **17** игровых/UI caller-файлах. Ниже указаны все точки внедрения, сгруппированные по методу-источнику.

| Caller file | Line | Caller method | Exact opcode | Target | Target method | Signature |
|---|---:|---|---|---|---|---|
| `smali/e/a/d/e/h.smali` | 1613 | `.method private a(I)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 1622 | `.method private a(I)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/e/a/d/e/h.smali` | 1630 | `.method private a(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/e/a/d/e/h.smali` | 1669 | `.method private a(I)V` | `invoke-static` | `ShopSaleItemRecordBridge` | `removeSoldItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;III)V` |
| `smali/e/a/d/e/h.smali` | 1685 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V` |
| `smali/e/a/d/e/h.smali` | 1686 | `.method private a(I)V` | `invoke-static` | `ContainerItemIdentityTransfer` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V` |
| `smali/e/a/d/e/h.smali` | 1696 | `.method private a(I)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 1706 | `.method private a(I)V` | `invoke-static` | `ContainerItemIdentityTransfer` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;I)Z` |
| `smali/e/a/d/e/h.smali` | 1711 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;I)V` |
| `smali/e/a/d/e/h.smali` | 1715 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 1719 | `.method private a(I)V` | `invoke-static` | `ContainerItemIdentityTransfer` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 1720 | `.method private a(I)V` | `invoke-static` | `HeroToCompanionTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 1734 | `.method private a(I)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 2573 | `.method private t()V` | `invoke-static` | `DropIdentityDiagnostic` | `beginDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 2602 | `.method private t()V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/e/a/d/e/h.smali` | 2605 | `.method private t()V` | `invoke-static` | `DropIdentityDiagnostic` | `finishDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4223 | `.method public a()V` | `invoke-static` | `GroundLootPickupBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4224 | `.method public a()V` | `invoke-static` | `CompanionBagTransferBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4226 | `.method public a()V` | `invoke-static` | `ContainerToHeroTransferBridge` | `begin` | `(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z` |
| `smali/e/a/d/e/h.smali` | 4235 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4246 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4250 | `.method public a()V` | `invoke-static` | `ContainerToHeroTransferBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` |
| `smali/e/a/d/e/h.smali` | 4263 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4266 | `.method public a()V` | `invoke-static` | `CompanionBagTransferBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4273 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4275 | `.method public a()V` | `invoke-static` | `GroundLootPickupBridge` | `finish` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/e/a/d/e/h.smali` | 4282 | `.method public a()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4291 | `.method public a()V` | `invoke-static` | `ContainerToHeroTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 4292 | `.method public a()V` | `invoke-static` | `GroundLootPickupBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 4293 | `.method public a()V` | `invoke-static` | `CompanionBagTransferBridge` | `cancel` | `()V` |
| `smali/e/a/d/e/h.smali` | 4388 | `.method public a(ILnet/fdgames/GameEntities/Helpers/Lootable;Lnet/fdgames/GameEntities/Character;)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 4397 | `.method public a(ILnet/fdgames/GameEntities/Helpers/Lootable;Lnet/fdgames/GameEntities/Character;)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/e/a/d/e/h.smali` | 7767 | `.method public c()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 8590 | `.method public k()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 8607 | `.method public k()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/h.smali` | 8915 | `.method public l()V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/e/a/d/e/i.smali` | 133 | `.method public touchDown(Lcom/badlogic/gdx/scenes/scene2d/InputEvent;FFII)Z` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/e/a/d/e/i.smali` | 236 | `.method public touchDown(Lcom/badlogic/gdx/scenes/scene2d/InputEvent;FFII)Z` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 201 | `.method public a(I)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `snapshot` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 366 | `.method public a(I)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `onEquip` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 397 | `.method public a(IZ)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `snapshot` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 589 | `.method public a(IZ)Z` | `invoke-static` | `HeroEquipmentItemBridge` | `onUnequip` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 891 | `.method public e(I)V` | `invoke-static` | `HeroBackpackRemovalBridge` | `beforeRemove` | `(Lnet/fdgames/GameEntities/Helpers/Items;I)V` |
| `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` | 900 | `.method public e(I)V` | `invoke-static` | `HeroEquipmentItemBridge` | `beforeRemoveByItemId` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V` |
| `smali/net/fdgames/GameEntities/Final/Loot.smali` | 120 | `.method public constructor <init>(IILjava/util/ArrayList;)V` | `invoke-static` | `GroundLootBridge` | `mergeSlot` | `(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z` |
| `smali/net/fdgames/GameEntities/Final/MapContainer.smali` | 266 | `.method public h()Lnet/fdgames/GameEntities/Helpers/Items;` | `invoke-static` | `ContainerOwnerBindingBridge` | `bindMapContainer` | `(Lnet/fdgames/GameEntities/Final/MapContainer;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1203 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseBegin` | `(Lnet/fdgames/GameEntities/Final/Player;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1216 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseBackpackReady` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1257 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyBackpackSlot` | `(IIILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1284 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseEquipmentReady` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1299 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1314 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1329 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1344 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1359 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1374 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1389 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1404 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1419 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1434 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1449 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1464 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `copyEquipmentSlot` | `(IILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1484 | `.method public F0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `onLoseCopied` | `(Lnet/fdgames/GameEntities/Final/Player;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1640 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `beginRecover` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1686 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverAdd` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1702 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverOverflow` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1757 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverAdd` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1773 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `recoverOverflow` | `(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 1826 | `.method public J0()V` | `invoke-static` | `LostInventoryIdentityBridge` | `finishRecover` | `()V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7205 | `.method public y0()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7208 | `.method public y0()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7209 | `.method public y0()V` | `invoke-static` | `ItemStatusManager` | `clearOwner` | `(Ljava/lang/Object;)V` |
| `smali/net/fdgames/GameEntities/Final/Player.smali` | 7250 | `.method public y0()V` | `invoke-static` | `HeroItemManagerBridge` | `sync` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 65 | `.method public a()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 95 | `.method public a(II)Z` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 99 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 143 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 180 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 182 | `.method public a(II)Z` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 208 | `.method public a(II)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 210 | `.method public a(II)Z` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 211 | `.method public a(II)Z` | `invoke-static` | `GroundLootPickupBridge` | `onBackpackNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 212 | `.method public a(II)Z` | `invoke-static` | `CompanionBagTransferBridge` | `onBackpackNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 213 | `.method public a(II)Z` | `invoke-static` | `HeroToCompanionTransferBridge` | `onCompanionNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 214 | `.method public a(II)Z` | `invoke-static` | `TakeAllIdentityTransfer` | `onBackpackNewSlot` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 223 | `.method public a(Ljava/util/ArrayList;)Z` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 228 | `.method public a(Ljava/util/ArrayList;)Z` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 362 | `.method public b(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 365 | `.method public b(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 495 | `.method public c(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 498 | `.method public c(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 649 | `.method public ekPurge()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 655 | `.method public ekPurge()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 679 | `.method public ekPurge()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 680 | `.method public ekPurge()V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 876 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `beginBulk` | `(Lnet/fdgames/GameEntities/Helpers/Items;)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 911 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `beginItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 931 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `beginItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 943 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `finishItem` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)Z` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 965 | `.method public h()V` | `invoke-static` | `TakeAllIdentityTransfer` | `endBulk` | `()V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1021 | `.method public i(I)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1025 | `.method public i(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1047 | `.method public i(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1106 | `.method public j(I)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1110 | `.method public j(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1126 | `.method public j(I)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1219 | `.method public swapSlots(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1222 | `.method public swapSlots(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1246 | `.method public moveSlot(II)V` | `invoke-static` | `ItemMutationTraceDebug` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/Items.smali` | 1249 | `.method public moveSlot(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameEntities/Helpers/NPCBagLootable.smali` | 32 | `.method public constructor <init>(Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/GameEntities/Helpers/NPCBagLootable.smali` | 33 | `.method public constructor <init>(Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ContainerIdentitySeed` | `seed` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 348 | `.method public static C()V` | `invoke-static` | `GroundLootBridge` | `resetAll` | `()V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 461 | `.method public static E()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 463 | `.method public static E()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 471 | `.method public static E()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 484 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `GroundLootBridge` | `bindLoot` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 485 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `TakeAllIdentityTransfer` | `onGroundLootCreated` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 487 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `DropIdentityDiagnostic` | `onGroundLootCreated` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 490 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `GroundLootIdentitySeed` | `onLootBound` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` || `smali/net/fdgames/GameLevel/GameLevelData.smali` | 495 | `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V` | `invoke-static` | `ContainerWindowDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 786 | `.method public static a(Lnet/fdgames/GameLevel/GameLevelData;)V` | `invoke-static` | `GroundLootBridge` | `bindLevel` | `(Lnet/fdgames/GameLevel/GameLevelData;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 1314 | `.method public static y()Ljava/util/ArrayList;` | `invoke-static` | `GroundLootBridge` | `onLootDestroyed` | `(Lnet/fdgames/GameEntities/Final/Loot;)V` |
| `smali/net/fdgames/GameLevel/GameLevelData.smali` | 3112 | `.method public k()V` | `invoke-static` | `GroundLootBridge` | `resetAll` | `()V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 319 | `.method public static N()V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 321 | `.method public static N()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 334 | `.method public static N()V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1226 | `.method public a(Lnet/fdgames/Rules/PlayerCreation;I)V` | `invoke-static` | `ItemStatusManager` | `resetForNewGame` | `()V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1227 | `.method public a(Lnet/fdgames/Rules/PlayerCreation;I)V` | `invoke-static` | `ItemOwnerRegistry` | `resetForNewGame` | `()V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1284 | `.method public a(Lnet/fdgames/Rules/PlayerCreation;I)V` | `invoke-static` | `HeroItemManagerBridge` | `syncCurrentHero` | `(Lnet/fdgames/GameWorld/GameData;)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1678 | `.method public d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1693 | `.method public d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/GameData.smali` | 1739 | `.method public d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 101 | `.method public b(I)Z` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 109 | `.method public b(I)Z` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 185 | `.method public getItem(I)I` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 216 | `.method public h()Lnet/fdgames/GameEntities/Helpers/Items;` | `invoke-static` | `ContainerOwnerBindingBridge` | `bindWorldContainer` | `(Lnet/fdgames/GameWorld/WorldContainer;)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 280 | `.method public removeItem(I)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/GameWorld/WorldContainer.smali` | 290 | `.method public removeItem(I)V` | `invoke-static` | `WorldContainerDebugLog` | `log` | `(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 132 | `.method public static a(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 134 | `.method public static a(II)V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 664 | `.method public static a(II)V` | `invoke-static` | `ItemManagerPersistence` | `restore` | `(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 667 | `.method public static a(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 669 | `.method public static a(II)V` | `invoke-static` | `ItemManagerLifecycleDiagnostic` | `dump` | `(Ljava/lang/String;)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 2083 | `.method public static d(II)V` | `invoke-static` | `ItemManagerPersistence` | `capture` | `()Lnet/fdgames/mod/ItemManagerPersistence$Data;` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 2104 | `.method public static d(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Helpers/Serializer.smali` | 2158 | `.method public static d(II)V` | `invoke-static` | `ItemStatusDebugLog` | `logBoundary` | `(Ljava/lang/String;II)V` |
| `smali/net/fdgames/Rules/Reward.smali` | 100 | `.method public b()V` | `invoke-static` | `RewardItemIdentityBridge` | `onRewardAdded` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/CompanionConsumableBridge.smali` | 90 | `.method public static useBagSlot(Lnet/fdgames/GameEntities/Final/NPC;I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 604 | `.method private makeSlot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;IF)Lcom/badlogic/gdx/scenes/scene2d/ui/Table;` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 717 | `.method private buildSlots(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 720 | `.method private buildSlots(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditEquipment` | `(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 1652 | `.method private buildBag(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 1655 | `.method private buildBag(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemManagerPhysicalAudit` | `auditBag` | `(Lnet/fdgames/GameEntities/Helpers/Items;)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 1836 | `.method private buildBag(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V` | `invoke-static` | `ItemStatusManager` | `getInstanceId` | `(Ljava/lang/Object;II)J` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 2081 | `.method private equipItem(Lnet/fdgames/GameEntities/Final/NPC;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/Rules/Item;)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 2167 | `.method private useOnCompanion(Lnet/fdgames/GameEntities/Final/NPC;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/Rules/Item;)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 2251 | `.method public moveBagSlot(II)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3245 | `.method public dropBagSlotAmount(II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3312 | `.method private dropBagSlotOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `beginDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3323 | `.method private dropBagSlotOne(I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3330 | `.method private dropBagSlotOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `finishDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | 3403 | `.method public unequipSlot(I)V` | `invoke-static` | `ItemStatusManager` | `swapSlots` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 386 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 392 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 412 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 428 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 437 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 442 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemStatusManager` | `transferSlot` | `(Ljava/lang/Object;ILjava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 445 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 447 | `.method public transferSlot(IZ)V` | `invoke-static` | `ItemManagerFlowDebug` | `logSlot` | `(Ljava/lang/String;Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` | 584 | `.method public useSlot(I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8734 | `.method public dropAmount(II)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8831 | `.method private dropOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `beginDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8872 | `.method private dropOne(I)V` | `invoke-static` | `ItemStatusManager` | `clearSlot` | `(Ljava/lang/Object;I)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 8879 | `.method private dropOne(I)V` | `invoke-static` | `DropIdentityDiagnostic` | `finishDrop` | `(Lnet/fdgames/GameEntities/Helpers/Items;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9532 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9558 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9563 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9568 | `.method moveInPack(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9686 | `.method refresh()V` | `invoke-static` | `ItemOwnerRegistry` | `bindItems` | `(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 9695 | `.method refresh()V` | `invoke-static` | `HeroItemManagerBridge` | `sync` | `(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` | 10863 | `.method unequip(II)V` | `invoke-static` | `ItemStatusManager` | `moveSlot` | `(Ljava/lang/Object;II)V` |


## 28. Полный каталог методов ItemManager

Каталог построен по реконструированному overlay: загруженный Smali v3 плюс применённый пользователем `GameData_VerifyError_fix_v2_helper.zip`. Включены 33 верхнеуровневых класса и 6 вложенных классов данных/токенов. Всего 39 классов и 172 метода/конструктора.

### `CompanionBagTransferBridge` (6 methods)
- L11–15: `.method private constructor <init>()V`
- L17–28: `.method private static reset()V`
- L31–79: `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L82–108: `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L111–154: `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L156–160: `.method public static cancel()V`

### `ContainerIdentitySeed` (2 methods)
- L7–11: `.method private constructor <init>()V`
- L13–63: `.method public static seed(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`

### `ContainerItemIdentityTransfer` (5 methods)
- L13–17: `.method private constructor <init>()V`
- L19–31: `.method private static reset()V`
- L38–136: `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V`
- L141–217: `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z`
- L219–228: `.method public static cancel()V`

### `ContainerOwnerBindingBridge` (4 methods)
- L5–9: `.method private constructor <init>()V`
- L14–53: `.method private static bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- L55–94: `.method public static bindMapContainer(Lnet/fdgames/GameEntities/Final/MapContainer;)V`
- L96–118: `.method public static bindWorldContainer(Lnet/fdgames/GameWorld/WorldContainer;)V`

### `ContainerToHeroTransferBridge` (5 methods)
- L11–15: `.method private constructor <init>()V`
- L17–28: `.method private static reset()V`
- L31–111: `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z`
- L113–175: `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z`
- L177–186: `.method public static cancel()V`

### `ContainerWindowDebugLog` (3 methods)
- L5–9: `.method private constructor <init>()V`
- L13–210: `.method public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`
- L212–331: `.method private static appendItems(Ljava/lang/StringBuilder;Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;)V`

### `DropIdentityDiagnostic` (5 methods)
- L13–17: `.method private constructor <init>()V`
- L19–34: `.method private static reset()V`
- L38–73: `.method public static beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L76–180: `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V`
- L183–234: `.method public static finishDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`

### `GroundLootBridge` (7 methods)
- L5–9: `.method private constructor <init>()V`
- L12–42: `.method private static ownerId(Lnet/fdgames/GameEntities/Final/Loot;)Ljava/lang/String;`
- L44–59: `.method public static bindLoot(Lnet/fdgames/GameEntities/Final/Loot;)V`
- L61–83: `.method public static bindLevel(Lnet/fdgames/GameLevel/GameLevelData;)V`
- L85–99: `.method public static onLootDestroyed(Lnet/fdgames/GameEntities/Final/Loot;)V`
- L101–106: `.method public static resetAll()V`
- L109–213: `.method public static mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z`

### `GroundLootCapacityGuard` (1 methods)
- L5–81: `.method public static canDropAtPlayer()Z`

### `GroundLootIdentitySeed` (2 methods)
- L7–11: `.method private constructor <init>()V`
- L13–45: `.method public static onLootBound(Lnet/fdgames/GameEntities/Final/Loot;)V`

### `GroundLootPickupBridge` (6 methods)
- L11–15: `.method private constructor <init>()V`
- L17–28: `.method private static reset()V`
- L31–83: `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L86–111: `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L114–177: `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L179–186: `.method public static cancel()V`

### `HeroBackpackRemovalBridge` (2 methods)
- L5–9: `.method private constructor <init>()V`
- L13–47: `.method public static beforeRemove(Lnet/fdgames/GameEntities/Helpers/Items;I)V`

### `HeroEquipmentItemBridge` (7 methods)
- L5–9: `.method private constructor <init>()V`
- L12–53: `.method public static snapshot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I`
- L55–111: `.method private static currentSlot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)I`
- L115–138: `.method private static findChanged(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;[IZ)I`
- L142–171: `.method public static onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V`
- L175–204: `.method public static onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V`
- L206–316: `.method public static beforeRemoveByItemId(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V`

### `HeroItemManagerBridge` (4 methods)
- L5–9: `.method private constructor <init>()V`
- L14–85: `.method public static sheetIndexToSlotCode(I)I`
- L87–135: `.method public static sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V`
- L137–154: `.method public static syncCurrentHero(Lnet/fdgames/GameWorld/GameData;)V`

### `HeroToCompanionTransferBridge` (6 methods)
- L12–16: `.method private constructor <init>()V`
- L18–30: `.method private static reset()V`
- L33–94: `.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V`
- L98–122: `.method public static onCompanionNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L125–166: `.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V`
- L168–172: `.method public static cancel()V`

### `ItemManagerFlowDebug` (2 methods)
- L5–9: `.method private constructor <init>()V`
- L13–31: `.method public static logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`

### `ItemManagerLifecycleDiagnostic` (2 methods)
- L5–9: `.method private constructor <init>()V`
- L11–248: `.method public static dump(Ljava/lang/String;)V`

### `ItemManagerPersistence` (3 methods)
- L5–9: `.method private constructor <init>()V`
- L13–121: `.method public static synchronized capture()Lnet/fdgames/mod/ItemManagerPersistence$Data;`
- L124–252: `.method public static synchronized restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V`

### `ItemManagerPhysicalAudit` (5 methods)
- L5–9: `.method private constructor <init>()V`
- L12–33: `.method public static auditBag(Lnet/fdgames/GameEntities/Helpers/Items;)V`
- L36–62: `.method public static auditEquipment(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V`
- L66–143: `.method private static sheetIndexToSlotCode(I)I`
- L145–194: `.method private static auditSlot(Ljava/lang/Object;II)V`

### `ItemManagerVerifyDiagnostic` (3 methods)
- L7–11: `.method private constructor <init>()V`
- L15–49: `.method public static synchronized probe(Ljava/lang/Object;)V`
- L51–113: `.method private static probeOne(Ljava/lang/String;Ljava/lang/ClassLoader;)V`

### `ItemMutationTraceDebug` (2 methods)
- L5–9: `.method private constructor <init>()V`
- L12–76: `.method public static log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`

### `ItemOwnerMigration` (2 methods)
- L8–12: `.method private constructor <init>()V`
- L14–92: `.method public static synchronized migrate(Ljava/lang/Object;Ljava/lang/Object;)V`

### `ItemOwnerMigrationDiagnostic` (2 methods)
- L5–9: `.method private constructor <init>()V`
- L12–77: `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V`

### `ItemOwnerRegistry` (9 methods)
- L8–18: `.method static constructor <clinit>()V`
- L20–25: `.method private constructor <init>()V`
- L27–68: `.method public static synchronized getOwner(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`
- L71–91: `.method public static synchronized bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`
- L93–109: `.method public static synchronized resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;`
- L111–152: `.method public static synchronized clearOwner(Ljava/lang/String;Ljava/lang/String;)V`
- L154–171: `.method public static synchronized resetForNewGame()V`
- L174–226: `.method public static synchronized unbindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- L228–293: `.method public static synchronized clearOwnerType(Ljava/lang/String;)V`

### `ItemStatusDebugLog` (10 methods)
- L8–13: `.method static constructor <clinit>()V`
- L15–19: `.method public static setEnabled(Z)V`
- L21–25: `.method private constructor <init>()V`
- L27–52: `.method public static logBoundary(Ljava/lang/String;II)V`
- L54–110: `.method public static logRecord(Ljava/lang/String;Ljava/lang/Object;IIJ)V`
- L114–128: `.method public static logRecordObject(Ljava/lang/String;Ljava/lang/Object;ILnet/fdgames/mod/ItemStatusManager$ItemRecord;)V`
- L133–137: `.method public static logText(Ljava/lang/String;)V`
- L139–168: `.method public static logStatusSnapshot(Ljava/lang/String;Ljava/lang/Object;ILjava/lang/String;Lnet/fdgames/mod/ItemStatusManager$ItemStatus;)V`
- L170–212: `.method private static getSessionFile()Ljava/io/File;`
- L216–262: `.method private static write(Ljava/lang/String;)V`

### `ItemStatusManager` (24 methods)
- L8–17: `.method static constructor <clinit>()V`
- L19–23: `.method private constructor <init>()V`
- L25–101: `.method private static getRecord(Ljava/lang/Object;IIZ)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- L103–116: `.method public static synchronized getInstanceIdIfExists(Ljava/lang/Object;II)J`
- L118–125: `.method public static synchronized getRecordIfExists(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- L132–156: `.method public static synchronized getRecordAtSlot(Ljava/lang/Object;I)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;`
- L157–175: `.method public static synchronized getInstanceId(Ljava/lang/Object;II)J`
- L177–195: `.method public static synchronized setStatus(Ljava/lang/Object;IILjava/lang/String;JJ)V`
- L197–213: `.method public static synchronized hasStatus(Ljava/lang/Object;IILjava/lang/String;)Z`
- L215–248: `.method public static synchronized isStatusActive(Ljava/lang/Object;IILjava/lang/String;J)Z`
- L250–270: `.method public static synchronized getStatusValue(Ljava/lang/Object;IILjava/lang/String;)J`
- L272–292: `.method public static synchronized getStatusExpiry(Ljava/lang/Object;IILjava/lang/String;)J`
- L294–309: `.method public static synchronized removeStatus(Ljava/lang/Object;IILjava/lang/String;)V`
- L311–340: `.method public static synchronized clearSlot(Ljava/lang/Object;I)V`
- L342–357: `.method public static synchronized clearOwner(Ljava/lang/Object;)V`
- L359–407: `.method public static synchronized swapSlots(Ljava/lang/Object;II)V`
- L409–450: `.method public static synchronized moveSlot(Ljava/lang/Object;II)V`
- L452–507: `.method public static synchronized transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V`
- L509–526: `.method public static synchronized resetForNewGame()V`
- L529–619: `.method public static synchronized transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z`
- L622–630: `.method public static isStackableItem(I)Z`
- L634–648: `.method public static isIdentityExcluded(I)Z`
- L651–662: `.method public static isKnownItem(I)Z`
- L665–680: `.method public static shouldSkipInstanceId(I)Z`

### `ItemTransferEngine` (6 methods)
- L5–10: `.method private constructor <init>()V`
- L12–19: `.method public static moveWithinOwner(Ljava/lang/Object;II)V`
- L21–28: `.method public static swapWithinOwner(Ljava/lang/Object;II)V`
- L30–37: `.method public static transferToEmptySlot(Ljava/lang/Object;ILjava/lang/Object;I)V`
- L39–47: `.method public static clearSlot(Ljava/lang/Object;I)V`
- L49–55: `.method public static getInstanceId(Ljava/lang/Object;II)J`

### `LostInventoryIdentityBridge` (14 methods)
- L9–13: `.method private constructor <init>()V`
- L18–30: `.method private static ensureBoundItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`
- L34–84: `.method public static onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V`
- L86–102: `.method private static bindFreshLostItems(Lnet/fdgames/GameEntities/Helpers/Items;Ljava/lang/String;)V`
- L104–112: `.method public static onLoseBackpackReady()V`
- L114–122: `.method public static onLoseEquipmentReady()V`
- L126–257: `.method public static copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z`
- L261–386: `.method public static copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`
- L390–466: `.method public static onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V`
- L468–506: `.method public static beginRecover()V`
- L511–590: `.method public static recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z`
- L595–652: `.method public static recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V`
- L657–699: `.method public static finishRecover()V`
- L704–761: `.method private static reconcileLostItems(Lnet/fdgames/GameEntities/Helpers/Items;)Z`

### `LostInventoryIdentityTrace` (3 methods)
- L4–8: `.method private constructor <init>()V`
- L11–105: `.method public static dump(Ljava/lang/String;Ljava/lang/Object;)V`
- L107–128: `.method public static dumpSlot(Ljava/lang/String;Ljava/lang/Object;I)V`

### `RewardItemIdentityBridge` (1 methods)
- L8–38: `.method public static onRewardAdded(Lnet/fdgames/GameEntities/Helpers/Items;II)V`

### `ShopSaleItemRecordBridge` (2 methods)
- L5–10: `.method private constructor <init>()V`
- L16–40: `.method public static removeSoldItem(Lnet/fdgames/GameEntities/Helpers/Items;III)V`

### `TakeAllIdentityTransfer` (9 methods)
- L13–17: `.method private constructor <init>()V`
- L19–29: `.method private static resetItem()V`
- L31–38: `.method private static resetAll()V`
- L40–73: `.method public static beginBulk(Lnet/fdgames/GameEntities/Helpers/Items;)V`
- L75–123: `.method public static beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L125–154: `.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- L156–181: `.method public static onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V`
- L183–227: `.method public static finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z`
- L229–238: `.method public static endBulk()V`

### `WorldContainerDebugLog` (2 methods)
- L5–9: `.method private constructor <init>()V`
- L12–85: `.method public static log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`

### `ItemManagerPersistence$Data` (1 method)
- L17–26: `.method public constructor <init>()V`

### `ItemManagerPersistence$OwnerData` (1 method)
- L17–24: `.method public constructor <init>()V`

### `ItemManagerPersistence$RecordData` (1 method)
- L19–23: `.method public constructor <init>()V`

### `ItemOwnerRegistry$OwnerToken` (1 method)
- L8–15: `.method public constructor <init>(Ljava/lang/String;Ljava/lang/String;)V`

### `ItemStatusManager$ItemRecord` (1 method)
- L9–19: `.method public constructor <init>(IJ)V`

### `ItemStatusManager$ItemStatus` (1 method)
- L8–15: `.method public constructor <init>(JJ)V`


## 29. Группированный реестр вызовов из игрового кода

В таблице §11 сохранён полный построчный перечень с точным opcode. Здесь указаны затронутые игровые методы.

### `smali/e/a/d/e/h.smali` (36 calls)
- `.method private a(I)V`: `L1613 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L1622 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`, `L1630 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L1669 invoke-static ShopSaleItemRecordBridge->removeSoldItem(Lnet/fdgames/GameEntities/Helpers/Items;III)V`, `L1685 invoke-static HeroToCompanionTransferBridge->begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V`, `L1686 invoke-static ContainerItemIdentityTransfer->begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;)V`, `L1696 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L1706 invoke-static ContainerItemIdentityTransfer->finish(Lnet/fdgames/GameEntities/Helpers/Items;I)Z`, `L1711 invoke-static HeroToCompanionTransferBridge->finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V`, `L1715 invoke-static HeroToCompanionTransferBridge->cancel()V`, `L1719 invoke-static ContainerItemIdentityTransfer->cancel()V`, `L1720 invoke-static HeroToCompanionTransferBridge->cancel()V`, `L1734 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`
- `.method private t()V`: `L2573 invoke-static DropIdentityDiagnostic->beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L2602 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`, `L2605 invoke-static DropIdentityDiagnostic->finishDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `.method public a()V`: `L4223 invoke-static GroundLootPickupBridge->begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L4224 invoke-static CompanionBagTransferBridge->begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L4226 invoke-static ContainerToHeroTransferBridge->begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z`, `L4235 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L4246 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L4250 invoke-static ContainerToHeroTransferBridge->finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z`, `L4263 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L4266 invoke-static CompanionBagTransferBridge->finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L4273 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L4275 invoke-static GroundLootPickupBridge->finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L4282 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L4291 invoke-static ContainerToHeroTransferBridge->cancel()V`, `L4292 invoke-static GroundLootPickupBridge->cancel()V`, `L4293 invoke-static CompanionBagTransferBridge->cancel()V`
- `.method public a(ILnet/fdgames/GameEntities/Helpers/Lootable;Lnet/fdgames/GameEntities/Character;)V`: `L4388 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L4397 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`
- `.method public c()V`: `L7767 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`
- `.method public k()V`: `L8590 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`, `L8607 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`
- `.method public l()V`: `L8915 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`

### `smali/e/a/d/e/i.smali` (2 calls)
- `.method public touchDown(Lcom/badlogic/gdx/scenes/scene2d/InputEvent;FFII)Z`: `L133 invoke-static ItemStatusManager->moveSlot(Ljava/lang/Object;II)V`, `L236 invoke-static ItemStatusManager->moveSlot(Ljava/lang/Object;II)V`

### `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali` (6 calls)
- `.method public a(I)Z`: `L201 invoke-static HeroEquipmentItemBridge->snapshot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I`, `L366 invoke-static HeroEquipmentItemBridge->onEquip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V`
- `.method public a(IZ)Z`: `L397 invoke-static HeroEquipmentItemBridge->snapshot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;)[I`, `L589 invoke-static HeroEquipmentItemBridge->onUnequip(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I[I)V`
- `.method public e(I)V`: `L891 invoke-static HeroBackpackRemovalBridge->beforeRemove(Lnet/fdgames/GameEntities/Helpers/Items;I)V`, `L900 invoke-static HeroEquipmentItemBridge->beforeRemoveByItemId(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;I)V`

### `smali/net/fdgames/GameEntities/Final/Loot.smali` (1 calls)
- `.method public constructor <init>(IILjava/util/ArrayList;)V`: `L120 invoke-static GroundLootBridge->mergeSlot(Lnet/fdgames/GameEntities/Final/Loot;Lnet/fdgames/GameEntities/Final/Loot;I)Z`

### `smali/net/fdgames/GameEntities/Final/MapContainer.smali` (1 calls)
- `.method public h()Lnet/fdgames/GameEntities/Helpers/Items;`: `L266 invoke-static ContainerOwnerBindingBridge->bindMapContainer(Lnet/fdgames/GameEntities/Final/MapContainer;)V`

### `smali/net/fdgames/GameEntities/Final/Player.smali` (27 calls)
- `.method public F0()V`: `L1203 invoke-static LostInventoryIdentityBridge->onLoseBegin(Lnet/fdgames/GameEntities/Final/Player;)V`, `L1216 invoke-static LostInventoryIdentityBridge->onLoseBackpackReady()V`, `L1257 invoke-static LostInventoryIdentityBridge->copyBackpackSlot(IIILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1284 invoke-static LostInventoryIdentityBridge->onLoseEquipmentReady()V`, `L1299 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1314 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1329 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1344 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1359 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1374 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1389 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1404 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1419 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1434 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1449 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1464 invoke-static LostInventoryIdentityBridge->copyEquipmentSlot(IILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1484 invoke-static LostInventoryIdentityBridge->onLoseCopied(Lnet/fdgames/GameEntities/Final/Player;)V`
- `.method public J0()V`: `L1640 invoke-static LostInventoryIdentityBridge->beginRecover()V`, `L1686 invoke-static LostInventoryIdentityBridge->recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1702 invoke-static LostInventoryIdentityBridge->recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V`, `L1757 invoke-static LostInventoryIdentityBridge->recoverAdd(Lnet/fdgames/GameEntities/Helpers/Items;IIILnet/fdgames/GameEntities/Helpers/Items;)Z`, `L1773 invoke-static LostInventoryIdentityBridge->recoverOverflow(Lnet/fdgames/GameEntities/Helpers/Items;IIII)V`, `L1826 invoke-static LostInventoryIdentityBridge->finishRecover()V`
- `.method public y0()V`: `L7205 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L7208 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L7209 invoke-static ItemStatusManager->clearOwner(Ljava/lang/Object;)V`, `L7250 invoke-static HeroItemManagerBridge->sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V`

### `smali/net/fdgames/GameEntities/Helpers/Items.smali` (37 calls)
- `.method public a()V`: `L65 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`
- `.method public a(II)Z`: `L95 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L99 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L143 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L180 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L182 invoke-static ItemManagerFlowDebug->logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`, `L208 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L210 invoke-static ItemManagerFlowDebug->logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`, `L211 invoke-static GroundLootPickupBridge->onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L212 invoke-static CompanionBagTransferBridge->onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L213 invoke-static HeroToCompanionTransferBridge->onCompanionNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L214 invoke-static TakeAllIdentityTransfer->onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `.method public a(Ljava/util/ArrayList;)Z`: `L223 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L228 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`
- `.method public b(II)V`: `L362 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L365 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`
- `.method public c(II)V`: `L495 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L498 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`
- `.method public ekPurge()V`: `L649 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L655 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L679 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L680 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`
- `.method public h()V`: `L876 invoke-static TakeAllIdentityTransfer->beginBulk(Lnet/fdgames/GameEntities/Helpers/Items;)V`, `L911 invoke-static TakeAllIdentityTransfer->beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L931 invoke-static TakeAllIdentityTransfer->beginItem(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L943 invoke-static TakeAllIdentityTransfer->finishItem(Lnet/fdgames/GameEntities/Helpers/Items;II)Z`, `L965 invoke-static TakeAllIdentityTransfer->endBulk()V`
- `.method public i(I)V`: `L1021 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L1025 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L1047 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`
- `.method public j(I)V`: `L1106 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L1110 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L1126 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`
- `.method public swapSlots(II)V`: `L1219 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L1222 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`
- `.method public moveSlot(II)V`: `L1246 invoke-static ItemMutationTraceDebug->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L1249 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`

### `smali/net/fdgames/GameEntities/Helpers/NPCBagLootable.smali` (2 calls)
- `.method public constructor <init>(Lnet/fdgames/GameEntities/Final/NPC;)V`: `L32 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L33 invoke-static ContainerIdentitySeed->seed(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V`

### `smali/net/fdgames/GameLevel/GameLevelData.smali` (12 calls)
- `.method public static C()V`: `L348 invoke-static GroundLootBridge->resetAll()V`
- `.method public static E()V`: `L461 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L463 invoke-static ItemManagerLifecycleDiagnostic->dump(Ljava/lang/String;)V`, `L471 invoke-static ItemManagerLifecycleDiagnostic->dump(Ljava/lang/String;)V`
- `.method public static a(Lnet/fdgames/GameEntities/Final/Loot;)V`: `L484 invoke-static GroundLootBridge->bindLoot(Lnet/fdgames/GameEntities/Final/Loot;)V`, `L485 invoke-static TakeAllIdentityTransfer->onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V`, `L487 invoke-static DropIdentityDiagnostic->onGroundLootCreated(Lnet/fdgames/GameEntities/Final/Loot;)V`, `L490 invoke-static GroundLootIdentitySeed->onLootBound(Lnet/fdgames/GameEntities/Final/Loot;)V`, `L495 invoke-static ContainerWindowDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameEntities/Helpers/Lootable;III)V`
- `.method public static a(Lnet/fdgames/GameLevel/GameLevelData;)V`: `L786 invoke-static GroundLootBridge->bindLevel(Lnet/fdgames/GameLevel/GameLevelData;)V`
- `.method public static y()Ljava/util/ArrayList;`: `L1314 invoke-static GroundLootBridge->onLootDestroyed(Lnet/fdgames/GameEntities/Final/Loot;)V`
- `.method public k()V`: `L3112 invoke-static GroundLootBridge->resetAll()V`

### `smali/net/fdgames/GameWorld/GameData.smali` (9 calls)
- `.method public static N()V`: `L319 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L321 invoke-static ItemManagerLifecycleDiagnostic->dump(Ljava/lang/String;)V`, `L334 invoke-static ItemManagerLifecycleDiagnostic->dump(Ljava/lang/String;)V`
- `.method public a(Lnet/fdgames/Rules/PlayerCreation;I)V`: `L1226 invoke-static ItemStatusManager->resetForNewGame()V`, `L1227 invoke-static ItemOwnerRegistry->resetForNewGame()V`, `L1284 invoke-static HeroItemManagerBridge->syncCurrentHero(Lnet/fdgames/GameWorld/GameData;)V`
- `.method public d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;`: `L1678 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`, `L1693 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`, `L1739 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`

### `smali/net/fdgames/GameWorld/WorldContainer.smali` (6 calls)
- `.method public b(I)Z`: `L101 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`, `L109 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`
- `.method public getItem(I)I`: `L185 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`
- `.method public h()Lnet/fdgames/GameEntities/Helpers/Items;`: `L216 invoke-static ContainerOwnerBindingBridge->bindWorldContainer(Lnet/fdgames/GameWorld/WorldContainer;)V`
- `.method public removeItem(I)V`: `L280 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`, `L290 invoke-static WorldContainerDebugLog->log(Ljava/lang/String;Lnet/fdgames/GameWorld/WorldContainer;III)V`

### `smali/net/fdgames/Helpers/Serializer.smali` (8 calls)
- `.method public static a(II)V`: `L132 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L134 invoke-static ItemManagerLifecycleDiagnostic->dump(Ljava/lang/String;)V`, `L664 invoke-static ItemManagerPersistence->restore(Lnet/fdgames/mod/ItemManagerPersistence$Data;)V`, `L667 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L669 invoke-static ItemManagerLifecycleDiagnostic->dump(Ljava/lang/String;)V`
- `.method public static d(II)V`: `L2083 invoke-static ItemManagerPersistence->capture()Lnet/fdgames/mod/ItemManagerPersistence$Data;`, `L2104 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`, `L2158 invoke-static ItemStatusDebugLog->logBoundary(Ljava/lang/String;II)V`

### `smali/net/fdgames/Rules/Reward.smali` (1 calls)
- `.method public b()V`: `L100 invoke-static RewardItemIdentityBridge->onRewardAdded(Lnet/fdgames/GameEntities/Helpers/Items;II)V`

### `smali/net/fdgames/UI/Windows/CompanionConsumableBridge.smali` (1 calls)
- `.method public static useBagSlot(Lnet/fdgames/GameEntities/Final/NPC;I)V`: `L90 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`

### `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` (14 calls)
- `.method private makeSlot(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;IF)Lcom/badlogic/gdx/scenes/scene2d/ui/Table;`: `L604 invoke-static ItemStatusManager->getInstanceId(Ljava/lang/Object;II)J`
- `.method private buildSlots(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V`: `L717 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L720 invoke-static ItemManagerPhysicalAudit->auditEquipment(Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V`
- `.method private buildBag(Lcom/badlogic/gdx/scenes/scene2d/ui/Table;Lnet/fdgames/GameEntities/Final/NPC;)V`: `L1652 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L1655 invoke-static ItemManagerPhysicalAudit->auditBag(Lnet/fdgames/GameEntities/Helpers/Items;)V`, `L1836 invoke-static ItemStatusManager->getInstanceId(Ljava/lang/Object;II)J`
- `.method private equipItem(Lnet/fdgames/GameEntities/Final/NPC;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/Rules/Item;)V`: `L2081 invoke-static ItemStatusManager->swapSlots(Ljava/lang/Object;II)V`
- `.method private useOnCompanion(Lnet/fdgames/GameEntities/Final/NPC;Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/Rules/Item;)V`: `L2167 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`
- `.method public moveBagSlot(II)V`: `L2251 invoke-static ItemStatusManager->swapSlots(Ljava/lang/Object;II)V`
- `.method public dropBagSlotAmount(II)V`: `L3245 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`
- `.method private dropBagSlotOne(I)V`: `L3312 invoke-static DropIdentityDiagnostic->beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L3323 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`, `L3330 invoke-static DropIdentityDiagnostic->finishDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `.method public unequipSlot(I)V`: `L3403 invoke-static ItemStatusManager->swapSlots(Ljava/lang/Object;II)V`

### `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` (9 calls)
- `.method public transferSlot(IZ)V`: `L386 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L392 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L412 invoke-static ItemManagerFlowDebug->logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`, `L428 invoke-static ItemManagerFlowDebug->logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`, `L437 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`, `L442 invoke-static ItemStatusManager->transferSlot(Ljava/lang/Object;ILjava/lang/Object;I)V`, `L445 invoke-static ItemManagerFlowDebug->logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`, `L447 invoke-static ItemManagerFlowDebug->logSlot(Ljava/lang/String;Ljava/lang/Object;II)V`
- `.method public useSlot(I)V`: `L584 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`

### `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` (11 calls)
- `.method public dropAmount(II)V`: `L8734 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`
- `.method private dropOne(I)V`: `L8831 invoke-static DropIdentityDiagnostic->beginDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`, `L8872 invoke-static ItemStatusManager->clearSlot(Ljava/lang/Object;I)V`, `L8879 invoke-static DropIdentityDiagnostic->finishDrop(Lnet/fdgames/GameEntities/Helpers/Items;II)V`
- `.method moveInPack(II)V`: `L9532 invoke-static ItemStatusManager->moveSlot(Ljava/lang/Object;II)V`, `L9558 invoke-static ItemStatusManager->moveSlot(Ljava/lang/Object;II)V`, `L9563 invoke-static ItemStatusManager->moveSlot(Ljava/lang/Object;II)V`, `L9568 invoke-static ItemStatusManager->moveSlot(Ljava/lang/Object;II)V`
- `.method refresh()V`: `L9686 invoke-static ItemOwnerRegistry->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;`, `L9695 invoke-static HeroItemManagerBridge->sync(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;)V`
- `.method unequip(II)V`: `L10863 invoke-static ItemStatusManager->moveSlot(Ljava/lang/Object;II)V`