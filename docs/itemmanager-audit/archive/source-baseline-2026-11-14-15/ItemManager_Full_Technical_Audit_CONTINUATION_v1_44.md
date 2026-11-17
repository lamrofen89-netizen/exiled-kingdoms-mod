# ItemManager Full Technical Audit — Continuation v1.44

**Этап:** handoff `03_AUDIT_HANDOFF.md`, `next_actions` пункт 3  
**Разделы:** §§424–429  
**Контрольный архив:** `smali.zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Проверка ZIP:** `testzip()` = OK; 4 934 entries; 4 717 Smali; 80 файлов `smali/net/fdgames/mod/`  
**Изменение Smali:** нет  
**APK build / runtime:** не выполнялись

---

## 424. Область и метод проверки

Проверены непосредственно в контрольном ZIP:

- `net/fdgames/mod/ContainerToHeroTransferBridge.smali`;
- `net/fdgames/mod/HeroToCompanionTransferBridge.smali`;
- `net/fdgames/mod/ContainerItemIdentityTransfer.smali` — для проверки взаимодействия STORE;
- `net/fdgames/mod/ContainerOwnerBindingBridge.smali`;
- `net/fdgames/mod/GroundLootPickupBridge.smali`;
- `net/fdgames/mod/CompanionBagTransferBridge.smali`;
- `net/fdgames/mod/ItemStatusManager.smali`;
- `GameEntities/Helpers/Items.smali`;
- все пять классов, непосредственно реализующих `Lootable`;
- callsites bridge-методов в `e/a/d/e/h.smali`.

Архив совпадает с SHA-256 из handoff и v1.42. Проверка выполнена по фактическому содержимому ZIP, а не по одному имени файла.

## 425. Инвентаризация всех реализаций Lootable

В архиве обнаружено пять прямых реализаций `Lootable`:

| Класс | Фактическая роль | Ветка identity transfer |
|---|---|---|
| `Final/MapContainer` | Контейнер на карте | `ContainerToHeroTransferBridge` при TAKE; `ContainerItemIdentityTransfer` при STORE |
| `GameWorld/WorldContainer` | Мировой контейнер | Те же два моста |
| `Final/Loot` | Предметы на земле | `GroundLootPickupBridge` при TAKE; отдельная логика Ground Loot |
| `Helpers/NPCBagLootable` | Сумка NPC-компаньона | `CompanionBagTransferBridge` при single TAKE; `HeroToCompanionTransferBridge` при STORE |
| `Helpers/Shop` | Ассортимент магазина | Специальная ветка Shop; продажа использует `ShopSaleItemRecordBridge`, `removeItem(I)` у Shop — no-op |

`ContainerToHeroTransferBridge.begin()` намеренно допускает только `MapContainer` и `WorldContainer`. Поэтому отсутствие активации этого моста для `Loot`, `NPCBagLootable` и `Shop` само по себе не является дефектом: для Ground Loot и companion bag существуют отдельные специализированные мосты, а Shop обрабатывается отдельной UI-веткой.

### Owner binding по типам

- `MapContainer.h()` вызывает `ContainerOwnerBindingBridge.bindMapContainer()`, ожидаемый owner type — `MAP_CONTAINER`.
- `WorldContainer.h()` вызывает `bindWorldContainer()`, ожидаемый owner type — `WORLD_CONTAINER`.
- `NPCBagLootable` constructor связывает `NPC.bag()` с `COMPANION:<spawn_id>` и вызывает `ContainerIdentitySeed.seed()`.
- Ground Loot связывается/seed-ится через `GroundLootIdentitySeed.onLootBound()` из `GameLevelData` и `GroundLootBridge`; ожидаемый owner type — `GROUND_LOOT`.
- Для `Shop` canonical owner token в проверенных путях не используется как owner физического инвентаря героя/компаньона.

`ContainerOwnerBindingBridge.bindIfNeeded()` при уже существующем несовпадающем owner token не переназначает объект: пишет `CONTAINER_OWNER_BIND_MISMATCH` и выходит. Это делает явную проверку owner type в transfer bridge существенной защитой, а не дублированием binding.

## 426. ContainerToHeroTransferBridge: ownerType и lifecycle TAKE

### 426.1. Begin

`begin(Items, slot, Lootable, itemId)`:

1. Сбрасывает предыдущее состояние.
2. Проверяет non-null source/Lootable, положительный itemId и допустимый индекс 0–19.
3. Разрешает только `MapContainer` или `WorldContainer`.
4. Отклоняет stackable item.
5. Проверяет, что физический source slot содержит ожидаемый itemId.
6. Требует существующий source ItemRecord через `getRecordIfExists()`.
7. Получает `GameData.backpack`, связывает его с `HERO:PLAYER` и явно проверяет destination `ownerType == HERO`.
8. Резервирует первый физически пустой Hero slot.
9. Сохраняет ссылки на source/destination Items, source/destination slot и expected itemId, затем активирует bridge.

### 426.2. Обнаруженный пробел owner validation

**STATIC-CONFIRMED:** `begin()` не разрешает source owner token и не проверяет ожидаемый source `ownerType`:

- для `MapContainer` должен быть `MAP_CONTAINER`;
- для `WorldContainer` должен быть `WORLD_CONTAINER`.

Проверка Java-класса `Lootable` не заменяет проверку owner token. `MapContainer.h()` / `WorldContainer.h()` пытаются выполнить binding, но `bindIfNeeded()` намеренно отказывается исправлять уже существующий mismatch. После такого отказа `ContainerToHeroTransferBridge.begin()` продолжает работу, если `getRecordIfExists(source, slot, itemId)` находит запись под фактически разрешившимся owner token.

`ItemStatusManager.transferSlotIfMatches()` также проверяет наличие source/destination owner и совпадение itemId в записи, но не проверяет семантические ownerType. Следовательно, при аномальном, уже существующем owner mismatch bridge может перенести запись из чужого owner namespace в `HERO:PLAYER`.

**Граница доказательства:** в текущем проходе подтверждено отсутствие source ownerType guard. Не доказано, что штатная игровая последовательность создаёт такой mismatch или что этот путь воспроизводится runtime. Это conditional static risk, не runtime-confirmed дефект.

### 426.3. Finish, commit и rollback

`finish(sourceItems, sourceSlot, itemId)` вызывается в `CharacterWindow` после успешного `Character.q(itemId)`, но **до** `Lootable.removeItem(sourceSlot)`.

До переноса metadata bridge проверяет:

- тот же source Items object;
- тот же source slot и expected itemId;
- source slot всё ещё физически содержит предмет;
- destination Items существует;
- зарезервированный destination slot содержит тот же itemId.

Затем очищает возможную stale destination запись и вызывает `transferSlotIfMatches(source, sourceSlot, itemId, heroBackpack, destinationSlot)`.

- При успехе переносит ItemRecord и возвращает `true`.
- При неуспехе очищает/удаляет только зарезервированный destination slot, сбрасывает состояние и возвращает `false`.
- Caller вызывает `Lootable.removeItem(sourceSlot)` только если `finish()` вернул `true`.
- Если добавление в Hero неуспешно или bridge отклоняет операцию, caller вызывает `cancel()` и не удаляет source item.

У `MapContainer.removeItem(I)` и `WorldContainer.removeItem(I)` физическое удаление выполняется прямым `Items.j(slot)`. Метод `removeItem` возвращает `void`, то есть caller не получает отдельного подтверждения удаления.

**Оценка lifecycle:** metadata commit происходит до физического source removal, но UI-gate не разрешает обычное удаление до успешного commit. Rollback destination предусмотрен при ошибке проверки/переноса. Это согласованная pre-removal схема для штатных Map/World реализаций. Отдельный отказ/исключение внутри `removeItem()` после успешного commit статически не обрабатывается; runtime/exception сценарий не проверялся.

## 427. HeroToCompanionTransferBridge: ownerType и lifecycle STORE

### 427.1. Begin

`begin(heroItems, companionItems, itemId)`:

1. Сбрасывает предыдущее состояние.
2. Проверяет оба Items object и положительный itemId.
3. Через `Rules.f(itemId)` отклоняет stackable предметы.
4. Разрешает source owner token и требует `ownerType == HERO`.
5. Разрешает destination owner token и требует `ownerType == COMPANION`.
6. Находит первый source slot через `Items.f(itemId)` и проверяет физический itemId.
7. Получает/создаёт InstanceId через `getInstanceId()` и требует положительный результат.
8. Сохраняет source/destination Items, source slot, expected itemId и активирует bridge.

**Результат:** в отличие от `ContainerToHeroTransferBridge`, оба ownerType здесь проверяются явно. Проверяется тип владельца, но не конкретное значение `ownerId`; destination должен быть зарегистрированным COMPANION Items object, переданным текущим `Lootable.h()`.

### 427.2. Capture destination

`Items.a(II)Z` вызывает `HeroToCompanionTransferBridge.onCompanionNewSlot()` после физической записи нового non-stackable предмета в первый свободный слот. Callback:

- требует активный bridge;
- проверяет destination Items object и itemId;
- принимает только первый destination slot;
- очищает stale metadata физически пустого destination slot;
- сохраняет destination slot.

Callback расположен в non-stackable new-slot ветке `Items.a(II)`, а не в stackable merge ветке.

### 427.3. Commit

UI STORE path в `e/a/d/e/h.smali`:

1. Получает destination Items через `Lootable.h()`.
2. Получает Hero backpack.
3. Вызывает `HeroToCompanionTransferBridge.begin(hero, companion, itemId)`.
4. Вызывает `ContainerItemIdentityTransfer.begin(...)` для обычных Map/World контейнеров; для companion эта фасадная ветка не активируется.
5. Вызывает `Lootable.b(itemId)` для физического добавления в destination.
6. При успешном добавлении вызывает `ContainerItemIdentityTransfer.finish(...)`.
7. Если этот finish разрешает продолжение, удаляет Hero source через `Items.i(itemId)`.
8. Только после физического удаления вызывает `HeroToCompanionTransferBridge.finish(heroItems, itemId)`.

`begin()` выбирает первый совпадающий source slot через `Items.f(itemId)`. Vanilla `Items.i(itemId)` также удаляет первый физический слот с таким itemId. При отсутствии промежуточной мутации эти операции адресуют один и тот же экземпляр.

### 427.4. Failure path

`finish()` подтверждает, что:

- передан тот же Hero source Items object;
- itemId совпадает;
- сохранённый source slot больше не содержит исходный itemId;
- destination slot был захвачен и всё ещё содержит ожидаемый itemId.

После этого выполняется `transferSlotIfMatches()`.

Если перенос успешен — ItemRecord перемещается в COMPANION owner и bridge сбрасывается.

Если source всё ещё содержит предмет — bridge сбрасывается без metadata transfer; физический source остаётся нетронутым.

Если source уже удалён, но destination slot не захвачен/не содержит предмет либо `transferSlotIfMatches()` не удался, bridge пишет `HTC_TRANSFER_FAILED_RECORD_PRESERVED` и сбрасывается. В этой ветке он **не удаляет destination item и не возвращает физический предмет в Hero**; исходная запись остаётся в source owner namespace для диагностики, хотя физический source уже пуст.

**Оценка lifecycle:** нормальный commit post-removal и согласуется с фактом успешной физической вставки в companion bag. Однако failure branch после source removal не имеет физического rollback. Это условный риск рассинхронизации при сбое destination capture, owner rebind или metadata transfer. Нормальный синхронный путь должен захватить destination slot через `Items.a(II)` callback; реальная частота failure branch не проверена runtime.

## 428. Сводная матрица ownerType / transfer / commit

| Lootable | Source ownerType | Используемый bridge | Commit point | Rollback / failure |
|---|---|---|---|---|
| `MapContainer` | `MAP_CONTAINER` ожидается, но CT→Hero явно не проверяет | `ContainerToHeroTransferBridge` | Metadata до `removeItem()` | При metadata failure удаляет зарезервированный Hero destination; source сохраняется |
| `WorldContainer` | `WORLD_CONTAINER` ожидается, но CT→Hero явно не проверяет | `ContainerToHeroTransferBridge` | Metadata до `removeItem()` | Аналогично MapContainer |
| `Loot` | `GROUND_LOOT` | `GroundLootPickupBridge` | После физического удаления source | При отсутствии destination/неуспехе transfer очищает source record, так как source уже физически пуст |
| `NPCBagLootable` | `COMPANION:<spawn_id>` | `CompanionBagTransferBridge` для single TAKE; `HeroToCompanionTransferBridge` для STORE | Single TAKE — после source removal; STORE — после Hero source removal | Companion single TAKE очищает source record, если source уже пуст и перенос не удался; STORE failure branch сохраняет source record и не откатывает destination |
| `Shop` | Не является обычным tracked container owner | Отдельная Shop UI / `ShopSaleItemRecordBridge` | Sale bridge чистит Hero record перед `Items.i(itemId)` | `Shop.removeItem(I)` — no-op; не классифицировать как обычный container TAKE |

### Важное разграничение

- `ContainerToHeroTransferBridge` — только TAKE из Map/World container.
- `GroundLootPickupBridge` — Ground Loot pickup.
- `CompanionBagTransferBridge` — single TAKE из companion bag.
- `HeroToCompanionTransferBridge` — STORE из Hero в companion bag.
- `ContainerItemIdentityTransfer` — STORE из Hero в Map/World container.

Companion TAKE ALL не включается в матрицу как доступный пользовательский сценарий. По подтверждённому пользовательскому факту такой кнопки в сумке компаньона нет; F-026 закрыт в v1.43 как false positive.

## 429. Итог пункта 3 handoff

### Подтверждено статически

1. В текущем ZIP ровно пять прямых `Lootable` реализаций; их transfer paths разделены по типу контейнера.
2. `HeroToCompanionTransferBridge.begin()` проверяет `HERO` source и `COMPANION` destination ownerType.
3. `ContainerToHeroTransferBridge.begin()` ограничивает типы `Lootable` классами `MapContainer`/`WorldContainer`, но не проверяет source ownerType.
4. `ContainerToHeroTransferBridge.finish()` переносит metadata до вызова `removeItem()`, а caller удаляет source только после `true`.
5. `HeroToCompanionTransferBridge.finish()` переносит metadata после физического удаления Hero source.
6. HTC failure branch после source removal не выполняет физический rollback destination; сохраняет source record для диагностики.
7. Ground Loot и companion single TAKE используют отдельные bridges; Shop sale — отдельный путь.
8. Companion TAKE ALL не является доступным UI-сценарием; F-026 не возобновлять.

### Требует runtime-проверки

- MapContainer → Hero: tracked non-stackable TAKE, включая повторяющиеся itemId в разных source slots.
- WorldContainer → Hero: тот же сценарий.
- Companion → Hero single TAKE: tracked non-stackable item, включая случай полного Hero backpack.
- Hero → Companion STORE: tracked non-stackable item, включая несколько одинаковых itemId в Hero backpack.
- Failure injection/диагностика HTC: destination capture отсутствует или transfer metadata не проходит; проверить фактическое состояние обоих инвентарей и записей.
- Owner mismatch сценарий для Map/World source: пока только условный статический риск, не пытаться создавать его изменением production Smali без отдельного тестового harness.

### Вывод

Пункт 3 handoff выполнен на статическом уровне. Обнаружен конкретный пробел: `ContainerToHeroTransferBridge` не валидирует source `ownerType`, хотя destination `HERO` проверяет. `HeroToCompanionTransferBridge` проверяет оба типа владельца, но его post-removal failure path не имеет физического rollback. Оба замечания требуют отдельной оценки достижимости/runtime; код не изменять до завершения аудита.

**Smali не менялся. APK не собирался. Runtime-тесты не выполнялись.****Smali не менялся. APK не собирался. Runtime-тесты не выполнялись.**