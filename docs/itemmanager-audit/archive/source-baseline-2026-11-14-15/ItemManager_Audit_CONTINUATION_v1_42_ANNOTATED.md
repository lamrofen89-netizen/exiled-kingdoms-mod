# ItemManager Full Technical Audit — Continuation v1.42

**Контрольная Smali-сборка:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Объём контрольного ZIP:** 5,618,137 bytes; 4,934 entries; 4,717 Smali files.  
**Область этапа:** §§412–418.  
**Изменение кода:** нет.  
**APK build/runtime test:** не выполнялись.

---

## 412. RewardTable: фактический путь выдачи награды

### 412.1. Чтение таблицы

`net/fdgames/Rules/RewardTable.smali`, constructor `<init>(String)`:

- читает `data/rules/rewards/<id>.txt`;
- разбивает строки по `\n`, пропускает первую строку;
- для каждой последующей строки создаёт `Reward`;
- первое поле парсит в `Reward.level`;
- второе поле парсит в `Reward.item_id`;
- добавляет Reward в `RewardTable.rewards`.

`RewardTable.a(I)String` ищет первую запись с совпадающим level и возвращает `Reward.a()` для отображения текста награды.

`RewardTable.b(I)V` ищет запись с совпадающим level и вызывает `Reward.b()V`. Метод не обрабатывает результат выдачи, поскольку `Reward.b()` имеет тип `void`.

### 412.2. Gameplay callsite

Единственный найденный вызов `Rules.b(String,int)V`, ведущий к `RewardTable.b(int)`, расположен в:

- `net/fdgames/GameWorld/DynamicQuest.smali`
- `DynamicQuest.a()V`, около строки 1160 контрольного файла.

Последовательность в `DynamicQuest.a()`:

1. устанавливает dynamic quest variable `DQ_<id>` в `100`;
2. передаёт `rewardTable` и `difficulty_level` в `Rules.b(String,int)`;
3. помечает DynamicQuest завершённым через `a(true)`;
4. формирует текст `QUEST_COMPLETED` / `RECEIVE_REWARD` и показывает диалог.

Следовательно, Reward выдаётся непосредственно при выполнении `DynamicQuest.a()`, до показа итогового диалога. Диалог не является подтверждением, которое позднее запускает выдачу.

**Ограничение:** фактические файлы `data/rules/rewards/*.txt` отсутствуют в контрольном Smali ZIP. Конкретные itemId, уровни и состав reward tables этим этапом не подтверждены.

---

## 413. `Reward.b()` — физическое добавление награды и вызов identity bridge

Файл: `net/fdgames/Rules/Reward.smali`, метод `b()V`, строки около 76–134.

Для положительного `item_id` метод:

1. получает `GameData.backpack`;
2. сохраняет результат `Items.b()` как предполагаемый destination slot;
3. вызывает `Items.a(item_id)`;
4. только при успешном добавлении вызывает `RewardItemIdentityBridge.onRewardAdded(backpack,itemId,slot)`.

`Items.b()` проверен отдельно: обходит индексы 0–19, возвращает первый физически пустой слот; если свободного слота нет, возвращает `-1`.

Для отрицательного `item_id` метод трактует модуль значения как количество золота, вызывает `Player.s(amount)` и пишет запись в GameLog. Эта ветка не создаёт предмет и не требует InstanceId.

### 413.1. Stackable и non-stackable reward

`RewardItemIdentityBridge.onRewardAdded(Items,itemId,slot)` проверяет:

- Items не null;
- slot не отрицательный;
- itemId положительный;
- `ItemStatusManager.isStackableItem(itemId)` возвращает false;
- физический слот после добавления содержит тот же itemId.

Затем bridge связывает конкретный backpack object с `HERO:PLAYER` через `ItemOwnerRegistry.bindItems()` и вызывает `ItemStatusManager.getInstanceId(items,slot,itemId)`.

Stackable rewards намеренно пропускаются. Если reward добавился в существующий stack, отдельный InstanceId не создаётся.

### 413.2. Условия корректности destination slot

Сохранённый до добавления индекс корректен для non-stackable вставки при штатной реализации `Items.a(I)`: такой предмет занимает первый свободный слот, который до вставки возвращает `Items.b()`.

После добавления bridge повторно читает физический слот и сравнивает itemId. Если предмет не находится в ожидаемом слоте, bridge прекращает работу и не создаёт запись в другом месте наугад.

`Reward.b()` не содержит отдельного fallback на Ground Loot. Если `Items.a(itemId)` возвращает false, вызов bridge пропускается. `RewardTable.b()` не получает статус неудачи от `Reward.b()` и не выполняет повторную выдачу. Это наблюдение о vanilla reward flow, а не самостоятельный ItemManager finding; фактическое игровое влияние зависит от заполненности backpack и конкретной reward table.

---

## 414. Reward bridge и stale destination metadata: уточнение F-016

`RewardItemIdentityBridge` перед `getInstanceId()` не вызывает `ItemStatusManager.clearSlot(items,slot)`.

Проверка `ItemStatusManager.getRecord()` показывает:

- если в destination slot нет записи, при `create=true` создаётся новый ItemRecord;
- если запись есть и её `itemId` отличается от нового физического предмета, старая запись логируется как mismatch и заменяется новой;
- если запись уже содержит тот же `itemId`, она считается существующей и возвращается без создания нового InstanceId.

Отсюда следует условный сценарий:

1. физический слот Hero backpack пуст, но в ItemStatusManager осталась запись от прежнего предмета;
2. запись имеет тот же itemId, что и новый non-stackable Reward;
3. `Items.b()` выбирает этот свободный физический слот;
4. `Items.a(itemId)` помещает туда новый физический предмет;
5. `RewardItemIdentityBridge` вызывает `getInstanceId()` без предварительного `clearSlot()`;
6. старый ItemRecord с совпадающим itemId принимается как актуальный и его InstanceId повторно используется новым физическим предметом.

Это не доказывает, что такой stale record регулярно возникает в обычном игровом процессе. Условие зависит от существования orphan record, которое уже является предметом F-016 (отсутствие reverse audit записей, прикреплённых к физически пустым слотам).

**Классификация:** расширение F-016, отдельный finding не создаётся. Для исправления в будущем потребуется проверять фактическое состояние destination slot и очищать stale metadata перед регистрацией нового физического экземпляра. Не следует менять Reward bridge до завершения аудита и проверки всех grant paths.

---

## 415. Магазин: покупка предмета и связь с F-019

`net/fdgames/GameEntities/Helpers/Shop.smali` реализует `Lootable`. Его собственный `items` содержит ассортимент магазина и наполняется при создании Shop через `Shop.b(itemId)`.

`Shop.b(itemId)`:

- добавляет itemId в `Shop.items` через `Items.a(I)`;
- затем сканирует ассортимент и выставляет флаги типов товаров (`sellsWeapons`, `sellsArmor`, `sellsMagic`, `sellsJewelry`, `sellsGeneral`).

Это stock population, а не выдача предмета Hero. Shop items не являются физическими слотами Hero/Companion и не связываются с `ItemOwnerRegistry` в проверенной реализации.

### 415.1. Обычная покупка

В `e/a/d/e/h.smali`, UI handler `h.a()V`, ветка `LootableType.d` (Shop), покупка выполняется через:

1. получение выбранного itemId;
2. расчёт стоимости через `h.b(itemId)` и текущий shop modifier;
3. проверку имеющегося золота у `GameData.player`;
4. вызов `Character.q(itemId)` для добавления предмета персонажу;
5. только при успешном результате вызов `Player.z(price)` для списания золота.

В текущем UI поле получателя объявлено как `Character`. Вызов `Character.q(I)` виртуальный; для Hero Player он диспетчеризуется в `Player.q(I)`, который вызывает `CharacterSheet.a(I)` и выполняет `OnTake` / dynamic quest side effects.

Ни `Character.q(I)`, ни `Player.q(I)` не вызывают универсальный ItemManager grant bridge. Следовательно, успешная покупка eligible non-stackable item напрямую в Hero backpack остаётся частью F-019.

Если добавление в backpack не удалось, `Player.z(price)` не вызывается: списание золота находится внутри `if addSucceeded`. Это защищает от списания денег при неуспешной вставке. Сам `Player.q(I)` использует `CharacterSheet.a(I)`, поэтому full-backpack fallback следует трактовать по уже исследованному пути CharacterSheet: предмет может быть направлен в Ground Loot, где выполняется отдельный seed.

### 415.2. Покупка нескольких единиц

`e/a/d/e/h$l.smali`, `result(Object)`, повторяет `Character.q(itemId)` для каждой запрошенной единицы. Для каждого успешного добавления рассчитывает стоимость и вызывает `Player.z(cost)`. При неудачном добавлении цикл прекращает дальнейшую покупку.

Этот bulk-buy dialog не вызывает `RewardItemIdentityBridge`, `TakeAllIdentityTransfer` или отдельный Hero grant bridge. Каждая успешная вставка проходит через тот же `Player.q(I)` / `CharacterSheet.a(I)` path и относится к F-019.

**Ограничение:** в контрольном ZIP нет соответствующих `items.txt` и shop data. Нельзя перечислить реальные shop itemId, которые являются eligible non-stackable.

---

## 416. Магазин: продажа предмета из Hero backpack

UI sale path находится в `e/a/d/e/h.smali`, методе `a(I)V`, ветке `LootableType.d`.

Для выбранного предмета метод:

1. вычисляет выручку с учётом количества;
2. добавляет золото игроку через `Player.s(I)`;
3. для каждой продаваемой единицы вызывает `ShopSaleItemRecordBridge.removeSoldItem(backpack,itemId,...)`.

`ShopSaleItemRecordBridge.removeSoldItem(Items,itemId,...)`:

- сначала связывает переданный backpack object с `HERO:PLAYER`;
- находит фактический слот через `Items.f(itemId)`;
- очищает ItemRecord этого слота через `ItemStatusManager.clearSlot()`;
- удаляет одну физическую единицу через `Items.i(itemId)`.

Таким образом, sale path не переносит InstanceId в Shop inventory: запись удаляется из Hero owner до физического удаления проданного предмета. Это соответствует модели, в которой проданный предмет больше не принадлежит Hero, а Shop stock в данном коде не получает его как отдельный tracked instance.

`ShopSaleItemRecordBridge` не создаёт InstanceId и не меняет другие записи. Если несколько одинаковых stackable units продаются циклом, каждый проход заново находит слот по itemId; stackable предметы не требуют индивидуальной идентичности.

Отдельного нового finding по продаже на этом этапе нет. Проверка не заменяет runtime-тест продажи non-stackable предмета.

---

## 417. Повторная проверка F-026: Companion TAKE ALL

> **[CORRECTED — v1.43 §§419–423]** Весь раздел отозван: Companion TAKE ALL недоступен в UI; F-026 закрыт как false positive. Не использовать для планирования исправлений.


Текущий контрольный ZIP повторно подтверждает статическую цепочку F-026.

### 417.1. Достижимость

`NPCBagLootable.b()V` получает `NPC.bag()` и вызывает `Items.h()V`. В `NPCBagLootable` constructor тот же физический Items object привязывается к `COMPANION:<spawn_id>` и проходит `ContainerIdentitySeed.seed()`.

Следовательно, source metadata в сумке компаньона создаётся и хранится под canonical Companion owner до TAKE ALL.

### 417.2. Bulk bridge фильтрует COMPANION

`Items.h()V` вызывает `TakeAllIdentityTransfer.beginBulk(sourceItems)`.

`beginBulk()` принимает только ownerType:

- `MAP_CONTAINER`;
- `WORLD_CONTAINER`;
- `GROUND_LOOT`.

`COMPANION` не принимается. Метод оставляет `active=false`.

Далее `Items.h()` всё равно обходит source slots и для каждого предмета вызывает `Player.q(itemId)`. `Items.a(II)` вызывает `CompanionBagTransferBridge.onBackpackNewSlot()`, но этот callback выполняет работу только при активном per-item CompanionBagTransferBridge. TAKE ALL не вызывает `CompanionBagTransferBridge.begin()`.

Затем `Items.h()` вызывает `TakeAllIdentityTransfer.finishItem()`. Поскольку `itemActive` не был установлен, выполняется `finish_untracked`, который возвращает `true`. После этого vanilla code очищает физический source slot и stackUnits.

### 417.3. Последствие для tracked non-stackable item

Для Companion source с существующим ItemRecord:

- физический предмет удаляется из сумки компаньона;
- `CompanionBagTransferBridge` не переносит ItemRecord, так как не был активирован;
- `TakeAllIdentityTransfer` не переносит ItemRecord, так как COMPANION отклонён в `beginBulk()`;
- source ItemRecord остаётся привязан к прежнему COMPANION slot, который физически пуст;
- новый Hero backpack slot не получает исходный InstanceId через этот путь.

Это приводит к разрыву физической и metadata identity. Повторное использование source slot может позднее столкнуться со stale record; destination item будет иметь отдельную или отсутствующую запись в зависимости от последующих операций.

### 417.4. Отделение от single TAKE

Single TAKE использует другой UI path (`e/a/d/e/h.smali`):

1. `CompanionBagTransferBridge.begin(source,slot,itemId)`;
2. попытка добавления через `Character.q(itemId)`;
3. после успешного добавления и физического удаления source — `CompanionBagTransferBridge.finish(...)`.

Этот bridge уже исследован ранее и не следует смешивать его с `Items.h()` bulk path.

**Статус F-026:** Open, High, static-confirmed; runtime pending. В v1.42 finding не создаётся повторно, а подтверждается на актуальном контрольном ZIP. Для исправления в будущем предпочтительно расширить существующий bulk transfer механизм с отдельной per-item обработкой COMPANION либо интегрировать `CompanionBagTransferBridge` в bulk path. До отдельного запроса код не изменять.

---

## 418. Findings register и итог этапа

> **[PARTIAL CORRECTION]** Строка F-026 в таблице и пункт 8 «Подтверждено» отозваны v1.43 §421.


| Finding | Статус после v1.42 | Изменение |
|---|---|---|
| F-012 | Open, High | Без изменения |
| F-016 | Open, Medium | Уточнён concrete reuse-path: Reward bridge может повторно использовать stale ItemRecord при совпадении itemId в физически пустом destination slot |
| F-019 | Open, Medium | Уточнён DynamicQuest reward grant и обычная/пакетная покупка через `Player.q(I)` без универсальной Hero grant registration |
| F-022–F-025 | Без изменения | Нет новых доказательств для этих findings |
| F-026 | Open, High, static-confirmed; runtime pending | Повторно подтверждена полная цепочка NPCBagLootable → Items.h → TakeAllIdentityTransfer filter → source physical clear без Companion bridge |
| F-027 | Open, Medium/conditional | Без изменения |

### Подтверждено текущим Smali

1. DynamicQuest завершает quest и вызывает reward table до показа итогового диалога.
2. Reward item положительного ID вставляется непосредственно в `GameData.backpack`; после успешной вставки для non-stackable вызывается `RewardItemIdentityBridge`.
3. Reward bridge связывает backpack с `HERO:PLAYER` и создаёт/читает ItemRecord через `getInstanceId()`.
4. Reward bridge не очищает destination slot metadata до вызова `getInstanceId()`, поэтому same-itemId stale record может быть повторно использован; это расширение F-016.
5. Покупка в Shop добавляет предмет через виртуальный `Character.q(I)`; при успешном добавлении списывает золото. Нет отдельного ItemManager grant bridge, что расширяет F-019.
6. Bulk buy повторяет тот же grant path и не добавляет identity bridge.
7. Sale path очищает Hero ItemRecord до физического удаления предмета через `ShopSaleItemRecordBridge`.
8. Companion TAKE ALL не активирует CompanionBagTransferBridge; `TakeAllIdentityTransfer.beginBulk()` не принимает COMPANION; после `finish_untracked` физический source slot очищается.

### Не подтверждено

- Конкретные reward itemId и их eligibility без `data/rules/rewards/*.txt` и `items.txt` той же версии.
- Runtime достижимость stale same-itemId record в свободном Reward destination slot.
- Runtime частота и пользовательское влияние F-026 в текущей сборке.
- Реальный состав Shop stock и конкретные non-stackable purchases без shop/rules assets.
- Runtime результат продажи non-stackable предмета после всех модификаций ItemManager.

### Следующий этап v1.43

1. Проследить `ContainerToHeroTransferBridge` и `HeroToCompanionTransferBridge` в контексте всех типов `Lootable`, особенно проверку ownerType и момент commit/rollback.
2. Сверить `ShopSaleItemRecordBridge` с `Items.f(I)` и `Items.i(I)` на дублирующихся itemId в нескольких non-stackable слотах.
3. Проверить все `Reward.b()`/`RewardTable.b()` вызовы через Rules и quests; сейчас подтверждён один вызов `Rules.b(String,int)` из `DynamicQuest.a()`.
4. Сопоставить F-016 с реальными stale-slot cleanup callsites, чтобы определить, может ли same-itemId orphan record дожить до повторной вставки.
5. После статического завершения — runtime сценарии: DynamicQuest non-stackable reward; Hero backpack full при reward; магазинная покупка non-stackable; продажа non-stackable; Companion TAKE ALL с несколькими tracked non-stackable предметами.
6. Получить data assets той же версии, прежде чем объявлять конкретные itemId eligible.

**Итог v1.42:** RewardTable выдаёт награды непосредственно при завершении DynamicQuest; Reward.b() добавляет предмет в Hero backpack и вызывает RewardItemIdentityBridge только после успешной вставки. Bridge корректно регистрирует non-stackable reward, но не очищает возможную stale destination запись с тем же itemId, что уточняет F-016. Магазинная покупка и bulk buy используют `Character.q(I)` / `Player.q(I)` без универсального grant bridge и остаются частью F-019; продажа, напротив, очищает Hero ItemRecord до удаления физического предмета через отдельный bridge. Companion TAKE ALL повторно подтверждён как F-026: COMPANION не проходит фильтр bulk bridge, CompanionBagTransferBridge не активируется, а source slot всё равно очищается после untracked completion. Новых findings не открыто. Smali не изменялся; APK не собирался и не тестировался.