# Проектирование: Upgrade × ItemManager

Дата: 2026-11-22  
Базовый Smali: [BASELINE_2026-11-22.md](BASELINE_2026-11-22.md)

## Цель

Сделать улучшение индивидуальным свойством конкретного экземпляра экипировки. Два предмета с одинаковым базовым `itemId` не должны разделять уровень улучшения. Состояние должно следовать за предметом при перемещениях между героем, компаньоном и другими поддерживаемыми владельцами и сохраняться при сохранении/загрузке игры.

## Подтверждённые API текущего Smali

### ItemStatusManager

Класс: `net/fdgames/mod/ItemStatusManager.smali`

Проверенные методы:

- `getInstanceIdIfExists(Object owner, int slot, int itemId): long`
- `getRecordIfExists(Object owner, int slot, int itemId): ItemRecord`
- `getInstanceId(Object owner, int slot, int itemId): long`
- `setStatus(Object owner, int slot, int itemId, String key, long value, long expiresAt): void`
- `getStatusValue(Object owner, int slot, int itemId, String key): long`
- `getStatusExpiry(Object owner, int slot, int itemId, String key): long`
- `removeStatus(Object owner, int slot, int itemId, String key): void`
- `transferSlot(Object sourceOwner, int sourceSlot, Object destinationOwner, int destinationSlot): void`
- `moveSlot(Object owner, int fromSlot, int toSlot): void`
- `swapSlots(Object owner, int slotA, int slotB): void`
- `swapSlotsAcrossOwners(...) `
- `transferSlotIfMatches(...) `

`getInstanceIdIfExists` и `getRecordIfExists` вызывают внутренний resolver в режиме без создания записи. `getInstanceId` вызывает его с разрешением создания записи. При этом `getRecord` сначала проверяет `shouldSkipInstanceId(itemId)`: для исключённых/stackable предметов индивидуальная запись не создаётся.

`ItemRecord` содержит:
- `itemId`
- `instanceId`
- `statuses: HashMap<String, ItemStatus>`

`ItemStatus` содержит два long-поля: `value` и `expiresAt`.

### Перенос состояния

Методы перемещения ItemStatusManager переносят сам объект `ItemRecord` между слотами/владельцами. Следовательно, пользовательские статусы внутри записи перемещаются вместе с InstanceId, а не пересоздаются по базовому itemId.

Перед вызовом transfer/swap мосты и hooks обязаны передать реальные исходные и целевые owner/slot, а валидированные варианты должны использоваться там, где физическая операция может завершиться несовпадением itemId.

### Сохранение

`ItemManagerPersistence.capture()` копирует в `RecordData`:
- slot
- itemId
- instanceId
- ссылку на HashMap statuses

`restore()` восстанавливает эти значения обратно в ItemRecord. Это означает, что хранение уровня улучшения в statuses использует уже существующий контур сохранения ItemManager. Отдельный глобальный Map по itemId или самостоятельный сериализатор апгрейда не требуется, если дальнейшие тесты подтвердят полный жизненный цикл.

### Владельцы

`ItemOwnerRegistry.resolveOwner(Object)` приводит объект контейнера/инвентаря к стабильному owner token. ItemStatusManager использует именно разрешённого владельца для адресации записи. Поэтому API апгрейда должен принимать тот же объект владельца и индекс слота, который использует ItemManager, а не только itemId.

## Предлагаемая модель данных

Использовать статус в ItemRecord:

- ключ: `FORGE_UPGRADE_LEVEL`
- value: уровень улучшения (0..6)
- expiresAt: `0` (постоянное состояние)

Это пока проектное решение, не внедрённый код.

Преимущества:
1. Один уровень на один InstanceId.
2. Одинаковые itemId получают независимые уровни.
3. Статус следует за ItemRecord при transfer/move/swap.
4. Статус уже включён в ItemManagerPersistence capture/restore.
5. Не требуется второй реестр идентичности.

Ограничение: это применимо только к предметам, для которых ItemStatusManager создаёт индивидуальный InstanceId. Перед улучшением нужно проверить `isEquipmentItem(itemId)` и `shouldSkipInstanceId(itemId)`, а затем убедиться, что запись реально существует.

## Контракт будущего сервиса ForgeUpgradeService

Планируемые операции (имена условные, сигнатуры ещё не созданы):

1. Получить текущий физический itemId в указанном owner/slot.
2. Проверить, что предмет — допустимая экипировка.
3. Получить существующий InstanceId без создания для read-only UI.
4. Если пользователь подтверждает первое улучшение, создать запись через getInstanceId.
5. Прочитать `FORGE_UPGRADE_LEVEL` через getStatusValue.
6. Рассчитать следующий уровень, требования репутации, золото и материалы.
7. Повторно проверить физический itemId и owner/slot непосредственно перед транзакцией.
8. Проверить все ресурсы до списания.
9. Списать ресурсы безопасным порядком с обработкой отказа/отката.
10. Только после успешного завершения транзакции записать новый уровень через setStatus(..., "FORGE_UPGRADE_LEVEL", level, 0).
11. Обновить отображение характеристик и бейджи на основе InstanceId/уровня, не меняя базовые Rules.Item.

## Важные запреты

- Не использовать `item_upg_<itemId>` как источник индивидуального уровня.
- Не заводить отдельный HashMap по itemId.
- Не считать один itemId достаточной идентичностью экземпляра.
- Не создавать InstanceId для stackable ресурсов.
- Не изменять исходные характеристики Rules.Item напрямую.
- Не внедрять логику расхода ресурсов в UI listener: UI только вызывает сервис.
- Не предполагать, что статусы корректно переживают все пути переноса, пока это не подтверждено тестами.

## План исследования и реализации

### Этап A — аудит слотов и владельцев
- Найти точку выбора предмета в текущем ForgeWindow.
- Проследить путь от grimoire UI к реальному owner/slot/itemId.
- Сверить hero и companion owner bindings.
- Проверить equipment slots (100..111) и backpack slots (0..19) на текущем Smali.
- Проверить, что после equip/unequip/drag/drop/exchange сохраняется один InstanceId.

### Этап B — прототип данных
- Добавить отдельный helper/service, не меняя ItemStatusManager без необходимости.
- Реализовать read-only получение уровня и запись уровня только после успешной тестовой транзакции.
- Временно добавить диагностические логи: ownerType, ownerId, slot, itemId, InstanceId, old/new level.

### Этап C — интеграция характеристик
- Найти в текущей версии реальные места расчёта характеристик экипировки.
- Добавлять бонусы из уровня конкретного экземпляра в расчёт итоговых характеристик.
- Проверить, что два одинаковых предмета с разными уровнями отображаются и работают независимо.
- Добавить бейдж +N по той же индивидуальной записи.

### Этап D — транзакция и тесты
- Проверка отсутствия предмета/смены слота во время окна.
- Недостаток каждого ресурса по отдельности и нескольких одновременно.
- Успех +1..+6 и отказ на максимуме.
- Перемещение предмета между героем и компаньоном.
- Сохранение/загрузка между перемещениями.
- Смерть/потеря инвентаря/восстановление, если эти операции затрагивают owner records.

## Что установлено на текущей базе

В текущем архиве отсутствуют старые классы `EkFeat` и `EkUpgradeButton`, а также старый ключ `item_upg_`. Старый аудит описывает другую версию. Текущая реализация кузницы пока состоит из UI/репутационной панели; основную механику нужно проектировать на базе актуальных ItemManager API.

Никакие новые upgrade helper-классы этим документом ещё не созданы. APK не собирался.


## Дополнение: подтверждённый путь Grimoire в базе 2026-11-22

### Hero GrimoireGearV5

Класс: `net/fdgames/UI/Windows/GrimoireGearV5.smali`.

Подтверждённые методы:
- `backpack()` возвращает `player.sheet.l()` типа `Items`.
- `selectedIndex()` возвращает `selIndex`.
- `selectedItem()` возвращает `itemAt(selArea, selIndex)`.
- `itemAt(area, index)`:
  - area=1 и index 0..19: читает `Items.ItemsSlot.itemID` из backpack;
  - area=2 и index 0..11: читает экипировку через `CharacterSheet.e(index)`.

Следовательно, `selectedItem()` возвращает только базовый itemId. Для апгрейда его недостаточно: сервису нужно дополнительно получить текущую область/индекс и физический owner object. В классе уже есть поля `selArea` и `selIndex`, но их доступность из нового helper-класса нужно решить через точечный bridge/accessor, а не отражением или догадкой.

Внутри GearV5 экипировочные слоты ItemManager адресуются в отдельном диапазоне 100 + slotCode. Для backpack используется индекс 0..19.

### Companion GrimoireCompanionGearV5

В построении экипировочных слотов Companion Grimoire сначала читается физический itemId через `readSlot(CharacterInventory, slotCode)`, затем для ItemManager используется ключ `100 + slotCode` и вызов `getInstanceId(owner, identitySlot, itemId)`.

В построении backpack-слотов Companion Grimoire вызывает `getInstanceId(owner, bagSlot, itemId)` для занятого слота.

Это подтверждает одинаковую модель адресации:
- backpack: реальные индексы 0..19;
- equipment: 100 + slotCode;
- базовый itemId передаётся отдельно и сверяется с записью.

### Вывод для первой реализации

Не надо встраивать новую логику в `selectedItem()` или менять его смысл. Лучше добавить отдельный bridge, который по текущему выбору Grimoire возвращает проверенную тройку `owner + identitySlot + itemId`. Перед любой записью статуса нужно повторно прочитать физический itemId из того же owner/slot и сравнить его с выбранным itemId. Это защищает от устаревшего выбора, если предмет успел переместиться или слот изменился.


## Первый кодовый шаг: ForgeUpgradeData v1

Подготовлен отдельный helper `net/fdgames/mod/ForgeUpgradeData.smali` и сохранён в `Кузница/patches/ForgeUpgradeData.smali`.

API:
- `getLevel(owner, slot, itemId)`: read-only; не создаёт InstanceId; возвращает 0 для пустого/неподдерживаемого слота или отсутствующего статуса.
- `setLevel(owner, slot, itemId, level)`: принимает уровни 0..6, проверяет equipment/non-stackable, получает InstanceId и записывает `FORGE_UPGRADE_LEVEL` с expiresAt=0.
- `clearLevel(owner, slot, itemId)`: удаляет только статус уровня.

Helper не внедрён в UI и не является полным сервисом апгрейда. Это изолированный слой хранения, чтобы сначала проверить жизненный цикл индивидуального значения, не затрагивая расчёт характеристик и расход ресурсов.

Патч для локальной установки: `ForgeUpgradeData_instance_status_v1.zip` (отдельный архив с одним новым Smali-классом и README). APK не собирался; компиляция и игровая проверка не заявляются.

### Обязательный следующий тест

1. Два одинаковых non-stackable предмета получают разные InstanceId.
2. Записать уровень 2 первому предмету и 0 второму.
3. Переставить первый предмет в другой backpack slot: уровень должен следовать за InstanceId.
4. Переместить предмет между HERO и COMPANION: уровень должен сохраниться.
5. Сохранить/загрузить игру: оба InstanceId и уровень должны восстановиться.
6. Stackable item и non-equipment non-stackable item не должны получать уровень кузницы.


## Дополнение: предварительная точка расчёта характеристик

В актуальном архиве найден метод `CharacterInventory.u()V` в `net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali`. Он проходит по экипировочным полям `slot_body/head/hands/legs/feet/mainhand/offhand/ring/ring2/belt/cloak/necklace`, получает соответствующие `Rules.Item` через `Rules.c(itemId)` и агрегирует характеристики экипировки.

Это кандидат на точку интеграции бонусов кузницы, потому что здесь одновременно доступны:
- сам объект `CharacterInventory`, используемый ItemManager как owner для equipment;
- конкретный equipment slot field;
- базовый itemId;
- этап пересчёта характеристик, который можно повторно вызвать после успешного улучшения.

Пока это только подтверждённый кандидат, не окончательное место внедрения. Нужно завершить разбор всего `CharacterInventory.u()V`, определить все свойства экипировки, которые участвуют в итоговых характеристиках, и проверить как `CharacterSheet.a0()V` запускает пересчёт. Не внедрять бонусы в `Rules.Item` напрямую: один и тот же Rules.Item используется разными экземплярами, поэтому это снова смешает состояния одинаковых предметов.
