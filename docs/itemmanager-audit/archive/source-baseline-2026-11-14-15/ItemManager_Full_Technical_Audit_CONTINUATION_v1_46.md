# ItemManager Full Technical Audit — Continuation v1.46

**Этап:** `03_AUDIT_HANDOFF_v1_45.md`, следующий пункт после v1.45: полный census `Reward.b()` / `RewardTable.b()` и проверка регистрации non-stackable reward  
**Разделы:** §§438–445  
**Контрольный архив:** `smali.zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Размер:** 5,618,137 bytes  
**ZIP integrity:** `testzip()` = OK; 4 934 entries; 4 717 Smali; 80 файлов `smali/net/fdgames/mod/`  
**Изменение Smali:** нет  
**APK build / DEX verification / runtime:** не выполнялись

---

## 438. Область проверки и контрольная база

Проверка выполнена Python-сканированием всех `.smali` внутри контрольного ZIP. SHA-256 совпал с handoff v1.45 и контрольной базой предыдущих этапов.

Проверены:

- `smali/net/fdgames/Rules/Reward.smali`;
- `smali/net/fdgames/Rules/RewardTable.smali`;
- `smali/net/fdgames/Rules/Rules.smali`;
- `smali/net/fdgames/GameWorld/DynamicQuest.smali`;
- `smali/e/a/d/d.smali`;
- `smali/net/fdgames/GameWorld/Quest.smali`;
- `smali/net/fdgames/GameEntities/Helpers/Items.smali`;
- `smali/net/fdgames/mod/RewardItemIdentityBridge.smali`;
- `smali/net/fdgames/mod/ItemStatusManager.smali`;
- `smali/net/fdgames/mod/ItemOwnerRegistry.smali`.

Глобальный поиск выполнялся по полным дескрипторам методов, а не по короткому имени `b`, чтобы не смешивать одноимённые обфусцированные методы.

В ZIP отсутствуют `data/rules/rewards/*.txt`, `items.txt` и игровые rule/data assets. Поэтому состав реальных таблиц наград и stackability конкретных itemId этим этапом не подтверждаются.

## 439. Полный census reward-вызовов

Найдено следующее количество прямых invoke-ссылок:

| Дескриптор | Прямых callsites | Место |
|---|---:|---|
| `Reward;->b()V` | 1 | `Rules/RewardTable.smali`, строка 233 |
| `RewardTable;->b(I)V` | 1 | `Rules/Rules.smali`, строка 2721 |
| `Rules;->b(String,I)V` | 1 | `GameWorld/DynamicQuest.smali`, строка 1160 |
| `RewardTable;-><init>(String)V` | 3 | `Rules/Rules.smali`, строки 2544, 2554, 2564 |

Три таблицы, создаваемые при `Rules.Load()`:

1. `gold`;
2. `potions`;
3. `mercian_armor`.

Других прямых invoke-ссылок на перечисленные reward-методы в контрольном ZIP не найдено.

`DynamicQuest$1.smali` содержит `EnclosingMethod = DynamicQuest.a()V`, но не содержит дополнительного invoke `DynamicQuest.a()V`. Это метаданные вложенного класса, а не четвёртый gameplay callsite.

## 440. Загрузка RewardTable и формат регистрации наград

`Rules.Load()` создаёт `Rules.i` как `ArrayList`, затем добавляет в него три `RewardTable` с ID `gold`, `potions` и `mercian_armor`.

`RewardTable.<init>(String)` формирует путь:

`data/rules/rewards/<id>.txt`

Далее constructor:

1. читает файл как строку;
2. разбивает его по строкам;
3. начинает обработку со второй строки, пропуская заголовок;
4. разбивает строку по табуляции;
5. создаёт `Reward`;
6. первое поле преобразует в `Reward.level`;
7. второе поле преобразует в `Reward.item_id`;
8. добавляет объект в `RewardTable.rewards`.

Таким образом, в Smali подтверждён формат регистрации: `level` + `item_id`. Реальные строки reward-файлов в текущем ZIP отсутствуют, поэтому нельзя достоверно перечислить награды, проверить повторяющиеся уровни или установить, какие положительные itemId являются non-stackable.

## 441. Полная цепочка выдачи DynamicQuest reward

Подтверждённая статическая цепочка:

`e/a/d/d.smali` → `DynamicQuest.a()V` → `Rules.b(String,I)V` → `RewardTable.b(I)V` → `Reward.b()V` → `RewardItemIdentityBridge.onRewardAdded(...)`.

### 441.1. Единственный вход в Rules reward dispatcher

Единственный callsite `Rules.b(String,I)V` найден в `DynamicQuest.a()V`:

- `DynamicQuest.rewardTable` передаётся как первый аргумент;
- `DynamicQuest.difficulty_level` — как второй.

`Rules.b(String,I)V` проходит по `Rules.i`, сравнивает `RewardTable.id` с переданным ID и вызывает `RewardTable.b(level)` для совпавшей таблицы. После обхода таблиц метод отдельно начисляет игроку `70 * level` XP и пишет соответствующую запись в GameLog.

### 441.2. Вход из обработчика DynamicQuest

Реальные invoke-вызовы `DynamicQuest.a()V` найдены в `e/a/d/d.smali` в двух ветвях одного обработчика:

- ветвь item-delivery: `Quest.e()Z` возвращает true только при `questType == 2`; перед выдачей проверяется наличие требуемого предмета, после награды предмет удаляется;
- ветвь обычного завершения: `Quest.d()Z` возвращает true только при `questType == 1`.

Проверки `questType == 2` и `questType == 1` взаимоисключающие. Два invoke в одном обработчике не означают, что обе ветви штатно выдают награду подряд для одного quest object.

Перед обработкой обработчик требует, чтобы `DQ_<id>` имел значение `50`. `DynamicQuest.a()` устанавливает этот variable в `100` до вызова `Rules.b(...)`. Поэтому при последующей обработке того же DynamicQuest исходный gate `DQ_<id> == 50` уже не проходит. Статически это ограничивает повторную выдачу через данный обработчик. Отдельный runtime-тест повторного входа не выполнялся.

## 442. `RewardTable.b(I)V`: выбор записи по уровню

Метод проходит по `rewards` и сравнивает `Reward.level` с переданным уровнем.

При первом совпадении он:

1. вызывает `Reward.b()`;
2. переходит к завершению метода;
3. возвращается.

Следовательно, метод обрабатывает первую найденную запись для данного уровня, а не все записи с одинаковым `level`.

Это свойство кода подтверждено статически. Является ли оно проблемой данных, установить нельзя: `data/rules/rewards/*.txt` отсутствуют, и наличие нескольких строк с одинаковым уровнем не проверено.

`RewardTable.a(I)String`, используемый для отображения описания, также возвращает первую найденную запись с совпадающим уровнем. Отображение и выдача, таким образом, используют одинаковый принцип first-match.

## 443. `Reward.b()V`: физическая вставка и регистрация ItemManager

Для положительного `Reward.item_id` метод выполняет:

1. получает `GameData.backpack`;
2. сохраняет `Items.b()` как предполагаемый destination slot;
3. вызывает `Items.a(item_id)`;
4. проверяет boolean результата;
5. только при успешной вставке вызывает `RewardItemIdentityBridge.onRewardAdded(backpack,itemId,slot)`.

`Items.b()` возвращает первый физически пустой слот в диапазоне `0..19`; если свободного слота нет, возвращает `-1`.

`Items.a(I)Z` делегирует в `Items.a(II)Z` с количеством `1`. Для non-stackable item этот путь вставляет предмет в первый пустой слот. Поэтому слот, захваченный до вставки через `Items.b()`, соответствует фактическому destination slot при штатном синхронном выполнении.

Если backpack заполнен и non-stackable item не может быть вставлен:

- `Items.a(item_id)` возвращает false;
- `RewardItemIdentityBridge` не вызывается;
- `Reward.b()` не передаёт статус неудачи вызывающему коду;
- `RewardTable.b()` не получает результат вставки и не делает retry.

Отрицательный `item_id` обрабатывается отдельно как золото: используется модуль значения, вызывается `Player.s(amount)` и добавляется запись в GameLog. Эта ветка не создаёт предмет и не требует InstanceId.

## 444. `RewardItemIdentityBridge`: проверка non-stackable и создание InstanceId

`RewardItemIdentityBridge.onRewardAdded(Items,itemId,slot)` выполняет следующие проверки:

1. `Items` не null;
2. `slot >= 0`;
3. `itemId > 0`;
4. `ItemStatusManager.isStackableItem(itemId)` возвращает false;
5. физическое содержимое `Items.d(slot)` совпадает с `itemId`.

После этого bridge:

1. связывает переданный backpack object с canonical owner `HERO:PLAYER` через `ItemOwnerRegistry.bindItems()`;
2. получает canonical owner token;
3. вызывает `ItemStatusManager.getInstanceId(items,slot,itemId)`.

`isStackableItem()` делегирует в `Rules.f(itemId)`. Stackable reward намеренно не получает индивидуальный InstanceId. Для eligible non-stackable reward bridge обращается к `getInstanceId()` уже после успешной физической вставки и проверки destination slot.

`ItemStatusManager.getRecord()` дополнительно применяет `shouldSkipInstanceId(itemId)`. Поэтому отдельные исключённые ID не получают InstanceId даже если не попали под обычный stackable-флаг.

### 444.1. Повторная проверка F-016: stale record на пустом физическом слоте

В `RewardItemIdentityBridge` нет предварительного вызова `ItemStatusManager.clearSlot(items,slot)`.

Текущая реализация `getRecord()`:

- при отсутствии записи создаёт новый `ItemRecord`;
- при несовпадении сохранённого `itemId` с новым `itemId` пишет mismatch diagnostic и заменяет запись;
- при совпадении `itemId` возвращает существующий `ItemRecord` без создания нового InstanceId.

Следовательно, условие из v1.42 §414 подтверждается на текущем контрольном архиве:

1. физический слот пуст;
2. в owner-map осталась orphan/stale запись;
3. `ItemRecord.itemId` совпадает с новым non-stackable reward;
4. reward занимает этот физический слот;
5. bridge вызывает `getInstanceId()` без `clearSlot()`;
6. старый InstanceId может быть принят новым физическим предметом.

Это условный риск, зависящий от существования stale record. Сам факт регулярного возникновения такого состояния не доказан. Результат относится к F-016; новый finding не создаётся.

## 445. Итоги этапа и статус findings

### STATIC-CONFIRMED

1. В контрольном ZIP найден один прямой callsite `Reward.b()V`, один `RewardTable.b(I)V` и один `Rules.b(String,I)V`.
2. Gameplay-вход в reward dispatcher находится в `DynamicQuest.a()V`.
3. При загрузке Rules создаются три reward table: `gold`, `potions`, `mercian_armor`.
4. RewardTable читает `data/rules/rewards/<id>.txt`, пропускает первую строку и парсит `level` / `item_id`.
5. `RewardTable.b(I)V` вызывает только первую запись с совпадающим уровнем.
6. Для положительного itemId `Reward.b()` вставляет предмет в Hero backpack и вызывает identity bridge только после успешной вставки.
7. Bridge регистрирует только non-stackable item, проверяет фактический destination slot и связывает backpack как `HERO:PLAYER`.
8. При полном backpack неуспешная вставка не вызывает identity bridge; reward API не возвращает caller-у статус неудачи.
9. Reward bridge не очищает stale ItemRecord перед `getInstanceId()`, поэтому условие F-016 из v1.42 §414 остаётся актуальным.
10. Ветка отрицательного itemId выдаёт золото и не создаёт ItemRecord.

### Findings

- **F-016:** остаётся Open. Reward bridge — подтверждённый статический путь, где отсутствие `clearSlot()` позволяет повторно использовать stale record при совпадении itemId. Достижимость orphan record в конкретном runtime-сценарии не доказана.
- **F-019:** остаётся Open. Этот этап подтверждает identity bridge для DynamicQuest reward, но не закрывает остальные grant paths, в частности Shop purchase через `Player.q()` / `CharacterSheet.a()`, описанный в v1.42 §415.
- **Новые findings:** не создавались.
- **F-026:** не затрагивался; Companion TAKE ALL не включать в сценарии.

### UNRESOLVED / NOT TESTED

- Содержимое `data/rules/rewards/*.txt`, реальные reward itemId и stackability.
- Наличие нескольких записей с одинаковым level в одной reward table.
- Runtime выдача non-stackable DynamicQuest reward и проверка InstanceId.
- Runtime поведение при полном Hero backpack.
- Повторный вход в DynamicQuest completion handler в реальной игре.
- Достижимость stale record с совпадающим itemId на свободном слоте.
- Сборка APK и DEX/ART verification не выполнялись.

### Следующий этап

Пункт 6 handoff: полный census callsites очистки stale slots (`clearSlot`, reset/purge и связанные пути) в сравнении с reuse-путями F-016. Отдельно проследить Reward bridge, который вызывает `getInstanceId()` без предварительного `clearSlot()`, и проверить, какие пути способны оставить orphan record на физически пустом слоте.

---

*Документ фиксирует статический аудит текущего Smali. Он не является подтверждением runtime-тестирования или успешной сборки APK.**Документ фиксирует статический аудит текущего Smali. Он не является подтверждением runtime-тестирования или успешной сборки APK.*