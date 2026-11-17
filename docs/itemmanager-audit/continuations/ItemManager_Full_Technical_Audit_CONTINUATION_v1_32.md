# ItemManager — Full Technical Audit Continuation

**Версия:** CONTINUATION v1.0  
**Дата:** 2026-11-15  
**Статус:** рабочее продолжение основного аудита `ItemManager_Full_Technical_Audit_WORKING_v1_5_3.md`  
**Диапазон новых разделов:** §§71–72  
**Назначение:** фиксировать новые результаты аудита без дальнейшего разрастания исторического файла v1.5.3.

---

## C.1. Правила чтения и связь с основным аудитом

Этот файл не заменяет основной аудит и не переписывает его выводы. Он продолжает нумерацию разделов с §71. После завершения аудита оба файла будут объединены в одну редакцию с устранением повторов и переносом длинных реестров в приложения.

Классификация утверждений:

- **STATIC-CONFIRMED** — непосредственно следует из текущего Smali.
- **RUNTIME-CONFIRMED** — подтверждено логом или тестом конкретной сборки.
- **INFERENCE** — вывод из статической структуры, требующий отдельного подтверждения.
- **UNRESOLVED** — имеющихся данных недостаточно.
- **SUPERSEDED** — историческое утверждение или реализация заменены более поздним срезом.

Текущие findings F-001–F-020 сохраняют идентификаторы и статусы основного аудита. Новые finding IDs в §§71–72 не создаются: найденные вопросы пока относятся к уже существующим F-004, F-012–F-020 либо остаются предметом дальнейшей классификации.

## C.2. Контрольные источники этого продолжения

### Smali

- Загруженный файл: `smali.zip`.
- Материализованное имя: `smali(20261115-004450).zip`.
- SHA-256: `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.
- Размер: 5,618,137 bytes.
- ZIP entries: 4,934.
- Smali files: 4,717.
- `unzip -t`: `No errors detected`.

**Важно:** именно этот архив является источником сигнатур и callsite census для §§71–72. GitHub deobf/decompiled и старые аудиты не подменяют его.

### Основной аудит

- Файл: `ItemManager_Full_Technical_Audit_WORKING_v1_5_3.md`.
- SHA-256: `6fd0a838053a381e2ca352990bbf78e2ebd2b105ba3f9a5a1d3c354031f1d64d`.
- Последний завершённый раздел основного файла: §70.

### Метод

Все callsites извлечены программным проходом Python по всем `.smali` файлам архива. Поиск выполнялся по полным дескрипторам:

- `Lnet/fdgames/GameEntities/Helpers/Items;->c(II)V`
- `Lnet/fdgames/GameEntities/Helpers/Items;->j(I)V`

Числа ниже — количество прямых invoke-ссылок в данном Smali-срезе. Это не число игровых событий и не runtime-частота.

---

# 71. Полный census `Items.c(II)V`

## 71.1. Результат поиска

В текущем архиве найдено **5 прямых callsites** `Items.c(II)V`:

| № | Файл | Метод | Строка | Роль |
|---:|---|---|---:|---|
| 1 | `GameEntities/CharacterSheet/CharacterInventory.smali` | `a(I)Z` | 359 | Запись предмета в backpack при экипировке героя |
| 2 | `UI/Windows/GrimoireCompanionGearV5.smali` | `equipItem(...)V` | 2070 | Запись старого экипированного предмета в исходный bag slot спутника |
| 3 | `UI/Windows/GrimoireExchangeV5.smali` | `transferSlot(IZ)V` | 451 | Физическое очищение source slot после обмена |
| 4 | `UI/Windows/GrimoireGearV5.smali` | `unequip(II)V` | 10859 | Запись снимаемого предмета в выбранный backpack slot героя |
| 5 | `UI/Windows/GrimoireGearV5.smali` | `unequip(II)V` | 10871 | Физическое очищение временного backpack slot после перемещения |

Других прямых invoke-ссылок на этот дескриптор в архиве не найдено.

## 71.2. `CharacterInventory.a(I)Z` — экипировка героя

Файл: `smali/net/fdgames/GameEntities/CharacterSheet/CharacterInventory.smali`, строки 198–392.

Путь:

1. В начале метода вызывается `HeroEquipmentItemBridge.snapshot(CharacterInventory)`.
2. Метод получает предмет из Hero backpack по переданному индексу.
3. Для non-stackable item определяет equipment field по `ItemType`.
4. Записывает itemId в соответствующее поле экипировки.
5. В строке 359 вызывает `backpack.c(sourceSlot, previousEquipmentItemId)`.
6. Обновляет inventory через `CharacterInventory.u()`.
7. В строке 366 вызывает `HeroEquipmentItemBridge.onEquip(CharacterInventory, sourceSlot, snapshot)`.

**STATIC-CONFIRMED:** прямая запись `c(II)` здесь не является изолированной мутацией. До неё сохраняется snapshot экипировки, после неё вызывается специализированный bridge `HeroEquipmentItemBridge.onEquip()`.

**UNRESOLVED:** точная корректность всех ветвей переноса ItemRecord зависит от реализации `HeroEquipmentItemBridge` и должна быть сопоставлена с каждым equipment type, включая кольца и случаи замены уже занятого слота. Наличие hook само по себе не доказывает, что все ветви правильно сохраняют InstanceId.

## 71.3. `GrimoireCompanionGearV5.equipItem(...)V` — экипировка спутника

Файл: `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`, строки 2020–2087.

Ветка:

- Если equipment slot занят, `Items.c(sourceBagSlot, oldEquipmentItemId)` записывает старый экипированный предмет обратно в точный source bag slot.
- Если equipment slot пуст, вместо этого вызывается `Items.j(sourceBagSlot)`.
- Затем вызывается `ItemStatusManager.swapSlots(bag, sourceBagSlot, 100 + equipmentSlotCode)`.
- После этого обновляется equipment field через `writeSlot(...)`.

**STATIC-CONFIRMED:** физическая запись старого equipment item в bag slot сопровождается отдельным обменом ItemRecord между bag slot и equipment key. Операция задумана как swap, а не как создание дополнительной копии предмета.

**UNRESOLVED:** runtime-проверка всех equipment type и кольцевых слотов не входит в текущий статический census. Особое внимание требуется случаям, когда equipment slot пуст и используется альтернативная ветка с `j(I)V`.

## 71.4. `GrimoireExchangeV5.transferSlot(IZ)V` — очистка source

Файл: `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali`, строки 364–456.

Путь:

1. Получает source itemId и units.
2. Вызывает `destination.b()` для запоминания первого свободного слота.
3. Вызывает `destination.a(itemId, units)`.
4. Для stackable очищает source ItemRecord через `ItemStatusManager.clearSlot`.
5. Для non-stackable вызывает permissive `ItemStatusManager.transferSlot(source, sourceSlot, destination, predictedSlot)`, если predicted slot не отрицательный.
6. Независимо от результата identity transfer физически очищает source через `source.c(sourceSlot, 0)`.

**STATIC-CONFIRMED:** `c(II)` в этом методе завершает физическое перемещение после add, но ItemRecord transfer остаётся permissive и не проверяет успех через boolean result. Это уже описано как F-020 в основном аудите (§68); §71 не создаёт дублирующий finding.

**Связь с F-020:** если source record отсутствует или не соответствует физическому itemId, физический предмет всё равно может быть удалён из source после успешного destination add. Для non-stackable предмета это может означать потерю InstanceId. Вызов `transferSlotIfMatches()` в этом callsite отсутствует.

## 71.5. `GrimoireGearV5.unequip(II)V` — перемещение при снятии экипировки героя

Файл: `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali`, строки 10855–10874.

Порядок:

1. Получает Hero backpack.
2. Записывает снимаемый itemId в выбранный slot через `Items.c(selectedSlot, itemId)` (строка 10859).
3. Сразу вызывает `ItemStatusManager.moveSlot(backpack, temporarySlot, selectedSlot)`.
4. Затем очищает временный физический slot через `Items.c(temporarySlot, 0)` (строка 10871).

**STATIC-CONFIRMED:** обе прямые физические записи связаны с одним identity move. Сначала ItemRecord переносится с временного slot в выбранный slot, затем временный физический slot очищается. Это соответствует ожидаемой последовательности «записать destination → перенести identity → очистить source».

**UNRESOLVED:** корректность зависит от того, что `temporarySlot` действительно содержит именно снимаемый предмет, а выбранный slot и временный slot не совпадают. В текущем фрагменте отдельной post-write проверки destination itemId перед `moveSlot()` не видно; проверка исходных условий должна быть завершена в полном branch review метода.

## 71.6. Итог по `Items.c(II)V`

1. **STATIC-CONFIRMED:** найдено ровно 5 прямых callsites.
2. Четыре callsite имеют явное identity-сопровождение:
   - `HeroEquipmentItemBridge.onEquip`;
   - `ItemStatusManager.swapSlots`;
   - `ItemStatusManager.moveSlot`;
   - `ItemStatusManager.transferSlot` в Grimoire Exchange.
3. Последний пункт не означает безопасную транзакцию: `transferSlot` permissive, и F-020 остаётся открытым.
4. Ни один из пяти callsites не является простым несопровождаемым `c(II)` без какого-либо соседнего identity hook.
5. **UNRESOLVED:** требуется branch-level проверка helper-логики `HeroEquipmentItemBridge` и `ItemStatusManager.swapSlots/moveSlot`, а также runtime-проверка экипировки/снятия non-stackable предметов.

---

# 72. Полный census `Items.j(I)V`

## 72.1. Результат поиска

В текущем архиве найдено **23 прямых callsites** `Items.j(I)V`.

| № | Файл | Метод | Строка | Класс операции |
|---:|---|---|---:|---|
| 1 | `e/a/d/e/h.smali` | `t()V` | 2593 | Drop из контейнерного/loot UI |
| 2 | `GameEntities/Final/Loot.smali` | `removeItem(I)V` | 547 | Общий Loot removal wrapper |
| 3 | `GameEntities/Final/MapContainer.smali` | `removeItem(I)V` | 302 | MapContainer removal wrapper |
| 4 | `GameEntities/Helpers/NPCBagLootable.smali` | `removeItem(I)V` | 243 | Companion bag removal wrapper |
| 5 | `GameWorld/WorldContainer.smali` | `removeItem(I)V` | 283 | WorldContainer removal wrapper |
| 6 | `UI/Windows/CompanionConsumableBridge.smali` | `useBagSlot(...)V` | 84 | Использование расходника спутника |
| 7 | `UI/Windows/GrimoireCompanionGearV5.smali` | `equipItem(...)V` | 2074 | Удаление source при экипировке в пустой equipment slot |
| 8 | `UI/Windows/GrimoireCompanionGearV5.smali` | `useOnCompanion(...)V` | 2161 | Использование предмета на спутнике |
| 9 | `UI/Windows/GrimoireCompanionGearV5.smali` | `dropBagSlotAmount(II)V` | 3237 | Циклическое удаление количества перед drop |
| 10 | `UI/Windows/GrimoireCompanionGearV5.smali` | `dropBagSlotOne(I)V` | 3317 | Drop одной единицы |
| 11 | `UI/Windows/GrimoireExchangeV5.smali` | `useSlot(I)V` | 576 | Использование предмета из companion exchange UI |
| 12 | `UI/Windows/GrimoireGearV5.smali` | `dropAmount(II)V` | 8726 | Циклическое удаление количества перед drop |
| 13 | `UI/Windows/GrimoireGearV5.smali` | `dropOne(I)V` | 8868 | Drop одной единицы |
| 14 | `mod/GroundLootBridge.smali` | `mergeSlot(...)Z` | 192 | Удаление единиц source stack при merge |
| 15 | `mod/GroundLootBridge.smali` | `mergeSlot(...)Z` | 198 | Удаление source non-stackable item |
| 16 | `mod/GroundLootBridge.smali` | `mergeSlot(...)Z` | 208 | Rollback destination после identity failure |
| 17 | `mod/ContainerItemIdentityTransfer.smali` | `finish(...)Z` | 187 | Rollback destination insertion |
| 18 | `mod/ContainerItemIdentityTransfer.smali` | `finish(...)Z` | 205 | Rollback destination insertion |
| 19 | `mod/ContainerToHeroTransferBridge.smali` | `finish(...)Z` | 146 | Rollback destination insertion |
| 20 | `mod/ContainerToHeroTransferBridge.smali` | `finish(...)Z` | 163 | Rollback destination insertion |
| 21 | `mod/TakeAllIdentityTransfer.smali` | `finishItem(...)Z` | 212 | Rollback destination после неудачного transfer |
| 22 | `mod/LostInventoryIdentityBridge.smali` | `recoverAdd(...)Z` | 558 | Rollback destination при recover failure |
| 23 | `mod/LostInventoryIdentityBridge.smali` | `reconcileLostItems(...)Z` | 751 | Удаление лишнего физического предмета при reconciliation |

## 72.2. Группа A — расходование предмета в UI

Callsites:

- `CompanionConsumableBridge.useBagSlot()` — строка 84.
- `GrimoireCompanionGearV5.useOnCompanion()` — строка 2161.
- `GrimoireExchangeV5.useSlot()` — строка 576.

Общий шаблон:

1. Удаляется одна единица через `Items.j(slot)`.
2. Повторно читается itemId слота через `Items.d(slot)`.
3. Если слот стал пустым, вызывается `ItemStatusManager.clearSlot(owner, slot)`.
4. Если stackable stack сохранился, ItemRecord не очищается.

**STATIC-CONFIRMED:** очистка ItemRecord привязана к фактическому опустошению слота, а не к самому факту использования одной единицы. Это правильное разделение для stackable items, которым не назначается индивидуальный InstanceId.

## 72.3. Группа B — drop из Hero/Companion/CharacterWindow UI

Callsites:

- `GrimoireCompanionGearV5.dropBagSlotAmount()` — строка 3237.
- `GrimoireCompanionGearV5.dropBagSlotOne()` — строка 3317.
- `GrimoireGearV5.dropAmount()` — строка 8726.
- `GrimoireGearV5.dropOne()` — строка 8868.
- `e/a/d/e/h.t()` — строка 2593.

Поведение:

- amount-методы вызывают `j(slot)` в цикле нужное количество раз, затем проверяют остаток слота;
- single-drop методы удаляют одну единицу, затем проверяют `d(slot)`;
- при пустом source slot вызывается `ItemStatusManager.clearSlot`;
- для non-stackable drop дополнительно задействуется `DropIdentityDiagnostic.beginDrop/finishDrop`;
- для stackable предметов диагностический identity transfer пропускается.

**STATIC-CONFIRMED:** UI drop paths очищают ItemRecord только если исходный физический слот стал пустым. Для stackable item, у которого остались units, запись не удаляется.

**Связь с F-004:** `DropIdentityDiagnostic` остаётся диагностическим/identity bridge механизмом; его failure не откатывает сам игровой drop. Точный риск и reachability исключённых предметов описаны в основном finding register.

**UNRESOLVED:** в amount-drop путь физическое удаление выполняется циклом `j(slot)`. Необходимо отдельно проверить, что количество, передаваемое в drop creation, совпадает с фактически удалённым числом units во всех ветвях и что диагностический bridge корректно исключает stackable предметы. Это уже не вопрос семантики `j`, а branch-level аудит самих drop методов.

## 72.4. Группа C — экипировка спутника

`GrimoireCompanionGearV5.equipItem()` — строка 2074.

`j(sourceSlot)` вызывается только в ветке, где соответствующий equipment slot пуст. После физического удаления вызывается `ItemStatusManager.swapSlots(bag, sourceSlot, equipmentKey)`.

**STATIC-CONFIRMED:** удаление source сопровождается переносом ItemRecord с bag slot на equipment key. В занятом equipment slot используется альтернативная ветка `c(II)` и swap, описанная в §71.3.

## 72.5. Группа D — Ground Loot merge

`GroundLootBridge.mergeSlot()` содержит три вызова:

- строки 192 и 198 — удаление source units/item после merge;
- строка 208 — rollback destination при неудачном identity transfer.

Для source removal bridge выполняет guarded transfer и очищает source record в соответствии с результатом; детали последовательности и failure handling описаны в основном аудите §69.

**STATIC-CONFIRMED:** вызовы `j()` здесь не являются обычным удалением предмета игроком. Это часть специальной merge-транзакции между двумя ground Loot containers.

**UNRESOLVED:** runtime-поведение merge failure и судьба исходного Loot container должны оцениваться по §69 и связанным findings F-002/F-003/F-004, а не выводиться только из наличия rollback-вызова.

## 72.6. Группа E — transfer rollback

Rollback-вызовы:

- `ContainerItemIdentityTransfer.finish()` — строки 187 и 205.
- `ContainerToHeroTransferBridge.finish()` — строки 146 и 163.
- `TakeAllIdentityTransfer.finishItem()` — строка 212.
- `LostInventoryIdentityBridge.recoverAdd()` — строка 558.

В этих ветвях `j(destinationSlot)` используется для удаления конкретного физического предмета, который был добавлен перед тем, как identity transfer был признан неуспешным. В соответствующих местах рядом вызывается `ItemStatusManager.clearSlot(destination, slot)` либо выполняется очистка destination record отдельной веткой.

**STATIC-CONFIRMED:** эти вызовы — rollback exact destination slot, а не удаление предмета по itemId. Такой подход предотвращает случайное удаление другого предмета с тем же itemId из соседнего слота.

**Ограничение:** корректность rollback зависит от того, что destination slot действительно был создан этим текущим add. Семантика `Items.a(II)` и ограничения предварительного `b()` уже рассмотрены в §70.

## 72.7. Группа F — общие `removeItem(I)V` wrappers

Четыре callsites расположены в публичных методах:

- `Loot.removeItem(slot)`;
- `MapContainer.removeItem(slot)`;
- `NPCBagLootable.removeItem(slot)`;
- `WorldContainer.removeItem(slot)`.

В каждом wrapper физическое удаление делегируется в `Items.j(slot)`.

Особенность `WorldContainer.removeItem()`:
- до удаления читает itemId;
- пишет `WorldContainerDebugLog.REMOVE_BEGIN`;
- выполняет `Items.j(slot)`;
- повторно читает itemId;
- пишет `WorldContainerDebugLog.REMOVE_DONE`.

В самих четырёх wrappers прямого вызова `ItemStatusManager.clearSlot`, `transferSlot` или `transferSlotIfMatches` не обнаружено.

**STATIC-CONFIRMED:** wrappers сами по себе не синхронизируют ItemRecord.

Это не доказывает дефект автоматически. Возможны два разных контекста:

1. wrapper вызывается после того, как внешний bridge уже перенёс ItemRecord и физическое удаление source является завершающей частью транзакции;
2. wrapper вызывается как самостоятельная игровая операция удаления, без предварительного identity bridge.

**UNRESOLVED:** пока не выполнен полный census всех callsites `Lootable.removeItem()` и их caller chains, нельзя утверждать, что эти wrappers безопасны во всех путях. Это один из центральных следующих шагов аудита §65.2.

Особое внимание:
- `MapContainer.removeItem()` и `WorldContainer.removeItem()` могут участвовать в обычном взаимодействии с контейнерами;
- `Loot.removeItem()` может быть частью ground loot lifecycle;
- `NPCBagLootable.removeItem()` может использоваться как физическая часть companion transfer;
- отсутствие локального hook внутри wrapper допустимо только при доказанном внешнем identity lifecycle.

## 72.8. Группа G — LostInventory reconciliation

`LostInventoryIdentityBridge.reconcileLostItems()` — строка 751.

Метод проходит по слотам LostInventory и удаляет лишние физические units через `Items.j(slot)` в цикле. Это normalization/reconciliation, а не обычное пользовательское удаление.

**STATIC-CONFIRMED:** этот вызов удаляет физические предметы в процессе согласования LostInventory с ожидаемым набором данных.

**UNRESOLVED:** для окончательного вывода нужно проверить весь метод `reconcileLostItems()` и caller `finishRecover()`, чтобы доказать, что удаляемые физические units действительно являются excess copies, а не единственными экземплярами с валидным ItemRecord.

## 72.9. Сводная классификация всех 23 вызовов

| Категория | Количество callsites | Вывод |
|---|---:|---|
| Расходование предмета в UI | 3 | ClearSlot только если физический слот опустел |
| Drop из UI | 5 | ClearSlot по фактическому опустошению; non-stackable drop использует diagnostic bridge |
| Экипировка спутника | 1 | Identity swap сопровождает удаление source |
| Ground Loot merge | 3 | Merge source removal и destination rollback |
| Transfer rollback | 4 | Удаление exact destination slot после identity failure |
| Generic removeItem wrappers | 4 | Локального ItemManager hook нет; caller chain не закрыт |
| LostInventory reconciliation | 1 | Физическая нормализация; требуется полный branch review |
| Дубликаты/необъяснённые прямые вызовы | 0 | Все 23 callsites классифицированы на уровне назначения |

## 72.10. Новые выводы и открытые вопросы

1. **STATIC-CONFIRMED:** найдено ровно 23 прямых callsites `Items.j(I)V`; все 23 включены в таблицу §72.1.
2. **STATIC-CONFIRMED:** UI consumption paths не очищают ItemRecord при частичном расходовании stack; очистка выполняется только при пустом слоте.
3. **STATIC-CONFIRMED:** UI drop paths также проверяют фактическое опустошение слота до `clearSlot`.
4. **STATIC-CONFIRMED:** rollback paths удаляют точный destination slot и в соответствующих местах синхронизируют ItemRecord.
5. **STATIC-CONFIRMED:** четыре generic `removeItem()` wrappers не содержат локального identity cleanup/transfer hook.
6. **UNRESOLVED:** безопасность этих wrappers определяется их внешними caller chains. Нельзя объявлять их дефектными или безопасными до завершения census `Lootable.removeItem()`/`Loot.removeItem()`/`MapContainer.removeItem()`/`WorldContainer.removeItem()`.
7. **UNRESOLVED:** `LostInventoryIdentityBridge.reconcileLostItems()` требует branch-level проверки expected/excess quantities и сохранности валидных InstanceId.
8. **INFERENCE:** наиболее вероятная зона потенциально несопровождаемого физического удаления находится не в UI consumption/drop, а в общих remove wrappers, если существует caller, обходящий identity bridges.

## 72.11. Следующий этап

Продолжить без повторения уже выполненного census:

1. Построить полный caller census четырёх `removeItem(I)V` wrappers и всех интерфейсных/обфусцированных `Lootable.removeItem()` путей.
2. Для каждого caller установить порядок:
   - захват source owner/slot/itemId;
   - добавление destination;
   - перенос ItemRecord;
   - физическое удаление source;
   - rollback/failure path.
3. Отдельно закрыть `HeroEquipmentItemBridge` и все branches `CharacterInventory.a(I)Z`.
4. Завершить `LostInventoryIdentityBridge.reconcileLostItems()` и `finishRecover()`.
5. После этого перейти к оставшимся `CharacterSheet.a(I)` grant paths и динамическим наградам.

Код не менялся. APK не собирался. Runtime-тесты не выполнялись.

---

## C.3. Журнал изменений продолжения

| Версия | Дата | Изменение |
|---|---|---|
| CONTINUATION v1.0 | 2026-11-15 | Создан отдельный файл; добавлены §§71–72: полный direct callsite census `Items.c(II)V` и `Items.j(I)V`, классификация и следующий план |



# 73. `Lootable.removeItem(I)V` — интерфейсная цепочка TAKE

## 73.1. Контракт интерфейса

Файл: `smali/net/fdgames/GameEntities/Helpers/Lootable.smali`.

Интерфейс объявляет:

- `h()Items` — получить физический контейнер `Items`;
- `removeItem(I)V` — удалить предмет по slot index.

`removeItem(I)V` является абстрактным методом интерфейса. В текущем архиве найден один вызов интерфейсного метода:

- `smali/e/a/d/e/h.smali:4265`;
- метод `.method public a()V`;
- инструкция `invoke-interface {v0, v2}, Lootable->removeItem(I)V`.

Прямых invoke-вызовов `removeItem(I)V` на конкретные классы `Loot`, `MapContainer`, `NPCBagLootable` или `WorldContainer` не найдено. Это ожидаемо для данного UI-пути: вызов выполняется полиморфно через `Lootable`.

## 73.2. Все реализации интерфейса в текущем архиве

Python census по директиве `.implements Lootable` выявил пять реализаций:

| Реализация | `removeItem(I)V` | Физическое поведение |
|---|---|---|
| `GameEntities/Final/Loot.smali` | строки 542–552 | `items.j(slot)`, затем внутренний `z()` |
| `GameEntities/Final/MapContainer.smali` | строки 297–305 | `items.j(slot)` |
| `GameEntities/Helpers/NPCBagLootable.smali` | строки 234–246 | получает `NPC.bag()`, затем `items.j(slot)` |
| `GameWorld/WorldContainer.smali` | строки 271–291 | `items.j(slot)` с `REMOVE_BEGIN/REMOVE_DONE` diagnostics |
| `GameEntities/Helpers/Shop.smali` | строки 832–836 | no-op: немедленный `return-void` |

**STATIC-CONFIRMED:** все пять реализаций найдены. Четыре физически удаляют содержимое слота через `Items.j(I)V`; `Shop.removeItem()` ничего не удаляет.

Следствие: число прямых `Items.j(I)V` callsites (23) не включает Shop, поскольку его реализация — пустой метод. При этом вызов интерфейса из `CharacterWindow` может динамически попасть в любую из пяти реализаций.

## 73.3. Точный порядок TAKE в `e/a/d/e/h.smali`

Файл: `smali/e/a/d/e/h.smali`, метод `.method public a()V`, участок строк 4219–4295.

Для активного `Lootable` метод выполняет:

1. Получает `Items` через `Lootable.h()`.
2. Запускает `GroundLootPickupBridge.begin(sourceItems, sourceSlot, itemId)`.
3. Запускает `CompanionBagTransferBridge.begin(sourceItems, sourceSlot, itemId)`.
4. Запускает `ContainerToHeroTransferBridge.begin(sourceItems, sourceSlot, lootable, itemId)`.
5. Если ContainerToHero bridge активирован, пишет `TAKE_BEGIN`.
6. Выполняет физическое добавление в Hero через `Character.q(itemId)`.
7. Записывает результат `TAKE_DESTINATION_RESULT`.
8. При успешном add вызывает `ContainerToHeroTransferBridge.finish(...)`.
9. Если finish подтверждает identity path, записывает `TAKE_SOURCE_REMOVE_BEGIN`.
10. Вызывает `Lootable.removeItem(sourceSlot)` через интерфейс.
11. После физического удаления вызывает `CompanionBagTransferBridge.finish(...)`.
12. Записывает `TAKE_SOURCE_REMOVE_DONE`.
13. Вызывает `GroundLootPickupBridge.finish(...)`.
14. Записывает `TAKE_TRANSFER_FINISHED`.
15. В конце метода вызывает `cancel()` для трёх bridge-контекстов, чтобы сбросить незавершённое состояние.

**STATIC-CONFIRMED:** в этом конкретном TAKE call path `removeItem()` не вызывается до destination add и предварительной обработки identity bridge. Для `ContainerToHeroTransferBridge` identity transfer/validation выполняется до физического удаления source. Companion/GroundLoot bridges завершают свои контексты после `removeItem()`.

Это объясняет, почему в четырёх `removeItem()` wrappers нет собственного `ItemStatusManager.clearSlot()` или `transferSlot()`: identity lifecycle централизован на стороне вызывающего UI-метода и bridge-классов.

## 73.4. Матрица динамического dispatch

| Runtime-тип `Lootable` | Реализация `removeItem()` | Ожидаемый identity path в `CharacterWindow` |
|---|---|---|
| `Loot` | физическое удаление через `Items.j` | `GroundLootPickupBridge`; также проверяется `ContainerToHeroTransferBridge` |
| `MapContainer` | физическое удаление через `Items.j` | `ContainerToHeroTransferBridge` |
| `NPCBagLootable` | физическое удаление через `Items.j` из NPC bag | `CompanionBagTransferBridge`; также проверяется `ContainerToHeroTransferBridge` |
| `WorldContainer` | физическое удаление через `Items.j` | `ContainerToHeroTransferBridge` |
| `Shop` | no-op | Вызов bridge зависит от активного окна/owner resolution; физический remove в Shop отсутствует |

Последний столбец описывает bridge-проверки, присутствующие в caller, а не утверждает, что каждый bridge активируется для каждого runtime-типа. Каждый bridge проверяет собственный owner/path и может остаться неактивным.

## 73.5. Выводы и ограничения

1. **STATIC-CONFIRMED:** существует один интерфейсный callsite `Lootable.removeItem(I)V` в текущем Smali.
2. **STATIC-CONFIRMED:** интерфейс имеет пять реализаций: Loot, MapContainer, NPCBagLootable, WorldContainer, Shop.
3. **STATIC-CONFIRMED:** четыре реализации физически удаляют слот через `Items.j(I)V`; Shop является no-op.
4. **STATIC-CONFIRMED:** основной TAKE caller обрамляет интерфейсное удаление bridge-последовательностью и вызывает `removeItem()` только после успешного destination add и успешной предварительной проверки `ContainerToHeroTransferBridge.finish()`.
5. **INFERENCE:** отсутствие локального ItemManager hook внутри четырёх wrappers само по себе не является дефектом для этого TAKE path, поскольку identity перенос выполняется внешними bridges.
6. **UNRESOLVED:** нужно проверить все другие интерфейсные mutation methods (`a(I)V`, `b(I)Z`, `c(I)Z`, `d(I)Z`, `e(I)V`) и все callsites этих методов. Они могут представлять add/remove/consume пути, не проходящие через единственный `removeItem()` callsite.
7. **UNRESOLVED:** требуется отдельно проверить, может ли `CharacterWindow.a()V` дойти до Shop runtime-типа и какие bridges активируются в этом случае. Реализация Shop `removeItem()` no-op, поэтому нельзя трактовать успешный интерфейсный вызов как физическое удаление.
8. **UNRESOLVED:** этот раздел закрывает интерфейсную точку удаления в текущем TAKE path, но не весь `Lootable` call graph. Полный аудит add/replace/move интерфейсных методов остаётся открытым.

## 73.6. Следующий шаг

Продолжить интерфейсный census:

- получить полные реализации `Lootable.a(I)V`, `b(I)Z`, `c(I)Z`, `d(I)Z`, `e(I)V`;
- найти все invoke-interface callsites этих методов;
- сопоставить каждый caller с ItemManager bridges и физическими `Items` mutation methods;
- отдельно проверить scripted actions и world interactions, которые могут обращаться к конкретным контейнерам вне `CharacterWindow`.



# 74. Остальные mutation/predicate методы `Lootable`

## 74.1. Interface invoke census

Для текущего интерфейса `Lootable` проверены invoke-interface ссылки по точным дескрипторам:

| Метод интерфейса | Число invoke-interface callsites | Caller |
|---|---:|---|
| `a(I)V` | 1 | `e/a/d/e/h$m.result(Object)V`, line 68 |
| `b(I)Z` | 1 | `e/a/d/e/h.a(I)V`, line 1688 |
| `c(I)Z` | 1 | `e/a/d/e/h.l()V`, line 10186 |
| `d(I)Z` | 0 | Не вызывается через интерфейс в текущем архиве |
| `e(I)V` | 0 | Не вызывается через интерфейс в текущем архиве |
| `removeItem(I)V` | 1 | `e/a/d/e/h.a()V`, line 4265 |
| `h()Items` | 8 | UI, diagnostic helper и transfer paths |

В сумме интерфейсные вызовы `a/b/c/removeItem` представлены четырьмя mutation/predicate точками; `h()` — accessor, а не мутация.

## 74.2. `Lootable.a(I)V` — удаление по itemId

Реализации:

- `Loot.a(I)V` → `items.i(itemId)`;
- `MapContainer.a(I)V` → `items.i(itemId)`;
- `NPCBagLootable.a(I)V` → `npc.bag().i(itemId)`;
- `WorldContainer.a(I)V` → `items.i(itemId)`;
- `Shop.a(I)V` → no-op.

Единственный caller — `e/a/d/e/h$m.result(Object)V`, строка 68. Метод вложен в `CharacterWindow.a()V`.

Порядок в callback:

1. Получает itemId через enclosing `CharacterWindow.r()`.
2. Повторяет `Character.q(itemId)` до запрошенного количества.
3. После каждого успешного добавления вызывает `Lootable.a(itemId)`.
4. Если добавление не удалось, прекращает цикл.
5. После успешных операций обновляет окно.

`Character.q(itemId)` делегирует в `CharacterSheet.a(itemId)`, который вызывает `Hero backpack Items.a(itemId)`.

Критически важное условие входа в этот callback установлено в enclosing `CharacterWindow.a()`:

- перед созданием `h$m` код проверяет `Rules.f(itemId)`;
- если item не stackable, ветвь направляется в обычный immediate TAKE;
- `h$m` создаётся в ветви, где item stackable и текущее количество/запрошенное количество требует отдельного подтверждения.

`Rules.f(itemId)` в текущем `Items` используется как stackable predicate: при true `Items.j/i` уменьшают `stackUnits`, когда в слоте больше одной единицы.

**STATIC-CONFIRMED:** единственный `Lootable.a(I)V` caller — bulk quantity callback для stackable item. Он добавляет одну единицу в Hero и удаляет одну единицу по itemId из Lootable.

**INFERENCE, strongly supported by branch structure:** этот callback не является путём переноса eligible non-stackable item. Следовательно, отсутствие InstanceId transfer hook в `h$m.result()` само по себе не образует потерю InstanceId для штатного пути, при условии что `Rules.f()` и ветвление остаются такими, как в текущем Smali.

Ограничение: это статическое доказательство достижимости по текущей ветви, а не runtime-тест bulk pickup.

## 74.3. `Lootable.b(I)Z` — добавление одного item

Реализации:

- `Loot.b(I)Z` → `items.a(itemId)`;
- `MapContainer.b(I)Z` → `items.a(itemId)`;
- `NPCBagLootable.b(I)Z` → `npc.bag().a(itemId)`;
- `WorldContainer.b(I)Z` → `items.a(itemId)` плюс `WorldContainerDebugLog`;
- `Shop.b(I)Z` — отдельная логика магазина: добавляет item в свой Items и затем выполняет дополнительные проверки/пересчёты.

Единственный interface caller — `e/a/d/e/h.a(I)V`, строка 1688, ветка `STORE_TO_CONTAINER`.

Порядок для non-shop container path:

1. Получает `Lootable.h()` и destination Items.
2. Получает Hero backpack.
3. Запускает `HeroToCompanionTransferBridge.begin(...)`.
4. Запускает `ContainerItemIdentityTransfer.begin(heroBackpack, destinationItems, sourceSlot, lootable)`.
5. Вызывает `Lootable.b(itemId)`.
6. При успешном add вызывает `ContainerItemIdentityTransfer.finish(...)`.
7. Только после успешного identity finish физически удаляет source из Hero через `Items.i(sourceSlot)`.
8. Вызывает `HeroToCompanionTransferBridge.finish(...)`.
9. При add failure отменяет оба bridge-контекста.

Для shop sale предусмотрена отдельная ветка: `ShopSaleItemRecordBridge.removeSoldItem(...)` очищает/обрабатывает запись продаваемого предмета до физического удаления из Hero; она не использует `Lootable.b(I)Z` как обычный container deposit.

**STATIC-CONFIRMED:** единственный `Lootable.b(I)Z` caller, который добавляет предмет в контейнер, обрамлён `ContainerItemIdentityTransfer` и `HeroToCompanionTransferBridge`. Source физически удаляется только после успешного destination add и успешного identity finish.

**Связь с §69:** это pre-removal transactional pattern. Подробные проверки destination slot и rollback остаются в §69 и `ContainerItemIdentityTransfer`.

## 74.4. `Lootable.c(I)Z` — проверка возможности добавления

Реализации:

- `Loot.c(I)Z` → `items.b(itemId)`;
- `MapContainer.c(I)Z` → `items.b(itemId)`;
- `NPCBagLootable.c(I)Z` → `npc.bag().b(itemId)`;
- `WorldContainer.c(I)Z` → `items.b(itemId)`;
- `Shop.c(I)Z` → всегда false.

`Items.b(itemId)` не выполняет add/remove. Метод проверяет возможность принять item с учётом свободного слота и stackable merge possibility.

Единственный interface caller — `e/a/d/e/h.l()V`, строка 10186. Результат используется для включения/отключения UI-кнопки `STORE_CONTAINER`.

**STATIC-CONFIRMED:** это capacity/eligibility predicate, а не физическая мутация. Вызов не требует ItemRecord transfer.

## 74.5. `Lootable.d(I)Z` и `Lootable.e(I)V`

В текущем архиве:

- interface declaration существует;
- `Shop` имеет реализации `d(I)Z` и `e(I)V`;
- остальные четыре Lootable реализации не имеют этих методов;
- invoke-interface callsites для обоих методов не найдены.

`Shop.d(I)Z` является магазинной проверкой допустимости продажи/типа предмета; `Shop.e(I)V` записывает `owner_ID`. Поскольку interface callsites отсутствуют, эти методы не участвуют в текущем обнаруженном `CharacterWindow` mutation call graph.

**STATIC-CONFIRMED:** отсутствие invoke-interface callsites не доказывает отсутствие вызовов через конкретный класс или reflection, но в текущем Smali прямые interface paths не обнаружены.

## 74.6. Обновлённая классификация `Lootable`

| Метод | Семантика в текущих реализациях | Identity consequence |
|---|---|---|
| `a(I)V` | Удалить единицу по itemId (`Items.i`); Shop no-op | В единственном caller используется stackable bulk path; InstanceId не требуется |
| `b(I)Z` | Добавить item (`Items.a`); Shop имеет отдельную реализацию | Единственный container deposit caller обрамлён identity bridges |
| `c(I)Z` | Проверить возможность добавления (`Items.b`); Shop false | Predicate, не меняет ItemRecord |
| `d(I)Z` | Shop-specific eligibility predicate | Нет invoke-interface callsite |
| `e(I)V` | Shop owner_ID setter | Нет invoke-interface callsite |
| `removeItem(I)V` | Удалить конкретный slot через `Items.j`; Shop no-op | Единственный TAKE caller обрамлён transfer bridges |
| `h()` | Вернуть backing Items | Accessor; сам по себе не меняет состояние |

## 74.7. Выводы

1. **STATIC-CONFIRMED:** интерфейсный `Lootable` call graph текущего Smali имеет один caller для `a(I)V`, один для `b(I)Z`, один для `c(I)Z`, один для `removeItem(I)V`.
2. **STATIC-CONFIRMED:** `a(I)V` вызывается из quantity callback `h$m`, который достигается в stackable branch.
3. **STATIC-CONFIRMED:** `b(I)Z` вызывается из container deposit branch, где до add запускаются `ContainerItemIdentityTransfer` и `HeroToCompanionTransferBridge`; source removal происходит после успешного identity finish.
4. **STATIC-CONFIRMED:** `c(I)Z` используется для UI-проверки возможности STORE, не выполняя мутацию.
5. **STATIC-CONFIRMED:** `d(I)Z` и `e(I)V` не имеют invoke-interface callsites в текущем архиве.
6. **INFERENCE:** обнаруженные interface mutation paths не показывают нового несопровождаемого переноса eligible non-stackable предметов; однако это заключение ограничено текущими callsites и branch conditions.
7. **UNRESOLVED:** scripted actions и world interactions могут вызывать конкретные методы контейнеров напрямую, без интерфейсных invoke. Их census остаётся открытым.

## 74.8. Следующий проход

1. Найти прямые вызовы `Lootable` implementation methods по конкретным class descriptors, включая obfuscated aliases.
2. Проверить scripted actions, quest rewards и world interactions на прямые `Items.a/i/j` и container method calls.
3. Закрыть `CharacterSheet.a(I)` и все прочие Hero grants, которые могут создавать eligible non-stackable предметы.
4. После этого перейти к persistence/restore и LostInventory reconciliation.



# 75. `CharacterSheet.a(I)Z` — общий путь добавления предмета в Hero backpack

## 75.1. Семантика метода

Файл: `smali/net/fdgames/GameEntities/CharacterSheet/CharacterSheet.smali`, строки 2556–2641.

Текущая реализация:

1. Получает глобальный `GameData.backpack`.
2. Вызывает `Items.a(itemId)`.
3. Если add успешен, возвращает `true`.
4. Если add неуспешен (нет свободного слота), получает координаты игрока и вызывает `GameLevel.a(x, y, itemId)`, то есть отправляет предмет на землю.
5. Пишет предупреждение `inventory full, item was dropped to the ground!`.
6. Для предметов с отрицательным `Rules.Item.value` может показать диалог `WARNING_DROPPED`.
7. Возвращает результат исходного `Items.a(itemId)`.

Внутри самого `CharacterSheet.a(I)Z` отсутствуют прямые вызовы:

- `ItemOwnerRegistry.bindItems`;
- `ItemStatusManager.getInstanceId/createRecord`;
- `RewardItemIdentityBridge`;
- `HeroItemManagerBridge.sync`;
- transfer bridges.

**STATIC-CONFIRMED:** метод является универсальной физической точкой добавления itemId в Hero backpack, но не выполняет самостоятельную identity-регистрацию.

## 75.2. Что происходит внутри `Items.a(I)Z`

`Items.a(I)Z` — тонкая обёртка:

```smali
const/4 v0, 0x1
invoke-virtual {p0, p1, v0}, Items->a(II)Z
```

Для non-stackable item метод `Items.a(II)Z`:

1. Выбирает первый свободный slot через `Items.b()`.
2. Записывает itemId и units=1.
3. Вызывает диагностические boundary/flow logger.
4. Вызывает только четыре lifecycle callbacks:
   - `GroundLootPickupBridge.onBackpackNewSlot`;
   - `CompanionBagTransferBridge.onBackpackNewSlot`;
   - `HeroToCompanionTransferBridge.onCompanionNewSlot`;
   - `TakeAllIdentityTransfer.onBackpackNewSlot`.

`RewardItemIdentityBridge` и общий `HeroItemManagerBridge.sync` из `Items.a(II)Z` не вызываются.

Для stackable item, если уже существует подходящий stack, метод увеличивает `stackUnits` и не создаёт новый слот. Если создаётся новый слот, transfer callbacks вызываются только в non-stackable ветви.

**STATIC-CONFIRMED:** универсального post-add hook, который регистрирует любой новый eligible non-stackable Hero item, в `Items.a(I)/a(II)` нет. Identity callbacks срабатывают только при активном состоянии соответствующих transfer contexts.

## 75.3. Полный direct callsite census

По точному дескриптору `CharacterSheet->a(I)Z` найдено **19 invoke-call sites**. Дополнительно найден один annotation reference в `CharacterSheet$a.smali`, который не является вызовом.

| № | Caller | Строка | Контекст | Предварительная классификация |
|---:|---|---:|---|---|
| 1–13 | `Final/Player.smali`, `C0()V` | 874, 887, 899, 911, 924, 934, 946, 959, 969, 981, 994, 1004, 1016 | Выдача стартовых предметов в зависимости от класса героя | Constructor initialization |
| 14 | `Final/Player.smali`, `q(I)Z` | 6545 | Добавление предмета в ходе Player item-take path, затем OnTake conditions/actions и dynamic quest handling | Pickup/TAKE |
| 15 | `Final/Player.smali`, `y0()V` | 7235 | После сброса backpack выдаёт itemId `0x1f5` | Reset/reinitialization |
| 16 | `Character.smali`, `q(I)Z` | 15558 | Универсальная делегация в `CharacterSheet.a(I)Z` | CharacterWindow TAKE |
| 17 | `ScriptedAction.smali` | 4561 | Циклическая выдача itemId из аргументов scripted action | Script grant |
| 18 | `ScriptedAction.smali` | 4705 | Одиночная выдача itemId из scripted action | Script grant |
| 19 | `Helpers/Patching.smali` | 867 | Выдача itemId `0xa3d` после проверки/обновления `know_lifeextension` | Special progression grant |

Количество 19 относится только к invoke-инструкциям. Оно исправляет предварительную оценку 17 из рабочего плана: прежний подсчёт был неполным.

## 75.4. Constructor starter items: `Player.C0()V`

`Player.C0()` вызывается из конструктора `Player.<init>(PlayerCreation)` — `Player.smali:455`.

Метод выдаёт набор предметов по ветви `CharacterClass.ordinal()`. Вызовы `CharacterSheet.a(I)Z` в нём имеют следующие literal item IDs:

- общая ветвь: `0x9d3`;
- одна class branch: `0x12c`, `0x12d`, `0x172`;
- другая: `0x64`, `0x65`, `0x1f9`;
- другая: `0x64`, `0x65`, `0x1f6`;
- другая: `0x64`, `0x65`, `0x1f7`.

Некоторые ветви после выдачи предмета вызывают `CharacterInventory.a(0)Z`, то есть отдельно выполняют экипировку слота.

### Важная компенсация после конструктора

`GameData` создаёт новый `Player`, присваивает его в `GameData.player`, а сразу после возврата из конструктора вызывает:

`HeroItemManagerBridge.sync(backpack, player.sheet.inventory, player.sheet)`

Текущий порядок в `GameData.smali:1277–1286`:

1. `new Player`;
2. `Player.<init>()`, внутри которого вызывается `C0()`;
3. присвоение `GameData.player`;
4. `HeroItemManagerBridge.sync(...)`.

**STATIC-CONFIRMED:** starter grants внутри `C0()` не получают ItemRecord непосредственно в момент `CharacterSheet.a(I)`, но сразу после завершения конструктора проходят через общий Hero sync. Поэтому сам по себе этот конкретный startup path не является доказанным permanent identity-loss path.

**UNRESOLVED:** runtime-подтверждение, что все фактические class starter items из текущих игровых данных являются корректно классифицированными и получают InstanceId только для eligible non-stackable, остаётся отдельной проверкой. Статический вызов sync установлен, его фактический результат в игре здесь не тестировался.

## 75.5. `Player.y0()V` — reset/reinitialization

В `Player.y0()`:

1. Hero backpack и CharacterInventory bind-ятся к owner `HERO/PLAYER`;
2. старый CharacterInventory owner очищается;
3. создаётся новый `CharacterInventory`;
4. очищается backpack через `Items.a()`;
5. выдаётся itemId `0x1f5` через `CharacterSheet.a(I)`;
6. выполняется `HeroItemManagerBridge.sync(backpack, inventory, sheet)`.

**STATIC-CONFIRMED:** grant `0x1f5` следует после явного reset и до немедленного Hero sync. Это не открытый путь без последующей identity reconciliation.

## 75.6. `Player.q(I)Z` и TAKE ALL

`Player.q(I)Z`:

1. проверяет существование item через `Rules.c(itemId)`;
2. вызывает `CharacterSheet.a(itemId)`;
3. если add успешен, проверяет `OnTakeconditions`;
4. выполняет `OnTake` actions;
5. обрабатывает связанные dynamic quest variables.

Единственные прямые callers `Player.q(I)Z` в текущем архиве — две инструкции внутри `Items.h()V`, то есть TAKE ALL.

Перед каждой попыткой `Player.q(itemId)` `Items.h()` вызывает:

`TakeAllIdentityTransfer.beginItem(sourceItems, sourceSlot, itemId)`.

После завершения цикла вызывает `TakeAllIdentityTransfer.finishItem(...)`, и только после успешного результата физически очищает source slot.

**STATIC-CONFIRMED:** Player.q path из TAKE ALL имеет активный identity transfer context. Сам `CharacterSheet.a(I)` не создаёт InstanceId, но destination callback и `TakeAllIdentityTransfer.finishItem()` выполняют перенос записи из source Loot в Hero backpack.

Ограничение: это заключение относится к обнаруженным двум callsites в `Items.h()`. Оно не доказывает, что другой будущий caller `Player.q()` автоматически получит тот же bridge lifecycle.

## 75.7. `Character.q(I)Z` и CharacterWindow TAKE

`Character.q(I)Z` — тонкая обёртка над `CharacterSheet.a(I)Z`.

Четыре callsites `Character.q(I)` обнаружены в `e/a/d/e/h.smali`, `h$l.smali`, `h$m.smali`. Они принадлежат одному CharacterWindow TAKE UI path:

- immediate TAKE;
- quantity/stackable callbacks;
- связанные варианты обработки контейнерного предмета.

В enclosing `CharacterWindow.a()` перед вызовом добавления запускаются `GroundLootPickupBridge`, `CompanionBagTransferBridge`, `ContainerToHeroTransferBridge`. Для container TAKE destination identity transfer проверяется до физического source removal; для GroundLoot/Companion transfer завершающие bridge методы вызываются после source removal.

**STATIC-CONFIRMED:** CharacterWindow caller не является голым вызовом `Character.q()` без transfer context. Он обрамлён bridge lifecycle, описанным в §§73–74.

## 75.8. ScriptedAction grants

Два прямых вызова `CharacterSheet.a(I)Z` находятся в `ScriptedAction.smali`:

- строка 4561 — цикл, который многократно добавляет один itemId, разобранный из аргументов action;
- строка 4705 — одиночная выдача itemId.

В этих двух callsites непосредственно перед/после `CharacterSheet.a(I)` не найдено вызовов:

- `RewardItemIdentityBridge.onRewardAdded`;
- `HeroItemManagerBridge.sync`;
- `ItemOwnerRegistry.bindItems`;
- специализированного transfer bridge.

Вызов `CharacterSheet.a(I)` приводит к `Items.a(I)`, где non-stackable callbacks выполняются только если соответствующий transfer context уже активен. В этих двух ScriptedAction callsites создание такого context не видно.

**STATIC-CONFIRMED:** оба scripted grant callsites не имеют локального identity bridge или post-add sync.

**INFERENCE:** если scripted action выдаёт eligible non-stackable item вне другого заранее активированного transfer context, физический слот будет создан без немедленного ItemRecord/InstanceId. Более поздний Hero sync (например, при открытии Grimoire) может обнаружить этот слот и создать запись, но до этого момента идентичность не гарантирована.

**UNRESOLVED:** не установлены полный список script opcodes, реальные quest/script callsites и точные item IDs, которые передаются в этих действиях. Нужна отдельная классификация игровых TXT/quest scripts и проверка stackability каждого фактически используемого ID.

## 75.9. Special progression grant в `Patching.smali`

В `Patching.smali:847–867`:

1. Проверяется game variable `know_lifeextension`.
2. При нужном значении variable сбрасывается/обновляется.
3. Получается текущий `GameData.player.sheet`.
4. В `CharacterSheet.a(I)` передаётся literal itemId `0xa3d`.

В этом участке не обнаружен вызов `RewardItemIdentityBridge`, `HeroItemManagerBridge.sync` или `ItemOwnerRegistry.bindItems`.

**STATIC-CONFIRMED:** это отдельный прямой grant path, не проходящий через `Reward.b()`.

**UNRESOLVED:** без актуального Items data source нельзя утверждать, что itemId `0xa3d` является eligible non-stackable. Также не установлен ближайший последующий Hero sync относительно этого patch path. Поэтому он остаётся кандидатом для проверки, а не доказанным InstanceId loss.

## 75.10. Почему `Reward.b()` не закрывает общий grant gap

`Reward.b()` имеет отдельный hook:

1. запоминает первый свободный slot через `Items.b()`;
2. вызывает `Items.a(itemId)`;
3. после успешного add вызывает `RewardItemIdentityBridge.onRewardAdded(backpack, itemId, predictedSlot)`.

`RewardItemIdentityBridge`:
- пропускает stackable;
- проверяет фактический itemId в predicted slot;
- bind-ит backpack как `HERO/PLAYER`;
- вызывает `ItemStatusManager.getInstanceId()` для eligible non-stackable.

В текущем архиве единственный вызов `RewardItemIdentityBridge.onRewardAdded()` находится в `Rules/Reward.smali`.

**STATIC-CONFIRMED:** reward-table path покрыт специальным hook, но этот hook не встроен в общий `CharacterSheet.a(I)` или `Items.a(I)`. ScriptedAction и Patching не наследуют его автоматически.

## 75.11. Обновление finding F-019

F-019 в основном аудите: **General CharacterSheet.a(I) Hero grants don't immediately register eligible non-stackable**.

Уточнённый статус:

- **STATIC-CONFIRMED:** `CharacterSheet.a(I)` не выполняет identity registration сам по себе.
- **STATIC-CONFIRMED:** `Items.a(I)` не имеет общего post-add identity hook; callbacks обслуживают только активные transfer contexts.
- **CLOSED BY EXISTING FLOW:** Player constructor starter items (`C0`) — после конструктора выполняется `HeroItemManagerBridge.sync`.
- **CLOSED BY EXISTING FLOW:** `Player.y0()` grant — sync выполняется сразу после выдачи.
- **CLOSED BY EXISTING FLOW:** `Player.q()` из TAKE ALL — есть `TakeAllIdentityTransfer` context.
- **CLOSED BY EXISTING FLOW:** `Character.q()` из CharacterWindow — есть transfer bridge lifecycle.
- **OPEN / CONFIRMED STATIC GAP:** два ScriptedAction grant callsites не имеют локального bridge/sync.
- **OPEN / ELIGIBILITY UNRESOLVED:** `Patching` выдаёт itemId `0xa3d` без локального bridge/sync; stackability и последующая синхронизация не подтверждены.
- **OPEN / RUNTIME TIMING:** не проверено, успевает ли другой lifecycle hook синхронизировать scripted grants до любого обмена/перемещения/сохранения.

F-019 не следует трактовать как утверждение, что все 19 callsites теряют InstanceId. Точный вывод: общий grant method не обеспечивает identity; часть его callers имеет внешнее покрытие, а ScriptedAction/Patching остаются непокрытыми или недоказанными.

## 75.12. Следующие проверки

1. Получить актуальные игровые data/TXT-файлы для `itemId=0xa3d` и item IDs, передаваемых ScriptedAction.
2. Найти script/quest data callsites и определить, какие opcode branches реально выдают предметы.
3. Проверить порядок сохранения/первого Hero sync после scripted grants: возможен ли доступ к предмету до sync.
4. Проверить `GameLevel.a(III)` и `GroundLootIdentitySeed` для ветви `CharacterSheet.a(I)` при полном рюкзаке.
5. После установления реальных eligible grant IDs провести runtime-тест: ScriptedAction grant → не открывать Grimoire → переместить/обменять/сохранить предмет → проверить InstanceId.

Никаких изменений Smali не вносилось. APK не собирался и не тестировался.

---

# 76. `CharacterSheet.a(I)Z` — сводная карта покрытия

| Caller family | Количество прямых callsites | Identity coverage | Статус |
|---|---:|---|---|
| Player constructor `C0()` | 13 | `GameData` вызывает Hero sync после завершения Player constructor | STATIC-CONFIRMED covered |
| Player `q(I)` | 1 | TAKE ALL context в `Items.h()` | STATIC-CONFIRMED covered |
| Player `y0()` | 1 | bind/reset + Hero sync после grant | STATIC-CONFIRMED covered |
| Character `q(I)` | 1 | CharacterWindow transfer contexts | STATIC-CONFIRMED covered |
| ScriptedAction | 2 | Локального identity bridge/sync нет | STATIC-CONFIRMED gap; runtime reachability pending |
| Patching | 1 | Локального identity bridge/sync нет | STATIC-CONFIRMED gap; item eligibility pending |
| Annotation reference | 1 | Не runtime callsite | Excluded from count |

**Итог:** 19 прямых вызовов, 18? Нет: по группам 13 + 1 + 1 + 1 + 2 + 1 = **19**. Один annotation reference исключён.



# 77. Overflow path `CharacterSheet.a(I)Z` → Ground Loot

## 77.1. Call graph

При неудачном `Items.a(itemId)` внутри `CharacterSheet.a(I)Z` предмет не просто теряется и не остаётся в промежуточном состоянии. Метод вызывает:

`GameLevel.a(playerX + 0x20, playerY + 0x20, itemId)`

В текущем Smali `GameLevel.a(III)V` выполняет:

1. `new Loot(x, y, itemId)`;
2. `GameLevelData.a(Loot)`.

В `GameLevelData.a(Loot)` порядок следующий:

1. добавляет Loot object в `GameLevelData.loots`;
2. вызывает `GroundLootBridge.bindLoot(loot)`;
3. вызывает `TakeAllIdentityTransfer.onGroundLootCreated(loot)`;
4. вызывает `DropIdentityDiagnostic.onGroundLootCreated(loot)`;
5. вызывает `GroundLootIdentitySeed.onLootBound(loot)`;
6. пишет `GROUND_LOOT_CREATED`.

## 77.2. Fallback identity seed

`GroundLootIdentitySeed.onLootBound(Loot)`:

- получает backing `Items` через `Loot.h()`;
- проходит все 20 слотов;
- пропускает пустые слоты;
- проверяет `ItemStatusManager.isStackableItem(itemId)`;
- для non-stackable вызывает `ItemStatusManager.getInstanceId(items, slot, itemId)`.

Вызов намеренно расположен после `GroundLootBridge.bindLoot`, `TakeAllIdentityTransfer.onGroundLootCreated` и `DropIdentityDiagnostic.onGroundLootCreated`, чтобы сначала дать pending drop/TAKE transfer contexts возможность перенести уже существующий ItemRecord, и только затем создавать fallback identity для предметов без записи.

**STATIC-CONFIRMED:** при полном Hero backpack и неудачном `CharacterSheet.a(I)` item создаётся как отдельный Ground Loot object, который регистрируется в `GameLevelData`; после owner binding и pending transfer hooks выполняется fallback identity seed для eligible non-stackable.

## 77.3. Все текущие callers `GameLevel.a(III)V`

В текущем архиве найдено шесть прямых callsites:

| Caller | Строка | Назначение |
|---|---:|---|
| `e/a/d/e/h.smali` | 2577 | CharacterWindow drop |
| `CharacterSheet.smali` | 2587 | Автоматический drop при полном Hero backpack |
| `GrimoireCompanionGearV5.smali` | 3314 | Companion Grimoire drop |
| `GrimoireGearV5.smali` | 8854 | Hero Grimoire drop |
| `LostInventoryIdentityBridge.smali` | 602 | LostInventory overflow drop |
| `LostInventoryIdentityBridge.smali` | 636 | LostInventory recovery overflow |

Все шесть сходятся на `GameLevelData.a(Loot)`, а значит используют одну последовательность Ground Loot bind/identity seed. Различается то, какие pending bridge contexts активны в момент создания Loot.

## 77.4. Границы вывода

1. **STATIC-CONFIRMED:** автоматический overflow drop из `CharacterSheet.a(I)` не обходит Ground Loot identity lifecycle.
2. **STATIC-CONFIRMED:** fallback seed выполняется после transfer-specific callbacks, а не до них.
3. **INFERENCE:** если исходный backpack slot был корректно зарегистрирован и активный transfer bridge распознал drop, существующий InstanceId может быть перенесён; если записи не было, fallback создаст новую identity для eligible non-stackable.
4. **UNRESOLVED:** runtime-проверка overflow для `CharacterSheet.a(I)` не выполнялась. Также не доказано, что каждый caller `GameLevel.a(III)` корректно устанавливает/сбрасывает свой pending context.
5. **UNRESOLVED:** `GroundLootCapacityGuard` не вызывается из этих шести callsites. Он остаётся отдельным вопросом F-008: текущая identity seed цепочка не доказывает, что лимит Ground Loot соблюдается.

## 77.5. Влияние на F-019

Автоматический overflow drop больше не считается непокрытым путём выдачи: он проходит `GroundLootIdentitySeed`.

Открытая часть F-019 остаётся ограничена успешными Hero backpack grants из ScriptedAction и Patching, когда:
- add в backpack успешен;
- не активен подходящий transfer context;
- нет немедленного `HeroItemManagerBridge.sync`;
- предмет является eligible non-stackable.

---



# 78. ScriptedAction: exact `GainItems` / `GainItem` opcodes

## 78.1. Opcode-to-branch mapping

В `ScriptedAction.smali` packed-switch table (`:pswitch_data_0`, строки 6877–6900) связывает numeric opcode с branch label. В текущем срезе:

- opcode `0x4` → `:pswitch_61` → display/string form `GainItem#...`;
- opcode `0x7` → `:pswitch_5e` → display/string form `GainItems#...`.

Это сопоставление следует непосредственно из порядка entries в `.packed-switch 0x0`, а не из внешнего deobf reference.

## 78.2. `GainItems` — opcode 0x7

Execution branch: `ScriptedAction.smali:4529–4565`.

1. Разделяет `data` по запятой.
2. Читает первый аргумент как loop bound.
3. Читает второй аргумент как itemId.
4. Получает `GameData.player.sheet`.
5. В цикле вызывает `CharacterSheet.a(itemId)`.
6. После цикла пишет запись в `GameLog`.

Loop condition использует `if-gt currentIndex, firstArgument`; индекс начинается с нуля. Следовательно, при literal bound `N` цикл проходит индексы `0..N` включительно, то есть выполняет до `N+1` попыток добавления, если не прерывается иной логикой.

**STATIC-CONFIRMED:** `GainItems` — множественная scripted выдача, и её execution path непосредственно вызывает общий `CharacterSheet.a(I)Z` без `RewardItemIdentityBridge` или локального `HeroItemManagerBridge.sync`.

**UNRESOLVED:** без полного анализа parser/producer `ScriptedAction.data` нельзя утверждать, что первый аргумент задуман авторами как количество, а не максимальный индекс. Фактическая реализация использует inclusive loop. При аудите TXT scripts нужно сверить реальные значения и ожидания контента.

## 78.3. `GainItem` — opcode 0x4

Execution branch: `ScriptedAction.smali:4680–4707`.

Порядок:

1. Получает `GameData.log`.
2. Парсит `data` как integer itemId.
3. Вызывает `GameLog.b(itemId)`.
4. Получает `GameData.player.sheet`.
5. Вызывает `CharacterSheet.a(itemId)`.

**STATIC-CONFIRMED:** `GainItem` — одиночная scripted выдача itemId. Перед `CharacterSheet.a(I)` есть вызов GameLog, но нет identity bridge, owner bind или Hero sync.

## 78.4. Scripted grant gap подтверждён точнее

Теперь F-019 можно привязать к двум именованным script operations:

- `GainItems#...` (`opcode 0x7`);
- `GainItem#...` (`opcode 0x4`).

Это не абстрактные неизвестные callers: оба являются явными действиями ScriptedAction и оба вызывают `CharacterSheet.a(I)Z`.

Если предмет stackable, отдельный InstanceId не требуется. Если предмет eligible non-stackable и успешный add создаёт новый Hero backpack slot, в этих ветвях отсутствует немедленный identity hook. В отличие от `Reward.b()`, здесь не вызывается `RewardItemIdentityBridge`.

**STATIC-CONFIRMED:** скриптовые операции не имеют локальной identity-регистрации.

**INFERENCE:** они могут создавать временно неидентифицированные eligible non-stackable items до следующего Hero sync. Это потенциально опасно, если между grant и sync предмет будет перемещён, обменян, выброшен или состояние будет сохранено.

**UNRESOLVED:** для определения реальной достижимости и масштаба требуется проверить все игровые script/quest data, содержащие `GainItem#` и `GainItems#`, и классифицировать их item IDs по текущему Items data source.


# 79. LostInventory: complete identity lifecycle for Lose / Recover

## 79.1. Scope and exact hook graph

The current archive contains one caller for each top-level lifecycle hook in `LostInventoryIdentityBridge`, all inside `Player.smali`:

| Game method | Hook | Exact location | Purpose |
|---|---|---:|---|
| `Player.F0()V` | `onLoseBegin(Player)` | 1203 | Capture old Hero backpack/inventory references and bind them to canonical HERO owner before copying |
| `Player.F0()V` | `onLoseBackpackReady()` | 1216 | Bind newly allocated Lost Backpack and clear stale slot records |
| `Player.F0()V` | `onLoseEquipmentReady()` | 1284 | Bind newly allocated Lost Equipment and clear stale slot records |
| `Player.F0()V` | `onLoseCopied(Player)` | 1484 | Clear remaining records on old Hero sources, then bind replacement Hero containers |
| `Player.J0()V` | `beginRecover()` | 1640 | Capture Lost source objects and bind source/destination owners before recovery |
| `Player.J0()V` | `recoverAdd(...)` | 1686, 1757 | Add one Lost slot to Hero backpack and transfer exact identity when possible |
| `Player.J0()V` | `recoverOverflow(...)` | 1702, 1773 | Drop failed recovery units to world Loot, preserving exact identity where available |
| `Player.J0()V` | `finishRecover()` | 1826 | Reconcile old Lost source objects and retain only still-valid identity-bearing leftovers |

**STATIC-CONFIRMED:** the Lose and Recover lifecycle is not a loose collection of helper calls. The two game methods are explicitly bracketed by begin/ready/copy or begin/add/overflow/finish hooks. The hooks are called once at the indicated lifecycle boundaries, while per-slot operations are called inside the game's existing loops.

## 79.2. Lose path: capture before replacement, bind destinations before copy

`Player.F0()V` calls `onLoseBegin(this)` before allocating either Lost container. The bridge:

1. Clears its static references to any previous captured objects.2. Clears canonical `LOST_BACKPACK/PLAYER` and `LOST_EQUIPMENT/PLAYER` owners.
3. Reads `GameData.backpack` and the current `Player.sheet.inventory` and stores the exact object references.
4. Calls `ensureBoundItems` for both old Hero objects under `HERO/PLAYER`.
5. Emits `F0_CAPTURE_BACKPACK` and `F0_CAPTURE_INVENTORY` diagnostic snapshots.

The game then allocates a new Lost Backpack and invokes `onLoseBackpackReady()`. It copies the 20 physical backpack slots through `copyBackpackSlot(...)`, then replaces the Hero backpack. Later it allocates Lost Equipment, invokes `onLoseEquipmentReady()`, copies equipment slots through `copyEquipmentSlot(...)`, and replaces `CharacterInventory`.

`onLoseCopied(Player)` runs only after the old backpack and equipment copies and the new `CharacterInventory` allocation. It:

- dumps pre-clear snapshots of the old Hero objects;
- clears residual records on the captured old backpack for slots `0..19` and equipment keys `100..111`;
- also clears those ranges on the captured old CharacterInventory object;
- binds the replacement `GameData.backpack` and replacement `CharacterInventory` to `HERO/PLAYER`;
- clears the bridge's captured old Hero references.

**STATIC-CONFIRMED:** the bridge deliberately binds the exact pre-Lose source objects before any slot identity lookup. It does not rely on the newly allocated containers being the same Java objects as the save-restored containers.

**STATIC-CONFIRMED:** after copying, residual source records are cleared from both possible Hero owner objects. This accounts for the fact that persistence restore can have placed canonical Hero records under either the backpack object or the CharacterInventory object, depending on the earlier binding path.

**UNRESOLVED:** the complete per-slot semantics of `copyBackpackSlot` and `copyEquipmentSlot` still need a separate line-by-line cross-check against the corresponding original `Player.F0()` physical copy operations, including all item categories and failure branches. This section establishes the lifecycle order, not a blanket claim that every individual copy succeeds.

## 79.3. Recover path: exact tracked transfer and untracked fallback

`Player.J0()V` invokes `beginRecover()` before iterating Lost Backpack and Lost Equipment. `beginRecover()` captures the exact current Lost container references, binds them as `LOST_BACKPACK/PLAYER` and `LOST_EQUIPMENT/PLAYER`, and ensures the current Hero backpack is bound as `HERO/PLAYER`.

For each non-empty source slot, the game calls `recoverAdd(source, slot, itemId, units, heroBackpack)`.

### Tracked, exact non-stackable record

When a source `ItemRecord` exists, the item is non-stackable, and `record.itemId == itemId`, `recoverAdd`:

1. Captures the first free Hero backpack slot using `Items.b()` immediately before the add.
2. Verifies that this slot is physically empty and clears any stale record at that exact destination slot.
3. Calls the original `Items.a(itemId, units)` operation.
4. Verifies that the captured destination slot now contains the expected `itemId`.
5. Calls `ItemStatusManager.transferSlotIfMatches(source, sourceSlot, itemId, destination, destinationSlot)`.
6. Returns success only if that exact identity transfer succeeds.
7. If identity transfer fails after the physical add, removes the exact destination slot with `Items.j(slot)`, clears its record, and returns false.

If the backpack is full, it calls the original `Items.a(itemId, units)` once to preserve the game's normal failure behavior, then returns false.

**STATIC-CONFIRMED:** the tracked non-stackable branch does not guess the destination after insertion. It captures the first-free slot before the add, verifies the physical item afterward, and transfers the record only to that exact slot.

**STATIC-CONFIRMED:** if the identity transfer fails after a successful physical add, the bridge rolls back the exact destination slot rather than leaving a duplicate physical item without its source identity.

### Missing, stale, or stackable record

If no source record exists, or the record's itemId does not match, or the item is stackable, the bridge follows the fallback path:

- A stale record is cleared from the source slot when one exists but does not exactly describe the item being recovered.
- For an untracked non-stackable item, the first-free destination slot is identified and any stale record there is cleared before the original add.
- For stackables, the bridge does not predict a destination slot because the add may merge into an existing stack.
- The original `Items.a(itemId, units)` call is then used.

**STATIC-CONFIRMED:** the fallback path preserves the game's native stack merge behavior and intentionally does not attach an InstanceId to stackable resources.

**UNRESOLVED:** the fallback branch does not itself call a general Hero sync after a successful add. Whether a non-stackable item without a source record is registered immediately depends on later lifecycle hooks or a subsequent Hero sync. The exact post-Recover coverage must be checked against the full `Player.J0()` caller chain and the next save/operation boundary.

## 79.4. Recovery overflow: tracked identity transfer to a newly created Loot object

When `recoverAdd` fails, `Player.J0()` loops over the remaining units and calls `recoverOverflow(...)` for each unit.

Three branches exist:

1. **No source record:** call `GameLevel.a(x, y, itemId)` directly. The normal Ground Loot creation lifecycle handles owner binding and fallback seeding.
2. **Record exists but is stale, stackable, or has a mismatched itemId:** clear the stale source record, then use the normal `GameLevel.a(x, y, itemId)` path.
3. **Exact matching non-stackable record:** create a `Loot` object directly and register it through `GameLevelData.a(Loot)`. Resolve its Items owner and verify that slot 0 physically contains the expected itemId. Clear any destination record at slot 0, then call `transferSlotIfMatches(source, sourceSlot, itemId, lootItems, 0)`. If that transfer fails, destroy and unregister that exact Loot object, including its GameLevelData list entry; the source record is not deliberately consumed by this rollback.

**STATIC-CONFIRMED:** the exact tracked overflow branch creates the destination Loot object first, then transfers the source record to the new Loot slot. The normal Ground Loot lifecycle is entered through `GameLevelData.a(Loot)`.

**STATIC-CONFIRMED:** failed tracked overflow transfer removes the exact newly created Loot object. It does not search by itemId or coordinates, which avoids accidentally deleting a different pile.

**INFERENCE:** for the exact tracked branch, the ordering allows the normal `GroundLootIdentitySeed` callback to run when the Loot is registered. The bridge then clears the destination slot record before transferring the original source record. This is consistent with preserving the original InstanceId, but the exact internal interaction between seed and transfer should be verified against `transferSlotIfMatches` and runtime logs before calling it runtime-proven.

## 79.5. finishRecover and source-object reconciliation

After backpack and equipment recovery loops, the original game allocates fresh empty Lost Backpack and Lost Equipment objects, assigns them to `GameData`, then calls `finishRecover()`.

`finishRecover()` examines the previously captured old Lost objects, not merely the newly allocated empty containers. For each captured object, `reconcileLostItems(...)` scans slots `0..19`:

- If the physical slot is empty but a record remains, the record is cleared.
- If the physical slot contains an item but there is no record, the physical item is removed from the captured source object.
- If a record exists but its itemId does not match the physical item, the record is cleared and the physical item is removed.
- If a matching record exists but the physical item is stackable, the record is cleared and the physical item is removed.
- Only a matching record attached to a physical non-stackable item is retained; the method returns true if at least one such item remains.

If any exact identity-bearing non-stackable remains, `finishRecover()` reassigns that old Lost object back into `GameData.lostBackpack` or `GameData.lostEquipment`. Otherwise it unbinds that old object from its canonical Lost owner. Finally it clears its static captured references.

**STATIC-CONFIRMED:** recovery does not blindly discard the old Lost containers. It retains and reattaches an old container only when at least one physical non-stackable item still has its exact matching ItemRecord in the same slot.

**STATIC-CONFIRMED:** untracked physical leftovers are removed from the captured old Lost object during reconciliation. This prevents an old source container from retaining physical contents after the game has treated those contents as recovered or overflowed.

**UNRESOLVED:** no runtime scenario has yet confirmed partial recovery with a mixture of successfully recovered items, failed additions, exact tracked overflow, and untracked leftovers. That mixed case should be included in the final ItemManager test matrix.

## 79.6. Finding register impact

- F-012 (Hero backpack binding after load): the Lose path explicitly binds the exact old Hero backpack and inventory before copying, and binds the replacement Hero objects afterward. This closes the Lose-specific binding concern, but does not by itself prove that all ordinary post-load operations are covered before a Lose event occurs.
- F-019 (generic Hero grants): LostInventory's explicit Recover path has dedicated per-slot handling. It should not be treated as an unhooked generic `CharacterSheet.a(I)` grant.
- F-003/F-004 (Ground Loot diagnostics): LostInventory overflow uses either the normal GameLevel Loot creation route or an explicitly registered Loot object; its diagnostic behavior remains a separate concern from identity preservation.

---

# 80. ItemManagerPersistence: save snapshot, restore semantics, and owner resolution

## 80.1. Save integration and call order

The current archive contains one direct call to `ItemManagerPersistence.capture()`:

- `Serializer.smali:2083`, during construction of `SaveGameData`.
- The returned `ItemManagerPersistence.Data` is assigned to `SaveGameData.itemManagerData` at line 2085.
- The same save object stores `GameData`, `GameLevelData`, message queue, and save version `1.3.1182` in the surrounding method.

The current archive contains one direct call to `ItemManagerPersistence.restore(Data)`:

- `Serializer.smali:663–664`, after the normal save state has been loaded and after `GameLevelData.b()` has been invoked.
- The call is followed by `LOAD_SUCCESS` and `LOAD_SUCCESS_POST_SNAPSHOT` diagnostics.

**STATIC-CONFIRMED:** ItemManager persistence is embedded in the normal save object, not stored in a separate sidecar file. Capture is part of save-object construction; restore runs after the game state load path reaches its post-load boundary.

## 80.2. Capture algorithm

`ItemManagerPersistence.capture()` is `static synchronized` and:

1. Creates a new `Data` object.
2. Copies `ItemStatusManager.nextInstanceId` into `Data.nextInstanceId`.
3. Iterates `ItemStatusManager.owners.entrySet()`.
4. Includes only keys that are `ItemOwnerRegistry.OwnerToken`; legacy/raw owner keys are skipped.
5. Copies `ownerType` and `ownerId` from each token into an `OwnerData` object.
6. Iterates the owner's slot-to-record map.
7. For each record, calls `ItemStatusManager.shouldSkipInstanceId(itemId)`.
8. Skips records that do not require an InstanceId; for included records it copies slot, itemId, instanceId, and the statuses map into `RecordData`.
9. Adds each `OwnerData` to the snapshot, including owners whose record list may be empty.
10. Emits `PERSIST_EXPORT` diagnostics and returns the snapshot.

**STATIC-CONFIRMED:** capture persists canonical owner identity (`ownerType` + `ownerId`) and per-slot identity data. It does not serialize arbitrary object references or legacy raw owner-map keys.

**STATIC-CONFIRMED:** stackable/no-InstanceId records are deliberately omitted from the persisted snapshot. The authoritative persistence unit is eligible item identity plus statuses, not a duplicate inventory serialization.

**UNRESOLVED:** the `statuses` HashMap is assigned by reference into `RecordData` rather than copied into a new map in the shown Smali. Whether the serializer snapshots it immediately or whether later mutation can affect a not-yet-serialized save object depends on the surrounding serialization timing and object graph behavior. This needs a targeted source/runtime check before classifying it as a defect.

## 80.3. Valid-version restore algorithm

`restore(Data)` is `static synchronized`.

- Null data branches to `RESTORE_NULL`.
- Only `Data.version == 1` enters the import path; any other version branches to `RESTORE_UNKNOWN_VERSION`.
- For version 1, it emits a pre-restore lifecycle snapshot and clears `ItemStatusManager.owners`.
- It initializes a local next-ID candidate to 1.
- For each serialized `OwnerData`, it resolves the canonical owner object using `ItemOwnerRegistry.getOwner(ownerType, ownerId)`.
- If no owner object resolves, that OwnerData is skipped.
- Otherwise it builds a fresh slot map and iterates its RecordData entries.
- A record is ignored if `shouldSkipInstanceId(itemId)` is true, itemId is not positive, or instanceId is not positive.
- Valid records are reconstructed as new `ItemStatusManager.ItemRecord(itemId, instanceId)` objects; serialized statuses are copied into the new record's statuses map with `putAll`.
- The reconstructed slot map is inserted into `ItemStatusManager.owners` under the resolved owner object.
- The next-ID candidate is advanced beyond every restored instanceId.
- After all owners, the persisted `nextInstanceId` is used only if it is greater than the computed candidate. The final value is assigned to `ItemStatusManager.nextInstanceId`.
- A post-restore lifecycle snapshot is emitted.

**STATIC-CONFIRMED:** valid restore replaces the entire `ItemStatusManager.owners` map contents, reconstructs fresh `ItemRecord` instances, restores statuses, and protects against reusing an InstanceId lower than any restored record or the persisted counter.

**STATIC-CONFIRMED:** restore calls `ItemOwnerRegistry.getOwner(ownerType, ownerId)` for each serialized owner. Importantly, `getOwner` is a token factory: when the canonical key is absent, it creates a new `OwnerToken`, stores it in `ItemOwnerRegistry.owners`, and returns it. Therefore a valid serialized owner does not need to have been bound to a live `Items` object before restore. The records can be restored under a newly created canonical token and later reused when `bindItems` resolves the same `(ownerType, ownerId)` pair. The owner loop skips only when `getOwner` returns null, which its implementation does for null/empty ownerType or ownerId.

**STATIC-CONFIRMED:** the key precondition is not prior live-container binding, but valid non-empty ownerType/ownerId data and stable canonical identity strings. A later `bindItems` call for the same pair will obtain the same token and associate the live Items object with it.

**UNRESOLVED:** the complete bind-site census is still needed to establish when each live object becomes associated with its restored token, which owner types are rebound lazily, and whether any owner identity string changes across load/recreation. This is particularly important for Lost containers, Companion containers, Ground Loot, and map/world containers.

## 80.4. Null and unknown-version behavior: F-005 confirmed statically

The null branch logs `RESTORE_NULL` and jumps directly to the common post-snapshot/return path. The unknown-version branch logs `RESTORE_UNKNOWN_VERSION` and also jumps directly to that path.

Neither branch:

- clears `ItemStatusManager.owners`;
- resets `ItemStatusManager.nextInstanceId`;
- imports a replacement snapshot;
- explicitly invalidates records left by a previously loaded save.

**STATIC-CONFIRMED:** `restore(null)` and `restore(Data.version != 1)` preserve the currently resident ItemManager state. They do not reset it to an empty state.

**INFERENCE:** if the application can load a second save in the same process after a first save with ItemManager records, and the second save has null/unknown ItemManager metadata, records from the first save may remain resident and be associated with owner tokens reused by the newly loaded game state. This is the concrete conditional scenario underlying F-005.

**UNRESOLVED:** whether the normal UI/game lifecycle permits a second save load in the same process without a full process restart, and whether all canonical owner tokens are cleared/recreated between such loads, must be verified. The static branch behavior is confirmed; the cross-save contamination scenario is conditional until lifecycle evidence or runtime reproduction is obtained.

## 80.5. Owner-resolution dependency and next audit target

The restore algorithm does not require a pre-existing live container binding. `ItemOwnerRegistry.getOwner(ownerType, ownerId)` creates and caches a canonical token when the key is not already present. `restore()` can therefore populate `ItemStatusManager.owners` under that token before any live `Items` object is rebound. Later `bindItems(items, ownerType, ownerId)` calls `getOwner` again and receives the same token.

Persistence correctness consequently depends on:

1. **Serialization completeness:** capture includes every canonical owner token and its eligible records.
2. **Stable owner keys:** ownerType and ownerId strings remain stable between save and load/recreation.
3. **Eventual live-object binding:** the correct live Items object is eventually associated with the restored token before identity operations depend on it.

**STATIC-CONFIRMED:** the token factory behavior removes the requirement that all live owners be bound before `Serializer.smali:664`. It does not, by itself, prove that every live object is eventually rebound under the correct key.

**UNRESOLVED:** exact bind-site coverage and identity-string stability across all owner types remain to be enumerated. The next audit section builds that census and distinguishes eager binding from lazy UI/container binding.


# 81. ItemOwnerRegistry: canonical token factory and complete bindItems callsite census

## 81.1. Canonical owner token creation is lazy and deterministic by key

`ItemOwnerRegistry.getOwner(ownerType, ownerId)` builds a string key as `ownerType + ":" + ownerId`, looks it up in the static `owners` HashMap, and:

- returns the existing `OwnerToken` when the key is already present;
- otherwise creates `new OwnerToken(ownerType, ownerId)`, stores it under that key, and returns it;
- returns null only when either argument is null or empty.

`bindItems(items, ownerType, ownerId)` then:

1. rejects a null Items object;
2. runs `ItemManagerVerifyDiagnostic.probe(items)`;
3. obtains the canonical token through `getOwner`;
4. calls `ItemOwnerMigration.migrate(items, token)`;
5. stores `items -> token` in `itemsOwners` WeakHashMap;
6. returns the token.

`resolveOwner(items)` returns the mapped token when present; otherwise it returns the original object. This means unbound Items objects can still be used as raw owner keys, while bound objects resolve to a stable canonical token.

**STATIC-CONFIRMED:** owner identity is canonicalized by the string pair `(ownerType, ownerId)`, not by the Java identity of an `Items` object. Multiple live objects can map to the same OwnerToken.

**STATIC-CONFIRMED:** `getOwner` creates missing tokens. This is why persistence restore can rebuild records before the corresponding live Items object is bound.

## 81.2. Exact direct `bindItems` census

The current archive contains 22 direct Smali callsites to `ItemOwnerRegistry.bindItems(...)`:

| # | Class and line | Caller/method context | Owner key / purpose |
|---:|---|---|---|
| 1 | `Player.smali:7205` | `Player.y0()` | `HERO:PLAYER`, current GameData backpack |
| 2 | `Player.smali:7208` | `Player.y0()` | `HERO:PLAYER`, current CharacterInventory |
| 3 | `Items.smali:655` | `Items.ekPurge()` | `HERO:PLAYER`, the Items object being purged |
| 4 | `NPCBagLootable.smali:32` | constructor | `COMPANION:<NPC.spawn_id>`, actual NPC bag |
| 5 | `GrimoireCompanionGearV5.smali:717` | companion equipment slot builder | `COMPANION:<NPC.spawn_id>`, companion CharacterInventory |
| 6 | `GrimoireCompanionGearV5.smali:1652` | `buildBag(...)` | `COMPANION:<NPC.spawn_id>`, companion bag |
| 7 | `GrimoireExchangeV5.smali:386` | exchange endpoint setup | `HERO:PLAYER`, Hero endpoint Items |
| 8 | `GrimoireExchangeV5.smali:392` | exchange endpoint setup | `COMPANION:<spawn_id>`, companion endpoint Items |
| 9 | `GrimoireGearV5.smali:9686` | `refresh()` | `HERO:PLAYER`, Hero grimoire backpack |
| 10 | `HeroItemManagerBridge.smali:96` | Hero sync/bind path | `HERO:PLAYER`, supplied backpack Items |
| 11 | `HeroItemManagerBridge.smali:97` | Hero sync/bind path | `HERO:PLAYER`, supplied CharacterInventory |
| 12 | `HeroEquipmentItemBridge.smali:153` | equip path | `HERO:PLAYER`, Hero equipment owner |
| 13 | `HeroEquipmentItemBridge.smali:186` | unequip path | `HERO:PLAYER`, Hero equipment owner |
| 14 | `HeroEquipmentItemBridge.smali:311` | equipment removal cleanup | `HERO:PLAYER`, supplied Items before clearing equipment key |
| 15 | `GroundLootBridge.smali:55` | `bindLoot(Loot)` | `GROUND_LOOT:<loot object id>` |
| 16 | `HeroBackpackRemovalBridge.smali:37` | backpack slot removal | `HERO:PLAYER`, exact Hero backpack before clearing |
| 17 | `ShopSaleItemRecordBridge.smali:21` | sale record handling | `HERO:PLAYER`, Hero source backpack |
| 18 | `ContainerOwnerBindingBridge.smali:48` | shared `bindIfNeeded(...)` | dynamic key supplied by map/world container caller |
| 19 | `ContainerToHeroTransferBridge.smali:65` | transfer begin | `HERO:PLAYER`, current Hero backpack |
| 20 | `TakeAllIdentityTransfer.smali:141` | TAKE ALL begin | `HERO:PLAYER`, supplied Hero backpack |
| 21 | `LostInventoryIdentityBridge.smali:28` | shared `ensureBoundItems(...)` | dynamic key; used for HERO, LOST_BACKPACK, LOST_EQUIPMENT |
| 22 | `RewardItemIdentityBridge.smali:29` | reward insertion | `HERO:PLAYER`, exact GameData backpack |

The census is based on exact `invoke-static` descriptors in the current archive. It excludes `getOwner`, `unbindItems`, `clearOwner`, and indirect calls through methods that internally call `bindItems`.

**STATIC-CONFIRMED:** all 22 direct callsites have been located. There are no additional direct `ItemOwnerRegistry.bindItems` invokes elsewhere in the 4,717 Smali files in this archive.

## 81.3. Container owner binding hooks outside the direct callsite table

Several owners are bound through a bridge rather than from the original game class:

- `MapContainer.smali:266` calls `ContainerOwnerBindingBridge.bindMapContainer(this)`.
- `WorldContainer.smali:216` calls `ContainerOwnerBindingBridge.bindWorldContainer(this)`.
- `GameLevelData.smali:484` calls `GroundLootBridge.bindLoot(loot)` when Loot is registered.
- `NPCBagLootable` is constructed from `GrimoireV5$ExchangeOpener.smali:55`; its constructor binds the NPC's real bag and seeds eligible identities.

`bindMapContainer` derives ownerId from `GameData.CurrentLevel + ":" + x + ":" + y`, then uses ownerType `MAP_CONTAINER`. `bindWorldContainer` uses ownerType `WORLD_CONTAINER` and the container's `id` field. Both methods call `ContainerIdentitySeed.seed(...)` after binding.

`GroundLootBridge.bindLoot` uses ownerType `GROUND_LOOT` and the Loot object's stable game object ID as ownerId. The exact value construction and destruction/unbind behavior remain documented in the Ground Loot-specific sections and should be checked against the current `GroundLootBridge` implementation during the final owner-key matrix.

**STATIC-CONFIRMED:** map and world containers have constructor/lifecycle binding hooks in their concrete game classes; they do not depend solely on opening a UI window to become associated with canonical owner tokens.

**STATIC-CONFIRMED:** Companion bag binding is lazy with respect to the UI/adapter path: `NPCBagLootable` binds the actual bag when the exchange adapter is constructed, while the Companion Grimoire separately binds bag and equipment when building its views. The token itself can already exist from persistence restore because `getOwner` creates it on demand.

**UNRESOLVED:** this census does not yet prove that every saved container owner is rebound to the same ownerId after a level reload, NPC respawn, or world-container reconstruction. In particular, map containers depend on current level name and coordinates, while world containers depend on `WorldContainer.id`; both identity-key stability assumptions need lifecycle verification.

## 81.4. Reset and unbind semantics relevant to save/load

`resetForNewGame()` clears both canonical `owners` and object-to-token `itemsOwners` maps. This is distinct from `ItemManagerPersistence.restore()`, which clears `ItemStatusManager.owners` for a valid snapshot but does not clear the canonical token registry.

`clearOwner(ownerType, ownerId)`:

- finds the canonical token by key;
- clears the ItemStatusManager record map for that token;
- removes the key from the canonical `owners` map.

`unbindItems(items, ownerType, ownerId)`:

- removes the object-to-token mapping only when it matches the requested key;
- checks whether another live Items object still maps to the same token;
- clears the token's ItemStatusManager records and removes the canonical token only when no other Items object references it.

**STATIC-CONFIRMED:** `clearOwner` and `unbindItems` are not interchangeable. `clearOwner` clears and removes the canonical owner regardless of whether other Items objects still map to that token; `unbindItems` preserves the shared token while another Items object still references it.

**INFERENCE:** callers of `clearOwner` must be lifecycle boundaries where all records for that logical owner are intended to be discarded, not ordinary disposal of one view/container object. This should be checked against every `clearOwner` callsite in a dedicated lifecycle audit.

## 81.5. Persistence owner-binding conclusion

The previous §80.5 concern is refined:

- A token does not need to exist before restore; `getOwner` creates it.
- A live Items object does need to be rebound to the same owner key before operations that call `resolveOwner` or access records through that object.
- The exact binding paths exist for Hero, Companion, Ground Loot, map containers, world containers, and Lost Inventory, but their timing and key stability are not yet uniformly runtime-confirmed.

**STATIC-CONFIRMED:** the current persistence implementation supports deferred binding of live containers to restored canonical tokens.

**UNRESOLVED:** owner-key stability and eventual binding for every persisted owner category remain open audit items. No change to F-005 is implied by this section; F-005 concerns null/unknown metadata preserving old manager state, not token creation.


# 82. Ground Loot owner lifecycle: level binding, reset, and key stability

## 82.1. Canonical Ground Loot ownerId

`GroundLootBridge.ownerId(Loot)` constructs the ownerId as:

`GameData.CurrentLevel + ":" + Loot.GameObject.m()`

It returns null if the Loot, GameData, CurrentLevel, or non-empty level name is unavailable. `bindLoot(Loot)` obtains the Loot's `Items` via `Loot.h()`, then binds it as:

- ownerType: `GROUND_LOOT`
- ownerId: `<CurrentLevel>:<Loot unique game-object ID>`

**STATIC-CONFIRMED:** Ground Loot identity is scoped by both current level and the Loot object's serialized game-object ID. Coordinates are not part of this owner key.

## 82.2. Binding during level load and Loot creation

Two entry paths exist:

1. `GameLevelData` level activation path at line 786 calls `GroundLootBridge.bindLevel(this)`. That method iterates the level's existing `loots` list and, for every Loot, calls `bindLoot` followed by `GroundLootIdentitySeed.onLootBound`.
2. `GameLevelData.a(Loot)` adds a newly created Loot to the level's `loots` list, then calls in order:
   - `GroundLootBridge.bindLoot(loot)`;
   - `TakeAllIdentityTransfer.onGroundLootCreated(loot)`;
   - `DropIdentityDiagnostic.onGroundLootCreated(loot)`;
   - `GroundLootIdentitySeed.onLootBound(loot)`;
   - diagnostic logging.

**STATIC-CONFIRMED:** both already-loaded Loot objects and newly inserted Loot objects receive canonical Ground Loot owner binding. The new-object path also runs pending transfer callbacks before fallback identity seeding.

## 82.3. Ground Loot owner type reset

`GroundLootBridge.resetAll()` calls `ItemOwnerRegistry.clearOwnerType("GROUND_LOOT")`.

`clearOwnerType(ownerType)` performs two passes:

1. Iterates the canonical `owners` map. For every `OwnerToken` whose `ownerType` matches, it clears that token's ItemStatusManager records and removes the canonical key from `owners`.
2. Iterates `itemsOwners` and removes every Items-object mapping whose value is an OwnerToken of the same ownerType.

There are two direct game callsites:

- `GameLevelData.C()V`, line 348, before resetting `lastID` to 1.
- `GameLevelData.k()V`, line 3112, before clearing the level's NPC, Loot, container, shop, and spawn lists.

**STATIC-CONFIRMED:** Ground Loot owner reset clears both the canonical token registry entries and the object-to-token WeakHashMap entries for the entire `GROUND_LOOT` type. It is not merely a record-map clear.

**STATIC-CONFIRMED:** one reset call occurs immediately before the game resets the level's object ID counter to 1. This is significant because the Ground Loot ownerId includes the object ID; clearing the old owner type prevents a new Loot object on the new level from accidentally reusing a previous level's token solely because the numeric ID was reused.

## 82.4. Level reload implications

`GameLevelData.k()` clears Ground Loot owner state before clearing the level's Loot list. The level activation path later rebinds Loot objects from the loaded level list. This ordering is compatible with reusing the same logical `(CurrentLevel, Loot ID)` key after a level reload while ensuring stale object mappings and old ItemRecords are removed first.

**INFERENCE:** the two-part key and reset ordering are designed to prevent Ground Loot owner collisions across level transitions and ID counter resets.

**UNRESOLVED:** runtime persistence across save/load of a level containing multiple non-stackable Loot piles has not been re-tested in this audit pass. Static code shows the bind/reset ordering, but only runtime logs can establish that each deserialized Loot retains the same object ID and receives the expected original InstanceId records after `bindLevel` and `GroundLootIdentitySeed`.

## 82.5. Relation to F-002, F-003, F-004, and F-017

- F-002/F-003/F-004 concern specific Ground Loot merge, pickup, and drop diagnostic paths. The owner lifecycle described here establishes canonical ownership but does not close those behavioral findings.
- F-017 concerns when the level's Loot list is seeded relative to ItemManager persistence restore. The current archive has `bindLevel` in the GameLevelData activation path and `restore` at Serializer line 664; their full ordering still needs to be traced through the complete save-load method and level activation callbacks before F-017 can be reclassified.
- The reset calls are explicit and type-scoped. They do not clear Hero, Companion, Lost, Map Container, or World Container owner tokens.


# 83. Serializer load order: Ground Loot binding versus ItemManager restore (F-017 refinement)

## 83.1. Exact load sequence in the current archive

The relevant `Serializer` path has two distinct phases:

1. It reads the `SaveGameData` object and restores the regular game state, including `gamedata` and `leveldata`.
2. It loads/activates the level data and map state, then imports `itemManagerData` at the final success boundary.

The exact relevant callsites are:

| Order | Location | Operation |
|---:|---|---|
| 1 | `Serializer.smali:380` | `GameLevelData.a(saveData.leveldata)` |
| 2 | `GameLevelData.smali:786` | During activation, `GroundLootBridge.bindLevel(levelData)` |
| 3 | `GroundLootBridge.smali:77–78` | For each existing Loot: `bindLoot`, then `GroundLootIdentitySeed.onLootBound` |
| 4 | `Serializer.smali:474` | Load map/level resources for `GameData.CurrentLevel` |
| 5 | `Serializer.smali:3316` | The level-file load path also calls `GameLevelData.a(loadedLevelData)` |
| 6 | `GameLevelData.smali:786` | The second activation path also binds/seeds that level's Loot list |
| 7 | `Serializer.smali:627–634` | Final GameLevelData `c()` and `l()` processing |
| 8 | `Serializer.smali:660` | `GameLevelData.b()` duplicate-NPC-ID validation |
| 9 | `Serializer.smali:663–664` | `ItemManagerPersistence.restore(saveData.itemManagerData)` |
| 10 | `Serializer.smali:666–669` | `LOAD_SUCCESS` and post-restore lifecycle snapshot |

The two calls to `GameLevelData.a(GameLevelData)` are both before the ItemManager restore call. The `GroundLootBridge.bindLevel` callback is therefore pre-restore in this load path.

**STATIC-CONFIRMED:** Ground Loot owner binding and fallback identity seeding occur before `ItemManagerPersistence.restore()` in the current Serializer load sequence.

## 83.2. What valid restore does to the pre-seeded records

For a valid version-1 snapshot, `ItemManagerPersistence.restore()` clears `ItemStatusManager.owners` before reconstructing records from the serialized snapshot. This replaces the pre-seeded record maps.

However, the canonical owner token registry is not cleared by restore. Since `GroundLootBridge.bindLevel` has already called `bindItems` using the same `GROUND_LOOT:<CurrentLevel>:<LootID>` key, the live Loot Items object is already mapped to the canonical token. During restore, `getOwner` returns that same token and the persisted owner records are inserted under it.

Therefore, when all of the following are true:

- the Loot owner key is stable across save/load;
- the save snapshot contains the matching Ground Loot owner entry;
- capture included the eligible slot records;
- the live Loot object retains the same game object ID;

then valid restore replaces the temporary pre-seeded records with the saved records under the same token. The lack of a second post-restore seed is not, by itself, evidence of identity loss.

**STATIC-CONFIRMED:** the valid restore algorithm clears record maps but retains canonical OwnerTokens and the `itemsOwners` mapping. A pre-bound live Loot object can therefore receive restored records under the same token without another `bindLoot` call.

**INFERENCE:** F-017's original wording overstates the problem if interpreted as an unconditional defect. The observed ordering is compatible with correct restoration when the snapshot contains the matching Loot records and the owner key is stable.

## 83.3. Remaining conditional failure cases

F-017 should remain open only for cases where the pre-seeded record is not represented by the imported snapshot, for example:

1. A non-stackable Loot item exists in the loaded level but was not captured under the matching `GROUND_LOOT` owner key.
2. The serialized ownerId differs from the ownerId recomputed after load because `CurrentLevel` or the Loot object's unique ID changed.
3. A save was captured before a newly created/modified Loot item had been bound or its identity record created.
4. The snapshot has version 1 but omits a record that the loaded physical Loot slot now contains.

In those cases, valid restore clears the pre-seeded records and does not call `GroundLootIdentitySeed` again after restore.

**UNRESOLVED:** static inspection has not yet proven whether any of these four cases are reachable in normal game saves. In particular, capture-time owner completeness and stable `Loot.GameObject.m()` values need to be checked against the actual save/load runtime logs and the full Ground Loot mutation call graph.

## 83.4. F-017 register update

F-017 remains **Open / Conditional**, but its description should be refined:

- **Not a confirmed defect:** pre-restore seeding followed by valid restore is safe when the same canonical Ground Loot keys and complete saved records are restored.
- **Actual risk condition:** the loaded physical Loot contents are not fully represented by the valid ItemManager snapshot under the recomputed owner keys. The pre-seeded fallback records are then discarded by the valid restore clear, with no post-restore re-seed.
- **Required closure evidence:** compare pre-restore `GROUND_LOOT` seed logs, serialized owner/record entries, post-restore owner/record entries, and physical Loot slot IDs for a save containing multiple Ground Loot piles with non-stackable items.



## 84. ItemOwnerRegistry teardown semantics: clearOwner vs unbindItems vs clearOwnerType

This section closes the owner-lifecycle question left open by §§81–83. The three cleanup APIs are not interchangeable: they remove different parts of the two-level registry.

### 84.1. `clearOwner(ownerType, ownerId)`

`ItemOwnerRegistry.clearOwner(String,String)` is implemented at `ItemOwnerRegistry.smali:111–152`.

Its exact sequence is:

1. Reject null or empty owner type/ID.
2. Build the canonical key `ownerType + ":" + ownerId`.
3. Read the matching `OwnerToken` from `owners`.
4. If a token exists, call `ItemStatusManager.clearOwner(token)` to erase all slot records under that token.
5. Remove the key from the canonical `owners` map.
6. Return.

**Important distinction:** this method does not iterate `itemsOwners` and does not remove object-to-token entries from that `WeakHashMap`. An already-bound `Items` object can therefore still resolve to the old `OwnerToken` after the canonical key has been removed. The old token has no ItemRecords after step 4, but its object mapping remains until explicitly removed or the weak key is collected.

Exact direct callsites in the current archive:

| Caller | Lines | Owner key cleared | Purpose |
|---|---:|---|---|
| `LostInventoryIdentityBridge.onLoseBegin()` | 45 | `LOST_BACKPACK:PLAYER` | Clear prior Lost Inventory generation |
| `LostInventoryIdentityBridge.onLoseBegin()` | 48 | `LOST_EQUIPMENT:PLAYER` | Clear prior Lost Equipment generation |

There are exactly two direct calls to `ItemOwnerRegistry.clearOwner(String,String)` in the current Smali archive.

### 84.2. Why the Lost Inventory callsites do not by themselves prove a live stale-owner defect

`LostInventoryIdentityBridge.onLoseBegin()` resets its static references to previous Lost objects at lines 37–41, then clears the two canonical owner keys at lines 43–48. The `Player.F0()` lifecycle subsequently creates new `Items` objects for the new Lost generation and passes those objects through the `onLoseBackpackReady` / `onLoseEquipmentReady` hooks.

Consequently, the normal F0 path binds fresh physical containers to the newly available canonical owner tokens. The old `itemsOwners` mappings left by `clearOwner()` refer to the old physical objects, not to the newly allocated containers.

**STATIC-CONFIRMED:** `clearOwner()` leaves old object-to-token mappings in `itemsOwners`; the normal F0 lifecycle creates replacement Lost `Items` objects.

**UNRESOLVED:** static inspection does not establish whether any other long-lived reference can continue using an old Lost `Items` object after F0 replaces the GameData fields. A runtime trace or a complete object-reference/lifecycle audit is required before treating this as a reachable defect. No new finding is opened for it at this stage.

### 84.3. `unbindItems(items, ownerType, ownerId)`

`ItemOwnerRegistry.unbindItems(Object,String,String)` is implemented at `ItemOwnerRegistry.smali:174–226`.

Unlike `clearOwner()`, this method:

1. Reads the exact `OwnerToken` mapped to the supplied `Items` object.
2. Verifies that the token's owner type and owner ID exactly match the supplied arguments.
3. Removes the supplied physical object from `itemsOwners`.
4. Checks whether another live `Items` object still points to the same token.
5. If another mapping exists, preserves the shared owner record map and canonical key.
6. If no other mapped object remains, clears the token's records and removes the canonical key only if it still points to that exact token.

This is a deliberate shared-token safeguard. One physical container being detached must not erase records still used by another mapped object under the same owner key.

The three direct callsites are:

| Caller | Lines | Owner key | Condition |
|---|---:|---|---|
| `GroundLootBridge.onLootDestroyed()` | 95 | `GROUND_LOOT:<level>:<lootId>` | A Ground Loot object is destroyed |
| `LostInventoryIdentityBridge.finishRecover()` | 676 | `LOST_BACKPACK:PLAYER` | Reconciliation finds no retained exact records in the captured Lost backpack |
| `LostInventoryIdentityBridge.finishRecover()` | 692 | `LOST_EQUIPMENT:PLAYER` | Reconciliation finds no retained exact records in the captured Lost equipment |

### 84.4. `clearOwnerType(ownerType)` and `resetForNewGame()`

`clearOwnerType(String)` is called once, from `GroundLootBridge.resetAll()`, with `"GROUND_LOOT"`. Its implementation clears matching owner records, removes matching canonical owner keys, and removes `itemsOwners` entries whose token has that owner type. It therefore performs a broader cleanup than `clearOwner()`.

`ItemOwnerRegistry.resetForNewGame()` clears both `owners` and `itemsOwners`. Its only direct game call is `GameData.a(PlayerCreation;I)V`, at `GameData.smali:1227`. The immediately preceding line 1226 calls `ItemStatusManager.resetForNewGame()`. A new game therefore resets both the record store and both owner-registry maps.

**STATIC-CONFIRMED:** current direct lifecycle census is two `clearOwner`, three `unbindItems`, one `clearOwnerType`, and one `resetForNewGame` calls. The cleanup APIs have distinct and materially different effects.

---

## 85. MapContainer: parser population, lazy owner binding, and identity key

### 85.1. Construction does not bind an owner

`MapContainer.<init>()` at `MapContainer.smali:26–58` allocates a new `Items`, initializes gold and string fields, and returns. It does not call `ItemOwnerRegistry` or either container bridge.

The map parser in `e/a/c/b.smali` creates the container at lines 8412–8414. It then:

- reads and assigns its name and icon;
- reads `x` and `y`, assigning them through `MapObject.d(I)` and `MapObject.e(I)` at lines 8484–8522;
- stores the optional JSON `unique_tag` using `MapContainer.a(String)` at line 8524;
- parses the `items` field and adds item IDs directly to `MapContainer.items` through `Items.a(I)` at lines 8723–8729;
- if `loot_table` exists, assigns it and calls `MapContainer.v()` at lines 8847–8850; `v()` expands the configured loot table and adds the resulting item IDs directly to `items` (`MapContainer.smali:384–470`);
- appends the container to `GameLevelData.containers` through `GameLevelData.a(MapContainer)` at lines 8881–8882; that method only appends to the list (`GameLevelData.smali:500–510`);
- invokes `MapContainer.u()` at line 8883. The dynamic-quest item path in this method also writes directly to the container's `Items` (`MapContainer.smali:337–382`).

There is no ItemManager owner bind in this parser/population sequence.

### 85.2. The actual hook is lazy and lives in `h()`

The current Smali hook is in `MapContainer.h()Items`, not in the constructor:

- `MapContainer.smali:263–271`
- line 266 calls `ContainerOwnerBindingBridge.bindMapContainer(this)`;
- lines 268–270 then return the actual `items` field.

The matching `WorldContainer.h()` hook is separate and is detailed in §86.

This corrects the broad wording in §81.3: Map/World container binding is an accessor-time hook, not constructor-time binding. A container can be constructed, populated, and inserted into its owning list without acquiring an ItemManager owner token yet.

### 85.3. Map owner key is `CurrentLevel:x:y`

`ContainerOwnerBindingBridge.bindMapContainer()` at `ContainerOwnerBindingBridge.smali:55–94`:

1. Requires a non-null MapContainer and non-null `items`.
2. Requires a live `GameData` and a non-empty `CurrentLevel`.
3. Reads `MapObject.x` and `MapObject.y`.
4. Builds the owner ID as `CurrentLevel + ":" + x + ":" + y`.
5. Uses owner type `MAP_CONTAINER`.
6. Calls `bindIfNeeded()`, then `ContainerIdentitySeed.seed()`.

`bindIfNeeded()` avoids rebinding an object already associated with the exact expected type/ID. If the object already resolves to a different `OwnerToken`, it logs `CONTAINER_OWNER_BIND_MISMATCH` and returns without silently reassigning the physical `Items` object (`ContainerOwnerBindingBridge.smali:14–53`).

`ContainerIdentitySeed.seed()` validates that the resolved token matches the expected owner type and ID, then scans slots 0–19. It ignores empty slots and stackable items and calls `ItemStatusManager.getInstanceId(items, slot, itemId)` for each eligible non-stackable item (`ContainerIdentitySeed.smali:13–62`).

### 85.4. `unique_tag` is not part of the ItemManager owner key

The parser reads JSON `unique_tag` at `e/a/c/b.smali:8366–8386` and stores it in the private `MapContainer.container_tag` field at line 8524. The ItemManager owner key does not use this value; it uses level ID plus coordinates.

The stored tag is used by the container's separate looted-state path (`MapContainer.c()` calls `GameData.i(container_tag)` at `MapContainer.smali:134–163`). Thus the two identity concepts are distinct:

| Purpose | Current value |
|---|---|
| ItemManager owner identity | `MAP_CONTAINER:<CurrentLevel>:<x>:<y>` |
| Existing container looted-state tag | `container_tag`, populated from JSON `unique_tag` |

**STATIC-CONFIRMED:** `unique_tag` is not incorporated into the current ItemManager key.

**UNRESOLVED:** the Smali alone does not prove that the map data can never contain two MapContainers at the same level and coordinates. If such a duplicate exists, both physical `Items` objects would target the same canonical owner token and the same slot namespace. No collision is asserted without a map-data census or runtime evidence.

### 85.5. First access and later mutations

There are eight direct interface callsites for `Lootable.h()Items` in the current archive:

| Location | Context |
|---|---|
| `e/a/d/e/h.smali:1680` | CharacterWindow STORE path |
| `e/a/d/e/h.smali:4197` | CharacterWindow item-count path |
| `e/a/d/e/h.smali:4220` | CharacterWindow TAKE path |
| `e/a/d/e/h.smali:4402` | CharacterWindow quantity/transfer path |
| `e/a/d/e/h.smali:9803` | CharacterWindow other Lootable access path |
| `e/a/d/e/i.smali:198` | Lootable UI touch handling |
| `e/a/d/e/i.smali:226` | Lootable UI touch handling |
| `ContainerWindowDebugLog.smali:157` | Diagnostic snapshot |

A first `h()` access binds and seeds the container's already-populated physical slots. This is why default items parsed from the map, loot-table items, and dynamic-quest items can receive InstanceIds even though those population operations themselves do not call ItemManager.

After binding, normal CharacterWindow STORE/TAKE paths are surrounded by the transfer bridges documented in §§73–74. The key unresolved case is not the ordinary UI transfer; it is any other direct mutation path that changes an already-bound MapContainer without passing through those lifecycle bridges.

**STATIC-CONFIRMED:** construction and initial population precede the lazy binding hook; first accessor use seeds all currently occupied eligible slots.

**INFERENCE:** a container that has never been accessed has no canonical ItemManager records for its initial contents. This is not itself a data-loss defect: those initial contents have not yet been assigned individual ItemRecords by the observed path. Whether a separate save/load path accesses or serializes a particular unopened container needs runtime confirmation.

---

## 86. WorldContainer: creation, ID stability, default contents, and lazy binding

### 86.1. Constructor and owner identity

`WorldContainer` has two constructors:

- `WorldContainer.<init>()` at `WorldContainer.smali:18–38`;
- `WorldContainer.<init>(String)` at lines 40–62.

Both allocate a fresh `Items` and initialize gold. The string constructor stores the supplied ID in `WorldContainer.id`. Neither constructor binds the Items object.

The owner bridge uses:

- owner type: `WORLD_CONTAINER`;
- owner ID: the exact `WorldContainer.id` string.

This is implemented by `ContainerOwnerBindingBridge.bindWorldContainer()` at lines 96–117. It validates the ID is non-null and non-empty, calls `bindIfNeeded()`, then seeds the occupied eligible slots through `ContainerIdentitySeed`.

The binding hook itself is in `WorldContainer.h()Items` at `WorldContainer.smali:213–221`, line 216. As with MapContainer, binding is lazy and happens when the `Lootable` Items accessor is used.

### 86.2. `GameData.d(String)` creation and lookup

`GameData.d(String)` at `GameData.smali:1634–1764` is the world-container factory/lookup path:

1. It initializes `worldContainers` if needed.
2. It scans the list and returns the first entry whose `id` equals the requested string.
3. If none exists, it creates a `WorldContainer(id)` and appends it to the list.
4. For `tremadan_chest`, it adds item IDs `0xc84`, `0x139c` twice, and `0x139d` through `WorldContainer.b(I)` at lines 1705–1715.
5. For the `alchemy_chest` branch, it constructs and appends a second `WorldContainer` with the same ID at lines 1731–1741, then adds the same four item IDs at lines 1751–1761 and returns that second object.

`WorldContainer.b(I)Z` adds an item directly through `Items.a(I)` and logs the add. Those default-item additions occur before the returned container's first `h()` access, so the later `ContainerIdentitySeed` sees the populated slots.

**STATIC-CONFIRMED:** normal lookup is by exact ID string; the owner key uses that same ID. Default contents are added before the lazy binding hook.

**Additional structural observation:** the `alchemy_chest` branch appears to leave the first newly created, empty object in `worldContainers` and then append a second same-ID object containing the default items. The ordinary factory returns the second object. The list is iterated by `GameData.E()` for the special item purge described in §87. This double-create behavior is recorded as a source fact, not treated as an ItemManager defect: the present census does not show a general loop binding both objects to the same owner token.

### 86.3. WorldContainer save/load provenance

The save path creates `SaveGameData`, assigns the live `GameData` object to `SaveGameData.gamedata`, assigns the current `GameLevelData`, captures ItemManager state, and serializes the SaveGameData object through `Json.prettyPrint()` (`Serializer.smali:2056–2106`).

`GameData.worldContainers` is a private field and is not marked `transient` in its field declaration (`GameData.smali:208`). The complete GameData object is passed to the JSON serializer. However, the exact serialized JSON representation and restoration behavior for this private collection have not yet been inspected directly in this audit.

**STATIC-CONFIRMED:** the `GameData` object containing the `worldContainers` field is included in the normal SaveGameData object graph passed to `Json.prettyPrint()`.

**UNRESOLVED:** until the serializer's field-selection behavior and a real save/load sample are checked, do not assume that every `WorldContainer` list entry is serialized and reconstructed exactly as it existed before saving.

---

## 87. Exact `Items.i(I)V` mutation semantics and complete caller census

### 87.1. Core operation

`Items.i(I)V` is implemented at `Items.smali:1017–1100`.

It performs a first-match search over the 20 backpack/container slots:

1. Scan slot indices 0–19.
2. Compare each `itemId` with the requested ID.
3. On the first match, determine stackability using `Rules.f(itemId)`.
4. If the item is stackable and the matched slot has more than one unit, decrement `stackUnits[slot]` by one and return.
5. Otherwise set both `itemId[slot]` and `stackUnits[slot]` to zero and return.
6. If no slot matches, return without changing the container.

The method emits `REMOVE_ITEM_BY_ID`, `INV_REMOVE_ITEM`, and `INV_REMOVE_ITEM_MATCH` diagnostics before/at the mutation. It does not itself invoke `ItemStatusManager.clearSlot`, move an ItemRecord, or unbind an owner.

The method removes one unit per invocation, not all copies. Callers that need to purge all occurrences use an outer loop that checks `Items.g(itemId)` and invokes `Items.i(itemId)` repeatedly.

### 87.2. Exact direct caller census

The exact descriptor search for `Lnet/fdgames/GameEntities/Helpers/Items;->i(I)V` returns **12 direct callsites** in the current archive. Calls to unrelated methods such as `Character.i(I)V` and `Player.i(I)V` were excluded.

| # | Caller | Line | Classification |
|---:|---|---:|---|
| 1 | `WorldContainer.a(I)V` | `WorldContainer.smali:79` | Delegates to `Items.i`; direct callers are the `GameData.E()` purge loops |
| 2 | `NPCBagLootable.a(I)V` | `NPCBagLootable.smali:57` | Delegates to `Items.i`; reached by the `Lootable.a(I)` quantity path |
| 3 | `MapContainer.a(I)V` | `MapContainer.smali:75` | Delegates to `Items.i`; reached by the `Lootable.a(I)` quantity path |
| 4 | `Character` damage/death branch | `Character.smali:10222` | Removes Hero backpack item ID `0xa35`; no local ItemManager cleanup hook |
| 5 | CharacterWindow STORE | `e/a/d/e/h.smali:1710` | Physical removal occurs after successful `ContainerItemIdentityTransfer.finish()` and before `HeroToCompanionTransferBridge.finish()` |
| 6 | `Loot.a(I)V` | `Loot.smali:261` | Delegates to `Items.i`; reached by the `Lootable.a(I)` quantity path |
| 7 | `ShopSaleItemRecordBridge.removeSoldItem()` | `ShopSaleItemRecordBridge.smali:37` | Explicitly binds HERO owner and clears the selected slot record before physical removal |
| 8 | `GameData.E()` | `GameData.smali:532` | Removes item ID `0xa28` from Hero backpack in a loop |
| 9 | `GameData.E()` | `GameData.smali:548` | Removes item ID `0xa29` from Hero backpack in a loop |
| 10 | `GameData.E()` | `GameData.smali:564` | Removes item ID `0xa28` from Lost backpack in a loop |
| 11 | `GameData.E()` | `GameData.smali:580` | Removes item ID `0xa29` from Lost backpack in a loop |
| 12 | `CharacterInventory.e(I)V` | `CharacterInventory.smali:893` | Calls `HeroBackpackRemovalBridge.beforeRemove()` before removing a matching Hero backpack item |

### 87.3. Confirmed identity-safe call paths

**CharacterInventory.e(I)V**

At `CharacterInventory.smali:868–900`, the game first checks whether the requested item ID exists in the Hero backpack.

- If it exists, `HeroBackpackRemovalBridge.beforeRemove(backpack,itemId)` runs at line 891 before `Items.i(itemId)` at line 893.
- The bridge ignores stackable items, scans slots 0–19 for the first matching non-stackable item ID, binds the Items object as `HERO:PLAYER`, and clears the record for that exact slot (`HeroBackpackRemovalBridge.smali:13–47`).
- If the item ID is not in the backpack, `HeroEquipmentItemBridge.beforeRemoveByItemId(inventory,itemId)` runs at line 900. It verifies that the inventory object is the actual Hero inventory, verifies there is no backpack copy, ignores stackable items, finds the first matching equipment field, converts the field index into the ItemManager equipment slot code, binds the Hero equipment owner and clears that record (`HeroEquipmentItemBridge.smali:206–315`). The original method then clears the corresponding physical equipment field.

**STATIC-CONFIRMED:** both the backpack and equipment branches have pre-removal identity cleanup for eligible non-stackable Hero items.

**CharacterWindow STORE**

At `e/a/d/e/h.smali:1706–1711`, `ContainerItemIdentityTransfer.finish(backpack,sourceSlot)` must succeed before the `Items.i(itemId)` call at line 1710. The companion transfer bridge is then finalized. This is a transfer lifecycle, not an unguarded removal.

**Shop sale**

`ShopSaleItemRecordBridge.removeSoldItem()` binds the physical Hero backpack to `HERO:PLAYER`, finds the first slot for the sold item ID, clears that exact ItemRecord, then performs one physical `Items.i(itemId)` removal (`ShopSaleItemRecordBridge.smali:16–39`). This is explicitly designed to avoid clearing against a raw Items object when records live under the canonical owner token.

### 87.4. The `Lootable.a(I)V` quantity path is stackability-gated

There is one direct interface call to `Lootable.a(I)V`, at `e/a/d/e/h$m.smali:68`.

The containing dialog is created by `CharacterWindow` only after the source item enters the `Rules.f(itemId) == true` branch (`e/a/d/e/h.smali:4180–4197`). That branch reads the source stack quantity, and if the requested quantity differs, it creates `h$m` at lines 4304–4313. `h$m.result()` repeatedly tries to add one item to the destination through `Character.q(itemId)` and removes one item from the source through `Lootable.a(itemId)` only after each successful destination add (`h$m.smali:34–95`).

The concrete `Loot`, `MapContainer`, and `NPCBagLootable` implementations delegate their `a(I)V` method to `Items.i(I)V`. Because the UI quantity path is entered through the stackability check, this use is not an observed non-stackable identity-removal gap.

**STATIC-CONFIRMED:** the only direct `Lootable.a(I)V` invoke is the quantity-transfer dialog path, and its creation is guarded by `Rules.f(itemId)`.

### 87.5. Unbridged callsites that remain conditional

Two groups do not perform visible ItemManager cleanup before the physical removal.

**A. Ankh-like consumption path: `Character.smali:10192–10222`**

When the Character object has `GameObject.m() == 1`, this branch reads `GameData.backpack`, checks whether item ID `0xa35` is present, then removes one unit with `Items.i(0xa35)`. It subsequently logs `ANKH_CONSUMED` (`Character.smali:10246`). There is no local `HeroBackpackRemovalBridge`, `ItemStatusManager.clearSlot`, or transfer bridge before the removal.

The log text suggests an Ankh-related consumption event, but the current Smali does not expose the Rules item name or stackability of ID `0xa35`.

**UNRESOLVED:** if ID `0xa35` is stackable, no ItemRecord should exist under the ItemManager eligibility rules and this is harmless for instance identity. If it is an eligible non-stackable item and a record exists in the matching Hero backpack slot, the removal can leave that record behind.

**B. Scripted global purge: `GameData.E()V`**

`GameData.E()` is implemented at `GameData.smali:467–590`. It defines item IDs `0xa28` and `0xa29`, then:

- iterates every `WorldContainer` in `worldContainers`, removing every matching `0xa28` and then every matching `0xa29` through `WorldContainer.a(I)` (`GameData.smali:474–518`);
- removes all matching `0xa28` and `0xa29` from the Hero backpack (`GameData.smali:522–550`);
- removes all matching `0xa28` and `0xa29` from Lost backpack (`GameData.smali:554–582`);
- sets `shardsCompleted = true` at lines 585–587.

The four backpack removals and two world-container removal dispatches have no ItemManager pre-clear call in this method. The two `WorldContainer.a(I)` invocations are at lines 502 and 516 and delegate directly to `Items.i(I)` (`WorldContainer.smali:74–81`).

The only direct caller of `GameData.E()V` is `ScriptedAction.a()` at `ScriptedAction.smali:1197–1204`, packed-switch branch `pswitch_12`. The corresponding packed-switch entry is ordinal `0x55` in the current `ActionType` enum dispatch table. The human-readable action name/data mapping has not yet been verified and is intentionally not guessed.

**UNRESOLVED:** if IDs `0xa28` or `0xa29` are eligible non-stackable items, previously bound owners may retain ItemRecords for physically removed slots. If these IDs are stackable, there is no individual InstanceId to preserve and this path is harmless for ItemManager identity.

---

## 88. New conditional finding candidate F-021: by-ID purge paths do not clear ItemRecords

**Status:** `UNRESOLVED / conditional`  
**Provisional severity:** Medium  
**Static evidence:** `Items.i(I)V` does not clear ItemRecords by itself; the unbridged callsites are `Character.smali:10222` and `GameData.smali:532, 548, 564, 580`, plus the two `WorldContainer.a(I)` delegates at `WorldContainer.smali:79` reached from `GameData.E()`.

**Candidate description:** the direct by-itemId removal paths for IDs `0xa35`, `0xa28`, and `0xa29` do not run an ItemManager pre-clear hook. If any of those IDs are eligible non-stackable items and the corresponding owner/slot already has an ItemRecord, the physical removal can leave a stale record in the owner map.

This is not promoted to a confirmed defect because the current control archive is Smali-only and does not contain the base game's authoritative `items.txt` / Rules item table. The externally available project reference `MP_ITEMS_ALL.tsv` contains custom/high IDs and is not reliable evidence for stackability of these base IDs. The stackability metadata must be read from the actual game rules/assets matching this build or from a runtime `Rules.c(id).stackable` probe.

### Closure evidence required

| Check | Evidence needed | What it resolves |
|---|---|---|
| Item metadata | Actual `Rules.Item.stackable` for IDs `0xa28`, `0xa29`, `0xa35` | Whether any candidate path can carry an ItemRecord |
| Scripted purge reachability | ActionType/script data invoking current ordinal `0x55` branch | Whether `GameData.E()` occurs in the current content and under what game state |
| Hero backpack runtime | Before/after ItemManager dump around purge, including exact slot and owner token | Whether eligible records remain after `0xa28` / `0xa29` removal |
| Lost backpack runtime | Equivalent before/after dump during a populated Lost Inventory state | Whether Lost owner records are orphaned |
| WorldContainer runtime | Open/bind a container containing a candidate ID, trigger the purge, inspect `WORLD_CONTAINER:<id>` records | Whether previously bound world-container records survive physical removal |
| Ankh runtime | Consume ID `0xa35` with a record-capable test item state, or prove it stackable in Rules | Whether the Character path is an actual gap |

No code change is proposed until the ID metadata and reachability are established. If a gap is confirmed, the narrowest fix should be caller-side and slot-aware: identify the exact first matching slot that `Items.i(itemId)` will remove, clear or transfer that slot's record before the physical mutation, and preserve stackable behavior.

**STATIC-CONFIRMED:** all callsites and their local cleanup ordering above match the current Smali archive.  
**UNRESOLVED:** actual stackability and gameplay reachability of the candidate item IDs have not been established.  
**RUNTIME-CONFIRMED:** none of the new §84–§88 claims have been runtime-tested in this session.


## 89. Rules.f(I) is the stackability predicate used by Items.i(I)

The unresolved item-ID eligibility in §88 can be stated more precisely.

`Rules.f(I)Ljava/lang/Boolean;` is implemented at `Rules.smali:3156–3198`. It scans `Rules.a`, finds the matching `Rules.Item.item_ID`, reads that entry's `stackable` boolean at line 3178, and returns it. If the ID is not found in the loaded rules array, it returns `false`.

`Items.i(I)V` uses this exact predicate at `Items.smali:1055–1063` before deciding whether to decrement `stackUnits` or clear the physical slot. The separate ItemManager helpers also derive stackability from the Rules item metadata.

**STATIC-CONFIRMED:** the branch in `Items.i(I)` is driven by the authoritative loaded `Rules.Item.stackable` field. This validates the control-flow classification in §87.4.

**UNRESOLVED:** the current Smali archive contains the lookup logic, not the loaded item data values for IDs `0xa28`, `0xa29`, and `0xa35`. Their actual flags remain unknown.

---

## 90. Saved container OwnerTokens can be attached lazily when Map/World containers are first accessed

This section closes the interaction between the lazy `h()` hooks in §§85–86 and the pre-restored owner records in §80/§83.

### 90.1. Restore can create a canonical token without a live Items object

`ItemOwnerRegistry.getOwner(ownerType, ownerId)` looks up the canonical string key and creates an `OwnerToken` when it does not yet exist (`ItemOwnerRegistry.smali:27–68`).

`ItemManagerPersistence.restore()` uses that owner resolver while reconstructing serialized records. Therefore a saved `MAP_CONTAINER:<level>:<x>:<y>` or `WORLD_CONTAINER:<id>` record can populate the canonical token's ItemRecord map even before the new live container object has been passed to `ItemOwnerRegistry.bindItems()`.

This does not require `itemsOwners` to contain the newly deserialized physical `Items` object yet.

### 90.2. First `h()` access attaches the live Items object to the same token

When a MapContainer or WorldContainer first reaches its `h()` accessor:

1. `ContainerOwnerBindingBridge` computes the expected owner type and ID.
2. `bindIfNeeded()` calls `ItemOwnerRegistry.resolveOwner(items)`.
3. If the new Items object has no physical mapping, `resolveOwner()` returns the raw Items object.
4. `bindIfNeeded()` calls `ItemOwnerRegistry.bindItems(items, ownerType, ownerId)`.
5. `bindItems()` calls `getOwner(ownerType, ownerId)`, which returns the already-existing token created during restore.
6. `ItemOwnerMigration.migrate(rawItems, ownerToken)` runs before the object mapping is installed.
7. `itemsOwners` is updated to map the live Items object to that canonical token.
8. `ContainerIdentitySeed.seed()` verifies the exact token and scans the live slots. Existing matching records are returned by `getInstanceId`; missing eligible records can be created.

The exact relevant source ranges are:

| Component | Source |
|---|---|
| Canonical get/create | `ItemOwnerRegistry.smali:27–68` |
| Physical bind and `itemsOwners` mapping | `ItemOwnerRegistry.smali:71–91` |
| Raw-object fallback in `resolveOwner` | `ItemOwnerRegistry.smali:93–109` |
| Exact-key guard and binding call | `ContainerOwnerBindingBridge.smali:14–53` |
| MapContainer / WorldContainer key construction | `ContainerOwnerBindingBridge.smali:55–117` |
| Legacy RAW-to-token migration | `ItemOwnerMigration.smali:14–91` |
| Post-bind non-stackable slot seeding | `ContainerIdentitySeed.smali:13–62` |

### 90.3. Migration does not overwrite already restored canonical slot records

`ItemOwnerMigration.migrate()` reads any legacy records stored under the raw Items object. If no canonical owner map exists, it moves that raw map to the token. If a canonical map already exists, it merges only slot keys not already present and logs collisions for slots that are already occupied (`ItemOwnerMigration.smali:27–88`).

Thus the normal restored-container sequence is:

- restored canonical records exist under the OwnerToken;
- newly loaded container Items has no prior ItemManager object mapping;
- first `h()` binding resolves the same OwnerToken;
- an empty raw map is not moved over the saved map;
- seeding asks for the existing slot records and does not replace matching saved identities.

**STATIC-CONFIRMED:** a delayed first accessor call can attach the loaded physical Map/World container to a canonical OwnerToken that was reconstructed from the save before the live object was accessed.

**INFERENCE:** this sequence is identity-safe when the recomputed owner key exactly matches the saved owner key and the physical container slots still correspond to those records.

**UNRESOLVED:** key stability remains the deciding condition. For MapContainer, the key depends on `CurrentLevel:x:y`; for WorldContainer, it depends on `id`. The audit has not yet compared these values across a real save/load cycle containing opened and unopened containers.

### 90.4. Consequence for the lazy-binding finding

The fact that a container is not bound at construction time is not, on its own, evidence that saved records are lost. The persistent OwnerToken may be restored first and the physical Items object may be attached later through the existing `h()` hook.

The remaining test is not simply “save while unopened.” It must compare:

1. the owner type/ID serialized in `itemManagerData`;
2. the owner type/ID recomputed after loading the map or GameData;
3. the slot item IDs and ItemRecords after the first `h()` call;
4. any `CONTAINER_OWNER_BIND_MISMATCH` or `MIGRATE_CONFLICT_*` diagnostics.

**Conclusion:** no new finding is opened for lazy container binding. The architecture statically supports deferred binding after restore. Runtime key stability and exact slot reconciliation remain unverified.


## 91. F-021 superseded: the three purge IDs are explicitly excluded from InstanceId tracking

The candidate in §88 is a false positive for the current control build. The exact ItemManager admission and persistence rules exclude all three IDs before an ItemRecord can be created or imported.

### 91.1. Explicit exclusion list

`ItemStatusManager.isIdentityExcluded(I)` at `ItemStatusManager.smali:633–648` returns true for exactly:

| Decimal ID | Hex ID | Source comment |
|---:|---:|---|
| 2600 | `0xa28` | Black Shard |
| 2601 | `0xa29` | Black Shard |
| 2613 | `0xa35` | Ankh of Life |

This is an explicit project rule in the current Smali, not an inference from the item's type or a third-party item table.

### 91.2. Live ItemRecord creation and reads reject these IDs

`ItemStatusManager.shouldSkipInstanceId(I)` at lines 664–680 applies three exclusion gates:

1. Unknown item IDs are skipped.
2. Stackable items are skipped.
3. Explicit identity-excluded items are skipped.

The common `ItemStatusManager.getRecord(owner,slot,itemId,create)` function checks `shouldSkipInstanceId(itemId)` before resolving the owner or looking up/creating a record (`ItemStatusManager.smali:25–36`). If the ID must be skipped, it calls `clearSlot(owner,slot)` and returns null (`lines 95–100`).

Both `getInstanceIdIfExists()` and `getInstanceId()` route through this common function (`lines 103–116` and `157–175`). Therefore neither method can create or return an individual InstanceId for the three explicit exclusions.

### 91.3. Capture and restore independently filter excluded IDs

The persistence layer does not rely only on the live getter guard:

- During capture, every existing `ItemRecord.itemId` is checked through `shouldSkipInstanceId()` at `ItemManagerPersistence.smali:79–82`. Excluded records are not added to the serialized `RecordData`; the diagnostic event is `PERSIST_CAPTURE_SKIP_NO_IDENTITY` at lines 100–106.
- During restore, each serialized `RecordData.itemId` is checked through `shouldSkipInstanceId()` at `ItemManagerPersistence.smali:184–189`. Excluded records are skipped before an `ItemRecord` is instantiated or inserted into the owner map.

This closes the legacy-snapshot concern for these IDs in the current persistence implementation: even if a prior or malformed snapshot contains a record for one of them, the current restore path refuses to import it. Current capture also refuses to export it.

### 91.4. Corrected conclusion for the `Items.i(I)V` callers

The two unbridged physical-removal groups remain accurately identified at the code level:

- `Character.smali:10222` removes item ID `0xa35`;
- `GameData.E()` removes `0xa28` and `0xa29` from WorldContainer, Hero backpack, and Lost backpack.

However, none of these three IDs is eligible for ItemManager identity in the current build. Their physical removals do not leave a valid InstanceId behind because the current ItemManager refuses to create, return, capture, or restore a record for them.

**STATIC-CONFIRMED:** all three IDs are explicitly excluded by `isIdentityExcluded()`, and the exclusion is enforced in live record access, save capture, and save restore.

**Conclusion:** §88 / candidate F-021 is **SUPERSEDED / CLOSED AS FALSE POSITIVE** for the current control archive. No code change or runtime test is required to close the ItemManager identity concern for these IDs. The `GameData.E()` behavior still exists as gameplay logic, but its item purge is outside the ItemManager's individual-identity domain.

### 91.5. Audit lesson retained

A physical mutation census must be cross-checked against the ItemManager's eligibility predicate. The presence of a direct `Items.i(itemId)` call without a local cleanup hook is not sufficient to declare an identity defect when the item ID is explicitly excluded from InstanceId tracking at every creation and persistence boundary.


## 92. `alchemy_chest`: duplicate WorldContainer creation and shared owner key

**Scope:** проверка уникальности `WORLD_CONTAINER:<id>` после обнаружения двух `WorldContainer` с одинаковым `id` в `GameData.d(String)`.

**Control archive:** `smali(20261115-004450).zip`, SHA-256 `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

### 92.1. Exact creation sequence in `GameData.d(String)`

Method: `GameData.d(Ljava/lang/String;)Lnet/fdgames/GameWorld/WorldContainer;`, `GameData.smali:1634–1764`.

The method first initializes `worldContainers` if null (`1639–1648`), then scans the complete list from its first entry (`1650–1682`). The first object whose `WorldContainer.id` equals the requested string is returned immediately (`1663–1682`). There is no duplicate check beyond this first-match return.

If no match exists, the method:

1. Constructs `WorldContainer(p1)` and appends it to `worldContainers` (`1684–1695`). This is logged as `FIRST_CREATE`.
2. Handles `tremadan_chest` by adding its default contents to this first object and returning it (`1697–1717`).
3. For `alchemy_chest`, it does **not** return the object just created. It constructs a second `WorldContainer(p1)` and appends it to the same list (`1720–1741`), logging `SECOND_CREATE`.
4. Adds the default item IDs `0xc84`, `0x139c` twice, and `0x139d` to this second object (`1751–1761`).
5. Returns the second object (`1763`).

Thus, for the first request with `p1 == "alchemy_chest"`, the list receives two distinct objects with the same `id`:

| Object | Creation | `id` | Contents at return | List order |
|---|---|---|---|---:|
| C1 | first constructor, lines 1685–1695 | `alchemy_chest` | empty | 1 |
| C2 | second constructor, lines 1731–1741 | `alchemy_chest` | four default add operations | 2 |

On the next request for the same ID, the lookup loop encounters C1 first and returns it at lines 1663–1682. The method does not reach the special `alchemy_chest` branch again. C2 remains in the list, but this lookup method will not return it while C1 remains the first matching object.

**STATIC-CONFIRMED:** the current Smali creates two distinct `WorldContainer` objects with an identical `id` on the first `alchemy_chest` creation, and a later lookup by that ID returns the first object, not the second.

### 92.2. No later list normalization/removal found

An exact field-reference census for `GameData.worldContainers` found only these references in the current Smali:

- `GameData.smali:474` — iteration during `GameData.E()` purge;
- `GameData.smali:1639` — read in `d(String)`;
- `GameData.smali:1647` — initialize list;
- `GameData.smali:1650` — lookup iteration;
- `GameData.smali:1689` — append first object;
- `GameData.smali:1735` — append second object.

No current-Smali callsite removes the first `alchemy_chest` object, deduplicates the list by `id`, or replaces C1 with C2. The list is part of `GameData`; the save path serializes the `GameData` reference into `SaveGameData` before JSON output (`GameData.smali:2056–2106`, as detailed in §86). Exact persistence of both elements across a real save/load remains runtime-unverified.

### 92.3. ItemManager owner collision

The ItemManager integration currently derives the owner key for every world container exclusively from `WorldContainer.id`:

- `WorldContainer.h()` calls `ContainerOwnerBindingBridge.bindWorldContainer(p0)` at `WorldContainer.smali:213–220`.
- `bindWorldContainer()` reads `items` and `id`, then calls `bindIfNeeded(items, "WORLD_CONTAINER", id)` and `ContainerIdentitySeed.seed(items, "WORLD_CONTAINER", id)` (`ContainerOwnerBindingBridge.smali:96–114`).
- `ItemOwnerRegistry.getOwner(ownerType, ownerId)` canonicalizes the pair into one shared OwnerToken (§81).
- `ItemOwnerRegistry.resolveOwner(items)` maps a physical `Items` object to its OwnerToken (§84).
- `ItemStatusManager` stores slot records under that OwnerToken, not under the `WorldContainer` object reference itself.

Consequently C1 and C2 both resolve to the same key, `WORLD_CONTAINER:alchemy_chest`. Their physical `Items` objects are distinct, but their ItemManager records share the same owner token and the same slot namespace.

The first returned object is C2, which is populated. Its first `h()` call can seed eligible non-stackable contents under the shared OwnerToken. A later lookup returns empty C1; its `h()` call also resolves to that same OwnerToken. The seed loop scans C1's empty physical slots and therefore does not establish that existing records belong to C1. If C1 subsequently receives an eligible non-stackable item in a slot already represented by C2's record, the record namespace cannot distinguish which of the two physical `Items` objects that slot belongs to.

**STATIC-CONFIRMED:** two different live `Items` instances with this duplicate ID are assigned the same canonical OwnerToken by the current binding code.

**INFERENCE / CONDITIONAL:** if a duplicate-ID container is actually opened through both objects and either object has eligible non-stackable items, slot records may collide or be associated with a different physical container instance. The impact depends on the contents, the order of access, and whether the first returned C2 is retained by a caller after the next lookup.

**UNRESOLVED:** current Smali archive contains no base `Items.txt`/rules item table for proving stackability of the default IDs `0xc84`, `0x139c`, and `0x139d`. The project's `deobf/MP_ITEMS_ALL.tsv` reference does not contain these IDs and is not a substitute for the target build's item table.

### 92.4. Caller path and reachability boundary

There are exactly 15 direct `GameData.d(String)` invocation sites in the current archive:

| Caller | Line | String argument at callsite |
|---|---:|---|
| `e/a/d/e/h$b.smali` | 55 | `vault` |
| `e/a/d/e/h$c.smali` | 55 | `vault2` |
| `e/a/d/e/h$d.smali` | 55 | `vault3` |
| `e/a/d/e/h$e.smali` | 55 | `vault4` |
| `e/a/d/e/k.smali` | 32 | `bag_of_holding` |
| `e/a/d/o1$a$a.smali` | 93 | `vault` |
| `e/a/d/o1$a.smali` | 78 | `vault` |
| `e/a/d/o1$b$a.smali` | 95 | `vault2` |
| `e/a/d/o1$b.smali` | 73 | `vault2` |
| `e/a/d/o1$c$a.smali` | 95 | `vault3` |
| `e/a/d/o1$c.smali` | 73 | `vault3` |
| `e/a/d/o1$d$a.smali` | 95 | `vault4` |
| `e/a/d/o1$d.smali` | 73 | `vault4` |
| `net/fdgames/GameLogic/ScriptedAction.smali` | 1444 | runtime value in `v3` |
| `net/fdgames/UI/Windows/GrimoireGearV5$15.smali` | 62 | `bag_of_holding` |

The four `h$*` callers and eight `o1*` callers are explicit vault access paths; the two `bag_of_holding` callers are explicit as shown. The generic scripted branch obtains the WorldContainer using the runtime string in `v3` (`ScriptedAction.smali:1444`), then passes the returned object to the container window (`1448–1475`). The actual script/resource data that supplies `v3` is not present in this Smali-only archive. No other direct callsite embeds the literal `alchemy_chest`.

Therefore the source proves the duplicate construction algorithm, but does not by itself prove how often a real game script invokes this ID or whether it invokes it more than once in one playthrough.

**STATIC-CONFIRMED:** a generic scripted action can pass a runtime string into `GameData.d(String)` and display the returned WorldContainer.

**UNRESOLVED:** no literal script resource was available in the control archive to prove the actual `alchemy_chest` action trigger or repeat count.
### 92.5. Existing diagnostics can distinguish C1 from C2

This issue can be tested with the diagnostics already present in the current build; no new logging hook is needed for the initial identity check.

`WorldContainerDebugLog.log(stage, container, slot, itemId, result)` at `WorldContainerDebugLog.smali:12–84` logs:

- `WorldContainer.id`;
- `System.identityHashCode(container)` as `object=`;
- `System.identityHashCode(container.items)` as `itemsObject=`;
- when slot and item ID are supplied, the ItemManager's current `instanceId` for that exact `Items` object/slot.

`GameData.d(String)` already logs `FIRST_CREATE`, `SECOND_CREATE`, and `LOOKUP_RETURN` at lines 1693–1695, 1739–1741, and 1677–1680. `ContainerWindowDebugLog` also logs container object identity and the computed `ownerKey=WORLD_CONTAINER:<id>` (`ContainerWindowDebugLog.smali:13–95`).

A runtime trace should therefore show two different `object` and `itemsObject` values for `FIRST_CREATE` and `SECOND_CREATE`, followed by `LOOKUP_RETURN` with the C1 values on a subsequent lookup. The same `ownerKey` should appear for both. This provides direct evidence of object-level duplication without changing source code.

### 92.6. Classification

- Duplicate object construction: `STATIC-CONFIRMED`.
- First-match behavior on subsequent lookup: `STATIC-CONFIRMED`.
- Same owner token for both objects: `STATIC-CONFIRMED`.
- Existing diagnostics can identify both physical instances: `STATIC-CONFIRMED`.
- Actual game-data trigger and repeated opening: `UNRESOLVED`.
- InstanceId collision consequences: `INFERENCE`, conditional on eligible non-stackable contents and access to both objects.

### 92.5. Classification

- Duplicate object construction: `STATIC-CONFIRMED`.
- First-match behavior on subsequent lookup: `STATIC-CONFIRMED`.
- Same owner token for both objects: `STATIC-CONFIRMED`.
- Actual game-data trigger and repeated opening: `UNRESOLVED`.
- InstanceId collision consequences: `INFERENCE`, conditional on eligible non-stackable contents and access to both objects.

This issue is not attributed to the earlier F-021 purge paths. It is a separate owner-key uniqueness problem and requires its own test.


## 93. New conditional finding F-022: duplicate `alchemy_chest` objects share one ItemManager owner key

**Finding ID:** F-022  
**Severity:** Medium (conditional)  
**Status:** Open / static structure confirmed; runtime impact unverified  
**Area:** `GameData.worldContainers`, `GameData.d(String)`, `ContainerOwnerBindingBridge`, `ItemOwnerRegistry`, `ItemStatusManager`.

**Finding:** the first `GameData.d("alchemy_chest")` call appends two distinct WorldContainer objects under the same ID. The first is empty; the second receives default contents and is returned. A subsequent lookup returns the first object. The ItemManager owner key is only `WORLD_CONTAINER:<id>`, so both physical containers map to the same OwnerToken and slot-record map.

**Potential impact:** if an eligible non-stackable item is present in or deposited into one instance and the other instance is later accessed, the ItemManager slot namespace cannot distinguish the two physical containers. Depending on access order and item contents, an InstanceId may be carried forward for the wrong physical slot or replaced when a different item occupies the same logical slot. The base-game lookup behavior can also make the second object's inventory inaccessible through subsequent ID lookup.

**Evidence:** §92.1–92.5, with exact source locations and existing diagnostic hooks listed there.

**Closure criteria:**

1. Inspect the actual target-version item table and classify default IDs `0xc84`, `0x139c`, `0x139d`.
2. Establish from quest/script data whether `alchemy_chest` is invoked in the target game and whether the generic action can execute more than once.
3. Runtime test first open, close, second open, store a non-stackable item, save/load, and compare both physical containers with `WORLD_CONTAINER:alchemy_chest` records.
4. If runtime reachability is confirmed, decide whether the correct repair belongs in base container creation (avoid duplicate object) or in ItemManager identity-keying. Do not patch by adding an arbitrary suffix until intended game semantics are established.

**No code change is made in this audit stage.** F-022 remains a conditional finding rather than a confirmed runtime defect.


## 94. MapContainer owner key during a normal level transition

**Purpose:** determine whether `ContainerOwnerBindingBridge.bindMapContainer()` can accidentally bind an old map's container using the next map's `GameData.CurrentLevel` during an ordinary transition.

### 94.1. Exact transition order

In the level-transition method `e/a/b/b.smali`, the relevant sequence is:

1. Obtain the current `GameLevelData` singleton and run its transition-time update (`433–438`).
2. Run `Serializer.f()` (`439`).
3. Run the follower/state update methods on `GameLevelData` (`453–457`).
4. Obtain the current `GameLevelData` again and call `GameLevelData.k()` (`473–477`).
5. Only after that cleanup, assign the new level string to `GameData.CurrentLevel` (`481–485`).
6. Invoke the map loader `Le/a/c/b;->a(Ljava/lang/String;)V` with the new level string (`487–493`).
7. The loader parses the map and creates its `MapContainer` instances; each new container is appended through `GameLevelData.a(MapContainer)` (`e/a/c/b.smali:8881`).

`GameLevelData.k()` clears its `containers` list at `GameLevelData.smali:3122–3124`, along with the other active level collections. `GameLevelData.s()` returns the active singleton or creates it when absent (`GameLevelData.smali:1158–1174`).

**STATIC-CONFIRMED:** during the ordinary map transition path in this archive, old active MapContainer objects are removed from the active `GameLevelData.containers` list before `CurrentLevel` is changed. New map parsing starts after the new `CurrentLevel` value is assigned.

### 94.2. Consequence for `MAP_CONTAINER:<level>:<x>:<y>`

The owner key builder in `ContainerOwnerBindingBridge.bindMapContainer()` reads `GameData.CurrentLevel` and the already parsed integer coordinates from `MapObject.x` and `MapObject.y` (`ContainerOwnerBindingBridge.smali:63–90`). Because the normal transition updates `CurrentLevel` before the new map parser creates its containers, the standard parser path calculates the new containers' owner IDs using the new level string.

The previous level's objects are cleared from the active list before that assignment. The audit found no normal transition sequence in which the same active list is intentionally kept and then rebound wholesale under the next level's key.

**Conclusion:** no new finding is opened for a normal level transition causing old MapContainer instances to be rebound under the next level name.

### 94.3. Remaining boundary

This is a static conclusion about the ordinary transition method. It does not prove that no external callback or UI object can retain a reference to an old MapContainer after the active list has been cleared. If such an old object later calls `h()`, its `Items` may already be bound to the old OwnerToken; `bindIfNeeded()` rejects a changed owner key rather than silently reassigning it (§92 / §81). That retained-reference path remains `UNRESOLVED`, but no direct caller demonstrating it was found in this pass.

The owner records for prior map keys are not cleared by `GameLevelData.k()`. This is consistent with preserving per-container identity records when returning to an already visited map. Reattachment still depends on exact equality of level string and coordinates after re-entry.


## 95. MapContainer coordinate uniqueness: exact parser behavior and unresolved data dependency

### 95.1. Coordinate source

The map parser `e/a/c/b.smali` creates a `MapContainer` at lines 8412–8414. It reads the map object's `x` property, parses it as `float`, converts it to `int`, and writes it directly to `MapObject.x` through `MapObject.d(I)V` (`e/a/c/b.smali:8480–8500`; `MapObject.smali:84–90`). It performs the equivalent operation for `y` and `MapObject.y` (`e/a/c/b.smali:8502–8522`; `MapObject.smali:92–98`). The setter stores the integer unchanged; no tile normalization or unique-ID generation occurs there.

The same parser separately reads the container's unique/looted tag and assigns it through `MapContainer.a(String)` (`e/a/c/b.smali:8524`; `MapContainer.smali:80–85`). That tag participates in the game's looted-container state path (`MapContainer.c()` -> `GameData.i(container_tag)`, §85), but it is **not** included in the ItemManager owner key.

### 95.2. List insertion does not reject duplicate coordinates

`GameLevelData.a(MapContainer)` simply obtains the active `containers` list and appends the new object (`GameLevelData.smali:500–509`). No duplicate check by object tag, coordinates, or owner key is performed in this method.

`ContainerOwnerBindingBridge.bindMapContainer()` derives ownerId solely as `CurrentLevel + ":" + x + ":" + y` (`ContainerOwnerBindingBridge.smali:67–90`). Thus, two MapContainer objects on the same level with exactly the same integer x/y coordinates would resolve to the same `MAP_CONTAINER` OwnerToken even if they carry different `container_tag` values.

### 95.3. Classification

- Coordinate parsing and raw storage: `STATIC-CONFIRMED`.
- Container list append without uniqueness validation: `STATIC-CONFIRMED`.
- ItemManager owner key omits `container_tag`: `STATIC-CONFIRMED`.
- Actual same-level duplicate container coordinates in target map resources: `UNRESOLVED`; the Smali-only control archive contains no map resource corpus for a full coordinate census.
- Resulting InstanceId collision: `INFERENCE`, conditional on duplicate coordinates and eligible non-stackable contents.

No F-023 is opened at this point. Before treating this as a defect, inspect the target-version map/TMX resources and count duplicate `(CurrentLevel, x, y)` tuples for MapContainer objects. If all coordinates are unique, the current key is statically consistent with the parser's identity inputs. If duplicates exist, compare their separate `container_tag` values and test whether the game can open both objects.


## 96. F-020 re-evaluation: `GrimoireExchangeV5.transferSlot()` is outside the normal exchange call graph

**Purpose:** distinguish the locally unsafe implementation described in the historical F-020 entry from the exchange flow that can actually be reached through the current Grimoire UI.

### 96.1. The dormant implementation still exists

The method `GrimoireExchangeV5.transferSlot(IZ)V` is present in the current archive. Its listener invokes it from `GrimoireExchangeV5$SlotListener.smali:83`. The method body examined in the main audit retains the previously documented weakness: it can physically remove the source item after a permissive identity transfer call without proving that the exact source `ItemRecord` was available and transferred.

This is a valid description of the method in isolation. It is not, by itself, proof that the user can reach that method in the current UI.

### 96.2. Construction and navigation chain

The only `new-instance` of `GrimoireExchangeV5` found in the complete current Smali archive is `GrimoireV5.smali:1415`, inside `GrimoireV5.chapterFor(Section)`. That construction is reached through `ensurePages(section)` after the chapter lookup at `GrimoireV5.smali:3623`.

The ordinary companion exchange entry is different:

1. `GrimoireGearV5.openExchange()` obtains the active companion and calls `GrimoireV5.openForCompanion(stage,npc)` (`GrimoireGearV5.smali:5117–5141`).
2. `openForCompanion(Stage,NPC)` sets `pendingCompanion` and always passes `Section.GEAR` to `GrimoireV5.open(...)` (`GrimoireV5.smali:4841–4866`).
3. The Grimoire constructor calls `ensurePages(current)` (`GrimoireV5.smali:707–714`), so the initially constructed companion page is GEAR, not EXCHANGE.
4. `GrimoireGearV5.openExchange()` then calls `goTo(Section.EXCHANGE)` (`GrimoireGearV5.smali:5140–5141`).
5. `goTo(Section)` forwards the target ordinal to `startTurn(ordinal,false)` (`GrimoireV5.smali:8117–8124`).
6. At the very beginning of `startTurn(IZ)V`, ordinal 7 plus a non-null companion is intercepted. The method constructs `GrimoireV5$ExchangeOpener`, calls `closeThen(Runnable)`, and returns (`GrimoireV5.smali:5815–5833`). This branch occurs before the later `ensurePages(p1)` invocation at line 5912.

Consequently, the normal EXCHANGE navigation does not reach `chapterFor(EXCHANGE)` and does not construct `GrimoireExchangeV5`.

### 96.3. Callsite census and boundary

The current archive contains these direct `openForCompanion(...)` callers:

- `e/a/d/y.smali:6370`;
- `CompanionExchangeButtons.smali:135`;
- `GrimoireGearV5$16.smali:67`;
- `GrimoireGearV5.smali:5136`.

Each entry uses `openForCompanion`, which begins at GEAR. The direct `openForHero(...)` callers pass GEAR as well. The complete `rebuild(Section)` callsite census contains only two calls from `GrimoireGearV5` and two from `GrimoireTraitsV5`; no EXCHANGE rebuild call was found. The sole direct call to `transferSlot(IZ)V` is the dormant `GrimoireExchangeV5$SlotListener` callback.

**STATIC-CONFIRMED:** there is no normal, statically visible UI call path in this archive that constructs/renders `GrimoireExchangeV5` for the current companion exchange action. The EXCHANGE tab is intercepted and delegates to the standard loot window instead.

**Boundary:** this is a static call-graph conclusion. It does not exclude reflection, external runtime injection, or a future caller that directly constructs the page. The method remains unsafe if such a caller is introduced.

### 96.4. F-020 status correction

The historical F-020 description remains useful as a warning about the isolated `GrimoireExchangeV5.transferSlot()` implementation, but its severity as a live user-facing path was overstated. For the current archive's normal Grimoire navigation it is marked:

- `SUPERSEDED` — operational reachability claim;
- `STATIC-CONFIRMED` — isolated method behavior remains present;
- `UNRESOLVED` — any nonstandard/reflection-based entry point not represented in the Smali call graph.

Do not patch `GrimoireExchangeV5.transferSlot()` solely to repair the normal exchange flow until it is established that this dormant page is intentionally reactivated. The actual exchange flow is documented in §§97–99.


## 97. Actual exchange-window construction: `ExchangeOpener` and `NPCBagLootable`

### 97.1. ExchangeOpener

`GrimoireV5$ExchangeOpener.run()V` is the action taken by the early EXCHANGE interception:

1. Reads `GrimoireV5.companion` (`ExchangeOpener.smali:45–49`).
2. Calls `CompanionExchangeState.begin(npc)` (`:51`).
3. Constructs `NPCBagLootable(npc)` (`:53–55`).
4. Obtains the standard window instance from `e/a/d/y` and its `X` field (`:57–61`).
5. Reads the Hero `Player` from `GameData` (`:65–70`).
6. Calls the standard `e/a/d/e/h.a(ILootable;Character;)V` with mode `1`, the `NPCBagLootable` adapter, and the Hero (`:63–71`).

The current archive has exactly one `new-instance NPCBagLootable`, at `GrimoireV5$ExchangeOpener.smali:53`. This establishes the adapter as the active companion exchange container in this path.

### 97.2. Constructor-side identity binding and seed

`NPCBagLootable.<init>(NPC)V` does not merely store the NPC reference. Before returning, it:

1. obtains the actual `NPC.bag():Items` object (`NPCBagLootable.smali:27–29`);
2. binds that exact `Items` object as owner type `COMPANION` and owner ID `NPC.spawn_id` (`:30–32`);
3. calls `ContainerIdentitySeed.seed(items,"COMPANION",spawn_id)` (`:33`).

`ContainerIdentitySeed.seed(Object,String,String)V` validates that the `Items` object resolves to an `OwnerToken` whose owner type and owner ID match the requested pair (`ContainerIdentitySeed.smali:20–35`). It then scans all 20 backpack slots (`:37–45`), skips empty slots and items for which `ItemStatusManager.isStackableItem(itemId)` is true (`:46–51`), and calls `ItemStatusManager.getInstanceId(items,slot,itemId)` for each populated eligible slot (`:53–55`).

There is also an earlier seed opportunity: the companion GEAR page built when `openForCompanion()` opens reads/binds the companion bag and calls `getInstanceId()` while building its bag rows (§§96.2 and prior companion-grimoire audit sections). The adapter constructor nevertheless performs a second, synchronous binding/seed immediately before the standard exchange window opens. The latter is the decisive pre-window guarantee for this flow.

**STATIC-CONFIRMED:** before the standard companion exchange window is handed to `e/a/d/e/h`, its actual companion `Items` bag is bound to `COMPANION:<spawn_id>` and all currently populated eligible non-stackable slots are passed through `getInstanceId()`.

**Boundary:** this does not guarantee that an item inserted or mutated after adapter construction but before an operation will retain the same record. The take/store bridge validations and runtime sequence remain relevant.


## 98. Actual TAKE path: Companion bag → Hero backpack

The standard TAKE loop is in `e/a/d/e/h.smali:4212–4295`.

### 98.1. Exact operation order

For the selected source slot and item ID:

1. Read the active `Lootable.h():Items` source and selected slot (`:4219–4222`).
2. Call `GroundLootPickupBridge.begin(source,slot,itemId)` (`:4223`). For `NPCBagLootable`, this is not the Ground Loot owner type and the bridge does not claim the operation.
3. Call `CompanionBagTransferBridge.begin(source,slot,itemId)` (`:4224`).
4. Call `ContainerToHeroTransferBridge.begin(source,slot,lootable,itemId)` (`:4225–4228`).
5. If this returns true, call `Character.q(itemId)` to add the item to the Hero (`:4237–4239`).
6. If the physical destination add succeeds, call `ContainerToHeroTransferBridge.finish(source,slot,itemId)` (`:4250–4252`).
7. If that finish returns true, call `Lootable.removeItem(sourceSlot)` (`:4265`).
8. Only after source removal, call `CompanionBagTransferBridge.finish(source,slot,itemId)` (`:4266`).
9. Finish/cancel the Ground Loot and container bridge contexts (`:4275–4293`).

### 98.2. Which bridge owns the NPC bag transfer

`ContainerToHeroTransferBridge.begin(...)` explicitly activates only for `MapContainer` and `WorldContainer` (`ContainerToHeroTransferBridge.smali:40–45`). For any other `Lootable`, including `NPCBagLootable`, it takes `:begin_allow` and returns true without activating a pending identity transfer (`:108–110`). Its `finish()` consequently takes `:finish_allow` and returns true when inactive (`:172–175`).

Therefore, the actual companion-to-Hero identity transfer is delegated to `CompanionBagTransferBridge`, not `ContainerToHeroTransferBridge`.

`CompanionBagTransferBridge.begin(Items,slot,itemId)` only activates for a non-stackable item whose source slot still contains the requested ID and whose resolved source owner is `COMPANION`. It then requires `getInstanceIdIfExists(source,slot,itemId) > 0` (`CompanionBagTransferBridge.smali:31–65`). The constructor seed in §97 supplies that record for the eligible populated slots present when the adapter is constructed.

### 98.3. Completion and remaining failure condition

`CompanionBagTransferBridge.onBackpackNewSlot(...)` captures the first newly populated destination slot only when the `Items` object is exactly `GameData.backpack` (`CompanionBagTransferBridge.smali:82–108`). It clears any stale record at that destination slot before storing the slot index.

After the source has physically lost the item, `finish()` validates the captured source and destination item IDs and calls `ItemStatusManager.transferSlotIfMatches(...)` (`:111–144`). If the destination slot was not captured, the destination item does not match, or the strict transfer returns false, the bridge calls `ItemStatusManager.clearSlot(source,sourceSlot)` (`:146–148`). This behavior is the conditional failure path already represented by F-014; it must not be mistaken for a successful identity transfer.

The source-side seed is now statically accounted for in this normal path. The destination Hero owner binding is a separate dependency and is not created by `NPCBagLootable` itself. That dependency is carried forward with F-012/F-014 rather than folded back into the superseded F-020.


## 99. Actual STORE path: Hero backpack → Companion bag

The standard STORE loop is in `e/a/d/e/h.smali:1677–1726`.

### 99.1. Exact operation order

For each selected item ID:

1. Obtain destination `Lootable.h():Items` and source `GameData.backpack` (`:1679–1684`).
2. Call `HeroToCompanionTransferBridge.begin(heroBackpack,companionBag,itemId)` (`:1685`).
3. Call `ContainerItemIdentityTransfer.begin(heroBackpack,companionBag,itemId,lootable)` (`:1686`).
4. Physically add the item to the companion using `Lootable.b(itemId)` (`:1688–1690`).
5. On add success, call `ContainerItemIdentityTransfer.finish(heroBackpack,itemId)` (`:1706–1708`).
6. If that returns true, remove the item from the Hero backpack with `Items.i(itemId)` (`:1710`).
7. Then call `HeroToCompanionTransferBridge.finish(heroBackpack,itemId)` (`:1711`).
8. If `ContainerItemIdentityTransfer.finish()` returns false, cancel `HeroToCompanionTransferBridge` and preserve the Hero source (`:1714–1716`). If the physical destination add fails, cancel both bridges (`:1718–1720`).

### 99.2. The generic container bridge is intentionally inactive for the companion adapter

`ContainerItemIdentityTransfer.begin(...)` only accepts `MapContainer` or `WorldContainer` as destination Lootable types (`ContainerItemIdentityTransfer.smali:48–60`). It intentionally excludes companion bags, which are assigned to the specialized `HeroToCompanionTransferBridge`.

For a non-Map/World destination such as `NPCBagLootable`, `begin()` returns without activating. In that inactive state, `ContainerItemIdentityTransfer.finish()` returns `true` immediately (`ContainerItemIdentityTransfer.smali:144–146`, `:214–216`). This is deliberate delegation, not a transfer success signal from the generic bridge.

### 99.3. Hero owner prerequisite and connection to F-012/F-015

`HeroToCompanionTransferBridge.begin(...)` starts only for a non-stackable item (`:40–44`). It then calls `ItemOwnerRegistry.resolveOwner(heroBackpack)` and requires the result to be an `ItemOwnerRegistry.OwnerToken` with `ownerType == "HERO"` (`HeroToCompanionTransferBridge.smali:46–55`). It similarly requires the destination to resolve to a `COMPANION` OwnerToken (`:57–66`), verifies the first matching source slot and item ID (`:68–73`), and only then calls `ItemStatusManager.getInstanceId(...)` (`:75–79`).

Crucially, `HeroToCompanionTransferBridge.begin()` does **not** call `bindItems()` or `HeroItemManagerBridge.sync()` for the Hero source. If the Hero backpack is not already mapped to a `HERO` OwnerToken, the bridge exits inactive before obtaining/creating the source InstanceId.

This distinction matters because the actual companion page can be opened directly by `e/a/d/y.smali:6350–6370`; that caller enters through `openForCompanion()` and does not itself open or refresh the Hero GEAR page. In contrast, the Hero GEAR page's `GrimoireGearV5.refresh()` explicitly binds the Hero backpack as `HERO:PLAYER` and calls `HeroItemManagerBridge.sync()` (`GrimoireGearV5.smali:9681–9695`). The `GrimoireGearV5.openExchange()` entry is reached from that Hero gear page; the direct companion-entry path is not guaranteed by its own call chain to have executed the same refresh first.

When `HeroToCompanionTransferBridge` remains inactive and the destination is `NPCBagLootable`, `ContainerItemIdentityTransfer` also remains inactive by design and its `finish()` returns true. The STORE loop then proceeds to `Items.i(itemId)` and physically removes the Hero source even though no specialized identity transfer was committed. Whether a prior restored record remains recoverable under a later rebind depends on the exact Hero-owner state and slot lifecycle; this cannot be promoted to a runtime loss claim without a log/test.

**STATIC-CONFIRMED:** the companion STORE call path has a Hero-owner-registration prerequisite which is not established by `NPCBagLootable` construction or by `HeroToCompanionTransferBridge.begin()` itself. A direct companion-page entry exists which does not locally perform the Hero GEAR refresh.

**INFERENCE / UNRESOLVED:** if that entry is used before the Hero backpack has been registered and synchronized by another earlier path, a non-stackable Hero→Companion STORE can proceed physically without a committed InstanceId transfer. Runtime reachability of this exact timing state remains to be tested. This is an extension of existing F-012 and F-015, not a separate finding ID.


## 100. Updated status of the exchange-related findings

| Finding | Updated status | Reason / next proof |
|---|---|---|
| F-020 | `SUPERSEDED` for normal current UI reachability; isolated method remains statically unsafe | `GrimoireExchangeV5` is not constructed by the normal EXCHANGE navigation. Keep the old method warning as a dormant-code note; do not treat it as the active user's exchange path. |
| F-012 | `OPEN`, scope strengthened | The direct companion-page entry does not itself bind/sync Hero backpack before STORE. Test fresh load → direct companion page → EXCHANGE → STORE a non-stackable item before opening Hero GEAR. |
| F-014 | `OPEN`, normal source pre-seed now established | `NPCBagLootable` seeds companion contents before the exchange window, but `CompanionBagTransferBridge.finish()` still clears the source record if strict destination transfer fails after physical removal. Test Hero destination owner binding and failure logging. |
| F-015 | `OPEN`, active STORE path precisely located | Hero→Companion STORE uses `HeroToCompanionTransferBridge`; on a failed post-removal `transferSlotIfMatches`, the bridge preserves the source record. Confirm whether the source item was already physically removed and whether later reconciliation clears or recovers it. |

No code was changed. F-020 is not being silently deleted from the historical audit: this continuation explicitly supersedes its live-call-graph interpretation based on the current control archive.


## 101. `Serializer.LoadGame(II)V`: exact ItemManager persistence order

**Purpose:** establish whether a loaded save restores ItemRecords before or after the game objects and owner containers are replaced, and whether the load path binds the newly deserialized Hero backpack.

### 101.1. Load entry and `SaveGameData` selection

The current implementation is `Serializer.a(II)V` (`Serializer.smali:128–671`), corresponding to the `LoadGame` path.

At entry it emits:

- `LOAD_BEGIN` through `ItemStatusDebugLog.logBoundary()` (`:131–132`);
- `LOAD_BEGIN_PRE_SNAPSHOT` through `ItemManagerLifecycleDiagnostic.dump()` (`:133–134`).

The method reads and deserializes `SaveGameData` (`:179–205`). If the saved `leveldata` is empty, it retries the serialized save payload up to three times (`:207–280`). The selected `SaveGameData` object is retained in `v1` until the success tail; it is copied to `v11` before `v1` is reused for the version string (`:643–646`).

### 101.2. Replace the live `GameData`

At `Serializer.smali:308–310`, the loader reads `SaveGameData.gamedata` and calls:

`GameData.a(GameData)V`

The target method is `GameData.smali:357–367`. Its complete body only:

1. writes `null` to the static `GameData.a` field;
2. assigns the supplied `GameData` object to that static field;
3. returns.

There is no `ItemOwnerRegistry.bindItems()`, `HeroItemManagerBridge.sync()`, `ItemStatusManager` call, or owner reset in this setter.

**STATIC-CONFIRMED:** the deserialized GameData becomes the live singleton without automatically binding its new `backpack` or Hero equipment objects to `HERO:PLAYER`.

### 101.3. Replace the live `GameLevelData`

At `Serializer.smali:378–380`, the loader reads `SaveGameData.leveldata` and calls:

`GameLevelData.a(GameLevelData)V`

The method is `GameLevelData.smali:610–1065`.

On its successful assignment branch it:

1. sets `GameLevelData.a` to the supplied level object (`:782–784`);
2. calls `GroundLootBridge.bindLevel(level)` (`:786`);
3. because `Serializer.e` is true during save loading, it follows the load-specific branch rather than the ordinary runtime NPC cleanup branch (`:788` onward).

The method's early invalid/empty-level branch can return before assigning the saved level and before calling `GroundLootBridge.bindLevel`; the outer serializer detects `GameLevelData.c` and invokes the fallback map reload path (`Serializer.smali:382–390`). Therefore the Ground Loot binding conclusion below applies to the successful saved-level assignment branch, not to the failed-level fallback.

### 101.4. Remaining level finalization before ItemManager restore

After the GameLevelData setter, `Serializer.a(II)V` performs the normal level finalization sequence:

- `GameLevelData.e()` (`Serializer.smali:393–397`);
- `GameLevelData.n()` (`:399–403`);
- `WorldFactions.b()` (`:405`);
- `GameLevelData.g()` (`:407–411`);
- map-item initialization when `mapItems` is null and iteration of map items (`:413–461`);
- tile loading and related state restoration (`:463–505`);
- clean-variable processing (`:515–620`);
- `GameLevelData.c()` and `GameLevelData.l()` (`:622–633`);
- `GameLevelData.b()` (`:656–660`).

The current `GameLevelData.b()V` body (`GameLevelData.smali:2292–2376`) checks duplicate NPC object IDs and resets duplicates. It does not bind the Hero backpack or call `HeroItemManagerBridge.sync()`.

`GameLevelData.c()V` (`:2413–2474`) updates NPC health state; `GameLevelData.l()V` (`:3173–3203`) updates map effects. Neither performs Hero ItemManager registration.

### 101.5. Restore occurs after normal game-state replacement

Only after the preceding steps does the loader execute:

- read `SaveGameData.itemManagerData` (`Serializer.smali:662–663`);
- call `ItemManagerPersistence.restore(Data)` (`:664`);
- emit `LOAD_SUCCESS` (`:666–667`);
- emit `LOAD_SUCCESS_POST_SNAPSHOT` through `ItemManagerLifecycleDiagnostic.dump()` (`:668–669`).

**STATIC-CONFIRMED:** for the successful saved-level path, ItemManager persistence restore occurs after the new `GameData` and `GameLevelData` objects have been installed and after the normal level finalization calls.

**STATIC-CONFIRMED:** the successful load sequence itself contains no call to `HeroItemManagerBridge.sync()`.

---

## 102. Persistence restore rebuilds canonical owner records, not live `Items` bindings

### 102.1. `ItemManagerPersistence.restore(Data)` exact behavior

The method is `ItemManagerPersistence.smali:124–251`.

For a supported non-null `Data` object with `version == 1`, it:

1. emits `RESTORE_BEGIN` and a pre-restore diagnostic snapshot (`:132–137`);
2. clears `ItemStatusManager.owners` (`:139–140`);
3. iterates serialized `OwnerData` (`:142–155`);
4. resolves each owner by `ownerType` and `ownerId` using `ItemOwnerRegistry.getOwner()` (`:157–160`);
5. reconstructs a new slot-to-`ItemRecord` map and imports valid records (`:163–215`);
6. restores `nextInstanceId`, taking the greater of the serialized counter and the next value inferred from imported records (`:217–224`);
7. emits the import count and a post-restore diagnostic snapshot (`:226–250`).

The import loop continues to reject excluded IDs, non-positive item IDs, and non-positive InstanceIds (`:180–195`).

### 102.2. `getOwner()` creates canonical tokens without a physical container

`ItemOwnerRegistry.getOwner(String,String)` (`ItemOwnerRegistry.smali:27–68`) builds the canonical key `ownerType + ":" + ownerId`. If the key is absent, it constructs an `OwnerToken` and inserts it into `ItemOwnerRegistry.owners` (`:53–63`). It does not require an `Items` object.

`ItemOwnerRegistry.bindItems(Object,String,String)` is a separate operation (`:71–91`). It obtains the canonical token, migrates any records keyed by the supplied physical object, and only then inserts the physical `Items` object into `itemsOwners` (`:77–86`).

`ItemOwnerRegistry.resolveOwner(Object)` (`:93–109`) returns the mapped token when the exact object exists in `itemsOwners`; otherwise it returns the original object unchanged (`:96–105`).

### 102.3. Two distinct registries must not be conflated

The successful restore path rebuilds `ItemStatusManager.owners` under canonical `OwnerToken` instances. It does **not** rebuild `ItemOwnerRegistry.itemsOwners` for the newly deserialized `GameData.backpack`, Hero equipment, companion bags, or map/world containers.

The `restore()` method clears and repopulates `ItemStatusManager.owners`; it does not clear or populate `ItemOwnerRegistry.itemsOwners`. The post-restore lifecycle dump is read-only: it enumerates owner tokens, Items bindings, physical slots, and records but does not call `bindItems()` or create missing records (`ItemManagerLifecycleDiagnostic.smali:11–248`).

**STATIC-CONFIRMED:** after successful restore, the canonical `HERO:PLAYER` token and its saved slot records can exist even while the new live Hero backpack object has no `itemsOwners` mapping.

**STATIC-CONFIRMED:** restored canonical records are not equivalent to a live object-to-token binding. A later bridge that requires `resolveOwner(backpack)` to return an `OwnerToken` still requires an explicit `bindItems()` call.

---

## 103. Load-time binding coverage: Ground Loot is rebound, Hero backpack is not

### 103.1. Ground Loot receives a load-time binding pass

On the successful `GameLevelData.a(GameLevelData)V` assignment branch, `GroundLootBridge.bindLevel(level)` is called at `GameLevelData.smali:786`.

`GroundLootBridge.bindLevel(GameLevelData)` (`GroundLootBridge.smali:61–83`) iterates the saved `level.loots` list and, for each `Loot` object, calls:

1. `GroundLootBridge.bindLoot(loot)` (`:77`);
2. `GroundLootIdentitySeed.onLootBound(loot)` (`:78`).

This is a real load-time object binding/seed path for the saved Ground Loot objects.

### 103.2. No equivalent Hero backpack load-time pass

A complete direct-call census in the current archive finds exactly three calls to `HeroItemManagerBridge.sync()`:

| Caller | Callsite | Context |
|---|---:|---|
| `GameData.a(PlayerCreation;I)V` | `GameData.smali:1286` | New-game/player creation path |
| `Player.y0()V` | `Player.smali:7250` | Hero inventory reset/reinitialization path |
| `GrimoireGearV5.refresh()V` | `GrimoireGearV5.smali:9695` | Hero GEAR page refresh |

There is no direct call from `Serializer.a(II)V`, `GameData.a(GameData)V`, or the successful `GameLevelData.a(GameLevelData)V` load branch.

The new-game callsite is part of the constructor path that creates a `Player` from `PlayerCreation`; it is not the deserialized-save setter. `Player.y0()` is a separate reset/reinitialization method. `GrimoireGearV5.refresh()` binds the current Hero backpack and syncs backpack/equipment when that page is refreshed (`GrimoireGearV5.smali:9681–9695`).

**STATIC-CONFIRMED:** the loaded Hero backpack is not automatically mapped to `HERO:PLAYER` by the current successful `Serializer.LoadGame()` sequence. The first explicit Hero binding in the direct call graph may therefore be deferred until a later Hero GEAR refresh or another bridge that explicitly binds the backpack.

### 103.3. Scope and caveat

This is a statement about the current Smali call graph and the three direct `HeroItemManagerBridge.sync()` callsites. It does not assert that every loaded game immediately exercises an unsafe operation: the Hero GEAR refresh can establish the binding before such an operation, and other specialized bridges may bind the Hero backpack on their own paths.

The exact sequence that matters for the companion STORE path is isolated in §104.

---

## 104. Combined load → direct Companion Grimoire → STORE path: concrete F-012/F-015 risk

**Purpose:** connect the persistence-order result to the actual exchange UI path already traced in §§96–100.

### 104.1. Preconditions after a successful save load

After the successful `Serializer.LoadGame()` path:

- the new `GameData` object is installed;
- its `backpack` is a new physical `Items` object from the deserialized game state;
- `ItemManagerPersistence.restore()` has reconstructed any saved `HERO:PLAYER` ItemRecords under the canonical owner token;
- the load path has not explicitly mapped the new Hero backpack object into `ItemOwnerRegistry.itemsOwners`;
- no `HeroItemManagerBridge.sync()` is called by the loader.

This is the statically established state. It is not dependent on the previous process's Hero `Items` object remaining alive: the object being loaded is the new `GameData.backpack`, and `itemsOwners` lookup is by physical object identity.

### 104.2. Direct companion entry does not repair the Hero binding

The direct companion-page entry at `e/a/d/y.smali:6370` calls `GrimoireV5.openForCompanion(...)`. As documented in §§96–99, that path opens the companion GEAR page and the standard exchange window.

The companion GEAR page and `NPCBagLootable` constructor bind/seed the companion's `Items` object as `COMPANION:<spawn_id>`. Neither operation binds the Hero backpack or calls `HeroItemManagerBridge.sync()`.

### 104.3. STORE bridge behavior when the Hero backpack is still unbound

The standard STORE loop (`e/a/d/e/h.smali:1677–1726`) calls `HeroToCompanionTransferBridge.begin(heroBackpack,companionBag,itemId)` before the physical add.

`HeroToCompanionTransferBridge.begin()` (`HeroToCompanionTransferBridge.smali:33–94`) requires:

1. `ItemOwnerRegistry.resolveOwner(heroBackpack)` to return an `OwnerToken` (`:46–50`);
2. that token's `ownerType` to equal `"HERO"` (`:51–55`);
3. the destination to resolve to a `COMPANION` token (`:57–66`);
4. a matching source slot and item ID (`:68–73`);
5. a positive source InstanceId (`:75–79`).

It does not call `bindItems()` or `HeroItemManagerBridge.sync()` for the Hero source.

When the newly loaded Hero backpack has no `itemsOwners` mapping, `resolveOwner(heroBackpack)` returns the raw `Items` object. The `instance-of OwnerToken` check fails and the specialized bridge remains inactive.

`ContainerItemIdentityTransfer` does not provide a fallback for this adapter: as established in §99, it only activates for `MapContainer` and `WorldContainer`; for `NPCBagLootable` it remains inactive, and its inactive `finish()` returns `true`.

The STORE loop can therefore continue through the ordinary physical operation:

1. `Lootable.b(itemId)` adds the item to the companion bag;
2. `ContainerItemIdentityTransfer.finish()` returns true because its context is inactive;
3. `Items.i(itemId)` physically removes the Hero source item;
4. `HeroToCompanionTransferBridge.finish()` is a no-op because its context never became active.

### 104.4. Physical add/remove methods do not independently commit the missing transfer

`Items.a(II)Z` (`Items.smali:92–216`) invokes `HeroToCompanionTransferBridge.onCompanionNewSlot()` only after placing a new non-stackable item in a destination slot (`:197–214`). That callback records a destination slot only if the specialized bridge has an active transfer context. It does not independently create or transfer an ItemRecord.

`Items.i(I)V` (`Items.smali:1017–1100`) performs the physical removal by item ID. Its body does not call `ItemStatusManager.clearSlot()`, `transferSlotIfMatches()`, `HeroBackpackRemovalBridge`, or `HeroItemManagerBridge.sync()`. It logs the mutation and updates the physical item/stack arrays.

Thus, in the inactive-bridge case, the physical add and remove do not themselves move the saved source ItemRecord.

### 104.5. Consequence and why the existing audit does not automatically repair it

The saved source record remains under the canonical `HERO:PLAYER` token unless another explicit cleanup path touches that slot. A later Hero GEAR refresh calls `HeroItemManagerBridge.sync()`, but its `auditBag()` pass only inspects populated physical backpack slots (`ItemManagerPhysicalAudit.smali:12–33`), and `sync()` only calls `getInstanceId()` for populated backpack/equipment slots (`HeroItemManagerBridge.smali:103–131`). It does not reverse-scan empty physical slots and clear their records.

When the companion bag is later seeded, the newly added item can receive a new InstanceId under the companion owner/slot. The original Hero slot record is not automatically moved to that destination by this path.

**STATIC-CONFIRMED:**
- the load sequence can leave the new Hero backpack object unbound while restored `HERO:PLAYER` records already exist;
- a direct companion entry exists that does not locally bind/sync the Hero backpack;
- `HeroToCompanionTransferBridge.begin()` refuses an unbound Hero backpack;
- the generic container bridge does not cover `NPCBagLootable`;
- the STORE loop can still perform physical add followed by `Items.i(itemId)`;
- the physical removal method has no independent ItemManager cleanup;
- the later Hero sync audit has no reverse pass for empty slots.

**INFERENCE / RUNTIME-TEST REQUIRED:** if a loaded save contains an eligible non-stackable Hero item with a persisted InstanceId and the user reaches the direct companion exchange path before any Hero binding occurs, STORE can physically move the item without transferring its saved InstanceId/status record. A later companion seed may assign a new InstanceId, while the original Hero record remains stale under its now-empty slot.

This is now a concrete, reproducible test hypothesis, not merely the earlier generic statement that load-time binding might be delayed.

### 104.6. Exact runtime test to close F-012/F-015

Use a save that contains at least one eligible non-stackable item in the Hero backpack and confirm its source `InstanceId` in the pre-test `item_manager_debug.txt` snapshot.

1. Fully close the game process, then launch and load that save.
2. Do not open the Hero GEAR page or any other UI path known to call `HeroItemManagerBridge.sync()`.
3. Use the direct companion-page entry through `e/a/d/y.smali` and open the standard EXCHANGE window.
4. STORE exactly one eligible non-stackable Hero item into the companion.
5. Capture the `LOAD_SUCCESS_POST_SNAPSHOT`, STORE bridge logs, physical mutation logs, and a post-STORE ItemManager snapshot.
6. Reopen Hero GEAR, then companion GEAR, and capture another snapshot.

Expected evidence if the static risk reproduces:
- no `HERO` owner binding for the newly loaded backpack before STORE;
- no accepted `HTC_BEGIN` for the selected item;
- physical `Items.i(itemId)` removal still occurs;
- no successful `transferSlotIfMatches()` for the Hero→Companion operation;
- the old `HERO:PLAYER` slot record remains or is later cleared independently;
- the companion slot is seeded with a different InstanceId, or remains unrecorded until that seed.

A control run should open Hero GEAR once before entering Companion EXCHANGE. In that control, the Hero owner binding and sync should exist before STORE, and the specialized transfer bridge should be eligible to activate.

### 104.7. Finding status update

| Finding | Updated assessment |
|---|---|
| F-012 | `OPEN`, static root cause now confirmed for the successful save-load path. The live Hero backpack is not bound by `Serializer.LoadGame()`. Keep runtime severity confirmation pending. |
| F-015 | `OPEN`, exact active STORE path and failure mechanism now established. Inactive transfer can fall through to physical removal; the remaining question is runtime reproduction and subsequent stale-record lifecycle. |
| F-016 | `OPEN`, directly relevant: `ItemManagerPhysicalAudit.auditBag()` and `HeroItemManagerBridge.sync()` do not reverse-scan empty slots, so a stale source record is not automatically removed by the later sync. |
| F-020 | No change from §96: superseded for normal current UI reachability; isolated dormant implementation remains unsafe. |

No Smali code was changed. This section is an audit result only.


## 105. Orphaned slot records survive save/load and can be reused by a later same-ID item

**Purpose:** determine whether a stale ItemRecord left in an empty physical slot is transient diagnostic debris or durable state that can affect a later item occupying the same slot.

### 105.1. `capture()` serializes records from the owner map, not from physical inventory

`ItemManagerPersistence.capture()` is implemented at `ItemManagerPersistence.smali:13–120`.

Its iteration is:

1. iterate `ItemStatusManager.owners` (`:22–43`);
2. create an `OwnerData` from each `OwnerToken`'s `ownerType` and `ownerId` (`:45–52`);
3. iterate every entry in that owner's slot-record `HashMap` (`:54–72`);
4. create a `RecordData` with the map key as `slot` (`:74–78`);
5. skip only IDs rejected by `ItemStatusManager.shouldSkipInstanceId()` (`:79–83`);
6. serialize `itemId`, `instanceId`, and `statuses` (`:90–97`);
7. append the OwnerData to the snapshot (`:108–110`).

The capture loop does not resolve the owner back to a live `Items` object, read the physical slot, compare the record's `itemId` with a current physical item, or reject records merely because the corresponding slot is empty.

**STATIC-CONFIRMED:** any non-excluded ItemRecord still present in `ItemStatusManager.owners` is eligible for persistence even when its owner/slot no longer contains a physical item.

### 105.2. Restore does not perform physical reconciliation

As established in §102, `restore()` imports each valid `RecordData` into the canonical owner token's slot map. Its import conditions are positive `itemId`, positive `instanceId`, and not excluded by `shouldSkipInstanceId()` (`ItemManagerPersistence.smali:180–215`).

It does not compare the imported slot with a live physical container. The post-restore diagnostic is read-only.

Consequently, an orphaned record that was captured under `HERO:PLAYER` can be restored into the same canonical owner/slot even if the current Hero backpack slot is empty.

### 105.3. A later item with the same itemId can reuse the orphaned InstanceId

`ItemStatusManager.getRecord(Object,int,int,boolean)` (`ItemStatusManager.smali:25–100`) resolves the owner and looks up the record by slot.

If a record exists, it compares only `ItemRecord.itemId` with the `itemId` passed by the caller (`:63–65`):

- if the IDs match, it returns the existing record (`:92–93`);
- if the IDs differ, it logs `SLOT_ITEM_MISMATCH_OLD` and proceeds to create a replacement record when creation is allowed (`:67–82`).

The method has no additional physical-instance discriminator beyond the owner token, slot, and itemId supplied by the caller. Therefore, if an orphaned record survives in an empty slot and a different physical item with the same itemId later occupies that same owner/slot, the existing record can be returned as if it belonged to that item.

`ItemManagerPhysicalAudit.auditSlot()` does not catch this same-ID case. It calls `getRecordIfExists()` and logs the record's InstanceId and itemId (`ItemManagerPhysicalAudit.smali:145–193`). It does not clear or replace a record when the current physical itemId equals the stale record's itemId.

### 105.4. Connection to F-012, F-015, and F-016

The conditional STORE failure path in §104 can leave the original Hero record behind after the physical source item is removed. The current Hero sync/audit does not reverse-scan empty slots (§104.5). `capture()` can then serialize that orphaned record, and `restore()` can import it again.

This creates two distinct risks:

1. **Status/identity loss on transfer:** the companion item may later receive a newly created InstanceId instead of the original Hero InstanceId.
2. **Stale identity reuse:** if a later item with the same itemId occupies the original Hero owner/slot before the orphaned record is explicitly cleared, `getRecord()` can return the old record and its InstanceId/statuses.

The second risk is conditional on slot reuse with the same itemId. It is not a claim that every empty-slot record will be reused.

**STATIC-CONFIRMED:** capture and restore preserve eligible orphaned records; `getRecord()` accepts an existing record when the itemId matches; the physical audit does not clear a matching same-ID record.

**INFERENCE / RUNTIME-TEST REQUIRED:** a stale record produced by an incomplete transfer can survive a save/load cycle and later be reused by a different physical item of the same itemId in the same owner/slot.

### 105.5. Targeted runtime test

This test should follow, or be performed separately from, the §104 STORE test:

1. Start with a save containing an eligible non-stackable item and a known Hero InstanceId in a known backpack slot.
2. Reproduce the direct Companion STORE path before Hero binding.
3. Confirm whether the old Hero record remains in the now-empty source slot.
4. Save, fully close the game, and reload the save.
5. Confirm whether `PERSIST_CAPTURE_INCLUDE` and the restore snapshot retain that record.
6. Place a different physical item with the same itemId into the original Hero slot.
7. Trigger the first operation that calls `getInstanceId()` or `getRecordIfExists()` for that slot.
8. Compare the resulting InstanceId and statuses with the original orphaned record.

A reproduced same-ID reuse would confirm the second consequence. If the orphaned record is removed by another path before step 7, record that exact cleanup caller and update F-016 accordingly.

### 105.6. Finding status

- **F-016 remains `OPEN`.** The missing reverse pass is now tied to a concrete persistence and same-ID reuse mechanism, not only an incomplete diagnostic snapshot.
- **F-012/F-015 remain `OPEN`.** Their direct STORE scenario is a potential source of such orphaned records.
- No new finding ID is opened: this is a downstream consequence of the existing empty-slot reconciliation gap.

No Smali code was changed.

## 106. `ItemStatusManager.clearSlot()` semantics and complete direct-call census

**Purpose:** determine whether physical-removal hooks reliably clear the canonical owner/slot record, including when the supplied `Items` object has not yet been bound to its stable owner token.

### 106.1. Exact implementation

`ItemStatusManager.clearSlot(Object,int)` is implemented at `ItemStatusManager.smali:311–340`.

The method:

1. emits `RECORD_CLEAR_SLOT` diagnostic boundary;
2. calls `ItemOwnerRegistry.resolveOwner(items)`;
3. if resolution returns null, exits;
4. uses the returned object as the key in `ItemStatusManager.owners`;
5. obtains that owner's slot `HashMap`;
6. logs the existing record as `CLEAR_SLOT_RECORD`;
7. removes the requested slot key.

Crucially, `clearSlot()` does **not** call `ItemOwnerRegistry.bindItems()` and does not search all owner maps for a matching physical object, owner type, or owner ID.

`ItemOwnerRegistry.resolveOwner(Object)` (`ItemOwnerRegistry.smali`, `resolveOwner`) returns the mapped `OwnerToken` when the physical `Items` object exists in `itemsOwners`. If it has no mapping, it returns the original object unchanged.

Therefore:

- for a bound `Items` object, `clearSlot(items,slot)` resolves to the canonical `OwnerToken` and can remove the canonical record;
- for an unbound `Items` object, it resolves to the raw `Items` instance and only attempts to remove a record from `owners[rawItems]`;
- it does not remove a record stored under `owners[OwnerToken("HERO","PLAYER")]`.

**STATIC-CONFIRMED:** calling `clearSlot()` with an unbound replacement Hero backpack does not clear the restored `HERO:PLAYER` record map. A caller that needs canonical cleanup must bind the physical object first or use a bridge that already holds the canonical owner token.

### 106.2. Complete direct-call census

Python exact-descriptor scan of the current archive:

- `ItemStatusManager.clearSlot(Ljava/lang/Object;I)V`: **70 direct callsites**;
- distributed across **19 Smali files**.

| File | Calls | Relevant methods / role |
|---|---:|---|
| `LostInventoryIdentityBridge.smali` | 42 | `bindFreshLostItems`, `copyBackpackSlot`, `copyEquipmentSlot`, `onLoseCopied`, `recoverAdd`, `recoverOverflow`, `reconcileLostItems`; explicit source/destination cleanup and rollback branches |
| `GroundLootBridge.smali` | 3 | `mergeSlot`; cleanup around merge/rollback |
| `ContainerToHeroTransferBridge.smali` | 2 | `finish`; destination rollback/failed identity path |
| `ShopSaleItemRecordBridge.smali` | 2 | `removeSoldItem`; source and destination record cleanup |
| `TakeAllIdentityTransfer.smali` | 2 | `finishItem`; destination/source cleanup branches |
| `CompanionBagTransferBridge.smali` | 2 | `onBackpackNewSlot`, `finish`; stale destination cleanup and source completion |
| `ContainerItemIdentityTransfer.smali` | 1 | `finish`; source cleanup for supported Map/World container transfer |
| `GroundLootPickupBridge.smali` | 1 | `finish`; source cleanup |
| `HeroBackpackRemovalBridge.smali` | 1 | `beforeRemove`; explicitly binds Hero before clearing |
| `HeroEquipmentItemBridge.smali` | 1 | `beforeRemoveByItemId`; equipment cleanup |
| `HeroToCompanionTransferBridge.smali` | 1 | `onCompanionNewSlot`; clears stale destination record before capture |
| `ItemTransferEngine.smali` | 1 | generic clear wrapper |
| `ItemStatusManager.smali` | 1 | `getRecord()` clears excluded/non-identity item slots |
| `Items.smali` | 1 | `ekPurge()` binds `HERO:PLAYER` before clearing invalid item slots |
| `GrimoireGearV5.smali` | 2 | `dropAmount`, `dropOne`; Hero GEAR drop cleanup |
| `GrimoireCompanionGearV5.smali` | 3 | `useOnCompanion`, `dropBagSlotAmount`, `dropBagSlotOne`; companion consumption/drop cleanup |
| `CompanionConsumableBridge.smali` | 1 | `useBagSlot`; companion consumption cleanup |
| `GrimoireExchangeV5.smali` | 2 | `transferSlot`, `useSlot`; isolated/dormant exchange implementation paths already discussed in §96 |
| `e/a/d/e/h.smali` | 1 | `t()`; legacy CharacterWindow Hero drop path |

**Census note:** the 70 count is direct invoke count, not number of unique methods. The 42 LostInventory calls are multiple branch-specific cleanup sites inside seven methods; they are not 42 independent user actions.

### 106.3. Callers that explicitly establish canonical binding

The following reviewed paths bind before clearing or operate inside a transfer that already validated/bound its owners:

- `HeroBackpackRemovalBridge.beforeRemove()` binds the passed backpack as `HERO:PLAYER` before `clearSlot()` (`HeroBackpackRemovalBridge.smali:24–38`).
- `Items.ekPurge()` binds `HERO:PLAYER` before scanning and clearing invalid slots (`Items.smali:650–680`).
- Companion bag bridges are entered after the companion bag is registered by `NPCBagLootable` construction / companion GEAR initialization; their source and destination owner tokens are validated by the bridge.
- Ground Loot paths bind the Loot `Items` object as `GROUND_LOOT` before seeding or transfer.
- LostInventory methods call their own bind helpers for the canonical `LOST_INVENTORY` owner before manipulating records.
- Hero GEAR drop methods run after `GrimoireGearV5.refresh()` binds/synchronizes the current Hero backpack.

The legacy CharacterWindow drop path is the reviewed exception and is detailed in §108.

---

## 107. Exact physical-removal and slot-movement census

**Purpose:** cross-check the ItemManager clear/transfer calls against the actual low-level `Items` mutators, using complete owner class and method descriptor rather than short obfuscated names.

### 107.1. Exact direct call counts

The exact-descriptor Python scan found:

| Physical method | Direct calls | Semantics |
|---|---:|---|
| `Items.i(I)V` | 12 | remove one item by `itemId`; stackable quantity is decremented when greater than one, otherwise the physical slot is emptied |
| `Items.j(I)V` | 23 | remove one item by slot; stackable quantity is decremented when greater than one, otherwise the physical slot is emptied |
| `Items.swapSlots(II)V` | 1 | swap complete physical slot contents and stack quantities |
| `Items.moveSlot(II)V` | 4 | move complete slot contents and stack quantity to destination, then clear source |

This corrects the preliminary broad-name scan reported during the live audit. That scan also matched `Character.i(I)V`, `Player.i(I)V`, and `Character.j(I)V`; those are not `Items` methods and are excluded from the exact census.

### 107.2. `Items.i(I)V` callsites

| Callsite | Classification |
|---|---|
| `ShopSaleItemRecordBridge.removeSoldItem()` (`:37`) | bridge-managed sale; clears source/destination records around physical sale |
| `GameData.E()` (`:532,:548,:564,:580`) | removes item IDs `0xa28` and `0xa29` from World Containers, Hero backpack, and Lost backpack; both IDs are explicitly identity-excluded by `ItemStatusManager.isIdentityExcluded()` (§87), so no eligible InstanceId is expected |
| `WorldContainer.a(I)` (`:79`) | implementation of `Lootable.a(I)`; its only interface caller is quantity-dialog result `h$m.result()`, which is entered only for stackable items; GameData.E calls are the excluded-ID special case above |
| `Character.a(Damage;IZI)` (`:10222`) | consumes `0xa35` Ankh item; `0xa35` is explicitly identity-excluded (§87) |
| `MapContainer.a(I)` (`:75`) | implementation of `Lootable.a(I)`; only quantity-dialog stackable removal path |
| `Loot.a(I)` (`:261`) | implementation of `Lootable.a(I)`; only quantity-dialog stackable removal path |
| `CharacterInventory.e(I)` (`:893`) | calls `HeroBackpackRemovalBridge.beforeRemove()` before physical removal; if item is equipped instead, calls `HeroEquipmentItemBridge.beforeRemoveByItemId()` |
| `NPCBagLootable.a(I)` (`:57`) | implementation of `Lootable.a(I)`; only quantity-dialog stackable removal path |
| `CharacterWindow.a(I)` (`e/a/d/e/h.smali:1710`) | Hero→container STORE removal; preceded by `HeroToCompanionTransferBridge.begin()` and `ContainerItemIdentityTransfer.begin()`, then committed after physical destination add. If the Hero source is unbound, the first bridge can remain inactive, as documented in §104. |

**STATIC-CONFIRMED:** all non-stackable `Items.i(I)` paths are either explicitly identity-excluded, call `HeroBackpackRemovalBridge`, or are the already documented conditional Hero→Companion STORE path. The `Lootable.a(I)` bulk path is stackable-only by the UI branch that creates `h$m`.

### 107.3. `Items.j(I)V` callsites

| Callsite | Classification |
|---|---|
| `ContainerToHeroTransferBridge.finish()` (`:146,:163`) | transfer commit/rollback; destination cleanup and source transfer are handled inside bridge |
| `GroundLootBridge.mergeSlot()` (`:192,:198,:208`) | merge/rollback; record clear/transfer paired with physical removal |
| `LostInventoryIdentityBridge.recoverAdd()` (`:558`) | recovery rollback/cleanup; record handling in same method |
| `LostInventoryIdentityBridge.reconcileLostItems()` (`:751`) | stale Lost Inventory slot removal with explicit record cleanup |
| `ContainerItemIdentityTransfer.finish()` (`:187,:205`) | container STORE/rollback; active only for supported Map/World owners |
| `TakeAllIdentityTransfer.finishItem()` (`:212`) | TAKE ALL source removal after identity transfer |
| `WorldContainer.removeItem()` (`:283`) | `Lootable.removeItem(slot)` implementation; ordinary TAKE invokes it only after `ContainerToHeroTransferBridge.finish()` succeeds |
| `MapContainer.removeItem()` (`:302`) | same standard TAKE lifecycle |
| `Loot.removeItem()` (`:547`) | same standard TAKE lifecycle |
| `NPCBagLootable.removeItem()` (`:243`) | same standard TAKE lifecycle; constructor binds/seeds companion bag, and CharacterWindow finishes transfer before invoking `removeItem` |
| `GrimoireGearV5.dropAmount()` (`:8726`) | Hero GEAR drop; clears source record when slot becomes empty; GEAR refresh binds/syncs Hero owner first |
| `GrimoireGearV5.dropOne()` (`:8868`) | same |
| `GrimoireExchangeV5.useSlot()` (`:576`) | isolated/dormant implementation; ordinary UI path is intercepted as described in §96 |
| `CompanionConsumableBridge.useBagSlot()` (`:84`) | companion consumption; clears source record after physical slot becomes empty |
| `GrimoireCompanionGearV5.equipItem()` (`:2074`) | when no prior equipment item exists, removes selected bag slot; then calls `ItemStatusManager.swapSlots(bag,sourceSlot,100+equipmentSlot)` at `:2081` so the identity record is moved into the equipment key. When old gear exists, physical `Items.c(II)` swaps items and the same identity swap follows. |
| `GrimoireCompanionGearV5.useOnCompanion()` (`:2161`) | companion use; clears record when source slot becomes empty |
| `GrimoireCompanionGearV5.dropBagSlotAmount()` (`:3237`) | companion drop; clear source record only when slot becomes empty; Ground Loot identity bridge handles transfer |
| `GrimoireCompanionGearV5.dropBagSlotOne()` (`:3317`) | same |
| `CharacterWindow.t()` (`e/a/d/e/h.smali:2593`) | Hero drop; source cleanup is a direct `clearSlot()` call after physical removal, but this method does not bind the Hero backpack. Detailed in §108. |

**STATIC-CONFIRMED:** the low-level `Items.j(I)V` itself does not clear ItemRecords. Most callers pair it with explicit bridge logic. The legacy CharacterWindow Hero drop path has a binding gap when it runs against an unbound post-load Hero backpack.

### 107.4. Slot movement

- `GrimoireCompanionGearV5.moveBagSlot()` performs one `Items.swapSlots(II)V` followed immediately by `ItemStatusManager.swapSlots()` on the same companion bag (`:2250` and next identity call). This keeps bag slot records aligned.
- `GrimoireGearV5.moveInPack()` performs four physical `Items.moveSlot(II)V` calls across empty-destination moves and three-step swaps using a temporary free slot. Each physical move is followed by `ItemStatusManager.moveSlot()` for the same source/destination pair. The ItemRecord follows the physical item at each step.

No direct `Items.swapSlots` or `Items.moveSlot` caller without a corresponding ItemStatusManager slot operation was found in the current archive.

---

## 108. Legacy CharacterWindow Hero drop can clear the wrong owner map after save load

**Purpose:** determine whether the direct `clearSlot()` call in the legacy CharacterWindow drop path can clean restored Hero records when the live Hero backpack has not yet been bound after loading a save.

### 108.1. Source path

`CharacterWindow.t()V` (`e/a/d/e/h.smali:2530–2610`) handles dropping the selected Hero backpack item to the ground.

The relevant order is:

1. resolve the Hero's backpack through `CharacterSheet.l()` (`:2550–2555`);
2. call `DropIdentityDiagnostic.beginDrop(backpack,slot,itemId)` (`:2573`);
3. create/register Ground Loot through `GameLevel.a(x,y,itemId)` (`:2577`);
4. reacquire the Hero backpack (`:2584–2589`);
5. physically remove the source slot with `Items.j(slot)` (`:2593`);
6. if the slot is now empty, call `ItemStatusManager.clearSlot(backpack,slot)` (`:2596–2602`);
7. call `DropIdentityDiagnostic.finishDrop()` (`:2605`).

The method contains no call to `HeroItemManagerBridge.sync()` and no call to `ItemOwnerRegistry.bindItems(backpack,"HERO","PLAYER")`. A full-file scan of `e/a/d/e/h.smali` finds no such binding/sync call. This is distinct from `GrimoireGearV5.dropAmount/dropOne`, whose enclosing Hero GEAR refresh binds the Hero owner before the drop UI is available.

### 108.2. Diagnostic does not establish binding

`DropIdentityDiagnostic.beginDrop()` (`DropIdentityDiagnostic.smali:37–75`) validates the physical source slot and calls `ItemStatusManager.getInstanceIdIfExists(backpack,slot,itemId)`.

It does not call `bindItems()`. `getInstanceIdIfExists()` uses `ItemStatusManager.getRecord(...,create=false)`, which calls `ItemOwnerRegistry.resolveOwner()`. For an unbound replacement Hero backpack, this resolves to the raw `Items` object, not the canonical `HERO:PLAYER` token. The lookup therefore does not see a restored record held under `HERO:PLAYER` and records `sourceInstanceId=0`.

When GameLevel registers the new `Loot`, `GroundLootBridge.bindLoot()` binds its `Items` object to `GROUND_LOOT`, then `GroundLootIdentitySeed.onLootBound()` scans all non-stackable items and calls `getInstanceId()` for each. If the diagnostic has no source record to transfer, this seeding path can create a new Ground Loot InstanceId instead of preserving the original Hero InstanceId.

### 108.3. Source cleanup does not reach the canonical Hero record

After `Items.j(slot)`, `CharacterWindow.t()` calls `clearSlot(backpack,slot)` directly. As established in §106.1, `clearSlot()` does not bind the object. If the live backpack is still unbound, `resolveOwner()` returns the raw backpack object and cleanup looks for `owners[rawBackpack]`.

The persisted record, however, remains under `owners[OwnerToken("HERO","PLAYER")]`. It is not removed by this call.

The later `DropIdentityDiagnostic.finishDrop()` only verifies/logs source removal and the Ground Loot InstanceId. It does not bind or clear the canonical Hero owner record.

### 108.4. Resulting conditional failure chain

Under the post-load precondition from §104:

1. restored Hero ItemRecord exists under `HERO:PLAYER`;
2. loaded Hero backpack is not yet in `itemsOwners`;
3. CharacterWindow drop starts without binding it;
4. `beginDrop()` cannot see the restored source record and captures InstanceId 0;
5. Ground Loot is bound and seeded, potentially creating a new InstanceId;
6. physical Hero source slot is removed;
7. `clearSlot()` resolves the unbound Hero backpack to itself and fails to remove the canonical `HERO:PLAYER` record;
8. the old Hero record can remain orphaned and be persisted by `ItemManagerPersistence.capture()` (§105).

**STATIC-CONFIRMED:** the CharacterWindow drop method has no Hero binding call; `DropIdentityDiagnostic.beginDrop()` does not bind; `clearSlot()` does not bind; Ground Loot seeding creates records for eligible items after the Loot owner is bound.

**INFERENCE / RUNTIME-TEST REQUIRED:** if a loaded save is dropped through this CharacterWindow path before any Hero-binding UI/bridge runs, the original Hero InstanceId may not transfer to Ground Loot and the canonical Hero source record may survive as an orphan. The path is structurally parallel to the STORE risk in §104, but it is a distinct physical action and should have its own runtime test.

### 108.5. Targeted runtime test

1. Prepare a save with an eligible non-stackable item in a known Hero backpack slot and record its InstanceId/statuses.
2. Fully close the game and reload the save.
3. Do not open Hero GEAR or invoke another known Hero bind/sync path.
4. Open the legacy CharacterWindow/container UI and drop that exact item to the ground.
5. Capture `DROP_BEGIN`, `GROUND_LOOT_BIND`, `GROUND_LOOT_SEED`, `DROP_TRANSFER`, `INV_REMOVE_SLOT`, and `RECORD_CLEAR_SLOT` logs.
6. Compare the Ground Loot InstanceId with the pre-load Hero InstanceId.
7. Inspect the Hero owner snapshot after the drop and after a save/reload.

Control run: open Hero GEAR once before the drop. The source backpack should then resolve to `HERO:PLAYER`, and the diagnostic should be able to read/transfer the original InstanceId.

### 108.6. Finding updates

| Finding | Updated assessment |
|---|---|
| F-012 | `OPEN`. The missing post-load Hero backpack binding affects at least two concrete pre-bind operations: direct Companion STORE (§104) and legacy CharacterWindow drop (§108). |
| F-015 | `OPEN`. The Companion STORE failure mechanism remains as §104; this section adds a separate drop path, not a new STORE finding. |
| F-016 | `OPEN`. The CharacterWindow drop path supplies another source of canonical orphan records because its cleanup call does not bind the Hero backpack. |
| F-004 | No status change. The diagnostic false-positive for excluded IDs is separate from the newly identified unbound-owner behavior. |
| F-020 | No status change. The dormant GrimoireExchangeV5 path remains superseded for normal UI reachability. |

No Smali code was changed. No APK was built or tested.


---

## 109. Shop sale: canonical Hero binding and record removal order

**Purpose:** verify that selling a non-stackable Hero item removes the correct ItemRecord, including immediately after save load and before the normal Hero GEAR binding path.

### 109.1. Actual UI caller

The sale branch is in `CharacterWindow.a(I)V` (`e/a/d/e/h.smali:1599–1673`). It is selected when `Lootable.getType()` equals `LootableType.d` (`:1633–1641`). The method calculates the sale reward and loops once per sold unit (`v0` from 1 through requested quantity, inclusive; `:1659–1673`). Each iteration passes the current `GameData.backpack`, selected `itemId`, the window's `Y0` field, and loop index to `ShopSaleItemRecordBridge.removeSoldItem()` (`:1662–1669`).

### 109.2. Bridge behavior

`ShopSaleItemRecordBridge.removeSoldItem(Items,int,int,int)` (`ShopSaleItemRecordBridge.smali:16–39`) performs this order:

1. `ItemOwnerRegistry.bindItems(backpack,"HERO","PLAYER")` (`:19–22`);
2. locate the first physical slot containing the requested `itemId` with `Items.f(itemId)` (`:24–25`);
3. if a slot exists, clear its ItemRecord through the returned canonical owner token (`:27–35`);
4. physically remove one unit with `Items.i(itemId)` (`:36–37`).

The extra two integer arguments are passed by the caller but are not read by the bridge. The loop itself controls the number of sold units.

### 109.3. Assessment

**STATIC-CONFIRMED:** unlike the legacy CharacterWindow drop path (§108), the sale bridge explicitly binds the live Hero backpack before looking up and clearing its record. Therefore the post-load raw-Items-versus-canonical-OwnerToken mismatch does not apply to this sale path.

For a non-stackable item, `Items.i(itemId)` empties the first matching slot and the bridge has already cleared that exact slot's record. For a stackable item, the bridge also clears any record associated with the first matching slot before decrementing its quantity; stackable items are not expected to own an InstanceId, so this also removes any stale record that might have been attached to that slot.

**No new finding opened.** The source path is statically covered. Runtime sale testing remains useful as regression coverage but is not required to establish the binding order.

---

## 110. Inventory mutators beyond `Items.i()` and `Items.j()`

**Purpose:** identify physical slot changes that bypass the two removal methods and confirm whether their callers synchronize ItemManager records.

### 110.1. Complete mutator review in `Items.smali`

The current `Items` implementation exposes several additional mutators:

| Method | Physical effect | ItemManager handling / assessment |
|---|---|---|
| `a()V` | replaces `itemList` and `stackUnits` with new empty arrays | reset caller binds backpack and inventory to the same `HERO:PLAYER` token, then clears that owner before the reset; see §111 |
| `a(II)Z` | adds one item or increments stack quantity | contains the previously audited new-slot callbacks for Ground Loot, companion and transfer bridges; existing stack increments do not create a new item instance |
| `a(ArrayList)Z` | adds each itemId from a list, incrementing stack quantities or writing new physical slots | only direct caller found is `Loot.<init>(IILjava/util/ArrayList;I)`; Ground Loot is subsequently bound and seeded through the audited Loot binding lifecycle |
| `b(II)V` | moves contents into an empty slot and clears source arrays | both callsites immediately call `ItemStatusManager.moveSlot()` with the same source/destination indices |
| `c(II)V` | directly writes an itemId into a selected slot | reviewed callsites pair the physical write with a matching ItemStatusManager slot swap/move; see §110.3 |
| `h()V` | bulk-takes every item from a Lootable container and directly clears successfully transferred physical slots | wraps the operation in `TakeAllIdentityTransfer.beginBulk/beginItem/finishItem/endBulk`; previously audited in §§73–76 and §107 |
| `ekPurge()V` | clears slots whose item definitions cannot be resolved | explicitly binds the supplied object as `HERO:PLAYER` before clearing ItemRecords and physical arrays (`Items.smali:644–703`) |
| `swapSlots(II)V` | swaps physical slot contents and stack counts | the only direct caller pairs it with `ItemStatusManager.swapSlots()` |
| `moveSlot(II)V` | moves physical slot contents and stack count | all four direct calls pair with `ItemStatusManager.moveSlot()` |

The private `Items.i()V` only initializes `stackUnits` if absent and calls `c()V` to normalize stack quantities. It does not clear or relocate item IDs.

### 110.2. `Items.b(II)V`: drag into empty slot

There are exactly two direct callers, both in `e/a/d/e/i.smali` inside the CharacterWindow drag handler:

- Hero backpack source slot to another empty Hero backpack slot: `Items.b(source,destination)` at `:131`, immediately followed by `ItemStatusManager.moveSlot(backpack,source,destination)` at `:133`.
- Lootable container source slot to another empty container slot: `Items.b(source,destination)` at `:234`, immediately followed by `ItemStatusManager.moveSlot(containerItems,source,destination)` at `:236`.

**STATIC-CONFIRMED:** both direct callers keep physical slot and ItemRecord movement paired. No unpaired direct `Items.b(II)V` call was found.

### 110.3. `Items.c(II)V`: direct slot write

Four direct callsites were found:

1. `CharacterInventory.a(I)Z` (`CharacterInventory.smali`, method beginning at `:~250`): Hero equip flow writes the displaced item into the backpack. The enclosing method invokes the Hero equipment snapshot/equip bridge around the physical equipment mutation; this is not a bare, untracked item overwrite.
2. `GrimoireCompanionGearV5.equipItem()` (`:2070`): when an old equipment item exists, it is written into the selected companion bag slot. The method then calls `ItemStatusManager.swapSlots(bag,sourceSlot,100+equipmentSlot)` (`:2076–2082`) to exchange the selected bag record and equipment record.
3. `GrimoireExchangeV5.transferSlot()` (`:451`): isolated/dormant exchange implementation discussed in §96; ordinary exchange UI is intercepted through the standard CharacterWindow path.
4. `GrimoireGearV5.unequip(II)` (`:10859` and `:10871`): writes the unequipped item into the selected backpack slot, moves its record from the temporary slot to the selected slot, then clears the temporary physical slot. The identity move is explicitly paired at `:10861–10864`.

**STATIC-CONFIRMED:** no active, reachable `Items.c(II)V` caller was found that writes an eligible item into a slot without an accompanying ItemManager transfer/swap operation. The dormant exchange path remains excluded from normal UI reachability conclusions.

### 110.4. `Items.a(ArrayList)Z`: Loot construction

The only direct caller is `Loot.<init>(IILjava/util/ArrayList;I)V` (`Loot.smali:176`). The method adds item IDs and stack counts to the Loot's `Items` object (`Items.smali:219–325`). It does not itself create ItemRecords. The established Ground Loot lifecycle subsequently calls `GroundLootBridge.bindLoot()` and `GroundLootIdentitySeed.onLootBound()`, which binds the physical `Items` object to `GROUND_LOOT` and seeds eligible non-stackable slots. This is consistent with the existing design: physical container construction first, owner binding and identity seeding when the Loot enters the level.

### 110.5. `Items.h()V`: bulk removal

`Items.h()` is called by the four Lootable container implementations (`Loot`, `MapContainer`, `NPCBagLootable`, `WorldContainer`) through their `b()V` methods. It begins `TakeAllIdentityTransfer` bulk context, starts identity transfer for each physical slot, calls `Player.q(itemId)` to add items to Hero, then calls `finishItem()` and clears the source arrays only when the transfer reports success (`Items.smali:870–967`). This is not an untracked direct clear; it is the established TAKE ALL transfer pipeline.

---

## 111. Full reset through `Player.y0()`: why `Items.a()` does not leave old Hero records

**Purpose:** resolve whether `Items.a()V` is a record-orphaning reset operation.

`Player.y0()V` (`Player.smali:~7180–7253`) performs this relevant order:

1. obtains the current `GameData.backpack` and binds it to `HERO:PLAYER` (`:7200–7205`);
2. obtains the current `CharacterInventory` and also binds it to the same `HERO:PLAYER` owner token (`:7206–7208`);
3. calls `ItemStatusManager.clearOwner()` with the `CharacterInventory` object (`:7209`);
4. replaces the `CharacterInventory` object;
5. calls `Items.a()V` on the Hero backpack, resetting its physical arrays (`:7211–7225`);
6. adds the reset/default item and performs `HeroItemManagerBridge.sync()` (`:7231–7250`).

Because both the backpack and equipment inventory are bound to the same canonical `HERO:PLAYER` token before `clearOwner()`, clearing the owner through the inventory object clears the shared Hero record map, including backpack-slot records. The subsequent physical backpack reset therefore does not leave the prior Hero ItemRecords behind.

`Player.y0()` is reached through at least two direct callers in this archive:

- `ScriptedAction.a()` (`ScriptedAction.smali:1503–1520`), in the script-action reset branch;
- `GameData.d()` (`GameData.smali:1907–1935`), in the corresponding GameData reset/reinitialization flow.

It is also part of the new-player creation lifecycle via `GameData.a(PlayerCreation;I)V`, which performs the final Hero sync after player creation.

**STATIC-CONFIRMED:** `Items.a()` is not an unhandled identity-reset gap in the current implementation. The canonical owner is cleared before physical reset, and the later sync registers the new physical contents. No new finding opened.

---

## 112. Updated findings and remaining scope after mutator census

| Finding | Status after §§109–111 |
|---|---|
| F-012 | `OPEN`. Post-load Hero backpack binding remains absent from Serializer load; active pre-bind risks documented in §§104 and 108. Shop sale is covered because its bridge binds explicitly. |
| F-015 | `OPEN`. Companion STORE failure path remains conditional and requires runtime reproduction. |
| F-016 | `OPEN`. Reverse audit still does not remove orphan records; concrete sources remain the unbound transfer/drop paths. |
| F-020 | No change. Dormant GrimoireExchange implementation remains distinct from active standard UI transfer. |
| New finding from `Items.a()` reset | Not opened. Shared canonical owner is cleared before arrays are reset. |
| New finding from direct slot mutators | Not opened. All reviewed active direct callers pair physical changes with ItemManager transfer/swap logic. |

**Remaining audit work:** continue beyond `Items` mutators into other classes that write `Items.itemList` or `stackUnits` directly, then inspect quest/script inventory grants and non-UI inventory reset/recovery paths. The current conclusions are limited to the exact Smali archive identified below.

**Control archive:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Archive integrity:** ZIP test passed; 4,934 entries.  
**Code changes:** none. **APK build/test:** none.


---

## 113. Cross-class direct writes to `Items.itemList` and `Items.stackUnits`

**Purpose:** verify whether any class bypasses the audited `Items` mutator methods by writing directly to the physical inventory arrays.

A repository-wide exact field-write scan was run against the current Smali archive for `iput*` and `aput*` instructions referencing:

- `Items.itemList:[I`
- `Items.stackUnits:[I`

Results:

- `itemList` is assigned only in `Items.<init>()` and `Items.a()V`.
- `stackUnits` is assigned only in `Items.<init>()`, private `Items.i()V` initialization, and `Items.a()V` reset.
- No other class writes either field directly.

**STATIC-CONFIRMED:** there are no cross-class direct array writes that bypass the public `Items` mutators in this archive. The physical inventory mutation surface is therefore bounded by the `Items` methods reviewed in §§107 and 110, plus construction/reset.

This is a source-level result for this exact archive; reflection or native code is outside the scope of the Smali field-write scan.
---

## 114. Reward item grants and immediate InstanceId registration

**Purpose:** check whether quest/reward grants insert non-stackable items through a separate path that can miss ItemManager identity registration.

### 114.1. `Reward.b()` grant path

`Reward.b()V` (`Rules/Reward.smali:76–133`) handles positive `item_id` as an item reward. It:

1. obtains `GameData.backpack`;
2. captures the first free backpack slot with `Items.b()` before insertion (`:87–94`);
3. inserts the reward through `Items.a(itemId)` (`:96–97`);
4. only if insertion succeeds, calls `RewardItemIdentityBridge.onRewardAdded(backpack,itemId,firstFreeSlot)` (`:98–100`).

Negative `item_id` values are handled as gold and do not enter ItemManager item identity logic (`:104–130`).

### 114.2. `RewardItemIdentityBridge`

`RewardItemIdentityBridge.onRewardAdded(Items,int,int)` (`RewardItemIdentityBridge.smali:8–37`) validates:

- non-null backpack;
- non-negative captured slot;
- positive itemId;
- item is not stackable;
- captured slot now physically contains the expected itemId.

It then binds the exact backpack object to `HERO:PLAYER` and calls `ItemStatusManager.getInstanceId(backpack,slot,itemId)` to create/register the identity record.

### 114.3. Assessment

**STATIC-CONFIRMED:** ordinary `Reward.b()` item grants have an immediate post-insertion identity hook for eligible non-stackable items. Stackable rewards are intentionally excluded from per-item InstanceId creation. If the backpack is full and `Items.a(itemId)` returns false, the bridge is not called; the method's existing behavior does not add an identity record for a failed insertion.

This path also binds the exact Hero backpack object, so a reward granted after save load can establish the canonical mapping before later Hero inventory operations.

**No new finding opened.** This closes the `Reward.b()` grant path specifically; it does not close the separate ScriptedAction `GainItem/GainItems` gap from §§75 and 78, nor the unresolved general `CharacterSheet.a(I)` callers listed in §75.

### 114.4. Direct `Items.a(I)` callsite census note

The exact direct callers include:

- `CharacterSheet.a(I)` (the central Hero grant method, already audited in §75);
- `Reward.b()` (covered above);
- Loot, MapContainer, WorldContainer, NPCBagLootable and Shop container additions;
- MapContainer quest/loot-table population;
- `PlantSpawn.z()` and related world-spawn paths;
- LostInventory recovery/copy helpers;
- companion unequip and the dormant GrimoireExchange implementation;
- `GrimoireStackDropHelper.createGroundStack()`.

These are not one uniform ownership path. Container constructors/binders, LostInventory helpers, companion owner binding, and Hero reward/grant bridges are distinct and must be evaluated by owner type and lifecycle rather than assuming every `Items.a(I)` call should register a Hero record.

---

## 115. Updated audit boundary

The current archive's physical mutation review now covers:

- exact direct calls to `Items.i(I)` and `Items.j(I)`;
- direct slot relocation through `b(II)`, `c(II)`, `swapSlots(II)`, and `moveSlot(II)`;
- bulk TAKE ALL through `h()`;
- inventory reset through `a()`;
- list-based Loot construction through `a(ArrayList)`;
- invalid-item purge through `ekPurge()`;
- direct writes to the underlying `itemList` and `stackUnits` fields;
- the explicit Hero Reward insertion path.

**Next unresolved grant families:**

1. ScriptedAction `GainItem` and `GainItems` (the known static gap; actual runtime script item IDs and stackability still need data-source inspection).
2. Remaining `CharacterSheet.a(I)` callers, particularly the two ScriptedAction calls and `Helpers/Patching` candidate from §75.
3. World/container generation and spawn-time additions, to ensure every owner is bound/seeded before an item can be moved or saved.

No Smali code was changed. No APK was built or runtime-tested.

**Control archive:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Archive integrity:** ZIP test passed; 4,934 entries.


---

## 116. `ScriptedAction` item grants: exact action dispatch and callsites

**Purpose:** close the unresolved `GainItem` / `GainItems` grant family from §§75, 78 and 115 using the exact current Smali implementation.

### 116.1. Action names and enum mapping

`ScriptedAction$ActionType.smali` declares the literal action names `GainItem` and `GainItems` (lines 280–316). The parser dispatches both from `ScriptedAction.a()V`:

- `GainItems` branch: `ScriptedAction.smali:4529–4565`, label `:pswitch_5e`.
- `GainItem` branch: `ScriptedAction.smali:4680–4707`, label `:pswitch_61`.

The `GainItem` branch parses the action payload as one integer item ID and invokes:

`CharacterSheet.a(I)Z` at `ScriptedAction.smali:4705`.

The `GainItems` branch splits the payload by comma, parses element 0 as item ID and element 1 as quantity, then invokes the same `CharacterSheet.a(I)Z` in a loop at `:4561`.

### 116.2. `GainItems` quantity loop: correction to §78

The exact register initialization at the beginning of `ScriptedAction.a()V` is:

- `v1 = 0` — first array element, item ID;
- `v2 = 1` — second array element, quantity.

In `:pswitch_5e`, `v0` is initialized from `v2`, therefore the loop counter starts at **1**. The condition is `if-gt v0, parsedQuantity, :cond_36`, followed by one call to `CharacterSheet.a(itemId)` and `v0++`.

Therefore, for a positive quantity `N`, the method makes **exactly N attempts**, not N+1. The earlier wording in §78 that described `0..N` / `N+1` attempts was incorrect and is superseded by this exact instruction-level reconstruction.

Examples:
- `GainItems#1002,70` → 70 add attempts for item 1002.
- `GainItems#2015,3` → 3 add attempts for item 2015.
- A non-positive quantity performs no loop iterations under this condition.

The return value of `CharacterSheet.a(I)Z` is not read by this loop. The action does not itself branch on successful insertion or invoke any ItemManager identity bridge.

### 116.3. Direct ItemManager coverage

Neither branch invokes:
- `RewardItemIdentityBridge`;
- `HeroItemManagerBridge.sync()`;
- `ItemOwnerRegistry.bindItems()`;
- `ItemStatusManager.getInstanceId()`.

Both actions therefore reach the generic Hero grant method without a local identity registration step. This differs from the dedicated `Reward.b()` path in §114, which explicitly calls `RewardItemIdentityBridge` after a successful insertion.

**STATIC-CONFIRMED:** the two `ScriptedAction` grant branches are not identity-aware in the current Smali archive.

---

## 117. What `CharacterSheet.a(I)Z` does with a scripted grant

The central method `CharacterSheet.a(I)Z` (`CharacterSheet.smali:2556–2635`) obtains `GameData.backpack` and calls `Items.a(itemId)` (`:2559–2567`).

- If insertion succeeds, it returns `true` without calling an ItemManager bind, sync, or identity-creation bridge.
- If insertion fails, it calls `GameLevel.a(x,y,itemId)` (`:2571–2587`) to drop the item into the world, logs the full-inventory warning, and returns the failed insertion result.
- The overflow world-drop path is separately wired into the Ground Loot lifecycle already audited in §77; that does not repair the successful Hero-backpack insertion path.

`Items.a(II)` does have callbacks for several named transfer contexts (`GroundLootPickupBridge`, `CompanionBagTransferBridge`, `HeroToCompanionTransferBridge`, and `TakeAllIdentityTransfer`). The `ScriptedAction` branches do not begin any of those contexts. There is no generic Reward/ScriptedAction callback in the current `Items.a(II)` implementation.

**STATIC-CONFIRMED:** when a scripted grant successfully inserts an eligible non-stackable item into an empty Hero backpack slot, this code path does not immediately create its ItemRecord/InstanceId. If the backpack is full, the item follows the separate Ground Loot overflow route instead.

---

## 118. GitHub reference data: concrete `GainItem` examples that are non-stackable

**Purpose:** determine whether the unhooked ScriptedAction branches are merely theoretical or whether the reference game data uses them for items that require individual identity.

The current Smali ZIP contains code only and does not contain `assets/data/rules/items.txt` or the conversation database. The following data is therefore treated strictly as a **GitHub reference**, not proof that these exact rows are present in the APK corresponding to the current Smali archive.

Reference sources:
- `recovered_mods/base/assets/assets/data/conversations/C10_centurion.txt`
- `recovered_mods/base/assets/assets/data/rules/items.txt`
- `deobf/INVENTORY_SPEC.md`

The reference conversation `C10_centurion.txt` contains a reward action with:

`GainItem#151;GainItem#156`

The corresponding reference `items.txt` rows identify:
- ID 151 — Legion Breastplate, type `armor_chest`, `stack` column blank.
- ID 156 — Velites Chain Shirt, type `armor_chest`, `stack` column blank.

The same reference item table shows other `GainItem` examples as non-stackable:
- ID 209 — Breastplate of the Forge, `armor_chest`, blank `stack`.
- ID 3012 — Ring of Health, `ring`, blank `stack`.
- ID 4002 — Arcane Pendant, `necklace`, blank `stack`.
- ID 587 — Magma Shortsword, `WEAPON`, blank `stack`.

The reference also shows `GainItem` being used for stackable consumables (for example ID 5023, Potion of Lesser Restoration, `stack=1`) and `GainItems` being used for stackable resources (for example ID 1002, Damaged Wolf Pelt, `stack=1`). Thus the command name alone does not imply whether the granted item requires an InstanceId; the item definition decides.

The reference `INVENTORY_SPEC.md` documents column 24 (`stack`) as the stackability field. This is consistent with the current Smali `ItemStatusManager.shouldSkipInstanceId()` logic:
- unknown item IDs are skipped;
- stackable items are skipped;
- the three explicit identity exclusions are skipped;
- other known non-stackable items are eligible for identity tracking.

**Assessment:** the unhooked ScriptedAction route is materially relevant. The reference data includes actual `GainItem` grants for non-stackable armor, weapons and jewelry. Because the current Smali archive lacks the corresponding runtime data files, exact compatibility of these specific IDs with the APK build remains **UNVERIFIED**.

GitHub references (reference only):
- https://github.com/knightdx91-alt/Exiled-kingdoms/blob/main/recovered_mods/base/assets/assets/data/conversations/C10_centurion.txt
- https://github.com/knightdx91-alt/Exiled-kingdoms/blob/main/recovered_mods/base/assets/assets/data/rules/items.txt
- https://github.com/knightdx91-alt/Exiled-kingdoms/blob/main/deobf/INVENTORY_SPEC.md

---

## 119. `Helpers/Patching.a(I)V`: version-migration grant of item 2621

**Purpose:** resolve the remaining `Helpers/Patching` direct caller of `CharacterSheet.a(I)Z` from §75.

### 119.1. Exact condition and item ID

`Helpers/Patching.a(I)V` has a direct call at `Patching.smali:867`:

- Save version argument `p0` must be less than `0x3f9` (decimal 1017) (`:829–831`).
- Game variable `know_lifeextension` must equal 1 (`:833–845`).
- The method sets `know_lifeextension` to 0 (`:847–855`).
- It then calls `CharacterSheet.a(0xa3d)` (`:857–867`).

`0xa3d` is decimal **2621**.

### 119.2. Call order during save loading

`Serializer.LoadGame(II)V` calls `Helpers/Patching.a(saveVersion)` at `Serializer.smali:507–513`.

The ItemManager persistence restore happens later in the same load method:
- `Serializer.smali:662–664` reads `SaveGameData.itemManagerData` and calls `ItemManagerPersistence.restore()`.

Therefore the migration grant is executed **before** the saved ItemManager records are restored.

`CharacterSheet.a(I)Z` does not register the newly granted item. Even if a future patch added a pre-restore sync inside this call, the later `ItemManagerPersistence.restore()` clears and reconstructs the owner record map, so that pre-restore record would not survive the restore operation.

### 119.3. Reference item definition and compatibility boundary

The GitHub `recovered_mods/base/.../items.txt` reference identifies item 2621 as `Green Card`, type `general`, with a blank `stack` column. Under the current `ItemStatusManager.shouldSkipInstanceId()` logic, a known non-stackable item that is not in the explicit exclusion list is eligible for identity tracking.

However, the current Smali ZIP does not contain `items.txt`. The exact item name and stack flag are therefore a reference-data observation; whether item 2621 has the same definition in the APK matching this Smali archive is **UNVERIFIED**.

### 119.4. Assessment

**STATIC-CONFIRMED:** the version migration has a direct, unbridged call to `CharacterSheet.a(I)Z`, and it runs before ItemManager persistence restore.

**CONDITIONAL ON MATCHING ASSET DATA:** if runtime item 2621 is still a known non-stackable, non-excluded item, this migration creates an untracked Hero backpack item on the load path. The later persistence restore does not automatically bind the live Hero backpack or register this new item; the already documented Hero GEAR sync may repair it later, but there is a window before that sync.

This is a distinct grant site within the existing F-019 scope and also intersects the post-load binding issue F-012. No separate finding is opened yet.

---

## 120. Revised direct-call coverage for `CharacterSheet.a(I)Z`

The exact current archive census contains 19 executable direct invokes plus one annotation reference. Grouped by path:

| Caller | Count / role | ItemManager status |
|---|---|---|
| `Player` creation method | 13 startup/default grants | covered by later player creation Hero sync |
| `Player.q(I)Z` | 1 wrapper | caller-specific; CharacterWindow TAKE path is bridge-wrapped |
| `Player.y0()V` | 1 reset/default grant | owner clear + later Hero sync, see §111 |
| `Character.q(I)Z` | 1 wrapper | used by CharacterWindow transfer flow, bridge-wrapped |
| `ScriptedAction.a()V` | 2 (`GainItem`, `GainItems`) | **unbridged** |
| `Helpers/Patching.a(I)V` | 1 migration grant | **unbridged; before persistence restore** |
| `CharacterSheet$a` annotation | 1 non-executable reference | not a callsite |

This updates §76: ScriptedAction's two calls are no longer merely unclassified candidates; their exact action branches and missing identity hooks are confirmed. The Patching candidate is also resolved to a concrete version-migration grant.

---

## 121. Finding updates and runtime verification requirements

| Finding | Updated assessment |
|---|---|
| F-012 | `OPEN`. Successful load still does not bind the live Hero backpack. The Patching migration path runs before ItemManager restore and does not create an identity record. |
| F-019 | `OPEN`, now **STATIC-CONFIRMED for the grant mechanism**. Both ScriptedAction actions and the Patching migration call the generic Hero grant method without local identity registration. Actual item eligibility for the sample IDs depends on matching runtime asset rows. |
| F-016 | `OPEN`. A successful untracked grant can leave an eligible physical item without a corresponding ItemRecord until a later Hero sync. The reverse physical audit remains incomplete for empty/orphan record cleanup. |
| F-015 | No change. Companion STORE transfer failure remains a separate path requiring runtime reproduction. |
| F-020 | No change. The legacy GrimoireExchange implementation remains dormant for normal UI reachability. |

### Runtime test matrix

1. **ScriptedAction `GainItem` test:** use a test dialogue/script action to grant a known eligible non-stackable item into an empty Hero backpack slot. Inspect owner binding and InstanceId immediately after the action, before opening Hero GEAR.
2. **ScriptedAction `GainItems` test:** grant quantity 2 of a non-stackable item (if the game data permits such a command) and confirm two distinct physical instances receive separate InstanceIds. The Smali loop attempts exactly the supplied positive quantity.
3. **Stackable control:** grant a stackable potion/resource and confirm no per-item InstanceId is created.
4. **Patching migration test:** use a disposable copy of a save satisfying the version/variable conditions (`saveVersion < 1017`, `know_lifeextension == 1`). Confirm item 2621's runtime stackability from the installed data, then inspect the item after load and before Hero GEAR refresh.
5. **Post-sync control:** open Hero GEAR after each test and verify that the later `HeroItemManagerBridge.sync()` creates the expected records without duplicating or changing existing valid InstanceIds.

No code changes are recommended before the tests and runtime asset compatibility check. A broad hook in `CharacterSheet.a(I)Z` would need careful ordering relative to `ItemManagerPersistence.restore()`; it cannot by itself solve the pre-restore Patching migration case.

**Current Smali control archive:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Archive integrity:** ZIP test passed; 4,934 entries.  
**Reference-data boundary:** GitHub `recovered_mods/base` assets were used only to establish representative script/item examples. Their exact compatibility with the Smali control archive has not been proven.  
**Code changes:** none. **APK build/test:** none.

---

## 122. Полный census `ItemStatusManager.clearSlot(Object,int)` — 15 ноября

**Контроль:** `smali(20261115-004450).zip`, SHA-256 `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

Python-скан всех 4 717 Smali-файлов нашёл **70 точных текстовых invoke-ссылок** на:

`ItemStatusManager.clearSlot(Ljava/lang/Object;I)V`

Это число включает повторные вызовы в разных ветках одного метода, внутренний вызов самого `ItemStatusManager` и вызов через вспомогательный фасад. Поэтому 70 не означает 70 независимых игровых операций.

### 122.1. Распределение по файлам

| Файл / группа | Invoke count | Семантическая роль |
|---|---:|---|
| `LostInventoryIdentityBridge` | 42 | Копирование, перенос, rollback, очистка старых Hero/Lost owner maps и reconciliation |
| `GrimoireCompanionGearV5` | 3 | Очистка статуса после использования/выброса предмета спутника |
| `GroundLootBridge` | 3 | Очистка назначения перед merge, источника после переноса и rollback назначения |
| `GrimoireExchangeV5` | 2 | Перенос/использование в старой Exchange-реализации |
| `GrimoireGearV5` | 2 | Выброс из Hero backpack |
| `CompanionBagTransferBridge` | 2 | Очистка destination slot и source record при завершении переноса |
| `ShopSaleItemRecordBridge` | 2 | Очистка Hero source record перед продажей |
| `ContainerToHeroTransferBridge` | 2 | Очистка destination slot перед переносом и в rollback-ветке |
| `TakeAllIdentityTransfer` | 2 | Очистка destination slot и rollback |
| Остальные десять точек | 10 | `CharacterWindow`, `Items.ekPurge`, `CompanionConsumableBridge`, внутренний `ItemStatusManager.getRecord`, `ItemTransferEngine`, `HeroEquipmentItemBridge`, `GroundLootPickupBridge`, `HeroBackpackRemovalBridge`, `HeroToCompanionTransferBridge`, `ContainerItemIdentityTransfer` |

### 122.2. Семантические классы вызовов

1. **Удаление source record после физического удаления.** Пример: Hero/Companion drop и Ground Loot pickup. Запись удаляется только после подтверждения соответствующего пути либо в ветке, где источник уже физически исчез.
2. **Очистка пустого destination slot перед переносом.** Это защита от старой записи в физически пустом слоте, которая иначе помешала бы `transferSlotIfMatches`.
3. **Rollback destination.** При неудачном переносе сначала удаляется запись назначения, затем откатывается только зарезервированный физический слот.
4. **Миграция/пересборка владельца.** `LostInventoryIdentityBridge` очищает старые записи старого backpack/inventory после переноса или при отказе от переноса.
5. **Очистка несовпадающей/исключённой записи.** Внутренний `ItemStatusManager.getRecord()` вызывает `clearSlot()` для предметов, которым InstanceId не положен.
6. **Фасадный вызов.** `ItemTransferEngine.clearSlot()` только делегирует в `ItemStatusManager`; сам `ItemTransferEngine` в текущем архиве не имеет прямых вызывающих методов и не участвует в активном игровом потоке.

### 122.3. Что делает сам `clearSlot`

`ItemStatusManager.clearSlot(Object,int)`:
- сначала разрешает переданный объект через `ItemOwnerRegistry.resolveOwner()`;
- получает map записей соответствующего owner;
- удаляет запись по точному slot key;
- не проверяет физическое содержимое слота;
- не меняет `Items.itemList` или `Items.stackUnits`.

Следствие: это операция только над метаданными. Вызывающая сторона обязана корректно определить момент и owner/slot. Сам `clearSlot` не может доказать, что физический предмет уже удалён или что слот действительно пуст.

---

## 123. Физические удаления `Items.i(itemId)` и `Items.j(slot)`: сверка с очисткой записей

Выполнен отдельный поиск по точным дескрипторам класса `Items`, чтобы не смешивать их с одноимёнными методами `Character` и других классов.

### 123.1. `Items.i(I)V` — удаление по itemId

Найдено **12 точных callsites**.

| Caller | Роль | Identity handling |
|---|---|---|
| `CharacterWindow.private a(I)V` | Удаление Hero source после успешного депозита в Map/World container | Перед этим завершается `ContainerItemIdentityTransfer`; затем физически удаляется тот же первый matching slot |
| `CharacterInventory.e(I)V` | Удаление предмета из Hero backpack по itemId | Перед вызовом `Items.i` вызывается `HeroBackpackRemovalBridge.beforeRemove` |
| `Loot.removeItem(I)V` | Удаление из Ground Loot | Сам wrapper не чистит запись; очистка/перенос выполняется внешним TAKE/transfer flow |
| `MapContainer.removeItem(I)V` | Удаление из MapContainer | Сам wrapper не чистит запись; внешний CharacterWindow flow завершает transfer |
| `NPCBagLootable.removeItem(I)V` | Удаление из companion bag | Сам wrapper не чистит запись; внешний CharacterWindow flow завершает CompanionBagTransfer |
| `WorldContainer.removeItem(I)V` | Удаление из WorldContainer | Сам wrapper не чистит запись; внешний CharacterWindow flow завершает transfer |
| `Character` damage/action path | Удаление item ID `0xa35` (2613) из Hero backpack | ID 2613 находится в явном identity-exclusion list; InstanceId не ожидается |
| `GameData.E()` — четыре вызова | Удаление ID `0xa28` (2600) и `0xa29` (2601) из WorldContainer, Hero backpack и Lost backpack | Оба ID явно исключены из InstanceId tracking |
| `ShopSaleItemRecordBridge.removeSoldItem` | Продажа предмета из Hero backpack | Находит первый slot по itemId, очищает запись через canonical owner и затем вызывает `Items.i(itemId)` |

`Items.i(I)V` сам по себе не вызывает `ItemStatusManager.clearSlot()`. Это ожидаемо для общего низкоуровневого метода: он удаляет первую физическую запись с совпадающим itemId и не знает owner policy. Корректность обеспечивается внешними bridge/wrapper-путями или явным исключением ID.

**Важное различие:** `Items.i(itemId)` удаляет первый слот с этим ID, а не слот, переданный вызывающей стороной. Поэтому `ContainerItemIdentityTransfer.begin()` заранее выбирает тот же первый matching slot через `Items.f(itemId)`. Это необходимое условие сохранения идентичности именно того экземпляра, который затем удалит исходная реализация.

### 123.2. `Items.j(I)V` — удаление/уменьшение конкретного слота

Найдено **23 точных callsites**.

- Четыре `Lootable.removeItem(slot)` реализации (`Loot`, `MapContainer`, `NPCBagLootable`, `WorldContainer`) делегируют в `Items.j(slot)` и не чистят ItemRecord внутри wrapper. В стандартном CharacterWindow TAKE flow identity bridges выполняются вокруг этого физического удаления; очистка source выполняется после него.
- Hero drop и Companion drop очищают запись, если физическое удаление опустошило слот. Если в слоте остаётся часть стека, запись не удаляется. Для текущей политики stackable items InstanceId не создаётся, поэтому это условие не создаёт индивидуальную identity для частичного стека.
- `CompanionConsumableBridge` и `GrimoireCompanionGearV5.useOnCompanion` очищают запись только если расходование опустошило слот. Текущая логика ограничена potion/consumable path; обычные зелья stackable.
- `GrimoireCompanionGearV5.equipItem` не вызывает `clearSlot` рядом с `Items.j`, потому что это не простое уничтожение предмета: код перемещает/меняет местами физические слоты и соответствующие записи через `ItemStatusManager.swapSlots`/`moveSlot`. Это отдельная корректная категория.
- `GroundLootBridge.mergeSlot` очищает source record при завершении переноса и очищает destination record перед rollback. Для нестакаемого предмета InstanceId переносится через `transferSlotIfMatches`; для stackable item индивидуальная запись не требуется.
- `ContainerToHeroTransferBridge` очищает destination до переноса; в ветке rollback destination очищается перед физическим удалением.
- `TakeAllIdentityTransfer` очищает destination до переноса и повторно очищает после физического rollback.
- `LostInventoryIdentityBridge.recoverAdd` и `reconcileLostItems` очищают destination/source записи в своих rollback/reconciliation ветках.
- `ContainerItemIdentityTransfer` имеет особенность, разобранную отдельно в §124.

### 123.3. Низкоуровневый контракт `Items.i/j`

В текущем `Items.smali`:
- `Items.i(itemId)` ищет первый совпадающий itemId; для stackable предмета при `stackUnits > 1` уменьшает количество на единицу, иначе обнуляет физический слот.
- `Items.j(slot)` работает по точному индексу; для stackable предмета при количестве больше единицы уменьшает стек, иначе обнуляет `itemList[slot]` и `stackUnits[slot]`.
- Ни один из этих методов не удаляет ItemRecord самостоятельно.

Поэтому нельзя добавлять общий `clearSlot` внутрь `Items.i/j` без изменения архитектуры: это сломало бы переносы, equip/unequip, merge и операции с частичными стеками, где запись должна быть перемещена или сохранена внешним bridge.

---

## 124. Новое условное Finding F-024: rollback `ContainerItemIdentityTransfer.finish_fail` не очищает destination ItemRecord

**Finding ID:** F-024  
**Severity:** Medium, conditional  
**Status:** Open / статически подтверждённая неполнота rollback; runtime impact не проверен  
**Area:** `ContainerItemIdentityTransfer.finish(Items,int)`  
**Файл:** `smali/net/fdgames/mod/ContainerItemIdentityTransfer.smali`

### 124.1. Подготовка операции

`begin(source,destination,itemId,lootable)`:
1. ограничивает работу `MapContainer` и `WorldContainer`;
2. проверяет, что itemId не stackable;
3. выбирает первый source slot через `Items.f(itemId)`;
4. требует существующую source ItemRecord через `getRecordIfExists`;
5. резервирует первый физически пустой destination slot через `Items.b()`;
6. сохраняет source/destination object, slot и itemId;
7. отдельно проверяет, что destination resolve-ится в OwnerToken нужного типа.

Если owner binding destination не подтверждён, метод оставляет transfer context активным, но `ownerValid=false`. Комментарий к коду прямо говорит, что `finish()` должен откатить физическое добавление и сохранить source.

### 124.2. Нормальная ветка

В `finish()` после проверки:
- source object/slot/itemId;
- destination object/slot/itemId;
- `ownerValid=true`;

код сначала вызывает `clearSlot(destination, destinationSlot)`, затем `transferSlotIfMatches(source,...,destination,...)`.

Если перенос не проходит после этой очистки, ветка `finish_transfer_failed` вызывает `destination.j(destinationSlot)` и сбрасывает контекст. Предварительная очистка уже выполнена, поэтому stale destination record не остаётся.

### 124.3. Ветка `finish_fail`

Если любая проверка валидации не проходит, управление переходит в `:finish_fail`.

В этой ветке код:
1. получает сохранённый `destinationItems`;
2. проверяет валидность `destinationSlot`;
3. проверяет, что физический destination slot всё ещё содержит `expectedItemId`;
4. вызывает `destinationItems.j(destinationSlot)`;
5. логирует rollback;
6. сбрасывает transfer context.

**В отличие от соседней нормальной ветки, `clearSlot(destinationItems,destinationSlot)` перед `Items.j()` здесь отсутствует.**

Таким образом, если зарезервированный физически пустой слот до добавления имел старую ItemRecord, а затем validation failure привёл к удалению только что добавленного физического предмета, эта запись останется прикреплена к уже пустому destination slot. Запись может сохраниться и попасть в persistence capture, поскольку capture сериализует owner records, а не сверяет каждый слот с физическим контейнером.

Это та же общая категория orphaned ItemRecord, что и F-016, но здесь установлен конкретный локальный rollback branch. F-024 выделен отдельно, чтобы не терять конкретный путь в общем описании F-016.

### 124.4. Условия срабатывания и границы вывода

Статически подтверждено:
- destination slot выбирается как физически пустой;
- существующая ItemRecord в нём не проверяется и не очищается в `begin()`;
- в `finish_fail` физический item удаляется;
- в этой ветке нет вызова `clearSlot`;
- в `finish_transfer_failed` очистка выполняется раньше, поэтому это не та же проблема.

Не доказано:
- что такой stale record реально присутствует в зарезервированном слоте в обычном игровом состоянии;
- что конкретный `finish_fail` достигается на штатном пользовательском пути;
- что после этого слот повторно используется с тем же itemId до физической сверки;
- что F-024 уже приводил к видимому повреждению предмета или статуса.

### 124.5. Предлагаемая проверка, без изменения кода

1. Подготовить MapContainer/WorldContainer с известной записью ItemRecord в слоте, который физически пуст.
2. Вызвать депозит нестакаемого предмета с активным `ContainerItemIdentityTransfer`.
3. Спровоцировать validation failure после физического добавления, но до успешного transfer, например тестовым нарушением ownerValid/source validation в debug-сборке.
4. Проверить, что физический destination slot откатился в 0.
5. Проверить `getRecordAtSlot(destination,destinationSlot)` до и после сохранения/загрузки.
6. Отдельно проверить, что source физический предмет и его InstanceId остались нетронутыми.

**Не создавать патч до воспроизведения или отдельного принятого решения по защитной очистке.** Если будет принято решение о правке, минимальная точка находится в `:finish_fail`: очищать запись точного зарезервированного destination slot только после проверки, что этот слот всё ещё содержит ожидаемый itemId и непосредственно перед физическим rollback. Не переносить такую очистку в общий `Items.j()`.

---

## 125. Обновление статусов и следующий этап

| Finding | Состояние после §§122–124 |
|---|---|
| F-012 | Без изменения; требуется runtime-проверка загрузки и Hero binding |
| F-014 | Без изменения; Companion TAKE failure path остаётся условным |
| F-015 | Без изменения; Hero→Companion STORE после unbound load требует runtime-теста |
| F-016 | Подтверждён конкретный дополнительный источник orphan record: F-024; обратная физическая сверка всё ещё неполная |
| F-019 | Без изменения; ScriptedAction/Patching grant gap статически подтверждён |
| F-020 | Без изменения; старая GrimoireExchange реализация остаётся dormant |
| F-024 | Новый conditional finding; rollback branch не очищает destination ItemRecord |

### Что закрыто этим проходом

- Все 70 точных `clearSlot(Object,int)` invoke-ссылок найдены.
- Разделены очистка source, очистка destination, rollback, migration/reconciliation и внутренние вызовы.
- Все 12 точных `Items.i(itemId)` callsites перечислены.
- Все 23 точных `Items.j(slot)` callsites перечислены.
- Подтверждено, что низкоуровневые `Items.i/j` сами не управляют ItemRecord; это задача вызывающих bridge.
- `GrimoireCompanionGearV5.equipItem` не классифицирован как пропуск очистки: там выполняется перенос/обмен identity-записей.
- Исключённые quest ID 2600, 2601 и 2613 не требуют InstanceId cleanup как обычные tracked items.

### Следующий проход

1. Проверить точные ветки `GroundLootPickupBridge.finish()` и `CompanionBagTransferBridge.finish()` при неуспешном `transferSlotIfMatches`, включая destination record и физический слот.
2. Сопоставить все прямые `ItemStatusManager.transferSlot()` и `transferSlotIfMatches()` callsites с физической проверкой source/destination.
3. Завершить reverse-audit: для каждого owner проверить записи на пустых физических слотах и записи с несовпадающим itemId.
4. После статического закрытия этих веток сформировать минимальный список runtime-тестов и только затем обсуждать исправления.

**Изменения кода:** нет.  
**APK build/runtime test:** не выполнялись.  
**Контрольный Smali:** `smali(20261115-004450).zip`, SHA-256 `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.  
**ZIP integrity:** `testzip() == None`, 4 934 entries, 4 717 Smali files.

---

## 126. Полный census transfer API ItemStatusManager

В текущем архиве найдены два прямых вызова permissive API:

`ItemStatusManager.transferSlot(Object,int,Object,int)`

1. `GrimoireExchangeV5.transferSlot(IZ)V` — старая реализация Exchange, ранее установлено, что обычный UI Exchange её не вызывает.
2. `ItemTransferEngine.transferToEmptySlot(...)` — фасадный helper; прямых вызывающих методов у `ItemTransferEngine` в текущем архиве нет.

Оба callsite не относятся к активному подтверждённому transfer flow.

Найдено **12 прямых вызовов**:

`ItemStatusManager.transferSlotIfMatches(Object,int,int,Object,int)`

| Caller | Physical validation / порядок | Оценка |
|---|---|---|
| `GroundLootBridge.mergeSlot` | Проверяет source и destination slot, вставляет предмет, затем переносит запись; при неуспехе rollback destination | Активный специализированный путь |
| `GroundLootPickupBridge.finish` | Проверяет, что source slot уже пуст, destination Hero slot содержит ожидаемый itemId, затем переносит запись | Активный; при неуспехе сохраняет source record, см. §127 |
| `DropIdentityDiagnostic.onGroundLootCreated` | Находит ожидаемый itemId в новом Loot, затем переносит захваченную запись source → Ground Loot | Активный diagnostic hook; при неуспехе source record может остаться после физического drop |
| `CompanionBagTransferBridge.finish` | Проверяет, что Companion source уже пуст, destination Hero slot содержит ожидаемый itemId | Активный; при неуспехе очищает source record, но физический destination остаётся |
| `HeroToCompanionTransferBridge.finish` | Проверяет, что Hero source уже пуст и captured Companion destination содержит itemId | Активный; при неуспехе сохраняет source record, см. §127 |
| `ContainerItemIdentityTransfer.finish` | Проверяет source slot/itemId, destination slot/itemId и ownerValid | Активный для Map/World container; отдельный rollback gap F-024 |
| `ContainerToHeroTransferBridge.finish` | Проверяет точный source slot/itemId и destination Hero slot/itemId | Активный; destination предварительно очищается, failure rollback удаляет destination |
| `TakeAllIdentityTransfer.finishItem` | Проверяет captured source/destination context и destination itemId | Активный для TAKE ALL; rollback очищает destination |
| `LostInventoryIdentityBridge.copyBackpackSlot` | Проверяет исходную запись/InstanceId и физический destination; переносит только совпавшую запись | Активный для LoseInventory copy |
| `LostInventoryIdentityBridge.copyEquipmentSlot` | Сверяет записи backpack/equipment, destination slot и ожидаемый itemId | Активный для equipment migration |
| `LostInventoryIdentityBridge.recoverAdd` | Проверяет пустой destination slot и переносит source record после успешной физической вставки | Активный для RecoverInventory |
| `LostInventoryIdentityBridge.recoverOverflow` | Проверяет созданный Loot slot, очищает destination stale record и переносит совпавшую source запись | Активный для overflow recovery |

**STATIC-CONFIRMED:** текущие активные специализированные transfer paths используют `transferSlotIfMatches`, а не permissive `transferSlot`. Последний остаётся в dormant Exchange-коде и неиспользуемом фасаде.

### 126.1. Ограничение `transferSlotIfMatches`

Сам `transferSlotIfMatches()` проверяет только ItemManager map:
- source owner/map/record существуют;
- source record.itemId совпадает с ожидаемым itemId;
- destination record отсутствует.

Метод не читает физические `Items` слоты. Физические проверки и резервирование слотов выполняют вызывающие bridge. Поэтому безопасность операции определяется не только этим методом, но и конкретным caller sequence.

---

## 127. Ошибочные transfer-ветки: физический предмет уже перемещён, а InstanceId не перенесён

Проверены три активных пути, где физическая операция уже произошла до вызова `transferSlotIfMatches`.

### 127.1. Ground Loot pickup

Порядок в `CharacterWindow.a()V`:
1. `GroundLootPickupBridge.begin(source,slot,itemId)`;
2. Hero backpack получает физический предмет;
3. `ContainerToHeroTransferBridge.finish()` выполняется до удаления source;
4. `Lootable.removeItem(sourceSlot)` физически удаляет предмет из Ground Loot;
5. `GroundLootPickupBridge.finish()` проверяет, что source теперь пуст, и пытается перенести InstanceId в Hero backpack.

Если `transferSlotIfMatches()` возвращает false, `GroundLootPickupBridge.finish()`:
- пишет `GLP_TRANSFER_FAILED`;
- пишет `GLP_SOURCE_RECORD_PRESERVED_FOR_DIAGNOSTICS`;
- переходит к reset;
- **не вызывает `clearSlot(source,sourceSlot)`**.

Физический source уже пуст. Следовательно, source ItemRecord остаётся в owner map, хотя больше не соответствует физическому предмету. Это конкретный путь создания orphan record. Ветка `finish_clear_source` очищает запись только тогда, когда destination slot не был захвачен, Hero backpack недоступен или destination itemId не совпал.

**Связь:** усиливает F-016. Это не новая независимая причина, а точный transfer-failure branch.

### 127.2. Hero → Companion deposit

`HeroToCompanionTransferBridge.finish()` вызывается после физического удаления Hero source item.

Если source slot пуст и captured Companion destination slot содержит ожидаемый itemId, bridge вызывает `transferSlotIfMatches()`.

При неуспехе управление попадает в `:finish_preserve`:
- логируется `HTC_TRANSFER_FAILED_RECORD_PRESERVED`;
- source ItemRecord намеренно не очищается;
- context сбрасывается.

В этот момент:
- Hero source физически пуст;
- Companion destination физически содержит предмет;
- transfer ItemRecord не завершён;
- исходная запись остаётся на пустом Hero source slot;
- destination record отсутствует, поскольку `onCompanionNewSlot()` предварительно очищает stale destination record.

Это статически подтверждает две стороны уже известного риска F-015: физический предмет может оказаться в Companion без исходного InstanceId, а Hero owner map может сохранить запись в пустом source slot. F-016 также затрагивается orphan source record.

### 127.3. Companion → Hero TAKE

`CompanionBagTransferBridge.finish()` также выполняется после физического удаления предмета из Companion source.

При transfer failure:
- управление переходит в `:finish_clear_source`;
- source record очищается, поскольку source физически пуст;
- destination Hero item остаётся физически в backpack;
- destination record был предварительно очищен в `onBackpackNewSlot()`;
- bridge не удаляет destination physical item и не восстанавливает source.

Таким образом, на этом пути нет orphan source record, но InstanceId может быть потерян: физический предмет находится у Hero без ItemRecord. Это уточняет F-014. Причина не в отсутствии source cleanup, а в том, что failure path очищает source record, не выполняя rollback destination и не создавая destination record.

### 127.4. Hero/Companion drop → Ground Loot

`DropIdentityDiagnostic.beginDrop()` сохраняет source object, slot, itemId и текущий InstanceId перед созданием Ground Loot.

`GameLevel.a(x,y,itemId)` создаёт Loot; при регистрации нового Loot вызывается `DropIdentityDiagnostic.onGroundLootCreated()`, который пытается перенести запись в Ground Loot.

После возврата из `GameLevel.a()` Grimoire drop method физически удаляет source slot через `Items.j(slot)`. Для tracked non-stackable предмета `clearSlot` не вызывается, если `DropIdentityDiagnostic` активен: код ожидает, что record уже перенесён в Loot.

Если transfer в `onGroundLootCreated()` не удался:
- логируется `DROP_TRANSFER_FAILED`;
- source record не очищается;
- затем исходный drop method физически опустошает source slot;
- `finishDrop()` только записывает итоговые значения и сбрасывает diagnostic context.

Это ещё один точный источник orphan record при неудачном переносе. Он относится к F-016. Для excluded/stackable предметов диагностический begin не запускается, и обычная ветка drop очищает запись, если слот стал пустым.

### 127.5. Сводная таблица

| Transfer path | Source физически пуст после операции | Transfer failure behavior | Результат для записи |
|---|---|---|---|
| Ground Loot → Hero | Да | source record сохраняется для диагностики | Orphan source record; F-016 |
| Hero → Companion | Да | source record сохраняется | Orphan source record + destination без InstanceId; F-015/F-016 |
| Companion → Hero | Да | source record очищается | Destination физически есть, InstanceId потерян; F-014 |
| Hero/Companion → Ground Loot | Да | source record остаётся после failed diagnostic transfer | Orphan source record; F-016 |

**Важно:** эти ветки не доказывают, что `transferSlotIfMatches()` сам по себе повреждает данные. Он возвращает false, не меняя source/destination maps. Последствия определяет caller: сохранить source, очистить source или откатить destination. В перечисленных путях физическая операция уже выполнена до transfer attempt.

---

## 128. Обновление finding register и приоритетов

### 128.1. Уточнение существующих findings

- **F-014:** Companion → Hero failure path теперь описан точно: source record очищается, destination physical item остаётся, destination record отсутствует. Это потеря identity при неуспешном transfer, а не orphan source record.
- **F-015:** Hero → Companion failure path сохраняет source record после физического удаления. Destination physical item остаётся без ItemRecord. Подтверждён конкретный механизм обеих сторон риска.
- **F-016:** теперь имеет три точных active call paths для orphan source records: Ground Loot pickup transfer failure, Hero → Companion transfer failure, Hero/Companion drop transfer failure. Дополнительно F-024 показывает destination rollback branch без cleanup.
- **F-024:** без изменения; `ContainerItemIdentityTransfer.finish_fail` остаётся отдельным destination rollback gap.
- **F-020:** без изменения; permissive `transferSlot` callsite в GrimoireExchange остаётся вне обычного UI пути.

### 128.2. Следующая проверка

1. Проверить логи уже проведённых TAKE, Companion STORE и drop тестов на события `GLP_TRANSFER_FAILED`, `HTC_TRANSFER_FAILED_RECORD_PRESERVED`, `CBT_TRANSFER_FAILED`/отсутствие success marker и `DROP_TRANSFER_FAILED`.
2. Для каждого такого события сверить post-operation физические слоты с ItemRecord map, а не ограничиваться текстом diagnostic log.
3. Проверить, вызывается ли `ItemManagerPhysicalAudit` после этих failure paths и может ли он заметить пустой source slot. Сейчас его reverse-pass по orphan records отсутствует.
4. Только после проверки логов решить, какие ветки требуют rollback, какие должны очищать source, а какие обязаны сохранять InstanceId в destination.

**Код не менялся. APK не собирался и не запускался.** Все выводы этого раздела статические и основаны на точных ветках текущего Smali.

**Контрольный архив:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

---

## 129. Runtime-confirmed F-025: `ContainerWindowDebugLog` повторно создаёт source InstanceId после успешного TAKE

**Finding ID:** F-025  
**Severity:** Medium–High  
**Status:** Runtime-confirmed for the reviewed test session; current-source mechanism statically confirmed  
**Area:** `ContainerWindowDebugLog.log()` → `Lootable.h()` → `MapContainer.h()` / `WorldContainer.h()` → `ContainerOwnerBindingBridge` → `ContainerIdentitySeed`

### 129.1. Корневая причина в текущем Smali

`ContainerWindowDebugLog.log()` (`ContainerWindowDebugLog.smali:157`) получает source Items через интерфейсный вызов `Lootable.h() -> Items`.

Для `MapContainer` метод `h()` (`MapContainer.smali:263–270`) вызывает `ContainerOwnerBindingBridge.bindMapContainer(this)`, затем возвращает `items`.

Для `WorldContainer` метод `h()` (`WorldContainer.smali:213–221`) вызывает `ContainerOwnerBindingBridge.bindWorldContainer(this)`, затем возвращает `items`.

Оба bind-метода вызывают `ContainerIdentitySeed.seed(...)` после `bindIfNeeded(...)` без проверки, был ли контейнер только что привязан или уже был привязан раньше.

`ContainerIdentitySeed.seed(...)` обходит физические слоты 0–19. Для каждого занятого нестакаемого предмета он вызывает `ItemStatusManager.getInstanceId(items, slot, itemId)`. Если запись отсутствует, `getInstanceId()` создаёт новый ItemRecord/InstanceId.

### 129.2. Конфликт с порядком TAKE

В `CharacterWindow.a()V` стандартный TAKE для Map/World container выполняется в следующем порядке:

1. `ContainerToHeroTransferBridge.begin(...)`.
2. Физическая вставка предмета в Hero backpack.
3. `ContainerToHeroTransferBridge.finish(...)` переносит исходный ItemRecord в Hero owner.
4. `ContainerWindowDebugLog.log("TAKE_SOURCE_REMOVE_BEGIN", lootable, ...)`.
5. `Lootable.removeItem(sourceSlot)` физически удаляет предмет из Map/World container.
6. Остальные transfer bridges завершают/сбрасывают свои контексты.

Критическая точка — шаг 4. `ContainerWindowDebugLog.log()` вызывает `Lootable.h()`, который повторно запускает seed для Map/World container. Между шагами 3 и 5 исходный физический предмет ещё находится в source slot, но его исходная ItemRecord уже перенесена в Hero owner.

Повторный `ContainerIdentitySeed.seed()` видит физический предмет без записи и создаёт новую ItemRecord с новым InstanceId в исходном контейнере. Затем шаг 5 удаляет физический предмет, но `Lootable.removeItem`-wrapper для Map/World container сам не очищает эту новую запись.

### 129.3. Runtime evidence из `item_manager_debug_3(2).txt`

В логе от 14 ноября, для MapContainer `H10_mine:1784:296`, itemId 104:

- До TAKE: source slot 1 имеет `instanceId=16`; Hero destination slot 1 физически содержит itemId 104, но ещё без записи.
- После `CONTAINER_TO_HERO_TRANSFER_SUCCEEDED`: исходная запись с `instanceId=16` переносится из MapContainer в Hero.
- Сразу после этого появляется `ITEM_RECORD action=CREATE ownerType=MAP_CONTAINER ownerId=H10_mine:1784:296 slot=1 itemId=104 instanceId=17`.
- В `TAKE_SOURCE_REMOVE_BEGIN` source snapshot уже показывает для того же физического source item новый `instanceId=17`, а Hero backpack показывает исходный `instanceId=16`.
- Затем `Items.j(slot)` удаляет source item.
- `TAKE_SOURCE_REMOVE_DONE` показывает source container уже пустым, а Hero backpack сохраняет itemId 104 с `instanceId=16`.

Это последовательность двух разных InstanceId для одного физического предмета в промежутке между успешным identity transfer и физическим удалением source. После удаления предмета запись `instanceId=17` остаётся в owner map пустого source slot, поскольку в этом MapContainer path после `Items.j()` нет `clearSlot(source,slot)`.

Тот же сценарий повторяется в логе второй раз.

**Evidence boundary:** лог подтверждает фактическое поведение конкретной тестовой сессии. Точный бинарный APK hash этой сессии не указан, поэтому не утверждается, что лог получен именно из бинарника, собранного из текущего архива 15 ноября. Текущий Smali содержит тот же статический вызовной механизм.

### 129.4. Охват

- **MapContainer:** подтверждён точный вызовной путь и runtime log.
- **WorldContainer:** тот же `ContainerWindowDebugLog.log()` и аналогичный `WorldContainer.h()` → `bindWorldContainer()` → `ContainerIdentitySeed.seed()` механизм статически подтверждены. Отдельный runtime log для WorldContainer TAKE в этом проходе не найден.
- **Ground Loot:** не включать в F-025 без дополнительного подтверждения. `Loot.h()` в текущем Smali не вызывает `GroundLootIdentitySeed`; Ground Loot seed выполняется через отдельный lifecycle hook.
- **NPCBagLootable:** не включать в F-025 без отдельной проверки; его `h()` не равен Map/World binding path.

### 129.5. Почему это не просто диагностический шум

`ContainerWindowDebugLog.appendItems()` использует `getRecordIfExists()` и сам по себе не создаёт InstanceId. Побочный эффект возникает раньше — при вызове `Lootable.h()` внутри `ContainerWindowDebugLog.log()`, поскольку getter Map/World container содержит binding + seeding hooks.

Следовательно, отключение записи текста в файл само по себе не гарантирует устранение проблемы: `ContainerWindowDebugLog.log()` выполняет `Lootable.h()` и seed до финального вызова `ItemStatusDebugLog.logText()`. В текущем методе нет раннего выхода по флагу логирования перед этим вызовом.

### 129.6. Рекомендуемая проверка/исправление после завершения аудита

Не вносить изменение до согласования общего решения по seed lifecycle. Возможные безопасные направления для будущего патча:

1. Не вызывать side-effecting `Lootable.h()` из диагностического логгера; передавать уже полученный `Items` object или использовать отдельный read-only accessor.
2. Либо сделать `ContainerIdentitySeed` одноразовым для конкретного физического Items object/owner binding, не пересоздавая запись после того, как bridge намеренно перенёс её из source slot.
3. В любом варианте сохранить возможность первичного seed при загрузке/создании контейнера, но запретить повторное создание identity для предмета, который уже находится в процессе transfer и ожидает физического удаления из source.

Не добавлять безусловный `clearSlot()` в `Items.j()`: это затронет transfer/equip/merge и нарушит другие сценарии.

---

## 130. Обновление finding register после F-025

| Finding | Итоговое уточнение |
|---|---|
| F-014 | Companion → Hero transfer failure может оставить destination item без InstanceId после очистки source record. Без нового runtime proof; статический механизм подтверждён |
| F-015 | Hero → Companion transfer failure сохраняет запись на уже пустом Hero source slot; статический механизм подтверждён |
| F-016 | Orphan records имеют конкретные источники: failed post-removal transfers, drop diagnostic failure, `ContainerItemIdentityTransfer.finish_fail`, а также повторный seed в MapContainer TAKE |
| F-024 | Не меняется: destination rollback в `ContainerItemIdentityTransfer.finish_fail` не очищает ItemRecord |
| F-025 | Новый runtime-confirmed для reviewed test session: диагностический `ContainerWindowDebugLog` вызывает side-effecting Map/World getter и повторный seed между успешным transfer и физическим удалением source |

### Следующие обязательные проверки

1. Повторить один MapContainer TAKE нестакаемого предмета с текущей установленной сборкой и снять лог от `CONTAINER_TO_HERO_TRANSFER_SUCCEEDED` до `TAKE_SOURCE_REMOVE_DONE`.
2. Повторить тот же сценарий для WorldContainer.
3. После TAKE выполнить physical audit/owner-map snapshot пустого source slot и проверить, сохранилась ли новая запись с другим InstanceId.
4. Повторить с отключённым только выводом `ContainerWindowDebugLog`, но оставить сам вызов/код неизменным: это отделит побочный эффект getter от записи лога. Если побочный эффект останется, причина именно в вызове `Lootable.h()`, а не в файловом выводе.
5. После этого подготовить минимальный helper-level patch plan: разделить read-only logging и lifecycle binding/seed. Не переписывать оригинальные MapContainer/WorldContainer методы без необходимости.

**Изменения кода:** нет.  
**APK build/runtime test в этой сессии:** не выполнялись.  
**Историческое runtime evidence:** `item_manager_debug_3(2).txt`, 14 ноября 2026, строки 2186–2247; использовано как подтверждение конкретной тестовой сессии.  
**Текущий Smali control:** `smali(20261115-004450).zip`, SHA-256 `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.


---

## 131. Полный census вызовов `ContainerWindowDebugLog.log()` и связанных seed hooks

**Цель:** установить, какие из диагностических этапов способны повторно вызвать `ContainerIdentitySeed.seed()` в момент незавершённой физической операции, а какие являются безопасными контрольными точками.

### 131.1. Точки вызова в текущем Smali

В контрольном архиве `smali(20261115-004450).zip` найдено ровно **14** прямых вызовов `ContainerWindowDebugLog.log(...)`:

| Файл и строка | Stage | Контекст |
|---|---|---|
| `e/a/d/e/h.smali:1613` | `STORE_TO_CONTAINER_BEGIN` | Перед STORE предмета в обычный Map/World container |
| `e/a/d/e/h.smali:1696` | `STORE_TO_CONTAINER_ADD_RESULT` | После физического добавления предмета в container, до `ContainerItemIdentityTransfer.finish()` |
| `e/a/d/e/h.smali:1734` | `STORE_TO_CONTAINER_END` | После обработки STORE |
| `e/a/d/e/h.smali:4235` | `TAKE_BEGIN` | После `ContainerToHeroTransferBridge.begin()`, до физического добавления в Hero |
| `e/a/d/e/h.smali:4246` | `TAKE_DESTINATION_RESULT` | После результата `Character.q(I)Z`, до `ContainerToHeroTransferBridge.finish()` |
| `e/a/d/e/h.smali:4263` | `TAKE_SOURCE_REMOVE_BEGIN` | После успешного `ContainerToHeroTransferBridge.finish()`, до физического удаления source item |
| `e/a/d/e/h.smali:4273` | `TAKE_SOURCE_REMOVE_DONE` | После `Lootable.removeItem(sourceSlot)` |
| `e/a/d/e/h.smali:4282` | `TAKE_TRANSFER_FINISHED` | После source removal и завершения Companion/Ground Loot bridges |
| `e/a/d/e/h.smali:4388` | `WINDOW_OPEN` | В конструкторе/инициализации окна, перед последующим обычным вызовом `Lootable.h()` |
| `e/a/d/e/h.smali:7767` | `WINDOW_CLOSE` | При закрытии окна |
| `e/a/d/e/h.smali:8590` | `TAKE_ALL_BEGIN` | Перед `Lootable.b()V` |
| `e/a/d/e/h.smali:8607` | `TAKE_ALL_AFTER` | После `Lootable.b()V` |
| `e/a/d/e/h.smali:8915` | `WINDOW_REFRESH` | В начале `CharacterWindow.l()V` |
| `GameLevel/GameLevelData.smali:495` | `GROUND_LOOT_CREATED` | После регистрации, identity hooks и seed для нового Ground Loot |

Результат census: в `CharacterWindow` — 13 вызовов; в `GameLevelData` — 1. Других прямых вызовов этого метода в текущем архиве не найдено.

### 131.2. Все фактические вызовы `ContainerIdentitySeed.seed()`

В текущем Smali ровно три прямых invoke:

1. `ContainerOwnerBindingBridge.bindMapContainer()` → `ContainerIdentitySeed.seed()` (`ContainerOwnerBindingBridge.smali:90`).
2. `ContainerOwnerBindingBridge.bindWorldContainer()` → `ContainerIdentitySeed.seed()` (`ContainerOwnerBindingBridge.smali:114`).
3. `NPCBagLootable` constructor → `ContainerIdentitySeed.seed()` (`NPCBagLootable.smali:33`).

`MapContainer.h()` (`MapContainer.smali:263–270`) вызывает `bindMapContainer(this)` при каждом вызове getter. `WorldContainer.h()` (`WorldContainer.smali:213–221`) аналогично вызывает `bindWorldContainer(this)`.

Оба bind-метода каждый раз вызывают `seed()` после `bindIfNeeded()`. `bindIfNeeded()` уже умеет распознавать точный canonical OwnerToken и не выполнять повторную привязку, но **это не останавливает последующий вызов `seed()`**. Следовательно, оптимизация bind-повтора не делает seed одноразовым.

`ContainerIdentitySeed.seed()` проверяет совпадение owner token и сканирует слоты 0–19. Для занятого нестакаемого предмета он вызывает `ItemStatusManager.getInstanceId(items, slot, itemId)`. При наличии корректной записи существующий InstanceId возвращается; при отсутствии создаётся новый ItemRecord/InstanceId.

### 131.3. Отдельный census getter-вызовов

В архиве найдено 8 вызовов интерфейсного `Lootable.h() -> Items`:

- `CharacterWindow.smali` (фактически `e/a/d/e/h.smali`): строки 1680, 4197, 4220, 4402, 9803.
- `e/a/d/e/i.smali`: строки 198 и 226.
- `ContainerWindowDebugLog.smali`: строка 157.

Прямых invoke конкретных `MapContainer.h()` или `WorldContainer.h()` нет: вызовы идут через интерфейс `Lootable`. Поэтому side effect определяется фактическим runtime-классом объекта.

Важное уточнение к F-025: перед `TAKE_BEGIN` основной TAKE path уже вызывает `Lootable.h()` на строках 4197 и 4220 в соответствующей ветке метода. В частности, строка 4220 получает Items непосредственно перед `GroundLootPickupBridge.begin`, `CompanionBagTransferBridge.begin` и `ContainerToHeroTransferBridge.begin`. Это означает, что первичная регистрация отсутствующей записи обычно происходит до `ContainerToHeroTransferBridge.begin()`, а не впервые в `TAKE_BEGIN` logger. Не следует приписывать логгеру первичное создание записи в обычном стандартном TAKE, если перед ним уже прошёл getter.

Однако это не устраняет F-025: после `ContainerToHeroTransferBridge.finish()` запись source уже перенесена, а физический source item ещё существует. На этой конкретной точке повторный seed снова создаёт запись.

---

## 132. Stage-by-stage анализ диагностических вызовов

### 132.1. STORE_TO_CONTAINER

Порядок в `CharacterWindow.a(I)V`:

1. `STORE_TO_CONTAINER_BEGIN` — логгер вызывает `Lootable.h()` и выполняет seed контейнера до добавления нового предмета.
2. Получение `Lootable.h()` для `ContainerItemIdentityTransfer.begin(...)`.
3. `HeroToCompanionTransferBridge.begin(...)` и `ContainerItemIdentityTransfer.begin(...)`.
4. `Lootable.b(itemId)` физически добавляет предмет в контейнер.
5. `STORE_TO_CONTAINER_ADD_RESULT` — логгер повторно вызывает `Lootable.h()`. Для Map/World container новый физический предмет уже находится в destination slot, но identity transfer ещё не завершён.
6. `ContainerItemIdentityTransfer.finish(...)`.
7. При успешном transfer физически удаляется Hero source item и завершается `HeroToCompanionTransferBridge`.
8. `STORE_TO_CONTAINER_END` — логгер получает контейнер после завершения операции.

**Нормальный success path:** вызов `ContainerItemIdentityTransfer.finish()` перед transfer выполняет `clearSlot(destination,destinationSlot)`, затем `transferSlotIfMatches(source,...,destination,...)`. Поэтому ItemRecord, который мог быть создан диагностическим seed на этапе `STORE_TO_CONTAINER_ADD_RESULT`, очищается до переноса исходного ItemRecord. При корректном завершении новый временный InstanceId не должен оставаться в destination slot.

**Failure path:** `ContainerItemIdentityTransfer.finish()` имеет отдельную ветку `:finish_fail`, в которой при совпадении физического destination item вызывается `Items.j(destinationSlot)`, но отсутствует `ItemStatusManager.clearSlot(destination,destinationSlot)`. Если перед этой веткой `STORE_TO_CONTAINER_ADD_RESULT` успел создать destination ItemRecord через `ContainerWindowDebugLog.log()` → `Lootable.h()` → `ContainerIdentitySeed.seed()`, запись может остаться после физического rollback.

Это конкретизирует F-024: диагностический getter может быть источником destination ItemRecord, который затем не очищается в `finish_fail`. Условие зависит от попадания в эту validation-failure ветку после успешного физического add. Само наличие этой последовательности в runtime пока не подтверждено.

`STORE_TO_CONTAINER_END` вызывается после цикла и не расположен между успешным transfer и удалением source. При штатном success path он не создаёт дубликат InstanceId: source item уже удалён, а destination record уже перенесён. Если в контейнере остались физические предметы без записей после другого сбоя, этот вызов может создать им записи, но это отдельная recovery/seed семантика, а не повторное создание записи для уже перенесённого предмета.

### 132.2. TAKE

Порядок подтверждён по `e/a/d/e/h.smali:4219–4284`:

1. Получение source Items через `Lootable.h()`.
2. `GroundLootPickupBridge.begin(...)`.
3. `CompanionBagTransferBridge.begin(...)`.
4. `ContainerToHeroTransferBridge.begin(...)`.
5. `TAKE_BEGIN`.
6. `Character.q(I)Z` — физическая попытка добавить item в Hero backpack.
7. `TAKE_DESTINATION_RESULT`.
8. `ContainerToHeroTransferBridge.finish(...)`.
9. `TAKE_SOURCE_REMOVE_BEGIN`.
10. `Lootable.removeItem(sourceSlot)` — физическое удаление.
11. `CompanionBagTransferBridge.finish(...)`.
12. `TAKE_SOURCE_REMOVE_DONE`.
13. `GroundLootPickupBridge.finish(...)`.
14. `TAKE_TRANSFER_FINISHED`.

Критическая точка F-025 — шаг 9. Для MapContainer/WorldContainer вызов логгера на шаге 9 снова проходит через getter с seed. К этому моменту шаг 8 уже перенёс исходный ItemRecord в Hero owner. Но физический source slot будет очищен только на шаге 10. Seed видит занятый source slot без записи и создаёт новый InstanceId.

На шаге 10 `MapContainer.removeItem()` и `WorldContainer.removeItem()` вызывают `Items.j(slot)`. В этих wrapper-методах нет `ItemStatusManager.clearSlot()`. Поэтому новая запись, созданная на шаге 9, остаётся привязанной к пустому source slot.

`TAKE_SOURCE_REMOVE_DONE` и `TAKE_TRANSFER_FINISHED` вызываются уже после физического удаления source. Их повторный seed не должен создавать новую запись для этого удалённого предмета, поскольку соответствующий физический слот уже пуст.

`TAKE_BEGIN` и `TAKE_DESTINATION_RESULT` также вызывают logger getter, но расположены до `ContainerToHeroTransferBridge.finish()`. В стандартном пути source getter уже был вызван до bridge begin, а запись при успешном transfer ещё находится в source owner. Поэтому эти два этапа не создают тот же самый конфликт, что `TAKE_SOURCE_REMOVE_BEGIN`.

### 132.3. WINDOW_OPEN / WINDOW_CLOSE / WINDOW_REFRESH

- `WINDOW_OPEN` вызывается до последующего `Lootable.h()` в конструкторе окна. Для Map/World container первый logger getter может выполнить initial bind + seed. Следующий обычный getter повторяет seed, но корректные существующие записи остаются прежними. Это повторное сканирование, но не установленная потеря identity.
- `WINDOW_CLOSE` вызывается при закрытии окна, вне обычной незавершённой операции TAKE/STORE. Может выполнить fallback seed для физических предметов без записей, но в просмотренном коде не обнаружен последующий немедленный source removal того же предмета.
- `WINDOW_REFRESH` вызывается в начале `CharacterWindow.l()V`. В штатном UI refresh предметы уже находятся в устойчивых слотах. Само по себе повторное сканирование создаёт отсутствующие записи, но не должно менять InstanceId существующих корректных записей.

Эти stages следует считать потенциально побочными seed-вызовами, но не подтверждёнными дефектами без дополнительной runtime последовательности, в которой после refresh/close физически удаляется предмет без соответствующего identity cleanup.

### 132.4. TAKE_ALL_BEGIN / TAKE_ALL_AFTER

`TAKE_ALL_BEGIN` вызывается до `Lootable.b()V`. Для `MapContainer`, `WorldContainer` и `Loot` этот метод вызывает `Items.h()`.

`Items.h()` (`Items.smali:870–967`) содержит собственную интеграцию `TakeAllIdentityTransfer`:

- `beginBulk(items)`;
- на каждом занятом слоте `beginItem(items,slot,itemId)`;
- физическая попытка добавить предмет в Hero через `Player.q(itemId)`;
- `finishItem(items,slot,itemId)`;
- физическое обнуление исходного slot только при успешном `finishItem`;
- `endBulk()` после цикла.

Следовательно, `TAKE_ALL_BEGIN` вызывает seed до начала bulk transfer. Это может создать недостающие записи, которые затем будут доступны `TakeAllIdentityTransfer`. `TAKE_ALL_AFTER` вызывается после окончания `Items.h()`: успешно перенесённые source slots уже пусты; оставшиеся физические предметы не прошли успешное завершение и могут получить fallback record при seed. По текущему статическому порядку это не тот же дефект, что F-025.

Отдельный runtime audit TAKE ALL для MapContainer/WorldContainer всё ещё полезен, но в этом проходе новый finding не открывается.

### 132.5. GROUND_LOOT_CREATED

Порядок в `GameLevelData.a(Loot)` (`GameLevelData.smali:475–497`):

1. Добавить Loot в `loots`.
2. `GroundLootBridge.bindLoot(p0)`.
3. `TakeAllIdentityTransfer.onGroundLootCreated(p0)`.
4. `DropIdentityDiagnostic.onGroundLootCreated(p0)`.
5. `GroundLootIdentitySeed.onLootBound(p0)`.
6. `ContainerWindowDebugLog.log("GROUND_LOOT_CREATED", p0, ...)`.

`ContainerWindowDebugLog.log()` затем вызывает `Lootable.h()`, но `Loot.h()` возвращает поле `items` без вызова `ContainerOwnerBindingBridge` и без вызова `ContainerIdentitySeed`. Seed Ground Loot уже выполнен отдельным lifecycle hook на шаге 5.

Поэтому F-025 не распространяется автоматически на Ground Loot. Сам факт, что logger вызывает интерфейсный getter, недостаточен: важен конкретный implementation `h()`.

---

## 133. Дополнительная проверка повторного seed и границ F-025

### 133.1. MapContainer / WorldContainer

Статически подтверждено:

- `MapContainer.h()` каждый раз вызывает `bindMapContainer(this)`.
- `WorldContainer.h()` каждый раз вызывает `bindWorldContainer(this)`.
- Оба bind-метода каждый раз вызывают `ContainerIdentitySeed.seed(...)`.
- `bindIfNeeded()` предотвращает повторную привязку уже корректного Items object, но не предотвращает повторный seed.
- `ContainerIdentitySeed.seed()` не знает о pending transfer context и не проверяет, что source record был намеренно перенесён непосредственно перед физическим удалением source item.

Это достаточное объяснение F-025; дополнительных вызовов seed в самих `MapContainer.h()`/`WorldContainer.h()` нет — они проходят через bridge.

### 133.2. NPCBagLootable

`NPCBagLootable` вызывает `ContainerIdentitySeed.seed()` в constructor после `ItemOwnerRegistry.bindItems(...)`. Его обычный `h()` возвращает `NPC.bag()` и не вызывает `ContainerOwnerBindingBridge`.

Следовательно, каждый вызов `ContainerWindowDebugLog.log()` для NPCBagLootable сам по себе не повторяет seed. Это не исключает иных проблем companion transfer, но они относятся к отдельным bridge paths и findings F-014/F-015/F-012.

### 133.3. Loot / Ground Loot

`Loot.h()` возвращает `items`; `GroundLootIdentitySeed` вызывается через `GroundLootBridge`/`GameLevelData` lifecycle. Logger не вызывает повторный Ground Loot seed через `Loot.h()`.

Нельзя объединять F-025 с F-016 как будто это один общий дефект всех контейнеров. F-025 имеет узкий подтверждённый scope: MapContainer и статически аналогичный WorldContainer.

### 133.4. WorldContainerDebugLog

`WorldContainerDebugLog.log()` не вызывает `WorldContainer.h()`. Он читает `WorldContainer.items` напрямую и для InstanceId использует `ItemStatusManager.getInstanceIdIfExists(...)`, то есть read-only lookup. В нём не найден аналог side-effecting getter path из `ContainerWindowDebugLog`.

Это важное разграничение: не все диагностические классы WorldContainer имеют одинаковый побочный эффект.

---

## 134. Finding register: уточнение F-024/F-025 и проверка новых кандидатов

### 134.1. F-025 — расширенное описание

**Finding ID:** F-025  
**Severity:** Medium–High  
**Status:** Runtime-confirmed for MapContainer in the reviewed 14 November test session; same mechanism statically confirmed for WorldContainer.

Уточнение после полного callsite census:

- Подтверждённый дефект привязан к `TAKE_SOURCE_REMOVE_BEGIN`, где `ContainerWindowDebugLog.log()` выполняет повторный getter/seed между `ContainerToHeroTransferBridge.finish()` и `Lootable.removeItem(sourceSlot)`.
- `TAKE_BEGIN`, `TAKE_DESTINATION_RESULT`, `WINDOW_OPEN`, `WINDOW_CLOSE`, `WINDOW_REFRESH`, `TAKE_ALL_BEGIN/AFTER`, `STORE_TO_CONTAINER_BEGIN/END` сами по себе не доказаны как отдельные orphan-producing paths в штатном порядке.
- `STORE_TO_CONTAINER_ADD_RESULT` является отдельной важной точкой: logger может seed-ить только что добавленный destination item до `ContainerItemIdentityTransfer.finish()`. Нормальный finish очищает этот временный destination record перед переносом исходного ItemRecord; validation-failure rollback path может оставить его, что уточняет F-024.
- Ground Loot и NPCBagLootable исключены из F-025 по текущей реализации их `h()`.

### 134.2. F-024 — уточнение причинного сценария

**Finding ID:** F-024  
**Severity:** Medium  
**Status:** Static mechanism confirmed; runtime reproduction not found.

Теперь установлена конкретная возможная цепочка:

1. `STORE_TO_CONTAINER_ADD_RESULT` вызывает `ContainerWindowDebugLog.log()`.
2. Для Map/World container logger вызывает `Lootable.h()`.
3. Getter вызывает bind bridge и `ContainerIdentitySeed.seed()`.
4. Только что добавленный физический предмет получает временный destination ItemRecord.
5. `ContainerItemIdentityTransfer.finish()` попадает в `:finish_fail`.
6. В этой ветке вызывается `Items.j(destinationSlot)`, но отсутствует `clearSlot(destination,destinationSlot)`.

Если шаги 1–5 совпадают, после шага 6 destination ItemRecord остаётся на пустом слоте. Это связывает F-024 и F-025 общей причиной (side-effecting seed из logger), но не объединяет их: F-025 — orphan source record после TAKE, F-024 — возможный orphan destination record после failed STORE rollback.

### 134.3. Новые findings не открыты

В этом проходе не открывается новый F-026. Причины:

- Повторный seed на TAKE stages до `ContainerToHeroTransferBridge.finish()` расположен до transfer, а не после него; существующая запись ещё не перенесена.
- В `TAKE_SOURCE_REMOVE_DONE` и `TAKE_TRANSFER_FINISHED` физический source уже удалён, поэтому повторный seed не видит удалённый предмет.
- В штатном STORE success path временная destination запись очищается перед переносом исходной записи.
- TAKE ALL использует `TakeAllIdentityTransfer` и собственный `finishItem` до физического обнуления слота.
- Ground Loot и NPCBagLootable не используют тот же side-effecting getter path.

Это не означает, что все эти paths runtime-проверены; означает только, что в текущем Smali не найдено достаточного основания открыть отдельный finding.

---

## 135. Рекомендации для следующего этапа аудита и runtime-проверки

### 135.1. Приоритеты

1. **Высокий:** закрыть F-025 через отдельный runtime повтор MapContainer TAKE и первый runtime тест WorldContainer TAKE.
2. **Средний:** воспроизвести validation-failure ветку `ContainerItemIdentityTransfer.finish_fail` и проверить F-024.
3. **Средний:** отдельно протестировать TAKE ALL MapContainer и WorldContainer, поскольку путь использует `TakeAllIdentityTransfer`, а не стандартный `ContainerToHeroTransferBridge`.
4. **Низкий:** проверить, не создаёт ли `WINDOW_REFRESH` записи на физических слотах после других незавершённых операций, если runtime логи покажут такую последовательность.

### 135.2. Минимальная матрица runtime-тестов

| Тест | Операция | Что проверить после операции |
|---|---|---|
| C-01 | MapContainer: TAKE одного non-stackable | Пустой source slot не должен иметь ItemRecord; Hero должен сохранить исходный InstanceId |
| C-02 | WorldContainer: TAKE одного non-stackable | То же; отдельно подтвердить F-025 на WorldContainer |
| C-03 | MapContainer: STORE одного non-stackable | Destination должен иметь исходный Hero InstanceId; Hero source slot пуст и без записи |
| C-04 | WorldContainer: STORE одного non-stackable | То же |
| C-05 | MapContainer: TAKE ALL | Все успешно перенесённые предметы сохраняют InstanceId; пустые source slots не имеют records |
| C-06 | WorldContainer: TAKE ALL | То же |
| C-07 | STORE с принудительно смоделированным `finish_fail` | После rollback destination slot физически пуст и не содержит ItemRecord |
| C-08 | Сравнение logger вызова с отключённым только файловым выводом | Проверить, остаётся ли seed side effect, если `ContainerWindowDebugLog.log()` продолжает исполняться |

Для C-08 нельзя считать достаточным простое отключение записи файла. В текущем `ContainerWindowDebugLog.log()` side-effecting `Lootable.h()` выполняется на строке 157, а финальный `ItemStatusDebugLog.logText()` — существенно позже. Нужно отключить именно текстовый output, не удаляя getter, и сравнить состояние ItemRecord; это подтвердит, что эффект вызывается до файловой записи.

### 135.3. Направление минимального исправления после завершения аудита

Предпочтительный вариант — убрать side effect из диагностического слоя:

- не вызывать `Lootable.h()` внутри `ContainerWindowDebugLog.log()`;
- передавать в logger уже полученный `Items` object либо добавить отдельный read-only accessor для диагностического чтения;
- не менять обычную семантику `MapContainer.h()`/`WorldContainer.h()` без необходимости;- сохранить initial bind/seed на реальном lifecycle/open path;
- отдельно проверить, нужен ли повторный fallback seed при позднем появлении предметов в контейнере.

Второй вариант — добавить transfer-aware guard в `ContainerIdentitySeed`, но он сложнее: helper должен корректно различать временное отсутствие ItemRecord из-за уже выполненного transfer и действительно новый физический предмет без InstanceId. Простая проверка «уже привязан ли owner» не решает проблему, поскольку owner уже canonical и seed продолжает запускаться.

**Не вносить `clearSlot()` в `Items.j()` глобально.** Такой hook затронет другие пути удаления, где запись уже перенесена, где требуется rollback или где слот очищается в рамках equip/swap. Сначала исправляется конкретный повторный seed в диагностическом слое, затем повторно проверяются failure branches.

### 135.4. Статус работы

- Текущий архив изучен: `smali(20261115-004450).zip`.
- Проверены все 14 прямых callsites `ContainerWindowDebugLog.log()`.
- Проверены все прямые invoke `ContainerOwnerBindingBridge.bindMapContainer`, `bindWorldContainer`, `ContainerIdentitySeed.seed` и `GroundLootIdentitySeed.onLootBound`.
- Проверены `MapContainer.h()`, `WorldContainer.h()`, `NPCBagLootable` constructor, `Loot.h()`, `Items.h()` и `WorldContainerDebugLog`.
- F-025 уточнён; F-024 получил конкретную возможную runtime последовательность.
- Новых findings не открыто.
- Smali не изменялся.
- APK не собирался и не запускался.
- Runtime-тесты из §135.2 не выполнялись в этом проходе.

**Контрольный архив:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.


---

## 136. F-026: TAKE ALL из NPCBagLootable не переносит InstanceId из COMPANION в HERO

**Finding ID:** F-026  
**Severity:** High  
**Status:** Static-confirmed; runtime reproduction pending  
**Area:** `NPCBagLootable.b()` → `Items.h()` → `TakeAllIdentityTransfer` → `Player.q()` / Hero backpack  
**Scope:** Standard exchange window opened for companion through `GrimoireV5$ExchangeOpener`

### 136.1. Подтверждение доступного пользовательского пути

`GrimoireV5$ExchangeOpener.run()` (`GrimoireV5$ExchangeOpener.smali:42–78`) выполняет:

1. Получает `companion` из `GrimoireV5`.
2. Вызывает `CompanionExchangeState.begin(companion)`.
3. Создаёт `NPCBagLootable(companion)`.
4. Получает стандартный `CharacterWindow` (`GameScreen.X`) и вызывает `CharacterWindow.a(1, lootable, player)`.

Конструктор `NPCBagLootable` (`NPCBagLootable.smali:19–35`) получает реальный `NPC.bag()` и привязывает его к:
- `ownerType = "COMPANION"`;
- `ownerId = NPC.spawn_id`.

Затем constructor вызывает `ContainerIdentitySeed.seed(...)`, который создаёт ItemRecord/InstanceId для уже находящихся в сумке eligible non-stackable предметов.

В стандартном `CharacterWindow` имеется TAKE ALL путь:
- `CharacterWindow.k()V` вызывает `Lootable.b()V` (`e/a/d/e/h.smali:8584–8629`);
- listener `CharacterWindow$...` (`e/a/d/e/h$f.smali:34–65`), созданный внутри `CharacterWindow.u()V`, также напрямую вызывает `Lootable.b()V`.

Следовательно, `NPCBagLootable.b()V` достижим через стандартный интерфейс обмена спутника, а не является недостижимым вспомогательным методом.

### 136.2. Что делает `NPCBagLootable.b()`

`NPCBagLootable.b()V` (`NPCBagLootable.smali:62–75`) получает `NPC.bag()` и вызывает:

`Items.h()V`

То есть TAKE ALL из companion bag использует тот же bulk removal/insertion method, что и MapContainer/WorldContainer/Ground Loot.

### 136.3. Почему bulk identity bridge не активируется для COMPANION

`TakeAllIdentityTransfer.beginBulk(items)` (`TakeAllIdentityTransfer.smali:45–88`) сначала сбрасывает предыдущий bulk context, затем получает canonical owner token.

Метод явно принимает только следующие `ownerType`:

- `MAP_CONTAINER`;
- `WORLD_CONTAINER`;
- `GROUND_LOOT`.

Для `COMPANION` выполнение до `:bulk_done` доходит без установки:
- `sourceItems`;
- `active = true`.

Это не предположение о типе владельца: `NPCBagLootable` constructor непосредственно перед этим связывает тот же physical Items object с `COMPANION:<spawn_id>`.

Дальше `Items.h()` вызывает `TakeAllIdentityTransfer.beginItem(...)` для каждого non-stackable source item. Но `beginItem()` первым делом проверяет `active`; при `active == false` он немедленно выходит и не сохраняет source slot/expected itemId.

### 136.4. Почему предмет всё равно физически удаляется

`Items.h()` (`Items.smali:870–967`) после вызова `Player.q(itemId)` вызывает:

`TakeAllIdentityTransfer.finishItem(sourceItems, sourceSlot, itemId)`

Когда `itemActive == false`, `finishItem()` переходит в `:finish_untracked`, вызывает `resetItem()` и возвращает `true`.

Затем `Items.h()` при true физически очищает:
- `items[sourceSlot] = 0`;
- `stackUnits[sourceSlot] = 0`.

Для COMPANION bulk context не активен, поэтому этот путь не переносит ItemRecord и не блокирует source removal.

### 136.5. Почему обычный single TAKE работает иначе

В обычном TAKE для `NPCBagLootable` `CharacterWindow` явно вызывает:

1. `CompanionBagTransferBridge.begin(sourceItems, sourceSlot, itemId)`;
2. `Character.q(itemId)`;
3. `CompanionBagTransferBridge.finish(sourceItems, sourceSlot, itemId)` после физического удаления source.

`CompanionBagTransferBridge.begin()` проверяет `ownerType == "COMPANION"` и наличие source ItemRecord. При успешном добавлении в Hero backpack `Items.a(II)` вызывает `CompanionBagTransferBridge.onBackpackNewSlot()`, который захватывает destination slot. `finish()` затем переносит ItemRecord.

В TAKE ALL `Items.h()` не вызывает `CompanionBagTransferBridge.begin()` и `finish()` для каждого предмета. `Items.a(II)` вызывает только `onBackpackNewSlot()`, но bridge остаётся неактивным, поэтому callback ничего не делает.

Иными словами, single TAKE имеет специализированный companion transfer path, а TAKE ALL его обходит.

### 136.6. Последствие для одного non-stackable предмета

Для предмета, который уже имел корректную запись в companion bag:

1. До TAKE ALL: физический предмет находится в `COMPANION:<spawn_id>` и имеет InstanceId `N`.
2. `TakeAllIdentityTransfer.beginBulk()` не активируется, так как owner type COMPANION.
3. `beginItem()` не активируется.
4. `Player.q(itemId)` добавляет предмет в Hero backpack; callback `CompanionBagTransferBridge.onBackpackNewSlot()` не активен, поэтому destination ItemRecord не создаётся и не переносится.
5. `finishItem()` возвращает true через `finish_untracked`.
6. `Items.h()` очищает физический source slot.
7. Source ItemRecord `N` остаётся в COMPANION owner map, а физический предмет находится у Hero без исходного InstanceId.

Это нарушает правило проекта: один индивидуальный предмет должен сохранять InstanceId при переносе между владельцами.

**Evidence boundary:** механизм полностью подтверждён текущим Smali. Runtime тест TAKE ALL из companion bag в этом проходе не выполнялся; поэтому статус остаётся STATIC-CONFIRMED, а не RUNTIME-CONFIRMED.

---

## 137. F-026: отличие от других TAKE ALL owner types

| Owner type | `beginBulk()` | Item identity path | Вывод |
|---|---|---|---|
| `MAP_CONTAINER` | Активируется | `TakeAllIdentityTransfer.beginItem/finishItem` | Bulk identity transfer предусмотрен |
| `WORLD_CONTAINER` | Активируется | `TakeAllIdentityTransfer.beginItem/finishItem` | Bulk identity transfer предусмотрен |
| `GROUND_LOOT` | Активируется | `beginItem` при необходимости лениво создаёт запись; `onGroundLootCreated` захватывает overflow destination | Bulk identity transfer предусмотрен |
| `COMPANION` | Не активируется | Single-item `CompanionBagTransferBridge` из `Items.h()` не вызывается | F-026 |
| `HERO` | Не активируется | Не является source owner для стандартного Lootable TAKE ALL | Не относится к этому сценарию |

Stackable предметы не имеют индивидуального InstanceId по правилам ItemManager, поэтому F-026 относится к eligible non-stackable предметам. Если сумка спутника содержит только stackable items, этот конкретный identity defect не проявится.

---

## 138. Finding register: добавление F-026 и уточнение TAKE ALL

### 138.1. Новая запись

| Finding | Severity | Status | Description |
|---|---|---|---|
| **F-026** | **High** | **Static-confirmed; runtime pending** | TAKE ALL через `NPCBagLootable` не активирует `TakeAllIdentityTransfer`, поскольку `beginBulk()` исключает ownerType COMPANION. `Items.h()` всё равно очищает source slot после `finishItem()` → `finish_untracked`, который возвращает true. Companion ItemRecord не переносится в Hero; source record остаётся на пустом слоте, destination item не получает исходный InstanceId. |

### 138.2. Влияние на прежние выводы

- F-025 не затрагивает NPCBagLootable: его getter не запускает Map/World seed. Но это не означает, что весь companion TAKE ALL безопасен.
- F-014/F-015 относятся к single-item Companion ↔ Hero transfer paths и не покрывают bulk TAKE ALL.
- F-026 — отдельный defect именно bulk path, с другим местом обхода identity bridge.
- `TakeAllIdentityTransfer.beginBulk()` нельзя просто расширить строкой `COMPANION` без проверки destination capture и callback ordering: текущий bulk helper захватывает Hero и Ground Loot destination, но не содержит отдельной проверки canonical companion source semantics/rollback для всех сценариев.
- Предпочтительное исправление после аудита — интегрировать companion bulk transfer через существующий `CompanionBagTransferBridge` или расширить bulk helper с отдельной обработкой COMPANION, сохраняя per-item begin/capture/finish и fail-safe поведение. Не дублировать новый отдельный класс на каждый тип операции.

### 138.3. Runtime test plan

1. Открыть стандартный обмен с компаньоном через `GrimoireV5$ExchangeOpener`.
2. Убедиться, что в сумке есть хотя бы один eligible non-stackable предмет с известным InstanceId.
3. Выполнить single TAKE одного такого предмета и подтвердить, что InstanceId сохраняется. Это контроль для существующего bridge.
4. Вернуть/поместить другой non-stackable предмет в сумку и выполнить TAKE ALL.
5. Проверить:
   - физический Hero destination slot;
   - Hero ItemRecord/InstanceId;
   - пустой Companion source slot;
   - оставшийся Companion ItemRecord на пустом слоте.
6. Повторить с несколькими разными non-stackable предметами, чтобы проверить per-item reset/capture.
7. Повторить при частично заполненном Hero backpack, чтобы проверить overflow в Ground Loot и не спутать отсутствие Hero destination slot с неуспешным переносом.

Ожидаемый при текущем Smali результат для tracked non-stackable предмета — source ItemRecord не переносится, а Hero destination не получает исходный InstanceId. Это прогноз по коду, не результат уже проведённого runtime теста.

---

## 139. Проверка PhysicalAudit в контексте F-026

### 139.1. Реальный охват вызовов

`ItemManagerPhysicalAudit.auditBag()` и `auditEquipment()` вызываются в двух местах:

- `HeroItemManagerBridge.sync()`:
  - `auditBag(heroBackpack)`;
  - `auditEquipment(heroInventory, heroSheet)`.
- `GrimoireCompanionGearV5`:
  - `auditBag(companionBag)`;
  - `auditEquipment(companionInventory, companionSheet)`.

Таким образом, аудит физического содержимого Hero и Companion вызывается при соответствующих sync/refresh paths, но это не означает, что он обнаруживает все orphan records.

### 139.2. Односторонняя проверка

`auditBag()` обходит только физические занятые слоты 0–19. `auditEquipment()` обходит только 12 физически занятых equipment slots.

Для каждого физического предмета `auditSlot()` вызывает `ItemStatusManager.getRecordIfExists(owner,slot,itemId)` и записывает один из статусов:
- `RECORD`;
- `MISSING_OR_STALE_RECORD`;
- `STACKABLE_NO_RECORD`;
- `IDENTITY_EXCLUDED_NO_RECORD`;
- `UNKNOWN_ITEM_NO_RECORD`.

Но код не делает обратный проход по ItemStatusManager owner map. Он не ищет ItemRecord, для которого физический слот пуст.

Следовательно, после F-026 audit Hero может заметить `MISSING_OR_STALE_RECORD` у destination non-stackable предмета, но не обязан вывести orphan record из пустого Companion source slot. Для обнаружения второй половины дефекта требуется reverse audit records → physical slots.

### 139.3. Связь с F-016

F-016 уже фиксирует отсутствие reverse pass по записям, привязанным к пустым физическим слотам. F-026 добавляет ещё один конкретный путь, который может породить такой orphan record:

- single-item failure paths F-014/F-015;
- drop/ground transfer failure paths;
- Map/World TAKE повторный seed F-025;
- Companion TAKE ALL F-026.

F-026 также создаёт противоположную проблему: физический Hero destination предмет без исходного InstanceId. Односторонний auditBag может заметить эту сторону, если audit запускается после операции и owner уже корректно связан с Hero.

### 139.4. Статус

- Код PhysicalAudit не менялся.
- Новый finding по самому PhysicalAudit не открывается: ограничение уже отражено в F-016.
- F-016 следует расширить в finding register, добавив Companion TAKE ALL как конкретный источник orphan source record.
- Для будущего исправления полезен reverse pass по owner records, но он должен учитывать допустимые временные transfer contexts и не очищать записи автоматически без проверки физического состояния.

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Изменения кода:** нет.  
**APK build/runtime test:** не выполнялись.


---

## 140. Полный census физических вызовов `Items.h()V`: проверка полноты F-026

В текущем архиве найдено ровно четыре прямых вызова `Items.h()V`:

| Файл / строка | Владелец | Wrapper / назначение | `TakeAllIdentityTransfer.beginBulk()` |
|---|---|---|---|
| `GameEntities/Final/Loot.smali:375` | Ground Loot | `Loot.b()V` | Принимает `GROUND_LOOT` |
| `GameEntities/Final/MapContainer.smali:109` | MapContainer | `MapContainer.b()V` | Принимает `MAP_CONTAINER` |
| `GameEntities/Helpers/NPCBagLootable.smali:72` | Companion | `NPCBagLootable.b()V` | Не принимает `COMPANION` |
| `GameWorld/WorldContainer.smali:91` | WorldContainer | `WorldContainer.b()V` | Принимает `WORLD_CONTAINER` |

Это подтверждает, что текущий bulk helper покрывает три из четырёх реальных owner paths, которые вызывают `Items.h()V`. Единственный из этих четырёх владельцев, который не входит в allowlist `TakeAllIdentityTransfer.beginBulk()`, — `COMPANION`.

Вызов `TakeAllIdentityTransfer.beginBulk()` внутри `Items.h()` единственный; отдельного дополнительного bulk bridge на стороне `NPCBagLootable` нет. Также в `Items.h()` нет вызовов `CompanionBagTransferBridge.begin()` или `CompanionBagTransferBridge.finish()`.

Следовательно, F-026 не является следствием случайного неполного caller scan: текущий общий `Items.h()` используется четырьмя owner classes, но один owner type пропущен именно в bulk identity manager.

---

## 141. F-026: проверка destination capture и отсутствие скрытого companion bulk fallback

### 141.1. Backpack callback не является самостоятельным transfer

При добавлении нового нестакаемого предмета в `Items.a(II)Z` (`Items.smali:197–214`) вызываются callbacks:

1. `GroundLootPickupBridge.onBackpackNewSlot(...)`;
2. `CompanionBagTransferBridge.onBackpackNewSlot(...)`;
3. `HeroToCompanionTransferBridge.onCompanionNewSlot(...)`;
4. `TakeAllIdentityTransfer.onBackpackNewSlot(...)`.

Каждый callback проверяет свой активный context. `CompanionBagTransferBridge.onBackpackNewSlot()` возвращается без действия, если `active == false`. `TakeAllIdentityTransfer.onBackpackNewSlot()` возвращается без действия, если `itemActive == false`.

В companion TAKE ALL оба условия выполняются: `beginBulk()` не активирован для COMPANION, а `Items.h()` не вызывает `CompanionBagTransferBridge.begin()` перед `Player.q()`. Поэтому callback не может сам определить source slot и не выполняет transfer.

### 141.2. Почему source record остаётся orphan

В `TakeAllIdentityTransfer.finishItem()` ветка `:finish_untracked`:
- вызывает `resetItem()`;
- возвращает `true`;
- не вызывает `ItemStatusManager.clearSlot(source,sourceSlot)`;
- не вызывает `transferSlotIfMatches(...)`.

После этого `Items.h()` очищает физические arrays source slot. Следовательно, при tracked companion item source record сохраняется в `ItemStatusManager`, хотя физический source slot уже пуст.

### 141.3. Почему destination не получает InstanceId

`Items.a(II)` вызывает companion callback, но тот не активен и не сохраняет destination slot. `TakeAllIdentityTransfer.onBackpackNewSlot()` также не выполняет capture, потому что `itemActive == false`.

Таким образом, после `Player.q()` у Hero появляется физический non-stackable предмет, но ни один из двух transfer callbacks не вызывает `transferSlotIfMatches()` для исходного Companion ItemRecord.

`HeroItemManagerBridge.sync()`/`ItemManagerPhysicalAudit.auditBag()` впоследствии может увидеть физический Hero предмет без записи как `MISSING_OR_STALE_RECORD`, но аудит не восстановит исходный InstanceId автоматически.

### 141.4. Итог по F-026

Дополнительный census всех `Items.h()` callers и callbacks не обнаружил скрытого companion bulk fallback. Статический вывод F-026 сохраняется и получает более высокую уверенность:

- точка входа стандартного companion exchange подтверждена;
- реальный `NPCBagLootable` owner type COMPANION подтверждён;
- `Items.h()` caller подтверждён;
- allowlist `beginBulk()` исключает COMPANION;
- single-item bridge не запускается в bulk path;
- callbacks не работают без активного context;
- source slot очищается при `finish_untracked == true`;
- source ItemRecord не переносится и не очищается.

Runtime подтверждение всё ещё требуется, но дополнительная статическая неопределённость по call graph снята.

**Код не менялся. APK не собирался и не запускался.**  
**Контрольный архив:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.


---

## 142. Повторный census `ContainerWindowDebugLog.log()`: фактический охват и безусловный вызов getter

### 142.1. Количество и расположение вызовов

В контрольном Smali найдены 14 прямых вызовов `ContainerWindowDebugLog.log(...)`:

- 13 вызовов в `e/a/d/e/h.smali` — окно контейнера: STORE, TAKE, открытие/закрытие, TAKE ALL и refresh.
- 1 вызов в `GameLevelData.smali:495` — событие `GROUND_LOOT_CREATED`.

Это полный census прямых invoke для данного класса в текущем архиве. Косвенные вызовы через другие обёртки не обнаружены.

### 142.2. Почему логгер не является read-only

`ContainerWindowDebugLog.log()` (`ContainerWindowDebugLog.smali:13–210`) сначала проверяет только:
- `p1 != null`;
- Lootable не является `Shop`.

После формирования заголовка и owner metadata он безусловно вызывает:

`Lootable.h()Items` — строка 157.

Лишь после получения Items объект передаётся в `appendItems()` (строка 191), где `getRecordIfExists()` используется для чтения состояния. Поэтому read-only поведение `appendItems()` не делает весь logger read-only: побочный эффект возникает раньше, внутри `Lootable.h()`.

Для `MapContainer` и `WorldContainer` getter вызывает `ContainerOwnerBindingBridge.bindMapContainer()` / `bindWorldContainer()`. Эти методы вызывают `ContainerIdentitySeed.seed()` даже тогда, когда `bindIfNeeded()` обнаружил, что Items уже связан с правильным OwnerToken и сразу вернулся.

`ContainerIdentitySeed.seed()` проходит слоты 0–19 и для каждого занятого non-stackable slot вызывает `ItemStatusManager.getInstanceId()`. Существующая корректная запись сохраняется; отсутствующая или mismatched запись может быть создана заново.

### 142.3. Различия между Lootable implementations

| Lootable implementation | Что делает `h()` | Повторный `ContainerIdentitySeed.seed()` через logger |
|---|---|---|
| `MapContainer` | Вызывает `bindMapContainer`, возвращает `items` | Да |
| `WorldContainer` | Вызывает `bindWorldContainer`, возвращает `items` | Да |
| `Loot` / Ground Loot | Возвращает `items` без Map/World binding seed | Нет |
| `NPCBagLootable` | Возвращает companion bag после companion binding logic | Нет Map/World seed |
| `Shop` | Logger выходит до вызова `h()` | Нет |

Следовательно, вывод F-025 ограничен MapContainer и WorldContainer. Его нельзя автоматически переносить на Ground Loot или Companion.

---

## 143. STORE: точное временное окно, в котором logger создаёт destination record до завершения transfer

### 143.1. Порядок вызовов

В `e/a/d/e/h.smali`, метод `a(I)V`, STORE path имеет следующий порядок:

1. `STORE_TO_CONTAINER_BEGIN` logger — строки 1608–1613.
2. Получение source/destination Items через `Lootable.h()` — строки 1679–1681.
3. `HeroToCompanionTransferBridge.begin(...)` — строка 1685.
4. `ContainerItemIdentityTransfer.begin(...)` — строка 1686. На этом этапе резервируется destination slot до физического add.
5. `Lootable.b(itemId)` — строка 1688. Реальное добавление предмета в контейнер.
6. `STORE_TO_CONTAINER_ADD_RESULT` logger — строки 1692–1696.
7. `ContainerItemIdentityTransfer.finish(...)` — строка 1706.
8. При успехе физическое удаление Hero source slot — `Items.i(slot)` на строке 1710, затем `HeroToCompanionTransferBridge.finish(...)`.
9. `STORE_TO_CONTAINER_END` logger — строки 1729–1734 после цикла.

Критически важное окно: между пунктами 5 и 7 предмет уже физически находится в destination container, но его ItemRecord ещё не перенесён из Hero source.

### 143.2. Побочный эффект `STORE_TO_CONTAINER_ADD_RESULT`

Для MapContainer/WorldContainer пункт 6 вызывает logger, а logger вызывает `Lootable.h()`. Getter повторно запускает `ContainerIdentitySeed.seed()`. Seed видит только что добавленный non-stackable предмет в destination slot и вызывает `getInstanceId()`.

Поскольку destination slot был физически пуст до операции и transfer ещё не завершился, в этот момент может быть создан временный новый destination ItemRecord с новым InstanceId. Это происходит до `ContainerItemIdentityTransfer.finish()`.

### 143.3. Успешный путь

При успешном `ContainerItemIdentityTransfer.finish()` код:
- очищает destination ItemRecord через `clearSlot(destination,destinationSlot)`;
- вызывает `transferSlotIfMatches(source,sourceSlot,itemId,destination,destinationSlot)`;
- переносит исходную запись с исходным InstanceId.

Следовательно, временная запись, созданная logger seed, на успешном пути очищается перед transfer. При корректном выполнении исходный InstanceId сохраняется.

### 143.4. Failure path и F-024

В `ContainerItemIdentityTransfer.finish()`:

- ветка `:finish_transfer_failed` удаляет физический destination item через `Items.j(destinationSlot)`, но не вызывает `clearSlot(destination,destinationSlot)`;
- ветка `:finish_fail` при совпадении itemId также удаляет физический destination item через `Items.j(destinationSlot)`, но не очищает ItemRecord.

Если перед `finish()` logger успел создать destination ItemRecord через `ContainerIdentitySeed.seed()`, обе rollback-ветки способны оставить эту запись на уже пустом физическом destination slot.

Это не новая независимая finding: механизм уточняет F-024. В текущем source order logger является конкретным и воспроизводимым статическим источником destination record перед failure rollback, если соответствующая ветка `finish()` будет достигнута.

**Evidence boundary:** порядок и отсутствие `clearSlot()` в rollback ветках подтверждены Smali. Runtime reproduction именно этой комбинации (STORE → logger seed → finish failure → orphan destination record) не выполнялась.

### 143.5. Влияние на Hero source

При failure `ContainerItemIdentityTransfer.finish()` возвращает false. Caller переходит в `:store_identity_failed`, отменяет `HeroToCompanionTransferBridge` и не выполняет `Items.i(sourceSlot)`. Физический Hero source item остаётся на месте. Поэтому F-024 относится к возможной orphan destination record, а не к потере физического Hero предмета в этой ветке.

---

## 144. TAKE: временные окна logger seed и границы F-025

### 144.1. Порядок обычного single TAKE

В `e/a/d/e/h.smali` TAKE path:

1. `Lootable.h()` получает source Items.
2. Запускаются `GroundLootPickupBridge.begin`, `CompanionBagTransferBridge.begin` и `ContainerToHeroTransferBridge.begin`.
3. `TAKE_BEGIN` logger — строка 4235.
4. `Character.q(itemId)` добавляет предмет в Hero — строка 4237.
5. `TAKE_DESTINATION_RESULT` logger — строка 4246.
6. `ContainerToHeroTransferBridge.finish(...)` — строка 4250; успешный transfer переносит исходный ItemRecord на Hero.
7. `TAKE_SOURCE_REMOVE_BEGIN` logger — строка 4263.
8. `Lootable.removeItem(sourceSlot)` — строка 4265.
9. `CompanionBagTransferBridge.finish(...)` — строка 4266.
10. `TAKE_SOURCE_REMOVE_DONE` logger — строка 4273.
11. `GroundLootPickupBridge.finish(...)` и `TAKE_TRANSFER_FINISHED` logger.

### 144.2. Какие logger stages могут повторно создать запись

| Stage | Положение относительно identity transfer | Положение относительно физического source removal | Результат для Map/World |
|---|---|---|---|
| `TAKE_BEGIN` | До добавления destination и до finish | Source item ещё на месте | Seed видит существующий source record; при его отсутствии может создать запись до transfer |
| `TAKE_DESTINATION_RESULT` | После физического Hero add, но до `ContainerToHeroTransferBridge.finish` | Source item ещё на месте | Seed обычно видит существующий source record, который затем переносится; сам по себе этот этап не воспроизводит F-025 при корректной исходной записи |
| `TAKE_SOURCE_REMOVE_BEGIN` | После успешного transfer; исходная запись уже покинула source slot | Source item ещё физически на месте | Seed видит занятый source slot без записи и создаёт новый InstanceId. Это F-025 |
| `TAKE_SOURCE_REMOVE_DONE` | После transfer | Физический source item уже удалён | Seed видит пустой slot и не создаёт запись для него |
| `TAKE_TRANSFER_FINISHED` | После transfer и source removal | Source item уже удалён | Seed не создаёт source record для удалённого предмета |

### 144.3. F-025 не ограничен конкретным MapContainer

`MapContainer.h()` и `WorldContainer.h()` оба вызывают соответствующий binding bridge, а оба bridge безусловно вызывают `ContainerIdentitySeed.seed()` после `bindIfNeeded()`.

Поэтому механизм F-025 одинаков для MapContainer и WorldContainer при выполнении одного и того же TAKE ordering. Runtime log, ранее приведённый в §129, подтверждает MapContainer. Отдельного runtime теста WorldContainer по-прежнему нет.

### 144.4. Почему `TAKE_DESTINATION_RESULT` не следует считать ещё одним F-025

В стандартном успешном TAKE исходная запись ещё находится в source slot до `ContainerToHeroTransferBridge.finish()`. Logger seed вызывает `getInstanceId()` для source slot, но получает существующий record, не создавая новый. Затем bridge переносит эту запись в Hero.

Если source record уже отсутствует или не соответствует itemId, это отдельное состояние, связанное с F-003/F-016 и проверкой корректности source owner binding. Нельзя приписывать его обычному F-025 сценарию без runtime evidence.

---

## 145. Открытие, закрытие, refresh, TAKE ALL и Ground Loot: проверка прочих logger stages

### 145.1. WINDOW_OPEN / WINDOW_REFRESH / WINDOW_CLOSE

- `WINDOW_OPEN` вызывается при создании окна, `h.smali:4388`.
- `WINDOW_CLOSE` вызывается при закрытии, `h.smali:7767`.
- `WINDOW_REFRESH` вызывается в начале `l()V`, `h.smali:8915`.

Все три события вызывают `Lootable.h()` через logger. Для MapContainer/WorldContainer они повторяют seed всего занятого non-stackable содержимого.

При обычном стабильном состоянии повторный seed идемпотентен: `getInstanceId()` возвращает существующую запись. Однако если ранее уже возник orphan physical item без ItemRecord, очередной open/refresh может создать новую запись и скрыть отсутствие исходной идентичности. Это не восстанавливает прежний InstanceId и не доказывает корректность предыдущего transfer.

### 145.2. TAKE_ALL_BEGIN / TAKE_ALL_AFTER

- `TAKE_ALL_BEGIN` вызывается до `Lootable.b()` — `h.smali:8590`.
- `TAKE_ALL_AFTER` вызывается после `Lootable.b()` — `h.smali:8607`.

Для MapContainer/WorldContainer `TAKE_ALL_BEGIN` может предварительно seed-ить занятые source slots перед bulk transfer. `TAKE_ALL_AFTER` получает уже обработанный source container; удалённые слоты пусты, оставшиеся предметы сохраняют или получают записи по текущему физическому состоянию.

Для NPCBagLootable getter не использует Map/World seed. Это не устраняет F-026: проблема companion TAKE ALL находится в allowlist `TakeAllIdentityTransfer.beginBulk()` и отсутствии per-item companion bridge, а не в logger.

### 145.3. GROUND_LOOT_CREATED

`GameLevelData.smali:495` вызывает logger после `GroundLootIdentitySeed.onLootBound()` (строка 490). `Loot.h()` возвращает Items без вызова `ContainerIdentitySeed.seed()`.

Поэтому этот logger call не повторяет Map/World seed и не является причиной F-025. Ground Loot seed выполняется отдельным lifecycle helper до logger.

### 145.4. SHOP

`ContainerWindowDebugLog.log()` завершает работу для `Shop` до вызова `Lootable.h()` (`ContainerWindowDebugLog.smali:23–25`). Магазин не участвует в описанном побочном эффекте.

---

## 146. Finding register: уточнения F-024, F-025 и границы F-026

### 146.1. F-024

Сохранить текущий статус: Medium, conditional / runtime pending.

Уточнение механизма:
- `STORE_TO_CONTAINER_ADD_RESULT` вызывается после физического add и до `ContainerItemIdentityTransfer.finish()`.
- Logger вызывает `Lootable.h()` и для MapContainer/WorldContainer повторно запускает seed.
- Seed может создать временную destination ItemRecord.
- Обе rollback ветки `ContainerItemIdentityTransfer.finish()` удаляют физический destination item, но не вызывают `clearSlot()` для соответствующей destination записи.

Новый отдельный finding не открывается: это конкретизация уже зарегистрированного F-024.

### 146.2. F-025

Сохранить статус Medium–High:
- Runtime-confirmed для MapContainer в тестовой сессии, зафиксированной в §129.
- Static-confirmed для одинакового порядка MapContainer и WorldContainer.
- Отдельный runtime тест WorldContainer остаётся pending.

Уточнение callsite: конкретный триггер — `TAKE_SOURCE_REMOVE_BEGIN`, после успешного identity transfer и до `Lootable.removeItem(sourceSlot)`. Другие logger stages не следует смешивать с этим доказанным сценарием.

### 146.3. F-026

Сохранить статус High, static-confirmed; runtime pending.

Logger census не меняет вывод:
- `NPCBagLootable` не вызывает Map/World `ContainerIdentitySeed`;
- `TAKE_ALL_BEGIN` не активирует companion bulk transfer;
- `Items.h()` не запускает `CompanionBagTransferBridge.begin/finish`;
- callbacks не создают destination identity без активного контекста.

### 146.4. Новые findings

В §§142–146 новые независимые findings не открываются. Установлены:
1. точный охват и безусловность getter call внутри logger;
2. дополнительный конкретный механизм возникновения F-024;
3. строгая временная граница F-025;
4. исключение Ground Loot, NPCBagLootable и Shop из F-025.

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Изменения Smali:** нет.  
**APK build/runtime tests:** не выполнялись.


---

## 147. Полный census вызовов `ContainerIdentitySeed.seed()`: Companion seed не вызывается из logger getter

### 147.1. Три прямых callsites

В контрольном архиве найдено ровно три прямых invoke `ContainerIdentitySeed.seed(...)`:

| Файл / строка | Контекст | Owner type |
|---|---|---|
| `NPCBagLootable.smali:33` | Конструктор адаптера `NPCBagLootable` | `COMPANION` |
| `ContainerOwnerBindingBridge.smali:90` | `bindMapContainer()` | `MAP_CONTAINER` |
| `ContainerOwnerBindingBridge.smali:114` | `bindWorldContainer()` | `WORLD_CONTAINER` |

Других прямых вызовов `ContainerIdentitySeed.seed()` в Smali нет.

### 147.2. Companion seed происходит при создании adapter, а не при каждом `Lootable.h()`

`NPCBagLootable.<init>(NPC)`:
1. получает реальную сумку через `NPC.bag()`;
2. связывает её с `ItemOwnerRegistry` как `COMPANION:<spawn_id>`;
3. вызывает `ContainerIdentitySeed.seed(items,"COMPANION",spawn_id)`.

`NPCBagLootable.h()` (`NPCBagLootable.smali:190–199`) только получает `npc.bag()` и возвращает Items. Он не вызывает binding bridge или seed helper.

Единственный прямой caller конструктора в текущем архиве — `GrimoireV5$ExchangeOpener.run()` (`GrimoireV5$ExchangeOpener.smali:53–55`). Следовательно:
- companion bag seed выполняется при создании adapter для открытия окна обмена;
- `ContainerWindowDebugLog.log()` при каждом stage не повторяет companion seed;
- F-025 нельзя распространять на Companion через аналогию с MapContainer/WorldContainer.

Seed при создании adapter может заполнить отсутствующие записи до начала операций окна. Это не заменяет per-item transfer bridge и не устраняет F-026.

### 147.3. MapContainer и WorldContainer

У каждого из этих классов ровно один прямой вызов binding bridge:
- `MapContainer.h()` → `bindMapContainer()`;
- `WorldContainer.h()` → `bindWorldContainer()`.

Их getters используются logger и игровым кодом, поэтому повторное seed происходит при каждом таком обращении. Это подтверждает причину F-025 и дополнительный STORE механизм из §143.

---

## 148. Ground Loot: отдельный seed helper и его lifecycle callers

### 148.1. Это не `ContainerIdentitySeed`

Ground Loot использует отдельный `GroundLootIdentitySeed.onLootBound(Loot)`:
- проходит физические слоты 0–19;
- пропускает пустые и stackable slots;
- вызывает `ItemStatusManager.getInstanceId()` для занятых eligible non-stackable slots.

В отличие от `ContainerIdentitySeed`, этот helper не разрешает owner через OwnerToken и не проверяет ownerType. Его caller должен предварительно связать Loot через `GroundLootBridge.bindLoot()`.

### 148.2. Два прямых callsites

В текущем архиве два прямых вызова `GroundLootIdentitySeed.onLootBound()`:

1. `GameLevelData.a(Loot)` (`GameLevelData.smali:475–497`):
   - добавляет Loot в `loots`;
   - вызывает `GroundLootBridge.bindLoot`;
   - вызывает `TakeAllIdentityTransfer.onGroundLootCreated`;
   - вызывает `DropIdentityDiagnostic.onGroundLootCreated`;
   - затем вызывает `GroundLootIdentitySeed.onLootBound`;
   - после этого пишет `GROUND_LOOT_CREATED` через `ContainerWindowDebugLog`.

   Комментарий непосредственно перед seed фиксирует порядок: fallback identity creation выполняется после pending drop/TAKE transfers.

2. `GroundLootBridge.bindLevel(GameLevelData)` (`GroundLootBridge.smali:61–83`):
   - проходит текущий список `loots`;
   - для каждого объекта вызывает `bindLoot`;
   - затем вызывает `GroundLootIdentitySeed.onLootBound`.

`GroundLootBridge.bindLevel()` вызывается из setter `GameLevelData.a(GameLevelData)` на строке 786.

### 148.3. Повторный Ground Loot seed и F-025

Ground Loot может проходить seed при добавлении нового Loot и при binding всего уровня. Повторный вызов сам по себе не создаёт новый InstanceId для корректной существующей записи: helper использует `getInstanceId()`, который возвращает уже существующую запись при совпадающем itemId.

Главное отличие от F-025:
- `Loot.h()` не вызывает `ContainerOwnerBindingBridge`;
- `GroundLootIdentitySeed` не вызывается из `ContainerWindowDebugLog.log()`;
- `GROUND_LOOT_CREATED` logger вызывается после отдельного seed helper;
- поэтому logger stages не создают повторный Ground Loot seed между transfer finish и source removal.

В текущем проходе не найдено доказательства аналогичного logger-induced Ground Loot orphan record. Ground Loot transfer failure findings F-002/F-003/F-004/F-016 остаются самостоятельными и не объединяются с F-025.

### 148.4. Граница вывода

Повторный seed Ground Loot при level binding и добавлении нового Loot подтверждён статически. Вопрос о том, может ли `GameLevelData.a(GameLevelData)` повторно вызываться в середине активной gameplay-сессии при уже выполняющемся transfer, в этом проходе не подтверждён. Не следует объявлять это дефектом без caller/lifecycle доказательства.

---

## 149. Итог аудита seed call graph после §§142–148

| Механизм | Повторный вызов | Может запускаться из `ContainerWindowDebugLog` | Текущий вывод |
|---|---|---|---|
| `ContainerIdentitySeed` для MAP_CONTAINER | Да, из каждого `MapContainer.h()` | Да | F-025 и STORE/F-024 механизм подтверждены |
| `ContainerIdentitySeed` для WORLD_CONTAINER | Да, из каждого `WorldContainer.h()` | Да | Статически тот же механизм; runtime pending |
| `ContainerIdentitySeed` для COMPANION | При создании `NPCBagLootable` adapter | Нет, `NPCBagLootable.h()` только возвращает bag | Не F-025; F-026 остаётся |
| `GroundLootIdentitySeed` | При добавлении Loot и при binding уровня | Нет | Отдельный lifecycle; logger не является повторным seed trigger |
| Shop | Не участвует | Logger выходит до `h()` | Исключён |

Новых findings в §§147–149 не открывается. Завершён прямой census seed helper callers и установлено, что logger-induced reseed ограничен MapContainer/WorldContainer.

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Изменения Smali:** нет.  
**APK build/runtime tests:** не выполнялись.


---

## 150. F-026: проверка overflow при TAKE ALL из Companion через Player.q() и Ground Loot

### 150.1. `Items.h()` не проверяет результат `Player.q()`

В `Items.h()` (`Items.smali:870–967`) для каждого non-stackable source item выполняется:

1. `TakeAllIdentityTransfer.beginItem(source,slot,itemId)`;
2. `Player.q(itemId)`;
3. результат `Player.q()` не сохраняется и не проверяется;
4. после обработки предмета вызывается `TakeAllIdentityTransfer.finishItem(source,slot,itemId)`;
5. если `finishItem()` вернул true, физический source slot очищается (`Items.smali:943–955`).

Для COMPANION `beginBulk()` не активирует контекст, а `beginItem()` возвращается без активации `itemActive`. Поэтому `finishItem()` идёт в `:finish_untracked`, возвращает true и разрешает очистку source slot независимо от того, куда фактически попал предмет.

### 150.2. Что делает `Player.q(itemId)` при заполненном Hero backpack

`Player.q(I)Z` (`Player.smali:6526–6668`) вызывает `CharacterSheet.a(itemId)` и возвращает результат добавления.

`CharacterSheet.a(I)Z` (`CharacterSheet.smali:2556–2641`):
- пытается добавить itemId в Hero backpack через `Items.a(itemId)`;
- если backpack add неуспешен, вызывает `GameLevel.a(x,y,itemId)` для создания Ground Loot;
- пишет сообщение `inventory full, item was dropped to the ground!`;
- возвращает исходный результат backpack add, то есть false.

Таким образом, при заполненном Hero backpack `Player.q()` возвращает false, хотя предмет физически создаётся в Ground Loot.

### 150.3. Почему companion source всё равно очищается

`Items.h()` игнорирует false от `Player.q()` и затем вызывает `finishItem()`.

Для COMPANION:
- `itemActive == false`;
- `finishItem()` идёт в `:finish_untracked`;
- возвращает true;
- `Items.h()` очищает физический Companion source slot и stackUnits.

Следовательно, даже если Hero backpack заполнен, bulk operation не сохраняет Companion source item. Предмет перемещается в Ground Loot, а не остаётся в сумке спутника.

### 150.4. Почему Ground Loot получает новый InstanceId вместо исходного

При создании Ground Loot `GameLevelData.a(Loot)` выполняет порядок:

1. `GroundLootBridge.bindLoot`;
2. `TakeAllIdentityTransfer.onGroundLootCreated`;
3. `DropIdentityDiagnostic.onGroundLootCreated`;
4. `GroundLootIdentitySeed.onLootBound`.

Поскольку companion `TakeAllIdentityTransfer.itemActive == false`, `onGroundLootCreated()` не захватывает Ground Loot destination slot. Затем `GroundLootIdentitySeed` видит физический non-stackable item без ItemRecord и вызывает `getInstanceId()`, создавая новую запись.

Итог:
- физический предмет остаётся в игре, но уже в Ground Loot;
- новый Ground Loot InstanceId отличается от исходного Companion InstanceId;
- исходный Companion ItemRecord остаётся привязанным к пустому source slot;
- исходная индивидуальная идентичность предмета не сохраняется.

Это та же основная F-026 identity failure, но с другим destination outcome.

### 150.5. Уточнённая матрица результатов F-026

| Состояние Hero backpack | Поведение `Player.q()` | Поведение `Items.h()` для COMPANION | Identity outcome |
|---|---|---|---|
| Есть свободный slot | Добавляет предмет в Hero; возвращает true | `finish_untracked` возвращает true, source очищается | Hero item без исходного InstanceId; Companion source record остаётся orphan |
| Backpack заполнен | Создаёт Ground Loot; возвращает false | Результат игнорируется; `finish_untracked` возвращает true, source очищается | Ground Loot получает новый InstanceId; исходный Companion InstanceId не переносится |
| Некорректный/неизвестный itemId | `Player.q()` может вернуть false до добавления | `finish_untracked` всё равно возвращает true | Отдельное поведение зависит от допустимости такого itemId; не включается в подтверждённый eligible non-stackable сценарий |

### 150.6. Изменение runtime test plan

К уже описанным в §138 тестам обязательно добавить два отдельных сценария:

1. TAKE ALL из Companion при свободном Hero backpack:
   - проверить Hero physical slot;
   - убедиться, что InstanceId совпадает с исходным Companion InstanceId;
   - проверить пустой source slot и отсутствие orphan record.

2. TAKE ALL из Companion при полностью заполненном Hero backpack:
   - проверить, что предмет появился в Ground Loot;
   - проверить InstanceId Ground Loot;
   - сравнить его с исходным Companion InstanceId;
   - проверить пустой Companion source slot и orphan source record.

Ожидаемый текущим Smali результат для обоих сценариев — потеря исходной identity continuity. Во втором сценарии предмет должен оказаться на земле, а не исчезнуть, поскольку `CharacterSheet.a(I)` явно вызывает `GameLevel.a(...)` при неудаче backpack add.

### 150.7. Статус F-026 после проверки overflow

F-026 остаётся High, static-confirmed; runtime pending.

Уточнение: дефект не ограничен добавлением предмета в Hero backpack. При заполненном backpack предмет уходит в Ground Loot, где получает новый InstanceId, поскольку companion bulk transfer context неактивен и `TakeAllIdentityTransfer.onGroundLootCreated()` не захватывает destination.

Это не отдельный finding: оба исхода вызваны одной причиной — `Items.h()` выполняет companion bulk TAKE без активного identity transfer context и без проверки результата `Player.q()`.

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Изменения Smali:** нет.  
**APK build/runtime tests:** не выполнялись.


---

## 151. F-026: исключение влияния stale static context в TakeAllIdentityTransfer

### 151.1. `beginBulk()` всегда сбрасывает предыдущий контекст

`TakeAllIdentityTransfer.beginBulk()` (`TakeAllIdentityTransfer.smali:40–73`) первым действием вызывает `resetAll()` до проверки ownerType.

`resetAll()`:
- вызывает `resetItem()`;
- сбрасывает `itemActive=false`;
- очищает `sourceItems`.

`resetItem()`:
- сбрасывает `itemActive=false`;
- очищает `destinationItems`;
- устанавливает sourceSlot/destinationSlot в -1;
- сбрасывает expectedItemId в 0.

Только после этого `beginBulk()` разрешает owner types MAP_CONTAINER, WORLD_CONTAINER и GROUND_LOOT. Для COMPANION метод выходит через `:bulk_done` с уже очищенным контекстом.

### 151.2. Вывод для F-026

F-026 не зависит от того, остался ли случайно активным `TakeAllIdentityTransfer` после предыдущей операции:
- каждый `Items.h()` начинает с `beginBulk()`;
- `beginBulk()` безусловно сбрасывает старое состояние;
- COMPANION не входит в allowlist;
- новый bulk context для Companion не создаётся.

Следовательно, companion TAKE ALL не может случайно воспользоваться stale `itemActive`/`active` от предшествующего TAKE ALL. Описанный в §§136–150 путь является детерминированным при штатном вызове `Items.h()`.

### 151.3. Статус

Это дополнительное подтверждение F-026, не отдельный finding. Необходимость runtime теста сохраняется для проверки фактического поведения игры и логов, но неопределённости по stale static context в текущем Smali больше нет.

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Изменения Smali:** нет.  
**APK build/runtime tests:** не выполнялись.

---

## 152. `Items` mutator census: reset, purge, normalization and bulk insertion

После завершения анализа TAKE ALL и logger stages проверены остальные публичные методы `Items`, способные менять физическое содержимое или состояние слотов. Цель — найти операции, которые обходят `ItemStatusManager` и не попали в ранее проведённый census `Items.i/j`, `clearSlot`, `moveSlot` и `swapSlots`.

### 152.1. `Items.a()V`: полный сброс backpack arrays

`Items.a()V` (`Items.smali:60–78`) заменяет `itemList` и `stackUnits` новыми массивами длиной 20. Метод сам не вызывает `ItemStatusManager.clearSlot()` или `clearOwner()`.

Единственный прямой caller:
- `Player.y0()` — `Player.smali:7197–7253`, invoke `Items.a()` на строке 7225.

Порядок в `Player.y0()`:
1. связывает текущий Hero backpack с owner `HERO:PLAYER` (`Player.smali:7200–7205`);
2. связывает текущий `CharacterInventory` с тем же owner (`7206–7208`);
3. вызывает `ItemStatusManager.clearOwner(inventory)` (`7209`);
4. создаёт и устанавливает новый `CharacterInventory` (`7211–7217`);
5. вызывает `Items.a()` для Hero backpack (`7219–7225`);
6. добавляет стартовый предмет через `CharacterSheet.a(501)` (`7231–7235`);
7. повторно связывает backpack и новую экипировку через `HeroItemManagerBridge.sync()` (`7245–7250`).

`ItemOwnerRegistry.getOwner(type,id)` строит canonical key `type:id` и возвращает общий `OwnerToken` из `owners` map (`ItemOwnerRegistry.smali:27–68`). Оба объекта в `Player.y0()` связаны с одинаковым `HERO:PLAYER` token. `ItemStatusManager.clearOwner(Object)` сначала вызывает `ItemOwnerRegistry.resolveOwner()` и затем удаляет весь набор записей этого OwnerToken из `ItemStatusManager.owners` (`ItemStatusManager.smali:342–356`).

Следовательно, вызов `clearOwner(inventory)` очищает общий набор записей `HERO:PLAYER`, включая записи backpack, до физического сброса массива. `Items.a()` не оставляет старые backpack records в штатной цепочке `Player.y0()`.

**Вывод:** прямой `Items.a()` без собственной очистки ItemManager является безопасным в единственном подтверждённом caller path. Нового finding нет.

### 152.2. `Items.ekPurge()V`: удаление некорректных item IDs

`Items.ekPurge()` (`Items.smali:644–703`):
- нормализует внутреннее состояние;
- связывает `Items` как `HERO:PLAYER`;
- проходит backpack slots 0–19;
- для каждого занятого slot проверяет `Rules.c(itemId)`;
- если `Rules.c()` возвращает null, вызывает `ItemStatusManager.clearSlot(items,slot)`;
- затем обнуляет `itemList[slot]` и `stackUnits[slot]`.

Единственный прямой caller — `GrimoireGearV5` (`GrimoireGearV5.smali:9250`).

Очистка записи выполняется до физического удаления, а owner binding установлен непосредственно в helper. Этот путь не оставляет ItemRecord для удалённого некорректного предмета.

**Вывод:** корректный targeted cleanup; нового finding нет.

### 152.3. `Items.c()V`: нормализация stackUnits

`Items.c()V` (`Items.smali:445–490`) проходит 20 слотов:
- для пустого item slot устанавливает `stackUnits=0`;
- для занятого slot с `stackUnits=0` устанавливает `stackUnits=1`;
- не меняет `itemList`, не перемещает физические предметы и не меняет owner/slot ItemRecords.

Прямые callsites:
- `Loot.smali:140`;
- `Loot.smali:180`;
- `GrimoireExchangeV5.smali:452`;
- `e/a/d/e/h.smali:4406`;
- собственный вызов из конструктора `Items` (`Items.smali:52`).

Метод не является identity transfer и не создаёт самостоятельного пути потери InstanceId. Для пустого слота он лишь исправляет stackUnits.

**Вывод:** не является дефектом ItemManager.

### 152.4. `Items.a(ArrayList)Z`: bulk insertion в новый Ground Loot

`Items.a(ArrayList)` (`Items.smali:219–325`) добавляет список item IDs в физический `Items`:
- для stackable предметов увеличивает количество в существующем slot;
- для нового предмета записывает itemId в свободный slot и устанавливает количество 1;
- не создаёт ItemRecord непосредственно.

Единственный прямой caller — `Loot.<init>(IILjava/util/ArrayList;I)` (`Loot.smali:144–183`, invoke на строке 176). Единственный caller этого конструктора — `GameLevel.a(IILjava/util/ArrayList;I)` (`GameLevel.smali:389–407`), который сразу передаёт новый Loot в `GameLevelData.a(Loot)`.

`GameLevelData.a(Loot)` выполняет `GroundLootBridge.bindLoot()` и `GroundLootIdentitySeed.onLootBound()` после добавления Loot в level data (§148). Seed helper создаёт InstanceId для eligible non-stackable предметов в созданных физических слотах.

**Вывод:** bulk insertion в Ground Loot имеет последующий identity seed в единственной установленной цепочке. Новый finding не открывается.

---

## 153. `GameData.E()V`: массовое удаление quest shard items

### 153.1. Точная операция

`GameData.E()V` (`GameData.smali:467–590`) содержит массовое удаление двух item IDs:
- `0xa28` (2600);
- `0xa29` (2601).

Метод проходит:
1. все `worldContainers`, удаляя предметы каждого ID через `WorldContainer.a(I)`;
2. Hero backpack, удаляя оба ID через `Items.i(I)`;
3. `lostBackpack`, удаляя оба ID через `Items.i(I)`;
4. устанавливает `shardsCompleted=true`.

Единственный прямой caller — `ScriptedAction.smali:1197–1204`.

### 153.2. Связь с ItemManager

Оба ID входят в список явно исключённых ItemManager IDs, ранее проверенный в F-021 (§84 и последующие уточнения). Для них `ItemStatusManager` не создаёт и не восстанавливает ItemRecords.

Поэтому отсутствие `clearSlot()` вокруг `Items.i()` в этом конкретном quest cleanup не приводит к orphan ItemRecord для этих ID. Метод также не затрагивает произвольные предметы других ID.

**Вывод:** подтверждённый массовый cleanup ограничен исключёнными ID 2600 и 2601. F-021 остаётся закрытым; нового finding нет.

---

## 154. Прямые обращения к внутренним массивам `Items`

Проведён полный census ссылок на поля:
- `Items.itemList:[I`;
- `Items.stackUnits:[I`.

В текущем архиве все чтения и записи этих полей находятся внутри `Items.smali`. Внешние классы не изменяют физические массивы напрямую.

Для `itemList` найдено 6 обращений, все внутри `Items.smali`:
- две инициализации/сброса массива;
- внутреннее чтение/запись;
- реализация `swapSlots()` и `moveSlot()`.

Для `stackUnits` найдено 25 обращений, все внутри `Items.smali`; внешних прямых обращений нет.

Это закрывает риск неучтённого прямого изменения `Items.itemList`/`stackUnits` из стороннего класса в контрольном архиве. Физические изменения проходят через методы `Items`, чьи callsites и identity hooks проверяются отдельно.

---

## 155. Перемещение слотов через низкоуровневые методы `Items`

### 155.1. `Items.b(II)V`

Два прямых callsites в `e/a/d/e/i.smali`:
- строка 131 — перенос предмета из Lootable в Hero backpack;
- строка 234 — перенос предмета внутри Lootable.

Оба callsites сразу после физического `Items.b(source,destination)` вызывают `ItemStatusManager.moveSlot(items,source,destination)` (строки 133 и 236 соответственно).

### 155.2. `Items.c(II)V`

Пять прямых callsites:
- `CharacterInventory.smali:359`;
- `GrimoireCompanionGearV5.smali:2070`;
- `GrimoireExchangeV5.smali:451`;
- `GrimoireGearV5.smali:10859`;
- `GrimoireGearV5.smali:10871`.

Эти пути относятся к записи itemId в слот/обновлению физического slot state; они уже входят в ранее проверенные gear/exchange paths. В данном проходе отдельного массового переноса, который меняет slot owner без соответствующего bridge, не установлено.

### 155.3. `Items.swapSlots(II)V` и `Items.moveSlot(II)V`

Прямые callers:
- `swapSlots`: `GrimoireCompanionGearV5.smali:2250`;
- `moveSlot`: `GrimoireGearV5.smali:9531, 9557, 9562, 9567`.

Вызовы входят в существующие companion/hero gear flows и сопровождаются ItemStatusManager slot movement hooks, уже рассмотренными в предыдущих разделах. Нового независимого пути потери InstanceId не выявлено.

---

## 156. Сводный результат полного `Items` mutator census

| Метод | Прямые caller paths | Identity handling | Результат |
|---|---|---|---|
| `Items.a()V` | `Player.y0()` | Общий HERO owner очищается до reset | Без finding |
| `Items.ekPurge()` | `GrimoireGearV5` | `clearSlot` до физического purge | Без finding |
| `Items.c()V` | Loot / UI / constructor | Только stackUnits normalization | Не identity mutation |
| `Items.a(ArrayList)` | Loot constructor → GameLevelData | Последующий Ground Loot seed | Без finding |
| `Items.i(I)V` | 12 callers | Разобран в §123; quest shard IDs исключены | Нового finding нет |
| `Items.j(I)V` | 23 callers | Разобран в §123 | Нового finding нет |
| `Items.h()V` | Lootable implementations | Разобран в §§136–151; F-026 | Existing finding |
| `Items.b(II)V` | 2 callers | `ItemStatusManager.moveSlot` после физического move | Без finding |
| `Items.c(II)V` | 5 callers | UI/gear/exchange slot writes | Без нового finding |
| `Items.swapSlots(II)V` | 1 caller | Slot identity movement hook | Без finding |
| `Items.moveSlot(II)V` | 4 callers | Slot identity movement hook | Без finding |
| `Items.ekPurge()V` | 1 caller | Slot record cleared | Без finding |

### 156.1. Общий вывод

В текущем Smali не найден дополнительный bulk mutator, который:
- меняет `Items.itemList` вне `Items.smali`;
- очищает допустимый non-stackable предмет без ItemManager cleanup;
- добавляет eligible non-stackable предмет в новый Ground Loot без последующего seed;
- выполняет массовое перемещение слотов без обнаруженного identity hook.

Это не закрывает уже зарегистрированные F-014, F-015, F-016, F-024, F-025 и F-026. Это лишь означает, что отдельного нового finding по остальным публичным mutator methods `Items` в данном проходе не установлено.

---

## 157. Finding register и контроль версии после §§152–156

Новые findings: **не открыты**.

Существующие статусы без изменения:
- F-014 — Companion → Hero single TAKE failure path;
- F-015 — Hero → Companion STORE failure path;
- F-016 — reverse audit / orphan records;
- F-024 — destination record при STORE rollback;
- F-025 — повторный Map/World seed из logger getter;
- F-026 — Companion TAKE ALL без активного identity transfer context.

Проверенные отрицательные результаты:
1. `Player.y0()` очищает общий `HERO:PLAYER` owner token до физического reset backpack, поэтому `Items.a()` не оставляет прежние records.
2. `Items.ekPurge()` очищает ItemRecord до физического удаления некорректного itemId.
3. `Items.a(ArrayList)` имеет единственную цепочку в Ground Loot с последующим `GroundLootIdentitySeed`.
4. `GameData.E()` удаляет только исключённые ItemManager IDs 2600/2601.
5. Внешних прямых обращений к `Items.itemList` и `Items.stackUnits` не найдено.
6. Два callsites `Items.b(II)` сопровождают физическое перемещение `ItemStatusManager.moveSlot`.

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Изменения Smali:** нет.  
**APK build/runtime tests:** не выполнялись.

---

## 158. Owner lifecycle census: `clearOwner`, `unbindItems`, `clearOwnerType`, `resetForNewGame`

После census физических mutators отдельно проверены все прямые callsites owner-registry lifecycle methods.

### 158.1. Прямые callsites

В текущем архиве:
- `ItemStatusManager.clearOwner(Object)`: 4 invokes. Один в `Player.y0()`, три внутри `ItemOwnerRegistry`.
- `ItemOwnerRegistry.clearOwner(type,id)`: 2 invokes, оба в `LostInventoryIdentityBridge.onLoseBegin()`.
- `ItemOwnerRegistry.unbindItems(items,type,id)`: 3 invokes. Один в `GroundLootBridge.onLootDestroyed()`, два в `LostInventoryIdentityBridge.finishRecover()`.
- `ItemOwnerRegistry.clearOwnerType(type)`: один invoke в `GroundLootBridge.resetAll()`.
- `ItemOwnerRegistry.resetForNewGame()`: один invoke в `GameData.a(PlayerCreation;I)V`, рядом с `ItemStatusManager.resetForNewGame()`.

Других прямых callers этих lifecycle methods в контрольном Smali не найдено.

### 158.2. `clearOwner(type,id)` и старые `itemsOwners` mappings

`ItemOwnerRegistry.clearOwner(type,id)` (`ItemOwnerRegistry.smali:111–152`):1. строит canonical key `type:id`;
2. получает текущий OwnerToken из `owners`;
3. вызывает `ItemStatusManager.clearOwner(token)`;
4. удаляет key из `owners`.

Метод не удаляет старые `itemsOwners` WeakHashMap entries, которые могут ссылаться на прежний OwnerToken.

Оба реальных вызова находятся в `LostInventoryIdentityBridge.onLoseBegin()`:
- `LOST_BACKPACK:PLAYER`;
- `LOST_EQUIPMENT:PLAYER`.

Проверен полный caller order:
1. `Player.F0()` вызывает `onLoseBegin()` (`Player.smali:1200–1204`);
2. оригинальный метод создаёт новый `Items` и заменяет `GameData.lostBackpack` (`1211–1216`);
3. `onLoseBackpackReady()` вызывает `bindFreshLostItems()` для нового объекта (`LostInventoryIdentityBridge.smali:104–112`);
4. позже `Player.F0()` создаёт и устанавливает новый `lostEquipment` (`Player.smali:1269–1284`);
5. `onLoseEquipmentReady()` связывает новый объект с новым owner token (`LostInventoryIdentityBridge.smali:114–122`).

Старые `Items` objects заменяются в `GameData`; новые объекты получают новые canonical OwnerTokens. Старые WeakHashMap entries остаются только пока существует сильная ссылка на старый объект, а сам старый token уже очищен и удалён из `owners`.

**Вывод:** в установленной цепочке LoseInventory оставшиеся старые WeakHashMap entries не создают активного конфликта с новой LOST generation. Это потенциально сохраняемые ссылки на старые объекты, но отдельный функциональный defect не подтверждён. Новый finding не открывается.

### 158.3. `unbindItems()` и shared-token protection

`ItemOwnerRegistry.unbindItems(items,type,id)` (`ItemOwnerRegistry.smali:174–226`):
- проверяет, что точный объект привязан к ожидаемому owner type/id;
- удаляет mapping только для переданного объекта;
- проверяет `itemsOwners.containsValue(ownerToken)`;
- если другой объект всё ещё использует тот же token, оставляет canonical owner и ItemRecords;
- если других объектов нет, очищает ItemStatusManager records и удаляет canonical key из `owners`.

Таким образом, очистка записей не происходит, пока существует другой live `Items` object, привязанный к тому же OwnerToken.

Прямые callers:

1. `GroundLootBridge.onLootDestroyed()` (`GroundLootBridge.smali:85–99`) — получает `Loot.h()` и отвязывает `GROUND_LOOT:<ownerId>`.
2. `LostInventoryIdentityBridge.finishRecover()` — отвязывает `LOST_BACKPACK:PLAYER` или `LOST_EQUIPMENT:PLAYER`, только если `reconcileLostItems()` не обнаружил ни одного точного non-stackable ItemRecord в исходном объекте (`LostInventoryIdentityBridge.smali:657–699`).

Оба пути используют точный физический объект, а не поиск по itemId или приблизительному owner key.

### 158.4. `clearOwnerType()` и `resetForNewGame()`

`clearOwnerType(type)` (`ItemOwnerRegistry.smali:228–293`):
- проходит canonical owners;
- для каждого OwnerToken заданного типа очищает ItemStatusManager records и удаляет owner key;
- отдельным проходом удаляет все `itemsOwners` entries, чьи OwnerToken имеют этот owner type.

Единственный caller — `GroundLootBridge.resetAll()`, который передаёт `GROUND_LOOT`.

`resetForNewGame()` (`ItemOwnerRegistry.smali:154–171`) очищает обе registry maps: `owners` и `itemsOwners`. Его единственный caller — `GameData.a(PlayerCreation;I)V`, где непосредственно перед ним вызывается `ItemStatusManager.resetForNewGame()`.

**Вывод:** bulk teardown paths синхронно очищают и записи ItemManager, и registry mappings. В текущих callers не обнаружено частичного reset, который оставляет активные записи под новым owner token.

---

## 159. Ground Loot destruction: порядок физического destroy и owner unbind

### 159.1. `Loot.l()V`

`Loot.l()` (`Loot.smali:532–540`) только устанавливает `GameObject.destroy = true`. Он не очищает `Items.itemList` и не изменяет ItemRecords.

### 159.2. GameLevelData cleanup

`GameLevelData` проходит список Loot объектов (`GameLevelData.smali:1286–1326`). Для каждого объекта с `destroy == true` порядок следующий:
1. `GroundLootBridge.onLootDestroyed(loot)` (`1314`);
2. получение GameObject ID;
3. удаление объекта из level data;
4. удаление текущего элемента из списка.

`onLootDestroyed()` вызывает `Loot.h()` и `ItemOwnerRegistry.unbindItems()` для точного `GROUND_LOOT` owner. В отличие от `MapContainer.h()` и `WorldContainer.h()`, `Loot.h()` не запускает `ContainerIdentitySeed`; повторного seed в этом teardown path нет.

Физический Loot object уже помечен на удаление, и затем удаляется из списка уровня. Очистка его ItemRecords выполняется до удаления ссылки из level data.

**Вывод:** в проверенной destruction chain нет подтверждённого окна повторного seed или переноса предмета после очистки owner. F-025 не распространяется на Ground Loot.

---

## 160. RecoverInventory: capture, transfer и завершение старой LOST generation

`Player.J0()` (`Player.smali:1637–1829`) начинает восстановление вызовом `LostInventoryIdentityBridge.beginRecover()`.

`beginRecover()` (`LostInventoryIdentityBridge.smali:468–506`):
- сохраняет точные ссылки на старые `lostBackpack` и `lostEquipment`;
- привязывает оба объекта к `LOST_BACKPACK:PLAYER` и `LOST_EQUIPMENT:PLAYER`;
- привязывает Hero backpack к `HERO:PLAYER`.

Далее оригинальная операция перебирает 20 backpack slots и equipment slots, вызывая identity-aware `recoverAdd()` и `recoverOverflow()` вместо простого копирования itemId. После завершения физических операций:
1. `Player.J0()` создаёт новые пустые `lostBackpack` и `lostEquipment` (`1810–1824`);
2. вызывает `LostInventoryIdentityBridge.finishRecover()` (`1826`);
3. `finishRecover()` сверяет захваченные старые LOST objects через `reconcileLostItems()`;
4. если объект содержит хотя бы один точный non-stackable ItemRecord в исходном физическом slot, он возвращается в GameData;
5. если подходящих записей не осталось, объект отвязывается через `unbindItems()`.

`reconcileLostItems()` проходит слоты 0–19 и проверяет совпадение физического itemId с ItemRecord; несоответствующие остатки удаляются из старого объекта, а ItemRecord очищается. Этот путь предотвращает сохранение старого LOST объекта только из-за наличия в нём stackable или уже перемещённых предметов.

**Вывод:** RecoverInventory использует двухфазную схему: захват исходных объектов до физического переноса и reconciliation после переноса. В статическом коде не найдено неучтённого owner reset между transfer и reconcile. Отдельного finding нет.

---

## 161. Повторная проверка owner lifecycle против открытых findings

| Finding | Проверенная связь | Результат этого прохода |
|---|---|---|
| F-014 | Companion → Hero failure | Не затрагивает owner teardown; остаётся открытым |
| F-015 | Hero → Companion failure | Не затрагивает owner teardown; остаётся открытым |
| F-016 | orphan ItemRecords / reverse audit | Lifecycle teardown очищает записи по owner, но не заменяет reverse audit для активных owners |
| F-017 | Ground Loot seed до restore | Не затрагивается |
| F-022 | duplicate `alchemy_chest` owner key | `clearOwner`/`unbindItems` не устраняют collision при одновременном использовании одного key |
| F-024 | STORE rollback destination record | Не затрагивается |
| F-025 | Map/World getter reseed | Ground Loot destruction getter не повторяет этот механизм |
| F-026 | Companion TAKE ALL | Не затрагивается |

Новых findings не открыто. В частности, отсутствие удаления старых WeakHashMap entries в `clearOwner(type,id)` зарегистрировано как поведение с ограниченной областью: текущие два callers немедленно заменяют LOST Items objects. До runtime evidence или обнаружения другого caller это не классифицируется как дефект.

---

## 162. Итог owner lifecycle audit

Проверены все прямые callers:
- `clearOwner(type,id)`;
- `unbindItems(items,type,id)`;
- `clearOwnerType(type)`;
- `resetForNewGame()`.

Подтверждено:
1. `clearOwner(type,id)` используется только для начала новой LOST generation, перед созданием новых LOST Items objects.
2. `unbindItems()` защищает shared OwnerToken, пока хотя бы один другой Items object остаётся привязанным.
3. `clearOwnerType("GROUND_LOOT")` очищает canonical owners и все object mappings данного типа.
4. New Game reset очищает ItemStatusManager и обе registry maps.
5. Ground Loot destruction не вызывает повторный seed через `Loot.h()`.
6. RecoverInventory сохраняет точные исходные LOST objects и делает reconciliation после физического переноса.

Новые findings: **0**.

---

## 163. Контрольная версия после §§158–162

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–163.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Открытые findings остаются F-014, F-015, F-016, F-017, F-018, F-019, F-022, F-024, F-025 и F-026; статусы и описания не изменены этим проходом.

---

## 164. ItemOwnerMigration: complete algorithm and call graph

`ItemOwnerMigration.migrate(legacyOwner,canonicalOwner)` имеет единственный прямой caller: `ItemOwnerRegistry.bindItems()` (`ItemOwnerRegistry.smali:71–91`, invoke на строке 83). Поэтому migration выполняется при каждой первой или повторной привязке конкретного Items object к canonical owner token.

Перед migration `bindItems()`:
1. вызывает `ItemManagerVerifyDiagnostic.probe(items)`;
2. получает canonical OwnerToken через `getOwner(type,id)`;
3. вызывает `ItemOwnerMigration.migrate(items,token)`;
4. записывает `itemsOwners[items] = token`.

### 164.1. Legacy map отсутствует

`migrate()` читает `ItemStatusManager.owners[legacyOwner]`. Если map отсутствует, метод завершает работу без изменений.

### 164.2. Canonical map отсутствует

Если legacy map существует, а canonical map отсутствует:
- та же HashMap переносится под canonical OwnerToken;
- legacy object key удаляется;
- содержимое map и InstanceIds сохраняются без копирования и без пересоздания ItemRecords.

### 164.3. Обе maps существуют

Если обе maps существуют:
- перебираются все legacy entries;
- если slot key отсутствует в canonical map, legacy ItemRecord переносится в canonical map;
- если slot key уже занят, legacy record не переносится, canonical record остаётся;
- конфликтующие записи логируются как `MIGRATE_CONFLICT_LEGACY` и `MIGRATE_CONFLICT_CANONICAL`;
- после прохода legacy map удаляется целиком.

Алгоритм не сравнивает `ItemRecord.itemId` с физическим `Items.itemList[slot]`. Он также не сверяет InstanceId с физическим экземпляром: перенос основан на owner/slot key и наличии canonical записи.

---

## 165. Migration diagnostics: проверка побочных эффектов

`ItemOwnerMigrationDiagnostic.dump(stage,owner)` (`ItemOwnerMigrationDiagnostic.smali`):
- читает `ItemStatusManager.owners` напрямую;
- перебирает HashMap entries;
- передаёт существующие ItemRecords в `ItemStatusDebugLog.logRecordObject`;
- не вызывает `Items.h()`, `getInstanceId()`, `getRecord(create=true)`, `seed()` или физические mutators.

`ItemManagerVerifyDiagnostic.probe(items)` вызывается до migration только один раз за процесс. Он использует reflection для проверки классов ItemManager и записывает результат в debug log; inventory slots и ItemRecords не меняет.

**Вывод:** в отличие от F-025, migration diagnostics не создают ItemRecords и не вызывают side-effecting container getters. Нового диагностического reseed path не обнаружено.

---

## 166. Migration conflict: уточнение F-010 и связь с orphan records

F-010 остаётся подтверждённым условным конфликтом:
- canonical slot record имеет безусловный приоритет над legacy record;
- миграция не проверяет, какой из двух records соответствует физическому предмету;
- legacy record отбрасывается после логирования.

Сценарий требует одновременного существования двух maps с одинаковым slot key. Если canonical record stale, а legacy record соответствует физическому экземпляру, migration может сохранить неправильный InstanceId. Текущий Smali не выполняет физическую reconciliation до выбора победителя.

Это не новый finding: механизм и условие уже зарегистрированы в F-010. Runtime conflict не воспроизведён в текущем аудите.

Связь с F-016:
- migration может переносить legacy entries, не проверяя физическое содержимое соответствующего slot;
- поэтому migration сама по себе не исправляет orphan records;
- reverse audit по активным owners по-прежнему отсутствует.

Связь с F-011:
- `getRecordIfExists()` не создаёт новую запись и оставляет несовпадающую по itemId запись на месте;
- при последующем create-enabled `getRecord()` несовпадающая запись заменяется новой записью;
- это отдельный lifecycle от owner migration, но оба механизма могут встретиться в одной цепочке bind → getRecord.

---

## 167. Migration audit: итог

Подтверждено:
1. `ItemOwnerMigration.migrate()` вызывается только из `ItemOwnerRegistry.bindItems()`.
2. Если canonical map отсутствует, legacy map переносится целиком.
3. Если canonical map существует, свободные slots мигрируются, конфликты выигрывает canonical map.
4. Migration не проверяет физические слоты и itemId.
5. Migration diagnostics read-only и не вызывают side-effecting getters.
6. Verify diagnostic не меняет inventory или ItemRecords.
7. F-010 и F-016 остаются актуальными; новых независимых findings не открыто.

---

## 168. Контрольная версия после §§164–167

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–168.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-010, F-011 и F-016 уточнены ссылками на migration path, без изменения severity/status.

---

## 169. Полный census прямых `Lootable.h()` вызовов

Для проверки, не ограничивается ли F-025 диагностическим логгером только в уже найденном callsite, выполнен полный поиск вызовов интерфейсного метода:

`Lootable.h()Lnet/fdgames/GameEntities/Helpers/Items;`

Найдено 8 прямых invokes:
- `e/a/d/e/h.smali`: строки 1680, 4197, 4220, 4402, 9803;
- `e/a/d/e/i.smali`: строки 198, 226;
- `ContainerWindowDebugLog.smali`: строка 157.

Других прямых интерфейсных invokes в контрольном архиве нет.

---

## 170. Классификация UI getter calls по времени относительно физических операций

### 170.1. STORE: `e/a/d/e/h.smali:1680`

Метод `a(I)V`:
1. получает `Items` через `Lootable.h()` (`1680`);
2. вызывает `HeroToCompanionTransferBridge.begin()` (`1685`);
3. вызывает `ContainerItemIdentityTransfer.begin()` (`1686`);
4. физически добавляет предмет через `Lootable.b(I)` (`1688`);
5. вызывает `ContainerWindowDebugLog.log("STORE_TO_CONTAINER_ADD_RESULT",...)` (`1696`);
6. после проверки результата продолжает transfer/rollback.

Первый getter происходит до физического добавления и до начала transfer. Сам по себе он не создаёт destination record после физического добавления. Повторный getter в `ContainerWindowDebugLog.log()` после `Lootable.b(I)` остаётся источником уже зарегистрированного F-024.

### 170.2. TAKE: `e/a/d/e/h.smali:4197` и `4220`

Оба getter calls находятся в `CharacterWindow.a()`:
- `4197`: чтение количества stackable item до начала TAKE;
- `4220`: получение source `Items` непосредственно перед `GroundLootPickupBridge.begin`, `CompanionBagTransferBridge.begin` и `ContainerToHeroTransferBridge.begin` (`4223–4226`).

Оба getter calls происходят до destination insertion и до переноса ItemRecord. Они выполняют initial bind/seed, но не создают запись после identity transfer.

### 170.3. WINDOW_OPEN: `e/a/d/e/h.smali:4402`

Метод `a(ILootable,Character)`:
1. сохраняет Lootable в static field;
2. вызывает `ContainerWindowDebugLog.log("WINDOW_OPEN",...)` (`4388`);
3. для WorldContainer вызывает отдельный `WorldContainerDebugLog.log()` (`4397`);
4. вызывает `Lootable.h()` (`4402`);
5. нормализует stackUnits через `Items.c()` (`4406`).

Это стадия открытия окна, до пользовательского TAKE/STORE. Повторный seed здесь является частью binding/initialization поведения контейнера.

### 170.4. WINDOW_REFRESH: `e/a/d/e/h.smali:9803`

Метод `l()` обновляет ячейки контейнера. В цикле по slot index вызывает `Lootable.h()` и затем читает `Items.e(slot).units`.

Для MapContainer/WorldContainer это повторно проходит через getter и seed helper. Но в обычном refresh:
- физические source slots уже находятся в стабильном состоянии;
- если slot пуст, seed не создаёт ItemRecord для пустого физического slot;
- если slot содержит предмет с корректной записью, InstanceId сохраняется.

Этот refresh не создаёт отдельного подтверждённого временного окна между identity transfer и source removal. Он может обнаружить уже существующие orphan records, но сам по себе не очищает их; это относится к F-016.

### 170.5. Drag/drop: `e/a/d/e/i.smali:198` и `226`

Оба вызова находятся в `touchDown()`:
- `198`: чтение количества предмета до проверки операции;
- `226`: получение source Items перед физическим `Items.b(source,destination)` (`234`) и `ItemStatusManager.moveSlot()` (`236`).

Getter выполняется до slot movement, поэтому seed при необходимости создаёт исходную запись до перемещения. Дальше физическое движение сопровождается identity move hook.

**Вывод по UI getter calls:** ни один из шести обычных UI callsites не создаёт нового подтверждённого seed window после переноса InstanceId и до удаления source. F-025 остаётся локализованным в диагностическом вызове на `TAKE_SOURCE_REMOVE_BEGIN`; F-024 — в диагностическом вызове на `STORE_TO_CONTAINER_ADD_RESULT`.

---

## 171. Остальные diagnostic/trace helpers: side-effect census

Проверены все классы в `net/fdgames/mod`, чьи имена содержат `Debug`, `Diagnostic` или `Trace`.

### 171.1. Read-only ItemRecord diagnostics

- `WorldContainerDebugLog` использует `ItemStatusManager.getInstanceIdIfExists()`, не создаёт записи.
- `DropIdentityDiagnostic` использует `getInstanceIdIfExists()`; его вызов `Loot.h()` безопасен, поскольку `Loot.h()` не запускает `ContainerIdentitySeed`.
- `ItemManagerFlowDebug` использует `getInstanceIdIfExists()`.
- `LostInventoryIdentityTrace` использует `getRecordAtSlot()`, который читает существующую запись.
- `ItemOwnerMigrationDiagnostic` напрямую читает `ItemStatusManager.owners` и перебирает существующие записи.
- `ItemManagerVerifyDiagnostic` использует reflection для проверки классов и пишет результат в лог, не меняя физические слоты или ItemRecords.

### 171.2. Diagnostic path с side-effecting getter

Единственный найденный diagnostic helper, который вызывает интерфейсный `Lootable.h()`, — `ContainerWindowDebugLog.log()`.

Именно этот getter приводит к:
- `MapContainer.h()` → `ContainerOwnerBindingBridge.bindMapContainer()` → `ContainerIdentitySeed.seed()`;
- `WorldContainer.h()` → `ContainerOwnerBindingBridge.bindWorldContainer()` → `ContainerIdentitySeed.seed()`.

Это подтверждает источник F-024/F-025. Других диагностических вызовов, способных запускать тот же seed path, не обнаружено.

---

## 172. Уточнение F-024/F-025 после полного getter census

### F-024 — STORE rollback

`STORE_TO_CONTAINER_ADD_RESULT` вызывается после успешного физического `Lootable.b(I)`, но до завершения `ContainerItemIdentityTransfer.finish()`. В этот момент диагностический логгер вызывает `Lootable.h()`; Map/World getter запускает seed и может создать destination ItemRecord. При неудачной transfer/rollback ветке физический destination item удаляется, но запись не очищается. Механизм остаётся условным относительно failure path и сохраняет текущий статус F-024.

### F-025 — TAKE source removal

`TAKE_SOURCE_REMOVE_BEGIN` вызывается после успешного `ContainerToHeroTransferBridge.finish()` и до `Lootable.removeItem(sourceSlot)`. В этот момент source ItemRecord уже перемещён к Hero, но физический предмет ещё присутствует в source slot. Диагностический getter запускает seed и создаёт новый source InstanceId; последующий `removeItem()` физически удаляет предмет, не очищая эту новую запись. Механизм подтверждён предыдущим runtime log для MapContainer.

### Итог

- Обычные UI getter calls классифицированы как pre-mutation или stable refresh.
- Diagnostic logger остаётся единственным подтверждённым источником повторного seed в критических STORE/TAKE временных окнах.
- Ground Loot getter path не использует `ContainerIdentitySeed`.
- Новых findings не открыто.
- F-024/F-025 остаются открытыми; severity/status не изменены.

---

## 173. Контрольная версия после §§169–172

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–173.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-024 и F-025 уточнены полным census getter calls; остальные findings без изменения.

---

## 174. ContainerIdentitySeed: idempotence and mismatch semantics

`ContainerIdentitySeed.seed(items,ownerType,ownerId)` (`ContainerIdentitySeed.smali:13–63`) performs:
1. resolve Items object to an OwnerToken;
2. verify exact ownerType and ownerId;
3. iterate slots 0–19;
4. skip empty slots;
5. skip stackable itemIds;
6. call `ItemStatusManager.getInstanceId(items,slot,itemId)` for each eligible non-stackable.

The helper is idempotent only when a same-itemId ItemRecord already exists. `getInstanceId()` returns the existing InstanceId for a matching record; if the slot has no record or has a record whose itemId differs, the create-enabled path can create/replace the record.

`ContainerOwnerBindingBridge.bindMapContainer()` and `bindWorldContainer()` call `bindIfNeeded()` and then call `ContainerIdentitySeed.seed()` unconditionally. `bindIfNeeded()` returning early for an already-correct owner does not suppress the seed call.

Therefore:
- repeated getters are cheap only in terms of identity correctness when all records already match;
- a missing record for a still-occupied physical slot gets a new InstanceId;
- a mismatched record may be replaced;
- an empty physical slot is skipped, and its stale ItemRecord is not cleared.

This confirms the mechanisms already tracked by F-016, F-025 and F-011; no new finding is opened.

---

## 175. ContainerItemIdentityTransfer.finish(): destination seed record on STORE

The exact finish algorithm was re-read against the `STORE_TO_CONTAINER_ADD_RESULT` logger call.

After validating the physical source and destination slots and owner binding, `ContainerItemIdentityTransfer.finish()` (`ContainerItemIdentityTransfer.smali:141–217`) explicitly calls:

`ItemStatusManager.clearSlot(destinationItems,destinationSlot)` at line 170,

before `transferSlotIfMatches()` at line 172.

This is deliberate: the destination slot was physically empty when reserved by `begin()`, so any record now present there is considered stale or created by the intervening container getter seed. On the normal success path, the helper clears that destination record and transfers the source ItemRecord into the reserved slot.

If `transferSlotIfMatches()` fails after this clear, the `finish_transfer_failed` branch physically removes the reserved destination item; the seed-created destination record has already been cleared.

### 175.1. Narrow scope of F-024

F-024 does **not** apply to every STORE operation merely because `STORE_TO_CONTAINER_ADD_RESULT` triggers seed. The normal validated path clears the destination record before transferring the source identity.

The remaining defect is specifically the `finish_fail` validation branch (`194–212`):
- validation can fail before line 170;
- if destination physical slot still contains the reserved item, `finish_fail` removes it with `Items.j(destinationSlot)` (`205`);
- this branch does not call `ItemStatusManager.clearSlot(destinationItems,destinationSlot)`.

If the logger has already seeded a destination ItemRecord at that slot, the physical item is rolled back but that record remains. This preserves the conditional nature of F-024 and explains why it is not a universal STORE failure.

---

## 176. Container TAKE ordering rechecked against `ContainerIdentitySeed`

The TAKE path in `CharacterWindow.a()` has this exact order:
1. source `Lootable.h()` before bridge begin;
2. `ContainerToHeroTransferBridge.begin()`;
3. physical Hero destination insertion;
4. `ContainerToHeroTransferBridge.finish()` transfers the source ItemRecord to Hero and clears source slot record;
5. `ContainerWindowDebugLog.log("TAKE_SOURCE_REMOVE_BEGIN",...)`;
6. logger invokes `Lootable.h()`;
7. MapContainer/WorldContainer getter calls `ContainerIdentitySeed.seed()`;
8. source physical slot still contains the item, but its ItemRecord has already moved to Hero;
9. seed creates a new source ItemRecord/InstanceId;
10. `Lootable.removeItem(sourceSlot)` removes the physical source item.

This sequence is consistent with the existing runtime log evidence for MapContainer: the original InstanceId is retained by Hero, while a new source InstanceId is created immediately before physical source removal.

No other direct `Lootable.h()` call was found between steps 4 and 10. The diagnostic logger remains the only confirmed trigger in this critical interval.

---

## 177. F-024/F-025 final technical boundary

- **F-024:** destination record leak only when `ContainerItemIdentityTransfer.finish()` enters `finish_fail` before the explicit destination `clearSlot()` at line 170. Normal success and `finish_transfer_failed` clear the destination record first.
- **F-025:** source record recreation only when a MapContainer/WorldContainer getter seeds the still-occupied source slot after identity transfer and before physical source removal. In the current TAKE order, that getter is reached through `ContainerWindowDebugLog` at `TAKE_SOURCE_REMOVE_BEGIN`.
- `ContainerIdentitySeed` is not globally non-idempotent: it preserves correct same-itemId records. It is sensitive to missing or mismatched records.
- `Loot.h()`, `NPCBagLootable.h()` and `Shop.h()` do not call `ContainerIdentitySeed`.
- The ordinary UI getters occur before mutation or during stable refresh and are not additional confirmed triggers for F-024/F-025.

No new finding is opened. F-024 and F-025 remain open with the same severity and status.

---

## 178. Контрольная версия после §§174–177

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–178.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-024 сужен до `finish_fail`; F-025 подтверждён точным порядком вызовов.

---

## 179. Полный census create-enabled `ItemStatusManager.getInstanceId()` callers

Для поиска скрытых seed paths выполнен поиск всех invokes:

`ItemStatusManager.getInstanceId(Object,int,int)J`

В контрольном Smali найдено 12 callsites. Внутренние invokes самого `ItemStatusManager` не включены в этот список.

### 179.1. UI и owner synchronization

1. `HeroItemManagerBridge.sync()` — два callsites:
   - Hero backpack slots 0–19;
   - Hero equipment slots `100 + slotCode`.
   Перед циклами оба объекта связываются с `HERO:PLAYER`; до циклов выполняется read-only physical audit.

2. `GrimoireCompanionGearV5.makeSlot()` — equipment slot key `100 + slotCode`. До вызова `makeSlot()` companion `CharacterInventory` привязывается к `COMPANION:<spawn_id>` (`GrimoireCompanionGearV5.smali:714–720`).

3. `GrimoireCompanionGearV5.buildBag()` — backpack slots 0–19. Bag привязывается к тому же `COMPANION:<spawn_id>` owner token, что и companion equipment (`1646–1655`).

Companion bag и equipment используют общий owner token, но disjoint slot key ranges: backpack 0–19, equipment 100–111. Это соответствует общей модели Companion ItemManager owner.

### 179.2. Transfer bridges

4. `GroundLootPickupBridge.begin()`:
   - проверяет физический itemId в source slot;
   - проверяет owner type `GROUND_LOOT`;
   - затем вызывает `getInstanceId()` для исходного предмета;
   - только после этого активирует transfer context.

5. `HeroToCompanionTransferBridge.begin()`:
   - проверяет source owner type `HERO`;
   - проверяет destination owner type `COMPANION`;
   - находит точный source slot;
   - получает InstanceId до физического перемещения.

6. `TakeAllIdentityTransfer.beginItem()`:
   - использует существующий ItemRecord, если он есть;
   - при отсутствии записи разрешает lazy registration только для `GROUND_LOOT`;
   - для `COMPANION` missing-record fallback отсутствует, что является частью F-026.

7. `RewardItemIdentityBridge`:
   - регистрирует eligible non-stackable предмет после успешного добавления;
   - использует точный физический slot и itemId.

### 179.3. Ground Loot и containers

8. `GroundLootBridge.mergeSlot()`:
   - привязывает оба Loot objects;
   - после destination insertion гарантирует наличие source InstanceId;
   - затем переносит запись через `transferSlotIfMatches`;
   - при failure очищает destination record и удаляет только зарезервированный destination slot.

9. `GroundLootIdentitySeed`:
   - регистрирует eligible non-stackable предметы при bind Loot.

10. `ContainerIdentitySeed`:
   - вызывается из `NPCBagLootable` constructor;
   - вызывается из `ContainerOwnerBindingBridge.bindMapContainer()`;
   - вызывается из `ContainerOwnerBindingBridge.bindWorldContainer()`.

11. `ItemTransferEngine.getOrCreateInstanceId()`:
   - содержит ещё один прямой invoke;
   - в контрольном архиве не найдено ни одного caller самого `ItemTransferEngine` facade method, поэтому это не дополнительный активный runtime path.

---

## 180. GroundLootBridge.mergeSlot: identity ordering

`GroundLootBridge.mergeSlot()` (`GroundLootBridge.smali:109–213`) использует следующий порядок:
1. bind source и destination Loot;
2. получить физические Items objects через `Loot.h()` (getter read-only);
3. определить исходный itemId и units;
4. определить destination slot;
5. если destination физически пуст, очистить возможный stale destination ItemRecord;
6. физически добавить предмет в destination;
7. для non-stackable получить/создать source InstanceId;
8. перенести запись source → destination через `transferSlotIfMatches`;
9. очистить source ItemRecord;
10. физически удалить исходное количество из source slot.

При failure после destination insertion:
- destination ItemRecord очищается;
- физический destination slot удаляется;
- исходный slot не удаляется.

Здесь нет вызова `Lootable.h()` после identity transfer и до source removal; `Loot.h()` возвращает Items напрямую и не запускает `ContainerIdentitySeed`. Этот путь не воспроизводит F-025.

---

## 181. Companion Grimoire: UI seeding и общий owner token

`GrimoireCompanionGearV5` создаёт InstanceIds в UI только после явного owner binding:
- companion equipment inventory связывается как `COMPANION:<spawn_id>`;
- companion bag связывается с тем же `COMPANION:<spawn_id>`;
- physical audit выполняется до циклов, которые могут вызвать `getInstanceId()`;
- equipment keys используют диапазон 100–111;
- backpack keys используют диапазон 0–19.

Следовательно, UI display path не использует временный raw object owner для штатно открытого companion grimoire. Создание недостающих InstanceIds при построении UI является ожидаемым seed path и не меняет физические слоты.

Этот вывод не закрывает F-026: TAKE ALL использует отдельный `TakeAllIdentityTransfer` path, который не разрешает lazy registration для COMPANION source.

---

## 182. Side-effecting `getInstanceId()` census: итог

Все 12 прямых callsites классифицированы:
- 2 Hero synchronization;
- 2 Companion Grimoire UI;
- 1 Ground Loot pickup;
- 1 Hero → Companion transfer;
- 1 Take All;
- 1 Reward insertion;
- 1 Ground Loot merge;
- 1 Ground Loot seed;
- 1 Container seed family callsite inside `ContainerIdentitySeed`;
- 1 unused facade callsite inside `ItemTransferEngine`.

В активных paths вызовы происходят:
- после owner binding;
- до физического source removal;
- или в seed phase для уже существующих physical slots.

Единственный ранее подтверждённый side-effecting getter window после identity transfer и до source removal остаётся F-025 через `ContainerWindowDebugLog`.

Новых findings не открыто.

---

## 183. Дополнительные проверки существующих findings

- **F-026:** `TakeAllIdentityTransfer.beginItem()` действительно допускает lazy create только для GROUND_LOOT, не для COMPANION. Это подтверждает отсутствие companion fallback.
- **F-025:** ни `GroundLootBridge.mergeSlot()`, ни `GroundLootPickupBridge.begin()` не добавляют новый getter между transfer finish и physical source removal.
- **F-024:** `ContainerItemIdentityTransfer.finish()` очищает destination record на normal validation path; F-024 остаётся ограничен `finish_fail`.
- **F-016:** все seed helpers используют create-enabled `getInstanceId()` для физических occupied slots, но ни один из них не выполняет полный reverse pass по пустым слотам. F-016 остаётся открытым.
- **F-022/F-023:** общий owner token для двух физических объектов по одинаковому owner key по-прежнему не различает контейнерные экземпляры. Текущий census не устраняет эти условные collision risks.

---

## 184. Контрольная версия после §§179–183

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–184.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. Полный census create-enabled `getInstanceId()` callers завершён; F-024, F-025 и F-026 уточнены без изменения severity.

---

## 185. Persistence counter integrity: `nextInstanceId`

`ItemStatusManager.nextInstanceId`:
- initializes to 1 in `<clinit>`;
- increments exactly once when `getRecord()` creates a new ItemRecord;
- resets to 1 in `resetForNewGame()`.

`ItemManagerPersistence.capture()` copies the current `nextInstanceId` into `Data.nextInstanceId`.

`restore()` independently calculates:
- minimum counter value 1;
- maximum restored `instanceId + 1` across all accepted records;
- saved `Data.nextInstanceId`.

It stores the greater of the saved counter and calculated minimum (`ItemManagerPersistence.smali:217–224`).

**Вывод:** при корректном сохранении/восстановлении следующий созданный InstanceId не должен повторно использовать ID уже восстановленной записи. Нового finding нет.

---

## 186. Restore validation boundaries

`ItemManagerPersistence.restore()` validates each RecordData:
- itemId must be positive;
- itemId must not be excluded by `shouldSkipInstanceId()`;
- instanceId must be positive.

It does not validate:
- whether `slot` belongs to a known backpack/equipment slot range;
- whether the physical owner object currently exists;
- whether physical `itemList[slot]` matches RecordData.itemId;
- whether two records across different owners carry the same InstanceId;
- whether duplicate OwnerData keys or duplicate slot keys are present in a manually malformed payload.

Normal `capture()` serializes one entry per canonical OwnerToken and one entry per HashMap slot key, so duplicate owner/slot rows are not generated by the current capture algorithm. Global duplicate InstanceIds are also not generated by the normal monotonically increasing allocator.

The missing physical validation is already represented by F-016/F-017. Malformed-payload duplicate handling is recorded as a validation boundary, not a new finding: no normal in-game path generating such a payload has been established.

---

## 187. Capture owner filtering and F-012/F-019

`ItemManagerPersistence.capture()` iterates `ItemStatusManager.owners` but serializes only keys whose runtime type is `ItemOwnerRegistry$OwnerToken` (`ItemManagerPersistence.smali:33–40`).

Records stored under a raw Items object or raw CharacterInventory object are skipped.

This confirms the importance of binding before creating records:
- `HeroItemManagerBridge.sync()` binds both Hero backpack and Hero equipment to `HERO:PLAYER` before seeding;
- `RewardItemIdentityBridge` explicitly binds the exact Hero Items object before creating its record;
- `ContainerOwnerBindingBridge`, `NPCBagLootable`, Ground Loot binding and companion Grimoire bind their respective objects;
- unbound item grant paths in `CharacterSheet.a(I)` and ScriptedAction remain within F-019;
- the post-load Hero binding gap remains F-012.

This is not a new finding; it is a persistence consequence already represented by F-012/F-019.

---

## 188. Restore owner registry interaction

`restore()` clears `ItemStatusManager.owners` but does not clear `ItemOwnerRegistry.owners` or `itemsOwners`.

For each OwnerData, it calls `ItemOwnerRegistry.getOwner(ownerType,ownerId)`, reusing the canonical OwnerToken if one already exists or creating one otherwise. Later `bindItems()` calls for live physical objects resolve to that same canonical token.

This preserves owner-token continuity across restore while deliberately leaving physical object binding as a separate step. The absence of an automatic Hero bind after successful load remains F-012.

---

## 189. Persistence audit conclusion

Confirmed:
1. `nextInstanceId` is persisted and restored above the maximum accepted InstanceId.
2. New Game reset clears records and resets the counter to 1.
3. Restore validates positive itemId/InstanceId and skips excluded IDs.
4. Restore does not validate physical slots; this remains F-016/F-017 territory.
5. Capture excludes raw object keys; this reinforces F-012/F-019.
6. Restore does not bind physical Items objects; this reinforces F-012.
7. Normal capture does not generate duplicate owner keys or duplicate slot keys.

New findings: **0**.

---

## 190. Контрольная версия после §§185–189

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–190.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

F-012, F-016, F-017 и F-019 получили дополнительные подтверждения из persistence path; новых findings не открыто.

---

## 191. `transferSlotIfMatches()` bridge precondition matrix

`ItemStatusManager.transferSlotIfMatches()`:
- validates source ItemRecord exists and itemId matches expected;
- refuses transfer if destination slot already contains an ItemRecord;
- does not inspect physical `Items.itemList` itself.

Therefore each caller must validate physical slots and clear stale destination metadata where appropriate before invoking the transfer.

---

## 192. Active transfer bridges: destination record handling

### 192.1. GroundLootPickupBridge

`finish()` validates that:
- source physical slot is empty after TAKE;
- Hero destination slot exists and contains expected itemId.

It then calls `transferSlotIfMatches()` without first clearing a stale Hero destination record. If transfer fails, it preserves the source ItemRecord for diagnostics even though the physical source item has already been removed.

Existing findings:
- F-013 — stale Hero destination record can block transfer;
- F-003/F-016 — failure can leave an orphan source record after physical removal.

### 192.2. CompanionBagTransferBridge

`finish()` validates source removal and Hero destination itemId, then calls `transferSlotIfMatches()` without first clearing a stale Hero destination record.

If transfer fails, it enters `finish_clear_source` and calls `clearSlot(sourceItems,sourceSlot)`, because the companion source is physically empty. It does not remove the Hero destination item.

Existing finding:
- F-014 — Hero receives physical item without the original InstanceId when transfer fails; source record is cleared.

This bridge has a different failure policy from GroundLootPickupBridge: it avoids an orphan source record, but the identity can be lost entirely.

### 192.3. HeroToCompanionTransferBridge

`finish()` verifies Hero source removal and companion destination physical itemId, then calls `transferSlotIfMatches()` without first clearing a stale destination record.

On failure it preserves the source record even though the Hero physical source item is already gone; the Companion destination item remains without the original identity.

Existing findings:
- F-015 — transfer failure after physical Hero removal;
- F-016 — preserved source record becomes orphaned.

### 192.4. ContainerToHeroTransferBridge

`finish()` explicitly:
1. validates source and Hero destination physical itemIds;
2. calls `clearSlot(destinationItems,destinationSlot)`;
3. calls `transferSlotIfMatches()`;
4. on transfer failure removes the destination physical item;
5. clears destination metadata in the validation-failure rollback branch too.

This bridge does not share the missing-destination-clear defect of F-013/F-014/F-015. Its separate issue is F-025, caused by the getter logger between successful identity transfer and physical source removal.

### 192.5. TakeAllIdentityTransfer

`finishItem()`:
1. validates the physical destination slot;
2. clears destination ItemRecord;
3. transfers source → destination;
4. on transfer failure removes destination physical item and clears destination record;
5. resets the per-item context.

This destination cleanup is correct for supported owner types. The separate F-026 issue is that COMPANION is excluded from bulk context activation.

### 192.6. ContainerItemIdentityTransfer

`finish()` clears destination ItemRecord before `transferSlotIfMatches()` on the validated path. `finish_transfer_failed` occurs after this clear and then rolls back the physical destination item.

Only `finish_fail` before destination clear can leave a logger-created destination record behind. This is the narrowed F-024.

### 192.7. DropIdentityDiagnostic

`finishDrop()` validates source removal and Ground Loot destination physical item, clears the destination ItemRecord, then transfers the source identity. The helper is the functional identity bridge despite its diagnostic-oriented class name.

Its failure paths are already represented in F-016; no new missing destination clear was found in this pass.

### 192.8. GroundLootBridge.mergeSlot

`mergeSlot()` clears a stale destination ItemRecord before physical insertion, then ensures source identity and transfers. On failure it clears destination metadata and removes the reserved destination physical item.

The known excluded-item rollback/diagnostic cases remain F-002/F-003; no new defect found.

---

## 193. LostInventory transfer paths

The four direct `transferSlotIfMatches()` callsites in `LostInventoryIdentityBridge` were checked against destination cleanup and physical slot validation.

The bridge:
- validates source/destination physical itemIds;
- clears stale destination records before transferring into a destination slot;
- preserves the original ItemRecord through successful recover operations;
- performs reconciliation of old LOST objects after physical movement.

No additional missing destination-clear path was found. Existing F-016 remains relevant to orphan records that predate reconciliation or are outside the specific recover flow.

---

## 194. Cross-bridge failure policy comparison

| Bridge | Clears destination before transfer | Failure handling after source removal | Existing finding |
|---|---|---|---|
| GroundLootPickupBridge | No | Preserves source record | F-013, F-003/F-016 |
| CompanionBagTransferBridge | No | Clears source record | F-014 |
| HeroToCompanionTransferBridge | No | Preserves source record | F-015/F-016 |
| ContainerToHeroTransferBridge | Yes | Rolls back destination | F-025 separate |
| TakeAllIdentityTransfer | Yes | Rolls back destination and clears record | F-026 owner scope |
| ContainerItemIdentityTransfer | Yes on validated path | Rolls back destination | F-024 validation branch |
| DropIdentityDiagnostic | Yes | Bridge-specific cleanup | F-016 |
| GroundLootBridge.mergeSlot | Yes | Rolls back destination | F-002/F-003 |
| LostInventoryIdentityBridge | Yes in recover paths | Reconciles old LOST objects | F-016 |

The three bridges without destination pre-clear are not new findings: their failure consequences are already captured in F-013, F-014 and F-015. This pass confirms they share one root condition — a stale destination ItemRecord can make `transferSlotIfMatches()` reject an otherwise physically valid move — but their post-failure source-record policies differ.

---

## 195. Minimal-fix implications, without code changes

The static audit suggests a common safe invariant for future fixes:

1. Validate the exact physical source and destination slots.
2. Confirm the destination slot is the slot newly occupied by this operation, not an unrelated existing item.
3. Clear only a stale ItemRecord at that exact destination slot.
4. Call `transferSlotIfMatches()`.
5. If transfer fails after source physical removal, do not silently discard the only surviving identity record; either restore the physical source or explicitly record/handle the identity loss.
6. Do not move global cleanup into `Items.j(I)`; that method is used by many unrelated paths and cannot infer whether a slot move, drop, consume, rollback or bulk operation is occurring.

This is a design invariant for a future patch plan, not an instruction to modify code now.

---

## 196. Контрольная версия после §§191–195

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–196.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-013, F-014, F-015, F-024, F-025 и F-026 уточнены сравнительной матрицей bridge failure policies.

---

## 197. Shop inventory: owner scope and item identity boundary

`Shop` implements `Lootable`, but it is not bound through `ItemOwnerRegistry` in the current Smali. Its `h()` returns the Shop stock `Items` object; `removeItem(I)V` is a no-op. Its methods `b(I)Z` and `d(I)Z` are shop capability/category checks, not identity transfer methods.

The only direct `Shop`-specific callsites found in the CharacterWindow path are:
- `Shop.d(itemId)` at `e/a/d/e/h.smali:9931`, used to determine whether the shop accepts the selected Hero item for sale;
- `Shop.e(ownerId)` in `MonsterSpawn` and `StaticNPC`, setting the shop owner identifier.

The current shop window branch is a **SELL** path. It does not remove a physical item from Shop stock or transfer a shop-stock InstanceId into Hero inventory. The ItemManager owner types therefore do not include `SHOP` in this build.

---

## 198. Shop sale path: exact Hero record cleanup

`CharacterWindow` handles Shop sale in `e/a/d/e/h.smali:1639–1673`:
1. determines the sale value and credits Hero gold;
2. loops from 1 through the requested quantity `p1`;
3. calls `ShopSaleItemRecordBridge.removeSoldItem(backpack,itemId,price,iteration)` once per sold unit.

`ShopSaleItemRecordBridge.removeSoldItem()`:
1. binds the exact Hero backpack to `HERO:PLAYER`;
2. finds the first physical slot matching itemId through `Items.f(itemId)`;
3. clears that slot's ItemRecord through the resolved canonical OwnerToken;
4. calls `Items.i(itemId)` to remove one physical unit.

The helper is invoked once for every unit in the sale loop. For stackable items, there is no InstanceId to preserve; for eligible non-stackable items, each iteration finds and clears the next matching physical slot before removing one unit.

This avoids the raw-object owner problem for sales performed before normal Hero owner binding.

---

## 199. Shop sale regression boundary

The Shop sale path does not call generic `CharacterSheet.a(I)` to grant a new item. It removes the sold item from Hero backpack through a dedicated bridge.

No new item grant path or untracked Shop stock identity transfer was found.

The sale helper's use of `Items.f(itemId)` followed by `Items.i(itemId)` relies on both methods selecting the first matching physical slot/unit. The helper is called in a loop for quantity `p1`; the physical and metadata removal order is aligned for repeated units.

Runtime testing of multi-unit sale with duplicate non-stackable itemIds remains useful, but static code does not establish a mismatch.

---

## 200. Owner-type census: current ItemManager scope

All direct and dynamic owner binding paths in the current archive resolve to these owner types:

| Owner type | Owner ID | Physical objects |
|---|---|---|
| `HERO` | `PLAYER` | Hero backpack and equipment inventory |
| `COMPANION` | NPC `spawn_id` | Companion backpack and equipment inventory |
| `GROUND_LOOT` | level identity + Loot object identity | Loot Items |
| `MAP_CONTAINER` | map identity + container coordinates | MapContainer Items |
| `WORLD_CONTAINER` | WorldContainer ID | WorldContainer Items |
| `LOST_BACKPACK` | `PLAYER` | Lost backpack Items |
| `LOST_EQUIPMENT` | `PLAYER` | Lost equipment Items |

`SHOP` is not an ItemManager owner in this build; sale removes the Hero-owned item through `ShopSaleItemRecordBridge`.

Known key collision risks remain:
- F-022 — duplicate `alchemy_chest` WorldContainer IDs;
- F-023 — MapContainer coordinate-key uniqueness not yet established.

No additional owner type or unbound persistent inventory class was discovered in this pass.

---

## 201. Контрольная версия после §§197–200

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–201.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. Shop sale path и полный owner-type census проверены; F-022/F-023 остаются открытыми.

---

## 202. Ground Loot owner key: uniqueness source

`GroundLootBridge.ownerId(loot)` creates:

`CurrentLevel + ":" + GameObject.uniqueID`

`GameObject.m()` returns `GameObject.uniqueID` (`GameObject.smali:312–317`). The base `GameObject` constructor assigns that value from `GameLevel.d()` (`GameObject.smali:19–44`).

`GameLevelData.a(Loot)` adds the Loot object to the current level's `loots` list, binds it, and then runs pending transfer hooks and GroundLootIdentitySeed (`GameLevelData.smali:475–497`).

The key therefore combines:
- current level identity;
- the GameObject unique ID allocated at construction.

This is a stronger uniqueness basis than raw coordinates and avoids cross-level collision if the GameLevel unique ID counter is reused on a new level.

**Вывод:** no additional Ground Loot owner-key collision found in the current static path. Runtime uniqueness after save/load remains covered by the existing Ground Loot persistence tests.

---

## 203. WorldContainer owner key: `id` only

`ContainerOwnerBindingBridge.bindWorldContainer()` uses exactly `WorldContainer.id` as `WORLD_CONTAINER` ownerId (`ContainerOwnerBindingBridge.smali:96–115`).

`WorldContainer(String)` creates a new `Items` object for every new WorldContainer and stores the supplied id in the `id` field (`WorldContainer.smali:40–61`). There is no object-identity suffix or map/level component in the owner key.

Consequently, two separate WorldContainer objects with the same id share one canonical OwnerToken even though they contain separate physical Items arrays.

This is the mechanism behind F-022.

---

## 204. F-022: exact `alchemy_chest` duplicate construction sequence

`GameData.d(String)` (`GameData.smali:1634–1764`) normally:
1. searches `worldContainers` for an existing object with matching `id`;
2. returns the first matching object;
3. if none exists, creates and adds one new WorldContainer.

For `id == "alchemy_chest"`, there is an additional branch:
1. first WorldContainer A is created and added to `worldContainers` (`1684–1691`);
2. instead of returning A, the method creates a second WorldContainer B with the same id (`1731–1737`);
3. B receives the same initial item IDs (`1751–1761`);
4. B is returned to the first caller.

On a subsequent `d("alchemy_chest")` call, the initial search finds A first and returns A (`1650–1682`). Thus:
- A and B are separate objects;
- A and B have separate Items arrays;
- both have identical `WorldContainer.id`;
- both can be returned by separate calls;
- both resolve to the same `WORLD_CONTAINER:alchemy_chest` OwnerToken.

The dynamic ScriptedAction path at `ScriptedAction.smali:1439–1446` calls `GameData.d(v3)` with the requested container id, so repeated calls are possible through script execution.
If both objects are opened/seeded, they use the same owner/slot record map. Identical itemIds in identical slots can therefore appear to share one InstanceId; transferring from one physical object can leave the other object with no matching record, after which its getter seed may create a new InstanceId.

**F-022 update:** duplicate physical owner objects and same canonical key are statically confirmed, not merely inferred from a string census. Runtime impact remains pending. Severity stays Medium because actual player-facing access sequence and persistence consequences have not yet been reproduced in game.

---

## 205. MapContainer owner key: remaining uniqueness question (F-023)

`ContainerOwnerBindingBridge.bindMapContainer()` constructs:

`CurrentLevel + ":" + MapObject.x + ":" + MapObject.y`

It does not include:
- a MapContainer uniqueID;
- object class-specific secondary ID;
- map object instance identity;
- container type/subtype.

Two MapContainer objects at identical coordinates on the same CurrentLevel would therefore share the same canonical owner token.

The current Smali archive proves the key construction but does not contain the complete map object dataset needed to prove or disprove duplicate MapContainer coordinates across all maps. No duplicate coordinate pair is established by this source alone.

F-023 remains open/conditional. Do not convert it into a confirmed collision without checking the current map assets or runtime object census.

---

## 206. Owner key uniqueness: combined result

| Owner type | Key basis | Static uniqueness result |
|---|---|---|
| HERO | fixed `PLAYER` | Intentional single Hero owner |
| COMPANION | NPC `spawn_id` | Stable identifier; simultaneous duplicate spawn_id not established |
| GROUND_LOOT | CurrentLevel + GameObject.uniqueID | Unique allocation path established in current level |
| MAP_CONTAINER | CurrentLevel + x + y | Potential coordinate collision; F-023 open |
| WORLD_CONTAINER | WorldContainer.id | Duplicate `alchemy_chest` object pair confirmed; F-022 open |
| LOST_BACKPACK | fixed `PLAYER` | Intentional singleton |
| LOST_EQUIPMENT | fixed `PLAYER` | Intentional singleton |

No additional owner types were found.

---

## 207. Контрольная версия после §§202–206

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–207.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-022 усилен точной цепочкой двух объектов; F-023 остаётся условным до проверки map assets.
---

## 208. GitHub decompiled reference: MapContainer identity fields

Проверен reference-код репозитория `knightdx91-alt/Exiled-kingdoms`, commit `dd2c5a93dc454c0c4581137b9117e72cda4c9196`.

В reference `MapContainer.java`:
- MapContainer хранит собственный `Items`;
- хранит `container_tag`;
- `H(String)` устанавливает `container_tag`;
- `d()` использует `container_tag` для уведомления GameData о looted/removed container state.

В reference map loader `l0/b.java`:
- создаёт отдельный MapContainer для каждого Tiled object с типом container;
- задаёт x/y из map object;
- отдельно передаёт строковый tag через `MapContainer.H(string2)`.

Это подтверждает, что MapContainer имеет дополнительный логический tag, помимо координат. Однако текущий ItemManager owner key использует CurrentLevel+x+y и не включает container_tag.

Reference не заменяет текущий Smali. Текущая Smali реализация owner key уже проверена непосредственно в §205.

## 209. Ограниченная выборка map assets из GitHub

Для первичной проверки F-023 загружены три TMX-файла из `recovered_mods/enb/assets/assets/data/tmx/`:
- `IM_manor.tmx`: 1 container object, duplicate x/y pairs не обнаружены;
- `H10_mine.tmx`: 14 container objects, duplicate x/y pairs не обнаружены;
- `H10_tomb.tmx`: 9 container objects, duplicate x/y pairs не обнаружены.

Эта выборка не является полным census всех ENB maps и не доказывает уникальность координат на всех уровнях. Другие ветки/mod variants в репозитории не смешивались с ENB выборкой.

## 210. F-023: статус после reference sampling

- Owner key construction подтверждён текущим Smali.
- MapContainer loader в GitHub reference создаёт объекты из Tiled map data с x/y и отдельным container_tag.
- В трёх выборочно проверенных ENB TMX duplicate coordinate pairs не найдено.
- Полная проверка всех ENB TMX не завершена.
- F-023 остаётся Open/conditional; severity не меняется.

Для закрытия F-023 нужен полный census всех map assets той версии, которая соответствует текущему APK/Smali, либо runtime dump всех MapContainer owner keys после загрузки уровней.

## 211. Контрольная версия после §§208–210

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**GitHub reference:** `knightdx91-alt/Exiled-kingdoms`, commit `dd2c5a93dc454c0c4581137b9117e72cda4c9196`; используется только как справочник, без утверждения совместимости.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–211.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-023 остаётся открытым после ограниченной выборки map assets.


---

## 212. Persistence object graph: container arrays are part of normal save data

The current `Serializer.SaveGame()` path constructs one `SaveGameData` object and assigns:
- `SaveGameData.gamedata = GameData.O()`;
- `SaveGameData.leveldata = GameLevelData.s()`;
- `SaveGameData.itemManagerData = ItemManagerPersistence.capture()`.

It then serializes the `SaveGameData` object through the configured `Json.prettyPrint()` path (`Serializer.smali`, `SaveGame()` around lines 2030–2086).

The relevant container collections are fields of those normal game-state objects:
- `GameData.worldContainers` is an `ArrayList` field (`GameData.smali`, field declaration; private).
- `GameLevelData.containers` is an `ArrayList` field (`GameLevelData.smali`, field declaration; public).
- Each `WorldContainer` has its own `items:Items` field.
- Each `MapContainer` has its own `items:Items` field.

The ItemManager snapshot is therefore stored alongside the serialized physical game-state graph, not instead of it. This matters because the two representations have different ownership granularity: physical container objects are serialized in the game-state graph, while ItemManager records are serialized by canonical owner key.

**Evidence boundary:** the Smali confirms the SaveGameData object graph assignments and the relevant fields. The exact JSON field-emission policy is implemented by the bundled libGDX Json library, not by custom per-container serialization code in the inspected Smali. No claim is made here about a separate custom serializer for container contents.

---

## 213. Load order: physical container objects are installed before ItemManager records restore

`Serializer.LoadGame()`:
1. Parses `SaveGameData` from JSON.
2. Installs the saved `GameData` through `GameData.a(GameData)`.
3. Proceeds through the normal level transition/load flow.
4. Finalizes the loaded `GameLevelData` (`GameLevelData.b()` and related finalization calls).
5. Calls `ItemManagerPersistence.restore(SaveGameData.itemManagerData)` only after the normal game-state load succeeds (`Serializer.smali:643–669`).

The `GameData.a(GameData)` setter only assigns the static current GameData reference; it does not itself bind container `Items` objects to ItemOwnerRegistry.

`GameLevelData.b()` checks duplicate NPC GameObject IDs. It does not iterate or bind `MapContainer` objects and does not call `ContainerIdentitySeed`.

Consequently, persistence restore reconstructs canonical OwnerToken records before the first later MapContainer/WorldContainer getter necessarily binds its physical `Items` object. This is consistent with the already documented lazy-binding design and F-012/F-017 analysis; it is not, by itself, a new defect.

---

## 214. MapContainer physical persistence versus canonical owner identity

`MapContainer` contains:
- its own `Items` object;
- `container_tag`;
- map-object coordinates inherited from `MapObject`.

The ItemManager owner key is `CurrentLevel:x:y`, not `container_tag` and not GameObject uniqueID. The physical `MapContainer` object and its `Items` field are held in `GameLevelData.containers`.

On load, the saved `GameLevelData` object is restored as part of the normal level data. Later `MapContainer.h()` calls `ContainerOwnerBindingBridge.bindMapContainer(this)`, which binds the Items object to the canonical coordinate-based key and invokes `ContainerIdentitySeed.seed()`.

For a unique coordinate key, this is compatible with ItemManagerPersistence:
- restore recreates the canonical token and its slot records;
- first getter binds the loaded Items object to that token;
- seed checks physical slots and requests an InstanceId only for eligible non-stackables;
- matching itemId records are reused; missing or mismatched records are created/replaced according to `ItemStatusManager.getRecord()`.

F-023 remains the unresolved precondition: if two MapContainer objects on the same level share the same coordinates, they will alias one canonical owner key. The three-map GitHub sample in §209 is insufficient to close this for all maps.

No new MapContainer persistence finding is opened in this pass.

---

## 215. WorldContainer duplicate key survives the save/load design

The relevant physical and metadata structures are distinct:
- `GameData.worldContainers` is a list of `WorldContainer` objects.
- Every `WorldContainer(String)` constructor creates its own `Items` object and stores the supplied `id`.
- `ContainerOwnerBindingBridge.bindWorldContainer()` uses only `WorldContainer.id` as `WORLD_CONTAINER` ownerId.
- `ItemManagerPersistence.capture()` serializes one record map per canonical OwnerToken, not one record map per physical WorldContainer object.

The exact `worldContainers` reference census in the current archive found eight field/constructor references, all in `GameData.smali`. `GameData.E()` iterates the list and accesses each object's own `items` field separately (`GameData.smali:467–520`). This confirms that the duplicate objects remain separate physical inventories and are not merely two aliases to one `Items` instance.

For the duplicate `alchemy_chest` pair established in §204:
- both physical inventories are members of the serialized GameData object graph;
- both resolve to `WORLD_CONTAINER:alchemy_chest`;
- capture can store only one slot-record map for that shared OwnerToken;
- after restore, either physical object can bind to the same token;
- a later seed from an object whose slot itemId differs from the record can replace the shared slot record and allocate a new InstanceId.

Therefore save/load does not repair F-022. It preserves the physical-object duplication and the canonical-key collision.

**F-022 update:** static collision mechanism is confirmed across both normal runtime binding and ItemManager save/restore. Runtime reproduction of identity reassignment between the two chest objects remains pending. Severity remains Medium pending proof that both objects are independently reachable in the same player flow.

---

## 216. `GameLevelData.b()` is not a container identity repair pass

The post-load `GameLevelData.b()` method scans only `npcs` and repairs duplicate NPC GameObject IDs by calling `GameObject.o()`.

It does not:
- scan `containers`;
- compare MapContainer coordinates;
- bind MapContainer Items;
- invoke `ContainerIdentitySeed`;
- reconcile ItemManager records with physical container slots.

This prevents an incorrect assumption that the post-load duplicate-ID repair also validates MapContainer owner-key uniqueness. F-023 remains open.

---

## 217. Persistence/owner-key findings after container load analysis

| Finding | Static persistence result | Runtime status |
|---|---|---|
| F-022 WorldContainer duplicate `alchemy_chest` ID | Collision persists across save/load representation; one canonical record map is shared by distinct physical inventories | Runtime identity cross-talk not reproduced |
| F-023 MapContainer coordinate key | Same conditional collision remains possible; load finalizer does not check container coordinates | Full map-asset census/runtime dump pending |
| F-012 Hero owner binding after load | Container work does not change the missing early Hero bind path | Runtime scenario pending |
| F-017 Ground Loot seed/restore order | Not changed by this container-specific analysis | Existing conditional status |
| F-005 null/unknown ItemManager data | Not changed; restore still returns without clearing prior records | Runtime save-switch scenario pending |

No additional independent finding is opened.

---

## 218. Next persistence audit targets

The next static pass should examine:
1. whether `GameData.worldContainers` is ever rebuilt, deduplicated, or replaced outside the constructor and `GameData.d(String)`;
2. whether `lootedContainers` or `MapContainer.container_tag` can provide a stable secondary identity for a future owner-key design;
3. whether save/load of a map transition can change `CurrentLevel` before MapContainer objects are rebound;
4. whether `ItemManagerPersistence.capture()` can serialize duplicate logical owner keys through separate OwnerToken instances (the current registry design suggests one canonical token per key, but this should be verified against reset/migration paths);
5. whether save capture performs any physical reconciliation immediately before snapshot (current `capture()` source iterates metadata owners/records and does not inspect physical container slot arrays).

No code changes are authorized by this audit step.

---

## 219. Контрольная версия после §§212–218

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–219.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-022 уточнён как persistence-surviving owner-key collision; F-023 остаётся условным до полного map census/runtime owner dump.

---

## 220. MapContainer identity inputs: exact Tiled loader dataflow

**Контрольный источник:** current Smali `smali/e/a/c/b.smali`, method `d()V`, lines 8248–8896; `MapContainer.smali`; `ContainerOwnerBindingBridge.smali`.

The current map loader creates a `MapContainer` when a Tiled object has `type="container"` and its optional `conditions` expression passes.

For each such object, the loader:
1. Reads optional `unique_tag`; if absent, substitutes the empty string.
2. Creates a new `MapContainer`.
3. Reads the map object's `name` and `icon`.
4. Reads `x` and `y` as strings, parses them as `float`, then converts each to `int` (`float-to-int`).
5. Calls `MapContainer.a(String)` with the `unique_tag` value. This setter writes the private `container_tag` field.
6. Checks whether the `items` property is present and whether `GameData.b(unique_tag)` reports the tag as already looted.
7. If the tag is not already looted, parses the comma-separated initial `items` and inserts them into the new physical `Items` object, up to the 20-slot limit. Special item IDs `0xa28` and `0xa29` are skipped in the loader's corresponding branch.
8. Adds the `MapContainer` to `GameLevelData.containers` through `GameLevelData.a(MapContainer)`.

### Consequence for ItemManager

The current `ContainerOwnerBindingBridge.bindMapContainer()` does not read `container_tag`. It constructs the owner ID exclusively from:
`GameData.CurrentLevel + ":" + MapObject.x + ":" + MapObject.y`.

Therefore the following identities are separate and serve different systems:

| Identity value | Source | Current consumer |
|---|---|---|
| `CurrentLevel:x:y` | CurrentLevel + integer MapObject coordinates | ItemManager `MAP_CONTAINER` owner key |
| `container_tag` / Tiled `unique_tag` | Tiled object property, or empty string | GameData looted-container state |
| `GameObject.m()` | Runtime GameObject ID | `GameLevelData.c(int)` container lookup |
| Java object identity | Each `new MapContainer()` allocation | Physical `Items` field and object lifecycle |

`unique_tag` is not currently a fallback or secondary key for ItemManager. A map container without a `unique_tag` still receives the coordinate-based ItemManager owner key.

---

## 221. `unique_tag` lifecycle: it is a looted-state marker, not an ItemManager owner

The exact current Smali call chain is:

- Map loader `e/a/c/b.d()` reads `unique_tag` and passes it to `MapContainer.a(String)`.
- `MapContainer.c()` checks whether `container_tag` is non-null and non-empty. If so, it calls `GameData.i(container_tag)`.
- The CharacterWindow setup/open path invokes `Lootable.c()` at `e/a/d/e/h.smali:7683`. For a MapContainer this dispatches to `MapContainer.c()`.
- `GameData.i(String)` adds the tag to `GameData.lootedContainers`, avoiding duplicate strings.
- On a later map load, `GameData.b(String)` returns true if that tag is already in `lootedContainers`. The map loader then skips initial item population for that object.
- Empty tags are not added and always return false from the looted-state check.

This state is distinct from ItemManager persistence:
- `lootedContainers` is a string list in `GameData`.
- ItemManager persists `ItemRecord` maps keyed by OwnerToken.
- A successful container open can mark the `unique_tag` as looted independently of whether any physical item was actually transferred.
- A container with no tag has no such map-level looted marker, but still has a coordinate-based ItemManager owner.

**Audit boundary:** this section records the observed call order and data flow. It does not claim that the original game's looted-state behavior is itself defective.

---

## 222. MapContainer coordinate conversion and collision surface

The current map loader parses each Tiled `x` and `y` value as a Java `float`, then converts each to an integer before writing the values into the `MapObject` fields.

`ContainerOwnerBindingBridge.bindMapContainer()` uses those integer fields directly. It does not use:
- the original Tiled decimal strings;
- object width/height;
- Tiled object ID;
- `container_tag`;
- `GameObject.m()`.

This creates two theoretical coordinate collision classes:

1. **Exact coordinate collision:** two different Tiled container objects on the same map have equal integer `x` and `y`.
2. **Truncation collision:** two different fractional Tiled positions convert to the same integer pair because `float-to-int` truncates the fractional part toward zero.

The second class is statically possible from the conversion logic, but no fractional container coordinates were found in the 30 ENB TMX files sampled in §223. It is not claimed to occur in the current asset set.

`GameLevelData.c(int)` searches the current `containers` list by `GameObject.m()` and returns the matching MapContainer. This lookup uses a different identifier from the ItemManager coordinate key. Thus two objects with distinct GameObject IDs can still alias in ItemManager if their converted coordinates match.

**Finding relation:** both collision classes remain within F-023. No separate finding is opened.

---

## 223. Expanded ENB TMX sample for F-023

A broader sample was fetched from the GitHub reference repository `knightdx91-alt/Exiled-kingdoms`, commit:
`dd2c5a93dc454c0c4581137b9117e72cda4c9196`.

The sample covered 30 ENB TMX files and 218 objects whose Tiled type is `container`.

| TMX file | Container objects |
|---|---:|
| H6_manor.tmx | 0 |
| IM_manor.tmx | 1 |
| FT_library.tmx | 3 |
| I10_house.tmx | 2 |
| K7_observatory.tmx | 5 |
| G11_tower.tmx | 5 |
| H4_cave.tmx | 7 |
| C11.tmx | 0 |
| H6_bank.tmx | 12 |
| E8_cave.tmx | 12 |
| I3_ark.tmx | 13 |
| G10_cave.tmx | 0 |
| I12.tmx | 1 |
| E9_cave.tmx | 12 |
| D12.tmx | 4 |
| H10_tomb.tmx | 9 |
| I3_ark3.tmx | 11 |
| G9_cave.tmx | 12 |
| H11_cave_1.tmx | 12 |
| G11.tmx | 10 |
| J8_cave.tmx | 4 |
| G10_tomb.tmx | 13 |
| I12_cave.tmx | 8 |
| D8_cave1.tmx | 6 |
| NG_dungeon.tmx | 6 |
| J9_cave.tmx | 10 |
| FT_arena.tmx | 5 |
| J9_castle.tmx | 12 |
| H7_temple.tmx | 9 |
| H10_mine.tmx | 14 |
| **Total** | **218** |

### Sample result

- Duplicate integer `(x,y)` pairs within an individual sampled map: **0**.
- Container coordinates in this sample were integer-valued in the source TMX; no fractional-coordinate truncation case was observed.
- Some containers have `unique_tag`; many do not.
- The sample includes maps with multiple containers and multiple untagged containers, so coordinate identity remains the only ItemManager key for those objects.

### Limitations

This is a larger targeted sample, not a complete ENB map census:
- GitHub code search is query-based and does not provide a guaranteed exhaustive repository tree.
- The sample was assembled from matching ENB paths returned by searches and previously selected maps.
- It does not prove that every map used by the exact current APK is represented.
- The GitHub reference commit is not proven byte-for-byte compatible with the current Smali/APK asset set.

**F-023 remains Open/conditional.** The evidence lowers the observed risk in the sampled maps but does not establish global coordinate uniqueness.

---

## 224. MapContainer owner lifecycle across level transitions

The current level-transition sequence was rechecked against `Serializer.smali`, `GameScreen` (`e/a/b/b.smali`) and `GameLevelData.smali`.

### Per-level persistence

`Serializer.f()`:
1. Reads the current save slot.
2. Reads `GameData.CurrentLevel`.
3. Calls `GameLevelData.j()` to update/finalize level state.
4. Serializes the current `GameLevelData` object.
5. Writes a per-level save file whose path includes the slot prefix and `CurrentLevel`.

On a transition, the old level is saved before its in-memory collections are cleared. The new `CurrentLevel` is assigned before the new level is initialized/loaded.

### In-memory clear

`GameLevelData.k()`:
- calls `GroundLootBridge.resetAll()`;
- clears the current `containers` list along with NPCs, Loot, shops, spawns, doors, plants, traps, map items, effects, static NPCs, projectiles, triggers and secret doors.

`GroundLootBridge.resetAll()` clears the `GROUND_LOOT` owner type. No equivalent `clearOwnerType("MAP_CONTAINER")` or `clearOwnerType("WORLD_CONTAINER")` call exists in the current archive.

### Interpretation

The absence of MAP_CONTAINER cleanup is not automatically a defect:
- Each map's `GameLevelData` is persisted separately.
- The global ItemManager snapshot is captured with the full `SaveGameData`.
- A map container's owner key includes the map name (`CurrentLevel`) and coordinates.
- When the player revisits that map, the saved level data restores its physical MapContainer objects and the same map/coordinate key can be rebound lazily.
- Retaining MAP_CONTAINER records between map transitions can therefore preserve the identity of items remaining inside persisted containers.

This retention becomes unsafe only when a record is stale relative to the physical slot, or when two physical MapContainers collide on the same owner key. Those cases are already covered by F-016 and F-023 respectively.

**No new finding is opened.** A generic cleanup of MAP_CONTAINER records on every level transition would risk deleting valid records required when revisiting a saved map.

---

## 225. Canonical OwnerToken creation and duplicate persistence records

The current archive was searched for direct construction of `ItemOwnerRegistry$OwnerToken`.

**Result:** exactly one constructor call exists, inside `ItemOwnerRegistry.getOwner(ownerType, ownerId)`.

`getOwner()`:
1. validates non-empty `ownerType` and `ownerId`;
2. builds the string key `ownerType + ":" + ownerId`;
3. looks up that key in the strong `owners` HashMap;
4. returns the existing token if present;
5. otherwise creates one OwnerToken and stores it under that key.

`bindItems()` always obtains its canonical token through `getOwner()`.

`ItemManagerPersistence.capture()` iterates `ItemStatusManager.owners` and serializes every key that is an OwnerToken. It does not perform a second de-duplication pass by `(ownerType, ownerId)`.

`restore()` obtains tokens through `getOwner()` and writes the restored slot map under that token. If malformed input contained duplicate `OwnerData` entries for one key, the later `WeakHashMap.put()` would replace the earlier map for that token. No such duplicate is emitted by the ordinary current capture path for MAP_CONTAINER/WORLD_CONTAINER because those owner types have no `clearOwner`, `clearOwnerType` or `unbindItems` callsite that would remove the canonical token while leaving a second active token for the same key.

### Important scope distinction

`clearOwner()` and `clearOwnerType()` have different lifecycle behavior:
- `clearOwnerType()` removes matching ItemStatusManager records, canonical tokens and matching `itemsOwners` entries. The current callsite is Ground Loot reset.
- `clearOwner()` clears records and removes the canonical key, but does not itself remove old object mappings from `itemsOwners`. Its current callsites are in `LostInventoryIdentityBridge`, which has separate unbind/rebind logic.

The latter behavior remains relevant to Lost Inventory lifecycle analysis, but it does not establish duplicate MAP_CONTAINER/WORLD_CONTAINER tokens in the current source.

**Conclusion:** for MapContainer and WorldContainer owner keys, the registry currently provides one canonical token per key in the ordinary runtime path. The duplicate `alchemy_chest` problem is two physical objects sharing one canonical token, not two tokens with the same key.

---

## 226. WorldContainer `alchemy_chest`: exact creation and return sequence

`GameData.d(String)` is the only method that creates/looks up entries in `GameData.worldContainers` in the current archive. The method's behavior for `alchemy_chest` is unusual and is now documented precisely.

### First call when no matching object exists

1. The method searches `worldContainers` for the first object whose `id` equals the requested string.
2. If none exists, it creates `WorldContainer(id)` and appends it to the list. This is the `FIRST_CREATE` object.
3. If the requested ID is not `alchemy_chest`, it returns this first object (with a separate initialization branch for `tremadan_chest`).
4. If the requested ID is `alchemy_chest`, it creates a second `WorldContainer` with the same ID and appends it. This is the `SECOND_CREATE` object.
5. The second object receives the hard-coded initial items (`0xc84`, `0x139c` twice, and `0x139d`).
6. The method returns the second object.

The first `alchemy_chest` object is left empty by this method.

### Subsequent call with the same ID

The initial list search finds the first object, because it was appended before the second object. The method immediately returns that first object. It does not search for or return the second object.

Thus:
- first call for a new `alchemy_chest` ID returns the second, populated object;
- subsequent calls return the first, initially empty object;
- both objects remain in `GameData.worldContainers`;
- both objects have separate `Items` instances;
- both use the same `WORLD_CONTAINER:alchemy_chest` owner key when their `h()` methods bind.

`GameData.E()` later iterates the entire list and processes each object's own `Items` instance, confirming that the list retains both objects as distinct physical entries.

### Reachability qualification

The current archive has 15 direct callsites to `GameData.d(String)`. Most pass fixed IDs such as `vault`, `vault2`, `vault3`, `vault4` or `bag_of_holding`. The `ScriptedAction` path passes a dynamic string argument and opens the returned WorldContainer in CharacterWindow.

The Smali proves the generic dynamic route, but the exact in-game script/resource that passes `alchemy_chest` was not established in this pass. Repeated runtime invocation and user-visible cross-talk still require testing.

**F-022 update:** the collision is more specific than two same-ID objects merely existing in a list. The lookup method itself returns different physical objects on the first and subsequent calls for the same `alchemy_chest` ID. Both are mapped to the same canonical ItemManager owner. Severity remains Medium pending confirmation of the actual script trigger and runtime identity cross-talk.

---

## 227. Persistence snapshot coverage: physical reconciliation is absent by design

`ItemManagerPersistence.capture()`:
- iterates `ItemStatusManager.owners`;
- serializes OwnerToken ownerType/ownerId;
- serializes slot keys and ItemRecord fields;
- copies the `statuses` HashMap reference into RecordData;
- does not inspect `Items.itemList`, `stackUnits`, `CharacterInventory`, or physical MapContainer/WorldContainer slots;
- does not verify that a saved slot is still physically occupied by the recorded itemId;
- does not verify reverse coverage for physical non-stackables that have no ItemRecord.

This confirms the boundary already described in F-006/F-016:
- capture is a metadata snapshot, not a physical inventory audit;
- stale records can be serialized if they remain in ItemStatusManager;
- missing records are not repaired by capture;
- the correctness of the snapshot depends on transfer/removal bridges and explicit seed/bind paths having kept metadata synchronized before save.

The absence of reconciliation is not itself a new finding because the project architecture intentionally separates physical game inventory from ItemManager metadata. The known stale/orphan-record risks remain tracked by their existing findings.

---

## 228. Findings register update after §§220–227

| Finding | Update | Status |
|---|---|---|
| F-022 | Exact first-call/second-call behavior of duplicate `alchemy_chest` objects documented; first call returns populated second object, later calls return first object | Open, Medium; runtime trigger/cross-talk pending |
| F-023 | 30 ENB TMX files / 218 containers sampled; no duplicate integer coordinates found in sample; coordinate truncation remains a theoretical collision class | Open, conditional |
| F-016 | Per-level MapContainer owner retention is intentional-compatible with per-level save files; stale physical/metadata mismatch remains covered by F-016 | Open |
| F-012 | No change; ordinary load-time Hero binding gap remains separate | Open |
| F-017 | No change; Ground Loot pre-restore seeding order remains separate | Open |
| F-005 | No change; null/unknown restore does not clear prior records | Open |

New independent findings: **0**.

---

## 229. Контрольная версия после §§220–228

**Контрольный Smali:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.

**GitHub reference:** `knightdx91-alt/Exiled-kingdoms`, commit `dd2c5a93dc454c0c4581137b9117e72cda4c9196`; используется только как справочник. Выборка TMX не доказывает соответствие asset pack текущему APK.

**Документ:** продолжение ItemManager Full Technical Audit, §§71–229, версия v1.30.  
**Smali modifications:** нет.  
**APK build/runtime tests:** не выполнялись.

Новые findings: **0**. F-022 уточнён по фактической последовательности возврата объектов. F-023 остаётся открытым после расширенного, но не исчерпывающего map sample.


---

## 230. Архитектурное решение: InstanceId только для нестакаемого экипируемого снаряжения

**Дата:** 2026-11-17  
**Статус:** принято пользователем; реализация не начата  
**Control Smali:** `smali.zip`  
**SHA-256:** `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`

### 230.1. Изменение критерия

Ранее `ItemStatusManager.shouldSkipInstanceId(I)` пропускал неизвестные и стакуемые предметы, а также три явных ID-исключения. Остальные известные нестакаемые предметы могли получать ItemRecord независимо от категории.

Пользователь утвердил более узкое правило:

> InstanceId нужен только предмету, который не стакается и относится к экипируемому снаряжению персонажа.

Таким образом, `stackable == false` само по себе не является основанием для индивидуальной идентичности. Нестакаяемые квестовые/сюжетные/обычные предметы категории GENERAL не должны получать InstanceId.

### 230.2. Существующий helper в текущем Smali

В `net/fdgames/Rules/Item.smali:902` существует `public k()Z`.

Метод проверяет `Item.type` и возвращает true для enum типов:

- `WEAPON` (`Item$ItemType.c`);
- `SHIELD` (`.d`);
- `ARMOR_HEAD` (`.e`);
- `ARMOR_CHEST` (`.f`);
- `ARMOR_FEET` (`.g`);
- `ARMOR_LEGS` (`.h`);
- `ARMOR_ARMS` (`.i`);
- `RING` (`.m`);
- `BELT` (`.n`);
- `CLOAK` (`.o`);
- `NECKLACE` (`.p`).

Для `GENERAL` (`.b`), `POTION` (`.j`), `WAND` (`.k`), `KEY` (`.l`) и `SCROLL` (`.q`) метод возвращает false.

В контрольном ZIP найдено 12 invoke-call sites `Item.k()Z`: `CharacterWindow`, `CompanionItemDialog`, `GrimoireCompanionGearV5`, `GrimoireExchangeV5`, `GrimoireGearV5`, `CooldownCounterHooks`. Вызовы в окнах Hero/Companion Grimoire и Exchange подтверждают, что этот helper уже используется в игровом UI для определения экипируемой категории. Поэтому предпочтительно повторно использовать `Item.k()` в eligibility predicate, а не создавать дублирующий вручную список типов.

### 230.3. Предлагаемая централизованная eligibility

Концептуальная формула:

```text
shouldTrackInstanceId(itemId):
    item = Rules.c(itemId)

    if item == null:
        return false

    if item.stackable:
        return false

    if !item.k():
        return false

    return true
```

Текущий `ItemStatusManager` уже использует `Rules.c(I) -> Item` в `isKnownItem(I)` и `Rules.f(I) -> Boolean` в `isStackableItem(I)`. Точные сигнатуры подтверждены в текущем Smali. Конкретный патч должен повторно проверить порядок вызовов, null safety и register pressure; приведённая формула не является готовым Smali.

Единый критерий должен применяться через `shouldSkipInstanceId()` на всех путях:
- создание/чтение ItemRecord;
- persistence capture и restore;
- reward/grant bridges;
- MapContainer/WorldContainer;
- Ground Loot;
- Companion и Hero transfer paths.

### 230.4. Переклассификация предметов

| Предмет | Item type | Stackable | Новый InstanceId |
|---|---|---:|---:|
| Green Card (2621) | GENERAL | false | нет |
| Black Shard (2600) | GENERAL | false | нет |
| Black Shard (2601) | GENERAL | false | нет |
| Ankh of Life (2613) | GENERAL | false | нет |
| Нестакаяемое оружие | WEAPON | false | да |
| Нестакаяемая броня/щит | ARMOR_*/SHIELD | false | да |
| Нестакаяемое кольцо/пояс/плащ/ожерелье | RING/BELT/CLOAK/NECKLACE | false | да |
| Любой stackable | любая категория | true | нет |

Для Green Card, Black Shard и Ankh специальные исключения по ID больше не нужны по смыслу: они автоматически исключаются по `GENERAL`. Существующий `isIdentityExcluded()` пока не удалять до проверки всех call sites и старых сохранений.

### 230.5. Persistence и legacy data

Проверки capture и restore уже используют `shouldSkipInstanceId()`. После изменения центрального predicate старые записи для неэкипируемых категорий должны фильтроваться при обеих операциях. Дополнительно проверить live `getRecord()` cleanup: устаревшая запись в owner/slot может быть удалена из metadata, но физический предмет должен остаться нетронутым.

### 230.6. Пересмотр F-019 / Green Card grant

`Patching.a(I)V` выдаёт itemId `0xa3d` (2621, Green Card) при миграции старого save. Поскольку Green Card имеет тип GENERAL, этот grant не требует InstanceId и сам по себе не является пробелом ItemManager. Следовательно, F-019 в части Green Card закрывается как не относящийся к новой области индивидуальной идентичности. Другие вызовы `Patching` нужно классифицировать по `Item.k()` и stackability, прежде чем делать вывод о необходимости bridge.

Ранее подготовленный `ItemManager_LoadLifecycle_F005_F012_F019_patch_v1.zip` пользователем пока не установлен. Его Green Card registration portion требует пересмотра/удаления; F-005/F-012 должны оцениваться независимо от F-019.

### 230.7. Требуемые проверки перед патчем

1. Создание InstanceId для non-stackable WEAPON.
2. Создание InstanceId для SHIELD и каждого реально используемого ARMOR_* типа.
3. Создание InstanceId для RING, BELT, CLOAK, NECKLACE.
4. Отсутствие InstanceId у non-stackable GENERAL.
5. Отсутствие InstanceId у non-stackable WAND, KEY, POTION, SCROLL.
6. Отсутствие InstanceId у stackable предметов независимо от типа.
7. Сохранение InstanceId экипировки при переносах.
8. Capture/restore фильтруют неэкипируемые ItemRecords.
9. Legacy ItemRecord для GENERAL удаляется из metadata без физического удаления предмета.
10. Все reward/container/ground-loot/companion callsites соблюдают общий predicate.

**Smali changes:** нет.  
**Patch for this decision:** не создавался и не устанавливался.  
**APK build/runtime tests:** не выполнялись.

---

## 231. Findings register — влияние нового eligibility rule

| Finding / subcase | Обновление |
|---|---|
| F-019 / `Patching` itemId 2621 Green Card | Не требует InstanceId по новому правилу; subcase снимается с identity scope |
| F-019 / другие `Patching` grants | Остаются на классификацию по реальному item type + stackability |
| F-021 / explicit exclusions 2600, 2601, 2613 | Текущие ID-exclusions пока сохранены; после predicate будут логически избыточны, но не удалять до тестов |
| Persistence | Capture/restore уже проходят через `shouldSkipInstanceId`; после изменения predicate обязаны фильтровать неэкипируемые записи |
| Остальные findings | Не закрываются автоматически: каждый transfer/lifecycle finding остаётся в силе для eligible equipment |

Новые findings: **0**. Это изменение области учёта и критериев eligibility, а не новый дефект.


---

## 232. Реализация InstanceId eligibility: только non-stackable equipment

**Дата:** 2026-11-17  
**Контрольный Smali:** `smali.zip`  
**SHA-256:** `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`  
**Patch:** `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip`  
**Patch SHA-256:** `9f7e52bfaa65f8e2fa796655aa920f0b0cd63a2609f3e47ada925f5482423c55`

### 232.1. Изменённые файлы

Только два файла:

1. `smali/net/fdgames/mod/ItemStatusManager.smali`
2. `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali`

Новые классы не создавались. Оригинальные `Rules.Item`, `Items`, контейнеры и игровые методы добавления/удаления предметов не изменялись.

### 232.2. Новый центральный критерий

Добавлен helper `ItemStatusManager.isEquipmentItem(I)Z`:

1. получает объект через проверенный `Rules.c(I) -> Rules.Item`;
2. если объект отсутствует, возвращает false;
3. вызывает существующий `Rules.Item.k()Z`;
4. возвращает результат проверки экипируемой категории.

`shouldSkipInstanceId(I)` теперь допускает InstanceId только если:

- `isEquipmentItem(itemId) == true`;
- `isStackableItem(itemId) == false`.

Проверка equipment выполняется первой. Для неизвестного itemId helper возвращает false и до `Rules.f(I)` выполнение не доходит. Это сохраняет null safety и не делает лишний повторный lookup `Rules.c(I)`.

### 232.3. Почему используется `Item.k()Z`

В контрольном Smali метод `Rules.Item.k()Z` уже проверяет категории:

- `WEAPON`;
- `SHIELD`;
- `ARMOR_HEAD`;
- `ARMOR_CHEST`;
- `ARMOR_FEET`;
- `ARMOR_LEGS`;
- `ARMOR_ARMS`;
- `RING`;
- `BELT`;
- `CLOAK`;
- `NECKLACE`.

Он возвращает false для `GENERAL`, `POTION`, `WAND`, `KEY`, `SCROLL` и остальных типов.

В текущем `items.txt` обнаружены категории: `POTION`, `SCROLL`, `SHIELD`, `WEAPON`, `armor_arms`, `armor_chest`, `armor_feet`, `armor_head`, `armor_legs`, `belt`, `cloak`, `general`, `necklace`, `ring`. Все используемые категории экипировки покрываются `Item.k()`.

### 232.4. Persistence и transfer boundaries

`ItemManagerPersistence.capture()` и `restore()` уже вызывают `shouldSkipInstanceId()`. Поэтому новый критерий автоматически применяется к обеим границам без отдельных патчей persistence.

Основной `ItemStatusManager.getRecord()` также вызывает `shouldSkipInstanceId()` до чтения/создания ItemRecord. При неeligible предмете он очищает только metadata текущего owner/slot через `clearSlot`; физический предмет не удаляется.

Следовательно, вызовы из reward bridges, seed helpers, container transfer и Ground Loot, которые используют общие методы ItemStatusManager, подчиняются тому же правилу. В рамках этого патча их callsites не менялись.

### 232.5. Physical Audit

`ItemManagerPhysicalAudit` теперь различает:

- `UNKNOWN_ITEM_NO_RECORD`;
- `STACKABLE_NO_RECORD`;
- `NON_EQUIPMENT_NO_RECORD`;
- `MISSING_OR_STALE_RECORD`;
- существующую запись.

Старый диагноз `IDENTITY_EXCLUDED_NO_RECORD` заменён на `NON_EQUIPMENT_NO_RECORD`, поскольку отсутствие InstanceId больше не основано на трёх отдельных itemId.

`isIdentityExcluded(I)Z` оставлен в `ItemStatusManager` как неиспользуемый legacy helper для минимизации риска удаления API. В новом eligibility predicate он не вызывается; в текущем полном Smali после патча других callsites на него нет.

### 232.6. Ожидаемая классификация

| Item | Type | Stackable | Expected InstanceId |
|---|---|---:|---:|
| Green Card 2621 | GENERAL | false | no |
| Black Shard 2600/2601 | GENERAL | false | no |
| Ankh of Life 2613 | GENERAL | false | no |
| Non-stackable weapon | WEAPON | false | yes |
| Non-stackable shield | SHIELD | false | yes |
| Non-stackable armor | ARMOR_* | false | yes |
| Non-stackable ring/belt/cloak/necklace | equipment type | false | yes |
| Any stackable item | any | true | no |
| Non-stackable potion/scroll/general/key | non-equipment | false | no |

### 232.7. Static validation performed

- Контрольный архив SHA-256 совпал с ADR.
- Подтверждены сигнатуры `Rules.c(I) -> Rules.Item`, `Rules.f(I) -> Boolean`, `Rules.Item.k()Z`.
- Проверены новые invoke targets и переходы по labels в изменённых методах.
- Проверено, что `ItemManagerPersistence` продолжает использовать общий `shouldSkipInstanceId()`.
- ZIP integrity: `testzip() == None`.
- ZIP содержит ровно два изменённых Smali-файла.

**Не выполнено:** Apktool assembly, APK build, runtime tests. Статическая проверка не равна успешной сборке.

### 232.8. Runtime acceptance tests

1. Добавить non-stackable WEAPON и убедиться, что создаётся один InstanceId.
2. Повторить для SHIELD и используемых ARMOR_*.
3. Повторить для RING, BELT, CLOAK, NECKLACE.
4. Добавить Green Card, Black Shard, Ankh и другой non-stackable GENERAL: InstanceId не создаётся.
5. Проверить non-stackable POTION/SCROLL/KEY, если такие записи есть в текущих Rules.
6. Проверить stackable предмет: InstanceId не создаётся.
7. Переместить экипировку между Hero, Companion и контейнером: InstanceId сохраняется.
8. Сохранить/загрузить экипировку и убедиться, что InstanceId сохраняется.
9. Проверить старую/тестовую persistence-запись для GENERAL: metadata отбрасывается, физический предмет остаётся на месте.
10. Проверить Physical Audit: неэкипируемые предметы показываются как `NON_EQUIPMENT_NO_RECORD`.
11. Проверить GainItem и Patching Green Card grant: отсутствие InstanceId ожидаемо.
12. Проверить отсутствие VerifyError/Crash после установки.

**Статус:** patch prepared, not installed, not runtime-tested.

---

## 233. Findings register — после внедрения eligibility predicate в patch

| Finding / subcase | Статус после подготовки patch |
|---|---|
| F-019 / `Patching` itemId 2621 Green Card | Закрывается в части InstanceId: GENERAL не eligible. Runtime тест не нужен для identity eligibility; проверка миграционного grant остаётся игровой функциональностью |
| F-019 / другие `Patching` grants | Требуют item-by-item классификации через `Item.k()` и stackability |
| F-021 / explicit exclusions 2600, 2601, 2613 | Функционально перекрываются новым predicate; legacy helper оставлен, runtime verification pending |
| Persistence filtering | Центральный predicate подключён к существующим capture/restore callsites; runtime acceptance pending |
| F-025 | Не закрывается этим патчем. Текущая защита ContainerSeedRegistry и поздние добавления предметов требуют отдельного lifecycle test |
| F-024 | Не закрывается |
| F-005 / F-012 | Не закрываются этим патчем; ранее подготовленный load-lifecycle patch не смешивать с этим изменением |

Новые findings: **0**. Это реализация принятого изменения области InstanceId, а не новый дефект.