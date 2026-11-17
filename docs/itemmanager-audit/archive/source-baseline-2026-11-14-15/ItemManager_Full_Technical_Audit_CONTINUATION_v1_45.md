# ItemManager Full Technical Audit — Continuation v1.45

**Этап:** handoff `03_AUDIT_HANDOFF.md`, `next_actions` пункт 4  
**Разделы:** §§430–437  
**Контрольный архив:** `smali.zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**ZIP integrity:** `testzip()` = OK; 4 934 entries; 4 717 Smali; 80 файлов `smali/net/fdgames/mod/`  
**Изменение Smali:** нет  
**APK build / DEX verification / runtime:** не выполнялись

---

## 430. Область проверки и контрольная база

Повторно проверен пункт 4 из `03_AUDIT_HANDOFF.md`:

> `ShopSaleItemRecordBridge.removeSoldItem` vs `Items.f(I)V` / `Items.i(I)V` при дублирующихся `itemId` в нескольких non-stackable слотах.

Проверены непосредственно в контрольном ZIP:

- `smali/net/fdgames/mod/ShopSaleItemRecordBridge.smali`;
- `smali/net/fdgames/GameEntities/Helpers/Items.smali`;
- `smali/e/a/d/e/h.smali` — вызов и цикл продажи;
- `smali/net/fdgames/mod/ItemOwnerRegistry.smali`;
- `smali/net/fdgames/mod/ItemStatusManager.smali`;
- `smali/net/fdgames/GameEntities/Final/Player.smali` — привязка Hero backpack.

SHA-256 архива совпадает с handoff. Проверка выполнена по содержимому актуального ZIP, а не по историческому README или справочному репозиторию.

## 431. `ShopSaleItemRecordBridge.removeSoldItem(Items, int, int, int)`

Фактическая последовательность метода:

1. `ItemOwnerRegistry.bindItems(items, "HERO", "PLAYER")`.
2. `Items.f(itemId)` — поиск первого слота, содержащего переданный `itemId`.
3. Если слот найден, `ItemStatusManager.clearSlot(ownerToken, slot)`.
4. Если canonical owner token не получен, fallback вызывает `clearSlot(items, slot)`.
5. `Items.i(itemId)` — обычное физическое удаление одного предмета по ID.

Bridge не передаёт физическому удалению выбранный слот. Его второй и третий целочисленные параметры (`p2`, `p3`) в методе не читаются.

`ItemStatusManager.clearSlot()` разрешает переданный объект через `ItemOwnerRegistry.resolveOwner()`, затем удаляет запись из owner-map по конкретному индексу слота. Следовательно, когда bridge передаёт canonical `OwnerToken`, очищается запись именно из канонического `HERO:PLAYER` owner.

## 432. Реальная семантика `Items.f(I)I`

Метод сканирует слоты с индексами `0..19` по возрастанию:

- читает `Items.d()[slot]`;
- при первом совпадении с `itemId` сразу возвращает индекс;
- если совпадений нет, возвращает `-1`.

Метод не ищет InstanceId и не выбирает конкретный физический экземпляр по дополнительному признаку. При нескольких одинаковых `itemId` всегда возвращается первый занятый слот.

## 433. Реальная семантика `Items.i(I)V`

Метод также сканирует слоты `0..19` по возрастанию и останавливается на первом совпадении с `itemId`.

Дальше:

- если предмет stackable и `stackUnits[slot] > 1`, количество уменьшается на единицу, слот остаётся занятым;
- иначе `itemList[slot]` и `stackUnits[slot]` обнуляются;
- после обработки первого совпадения метод сразу возвращается.

Внутренний вызов `Items.i()V` только инициализирует `stackUnits`, если массив ещё отсутствует. Он не сортирует и не перемещает предметы между слотами. Поэтому предварительный поиск bridge и последующий поиск в `Items.i(itemId)` используют один и тот же порядок слотов, если между ними не происходит внешняя мутация инвентаря.

## 434. Callsite продажи в `e/a/d/e/h.smali`

Единственный найденный callsite `ShopSaleItemRecordBridge.removeSoldItem()` находится в private `a(I)V`.

Для ветки `LootableType.SHOP`:

1. Метод получает выбранный `itemId` через `v()`.
2. Количество продажи передаётся в `p1`.
3. Цикл начинается с `v0 = 1` и выполняется, пока `v0 <= p1`.
4. На каждой итерации заново получает `GameData.backpack`.
5. Вызывает `removeSoldItem(backpack, itemId, Y0, v0)`.
6. Увеличивает `v0` и повторяет поиск/очистку/физическое удаление.

`Y0` — выбранный UI-индекс слота. `v0` — счётчик итерации продажи. Оба значения передаются bridge, но bridge их не использует.

Таким образом, при продаже нескольких экземпляров одного `itemId` поиск не выполняется один раз с сохранением старого индекса. Каждая итерация заново находит первый оставшийся физический экземпляр.

## 435. Проверка сценария с одинаковыми itemId и разными InstanceId

Рассмотрим Hero backpack:

| Слот | itemId | InstanceId |
|---:|---:|---|
| 2 | 500 | A |
| 7 | 500 | B |
| 12 | 500 | C |

Все три предмета non-stackable и физически занимают отдельные слоты.

**Первая итерация продажи:**

- `Items.f(500)` возвращает слот 2;
- bridge очищает ItemRecord слота 2, то есть InstanceId A;
- `Items.i(500)` очищает физический слот 2.

**Вторая итерация:**

- `Items.f(500)` теперь возвращает слот 7;
- bridge очищает ItemRecord слота 7, то есть InstanceId B;
- `Items.i(500)` очищает физический слот 7.

**Третья итерация:**

- поиск возвращает слот 12;
- очищается запись InstanceId C;
- физически удаляется слот 12.

При такой последовательности ItemRecord не смещается на другой предмет и не остаётся привязанным к уже освобождённому слоту.

### Ограничение выбора конкретного экземпляра

UI передаёт индекс выбранного слота `Y0`, но bridge его игнорирует. И физическое удаление `Items.i(itemId)` также не использует `Y0`: оно удаляет первый слот с данным ID.

Поэтому если пользователь выбрал, например, слот 7, а такой же `itemId` уже находится в слоте 2, vanilla-путь удалит слот 2. Это может означать, что фактически продаётся не тот физический экземпляр, который пользователь выбрал.

Однако ItemManager синхронизирован с фактическим vanilla-удалением: bridge очищает запись слота 2, а не ошибочно очищает запись выбранного слота 7. Это **не является подтверждённой потерей InstanceId или рассинхронизацией ItemRecord**. Это отдельное ограничение семантики продажи по `itemId`, существующее на уровне UI/vanilla removal path.

Чтобы продавать строго выбранный non-stackable экземпляр, потребовалось бы отдельное изменение самого пути продажи: физическое удаление по slot, а не по itemId. В рамках этого аудита такое изменение не предлагается.

## 436. Owner binding и итоговая оценка

`ShopSaleItemRecordBridge` явно привязывает backpack к `HERO:PLAYER` до очистки ItemRecord. `ItemOwnerRegistry.bindItems()` получает canonical owner token и вызывает `ItemOwnerMigration.migrate()` для переноса legacy-записей, созданных до стабильной привязки.

Дополнительно в `Player.y0()` текущего архива присутствует привязка `GameData.backpack` к `HERO:PLAYER`. Таким образом, sale bridge не полагается только на то, что обычная инициализация уже успела выполнить binding.

**STATIC-CONFIRMED:**

- `Items.f(itemId)` и `Items.i(itemId)` используют первый совпадающий слот.
- Bridge очищает ItemRecord этого же первого слота до физического удаления.
- При повторной продаже одного `itemId` цикл заново ищет следующий первый совпадающий слот.
- Для нескольких non-stackable предметов с одинаковым `itemId` записи разных InstanceId очищаются поочерёдно в соответствии с фактически удаляемыми слотами.
- Параметры `Y0` и счётчик итерации bridge игнорирует.
- Единственный найденный callsite bridge находится в Shop sale branch `e/a/d/e/h.smali`.
- Новая подтверждённая ошибка ItemManager в этой последовательности не обнаружена.

**UNRESOLVED / NOT TESTED:**

- Runtime-продажа нескольких non-stackable экземпляров с одинаковым `itemId` не выполнялась в рамках этого этапа.
- Не проверено поведение пользовательского интерфейса при выборе второго или третьего экземпляра с тем же ID.
- Не проверено поведение при исключении/аварийном прерывании между `clearSlot()` и `Items.i(itemId)`.
- Наличие фактических игровых предметов с одинаковым `itemId` и разными InstanceId в тестовой сборке должно подтверждаться runtime-сценарием и данными текущих rules-файлов.

**Finding:** новый finding не открывается. Статический результат согласуется с ранее записанным анализом v1.17, §109.2–109.3, но повторно подтверждён на контрольном архиве `1281c5f1…`.

## 437. Runtime-регрессия и следующий шаг handoff

Рекомендуемый runtime-тест продажи:

1. Подготовить два или три non-stackable предмета одного `itemId` в разных слотах Hero backpack.
2. Убедиться по ItemManager diagnostics, что у них разные InstanceId.
3. Продать один экземпляр, выбрав не первый слот с этим `itemId`.
4. Проверить, какой физический слот удалён vanilla-кодом и какая запись InstanceId очищена.
5. Продать оставшиеся экземпляры по одному.
6. Проверить отсутствие stale ItemRecord для пустых слотов и сохранение записей оставшихся предметов.

Этот тест одновременно покажет известное ограничение выбора по ID и подтвердит, что ItemManager следует фактическому удалению.

### Handoff после v1.45

- `last_completed_section`: §437 (v1.45).
- `current_section`: нет.
- `control_archive`: `smali.zip`.
- `control_sha256`: `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.
- `scope_completed`: `ShopSaleItemRecordBridge.removeSoldItem()`, `Items.f(I)I`, `Items.i(I)V`, sale loop в `e/a/d/e/h.smali`, canonical Hero backpack binding.
- `new_class_ids / new_method_ids / new_callsite_ids / new_hook_ids`: нет.
- `findings_changed`: новых findings нет; F-026 не затрагивался.
- `confirmed_facts`: последовательное удаление дублирующихся itemId очищает соответствующие ItemRecord в порядке фактического удаления.
- `unresolved`: runtime-продажа non-stackable предметов; UI-выбор конкретного InstanceId при дублирующемся itemId.
- `runtime_tests`: не выполнялись на этом этапе.
- `build_status`: Smali не менялся; APK не собирался; DEX/ART verification не выполнялась.

**Следующие действия по исходному handoff:**

1. Пункт 5: проверить все вызовы `Reward.b()` / `RewardTable.b()` и фактическую регистрацию non-stackable reward. Текущий handoff указывает один найденный callsite: `DynamicQuest.a()V`.
2. Пункт 6: проверить callsites очистки stale-слотов относительно reuse-пути F-016, включая `Reward` bridge без `clearSlot`.
3. Пункт 7: runtime-регрессии: DynamicQuest non-stackable reward; reward при полном backpack; покупка non-stackable; продажа non-stackable; fresh load → companion page → STORE. Companion TAKE ALL не включать.
4. Пункт 8: обновить README-навигацию и перечень доступных файлов аудита.

---

*Документ фиксирует статический аудит текущего Smali. Он не является подтверждением runtime-тестирования или успешной сборки APK.**Документ фиксирует статический аудит текущего Smali. Он не является подтверждением runtime-тестирования или успешной сборки APK.*