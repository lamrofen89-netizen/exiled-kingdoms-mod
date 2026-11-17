# ItemManager Full Technical Audit — Continuation v1.47

**Этап:** `03_AUDIT_HANDOFF_v1_46.md`, пункт 6 — полный census stale-slot cleanup / reuse paths  
**Разделы:** §§446–455  
**Контрольный архив:** `smali.zip` (`smali(20261115-004450).zip`)  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Размер:** 5,618,137 bytes  
**ZIP integrity:** `testzip()` = `None`; 4 934 entries; 4 717 Smali; 80 файлов `smali/net/fdgames/mod/`  
**Метод:** Python census по всем `.smali` + ручной разбор методов и callsite-контекста  
**Изменение Smali:** нет  
**APK build / DEX verification / runtime:** не выполнялись

---

## 446. Контрольная база и границы этапа

SHA-256 приложенного `smali.zip` повторно вычислен непосредственно из файла и совпал с handoff v1.46. ZIP прошёл `testzip()` без ошибок.

Этап проверяет:

1. все прямые вызовы `ItemStatusManager.clearSlot(Object,int)`;
2. owner-wide cleanup: `clearOwner`, `unbindItems`, `clearOwnerType`, `resetForNewGame`;
3. физические mutation methods `Items`, способные освобождать или переиспользовать слот;
4. metadata movement API `moveSlot`, `swapSlots`, `transferSlot`, `transferSlotIfMatches`;
5. все прямые вызовы `getInstanceId()` и связанные read-only lookup paths;
6. способен ли общий PhysicalAudit обнаружить запись, оставшуюся на физически пустом слоте;
7. может ли такая запись пережить persistence capture/restore;
8. актуальную UI-достижимость старого `GrimoireExchangeV5` adapter.

Справочные README и старые разделы использовались как карта вопросов. Все сигнатуры и выводы ниже перепроверены на контрольном ZIP. Ни один Smali-файл не менялся.

## 447. `ItemStatusManager.clearSlot(Object,int)`: семантика и полный census

### 447.1. Фактическая семантика

`clearSlot(items, slot)`:

1. передаёт `items` в `ItemOwnerRegistry.resolveOwner()`;
2. получает canonical `OwnerToken`, если объект зарегистрирован, либо использует сам объект как RAW owner;
3. получает slot-map из `ItemStatusManager.owners`;
4. удаляет запись по указанному ключу `slot`;
5. не читает физический `itemId` в этом слоте;
6. не проверяет, пуст ли физический слот;
7. не проверяет, соответствует ли `ItemRecord.itemId` ожидаемому ID.

Следовательно, `clearSlot` — низкоуровневая операция удаления metadata-записи. Корректность зависит от вызывающего кода: caller обязан выбрать правильный owner и slot и вызвать очистку в правильной точке lifecycle.

### 447.2. Результат полного поиска

В контрольном ZIP найдено **70 прямых invoke-ссылок** `ItemStatusManager.clearSlot(Object,int)` в **19 Smali-файлах**.

| Файл | Метод | Вызовы | Строки |
|---|---|---:|---|
| `e/a/d/e/h.smali` | `t()V` | 1 | 2602 |
| `GameEntities/Helpers/Items.smali` | `ekPurge()V` | 1 | 680 |
| `UI/Windows/CompanionConsumableBridge.smali` | `useBagSlot(...)V` | 1 | 90 |
| `UI/Windows/GrimoireCompanionGearV5.smali` | `useOnCompanion(...)V`, `dropBagSlotAmount(II)V`, `dropBagSlotOne(I)V` | 3 | 2167, 3245, 3323 |
| `UI/Windows/GrimoireExchangeV5.smali` | `transferSlot(IZ)V`, `useSlot(I)V` | 2 | 437, 584 |
| `UI/Windows/GrimoireGearV5.smali` | `dropAmount(II)V`, `dropOne(I)V` | 2 | 8734, 8872 |
| `mod/ItemStatusManager.smali` | `getRecord(...)` | 1 | 96 |
| `mod/ItemTransferEngine.smali` | wrapper `clearSlot(...)` | 1 | 45 |
| `mod/HeroEquipmentItemBridge.smali` | `beforeRemoveByItemId(...)V` | 1 | 312 |
| `mod/GroundLootBridge.smali` | `mergeSlot(...)Z` | 3 | 164, 186, 207 |
| `mod/GroundLootPickupBridge.smali` | `finish(...)V` | 1 | 170 |
| `mod/HeroBackpackRemovalBridge.smali` | `beforeRemove(...)V` | 1 | 38 |
| `mod/CompanionBagTransferBridge.smali` | `onBackpackNewSlot(...)V`, `finish(...)V` | 2 | 101, 148 |
| `mod/HeroToCompanionTransferBridge.smali` | `onCompanionNewSlot(...)V` | 1 | 115 |
| `mod/ShopSaleItemRecordBridge.smali` | `removeSoldItem(...)V` | 2 | 30, 34 |
| `mod/ContainerItemIdentityTransfer.smali` | `finish(...)Z` | 1 | 170 |
| `mod/ContainerToHeroTransferBridge.smali` | `finish(...)Z` | 2 | 133, 162 |
| `mod/TakeAllIdentityTransfer.smali` | `finishItem(...)Z` | 2 | 200, 213 |
| `mod/LostInventoryIdentityBridge.smali` | 7 lifecycle methods | 42 | 96, 149, 164, 171, 173, 189, 206, 209, 215, 218, 225, 228, 234, 237, 244, 247, 285, 311, 328, 331, 337, 340, 344, 347, 356, 359, 365, 368, 373, 376, 410, 420, 433, 443, 540, 559, 563, 574, 628, 635, 723, 739 |

**Важная оговорка к числу 70:** это число статических invoke-ссылок, не игровых событий. Два вызова находятся в `GrimoireExchangeV5`, который обычная навигация не создаёт; один — внутри `ItemTransferEngine` wrapper, у которого нет внешних callsites. Несколько других вызовов являются взаимоисключающими branch-вариантами одного метода.

### 447.3. Группы cleanup

- **Pre-remove source cleanup:** `HeroBackpackRemovalBridge`, `HeroEquipmentItemBridge`, `ShopSaleItemRecordBridge`.
- **Post-consumption/drop cleanup:** Hero/Companion Grimoire, `CompanionConsumableBridge`, `CharacterWindow.t()V`.
- **Destination stale cleanup:** `GroundLootBridge`, `CompanionBagTransferBridge`, `HeroToCompanionTransferBridge`, `ContainerToHeroTransferBridge`, `TakeAllIdentityTransfer`, `LostInventoryIdentityBridge`.
- **Rollback cleanup:** `GroundLootBridge`, `ContainerToHeroTransferBridge`, `TakeAllIdentityTransfer`, части `LostInventoryIdentityBridge`.
- **Owner reconciliation/reset:** `LostInventoryIdentityBridge`, `Items.ekPurge()`, `ItemStatusManager.getRecord()` для stackable/excluded ID.
- **Не является общей reverse-проверкой:** ни один из этих путей не создаёт универсального прохода по всем owner-map entries и не сопоставляет каждую запись с физическим слотом.

## 448. Owner-wide cleanup и lifecycle teardown

### 448.1. `ItemStatusManager.clearOwner(Object)`

Найдено 4 прямых callsites:

| Caller | Строка | Назначение |
|---|---:|---|
| `Player.y0()V` | `Player.smali:7209` | очистка canonical Hero owner перед созданием новой CharacterInventory |
| `ItemOwnerRegistry.clearOwner(type,id)` | `ItemOwnerRegistry.smali:141` | удалить записи конкретного owner |
| `ItemOwnerRegistry.unbindItems(...)` | `ItemOwnerRegistry.smali:207` | очистить owner map при unbind последнего объекта |
| `ItemOwnerRegistry.clearOwnerType(type)` | `ItemOwnerRegistry.smali:258` | очистить map каждого owner указанного типа |

`clearOwner` удаляет всю slot-map данного owner. Сам по себе он не меняет физические массивы `Items` и не снимает binding объекта из `itemsOwners`.

### 448.2. `ItemOwnerRegistry.clearOwner(type,id)`

Два прямых вызова, оба из `LostInventoryIdentityBridge.onLoseBegin()`:

- `LOST_BACKPACK:PLAYER`, строка 45;
- `LOST_EQUIPMENT:PLAYER`, строка 48.

Метод очищает соответствующий canonical owner и удаляет его запись из owner registry. Он не обходит `itemsOwners` для снятия всех старых object mappings. В текущем caller старые Lost Items objects заменяются новой LOST generation; это ограниченное lifecycle-поведение уже описано в v1.30 §§159–162 и не открывает новый finding.

### 448.3. `unbindItems(items,type,id)`

Три прямых callsites:

- `GroundLootBridge.onLootDestroyed()` — строка 95;
- `LostInventoryIdentityBridge.finishRecover()` — строки 676 и 692.

`unbindItems` снимает mapping конкретного `Items`-объекта. Если другие объекты всё ещё ссылаются на тот же `OwnerToken`, owner map сохраняется. Если это последний объект, owner map очищается и canonical token удаляется.

### 448.4. `clearOwnerType(type)` и Ground Loot reset

Единственный прямой callsite `clearOwnerType("GROUND_LOOT")` находится в `GroundLootBridge.resetAll()` (строка 104). Сам `resetAll()` вызывается из `GameLevelData.C()` и `GameLevelData.k()` (строки 348 и 3112).

Отдельно `GroundLootBridge.onLootDestroyed()` вызывается из `GameLevelData.y()` и из rollback-ветки `LostInventoryIdentityBridge.recoverOverflow()`.

Таким образом, у Ground Loot есть два уровня teardown:
- точечный unbind уничтожаемого Loot;
- bulk reset всех GROUND_LOOT owners при reset/очистке уровня.

### 448.5. New Game reset

`GameData.a(PlayerCreation,I)V` вызывает подряд:

1. `ItemStatusManager.resetForNewGame()` — строка 1226;
2. `ItemOwnerRegistry.resetForNewGame()` — строка 1227.

После этого создаются новый backpack и Player, а `HeroItemManagerBridge.sync()` вызывается на новой паре backpack/CharacterInventory (строка 1286).

`Player.y0()` отдельно:
- связывает старые Hero backpack и CharacterInventory с `HERO:PLAYER`;
- очищает весь canonical Hero owner;
- создаёт новую CharacterInventory;
- вызывает `Items.a()` для equipment Items;
- далее выполняет начальную инициализацию персонажа и Hero sync.

Это полные lifecycle reset paths, а не механизм очистки при каждом обычном освобождении слота.

## 449. Физические mutation paths класса `Items`

### 449.1. Полный invoke census

| Метод | Прямых callsites | Семантика |
|---|---:|---|
| `Items.i(I)V` | 12 | удалить первый слот с совпавшим `itemId` |
| `Items.j(I)V` | 23 | удалить конкретный физический слот |
| `Items.h()V` | 4 | bulk TAKE: по слотам вызвать `TakeAllIdentityTransfer`, затем физически очистить source при успешном finish |
| `Items.a()V` | 1 | полный reset itemList/stackUnits |
| `Items.ekPurge()V` | 1 | удалить предметы с неизвестным Item definition |
| `Items.b(II)V` | 2 | переместить физический предмет в пустой слот |
| `Items.moveSlot(II)V` | 4 | физически переместить slot, перезаписав destination |
| `Items.swapSlots(II)V` | 1 | физически обменять два слота |
| `Items.c(II)V` | 5 | записать itemId в конкретный слот |
| `Items.a(II)Z` | 12 | добавить item; non-stackable new-slot branch вызывает transfer callbacks |

`Items.i(I)V` и `Items.j(I)V` сами не вызывают `ItemStatusManager.clearSlot()`. Очистка/перенос metadata выполняется отдельными caller bridges и UI hooks.

### 449.2. `Items.h()V`

Четыре callsites: `Loot.b()V`, `MapContainer.b()V`, `NPCBagLootable.b()V`, `WorldContainer.b()V`.

Для каждого занятого слота `Items.h()`:
1. вызывает `TakeAllIdentityTransfer.beginItem`;
2. вызывает `Player.q(itemId)` для физического добавления в Hero;
3. вызывает `TakeAllIdentityTransfer.finishItem`;
4. очищает source itemList/stackUnits только если `finishItem()` вернул true.

`NPCBagLootable.b()` остаётся недостижимым через пользовательский TAKE ALL: у companion bag такой кнопки нет (USER_CONFIRMED, F-026 Closed). Не включать её в runtime-сценарии.

### 449.3. `Items.ekPurge()` и `Items.a()`

- `ekPurge()` имеет один callsite: `GrimoireGearV5.fill()` (`GrimoireGearV5.smali:9250`). Внутри purge перед удалением неизвестного предмета вызывается `clearSlot`. Это очистка предметов без корректного Item definition, а не reverse-pass для всех пустых слотов.
- `Items.a()` вызывается один раз из `Player.y0()` (`Player.smali:7225`) после очистки Hero owner. Это инициализация новых equipment arrays, не обычный слотный cleanup.

### 449.4. Cross-class direct writes

Python scan не обнаружил:
- внешних обращений к полям `Items.itemList` / `Items.stackUnits`;
- других классов, которые получают `Items.d()[I` и выполняют `aput` в этот массив.

Физические записи itemList/stackUnits сосредоточены в `Items`. UI и bridges используют его mutation methods.

## 450. Metadata movement API: `moveSlot`, `swapSlots`, transfer methods

### 450.1. Полный census

| API | Callsite count | Фактические callers |
|---|---:|---|
| `ItemStatusManager.moveSlot(Object,int,int)` | 9 | `e/a/d/e/i` ×2; `GrimoireGearV5` ×5; `HeroEquipmentItemBridge` ×1; `ItemTransferEngine` wrapper ×1 |
| `ItemStatusManager.swapSlots(Object,int,int)` | 5 | `GrimoireCompanionGearV5` ×3; `HeroEquipmentItemBridge` ×1; `ItemTransferEngine` wrapper ×1 |
| `ItemStatusManager.transferSlot(Object,int,Object,int)` | 2 | `GrimoireExchangeV5` ×1; `ItemTransferEngine` wrapper ×1 |
| `ItemStatusManager.transferSlotIfMatches(Object,int,int,Object,int)` | 12 | `GroundLootBridge`, `GroundLootPickupBridge`, `DropIdentityDiagnostic`, `CompanionBagTransferBridge`, `HeroToCompanionTransferBridge`, `ContainerItemIdentityTransfer`, `ContainerToHeroTransferBridge`, `TakeAllIdentityTransfer`, `LostInventoryIdentityBridge` ×4 |

Внешних callsites у wrapper-методов `ItemTransferEngine` не найдено.

### 450.2. Семантика metadata movement

- `moveSlot(source,destination)` переносит запись только если source record существует. При наличии source record старая destination запись перезаписывается. Если source record отсутствует, метод возвращается без изменений и **не очищает destination**.
- `swapSlots(a,b)` меняет местами обе metadata-записи, включая ситуацию, когда одна из них отсутствует. Если физический слот был пуст, но содержал stale ItemRecord, swap может перенести этот stale record в другой слот, который после физического swap станет пустым. Это перемещение orphan-записи, не её очистка.
- `transferSlot(source,destination)` требует source record; при успехе удаляет destination entry и переносит source record. Если source record отсутствует, destination не очищается.
- `transferSlotIfMatches(...)` требует source record с ожидаемым itemId и пустую destination metadata entry. Если destination record уже существует, метод возвращает false и не удаляет её. Caller должен явно подготовить destination.

### 450.3. Активные move/swap paths и stale destination

**Hero Grimoire `moveInPack()`**
- В пустой физический destination выполняет `Items.moveSlot()` и затем `ItemStatusManager.moveSlot()`.
- При обмене двух занятых слотов использует временный free slot и три последовательных move operations.
- Если source record существует, `moveSlot` заменяет destination metadata. Если source record отсутствует, `moveSlot` не трогает destination. Поэтому stale destination может остаться и позднее быть повторно использован при совпадении itemId.

**CharacterWindow drag (`e/a/d/e/i.touchDown`)**
- Два активных пути выполняют `Items.b(source,destination)` в физически пустой destination, затем `ItemStatusManager.moveSlot`.
- При отсутствующем source record metadata move — no-op; предварительной очистки destination нет.

**Companion Grimoire**
- `moveBagSlot`, `equipItem` и `unequipSlot` используют `swapSlots` для физического/metadata обмена bag slots и equipment slot keys.
- Если один из физических слотов пуст, но содержит orphan ItemRecord, `swapSlots` может перенести его на слот, который после обмена пуст. Этот путь не гарантирует удаления orphan-записи.

**Hero equipment**
- `HeroEquipmentItemBridge.onEquip()` использует `swapSlots` между backpack slot и equipment key (`100 + slotCode`).
- `onUnequip()` использует `moveSlot` из equipment key в backpack slot.
- При отсутствии source record `moveSlot` оставляет destination metadata без изменений; при `swapSlots` stale entry может переехать на пустую сторону обмена.

Это конкретные slot-reuse paths, расширяющие уже открытый F-016. Новый finding не создаётся.

### 450.4. `transferSlotIfMatches`: destination preparation

| Caller | Destination stale cleanup до transfer | Итог |
|---|---|---|
| `GroundLootBridge.mergeSlot()` | Да, очищает выбранный пустой destination slot до transfer | Нормальный destination path подготовлен |
| `GroundLootPickupBridge.finish()` | **Нет**; `onBackpackNewSlot()` только фиксирует destination index | При stale destination record `transferSlotIfMatches` откажет; F-013 |
| `DropIdentityDiagnostic.onGroundLootCreated()` | Нет локального `clearSlot`; полагается на lifecycle нового Ground Loot owner | Условный риск при повторном использовании owner key |
| `CompanionBagTransferBridge` | Да, callback `onBackpackNewSlot()` очищает destination | Destination prepared |
| `HeroToCompanionTransferBridge` | Да, callback `onCompanionNewSlot()` очищает destination | Destination prepared |
| `ContainerItemIdentityTransfer.finish()` | Да, очищает destination перед `transferSlotIfMatches` | Но `finish_fail` после физического rollback не очищает metadata; F-024 |
| `ContainerToHeroTransferBridge.finish()` | Да, destination очищается до transfer; rollback также очищает | Destination prepared |
| `TakeAllIdentityTransfer.finishItem()` | Да, очищает destination перед transfer и после rollback | Destination prepared |
| `LostInventoryIdentityBridge` | Да, destination очищается в copy/recover paths до вставки или transfer | Destination prepared |

**F-013 подтверждён повторно:** `GroundLootPickupBridge.onBackpackNewSlot()` сохраняет destination slot, но не вызывает `clearSlot`. При наличии stale Hero destination record `transferSlotIfMatches` возвращает false. В `finish()` bridge очищает source record только в ветке, где destination отсутствует/не подтверждён; при наличии destination и неуспешном metadata transfer source record сохраняется для диагностики.

**F-024 подтверждён повторно:** `ContainerItemIdentityTransfer.finish()` очищает destination перед guarded transfer (строка 170), но ветка `finish_fail` физически удаляет зарезервированный destination slot через `Items.j()` без соответствующего `clearSlot`. Это оставляет условный путь orphan destination ItemRecord.

## 451. Полный census `getInstanceId()` и повторного использования записи

### 451.1. Прямые callsites

Найдено 12 прямых вызовов `ItemStatusManager.getInstanceId(Object,int,int)`:

| Caller | Строка | Роль | Предварительный `clearSlot` |
|---|---:|---|---|
| `GrimoireCompanionGearV5.makeSlot()` | 604 | companion equipment UI slot | Нет |
| `GrimoireCompanionGearV5.buildBag()` | 1836 | companion bag UI slot | Нет |
| `ItemTransferEngine.getInstanceId()` | 52 | wrapper | Внешних callers нет |
| `HeroItemManagerBridge.sync()` | 112 | Hero backpack item | Нет |
| `HeroItemManagerBridge.sync()` | 128 | Hero equipment item | Нет |
| `GroundLootBridge.mergeSlot()` | 175 | source Loot item | Нет; это существующий source |
| `GroundLootPickupBridge.begin()` | 65 | source Ground Loot item | Нет |
| `HeroToCompanionTransferBridge.begin()` | 75 | source Hero item | Нет |
| `TakeAllIdentityTransfer.beginItem()` | 108 | source Lootable item | Нет |
| `RewardItemIdentityBridge.onRewardAdded()` | 33 | newly added Hero reward | **Нет** |
| `GroundLootIdentitySeed.onLootBound()` | 36 | seed occupied Ground Loot slots | Нет |
| `ContainerIdentitySeed.seed()` | 54 | seed occupied container/companion slots | Нет |

`GroundLootIdentitySeed.onLootBound()` вызывается из `GameLevelData.a(Loot)` и `GroundLootBridge.bindLevel()`. `ContainerIdentitySeed.seed()` вызывается из `NPCBagLootable` constructor, `ContainerOwnerBindingBridge.bindMapContainer()` и `bindWorldContainer()`.

### 451.2. Семантика `getRecord()`

Текущая реализация `ItemStatusManager.getRecord()`:

- `itemId <= 0`: возвращает null без `clearSlot`;
- stackable/excluded ID: вызывает `clearSlot` и не создаёт InstanceId;
- существующий record с тем же `itemId`: возвращает существующий объект без смены InstanceId;
- существующий record с другим `itemId`:
  - при `create == false` возвращает null, но оставляет старую запись;
  - при `create == true` создаёт новый ItemRecord и заменяет запись по этому slot key.

`getRecordIfExists()` использует `create == false`: mismatch не очищает запись. `getRecordAtSlot()` возвращает запись по owner+slot без проверки физического `itemId`.

**Следствие для F-016:** если физически пустой слот всё ещё имеет ItemRecord и позже получает non-stackable предмет с тем же `itemId`, любой `getInstanceId()` caller из таблицы может получить прежний InstanceId. Если itemId отличается и вызывается create-path, старая запись будет заменена; read-only lookup может оставить mismatch до следующей cleanup/create операции.

## 452. PhysicalAudit и persistence: почему orphan record не обнаруживается автоматически

### 452.1. `ItemManagerPhysicalAudit`

`auditBag()` и `auditEquipment()` пропускают физически пустые слоты. `auditSlot()` вызывается для занятого item slot и использует `getRecordIfExists()`.

Нет прохода в обратном направлении:

- PhysicalAudit не перечисляет все owner-map keys;
- не проверяет каждый ItemRecord на наличие соответствующего физического предмета;
- не очищает запись, если физический слот пуст.

Таким образом, PhysicalAudit проверяет в основном `physical item → ItemRecord`, но не выполняет полноценную проверку `ItemRecord → physical item`.

### 452.2. `ItemManagerPersistence.capture()/restore()`

`capture()` перебирает canonical `OwnerToken` entries в `ItemStatusManager.owners` и сериализует записи по slot key. Он фильтрует stackable/excluded IDs, но не сверяет каждую запись с физическим `Items` slot.

`restore()`:
1. очищает `ItemStatusManager.owners`;
2. восстанавливает OwnerTokens по ownerType/ownerId;
3. восстанавливает валидные RecordData по slot/itemId/InstanceId;
4. не сверяет restored slot с физическим itemList;
5. не выполняет reverse reconciliation.

Следовательно, orphan ItemRecord, оставшийся в canonical OwnerToken map и попавший в save snapshot, может пережить save/load. Это соответствует F-016 и ранее описанному v1.17 §105. Raw owner records не экспортируются этим capture path, поскольку он сериализует только OwnerToken keys.

### 452.3. Итог по reverse-pass

В текущем ZIP не обнаружен универсальный cleanup/reconciliation проход для всех active owners. Есть специальные reconciliation paths в `LostInventoryIdentityBridge`, но они не заменяют общий reverse-pass для Hero, Companion, Map/World Container и Ground Loot.

## 453. LostInventory: отдельная подсистема с более полным cleanup

`LostInventoryIdentityBridge` содержит 42 прямых `clearSlot` вызова в семи методах:

| Метод | Вызовов | Назначение |
|---|---:|---|
| `bindFreshLostItems()` | 1 | очистка всех 20 слотов новой LOST generation |
| `copyBackpackSlot()` | 15 | очистка destination stale records, rollback и source cleanup |
| `copyEquipmentSlot()` | 14 | то же для equipment → Lost inventory |
| `onLoseCopied()` | 4 | cleanup старых source records после копирования |
| `recoverAdd()` | 4 | очистка destination до/после recovery add, source cleanup при untracked |
| `recoverOverflow()` | 2 | destination cleanup/rollback при overflow в Ground Loot |
| `reconcileLostItems()` | 2 | очистка пустых и невалидных слотов перед сохранением/отвязкой LOST owner |

В `finishRecover()`:
- если после `reconcileLostItems()` остаётся хотя бы один валидный tracked non-stackable предмет, соответствующий LOST Items object сохраняется в `GameData`;
- если tracked предметов не осталось, вызывается `unbindItems()`, который снимает object mapping и очищает owner map при отсутствии других объектов.

**Вывод:** LostInventory имеет локальную reconciliation-логику, которой нет у общего `HeroItemManagerBridge.sync()` или `ItemManagerPhysicalAudit`. Это не закрывает F-016 для остальных owner types.

## 454. UI reachability: active Companion Exchange и dormant `GrimoireExchangeV5`

Проверка текущего `GrimoireV5` уточняет важную границу:

1. `GrimoireV5$Section.EXCHANGE` присутствует в enum и companion ribbon.
2. `goTo(EXCHANGE)` допускается для companion.
3. `startTurn()` перехватывает ordinal 7 до обычного page-build и вызывает `closeThen(ExchangeOpener)`.
4. `ExchangeOpener.run()` начинает `CompanionExchangeState`, создаёт `NPCBagLootable` и открывает `e/a/d/e/h` (`CharacterWindow`) через `CharacterWindow.a(1,lootable,player)`.
5. `openForCompanion()` начинает с GEAR; прямого обычного `open(..., EXCHANGE, ...)` callsite не найдено.
6. `GrimoireExchangeV5` создаётся только в fallback `GrimoireV5.chapterFor()`; normal EXCHANGE navigation перехватывается до `ensurePages(7)`. Поэтому именно класс `GrimoireExchangeV5` остаётся dormant adapter.

**Не путать два утверждения:**
- Companion Exchange UI доступен и открывает `CharacterWindow`.
- `GrimoireExchangeV5` как отдельная страница/adapter не является обычным runtime-путём.

Поэтому два `clearSlot` callsites в `GrimoireExchangeV5` и его `transferSlot()` не считать активными действиями пользователя.

В actual `CharacterWindow` есть DROP control `e0`; `e()` проверяет его visibility/enabled и вызывает `t()`. `t()` (`e/a/d/e/h.smali:2602`) работает с `GameData.backpack`, выполняет Ground Loot drop sequence и очищает source slot после физического удаления. Сам `t()` не вызывает `bindItems()` для Hero backpack. Это остаётся в контексте F-012: standalone Hero backpack UI недоступен, но drop action существует внутри активного exchange window.

## 455. Итоги, findings и следующий handoff

### STATIC_CONFIRMED

1. В контрольном ZIP найдено 70 прямых `clearSlot` invoke-ссылок в 19 файлах; 42 из них находятся в LostInventory lifecycle.
2. `clearSlot` удаляет metadata по owner+slot, не проверяя физическое содержимое.
3. Owner-wide cleanup/reset paths существуют и привязаны к New Game, LostInventory lifecycle и Ground Loot lifecycle.
4. `Items.i()` и `Items.j()` не очищают ItemManager records самостоятельно.
5. `moveSlot()` не трогает destination, если source record отсутствует; `swapSlots()` переносит записи, включая stale record, вместо гарантированной очистки.
6. `transferSlotIfMatches()` отказывает при занятой destination metadata entry; destination cleanup зависит от caller.
7. Ground Loot single TAKE не очищает stale Hero destination record перед guarded transfer (F-013).
8. `ContainerItemIdentityTransfer.finish_fail` физически откатывает destination slot без metadata clear (F-024).
9. `getInstanceId()` имеет 12 прямых callsites; несколько seed/UI/grant paths читают или создают запись без предварительного `clearSlot`.
10. PhysicalAudit пропускает пустые слоты и не делает reverse owner-map pass.
11. Persistence capture/restore не сверяет ItemRecord slots с физическим inventory.
12. Companion Exchange UI активен через `ExchangeOpener → CharacterWindow`; `GrimoireExchangeV5` остаётся dormant.

### Findings

- **F-011:** Open, conditional. Подтверждено: `getRecord(create=false)` оставляет mismatched record.
- **F-012:** Open. CharacterWindow drop path не выполняет собственный Hero bind; runtime fresh-load path остаётся обязательным тестом.
- **F-013:** Open, conditional. Повторно подтверждён отсутствующий destination `clearSlot` в Ground Loot single TAKE.
- **F-016:** Open, Medium. Расширен конкретными reuse paths `moveSlot`/`swapSlots`, seed/UI/grant paths и отсутствием reverse audit/persistence reconciliation.
- **F-020:** SUPERSEDED (reachability) остаётся действующим для класса `GrimoireExchangeV5`; actual Exchange UI существует через `CharacterWindow`.
- **F-024:** Open, conditional. Повторно подтверждён rollback без metadata cleanup.
- **Новые findings:** 0.
- **F-026:** не затрагивался; Companion TAKE ALL не включать в runtime-сценарии.

### UNRESOLVED / NOT TESTED

- Runtime достижимость stale ItemRecord на физически пустом слоте и повторное использование при том же itemId.
- Runtime поведение move/swap/equip/unequip при специально подготовленной stale destination entry.
- Ground Loot single TAKE с stale Hero destination record.
- `ContainerItemIdentityTransfer.finish_fail` после rollback.
- Fresh load → Companion Grimoire → STORE / CharacterWindow DROP.
- DynamicQuest reward и полный Hero backpack; Shop purchase/sale non-stackable.
- Реальные itemId и stackability без `items.txt` и `data/rules/rewards/*.txt` той же версии.
- APK build, DEX/ART verification и runtime-тесты не выполнялись.

### Следующий этап

Следующий пункт исходного handoff — runtime-регрессии. Статический пункт 6 завершён. Для закрытия открытых conditional findings нужны логи конкретной запущенной сборки по матрице:
1. DynamicQuest non-stackable reward; повторный grant и полный backpack.
2. Shop purchase non-stackable; sale non-stackable, включая дублирующиеся itemId.
3. Fresh load → Companion Grimoire → STORE non-stackable; отдельно CharacterWindow DROP.
4. Hero Grimoire move/swap/equip/unequip с проверкой InstanceId до/после.
5. Companion bag move/equip/unequip с проверкой InstanceId.
6. Ground Loot single TAKE при destination metadata conflict.
7. Container STORE rollback после принудительного metadata failure.

Параллельно остаются housekeeping-задачи: просмотреть v1.31–v1.41, найденные в Library root, найти определение F-027 и обновить навигацию набора. В папку `Аудит` эти Project-файлы средствами текущего Files API переместить нельзя; перенос требует действия в Project UI.

---

*Документ фиксирует статический аудит контрольного Smali. Он не подтверждает runtime-поведение или успешную сборку APK.**Документ фиксирует статический аудит контрольного Smali. Он не подтверждает runtime-поведение или успешную сборку APK.**Документ фиксирует статический аудит контрольного Smali. Он не подтверждает runtime-поведение или успешную сборку APK.**Документ фиксирует статический аудит контрольного Smali. Он не подтверждает runtime-поведение или успешную сборку APK.*