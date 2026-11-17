# ItemManager: полный технический аудит

> **CORE-версия.** Механически очищена от `ItemManager_Full_Technical_Audit_WORKING_v1_5_3.md`: автогенерируемые реестры (§§9,10,11,28,29) вынесены в appendix; 6 дублирующихся таблиц findings удалены; удалён артефакт `<FileCite>`; добавлены баннеры SUPERSEDED/OBSOLETE. Аналитический текст не переписывался. Оригинал сохранён без изменений.


**Рабочая версия 1.5. Это не финальный аудит и не разрешение на релизные тесты.**

Дата контрольного среза: 14 ноября 2026.

## 0. Назначение и правила доказательности

Документ создаётся как единый источник истины для финальной проверки ItemManager. Он будет расширяться после проверки каждой подсистемы. Непроверенные гипотезы не считаются установленными фактами.

Метки доказательности:
- **RUNTIME-CONFIRMED** — подтверждено игровым логом или прямым подтверждением пользователя для указанной сборки.
- **STATIC-CONFIRMED** — непосредственно найдено в текущем Smali и проверено по сигнатурам/порядку вызовов.
- **INFERENCE** — вывод из кода, который ещё не подтверждён runtime.
- **UNRESOLVED** — имеющихся источников недостаточно.
- **SUPERSEDED** — историческое утверждение, заменённое более поздним решением или источником.

При конфликте источников текущий загруженный Smali определяет фактическую структуру кода; игровые логи подтверждают только конкретную сборку, на которой они были сняты; GitHub deobf/decompiled используется как справочник и не считается гарантированно совместимым.

## 1. Контрольная Smali-база

- Загруженный пользователем файл: `smali.zip` (материализован как `smali(20261114-172043).zip`).
- SHA-256: `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`.
- Размер: 5,618,137 байт.
- ZIP entries: 4,934.
- Smali files: 4,717.
- ZIP CRC test: `None`.
- README ItemManager v68 SHA-256: `98d37b0f07bb7e7286672d30044afb3cb5069413a5caca9b91e2f9a6b61f54e5`.

Compared with smali(20261114-092544)_2.zip: 1 added, 0 removed, 8 changed.


Изменения относительно pre-v3 baseline:
- Added: smali/net/fdgames/mod/ContainerIdentitySeed.smali.
- Removed: нет.
- Changed: smali/net/fdgames/GameEntities/Final/Player.smali, smali/net/fdgames/GameEntities/Helpers/Items.smali, smali/net/fdgames/GameEntities/Helpers/NPCBagLootable.smali, smali/net/fdgames/GameWorld/GameData.smali, smali/net/fdgames/mod/ContainerOwnerBindingBridge.smali, smali/net/fdgames/mod/ItemManagerPersistence.smali, smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali, smali/net/fdgames/mod/ItemStatusManager.smali.

Проверка показала, что текущий архив является базой `smali(20261114-092544).zip` с наложенным ровно девятифайловым `ItemManager_IntegrationGaps_patch_v3.zip`; дополнительные различия не обнаружены.

## 2. Источники проекта и их ограничения

### 2.1. Текущий Smali и журнал аудита
- Текущий `smali.zip` — единственная авторитетная база для сигнатур и фактических хуков в этом срезе.
- `README_ItemManager_Audit_2026-11-14_v68.md` — исторический журнал аудита, 5 641 строка; полезен для истории тестов и решений, но каждое утверждение перепроверяется по текущему Smali.
- Четыре лога от 14 ноября подтверждают MapContainer операции, TAKE/TAKE ALL и сохранение InstanceId только для тестировавшейся сборки.

### 2.2. GitHub
- Проектный репозиторий, доступный через подключённый GitHub: `lamrofen89-netizen/exiled-kingdoms-mod`. Его документы/verified-smali отражают более ранний срез, в частности аудит Log 67/69/73 от 13 ноября; они не заменяют текущий архив от 14 ноября.
- Пользовательский справочник: `https://github.com/knightdx91-alt/Exiled-kingdoms/tree/main/deobf` и `.../decompiled`.
- Проверены `deobf/CLASS_MAP.tsv`, `deobf/deobf_map_full.json`, а также decompiled `Items.java`, `GameData.java`, `Player.java`, `ScriptedAction.java` и `ExiledKingdoms.java`.
- Прямое соответствие обфусцированного дескриптора `e/a/d/e/h` в `CLASS_MAP.tsv` не найдено. У текущего Smali есть `.source CharacterWindow.java`; это подсказка, но не подтверждение маппинга из CLASS_MAP.
- В decompiled reference есть расхождения с текущим Smali. Любой метод/поле переносится из reference только после ручной проверки сигнатуры и логики в текущем архиве.

## 3. Известный краш текущей сборки

> **[PARTIAL — SUPERSEDED in part]** Текст про «будет рассмотрен» вариант helper-исправления устарел: принят и принят в работу вариант v2 helper (§25), запуск подтверждён (§26).

**RUNTIME-CONFIRMED — startup VerifyError.**

- Класс: `net.fdgames.GameWorld.GameData`.
- Метод: `a(Lnet/fdgames/Rules/PlayerCreation;I)V`.
- В текущем методе `.locals 3`; регистр `v2` первоначально содержит Boolean.
- Вставленный v3 hook перезаписывает `v2` ссылкой `CharacterSheet`.
- Позднее тот же `v2` используется инструкцией `iput-boolean`, из-за чего ART отклоняет класс.
- Точная ошибка из crash log: `v2` имеет тип `Reference: CharacterSheet`, но для `put` ожидается `Boolean`.
- Crash log SHA-256: `d48c237a4579514ce8b6157c7d31289f1a5eae04c7f601a4249576ca4be6ba19`.

Исправление `GameData_VerifyError_fix_v1.zip` было подготовлено отдельно: `.locals 4`, ссылка на `CharacterSheet` перенесена в `v3`. Оно не является частью загруженного текущего `smali.zip`, не собрано и не проверено на устройстве.

Предпочтительный вариант для окончательного исправления будет дополнительно рассмотрен: вынести получение текущего героя и вызов `HeroItemManagerBridge.sync()` в отдельный no-arg helper, чтобы не занимать регистры исходного `GameData`-метода. Решение будет принято после полной проверки call-flow.

## 4. Создание нового героя: подтверждённый статический call-flow

**STATIC-CONFIRMED:**

1. `e/a/d/e1/u$n.smali` (`.source NewGameWindow.java`) — обработчик подтверждения имени проверяет длину имени. Только после прохождения проверки он вызывает `e/a/b/e.a(PlayerCreation, int)`.
2. `e/a/b/e.smali` (`.source MainMenuScreen.java`) — вызывает `GameData.a(PlayerCreation, int)` и затем продолжает открытие игрового интерфейса.
3. В текущем архиве найден один прямой callsite `MainMenuScreen -> GameData.a(PlayerCreation, int)`.
4. `GameData.a(...)` сбрасывает состояние ItemManager для новой игры, создаёт `GameData.backpack`, создаёт `Player`.
5. Конструктор `Player(PlayerCreation)` вызывает `Player.C0()`, который формирует начальное снаряжение/содержимое персонажа.
6. После назначения `GameData.player` v3 вызывает `HeroItemManagerBridge.sync()`.
7. После этого `GameData.a(...)` продолжает инициализацию игрового состояния и сериализатора.

Повторные окна/валидация имени до успешного подтверждения не вызывают ItemManager. В текущем Smali они остаются выше точки входа `MainMenuScreen -> GameData`.

## 5. Player.y0(): реальные статические пути вызова

**STATIC-CONFIRMED, runtime trigger not yet established:**

- `GameData.d()V` вызывает `Player.y0()` в условной ветви; `GameData.d()` вызывается из инициализации/перехода `GameScreen` (`e/a/b/b.smali`). Условия зависят от `ExiledKingdoms.h`, времени и состояния игрока. Семантика поля `h` не будет выводиться из несовпадающего decompiled reference без дополнительной проверки.
- `ScriptedAction.a()V` вызывает `Player.y0()` в ветви `ActionType.PlayerRobbed` (ordinal 71 в текущем `ScriptedAction$ActionType`).
- В доступном историческом аудите поиск `PlayerRobbed`, `LoseInventory`, `RecoverInventory` в `rules.zip`, `world.zip`, `tmx.zip` не обнаружил конкретного игрового ресурса, который запускает этот action. Поэтому конкретный квест/сценарий пока **UNRESOLVED**.

## 6. Архитектура данных ItemManager

- `ItemOwnerRegistry` создаёт канонические `OwnerToken` по паре `ownerType + ownerId`.
- `itemsOwners` — `WeakHashMap` от физических объектов инвентаря к `OwnerToken`.
- `ItemStatusManager.owners` — `WeakHashMap` от `OwnerToken` к slot -> `ItemRecord`.
- `ItemRecord` содержит `itemId`, `instanceId` и map статусов.
- `ItemStatus` содержит значение и время истечения.
- `nextInstanceId` увеличивается при создании новой записи и сохраняется в `ItemManagerPersistence`.
- `ItemStatusManager` не хранит физические предметы; он хранит идентичность и статусы по owner + slot. Физическое перемещение выполняет оригинальная игра, а bridge перемещает/очищает соответствующий ItemRecord.

### 6.1. Правила создания InstanceId в v3

- Неизвестный текущим Rules itemId: запись не создаётся.
- Складываемый предмет: запись не создаётся.
- Явные исключения: 2600, 2601, 2613 — запись не создаётся.
- Известный нескладываемый предмет, не входящий в исключения: продолжает получать InstanceId по действующим правилам.
- Пустой stack-флаг сам по себе не доказывает, что предмету нужна индивидуальная идентичность.

### 6.2. Важная неполнота интеграции исключений

**STATIC-CONFIRMED / функциональный риск:** `GroundLootBridge.mergeSlot()` проверяет только `isStackableItem()`. Для любого нескладываемого предмета он требует ненулевой InstanceId и откатывает физическое объединение, если `getInstanceId()` вернул 0. После v3 это несовместимо с явными исключениями 2600/2601/2613. Для таких предметов ожидается отсутствие ID, но merge bridge трактует это как неудачу. Нужно исправить условие на проверку `shouldSkipInstanceId()`/наличия записи и отдельно проверить поведение.

**STATIC-CONFIRMED / диагностический ложный отказ:** `GroundLootPickupBridge.begin()` отклоняет stackables, но для исключённых нескладываемых предметов вызывает `getInstanceId()`, получает 0 и всё равно активирует transfer. В `finish()` это может породить `GLP_TRANSFER_FAILED`, хотя физический pickup мог пройти штатно и предмету не нужен ID. Нужен отдельный статус `NO_IDENTITY_REQUIRED`, а не трактовка как transfer failure.

## 7. Первые несоответствия текущего Smali и исторических runtime-тестов

### 7.1. GroundLootCapacityGuard

**STATIC-CONFIRMED:** класс `net.fdgames.mod.GroundLootCapacityGuard` присутствует, но в текущем архиве не найдено ни одного входящего прямого вызова/ссылки. `GrimoireGearV5.dropOne()` вызывает `GameLevel.a(III)`, который создаёт Loot и добавляет его в GameLevelData без проверки лимита. `dropAmount()` вызывает `GrimoireStackDropHelper.createGroundStack()`, который также создаёт Loot без вызова guard.

Исторический Log 66 подтверждал 20-слотовый лимит на сборке `smali(20261112-205722).zip` с патчем `GroundLootCapacityGuard_20slot_patch_v1.zip`, и пользователь подтвердил предупреждение в игре. Но этот runtime факт нельзя переносить на текущий архив: в текущем source guard orphaned. Это потенциальная регрессия/несовпадение source-build, которое нужно разрешить до финального тестирования.

### 7.2. Неиспользуемые/осиротевшие ItemManager-классы

В текущем архиве не найдено входящих прямых ссылок на следующие классы (возможное reflection usage отдельно не подтверждено):

- `ItemTransferEngine` — wrapper/helper API, сейчас не используется прямыми Smali-вызовами.
- `HeroStackDropDialog` в `net.fdgames.mod` — не используется; существует отдельный UI-класс в `net.fdgames.UI.Windows`.
- `CompanionStackDropDialog` в `net.fdgames.mod` — не используется; существует отдельный UI-класс в `net.fdgames.UI.Windows`.
- `GroundLootCapacityGuard` — присутствует, но не подключён к текущему drop path.

### 7.3. API статусов пока не интегрирован

В текущем архиве нет прямых вызовов `setStatus`, `hasStatus`, `isStatusActive`, `getStatusValue`, `getStatusExpiry`, `removeStatus` вне самого `ItemStatusManager`. Следовательно, status API — фундамент/резерв, а не активная игровая механика в этом срезе.

## 8. Диагностика: уже существующее покрытие и пробелы

### 8.1. Что уже логируется
- `ItemStatusManager`: `CREATE`, `ID_READ`, `SLOT_ITEM_MISMATCH_OLD`, `RECORD_CLEAR_SLOT`, `RECORD_CLEAR_OWNER`, `RECORD_SWAP`, `RECORD_MOVE`, `RECORD_TRANSFER`, status API events.
- `ItemOwnerRegistry`: owner bind/get/resolve, migration snapshots.
- `ItemManagerPersistence`: `PERSIST_CAPTURE_INCLUDE`, `PERSIST_CAPTURE_SKIP_NO_IDENTITY`, `PERSIST_EXPORT`, `RESTORE_BEGIN`, pre/post snapshots, `PERSIST_IMPORT`, `LOAD_SUCCESS`/save boundary events.
- `ItemManagerPhysicalAudit`: `RECORD`, `MISSING_OR_STALE_RECORD`, `STACKABLE_NO_RECORD`, `IDENTITY_EXCLUDED_NO_RECORD`, `UNKNOWN_ITEM_NO_RECORD`.
- Ground Loot / container / lost inventory bridges: отдельные boundary events и transfer result markers.

### 8.2. Подтверждённые пробелы
- `ContainerIdentitySeed` не пишет собственных `SEED_BEGIN`, `SEED_SLOT`, `SEED_SKIP`, `SEED_RESULT`, `SEED_END` событий.
- `ContainerIdentitySeed.seed()` вызывается после `MapContainer.h()` и `WorldContainer.h()`. Эти getters могут вызываться повторно при открытии/обновлении контейнера; каждый проход вызывает `getInstanceId()` для уже существующих non-stackable предметов, а это генерирует повторные `ID_READ` записи. Нужно измерить частоту и исключить ложное впечатление, что IDs постоянно пересоздаются.
- `ItemManagerPhysicalAudit` не пишет ownerType/ownerId в заголовке bag/equipment audit. Для Companion Grimoire это затрудняет различение владельца.
- `ItemManagerPersistence.restore()` не пишет отдельное решение по каждой записи (include/skip + причина); есть общие import и pre/post snapshots.
- В `ItemStatusManager.getRecord()` нет отдельного явного события `IDENTITY_SKIP` с причиной (unknown/stackable/excluded); очистка slot может выглядеть как неожиданное удаление, если не сопоставить её с PhysicalAudit.
- `ItemManagerVerifyDiagnostic` проверяет только ограниченный набор классов и вызывается один раз; это не полный verifier всего DEX и не заменяет сборку/ART-проверку.

## 9. Предварительный каталог ItemManager-классов

> **[MOVED TO APPENDIX]** Содержимое §9 перенесено в `ItemManager_Audit_v1_5_3_APPENDIX_registries.md` (без изменений).

## 10. Hook/call-site registry: every direct ItemManager invocation

> **[MOVED TO APPENDIX]** Содержимое §10 перенесено в `ItemManager_Audit_v1_5_3_APPENDIX_registries.md` (без изменений).

## 11. Прямые игровые и UI callsites (вне namespace mod)

> **[MOVED TO APPENDIX]** Содержимое §11 перенесено в `ItemManager_Audit_v1_5_3_APPENDIX_registries.md` (без изменений).

## 12. Границы текущего аудита

Этот рабочий документ ещё не содержит полного branch-by-branch описания всех transfer bridges, полного low-level census каждого `Items` mutator, полного сопоставления каждого исторического runtime log с точным APK/Smali hash и окончательной матрицы диагностики. Эти разделы остаются в работе.

В текущем анализе нет доступного Apktool/Smali assembler/Java runtime. Поэтому ни текущий архив, ни исправление VerifyError не были собраны/верифицированы полноценным DEX verifier. Нельзя заявлять, что APK собран или проверен.

## 13. Следующие этапы аудита

> **[SUPERSEDED]** План этапов устарел; актуальные шаги — в `03_AUDIT_HANDOFF.md`.

1. Полный метод-за-методом аудит `ItemStatusManager`, `ItemOwnerRegistry`, `ItemOwnerMigration`, `ItemManagerPersistence`.
2. Полный аудит каждого transfer bridge и всех ветвей обработки identity exclusions.
3. Полный аудит всех физических mutation methods `Items` и `CharacterInventory` с сопоставлением каждого direct callsite.
4. Полный аудит owner lifecycle: Hero, Companion, MapContainer, WorldContainer, GroundLoot, LostInventory, Reward, Shop.
5. Полный аудит Grimoire paths и legacy container exchange path без возврата к несуществующим обычным инвентарям.
6. Диагностика: событие -> точка кода -> ожидаемое событие -> конечное состояние -> критерий PASS/FAIL/INSUFFICIENT DATA.
7. Crash sweep и исправление всех подтверждённых ошибок до сборки.
8. Финальная тестовая матрица, только после завершения документа.

**Статус:** аудит начат; финальные игровые тесты пока не начинать.

---

## 14. Расширенная сверка runtime-логов и provenance сборок

**Ключевое правило:** ни один из доступных runtime-логов пока не доказан как снятый на APK, собранном из текущего `smali.zip` с v3. Временные метки показывают, что четыре MapContainer-лога от 14 ноября предшествуют рабочему документу v68 и текущему архиву с v3.

### 14.1. Доступные runtime-логи

| Файл | UTC первого события | Размер | SHA-256 | Примечание |
|---|---|---:|---|---|
| `item_manager_debug_1(3).txt` | 14 Nov 09:14:41 | 1,518,162 | `ee16b5d065fd154e861a78c09ac3978f0322a392f0c5a609a085eb713c7acd00` | Ground Loot merge/performance, 47 merge records |
| `item_manager_debug_2(2).txt` | 14 Nov 15:25:19 | 650,633 | `34a7b059cded71bbcfc51769af34785d66d089294c6febbfb19e185ef5697071` | MapContainer TAKE/TAKE ALL |
| `item_manager_debug_3(1).txt` | 14 Nov 15:34:27 | 341,940 | `9fc03fed5749b7847d5279e86c72a91ee67e01d918320a09368be1fb8815f8de` | MapContainer single TAKE / TAKE ALL |
| `item_manager_debug_3(2).txt` | 14 Nov 15:34:27 | 653,259 | `568f5c040e487db9b67e1947ffd4dce222816b0ad8af6ab869e486622b1c2f1f` | Overlapping MapContainer deposit/save-load test |
| `item_manager_debug_4(1).txt` | 14 Nov 15:45:48 | 230,830 | `ec0f5d58ef2665df4365d46f8bc3a7dbd736cfd50d2dd08b7ff47569fa2b6225` | MapContainer deposit of pre-identified item |
| `item_manager_debug_78.txt` | 13 Nov 06:54:43 | 367,175 | `6307330a67d4bb69f6b6e2c85516b0114058fa2586feec7cc841336fdda6d6ae` | Six Hero→Companion transfer successes |
| `item_manager_debug_79.txt` | 13 Nov 07:10:18 | 145,149 | `fa0be3e44537fd7808f1bc9d9292c6cc41ee13ffe5a06ce1b2820b0756709233` | Continuation of companion transfer session |
| `item_manager_debug_80.txt` | 13 Nov 07:11:12 | 168,279 | `1a108ab12d9159da68c14ae226b87461ee83bd0126dda290fda4fd67729cd457` | Stackable Ground Loot pickup path |
| `item_manager_debug_81.txt` | 13 Nov 07:13:33 | 187,238 | `98f21c5a79b6c319a5de56939f0122e38101668b2470bc8f5622c4e43b400d8e` | Ground Loot TAKE ALL / pickup identity transfer |
| `item_manager_debug_66.txt` | 12 Nov 20:52:19 | 1,113,612 | `4142870cfcbd6c91e2568b4032cd887bad6f6b736356bddff1df7888d6a91bcc` | Earlier Ground Loot merge/guard testing |
| `item_manager_debug_67.txt` | 13 Nov 03:45:01 | 984,893 | `076d5341197f57693de355d95d94c5a540f5f8ed6e905600735f949c0adc79ea` | Earlier lifecycle/transfer audit |
| `item_manager_debug_69.txt` | 13 Nov 04:14:29 | 100,740 | `a3282fa1b3099002dbe6e0779bfbf2ce7f5b8803b922920c8c3cb826b3b50380` | Earlier lifecycle/transfer audit |
| `item_manager_debug_73.txt` | 13 Nov 04:51:04 | 294,312 | `a509b09c758a06ec9335222edbb58405cce84340c501cd34596001453459897a` | Ground Loot lazy identity gap investigation |

### 14.2. Что именно подтверждают логи 78–81

- `debug_78/79`: шесть успешных `HeroToCompanionTransferBridge` переносов `itemId=307` из Hero в Companion. Созданные InstanceId `63–67` и `70` сохраняются при переносе в companion slots `0–5`.
- В этих старых логах также встречаются `MISSING_OR_STALE_RECORD` в предварительном `PHYSICAL_AUDIT`, после которых следуют `CREATE` и успешные transfer events. Это **не ошибка само по себе**: предварительный audit выполнялся до lazy registration. Ошибкой это может считаться только если запись остаётся отсутствующей после завершения синхронизации/операции и финального snapshot.
- `debug_80`: `itemId=2002` Small Emerald. `items.txt` определяет его как stackable. `GLP_BEGIN_REJECTED` означает отказ только от identity tracking; физическое получение stackable предмета продолжается. Это ожидаемое поведение, не ошибка.
- `debug_81`: `itemId=603` Oaken Bow. `items.txt` определяет его как non-stackable. Лог показывает успешный `GroundLootPickupBridge` и сохранение InstanceId при переносе.
- `debug_78/79` содержат `itemId=2601` с InstanceId `16` и `17`. Это старое поведение до явного исключения 2600/2601/2613. Эти логи **не могут подтверждать правило исключений v3**.

### 14.3. Важное ограничение четырёх логов от 14 ноября

`item_manager_debug_2/3/4` сняты в 15:25–15:45 UTC. README v68 создан в 16:33 UTC, а текущий архив `smali(20261114-172043).zip` загружен позднее; crash произошёл в 17:27:29 UTC. Следовательно, эти четыре лога подтверждают MapContainer операции в более ранней сборке, но не являются runtime acceptance для v3.

Особенно показательно, что `debug_2` содержит `itemId=2601` с InstanceId `16/17`. Текущий v3 уже должен исключать этот предмет. Поэтому использовать старые логи как доказательство корректности v3 нельзя.

### 14.4. Интерпретация диагностических событий

- `ID_READ` — чтение существующего ID, а не создание нового ID.
- `CREATE` — создание новой записи.
- `MISSING_OR_STALE_RECORD` в предварительном audit — снимок состояния до возможной lazy registration; это не финальный FAIL.
- `PERSIST_CAPTURE_SKIP_NO_IDENTITY` — штатный пропуск записи, если предмет не должен иметь InstanceId.
- `GLP_BEGIN_REJECTED` для stackable — отказ от identity transfer, не отказ физического pickup.
- `GLP_TRANSFER_FAILED` для identity-excluded non-stackable может быть ложным диагностическим отказом: это отдельно выявлено в §6.2.
- PASS/FAIL можно выставлять только по завершённой цепочке событий и post-operation snapshot. При отсутствии конечного маркера статус должен быть `INSUFFICIENT DATA`.

---

## 15. Дополнительные классы вне namespace `mod`

Эти классы участвуют в ItemManager call-flow и должны иметь отдельные карточки в финальном каталоге:

- `smali/net/fdgames/GameEntities/Helpers/NPCBagLootable.smali` — adapter для companion bag, используемый `GrimoireV5$ExchangeOpener`; это отдельный legacy exchange path, а не обычный геройский инвентарь.
- `smali/net/fdgames/UI/Windows/GrimoireStackDropHelper.smali` — создаёт ground stack при drop из Hero Grimoire.
- `smali/net/fdgames/UI/Windows/HeroStackDropDialog.smali` — активный UI-класс выбора количества при drop.
- `smali/net/fdgames/UI/Windows/CompanionStackDropDialog.smali` — активный UI-класс выбора количества при drop спутника.
- `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali` — Hero Grimoire: refresh, drop, move, unequip, sync.
- `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` — Companion Grimoire: bag/equipment, render-time identity lookup, move/drop/equip.
- `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali` — обмен между Hero и Companion через grimoire.
- `smali/net/fdgames/UI/Windows/GrimoireV5$ExchangeOpener.smali` — создаёт `NPCBagLootable`, закрывает grimoire и открывает общий exchange/loot window.
- `smali/e/a/d/e/h.smali` и `smali/e/a/d/e/i.smali` — обфусцированные части с `.source CharacterWindow.java`; они обрабатывают контейнерный exchange/loot path. Не следует путать этот контейнерный интерфейс с обычным инвентарём героя.
- `smali/e/a/b/e.smali` (`.source MainMenuScreen.java`) и `smali/e/a/d/e1/u$n.smali` (`.source NewGameWindow.java`) — обфусцированная часть пути создания нового героя.
- `smali/e/a/b/b.smali` (`.source GameScreen.java`) — вызывает `GameData.d()`, который при определённых условиях доходит до `Player.y0()`.

`e/a/d/e/h` не имеет прямого соответствия в проверенном `deobf/CLASS_MAP.tsv`; в финальном документе он будет обозначен по `.source` metadata, а не по неподтверждённому deobf mapping.

---

## 16. Дополнительные findings по текущему исходнику

### 16.1. ItemMutationTraceDebug

В текущем Smali `ItemMutationTraceDebug.log()` не имеет `enabled` guard и всегда строит stack trace через `Thread.currentThread().getStackTrace()`. Он вызывается из низкоуровневых `Items` mutation methods, включая ADD_ITEM/REMOVE_SLOT.

Это объясняет большие диагностические логи и дополнительную работу на каждом физическом изменении предмета. Исторический Log 66 показывает 47 merge records и stack traces. Пользователь позднее подтвердил, что на диагностически облегчённой сборке Ground Loot merge ощущался мгновенным.

Текущий архив всё ещё содержит вызовы `ItemMutationTraceDebug.log()`. Поэтому диагностически облегчённая runtime-сборка и текущий Smali source пока не доказаны как одно состояние. Для будущего тестового build нужно сохранить структурные события ItemManager, но не включать полный stack trace на каждую мутацию без отдельной необходимости.

### 16.2. Повторные seed scans

`ContainerOwnerBindingBridge.bindMapContainer()` вызывается из `MapContainer.h()`, а `bindWorldContainer()` — из `WorldContainer.h()`. После binding они вызывают `ContainerIdentitySeed.seed()`.

В `seed()` для каждого non-stackable slot вызывается `getInstanceId()` даже если запись уже существует. `getInstanceId()` генерирует `ID_READ`. Следовательно, повторный вызов getter может создавать повторные ID_READ строки без создания новых InstanceId. Это нужно учитывать при разборе логов и оптимизировать отдельно от функциональной логики.

### 16.3. Companion exchange paths — два разных пути

- Собственная сетка Companion Grimoire: `GrimoireCompanionGearV5`.
- Exchange opener: `GrimoireV5$ExchangeOpener` создаёт `NPCBagLootable` и открывает общий `CharacterWindow` exchange/loot UI.

Оба пути существуют в текущем Smali. Они не являются обычным инвентарём героя. В финальном тест-плане их нужно различать и не объединять в один сценарий.

---

## 17. Статус документа

> **[SUPERSEDED]** «Версия 0.2» — устаревший паспорт. Актуальный паспорт — `00_AGENT_START_HERE.md`.

Это версия 0.2 рабочего аудита. Она уже содержит автоматический call-site census, исходный crash analysis, первые функциональные риски и provenance runtime-логов. Полный метод-за-методом аудит transfer bridges, owner lifecycle и low-level mutators ещё продолжается.

**Финальные тесты v3 не начинать до завершения аудита и устранения подтверждённых дефектов.**


---

## 18. OwnerToken matrix и slot namespace

### 18.1. Канонические владельцы

| ownerType | ownerId | Физические объекты | Где назначается |
|---|---|---|---|
| `HERO` | `PLAYER` | `GameData.backpack` и `CharacterInventory` героя | `HeroItemManagerBridge`, `GameData`, `Player.y0`, Hero Grimoire, equipment bridges |
| `COMPANION` | `NPC.spawn_id` | `NPC.bag()` и `CharacterInventory` спутника | `GrimoireCompanionGearV5`, `GrimoireExchangeV5`, `NPCBagLootable` |
| `MAP_CONTAINER` | `CurrentLevel:x:y` | `MapContainer.h()` Items | `ContainerOwnerBindingBridge.bindMapContainer()` |
| `WORLD_CONTAINER` | `id` | `WorldContainer.h()` Items | `ContainerOwnerBindingBridge.bindWorldContainer()` |
| `GROUND_LOOT` | `CurrentLevel:Loot.uniqueID` | `Loot.h()` Items | `GroundLootBridge.bindLoot()` |
| `LOST_BACKPACK` | `PLAYER` | `Player.lostBackpack` | `LostInventoryIdentityBridge` |
| `LOST_EQUIPMENT` | `PLAYER` | `Player.lostEquipment` | `LostInventoryIdentityBridge` |
| `RAW` | объектная идентичность | временно не привязанный объект | результат `resolveOwner()` до canonical bind |

`ItemOwnerRegistry.getOwner()` строит ключ `ownerType + ":" + ownerId`, хранит canonical token в `HashMap`, а `itemsOwners` связывает конкретные объекты `Items`/`CharacterInventory` с этим токеном через `WeakHashMap`.

Важно: у Hero backpack и Hero equipment разные физические объекты, но один OwnerToken `HERO:PLAYER`. Аналогично bag и equipment спутника разделяют `COMPANION:<spawn_id>`.

### 18.2. Slot namespace

- Backpack, container, ground loot, lost backpack: физические слоты `0..19`.
- Equipment: ItemManager slot codes `100..109`; `HeroEquipmentItemBridge` использует смещение `0x64` к индексам equipment slots `0..9`.
- Lost equipment использует тот же диапазон `100..109`.
- Slot code — ключ ItemRecord, а не физический индекс массива во всех классах. При разборе логов нельзя смешивать `CharacterInventory` index и ItemManager slot code.

---

## 19. Persistence: найденный риск при restore без данных

**STATIC-CONFIRMED conditional risk; runtime scenario not yet tested.**

Текущий `ItemManagerPersistence.restore(Data)` имеет следующий порядок:

1. `RESTORE_BEGIN`.
2. Если `Data == null`, переход на `RESTORE_NULL` и возврат.
3. Если версия неизвестна, переход на `RESTORE_UNKNOWN_VERSION` и возврат.
4. Только для поддерживаемой версии очищается `ItemStatusManager.owners`, затем импортируются записи.

Следовательно, ветви `RESTORE_NULL` и `RESTORE_UNKNOWN_VERSION` не очищают уже существующие ItemRecords.

В текущем архиве `ItemStatusManager.resetForNewGame()` и `ItemOwnerRegistry.resetForNewGame()` вызываются только из `GameData.a(PlayerCreation, int)`, то есть из создания новой игры. Отдельного reset перед загрузкой сохранения не найдено.

Возможный сценарий:
1. В одном процессе загружено сохранение A с ItemManagerData, записи находятся в `ItemStatusManager.owners`.
2. Игрок возвращается в меню и загружает старое сохранение B, созданное до добавления `itemManagerData`.
3. `Serializer` передаёт `null` в `ItemManagerPersistence.restore()`.
4. `RESTORE_NULL` возвращается без очистки.
5. Записи от сохранения A могут остаться в памяти и конфликтовать с физическими предметами сохранения B.

Для неизвестной версии Data действует аналогичный риск.

Исторический `item_manager_debug_69.txt` содержит `RESTORE_NULL`, но post-snapshot показывает нулевые `registryOwners`, `itemsOwners`, `statusOwners`. Это подтверждает только безопасный случай с пустым состоянием; оно не проверяет переключение с сохранения, в котором уже были ItemRecords.

**Предлагаемое исправление после завершения проверки:** добавить отдельный `ItemStatusManager.clearForRestore()` и вызывать его до проверки `Data == null`/version. Он должен очистить только ItemRecord state и сбросить `nextInstanceId`, не уничтожая привязки текущих физических объектов в `ItemOwnerRegistry`. После этого:
- valid Data импортируется;
- null Data оставляет пустое состояние, а новые ID создаются при штатной синхронизации;
- unknown version оставляет пустое состояние, а не наследует предыдущий save.

До реализации это остаётся release blocker для сценария переключения между старым и новым сохранением в одном процессе.

---

## 20. Low-level Items mutation census

Пересчитано по текущему `smali.zip`; прямые вызовы в текущем архиве:

| Метод `Items` | Число callsites | Роль |
|---|---:|---|
| `a(II)Z` | 12 | Добавление itemId/units; новые слоты вызывают transfer bridges |
| `c(II)V` | 5 | Низкоуровневая запись itemId в слот; вызывающий код обязан синхронизировать ItemRecord |
| `swapSlots(II)V` | 1 | Обмен физических слотов |
| `moveSlot(II)V` | 4 | Перемещение физических слотов |
| `j(I)V` | 23 | Удаление units из слота; сам метод не очищает ItemRecord |
| `i(I)V` | 12 | Удаление по itemId; вызывающий код отвечает за identity cleanup |
| `a()V` | 1 | Полный reset Items; единственный callsite — `Player.y0()` |
| `ekPurge()V` | 1 | Purge недействительных itemId; v3 добавил owner bind и `clearSlot` перед физическим удалением |
| `a(I)Z` | 17 | Добавление одного item |
| `a(ArrayList)Z` | 2 | Добавление списка Items |
| `h()V` | 4 | Нормализация stack units, не является identity mutation |

`Items.a(II)Z` вызывает `GroundLootPickupBridge.onBackpackNewSlot`, `CompanionBagTransferBridge.onBackpackNewSlot`, `HeroToCompanionTransferBridge.onCompanionNewSlot` и `TakeAllIdentityTransfer.onBackpackNewSlot` в ветви добавления нового non-stackable slot. Эти bridges проверяют собственное active state и destination object/slot.

`Items.j(I)V` и `Items.i(I)V` не выполняют универсальный `clearSlot` внутри себя. Это намеренно требует точечных hooks в callsites: без этого transfer мог бы потерять ItemRecord до того, как bridge перенесёт его в destination.

В текущем архиве не найдено внешних прямых записей `aput` в `Items.itemList` или `Items.stackUnits`. Это подтверждает, что известные mutation paths проходят через методы `Items`; однако все callsites `j(I)V` и `i(I)V` должны быть описаны в финальном hook registry.

---

## 21. Диагностика: дополнительные технические детали

### 21.1. File writer и разделители строк

`ItemStatusDebugLog.write()` открывает `FileOutputStream` в append mode, записывает ровно переданную строку, flush/close; автоматического `\n` он не добавляет. Каждый caller обязан передавать разделитель сам.

`ItemManagerLifecycleDiagnostic.dump()` добавляет `\n` между записями. `ItemOwnerMigrationDiagnostic.dump()` не добавляет `\n` после заголовка `OWNER_MAP_SNAPSHOT`. В результате в реальных логах встречаются склеенные фрагменты вида:

`OWNER_MAP_SNAPSHOT ... identity=...OWNER_MAP_SNAPSHOT ...`

Это не означает, что события слились в одну операцию; это дефект форматирования логов. В диагностическом патче нужно добавить разделитель после каждого migration snapshot.

### 21.2. Стоимость записи

`ItemStatusDebugLog.write()` открывает и закрывает файл на каждое событие. Вместе с:
- `ItemMutationTraceDebug` stack trace на каждую мутацию;
- повторными `ID_READ` из seed scans;
- множественными `PHYSICAL_AUDIT` при refresh;

это создаёт заметный I/O и объём логов. Для тестового build следует оставить структурные события, но отключить stack trace на каждую обычную мутацию. Полный stack trace должен включаться адресно для ошибок/аномалий.

### 21.3. Как читать `MISSING_OR_STALE_RECORD`

`HeroItemManagerBridge.sync()` и `GrimoireCompanionGearV5` сначала выполняют read-only `ItemManagerPhysicalAudit`, затем вызывают `getInstanceId()` в slot loop. Поэтому при первом открытии:
- предварительный audit может показать `MISSING_OR_STALE_RECORD`;
- следующий `getInstanceId()` создаёт запись `CREATE`;
- последующий snapshot должен показать `RECORD`.

Это штатная lazy registration последовательность. Нельзя считать первый `MISSING_OR_STALE_RECORD` окончательной ошибкой. Для PASS нужен post-sync snapshot, для FAIL — отсутствие записи после завершения sync для предмета, который обязан иметь InstanceId.

---

## 22. New Game: точка вызова и причина её положения

Текущая последовательность `GameData.a(PlayerCreation, int)`:

1. `ItemStatusManager.resetForNewGame()`.
2. `ItemOwnerRegistry.resetForNewGame()`.
3. Создаётся `GameData.backpack`.
4. Создаётся `Player`; его конструктор вызывает `Player.C0()` и формирует стартовые предметы/экипировку.
5. Новый `Player` назначается в `GameData.player`.
6. v3 вызывает `HeroItemManagerBridge.sync()`.
7. После sync инициализируется остальное состояние.
8. Вызывается `GameLevelData.k()`.
9. Вызывается `Serializer.b(slot)`.

Следовательно, точка синхронизации стоит до инициализации/создания начального save slot. Переносить её бездумно в `MainMenuScreen` после возврата из `GameData.a()` нельзя: можно пропустить момент начальной синхронизации до save initialization.

Обфусцированный `NewGameWindow` listener `e/a/d/e1/u$n.changed()` прикреплён к `TextButton` (не к TextField listener). Он:
- копирует текст имени в `PlayerCreation`;
- проверяет длину 3..20;
- при неверной длине открывает `NAME_LENGHT` dialog и возвращается;
- при правильной длине вызывает `e/a/b/e.a(PlayerCreation, int)`;
- скрывает NewGameWindow.

Значит, повторные ошибки валидации имени не вызывают ItemManager. Единственный найденный прямой путь создания нового Player проходит через подтверждение корректного имени.

**Предпочтительное исправление VerifyError:** оставить точку вызова внутри `GameData.a()` до `Serializer.b(slot)`, но заменить register-heavy inline block на один вызов `HeroItemManagerBridge.syncCurrentHero()`. Новый helper сам получает `GameData`, `backpack`, `player.sheet` и `CharacterInventory` в собственных локальных регистрах. Это уменьшает вмешательство в исходный метод и устраняет повторное использование `v2` как Boolean/Reference. До полной проверки helper не внедрять.

---

## 23. Player.y0(): уточнённая семантика вызовов

В текущем `ScriptedAction.a()` корректная packed-switch table сопоставляет ordinal `71` с `ActionType.PlayerRobbed`; эта ветвь вызывает `Player.y0()`, затем сбрасывает `introMessageShown` и выполняет дополнительный player action.

Второй callsite — `GameData.d()V`, который вызывается из `GameScreen` при инициализации/переходе. Он вызывает `Player.y0()` только в условной ветви, зависящей от `ExiledKingdoms.h`, realTime и параметров Player.

В доступном историческом аудите поиск `PlayerRobbed` в `rules.zip`, `world.zip`, `tmx.zip` не выявил конкретного ресурса, который запускает этот action. Поэтому:
- тип ScriptedAction установлен;
- кодовый call path установлен;
- конкретный квест/игровой триггер остаётся UNRESOLVED;
- ручной тест `Player.y0()` не включается в обязательную программу без найденного реального триггера.

---

## 24. Текущие приоритеты до тестирования

> **[SUPERSEDED]** Пункт 1 (VerifyError) закрыт (§26). Остальные пункты — см. `01_FINDINGS_REGISTER.md`.

1. Исправить VerifyError в `GameData` безопасным helper-вызовом, сохранив sync до `Serializer.b(slot)`.
2. Исправить `GroundLootBridge.mergeSlot()` для identity-excluded non-stackable предметов.
3. Исправить `GroundLootPickupBridge` так, чтобы отсутствие InstanceId у исключённого предмета не превращалось в `GLP_TRANSFER_FAILED`.
4. Исправить `ItemManagerPersistence.restore()` для null/unknown version, чтобы не наследовать ItemRecords от предыдущего save.
5. Восстановить или явно снять требование 20-slot Ground Loot guard: текущий class orphaned.
6. Привести diagnostics к завершённым boundary events, owner-aware snapshots и корректным line separators.
7. Только после этого продолжать полный branch-by-branch аудит остальных transfer bridges.

Статус остаётся: **рабочий аудит, не готов к финальным тестам**.


---

## 25. Подготовлен отдельный кандидат исправления startup VerifyError

Файл: `GameData_VerifyError_fix_v2_helper.zip`

- SHA-256: `5b688c98537622175fd6e4b305b47dfdddb2ff1fa892bf968a159375a1d056c7`
- Внутри 2 файла:
  - `smali/net/fdgames/GameWorld/GameData.smali`
  - `smali/net/fdgames/mod/HeroItemManagerBridge.smali`

Изменение:
- В `GameData.a(PlayerCreation, int)` inline register block заменён на `invoke-static {p0}, HeroItemManagerBridge.syncCurrentHero(GameData)V`.
- `v2` в `GameData` остаётся Boolean и доходит до последующих `iput-boolean` без перезаписи ссылкой.
- Новый helper получает `backpack`, `player`, `player.sheet`, `sheet.inventory` в собственных регистрах и вызывает существующий `HeroItemManagerBridge.sync(...)`.
- Точка вызова остаётся после назначения нового `GameData.player` и до последующей инициализации/save-slot call.

Статические проверки кандидата:
- ZIP CRC пройден.
- Только 2 файла.
- В `GameData` `.locals 3` не меняется.
- В helper `.locals 3`, используются только `v0..v2`, branch target существует.
- Сигнатуры полей `GameData.backpack`, `GameData.player`, `Character.sheet`, `CharacterSheet.inventory` сверены с текущим Smali.
**Не собрано и не проверено ART/DEX verifier.** Этот кандидат исправляет конкретный VerifyError, но не доказывает отсутствие других VerifyError в остальных изменённых классах. Он заменяет прежний `GameData_VerifyError_fix_v1.zip`; применять обе версии вместе нельзя.


---

## 26. Runtime acceptance: startup after VerifyError helper fix

**RUNTIME-CONFIRMED — user report, 14 November 2026**

User reports: **"Запуск игры успешен."**

This confirms that the tested build launches successfully after applying `GameData_VerifyError_fix_v2_helper.zip`.

### What this closes
- The startup failure previously observed in `GameData.a(PlayerCreation, int)` due to register `v2` changing from Boolean to `CharacterSheet` is no longer reproduced in the tested build.
- The helper-based integration `HeroItemManagerBridge.syncCurrentHero(GameData)` is accepted for startup on the tested device/build.
- The earlier `GameData_VerifyError_fix_v1.zip` remains superseded; do not combine it with v2.

### What this does not close
- This launch result does not prove every ItemManager method, transfer bridge, save/restore path, or container lifecycle path is correct.
- It does not prove that a new game has correct initial item records, that loading/switching saves is safe, or that Ground Loot merge/pickup works for identity-excluded items.
- It does not establish APK build reproducibility or compatibility with a different Smali baseline.
- No detailed log or exact installed APK hash was supplied with this confirmation.

**Audit status update:** startup VerifyError blocker is closed for the tested build. The remaining audit findings and release blockers in §§6, 7, 19, 24 remain open until independently corrected and verified.


---

## 27. Reconciliation with the successful startup build

The latest user runtime report confirms successful game launch after applying `GameData_VerifyError_fix_v2_helper.zip`.

### 27.1. Source archive vs tested overlay

The last uploaded archive still available to this audit is:
- `smali(20261114-172043).zip`
- SHA-256 `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`

This archive contains the v3 inline hook:
`GameData.a(PlayerCreation, int) -> HeroItemManagerBridge.sync(Items, CharacterInventory, CharacterSheet)`.

It does **not** contain `syncCurrentHero(GameData)` and does not include the helper method in `HeroItemManagerBridge`.

The separate helper patch was overlaid in the working environment to reconstruct the expected post-fix source:
- Reconstructed archive SHA-256: `3112c433ce525532987ae55e2532528b42a6c539d55e64721e5c4e6138202532`.
- This is a deterministic composition of the uploaded v3 archive and the exact two-file helper patch. It is **not** a user-uploaded archive and is not proof that the installed APK contains byte-for-byte this source.
- User's successful launch is recorded as runtime confirmation for the build they tested.

**Required provenance before further code changes:** obtain the exact post-helper Smali archive exported from the build that launched successfully. Until then, code-level findings are tied to the v3 source plus the helper patch overlay, not a verified post-build archive.

### 27.2. VerifyError closure

The v2 helper fix replaces the inline block in `GameData.a(PlayerCreation, int)` with:
`HeroItemManagerBridge.syncCurrentHero(GameData)`.

The helper:
- obtains `GameData.backpack`;
- obtains `GameData.player`;
- obtains `Character.sheet`;
- obtains `CharacterSheet.inventory`;
- invokes existing `HeroItemManagerBridge.sync(...)`.

The original `GameData` method retains `.locals 3` and does not reuse `v2` as an object register. The user's successful startup closes the observed launch crash for the tested build.

---

## 28. Полный каталог методов ItemManager

> **[MOVED TO APPENDIX]** Содержимое §28 перенесено в `ItemManager_Audit_v1_5_3_APPENDIX_registries.md` (без изменений).

## 29. Группированный реестр вызовов из игрового кода

> **[MOVED TO APPENDIX]** Содержимое §29 перенесено в `ItemManager_Audit_v1_5_3_APPENDIX_registries.md` (без изменений).

## 30. Detailed lifecycle of the core identity registry

### 30.1. `ItemOwnerRegistry`

- `getOwner(ownerType, ownerId)` constructs the stable key `ownerType:ownerId`, returns an existing `OwnerToken` or creates one.
- `bindItems(items, ownerType, ownerId)` calls `ItemManagerVerifyDiagnostic.probe(items)`, obtains the canonical token, migrates any RAW-keyed records via `ItemOwnerMigration.migrate(items, token)`, then writes `itemsOwners[items] = token`.
- `resolveOwner(object)` returns the mapped token when the object is present in `itemsOwners`; otherwise it returns the original object unchanged. Therefore an unbound object can still be used as a raw owner key.
- `clearOwner(ownerType, ownerId)` clears ItemStatusManager records for the canonical token and removes the token from the `owners` map. It does not directly walk `itemsOwners`; the only current callsites are `LostInventoryIdentityBridge.onLoseBegin()`, whose old LOST object lifecycle is separately covered by the already-closed F0/J0 audit.
- `unbindItems(items, ownerType, ownerId)` removes only the exact object mapping. It clears the shared owner record map and canonical token only when no other Items object still maps to that token.
- `resetForNewGame()` clears both canonical owners and object-to-owner mappings.
- `clearOwnerType(type)` clears records and removes all canonical tokens and object mappings for that type. Current callsite: `GroundLootBridge.resetAll()` for `GROUND_LOOT`.

### 30.2. `ItemStatusManager`

- `getRecord(object, slot, itemId, create)` is the single internal gate for record reads/creation.
- It first rejects non-positive IDs, unknown Rules IDs, actual stackables and explicit exclusions via `shouldSkipInstanceId`.
- For an excluded/unknown/stackable item it calls `clearSlot(object, slot)` and returns null. This intentionally removes stale legacy records from that exact slot.
- Otherwise it resolves the owner, obtains or creates the owner HashMap, and reads the record by slot.
- If the slot record exists for a different itemId, it logs `SLOT_ITEM_MISMATCH_OLD`. If `create=true`, it replaces the record with a new `ItemRecord(itemId, nextInstanceId)` and increments the counter.
- `getInstanceIdIfExists` uses `create=false`; `getInstanceId` uses `create=true`.
- `clearSlot` removes exactly one slot record after resolving owner.
- `clearOwner` removes the whole record map for one resolved owner token.
- `swapSlots` exchanges records at two keys, including null/empty sides.
- `moveSlot` moves a record only if the source key has one; it removes the destination record first only by overwriting after source read, so callers must ensure physical destination semantics are correct.
- `transferSlot` is permissive: if source owner/map/record is missing it silently returns; otherwise it removes destination record and moves the source record. Caller must validate the destination physical slot.
- `transferSlotIfMatches` is guarded: it validates both owners, source map, source record, exact itemId and empty destination record; returns false on any mismatch and logs the reason. It does not itself inspect physical destination itemId; bridges do that before calling it.
- `resetForNewGame` clears ItemStatusManager owner maps and resets `nextInstanceId=1`.
- `setStatus/hasStatus/isStatusActive/getStatusValue/getStatusExpiry/removeStatus` operate on `ItemRecord.statuses`. No direct game/UI callsites for these status API methods were found outside ItemStatusManager in the current archive; this remains a dormant foundation, not active gameplay functionality.

### 30.3. Slot namespace: exact mapping

The Hero equipment namespace is **100–111**. The earlier v0.5 wording `100–109` was incorrect.

`HeroItemManagerBridge.sheetIndexToSlotCode()` returns the raw equipment index mapping below. `HeroItemManagerBridge.sync()` adds `0x64` (100) to each returned raw index before using it as an ItemRecord slot key.

| CharacterSheet array index | Equipment field | Raw slot index returned | ItemManager slot key |
|---:|---|---:|---:|
| 0 | `slot_head` | 2 | 102 |
| 1 | `slot_body` | 3 | 103 |
| 2 | `slot_hands` | 4 | 104 |
| 3 | `slot_legs` | 5 | 105 |
| 4 | `slot_feet` | 6 | 106 |
| 5 | `slot_ring` | 10 | 110 |
| 6 | `slot_mainhand` | 0 | 100 |
| 7 | `slot_offhand` | 1 | 101 |
| 8 | `slot_cloak` | 7 | 107 |
| 9 | `slot_necklace` | 9 | 109 |
| 10 | `slot_ring2` | 11 | 111 |
| 11 | `slot_belt` | 8 | 108 |

Thus all equipment keys are 100–111, with a non-sequential mapping to physical CharacterInventory fields. Backpack/container/ground-loot slots remain 0–19. This is a documentation correction only.

## 31. Identity-exclusion audit across all transfer bridges

The explicit exclusions 2600, 2601 and 2613 were introduced centrally in `ItemStatusManager.shouldSkipInstanceId()`. All direct calls to `getInstanceId`, `getInstanceIdIfExists`, `isStackableItem`, `isIdentityExcluded`, and `transferSlotIfMatches` were rechecked.

### 31.1. Confirmed functional defect: Ground Loot pile merge

**STATIC-CONFIRMED — conditional functional defect if an excluded item can enter Ground Loot.**

`GroundLootBridge.mergeSlot(Loot destination, Loot source, slot)`:
1. Reads the physical source slot and determines whether it is stackable.
2. For non-stackable items, reserves a free destination slot.
3. Adds the physical item to destination `Items`.
4. Calls `ItemStatusManager.getInstanceId(sourceItems, sourceSlot, itemId)`.
5. Requires the returned InstanceId to be non-zero.
6. Calls `transferSlotIfMatches`.
7. If either step fails, rolls back the exact destination slot and returns false.

For excluded non-stackable items, `getInstanceId()` intentionally returns 0 and creates no record. The bridge therefore rolls back the physical destination add and returns false.

`Loot`'s merge method treats false as an incomplete merge and keeps the source Loot alive. Thus the item is not lost, but the ground-pile consolidation cannot complete for excluded quest items. This is a real behavioral inconsistency: “no individual identity required” must not mean “cannot be moved between two Loot objects”.

The bridge must distinguish:
- identity required and successfully transferred;
- identity explicitly not required, physical move may complete without a record;
- identity required but transfer failed, rollback physical destination.

No fix has been applied yet.

### 31.2. Diagnostic false failure: Ground Loot pickup

**STATIC-CONFIRMED — diagnostic classification defect; physical pickup is not proven to fail.**

`GroundLootPickupBridge.begin()`:
- rejects actual stackables;
- validates the source owner is `GROUND_LOOT`;
- calls `getInstanceId()` for every non-stackable item;
- activates the transfer state without checking whether the returned ID is zero.

At `finish()`, after the physical source slot has been removed and the destination Hero backpack slot contains the item, it calls `transferSlotIfMatches()`. For an explicitly excluded item there is no source record, so this returns false and logs `GLP_TRANSFER_FAILED` / `GLP_SOURCE_RECORD_PRESERVED_FOR_DIAGNOSTICS`.

The physical pickup has already happened. The bridge does not roll back the destination item. Therefore the event is a false identity-transfer failure for an item that intentionally has no identity record, not proof of failed pickup.

Required semantic outcome: `GLP_NO_IDENTITY_REQUIRED` or equivalent terminal event, distinct from true `GLP_TRANSFER_FAILED`.

### 31.3. Other bridge paths checked

- `HeroItemManagerBridge.sync`: calls `getInstanceId`; a zero result for excluded items is ignored. No rollback path.
- `ContainerIdentitySeed`: skips actual stackables; `getInstanceId` returns zero for exclusions. No physical mutation.
- `GroundLootIdentitySeed`: same seeding-only behavior; no physical rollback.
- `RewardItemIdentityBridge`: attempts `getInstanceId` for non-stackables; zero for exclusions is ignored. Physical reward insertion remains in original game method.
- `HeroToCompanionTransferBridge.begin`: requires positive ID before activating transfer state. Excluded item follows the original physical transfer without identity metadata.
- `CompanionBagTransferBridge.begin`: uses `getInstanceIdIfExists`; no record means no identity transfer state. Physical path remains original.
- `ContainerItemIdentityTransfer.begin`: requires an existing source record before activating; excluded item is not intercepted.
- `ContainerToHeroTransferBridge.begin`: requires an existing source record; excluded item is not intercepted.
- `TakeAllIdentityTransfer.beginItem`: requires an existing record; Ground Loot lazy-seed then rechecks record. For excluded item no record is created and the identity-specific state is not activated; physical TAKE ALL path remains original.
- `LostInventoryIdentityBridge`: no-record paths fall through to original physical add/recovery behavior. The existing F0/J0 lifecycle has extensive runtime coverage and remains closed; no new change proposed here.
- `HeroBackpackRemovalBridge` / `HeroEquipmentItemBridge`: clear stale identity records for non-stackables before original removal; for exclusions this is a harmless no-record cleanup.
- `ItemManagerPersistence`: capture/restore filters by `shouldSkipInstanceId`, consistent with the central policy.

Only `GroundLootBridge.mergeSlot` changes physical behavior for excluded items in a way that prevents the intended move. `GroundLootPickupBridge` produces a false failure diagnostic but does not undo the physical pickup.

---

## 32. Persistence restore: null/unknown-version branch

**STATIC-CONFIRMED conditional risk; not yet runtime-reproduced.**

`Serializer.a(int,int)` unconditionally reads `SaveGameData.itemManagerData` and calls `ItemManagerPersistence.restore(data)` after normal game state load.

`ItemManagerPersistence.restore()`:
- for version 1, logs `RESTORE_BEGIN`, snapshots current state, clears `ItemStatusManager.owners`, imports valid records and sets nextInstanceId;
- for null Data, logs `RESTORE_NULL` and returns without clearing current ItemStatusManager.owners;
- for unknown version, logs `RESTORE_UNKNOWN_VERSION` and returns without clearing current ItemStatusManager.owners.

`GameData.N()` only clears the static `GameData.a` singleton; it does not reset ItemManager or ItemOwnerRegistry. `resetForNewGame()` is called by the New Game path, not by the serializer load path.

Therefore, if the same app process loads save A with ItemManagerData and then loads save B without the field (older save), the second `restore(null)` can leave save A's ItemRecords in memory. The same applies to unknown version.

Historical `RESTORE_NULL` evidence only showed zero records before/after and did not exercise the non-empty prior state.

This is a conditional lifecycle risk requiring a targeted fix or a test with two saves in one process. It is not yet an observed user-facing defect. Before release, the restore contract should guarantee that null/unknown data produces an empty ItemManager record state, not the previous save's state.

---

## 33. Physical audit context deficiency

**STATIC-CONFIRMED diagnostic coverage gap.**

`ItemManagerPhysicalAudit.auditBag(Items)` logs only:
- `PHYSICAL_AUDIT_BAG_BEGIN`;
- one `PHYSICAL_AUDIT slot=... itemId=... status=...` per non-empty slot;
- `PHYSICAL_AUDIT_BAG_END`.

`auditEquipment(CharacterInventory, CharacterSheet)` logs analogous equipment markers.

`auditSlot()` does not log:
- `ownerType`;
- `ownerId`;
- canonical token identity;
- object identity of the Items/CharacterInventory being audited;
- operation/session identifier linking pre-audit and post-audit.

Thus two audits from Hero and Companion with the same slot/itemId can be ambiguous in a combined log. This is a genuine observability gap, not evidence that the owner mapping itself is wrong.

A future diagnostics patch should resolve the owner token once and append ownerType/ownerId to the audit header and each slot record, while retaining current status values. It must not call `getInstanceId()` during the read-only audit because that would mutate the state being measured.

---

## 34. Updated findings and priorities

> **[OBSOLETE IDs]** В этой таблице номера F-004…F-008 использованы в устаревшей нумерации (F-004 = Restore(null), F-005 = audit owner context, F-006 = provenance, F-007 = CapacityGuard, F-008 = trace). С §42/§47 и далее действует другая нумерация. Авторитетна `01_FINDINGS_REGISTER.md`. Таблица удалена как дубликат.

*[таблица findings удалена: 10 строк; см. `01_FINDINGS_REGISTER.md`]*

No code has been changed in this audit update. The next action remains a complete review of every transfer bridge and original-game hook, followed by a consolidated fix plan. Do not begin final acceptance tests until the open high-severity findings are resolved.



---

## 37. Inventory of historical patch archives and source reconciliation

The following ZIPs are present in the working project files. Their contents were compared byte-for-byte with the uploaded v3 Smali archive.

| Patch archive | Comparison with current v3 source | Audit disposition |
|---|---|---|
| `ItemManager_IntegrationGaps_patch_v3.zip` | Its 9 files are the v3 changes in current source | Current integration baseline |
| `GameData_VerifyError_fix_v2_helper.zip` | Separate 2-file overlay; user reports successful launch after applying | Applied to tested build; source archive still needs refresh |
| `Container_InitialIdentitySeed_patch_v2.zip` | Both files byte-identical to current source | Already included |
| `OwnerInitialIdentitySeed_patch_v3.zip` | All 3 files byte-identical to current source | Already included |
| `GroundLoot_Unified_System_patch_v2.zip` | All 4 files byte-identical to current source | Already included |
| `GroundLoot_Diagnostics_On_patch_v1.zip` | Both files byte-identical to current source | Current diagnostic-on state |
| `GroundLoot_Diagnostics_Off_patch_v1.zip` | Differs in `ItemStatusDebugLog` and `ItemMutationTraceDebug` | Not included in current source; disables all ItemManager file logging, not only stack traces |
| `GroundLoot_UnifiedMerge_SafeOverflow_patch_v1.zip` | Older `GroundLootBridge` version; it removes the `GroundLootIdentitySeed` call now present in v2 | Superseded; do not apply |
| `HeroItemCreationLifecycle_patch_v1.zip` | `GameData.smali` and `Player.smali` match current v3, but `ScriptedAction`, `Patching`, `PlantSpawn` differ and `HeroItemGrantBridge` is absent from current | Historical uninstalled draft; do not apply pending item-grant classification |
| `MapContainer_InitialIdentitySeed_patch_v1.zip` | Older `ContainerOwnerBindingBridge`; current v3 differs | Superseded |
| `ItemManager_IntegrationGaps_patch_v1/v2.zip` | Include abandoned `QuestItemRemovalBridge`/`HeroItemGrantBridge` changes | Scratch drafts; do not apply |
| `ItemRemovalIdentityCleanup_patch_v2.zip` | Contains quest-removal hooks absent from current source | Abandoned; do not apply |
| `QuestItemRemoval_ItemRecordCleanup_patch_v1.zip` | Contains quest-removal hooks absent from current source | Abandoned; do not apply |

The diagnostics-off patch changes `ItemStatusDebugLog.enabled` from true to false and adds an early return in `ItemMutationTraceDebug`. Because all `ItemStatusDebugLog.write()` calls check the same flag, it suppresses the entire ItemManager file log, including lifecycle and transfer events. It is suitable only as a performance/release profile, not for acceptance testing. A future test profile should keep structured events enabled while independently disabling per-mutation stack traces.

The exact post-helper source archive has not yet been uploaded. The audited effective source is reconstructed by overlaying the two files from `GameData_VerifyError_fix_v2_helper.zip` onto `smali(20261114-172043).zip`; its SHA-256 is `3112c433ce525532987ae55e2532528b42a6c539d55e64721e5c4e6138202532`. This is a reproducible reconstruction, not the user's exported installed source archive.

---

## 38. Obfuscated game/UI code touched by ItemManager

### 38.1. `e/a/d/e/h.smali` — `.source CharacterWindow.java`

The exact obfuscated descriptor `Le/a/d/e/h;` was not found in the checked `deobf/CLASS_MAP.tsv`. The source metadata identifies the Java source file as `CharacterWindow.java`, but the real deobfuscated class name is not asserted.

Methods containing ItemManager calls:

- `private a(I)V` — handles the shop-sale branch and the Hero-to-lootable deposit branch. In the shop branch, `ShopSaleItemRecordBridge.removeSoldItem()` clears the sold item's record before `Items.i(itemId)` removes it. In the non-shop branch, `HeroToCompanionTransferBridge` and `ContainerItemIdentityTransfer` wrap the physical `Lootable.b(itemId)` insertion; on success the Hero backpack source is removed and the identity bridge finishes. The code's literal event names include `STORE_TO_CONTAINER_*`; in project terminology this operation is **deposit to container**, while **STORE means shop sale only**.
- `private t()V` — drop action. Calls `DropIdentityDiagnostic.beginDrop()`, invokes the original `GameLevel.a(III)` ground-drop method, clears the source slot when appropriate, and calls `finishDrop()`.
- `public a()V` — TAKE action. Starts `GroundLootPickupBridge`, `CompanionBagTransferBridge`, and `ContainerToHeroTransferBridge`; calls the original Player add method; on success removes the source item and finishes the relevant identity bridges. The bridges activate only when the resolved owner type matches their path.
- `public a(ILootable;Character;)V` — container-window setup/open path. Sets the active Lootable, logs window open, and obtains Items through `Lootable.h()`, which reaches the MapContainer/WorldContainer binding hooks.
- `public c()V` — window close boundary logging.
- `public k()V` — TAKE ALL UI action. Calls the original Lootable bulk-take method; the underlying `Items.h()` method contains `TakeAllIdentityTransfer` hooks.
- `public l()V` — window refresh boundary and container UI rebuild.

### 38.2. `e/a/d/e/i.smali` — CharacterWindow slot interaction listener

`.method public touchDown(Event,FFII)Z` contains two direct `ItemStatusManager.moveSlot()` calls:
- Hero backpack branch: after original `Items.b(from,to)`, it moves the matching ItemRecord keys.
- active Lootable Items branch: after original `Items.b(from,to)`, it moves the matching ItemRecord keys.

This code path is documented because it is an actual ItemManager hook in the obfuscated UI. It does not create a new test request: the user has stated that manual slot reorder/drag is not available in the current UI. Do not request A1/A2 or manual reorder tests unless the UI behavior changes.

### 38.3. New-game entry chain

- `e/a/d/e1/u$n.smali` (`.source NewGameWindow.java`) validates the name length (3–20) before continuing.
- `e/a/b/e.smali` (`.source MainMenuScreen.java`) calls `GameData.a(PlayerCreation,int)` after valid confirmation.
- `GameData.a(...)` assigns the newly created Player, then calls `HeroItemManagerBridge.syncCurrentHero(GameData)` in the helper-fixed overlay.
- `syncCurrentHero()` reads `GameData.backpack`, `GameData.player`, `Character.sheet`, and `CharacterSheet.inventory`, then delegates to the existing `HeroItemManagerBridge.sync(...)`.
- Invalid-name dialog retries occur before the GameData call and do not invoke ItemManager.

### 38.4. Player reset chain

- `e/a/b/b.smali` (`.source GameScreen.java`) calls `GameData.d()`.
- `GameData.d()` contains a conditional call to `Player.y0()`.
- `ScriptedAction.a()` has a separate `ActionType.PlayerRobbed` branch that calls `Player.y0()`.
- No concrete in-game script/quest trigger for `PlayerRobbed` has been identified in the available resource search. The call graph is static-confirmed; the trigger remains unresolved. The user already excluded this from the acceptance test plan.

---

## 39. Companion Grimoire vs legacy exchange adapter

These are distinct paths and must not be conflated.

### 39.1. Actual Companion Grimoire path

`GrimoireCompanionGearV5`:
- `buildSlots()` binds the companion `CharacterInventory` to `COMPANION:<spawn_id>` and runs `auditEquipment()`.
- `makeSlot()` calls `getInstanceId()` for rendered equipment slots.
- `buildBag()` binds the companion bag to the same owner token, runs `auditBag()`, and calls `getInstanceId()` for occupied bag slots.
- `equipItem()` and `unequipSlot()` call `ItemStatusManager.swapSlots()` so the bag slot and equipment slot share one owner namespace.
- `moveBagSlot()` calls `swapSlots()` for bag slot identity records.
- `dropBagSlotOne()` / `dropBagSlotAmount()` clear the source record after physical drop.
- `useOnCompanion()` clears the bag slot record after item consumption.
- `GrimoireExchangeV5.transferSlot()` handles Hero↔Companion transfer inside the Grimoire exchange UI and uses `ItemStatusManager.transferSlot()` after the physical operation.

This is the path relevant to the user's current Companion Grimoire tests.

### 39.2. `NPCBagLootable` legacy adapter

`NPCBagLootable` binds and seeds the NPC bag when constructed. Its known caller is `GrimoireV5$ExchangeOpener`, which wraps the companion bag as a `Lootable` and opens the legacy CharacterWindow exchange path. It is not the ordinary companion inventory, and it is not the same code path as the Companion Grimoire's own bag grid.

The class remains in source because the exchange opener still references it. Whether that opener is actively used in the user's current UI flow is not established here. Do not substitute it for the Companion Grimoire acceptance test.

---

## 40. Shop sale vs container deposit: exact separation

`ShopSaleItemRecordBridge.removeSoldItem(Items,itemId,amountIndex)`:
1. Binds the Hero backpack to `HERO:PLAYER`.
2. Finds the first matching physical slot using `Items.f(itemId)`.
3. Clears that slot's ItemRecord.
4. Calls original `Items.i(itemId)` removal.
5. The obfuscated `CharacterWindow.private a(I)V` loops once per quantity sold, so repeated identical non-stackable copies are cleared one by one.

The non-shop branch of the same obfuscated method deposits items into a `Lootable` container and uses `ContainerItemIdentityTransfer`/`HeroToCompanionTransferBridge`. That branch is not called STORE in project documentation; retain the literal source log labels only when quoting actual log events.

---

## 41. Additional diagnostic findings

### 41.1. `ItemManagerPhysicalAudit` line separators

`auditBag()` and `auditEquipment()` call `ItemStatusDebugLog.logText()` for BEGIN/END markers without appending `\n`. `auditSlot()` also logs each `PHYSICAL_AUDIT` string without a line terminator. The writer itself does not append a newline.

As a result, multiple physical audit rows concatenate in the file (e.g. `...STACKABLE_NO_RECORDPHYSICAL_AUDIT slot=...`). This is a log-formatting defect and can confuse parsers. It does not mean the events were skipped. A diagnostics patch should append a newline to each audit record.

### 41.2. `ItemManagerPhysicalAudit` is not fully read-only

Although the audit only requests `getRecordIfExists()`, that method calls the shared `getRecord(..., create=false)`. For unknown, stackable, or explicitly excluded IDs, `getRecord()` calls `clearSlot()` before returning null. Thus the physical audit can clean stale records for ineligible items. For an eligible item with a mismatched record itemId, it logs `SLOT_ITEM_MISMATCH_OLD` but does not clear it on the `create=false` path.

This behavior must be understood when interpreting audit output:
- `STACKABLE_NO_RECORD` / `IDENTITY_EXCLUDED_NO_RECORD` may coincide with a deliberate stale-record cleanup.
- `MISSING_OR_STALE_RECORD` can leave the mismatched old record in place until a later create/clear path.
- A preliminary mismatch is not automatically a functional failure; check the completed operation and final snapshot.

### 41.3. Migration conflict policy

`ItemOwnerMigration.migrate(rawObject, canonicalToken)`:
- moves the whole RAW map if the canonical map is absent;
- otherwise merges only slot keys absent from the canonical map;
- if both maps contain the same slot key, the canonical record wins and the legacy record is logged as `MIGRATE_CONFLICT_LEGACY` then discarded with the legacy map.

No `MIGRATE_CONFLICT_LEGACY` or `MIGRATE_CONFLICT_CANONICAL` events were found in the reviewed runtime logs. The conflict policy is therefore statically understood but not runtime-exercised.

---

## 42. Updated audit findings

> **[REGISTER DUPLICATE REMOVED]** Таблица findings удалена как дубликат; см. `01_FINDINGS_REGISTER.md`.

*[таблица findings удалена: 13 строк; см. `01_FINDINGS_REGISTER.md`]*

No source code has been changed by this audit update. All new findings are documentation/static-analysis results. The next phase is to finish branch-by-branch review of every bridge and then consolidate the smallest safe correction set. Do not start final acceptance tests until the open High findings are resolved.


---

## 43. Seed scan call frequency and diagnostic performance

`ContainerOwnerBindingBridge.bindMapContainer()` and `bindWorldContainer()` are called from `MapContainer.h()` and `WorldContainer.h()` respectively. In the current source, the interface call `Lootable.h() -> Items` has 8 direct callsites across the obfuscated CharacterWindow and diagnostic adapter paths. This is not a per-frame render hook. Each invocation performs one bounded 20-slot seed scan.

Repeated `ID_READ` records can therefore arise from repeated container open/refresh/action access, but the static call graph does not support claiming that the scan runs every frame. Treat repeated ID_READ as an expected read of an existing record, not as repeated InstanceId creation.

`ItemMutationTraceDebug`, by contrast, is invoked directly from low-level `Items` mutation methods and obtains up to 18 stack frames per mutation. That is a distinct performance cost. The available Diagnostics-Off patch disables all ItemManager file logging, so it cannot be used for the six acceptance tests that depend on logs. A future diagnostic profile should use two independent switches:
- structured ItemManager events: enabled;
- per-mutation stack trace: disabled by default, enabled only for targeted debugging.

---

## 44. Scope note: physical inventory objects vs user-facing UI

The user-facing ordinary inventory screens no longer exist. The internal objects still exist and are used as backing storage:
- `GameData.backpack` is the physical Items store displayed by Hero Grimoire;
- `NPC.bag()` / companion bag is the physical Items store displayed by Companion Grimoire;
- `CharacterInventory` is the internal equipment-slot model, not a separate ordinary inventory screen;
- MapContainer, WorldContainer and Ground Loot remain `Lootable` physical sources/destinations.

This distinction is important for the audit: Smali references to `Items` or `CharacterInventory` do not imply that the removed ordinary inventory UI exists. No test should be requested against that nonexistent UI.


---

## 45. High-priority finding: Hero owner is not rebound on ordinary save load

**STATIC-CONFIRMED lifecycle gap; runtime impact is conditional on the first action after loading.**

### 45.1. What restore actually reconstructs

`ItemManagerPersistence.restore(Data)`:
- reads each `OwnerData`;
- calls `ItemOwnerRegistry.getOwner(ownerType, ownerId)`;
- places the restored slot records under that canonical `OwnerToken`;
- does not bind the loaded physical `GameData.backpack` object into `ItemOwnerRegistry.itemsOwners`.

The static `itemsOwners` WeakHashMap is process memory and is not serialized. After a cold app start, it is empty until an owner binding path runs.

The current callsite census shows:
- `HeroItemManagerBridge.sync()` is called from Hero Grimoire refresh and from `Player.y0()`;
- the new-game path calls `syncCurrentHero(GameData)` after assigning the new Player;
- no corresponding `HeroItemManagerBridge.sync()` or `bindItems(GameData.backpack,"HERO","PLAYER")` call exists in the Serializer load path.

Therefore after loading an existing save, persisted records may exist under canonical `HERO:PLAYER`, while the actual `GameData.backpack` object still resolves to itself (RAW) until Hero Grimoire refresh or another explicit bind path.

### 45.2. Why this matters for single-item transfers

`ItemManagerPersistence.capture()` serializes only owner keys that are `ItemOwnerRegistry$OwnerToken`. It explicitly skips any raw object key. Therefore a transfer that creates a record under the still-unbound Hero backpack can be lost on the next save.

The following single-item bridges do not bind the Hero backpack destination before capturing the new slot:

- `GroundLootPickupBridge.onBackpackNewSlot()` captures the destination slot but does not call `ItemOwnerRegistry.bindItems()`.
- `CompanionBagTransferBridge.onBackpackNewSlot()` clears a stale destination record and captures the slot but does not bind Hero.
- Their corresponding `finish()` methods call `transferSlotIfMatches()`. If the destination remains unbound, `ItemStatusManager` resolves it to the raw Items object and stores the transferred record under that raw key.
- `ItemManagerPersistence.capture()` later skips that raw key, so the InstanceId is not saved.

This is different from bulk TAKE:
- `TakeAllIdentityTransfer.onBackpackNewSlot()` explicitly binds `GameData.backpack` to `HERO:PLAYER` before capturing the destination slot. The TAKE ALL path therefore handles this case differently from single TAKE.

It is also different from Map/World Container single TAKE:
- `ContainerToHeroTransferBridge.begin()` explicitly binds the Hero backpack before reserving the destination slot. This path establishes the canonical owner before transfer.

### 45.3. Why Hero-to-container deposit can also miss the restored record

`ContainerItemIdentityTransfer.begin()` resolves the Hero source:
- if it resolves to an OwnerToken, it requires `ownerType == HERO`;
- if it resolves to a raw object, it permits that only if `getRecordIfExists(rawItems, slot, itemId)` finds a record under that raw key.

After a cold save load, the persisted record is under `HERO:PLAYER`, not under the raw Items object. Since no load-time bind has happened, `getRecordIfExists(rawItems,...)` returns null and the bridge does not activate.

`HeroToCompanionTransferBridge.begin()` has the same precondition: source must already resolve to an OwnerToken with `ownerType == HERO`; it does not bind the Hero source itself.

The original CharacterWindow deposit path then may continue with the physical `Lootable.b(itemId)` add and `Items.i(itemId)` removal. `Items.i(I)` contains mutation diagnostics but no generic ItemManager source-record transfer/clear hook. Consequences if this occurs before Hero Grimoire has bound/synchronized the backpack:
- the destination container/companion can receive the physical item without the original ItemRecord;
- the destination may receive a new InstanceId later when its seed/render path runs;
- the old canonical Hero record can remain attached to the now-empty Hero slot;
- a later item with the same itemId in that slot can potentially reuse the stale ID.

The already-reviewed MapContainer logs do not disprove this: those sessions show the Hero owner already bound before deposit. They do not demonstrate a cold-load, no-Hero-Grimoire-first-action case.

### 45.4. Exact affected routes

| Route | Does the bridge bind Hero? | Static assessment after cold load, before Hero Grimoire refresh |
|---|---|---|
| MapContainer/WorldContainer single TAKE → Hero | Yes, `ContainerToHeroTransferBridge.begin()` | Canonical destination binding established |
| MapContainer/WorldContainer TAKE ALL → Hero | Yes, `TakeAllIdentityTransfer.onBackpackNewSlot()` | Canonical destination binding established |
| Ground Loot single TAKE → Hero | No, `GroundLootPickupBridge.onBackpackNewSlot()` | May transfer record to RAW owner; persistence skips it |
| Companion legacy CharacterWindow single TAKE → Hero | No, `CompanionBagTransferBridge.onBackpackNewSlot()` | May transfer record to RAW owner; persistence skips it |
| Ground Loot TAKE ALL → Hero | Yes, `TakeAllIdentityTransfer.onBackpackNewSlot()` | Canonical destination binding established |
| Hero → Map/World deposit | No source bind in `ContainerItemIdentityTransfer.begin()` | May fail to find restored canonical source record |
| Hero → Companion via legacy `NPCBagLootable`/CharacterWindow | `HeroToCompanionTransferBridge.begin()` requires existing HERO token but does not bind it | May skip identity transfer |
| Hero ↔ Companion via `GrimoireExchangeV5.transferSlot()` | The method explicitly binds Hero and Companion objects | Canonical binding established in this path |
| Hero Grimoire drop/sale/equipment operations | Hero Grimoire refresh or specific sale/equipment bridge binds Hero | Depends on the path's own binding hook |

### 45.5. Severity and required correction

**F-012 — High / open.** The load path restores owner-token records but does not rebind the live Hero backpack object. This creates a dependency on opening Hero Grimoire before some other item operations.

The preferred minimal architectural correction is to bind/synchronize the loaded Hero after `Serializer` has assigned the loaded `GameData` and restored ItemManager data, before the player can interact with containers or ground loot. The exact insertion point must be verified in the current Serializer load method and must not run before `GameData.player`, `GameData.backpack`, and `CharacterSheet.inventory` are available.

An alternative is to add narrowly-scoped Hero binding to each bridge that uses the backpack. That would be more scattered and would leave other paths dependent on call order. The audit currently favors a single post-load synchronization point, but no code change has been made.

### 45.6. New acceptance scenarios after correction

These are not tests to perform now; they belong in the final plan after the fix is integrated:

1. Cold-start the app, load an existing save, do not open Hero Grimoire, then perform a single Ground Loot TAKE. Save/reload and verify the same InstanceId.2. Cold-start/load, do not open Hero Grimoire, deposit a non-stackable item into MapContainer or WorldContainer. Verify the original ID moved rather than a new ID being created.
3. Cold-start/load, open Companion Grimoire's EXCHANGE tab (which transitions through `GrimoireV5$ExchangeOpener` to `NPCBagLootable`/CharacterWindow), perform one Hero→Companion deposit and one Companion→Hero TAKE. Verify InstanceId and persistence.
4. Save immediately after each transfer without opening Hero Grimoire first. The saved data must contain the canonical `HERO:PLAYER` record.

These are real Grimoire/loot/container flows, not tests of a removed ordinary inventory UI.

---

## 46. Transfer bridge state-machine comparison

| Bridge | Begin validation | Destination capture | Identity completion | Physical rollback |
|---|---|---|---|---|
| `ContainerItemIdentityTransfer` | MapContainer/WorldContainer only; non-stackable; Hero source; existing source record; empty destination slot | Predicts first empty container slot before `Lootable.b(itemId)` | `finish()` validates source still present, destination contains exact item, owner valid; clears stale dest record then guarded transfer | Removes exact reserved destination slot on transfer/validation failure |
| `ContainerToHeroTransferBridge` | MapContainer/WorldContainer only; non-stackable; existing source record | Binds Hero backpack to `HERO:PLAYER`, reserves first empty slot | `finish()` validates destination item and transfers source record | Removes exact destination slot on failure |
| `CompanionBagTransferBridge` | Source must resolve to `COMPANION`; non-stackable; source record must exist | `onBackpackNewSlot()` captures first matching Hero backpack slot, but does not bind Hero | `finish()` validates source removed and destination item; guarded transfer | On failure clears exact destination and stale source record; physical source handling is controlled by CharacterWindow |
| `HeroToCompanionTransferBridge` | Source must resolve to `HERO`, destination to `COMPANION`; non-stackable; positive source ID | `onCompanionNewSlot()` captures first matching destination slot and clears stale destination record | `finish()` validates source removed/destination item, guarded transfer | Bridge itself resets state; original CharacterWindow path controls physical rollback/removal |
| `GroundLootPickupBridge` | Source must resolve to `GROUND_LOOT`; rejects stackables; creates source record lazily | Captures first matching Hero backpack slot, but does not bind Hero | `finish()` confirms source removed/destination item and guarded transfer | Does not roll back physical pickup on identity-transfer failure; clears source record only in designated branch |
| `TakeAllIdentityTransfer` | Bulk owner must be MapContainer, WorldContainer or Ground Loot; per-item non-stackable; existing record or Ground Loot lazy seed | `onBackpackNewSlot()` explicitly binds Hero; Ground Loot overflow capture uses newly created Loot slot | `finishItem()` validates destination then clears stale dest record and guarded transfer | On transfer failure removes exact destination slot; untracked item returns true without identity transfer |

This table explains why bulk TAKE and single TAKE can behave differently despite using the same physical `Items` backing store.

---

## 47. Updated finding register

> **[REGISTER DUPLICATE REMOVED]** Таблица findings удалена как дубликат; см. `01_FINDINGS_REGISTER.md`.

*[таблица findings удалена: 14 строк; см. `01_FINDINGS_REGISTER.md`]*

No code changes were made in this update. F-012 is a new static finding and must be included in the consolidated fix plan before final acceptance tests.


---

## 48. Additional transfer failure semantics found in branch-by-branch review

### 48.1. `GroundLootPickupBridge.onBackpackNewSlot()` does not clear a stale destination record

**STATIC-CONFIRMED — conditional identity-transfer failure.**

`GroundLootPickupBridge.onBackpackNewSlot(Items destination, itemId, slot)`:
- verifies active state, expected itemId, and that destination is `GameData.backpack`;
- captures `destinationSlot`;
- does **not** call `ItemStatusManager.clearSlot(destination, slot)`.

By contrast:
- `CompanionBagTransferBridge.onBackpackNewSlot()` clears the destination slot before capture;
- `HeroToCompanionTransferBridge.onCompanionNewSlot()` clears the destination slot before capture;
- `TakeAllIdentityTransfer` clears the destination slot before the guarded transfer;
- `ContainerToHeroTransferBridge.finish()` clears the destination slot before transfer.

`GroundLootPickupBridge.finish()` then calls `transferSlotIfMatches()`. That method refuses to overwrite a destination record that is already present. If the physical Hero slot is empty but still has a stale ItemRecord, the physical pickup can complete while identity transfer fails. The bridge does not roll back the physical Hero item; it preserves the source record for diagnostics.

**F-013 — Medium/conditional:** single Ground Loot TAKE is less defensive than the other transfer paths. The destination slot should be reconciled before transfer, and the failure path must end in a consistent state (either rollback physical pickup before source removal, or retain the item and explicitly create/assign the correct identity).

This finding is separate from F-012. Binding Hero on load solves the RAW-owner problem but does not by itself clear a stale record in an already-bound destination slot.

### 48.2. `CompanionBagTransferBridge.finish()` silently discards the source record on transfer failure

**STATIC-CONFIRMED — diagnostic and identity safety gap.**

Call order in `CharacterWindow.a()`:
1. `CompanionBagTransferBridge.begin(sourceCompanionBag, sourceSlot, itemId)`.
2. Original `Player.q(itemId)` adds the item to Hero backpack.
3. Original `Lootable.removeItem(itemId)` removes the source from companion bag.
4. `CompanionBagTransferBridge.finish(...)` runs after physical source removal.

Inside `finish()`:
- if the source is physically empty and destination slot contains the expected item, it calls `transferSlotIfMatches()`;
- success logs `CBT_TRANSFER_SUCCEEDED`;
- any failure path reaches `finish_clear_source`, which calls `clearSlot(sourceItems, sourceSlot)`;
- no explicit `CBT_TRANSFER_FAILED` or `CBT_DESTINATION_MISMATCH` event is written.

Therefore a transfer mismatch after physical source removal can leave the Hero item without its original InstanceId, while the source record is silently deleted. The outer CharacterWindow logs `TAKE_SOURCE_REMOVE_DONE` and `TAKE_TRANSFER_FINISHED`, which describe the physical action and must not be interpreted as proof that identity transfer succeeded.

**F-014 — Medium/conditional:** add an explicit terminal failure event and reconcile the destination identity. No such failure event was found in reviewed runtime logs.

### 48.3. `HeroToCompanionTransferBridge.finish()` preserves a source record after physical source removal

**STATIC-CONFIRMED — conditional stale-record risk.**

Call order in `CharacterWindow.private a(I)` deposit branch:
1. `HeroToCompanionTransferBridge.begin(heroBackpack, companionBag, itemId)`.
2. Original `Lootable.b(itemId)` adds the physical item to companion bag.
3. `ContainerItemIdentityTransfer.finish()` returns true when it has no active Map/World transfer.
4. Original `Items.i(itemId)` removes the physical Hero source item.
5. `HeroToCompanionTransferBridge.finish(heroBackpack, itemId)` runs after source removal.

If destination capture or guarded transfer fails, `finish_preserve` logs `HTC_TRANSFER_FAILED_RECORD_PRESERVED` and resets state without clearing the old Hero source record or rolling back the physical companion destination. The source slot is already empty. This can leave a stale ItemRecord at the Hero source slot; if a later physical item with the same itemId occupies that slot, it may reuse the old InstanceId.

This is not the same as the F-012 cold-load owner-binding issue: it can occur even when Hero was correctly bound, if the transfer's destination validation fails.

**F-015 — Medium/conditional:** the failure branch needs a defined consistency policy. It must not leave a record describing an empty source slot while the physical item remains in the companion bag. Prefer rollback of the destination add while source is still recoverable, or clear source identity and emit an explicit terminal failure plus destination reconciliation.

### 48.4. Pre-removal vs post-removal bridge classes

| Bridge | Does identity finish happen before physical source removal? | Can it roll back destination before source removal? | Failure consistency |
|---|---|---|---|
| `ContainerItemIdentityTransfer` | Yes | Yes | Safe pattern: false prevents source removal |
| `ContainerToHeroTransferBridge` | Yes | Yes | Safe pattern: false prevents source removal |
| `TakeAllIdentityTransfer` | Yes, inside `Items.h()` before source slot clear | Yes | Safe pattern: false leaves source slot intact |
| `GroundLootBridge.mergeSlot` | Yes, inside merge before source removal | Yes | Safe for ordinary identity failure; excluded-item case still blocks consolidation |
| `GroundLootPickupBridge` | No, finish after source removal | No | Failure can leave destination item untracked and source record stale |
| `CompanionBagTransferBridge` | No, finish after source removal | No | Failure clears source record without explicit failure event |
| `HeroToCompanionTransferBridge` | No, finish after source removal | No | Failure preserves stale source record |

This is a key architectural distinction. The post-removal bridges require stronger destination prevalidation and terminal diagnostics because the original source can no longer be restored safely after the fact.

---

## 49. Updated finding register

> **[REGISTER DUPLICATE REMOVED]** Таблица findings удалена как дубликат; см. `01_FINDINGS_REGISTER.md`.

*[таблица findings удалена: 17 строк; см. `01_FINDINGS_REGISTER.md`]*

No code changes were made in this update. The audit is still in the transfer-bridge phase; findings F-012 through F-015 must be included in the eventual consolidated correction plan.


---

## 50. Serializer load order: Ground Loot seeding currently precedes ItemManager restore

**STATIC-CONFIRMED ordering; consequence is conditional on missing/untracked records.**

Exact call order in `Serializer.a(int,int)`:

1. At line 380, `SaveGameData.leveldata` is passed to `GameLevelData.a(GameLevelData)`.
2. `GameLevelData.a(GameLevelData)` assigns the level and calls `GroundLootBridge.bindLevel(level)` at line 786 of `GameLevelData.smali`.
3. `GroundLootBridge.bindLevel()` walks existing Loot objects and calls `GroundLootIdentitySeed.onLootBound()`, which can create InstanceIds for non-stackable ground items.
4. Serializer completes remaining game-state load work.
5. At line 656, it calls `GameLevelData.b()`.
6. At line 664, it calls `ItemManagerPersistence.restore(itemManagerData)`.
7. At lines 666–669, it logs `LOAD_SUCCESS` and a lifecycle snapshot.

For a valid ItemManager Data object, `restore()` clears `ItemStatusManager.owners` before importing the saved records. Therefore any Ground Loot records lazily created in step 3 are discarded unless they also exist in the serialized ItemManager Data.

If a ground item was not represented in the saved ItemManager Data (e.g. an older save, an earlier untracked creation path, or a partial/corrupt record set), the pre-restore seed does not survive. There is no second direct `GroundLootBridge.bindLevel()` call after `restore()` in the current Serializer path.

This is a separate ordering issue from F-012:
- F-012: live Hero backpack object is not rebound after restore.
- F-017: Ground Loot is seeded before restore, then valid restore can clear those newly seeded records.

### Required post-restore sequence

After `ItemManagerPersistence.restore()` and before `LOAD_SUCCESS` / user interaction, the load path should:
1. Call `HeroItemManagerBridge.syncCurrentHero(GameData)` to bind and seed Hero backpack/equipment against restored canonical records.
2. Call `GroundLootBridge.bindLevel(GameLevelData.s())` to bind and seed all currently loaded ground loot against restored records.
3. Only then emit the terminal `LOAD_SUCCESS_POST_SNAPSHOT`.

For valid Data, existing saved IDs are read and preserved; missing eligible records are created.
For null/unknown Data, once restore is corrected to clear stale prior-save records, the same two post-restore steps create fresh IDs for current physical Hero/Ground Loot items.
MapContainer/WorldContainer and Companion bag remain lazily bound on their actual open/Grimoire paths; Lost Inventory binds through its existing begin/recover bridges.

No code changes have been made.

---

## 51. Confirmed quest-item removal paths and why they remain unhooked

The current Smali confirms the explicit identity exclusions correspond to actual game removal paths:

- `GameData.E()` uses constants `0xA28` and `0xA29`, i.e. itemIds **2600 and 2601**, and removes them from:
  - every `WorldContainer` in `GameData.worldContainers`;
  - Hero `GameData.backpack`;
  - `GameData.lostBackpack`.
- `Character.a(Damage, boolean, int, int)` checks itemId `0xA35`, i.e. **2613 Ankh of Life**, and removes it from Hero backpack in the player-death/Ankh handling branch.

These methods were examined but intentionally not modified by ItemManager:
- 2600/2601/2613 are explicit `isIdentityExcluded()` IDs;
- no ItemRecord/InstanceId should exist for them;
- therefore their ordinary `Items.i(itemId)` removal does not require ItemManager identity cleanup;
- no `QuestItemRemovalBridge` or extra hook should be added to these paths.

This directly supports the exclusion policy and preserves the user's instruction not to interfere with quest-item removal.

---

## 52. Companion quick-consumable path outside the visible Grimoire

`CompanionConsumableBridge.useBagSlot(NPC, slot)` is a direct ItemManager caller:
- reads the selected companion bag slot;
- only accepts Rules item type `j` (potion);
- validates companion state, actor state and cooldown;
- executes the item's `OnEquip` ActionsSet against the companion;
- charges mana if applicable;
- consumes one unit with `Items.j(slot)`;
- calls `ItemStatusManager.clearSlot(bag, slot)` only when the slot becomes empty;
- updates Companion Quickbar state.

This path is documented because it can run without the Companion Grimoire being open. It does not call `ItemOwnerRegistry.bindItems()` itself. The current rule item type is potion; ordinary potions are stackable and should not have InstanceIds. No failure is established for the current potion-only path. If the bridge is ever expanded to non-stackable consumables, it must bind the companion bag to `COMPANION:<spawn_id>` before ItemManager cleanup.

---

## 53. Final audit priorities refined by load-order analysis

Before final tests, the correction plan should be designed as one coherent load/transfer lifecycle, not as isolated patches:

1. In `ItemManagerPersistence.restore()`, clear prior-save ItemStatusManager records and reset `nextInstanceId` on null or unsupported Data.
2. In `Serializer.a(int,int)`, after restore, bind/sync Hero and reseed current Ground Loot.
3. In single Ground Loot pickup, bind Hero destination or guarantee it has already been bound; clear stale destination slot record before `transferSlotIfMatches`.
4. In companion legacy CharacterWindow TAKE, bind Hero destination before record transfer and add an explicit failure event.
5. In Hero→Companion legacy deposit, bind/sync Hero source before `begin`; define rollback/cleanup for transfer failure after source removal.
6. For excluded quest items, distinguish `NO_IDENTITY_REQUIRED` from actual transfer failure in Ground Loot pickup/drop diagnostics; allow physical Ground Loot pile consolidation without requiring an InstanceId.
7. Add a reverse owner-record audit that detects ItemRecords whose physical owner slot is empty or contains a different itemId.
8. Add ownerType/ownerId and line terminators to physical audit events.
9. Keep structured logs enabled for acceptance tests while disabling expensive per-mutation stack traces through a separate diagnostic flag.

No patches have been created for these findings yet. This list is the proposed correction order after the full bridge audit is complete.


---

## 54. Additional high-priority gap: CharacterWindow can deposit a valuable item into existing Ground Loot without identity transfer

**STATIC-CONFIRMED code path; actual user reachability has not yet been runtime-confirmed.**

This is distinct from dropping an item through Hero/Companion Grimoire.

### 54.1. UI enables the deposit action for Ground Loot

In `e/a/d/e/h.smali` (`.source CharacterWindow.java`), the item-action button in mode `N0 == 1` is configured as follows:

- If `Lootable.getType() == LootableType.d`, the button is `SELL` and the ShopSaleItemRecordBridge path runs.
- Otherwise the button is `STORE_CONTAINER`.
- The button is disabled if `Lootable.c(itemId)` says the destination cannot accept the item.
- For items with `value <= 0`, the button is disabled when `Lootable.f()` is false.
- `Loot.f()` returns false, but a valuable item (`value > 0`) bypasses that condition. Therefore a valuable non-stackable item can be deposited into an existing Ground Loot pile if the pile has a free slot.

This is not the Grimoire drop action. It is a CharacterWindow Hero→Lootable deposit action.

### 54.2. Physical add path has no Ground Loot identity bridge

The non-shop branch in `CharacterWindow.private a(I)`:
1. calls `HeroToCompanionTransferBridge.begin(...)`;
2. calls `ContainerItemIdentityTransfer.begin(...)`;
3. invokes `Lootable.b(itemId)`;
4. calls `ContainerItemIdentityTransfer.finish(...)`;
5. removes the source from Hero with `Items.i(itemId)`;
6. calls `HeroToCompanionTransferBridge.finish(...)`.

For an existing `Loot` object:
- `HeroToCompanionTransferBridge` rejects it because destination owner is not COMPANION;
- `ContainerItemIdentityTransfer` rejects it because destination owner is not MAP_CONTAINER/WORLD_CONTAINER;
- `Loot.b(itemId)` calls `Items.a(itemId)`, which inserts the physical item into the already-existing Loot Items object;
- `GroundLootIdentitySeed` is not called by `Loot.b(itemId)`;
- `DropIdentityDiagnostic.beginDrop()` is not called by this CharacterWindow deposit path;
- source Hero item is then removed with `Items.i(itemId)`.

Consequences for a non-stackable eligible item:
- the physical item enters Ground Loot;
- its original ItemRecord is not transferred;
- the original Hero record can remain at the now-empty Hero slot;
- the Ground Loot item may receive a new InstanceId only later, when `GroundLootBridge.mergeSlot()` or `GroundLootPickupBridge.begin()` lazily calls `getInstanceId()`;
- therefore the original InstanceId is not preserved.

By contrast, `GrimoireGearV5.dropOne()` and `GrimoireCompanionGearV5.dropBagSlotOne()` call `DropIdentityDiagnostic.beginDrop()` before spawning a new Loot object. Those Grimoire drop paths do attempt to transfer the original record before the source slot is removed.

### 54.3. Severity and correction

**F-018 — High / open, runtime reachability pending.** The CharacterWindow deposit-to-Ground-Loot path is not covered by any existing identity bridge, even though the UI conditions permit valuable items to be deposited.

Preferred correction:
- add a dedicated `GroundLootDepositIdentityTransfer` or a narrowly-scoped Ground Loot destination branch;
- begin before `Lootable.b(itemId)`;
- reserve the exact destination slot;
- transfer the original ItemRecord before removing the Hero source;
- rollback the destination physical slot if identity transfer fails;
- allow stackables and explicit identity exclusions to proceed physically without an InstanceId and without false failure events;
- ensure Hero source is canonically bound after save load (F-012).

Do not reuse the Grimoire `DropIdentityDiagnostic` state blindly: drop creates a new Loot object, while this path deposits into an existing Loot object and has different rollback timing.

### 54.4. Runtime reachability check for the final plan

Before adding a user-facing acceptance test, confirm whether the current CharacterWindow exposes `STORE_CONTAINER` when opened on a Ground Loot pile for a valuable non-stackable item. The Smali conditions indicate that it can, but this exact UI action has not been reported in the reviewed logs.

If reachable, the later test should:
1. obtain a valuable non-stackable item with a known InstanceId;
2. open the existing Ground Loot pile through CharacterWindow;
3. use `STORE_CONTAINER` to deposit the item;
4. verify that the same InstanceId is now owned by the Ground Loot slot;
5. pick it back up and verify the same ID returns to Hero.

---

## 55. Updated finding register

> **[REGISTER DUPLICATE REMOVED]** Таблица findings удалена как дубликат; см. `01_FINDINGS_REGISTER.md`.

*[таблица findings удалена: 20 строк; см. `01_FINDINGS_REGISTER.md`]*

No code changes were made in this update.


---

## 56. General Hero item-grant path: `CharacterSheet.a(I)Z`

**STATIC-CONFIRMED hook coverage gap; runtime impact depends on the granted item's identity eligibility and subsequent action order.**

### 56.1. Method behavior

`CharacterSheet.a(I)Z` is the general Hero backpack-add helper:
1. Reads `GameData.backpack`.
2. Calls `Items.a(itemId)`.
3. If the backpack is full, creates a ground Loot at the Player's position and logs the vanilla inventory-full warning.
4. Returns the boolean result from `Items.a(itemId)`.

For a non-stackable item successfully inserted into a new Hero backpack slot, `Items.a(I)` delegates to `Items.a(II)`, whose non-stackable new-slot branch invokes:
- `GroundLootPickupBridge.onBackpackNewSlot`;
- `CompanionBagTransferBridge.onBackpackNewSlot`;
- `HeroToCompanionTransferBridge.onCompanionNewSlot`;
- `TakeAllIdentityTransfer.onBackpackNewSlot`.

There is no generic `HeroItemManagerBridge`/`RewardItemIdentityBridge` call in `CharacterSheet.a(I)Z`. Those four hooks are transfer-state callbacks and do not create a normal Hero record when no transfer is active.

### 56.2. Confirmed caller methods

The method has the following direct callers in the current archive:

| Caller | Callsite lines | Context established from Smali |
|---|---:|---|
| `Player.C0()` | 832–1025 | New Player starting equipment/items and initial setup |
| `Player.q(I)Z` | 6526–6668 | Adds an item to Player inventory and executes item `OnTake` logic |
| `Player.y0()` | 7197–7253 | Player inventory/equipment reset path; followed by HeroItemManagerBridge sync |
| `Character.q(I)Z` | 15553–15563 | Delegates item addition to CharacterSheet |
| `ScriptedAction.a()V` | 139–5125 | Scripted action dispatch; multiple item-add branches |
| `Patching.a(I)V` | 72–1062 | Version/data migration and patch-time item grants |

The method is also used by Player initialization and scripted actions. The exact itemId at each runtime call depends on game state and script branch; this audit does not infer that every call grants a non-stackable item.

### 56.3. Why this matters

If a successful add creates a new slot containing an eligible non-stackable item:
- no ItemRecord is created by this method itself;
- if the Hero Grimoire later renders/synchronizes the backpack, `HeroItemManagerBridge` can lazily create the record;
- if an identity-sensitive transfer happens first, some bridges require an existing source record and may decline to activate;
- `ItemManagerPersistence.capture()` serializes existing records; it does not scan the physical backpack and invent missing records.

Therefore a newly granted non-stackable item can remain untracked until a later Hero Grimoire sync. If it is deposited/transferred first through a path that requires a pre-existing record, original InstanceId continuity is not guaranteed.

This is a broader version of the call-order dependency described in F-012, but it is not identical:
- F-012 concerns the live Hero `Items` object not being bound to the canonical owner after save load.
- F-019 concerns newly inserted non-stackable Hero items not being registered immediately, even when the object is already bound.

### 56.4. Existing explicit reward path

`Reward.b()` is separately patched:
- captures `Items.b()` (first free slot) before `Items.a(itemId)`;
- on successful add, calls `RewardItemIdentityBridge.onRewardAdded(items,itemId,slot)`;
- the bridge validates that the captured slot now contains the expected item;
- it binds the Items object as `HERO:PLAYER`;
- it creates/reads the InstanceId for eligible non-stackables.

This proves that the codebase already has a narrowly-scoped pattern for registering direct Hero rewards. It does not cover the other `CharacterSheet.a(I)` callers.

### 56.5. Proposed correction direction

No code change has been made. The smallest coherent correction is likely a new helper called from `CharacterSheet.a(I)Z` after a successful backpack insertion:
- capture the first-free slot before `Items.a(I)`;
- after success, validate the captured slot still contains the requested item;
- bind that exact backpack object to `HERO:PLAYER`;
- call `getInstanceId()` only for known eligible non-stackables (central `shouldSkipInstanceId` remains authoritative);
- do not interfere with the full-backpack branch, which creates Ground Loot instead of a Hero slot;
- keep `Reward.b()`'s existing hook unless its call path is proven to route through `CharacterSheet.a(I)` (current Smali shows it calls `Items.a(I)` directly).

A generic hook inside `Items.a(II)` would affect all owner types, so it is less safe than a Hero-specific hook at `CharacterSheet.a(I)`.

---

## 57. ItemTransferEngine and dormant helper inventory

`ItemTransferEngine` has six methods:
- `moveWithinOwner`;
- `swapWithinOwner`;
- `transferToEmptySlot`;
- `clearSlot`;
- `getInstanceId`;
- private constructor.

**No direct callsites to `ItemTransferEngine` exist in the current Smali archive.** It is a dormant facade and does not currently participate in runtime transfer behavior.

Important distinction:
- `transferToEmptySlot()` delegates to permissive `ItemStatusManager.transferSlot()`;
- it does not validate physical source/destination Items slots;
- it does not use `transferSlotIfMatches()`;
- it does not perform rollback.

Do not start routing active bridges through this facade without first redesigning its contract. Active transfer bridges currently contain path-specific physical validation and rollback logic that this generic facade lacks.

---

## 58. ItemManagerVerifyDiagnostic: actual verification coverage

`ItemManagerVerifyDiagnostic.probe(items)` is called from `ItemOwnerRegistry.bindItems()` and runs only once per process (`probed` static flag).

It explicitly probes six classes using `Class.forName(..., initialize=false, classLoader)` and `getDeclaredMethods()`:
1. `ItemOwnerMigration`;
2. `ItemManagerPersistence`;
3. `ItemManagerPersistence$Data`;
4. `ItemManagerPersistence$OwnerData`;
5. `ItemManagerPersistence$RecordData`;
6. `ItemStatusManager`.

The diagnostic catches `Throwable`, logs `VERIFY_PROBE_FAIL` and stack trace, and continues.

It does **not** probe all 33 top-level ItemManager classes or all nested classes. A `VERIFY_PROBE_OK` log is evidence only for the listed class at that moment. It is not a full DEX/ART verification of the complete ItemManager subsystem.

---

## 59. GroundLootCapacityGuard: implementation and reachability

The current `GroundLootCapacityGuard.canDropAtPlayer()`:
- reads the current Player coordinates;
- scans `GameLevelData.t()` (current level Loot list);
- ignores null/destroyed Loot objects;
- considers Loot objects within the same coordinate radius used by the game's nearby-loot lookup (absolute X/Y difference after the existing +32 coordinate offset, threshold 36);
- counts occupied physical item slots across those nearby Loot objects;
- returns false once the running count reaches 20;
- returns true if Player/current level is unavailable or the count remains below 20.

The current archive contains **no invoke callsite** for `GroundLootCapacityGuard.canDropAtPlayer()`.

Current drop entry points verified:
- Hero single-item drop: `GrimoireGearV5.dropOne()` calls `GameLevel.a(x,y,itemId)`.
- Companion single-item drop: `GrimoireCompanionGearV5.dropBagSlotOne()` calls `GameLevel.a(x,y,itemId)`.
- Hero stack drop: `GrimoireGearV5.dropAmount()` calls `GrimoireStackDropHelper.createGroundStack(itemId,amount)`.
- Companion stack drop: `GrimoireCompanionGearV5.dropBagSlotAmount()` calls the same helper.
- `GrimoireStackDropHelper.createGroundStack()` creates a Loot, inserts the stack, then calls `GameLevelData.a(Loot)`.

`GameLevel.a(III)` constructs a new Loot and calls `GameLevelData.a(Loot)`. Neither the method nor the helper calls `GroundLootCapacityGuard`.

This confirms the guard is currently unreachable from these four Grimoire drop routes. Whether this is a defect depends on the intended design and on whether the older 20-slot cap is still a required gameplay rule. Historical runtime tests from a different build do not prove that the current source enforces the cap.

**F-008 remains open as an intent/provenance question, not a confirmed current gameplay failure.** Before wiring the guard, decide whether 20 means:
- maximum total occupied slots across nearby Loot objects;
- maximum slots in one Loot object;
- maximum number of Loot objects;
- or a legacy behavior no longer required.

Do not blindly add the current method to drop paths until that semantic contract is confirmed.

---

## 60. Direct `Items.i(itemId)` removal callsites: final reconciliation

The current archive has 12 direct callsites to `Items.i(I)V`:

| Caller | Context | ItemManager handling |
|---|---|---|
| `CharacterWindow.a(I)V` (`e/a/d/e/h.smali`) | Hero STORE/deposit branch | Wrapped by `ContainerItemIdentityTransfer` and/or `HeroToCompanionTransferBridge`; Ground Loot destination remains uncovered (F-018) |
| `CharacterInventory.e(I)V` | Remove Hero backpack item by ID | Calls `HeroBackpackRemovalBridge.beforeRemove()` first |
| `Loot.a(I)V` | Remove item from Ground Loot | Caller-dependent; CharacterWindow TAKE wraps it with GroundLootPickup/TakeAll bridge |
| `MapContainer.a(I)V` | Remove item from MapContainer | Caller-dependent; CharacterWindow TAKE wraps it with ContainerToHero/TakeAll bridge |
| `NPCBagLootable.a(I)V` | Remove item from companion bag through legacy adapter | CharacterWindow TAKE wraps it with CompanionBagTransferBridge |
| `Character.a(Damage,boolean,int,int)` | Remove Ankh of Life 2613 | Explicit identity exclusion; no record expected |
| `GameData.E()` ×4 | Remove quest shards 2600/2601 from Hero/lost/world containers | Explicit identity exclusions; no record expected |
| `WorldContainer.a(I)V` | Remove item from WorldContainer | Caller-dependent; CharacterWindow TAKE wraps it with ContainerToHero/TakeAll bridge |
| `ShopSaleItemRecordBridge.removeSoldItem()` | Shop sale | Explicitly clears the selected Hero slot before vanilla removal |

The exact total is 12 callsites, counting the four `GameData.E()` removals separately. The current list does not justify adding a generic hook inside `Items.i(I)`: several paths have their own transfer semantics, while quest/Ankh removals are explicitly excluded.

A future change to `Items.i(I)` would need to preserve the source record until all transfer bridges have completed. A generic unconditional clear would break transfer continuity.

---

## 61. Updated finding register

> **[REGISTER DUPLICATE REMOVED]** Таблица findings удалена как дубликат; см. `01_FINDINGS_REGISTER.md`.

*[таблица findings удалена: 21 строк; см. `01_FINDINGS_REGISTER.md`]*

No Smali code was changed in this update. The audit now covers the general Hero item-add helper, reward registration, dormant transfer facade, verification scope, Ground Loot capacity guard reachability, and every direct `Items.i(I)` callsite.


---

## 62. Transfer bridge review: source/destination invariants

The following checks were repeated directly against the current v3 Smali source, rather than inferred from event names.

### 62.1. `ContainerItemIdentityTransfer`

`begin()`:
- restricts destination to `MapContainer` or `WorldContainer`;
- rejects stackables;
- accepts a canonical HERO source, or a raw source only when that exact source slot already has a record;
- selects the first matching source slot because the vanilla removal is by itemId;
- reserves the destination's first empty slot before the immediate `Lootable.b(itemId)` call;
- verifies the destination owner token has the expected MAP_CONTAINER/WORLD_CONTAINER type;
- if destination owner validation fails after activation, `finish()` rejects and rolls back the exact reserved destination slot.

`finish()` is called before the original Hero source removal. It verifies the source still contains the item, destination contains the expected item in the reserved slot, owner binding remains valid, clears a stale destination record, and calls `transferSlotIfMatches()`. On failure it removes only the reserved destination slot and returns false, so the original source remains.

**Assessment:** sound pre-removal transfer/rollback structure for MapContainer/WorldContainer. It does not solve the raw-Hero-after-load gap because a raw source is accepted only if a record exists under that raw object.

### 62.2. `ContainerToHeroTransferBridge`

`begin()`:- validates MapContainer/WorldContainer source type and non-stackable item;
- requires an existing source record;
- binds the live Hero backpack to `HERO:PLAYER`;
- reserves the first empty Hero backpack slot.

`finish()` runs before the source `Lootable.removeItem()` call. It validates source and destination physical slots, clears a stale Hero destination record, then guarded-transfers the source record. If transfer fails, it removes the exact reserved Hero destination slot and returns false, preserving the source.

**Assessment:** correct pre-removal rollback pattern. It explicitly handles Hero destination binding for this route.

### 62.3. `GroundLootPickupBridge`

`begin()`:
- validates a non-stackable item in a canonical GROUND_LOOT owner;
- lazily creates/reads the source InstanceId;
- stores source owner/slot/itemId and activates one pending transfer.

`onBackpackNewSlot()` captures the first new Hero slot but does not bind Hero and does not clear a stale destination record.

`finish()` is called after physical source removal. It verifies the source no longer contains the item and the captured Hero destination contains it, then calls `transferSlotIfMatches()`. It does not roll back the physical Hero add if identity transfer fails.

**Assessment:** two independent weaknesses remain:
- F-012: Hero destination can still be raw after a cold save load;
- F-013: stale ItemRecord in the physically empty destination slot can make guarded transfer fail.

The physical pickup can succeed even when identity transfer fails. This must be reported as an identity continuity failure, not as proof that the item was not picked up.

### 62.4. `CompanionBagTransferBridge`

`begin()` requires:
- non-stackable item;
- source object already resolves to COMPANION owner;
- an existing InstanceId in the exact source slot.

The Hero destination callback captures the new slot and clears a stale destination record. `finish()` runs after the companion source has been physically removed. If destination validation or guarded transfer fails, it clears the source record because the physical source is already empty. It does not emit an explicit failure event and does not roll back the Hero item.

**Assessment:** destination stale-record handling is better than GroundLootPickupBridge, but post-removal failure observability is insufficient (F-014). The bridge also relies on the companion source having been bound/seeded by the Grimoire or legacy NPCBagLootable path.

### 62.5. `HeroToCompanionTransferBridge`

`begin()` requires:
- source owner resolves to HERO;
- destination owner resolves to COMPANION;
- non-stackable source item exists in the first matching slot;
- it calls `getInstanceId()` and can lazily create the source record.

The destination callback verifies the exact item in the destination slot, clears a stale destination record, and captures the slot. `finish()` runs after physical Hero source removal. On failure it preserves the source record even though the source may already be empty, creating the stale-record risk F-015.

**Assessment:** source ID creation is more permissive than ContainerItemIdentityTransfer, but its post-removal failure branch has no physical rollback or stale-source cleanup.

### 62.6. Pre-removal and post-removal policy

The safest existing pattern is the one used by Map/World Container transfer:
- reserve exact destination slot;
- validate physical add;
- transfer identity;
- if transfer fails, roll back destination;
- only then remove physical source.

The Ground Loot and legacy Companion bridges finish after source removal. They cannot safely use the same failure policy without changing the call order or retaining a way to restore the physical source.

Future corrections should converge toward the pre-removal pattern where the original call sequence permits it. Where it does not, the bridge must explicitly reconcile both physical state and identity state, rather than merely resetting its static pending fields.

---

## 63. Item-add hooks: three distinct insertion patterns

The current source has three different approaches to registering new Hero items:

| Insertion path | Physical insertion | ItemManager registration | Notes |
|---|---|---|---|
| `Reward.b()` | Direct `Items.a(itemId)` | Explicit `RewardItemIdentityBridge.onRewardAdded()` | Captures slot before insertion, binds HERO, creates ID for eligible non-stackable |
| `CharacterSheet.a(I)` | Direct `Items.a(itemId)` | No generic Hero registration | F-019; relies on later Hero Grimoire sync unless a transfer bridge is active |
| Transfer insertion via `Player.q()` | `CharacterSheet.a(I)` → `Items.a(itemId)` | Active transfer callbacks from `Items.a(II)` | Only works when a transfer bridge is already active |

This is the core reason a single Hero add helper is preferable to adding more special cases to each reward/script source. It also avoids a broad hook in `Items.a(II)`, which is shared by Hero, Companion, containers and Ground Loot.

---

## 64. Drop paths and GroundLootCapacityGuard: final current-source map

| User-facing route | Exact source method | Creation path | Ground Loot registration | Capacity guard |
|---|---|---|---|---|
| Hero single drop | `GrimoireGearV5.dropOne(I)` | `GameLevel.a(III)` → new Loot → `GameLevelData.a(Loot)` | `GroundLootBridge.bindLoot`, `DropIdentityDiagnostic`, `GroundLootIdentitySeed` | Not called |
| Companion single drop | `GrimoireCompanionGearV5.dropBagSlotOne(I)` | `GameLevel.a(III)` → new Loot → `GameLevelData.a(Loot)` | Same | Not called |
| Hero stack drop | `GrimoireGearV5.dropAmount(II)` → `GrimoireStackDropHelper.createGroundStack(II)` | New Loot → stack insertion → `GameLevelData.a(Loot)` | Ground Loot bind/seed; stackables skipped by identity seeding | Not called |
| Companion stack drop | `GrimoireCompanionGearV5.dropBagSlotAmount(II)` → same helper | Same | Same | Not called |
| CharacterWindow STORE into existing Loot | `e/a/d/e/h.private a(I)` | `Lootable.b(itemId)` → `Loot.b(I)` → `Items.a(I)` | Existing Loot remains bound; no new-item identity transfer/seed callback | Not called |

The first four routes create a new Loot object through `GameLevelData.a(Loot)`, which performs binding, pending transfer handling, and fallback seeding. The fifth route mutates an already-existing Loot object's Items directly and bypasses those creation hooks. This supports F-018.

---

## 65. Remaining static-audit work before the correction phase

The next audit pass should complete these areas before any code is changed:

1. Enumerate every callsite of `CharacterSheet.a(I)` and classify the actual game/script item grants that can produce non-stackable items.
2. Complete the call graph for `Lootable.removeItem()` and `Lootable.addItem()` across CharacterWindow, scripted actions and world interactions, so no transfer path is missed.
3. Inspect `ItemManagerPersistence.capture/restore` against all owner types, including nextInstanceId behavior on malformed/partial Data.
4. Inspect LostInventoryIdentityBridge's overflow and reconcile paths against the exact current `Items.a(II)` stack semantics.
5. Review every direct `ItemStatusManager.transferSlot()` call and prove whether it is protected by physical validation in its caller.
6. Confirm whether the current project still requires the 20-slot nearby Ground Loot cap before touching GroundLootCapacityGuard.
7. Reconcile all source-level findings with the exact post-helper archive exported from the user's successfully launching build.

No code changes were made. The correction phase remains deferred until this remaining call graph is closed.


---

## 66. Grimoire Exchange page: transfer does not seed source identity before moving

> **[REACHABILITY SUPERSEDED]** `GrimoireExchangeV5` не создаётся обычной навигацией EXCHANGE (v1.17 §100); F-020 = dormant-code note. Статический разбор метода остаётся валидным.

**STATIC-CONFIRMED functional gap; whether already covered by prior UI initialization depends on which Grimoire section was opened first.**

### 66.1. Exchange page is a separate Grimoire section

`GrimoireV5.chapterFor(Section)` constructs:
- `GrimoireCompanionGearV5` for the companion Gear section;
- `GrimoireExchangeV5` for the Exchange section.

`GrimoireExchangeV5.render()` builds both sides through `buildSide()`:
- Hero side: `GameData.backpack`;
- Companion side: `NPC.bag()`.

`buildSide()` reads physical slots and renders icons/counts. It does not:
- call `ItemOwnerRegistry.bindItems()`;
- call `HeroItemManagerBridge.sync()`;
- call `ItemManagerPhysicalAudit.auditBag()`;
- call `ItemStatusManager.getInstanceId()` for occupied non-stackable slots;
- call `ContainerIdentitySeed.seed()`.

Thus opening the Exchange section does not itself establish ItemRecords for either side.

### 66.2. Transfer method behavior

`GrimoireExchangeV5.transferSlot(slot, companionSide)`:
1. obtains live Hero backpack and Companion bag;
2. binds both objects to canonical `HERO:PLAYER` and `COMPANION:<spawn_id>` owners;
3. selects source/destination based on the tapped side;
4. reads source itemId and unit count;
5. captures `Items.b()` as the destination's first free slot;
6. physically adds the item with `Items.a(itemId, units)`;
7. for stackables, clears the source slot's ItemRecord;
8. for non-stackables, calls permissive `ItemStatusManager.transferSlot(source, sourceSlot, destination, capturedSlot)`;
9. regardless of whether `transferSlot()` found a source record, clears the physical source slot with `Items.c(slot,0)` and normalizes stack units.

### 66.3. Confirmed failure mode

`ItemStatusManager.transferSlot()` silently returns if:
- the source owner map does not exist; or
- the source slot has no ItemRecord.

It does not return a success boolean. It does not validate the source record's `itemId`. It overwrites any record at the destination slot.

Because the Exchange page itself does not seed records, the following sequence is possible:
1. Open a save or a new game.
2. Open the Grimoire directly on Exchange, without first opening Hero Gear or Companion Gear.
3. Transfer an eligible non-stackable item.
4. The method binds both owners but source ItemRecord is still absent.
5. `transferSlot()` returns without moving any record.
6. The physical source slot is nevertheless cleared.
7. The destination contains the physical item but no preserved InstanceId.

This can also happen if the source record is stale/missing for another reason. If a stale source record exists for a different itemId, the permissive method transfers it without checking the expected itemId.

The successful Companion Exchange runtime scenarios in earlier logs do not automatically disprove this: those tests must be checked for whether Hero/Companion Gear had already been opened and seeded before the Exchange transfer.

### 66.4. Required correction

**F-020 — High / open.** The Exchange path must guarantee a valid source record before physical source removal.

Preferred correction inside `GrimoireExchangeV5.transferSlot()`:
- after binding both owners and validating the physical source slot, call `getInstanceId(source, sourceSlot, itemId)` for eligible non-stackables, which creates the source record if missing;
- validate the captured destination slot still contains the expected item after add;
- clear any stale destination ItemRecord for the physically empty slot;
- use `transferSlotIfMatches()` rather than permissive `transferSlot()`;
- if guarded transfer fails, roll back the exact destination slot and leave the source physical slot untouched;
- only after successful identity transfer should the source slot be cleared.

For stackables and explicit exclusions, preserve the existing physical behavior without creating InstanceIds.

This is a targeted change to the Exchange page; it does not require changing the broader ItemTransferEngine facade.

---

## 67. Updated finding register

> **[SUPERSEDED BY `01_FINDINGS_REGISTER.md`]** Актуальный единый реестр F-001…F-027 — в отдельном файле. F-020 здесь устарел (v1.17 §100).

| ID | Finding | Severity | Status |
|---|---|---|---|
| F-001 | Startup VerifyError from inline GameData register reuse | Critical | Closed for tested build |
| F-002 | Ground Loot merge rolls back excluded non-stackable items if they enter Ground Loot | Medium | Open; reachability not established |
| F-003 | Ground Loot pickup logs false identity-transfer failure for excluded items | Medium | Open |
| F-004 | Drop diagnostic logs false transfer failure for excluded non-stackable items | Medium | Open |
| F-005 | Restore(null)/unknown version may retain previous save ItemRecords | High | Open, conditional |
| F-006 | Physical audit lacks ownerType/ownerId and concatenates slot rows | Medium | Open |
| F-007 | Current uploaded Smali archive predates successful helper overlay | High provenance gap | Open |
| F-008 | GroundLootCapacityGuard exists but current drop callers do not invoke it | Intent-dependent | Open |
| F-009 | Per-mutation stack traces remain enabled in current source | Performance/diagnostic | Open |
| F-010 | Migration conflict policy discards legacy record on occupied canonical slot | Low/conditional | No runtime conflicts found |
| F-011 | `getRecordIfExists` leaves eligible mismatched records in place until later create/clear | Low/conditional | Requires path-specific review |
| F-012 | Loaded Hero backpack is not rebound/synchronized before first non-Grimoire item operation | High | Open |
| F-013 | Ground Loot single TAKE does not clear a stale Hero destination record before transfer | Medium | Open, conditional |
| F-014 | Companion single TAKE silently clears source record if post-removal transfer fails | Medium | Open, conditional |
| F-015 | Hero→Companion deposit can preserve stale source record after physical removal if transfer fails | Medium | Open, conditional |
| F-016 | Physical audit has no reverse pass for records attached to empty physical slots | Medium | Open |
| F-017 | Ground Loot is seeded before ItemManager restore and not re-seeded after valid restore | High | Open, conditional |
| F-018 | CharacterWindow valuable-item deposit into existing Ground Loot bypasses identity transfer | High | Open, reachability pending |
| F-019 | General `CharacterSheet.a(I)` Hero item grants do not immediately register eligible non-stackable items | Medium | Open |
| F-020 | Grimoire Exchange can physically remove source without moving an InstanceId when source record is absent/stale | High | Open |

No code changes were made. F-020 adds a new high-priority route to the correction plan. The existing Companion Exchange test evidence must be interpreted with its exact page-opening order; no completed test is being discarded, but it does not yet cover the first-open Exchange path.


---

## 68. F-020 — Grimoire Exchange: точная проверка transferSlot и границ потери InstanceId

> **[REACHABILITY SUPERSEDED]** См. v1.17 §100: F-020 недостижим из обычного UI. Метод статически небезопасен, но dormant.

**Контрольная база:** `smali(20261115-004450).zip`  
**SHA-256:** `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`  
**Размер:** 5,618,137 bytes; 4,934 ZIP entries.  
Хэш совпадает с §1 документа. Архив распакован/прочитан программно; APK не собирался.

### 68.1. Точные точки кода

Файл: `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali`.

- `buildSide(Table, Items, boolean, String)V`, строки 21–281: читает `Items.d(slot)` и `Items.e(slot)` для отображения и создаёт `GrimoireExchangeV5$SlotListener`. Для занятых слотов в этом методе нет `bindItems`, `getInstanceId`, `HeroItemManagerBridge.sync`, `ItemManagerPhysicalAudit.auditBag` или `ContainerIdentitySeed.seed`.
- `transferSlot(IZ)V`, строки 364–465: единая точка фактического обмена для обоих направлений.
- `GrimoireExchangeV5$SlotListener.tap(...)V`, строки 74–86: передаёт сохранённые `slot` и `companionSide` в `transferSlot(IZ)V`.

### 68.2. Фактический порядок операций в transferSlot

1. Получает `GameData.backpack` и `book.companion.bag()`; при null прекращает операцию.
2. Привязывает физические объекты к `HERO:PLAYER` и `COMPANION:<spawn_id>` через `ItemOwnerRegistry.bindItems()`.
3. По `p2` выбирает source/destination:
   - `p2=true`: Companion → Hero;
   - `p2=false`: Hero → Companion.
4. Читает `itemId` исходного слота через `Items.d(slot)` и количество через `Items.e(slot).units`.
5. Запоминает `destination.b()` как предполагаемый первый свободный слот.
6. Вызывает `destination.a(itemId, units)` и проверяет только возвращённый boolean.
7. Вызывает `Rules.f(itemId)`. В текущем `Rules.smali` этот метод ищет запись в `Rules.a[]` и возвращает `Item.stackable`; если itemId не найден, возвращает `false`.
8. Для stackable вызывает `ItemStatusManager.clearSlot(source, sourceSlot)`.
9. Для non-stackable при `destinationSlot >= 0` вызывает `ItemStatusManager.transferSlot(source, sourceSlot, destination, destinationSlot)`.
10. Не проверяет boolean-результат переноса, поскольку `transferSlot()` возвращает `void`.
11. Безусловно очищает физический исходный слот через `source.c(sourceSlot, 0)` и нормализует исходный инвентарь через `source.c()`.
12. Обновляет quickbar спутника и перерисовывает Exchange.

### 68.3. Почему F-020 подтверждён статически

`ItemStatusManager.transferSlot(Object, int, Object, int)V` (текущий Smali, строки 452–507):

- разрешает source/destination owner;
- ищет owner map источника;
- ищет `ItemRecord` строго по исходному slot;
- если owner/map/record отсутствует, просто переходит к `return-void`;
- если запись найдена, не сверяет `ItemRecord.itemId` с физическим `itemId` текущего предмета;
- создаёт destination map при необходимости;
- удаляет любую старую запись destination slot без проверки её соответствия физическому содержимому;
- удаляет source record и помещает его в destination slot.

Следовательно, вызов не сообщает вызывающему коду об отказе и не гарантирует, что перенос записи состоялся. После него `GrimoireExchangeV5.transferSlot()` всё равно очищает физический source slot.

`ItemStatusManager.transferSlotIfMatches(Object, int, int, Object, int)Z` существует и проверяет наличие source record, совпадение `itemId` и отсутствие destination record. Однако в `GrimoireExchangeV5.transferSlot()` он не вызывается.

### 68.4. Создание записи до переноса

`ItemStatusManager.getInstanceId(Object, int, int)J` вызывает `getRecord(..., create=true)`. Для известного предмета, которому положена индивидуальная идентичность, при отсутствии записи создаёт `ItemRecord` и увеличивает `nextInstanceId`.

`getRecord()` сначала проверяет `shouldSkipInstanceId(itemId)`. Для stackable, неизвестных и явных identity exclusions запись не создаётся; для исключений выполняется очистка записи слота. Значит, вызов `getInstanceId()` не должен безусловно использоваться как универсальная регистрация любого `itemId`: он подходит только после проверки, что предмет действительно требует InstanceId.

В `transferSlot()` предварительного вызова `getInstanceId()` нет. Поэтому если Exchange открыт первым и source record ещё не создан, transfer method не создаёт его сам.

### 68.5. Результат по двум направлениям

Обе стороны используют один и тот же метод и одну и ту же последовательность операций; различается только выбор `v2` (source) и `v3` (destination). Поэтому дефект симметричен:

- **Hero → Companion:** при отсутствующем/устаревшем Hero ItemRecord физический слот героя очищается после безрезультатного identity transfer.
- **Companion → Hero:** при отсутствующем/устаревшем Companion ItemRecord физический слот спутника очищается после безрезультатного identity transfer.

В обоих случаях физическое добавление в destination уже произошло. Возможный результат — предмет физически перемещён, но исходный InstanceId не перенесён. Если source record был устаревшим и относился к другому `itemId`, permissive `transferSlot()` может перенести неправильную идентичность.

### 68.6. Дополнительные границы текущей реализации

1. `destination.b()` снимается до физического add. Код не проверяет после `destination.a()` фактический `itemId` в захваченном destination slot. Для non-stackable это ожидаемый слот первого свободного места, но это остаётся предположением callsite, а не проверкой.
2. `transferSlot()` удаляет destination ItemRecord без проверки, что запись stale и физический destination slot действительно пуст. В Exchange перед add не очищается stale record целевого слота.
3. Если `destination.b()` вернул отрицательное значение, физический add всё ещё может быть выполнен; ветка identity transfer пропускается, после чего source физически очищается. Нужно отдельно подтвердить семантику `Items.b()` при полном инвентаре и гарантии `Items.a(II)` для этого случая.
4. Для stackables код очищает source record и не переносит identity, что соответствует модели ItemManager для стаковых предметов.
5. Для explicit exclusions отсутствие InstanceId является ожидаемым состоянием; такие предметы не следует ошибочно классифицировать как потерю индивидуальной идентичности.

### 68.7. Статус доказательств

- **STATIC-CONFIRMED:** Exchange UI не seed-ит ItemRecord при построении сторон.
- **STATIC-CONFIRMED:** обе стороны вызывают один `transferSlot(IZ)V`.
- **STATIC-CONFIRMED:** текущий вызов `transferSlot()` может молча не перенести запись, а физический source slot затем очищается безусловно.
- **STATIC-CONFIRMED:** permissive transfer не проверяет itemId source record и перезаписывает destination record.
- **UNRESOLVED / runtime:** пока нет отдельного лога, доказывающего фактическую потерю InstanceId именно при первом открытии Exchange на сборке, соответствующей контрольному Smali.
- **UNRESOLVED:** не подтверждено, что прежние Exchange runtime-тесты выполнялись без предварительного открытия Hero Gear/Companion Gear. Поэтому они не закрывают first-open path.
- **UNRESOLVED:** не проверены runtime-семантика `Items.b()` при полном инвентаре и возможные случаи, когда `Items.a(II)` добавляет предмет не в захваченный слот.

### 68.8. Требуемая проверка в игре

До исправления кода нужен контрольный тест на APK, собранном именно из указанного Smali-среза либо с зафиксированным точным provenance сборки:

1. Холодно загрузить сохранение, не открывая до этого Hero Gear или Companion Gear.
2. Открыть Grimoire сразу на Exchange.
3. Переместить один известный eligible non-stackable предмет Hero → Companion; записать itemId, исходный InstanceId, destination slot и итоговый InstanceId.
4. Повторить Companion → Hero с другим eligible non-stackable предметом.
5. Закрыть/открыть Grimoire и выполнить save/reload; проверить сохранность InstanceId.
6. Повторить сценарий после предварительного открытия Gear, чтобы отделить first-open defect от seeded path.
7. Отдельно проверить stackable и явный identity exclusion: физическое перемещение должно работать без создания InstanceId.

Критерий PASS для eligible non-stackable: ровно один физический предмет в destination, исходный слот пуст, destination ItemRecord содержит тот же `itemId` и исходный `instanceId`, в source record больше нет записи; после reload идентичность сохранена. Любое физическое перемещение без исходного InstanceId или с другим ID — FAIL. Отсутствие нужных диагностических данных — INSUFFICIENT DATA.

### 68.9. Коррекция — пока отложена

F-020 подтверждён статически. Код не менялся.

Предпочтительная архитектура исправления остаётся локальной для `GrimoireExchangeV5.transferSlot()`:
- до физического add убедиться, что source и destination owner привязаны;
- для eligible non-stackable создать/получить source InstanceId через `getInstanceId()` и зафиксировать его;
- после add проверить физический destination slot и itemId;
- очистить только доказанно stale destination record, не затирая запись другого физического предмета;
- использовать `transferSlotIfMatches()` и проверить boolean result;
- при неудаче откатить точный destination add и оставить source нетронутым;
- очищать физический source только после успешного identity transfer.

Перед реализацией отдельно проверить семантику `Items.a(II)`, `Items.b()`, `Items.c(II)` и ограничения на rollback для стаковых/неизвестных/excluded предметов. Не менять глобальный `ItemStatusManager.transferSlot()` ради одного UI callsite без отдельного доказательства, что другие вызывающие его маршруты требуют изменения.

### 68.10. Изменение реестра

F-020 остаётся **High / OPEN**, теперь его основание дополнено прямым разбором текущих методов. Дополнительные риски destination slot и неизвестной семантики full-inventory add остаются частью F-020 до отдельной классификации; новые отдельные finding IDs пока не назначаются, чтобы не раздробить один transfer transaction на искусственные пункты.

**Итог:** F-020 не гипотеза. Текущая реализация Exchange не обеспечивает атомарность физического перемещения и переноса ItemRecord. Исправление не внесено; следующий этап — runtime-подтверждение двух направлений и затем локальная коррекция.


---

## 69. Полный census вызовов transferSlot / transferSlotIfMatches

**Цель:** закрыть пункт §65.5 — найти все прямые вызовы permissive `ItemStatusManager.transferSlot()` и проверить, где используется guarded API `transferSlotIfMatches()`.

### 69.1. Методика и контрольная база

Проверен весь `smali(20261115-004450).zip`:
- SHA-256: `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`;
- 4,717 Smali-файлов;
- ZIP CRC test: `None` (ошибок CRC не обнаружено).

Поиск выполнялся по точным Smali-дескрипторам, а не по именам файлов или текстовым упоминаниям в комментариях.

### 69.2. Прямые вызовы permissive transferSlot()

Найдено два вызова `ItemStatusManager.transferSlot(Object,int,Object,int)V`:

| Файл / строка | Метод | Оценка |
|---|---|---|
| `UI/Windows/GrimoireExchangeV5.smali:442` | `transferSlot(IZ)V` | Единственный прямой активный игровой callsite. F-020, High / OPEN |
| `mod/ItemTransferEngine.smali:35` | `transferToEmptySlot(Object,int,Object,int)V` | Wrapper вызывает permissive API, но сам `ItemTransferEngine` не имеет ни одной внешней Smali-ссылки в текущем архиве |

`ItemTransferEngine` содержит фасадные методы `moveWithinOwner`, `swapWithinOwner`, `transferToEmptySlot`, `clearSlot`, `getInstanceId`. Прямых вызовов класса извне самого файла не найдено. Это подтверждает ранее отмеченный статус неиспользуемого wrapper-класса; его наличие не означает, что игровые маршруты фактически используют этот API.

**Вывод STATIC-CONFIRMED:** в текущем архиве F-020 — единственный найденный активный путь, непосредственно вызывающий permissive `transferSlot()`. Остальные интеграционные transfer-маршруты используют guarded-вариант.

### 69.3. Семантика transferSlotIfMatches()

Метод `ItemStatusManager.transferSlotIfMatches(Object,int,int,Object,int)Z`, строки 529–619:

1. Разрешает source и destination owner.
2. Проверяет, что оба owner существуют.
3. Проверяет наличие source owner map.
4. Проверяет наличие source `ItemRecord` в указанном слоте.
5. Сверяет `ItemRecord.itemId` с переданным ожидаемым `itemId`.
6. Получает destination owner map или создаёт её.
7. Отказывает, если destination slot уже содержит `ItemRecord`.
8. При успехе удаляет source record и помещает тот же объект `ItemRecord` в destination slot.
9. Возвращает `true`; при любой проверочной ошибке возвращает `false` и оставляет source record на месте.

Метод не читает физические `Items.d(slot)` и не проверяет, что destination slot действительно содержит ожидаемый предмет. Это ответственность вызывающего bridge. Следовательно, сам по себе вызов guarded API ещё не доказывает корректность физического transfer transaction.

### 69.4. Все найденные guarded callsites

Найдено 12 вызовов `transferSlotIfMatches()`. Ниже перечислены все callsites из текущего архива.

| № | Файл / метод / строка | Физическая проверка | Поведение при отказе | Оценка |
|---:|---|---|---|---|
| 1 | `GroundLootBridge.mergeSlot(...)`, строка 181 | Destination slot вычисляется до add; перед add проверяется пустота физического слота, но после add отдельного чтения destination itemId нет | Удаляет добавленный предмет из destination; source физически не очищается | В целом pre-removal rollback; остаётся зависимость от семантики `Items.a(II)` |
| 2 | `GroundLootPickupBridge.finish(...)`, строка 153 | Проверяет, что source уже пуст и Hero destination содержит ожидаемый itemId | Логирует отказ, сохраняет source record для диагностики, сбрасывает pending state; физический pickup не откатывает | Post-removal risk; F-012/F-013 |
| 3 | `DropIdentityDiagnostic.onGroundLootCreated(...)`, строка 116 | Находит в новом Ground Loot слот с ожидаемым itemId | Только логирует `DROP_TRANSFER_FAILED`; физический drop не откатывается | Post-removal diagnostic path; F-004 |
| 4 | `CompanionBagTransferBridge.finish(...)`, строка 139 | Проверяет удаление предмета из Companion source и наличие itemId в Hero destination | Если transfer не удался, очищает source record, так как физический source уже пуст | Post-removal identity loss risk; F-014 |
| 5 | `HeroToCompanionTransferBridge.finish(...)`, строка 151 | Проверяет, что Hero source уже пуст и destination Companion содержит itemId | При отказе сохраняет source record, хотя физический source уже может быть пуст | Возможна orphan/stale source record; F-015 |
| 6 | `ContainerItemIdentityTransfer.finish(...)`, строка 172 | Проверяет source, destination object, destination slot и itemId в обоих физических слотах | Удаляет точный destination slot и очищает его record; source остаётся нетронутым | Pre-removal rollback pattern |
| 7 | `ContainerToHeroTransferBridge.finish(...)`, строка 134 | Проверяет source и Hero destination itemId | При отказе удаляет точный destination slot; возвращает false вызывающему коду | Pre-removal rollback pattern |
| 8 | `TakeAllIdentityTransfer.finishItem(...)`, строка 201 | Проверяет captured destination slot и itemId; вызывающий `Items` очищает source только при `true` | Удаляет destination slot и его record, возвращает false; source физически сохраняется | Pre-removal rollback pattern |
| 9 | `LostInventoryIdentityBridge.copyBackpackSlot(...)`, строка 199 | Проверяет first-free slot, физическую пустоту до add и ожидаемый itemId после add | Удаляет destination record; физическую копию не откатывает; очищает возможные source maps | Copy/reconcile semantics; при отказе identity может быть потеряна, физический предмет сохраняется |
| 10 | `LostInventoryIdentityBridge.copyEquipmentSlot(...)`, строка 321 | Проверяет first-free slot, физическую пустоту до add и itemId после add | Удаляет destination record и очищает возможные source maps; физическую копию сохраняет | Аналогично copy path, не обычный transactional transfer |
| 11 | `LostInventoryIdentityBridge.recoverAdd(...)`, строка 551 | Проверяет source record/itemId, destination first-free slot, физическую пустоту до add и itemId после add | Удаляет точный destination slot и его record; source record остаётся | Guarded rollback path |
| 12 | `LostInventoryIdentityBridge.recoverOverflow(...)`, строка 629 | Проверяет source record/itemId, owner нового Loot и itemId в slot 0 | Уничтожает созданный Loot и удаляет его из GameLevelData | Rollback создаваемого Ground Loot |

### 69.5. Различие transfer и copy в LostInventory

`copyBackpackSlot()` и `copyEquipmentSlot()` нельзя оценивать по той же транзакционной модели, что обычный обмен двух живых инвентарей:

- эти методы вызываются из `Player.smali` в процессе копирования содержимого при LostInventory lifecycle;
- при успешном guarded transfer `ItemRecord` переносится в новый физический объект;
- при неудаче bridge удаляет destination record и очищает возможные source maps;
- физическая копия в новом инвентаре остаётся.

Это не доказывает потерю самого физического предмета, но при неудаче identity transfer новый физический предмет может остаться без InstanceId. Важно не называть такое поведение rollback: здесь происходит отказ от переноса идентичности при сохранении физической копии.

Для `recoverAdd()` и `recoverOverflow()` политика иная: это восстановление предмета с известной записью. При неудаче точный физический destination откатывается, а source identity не должна исчезать.

### 69.6. Где guarded transfer действительно защищён физической транзакцией

Наиболее строгие текущие маршруты:

- `ContainerItemIdentityTransfer`: source остаётся физически на месте до подтверждения identity transfer; при отказе удаляется точный destination slot.
- `ContainerToHeroTransferBridge`: аналогичная схема для Map/World Container → Hero.
- `TakeAllIdentityTransfer`: `Items` очищает source slot только после успешного `finishItem()`; отказ вызывает удаление destination slot.
- `LostInventoryIdentityBridge.recoverAdd()`: rollback точного destination slot при неудаче.
- `LostInventoryIdentityBridge.recoverOverflow()`: rollback точного созданного Loot при неудаче.
- `GroundLootBridge.mergeSlot()`: source очищается только после успешного переноса identity; при отказе удаляется destination insertion.

Эти маршруты не обязательно имеют одинаковую семантику owner lifecycle, но их порядок операций защищает от обычного сценария «физический source уже удалён, а identity transfer не удался».

### 69.7. Где отказ identity transfer происходит после физического удаления source

Текущий source подтверждает четыре отдельные модели:

1. Ground Loot pickup: физическое удаление из Loot предшествует `finish()`. При отказе source record сохраняется для диагностики, но source уже пуст.
2. Companion single TAKE: физическое удаление из Companion bag предшествует `finish()`. При отказе source record очищается.
3. Hero → Companion deposit: физическое удаление из Hero предшествует `finish()`. При отказе source record сохраняется, что может оставить stale record.
4. Drop identity diagnostic: предмет уже помещён в новый Ground Loot, а source transfer record может не пройти guarded-проверку; метод только пишет диагностический отказ.

Это не четыре новых дефекта автоматически: они уже отражены в F-004, F-013, F-014 и F-015. Этот census подтверждает, что указанные находки имеют отдельные callsites и разные политики очистки/rollback. Их нельзя объединять в одну общую формулировку «transfer failed».

### 69.8. Важное ограничение самого guarded API

`transferSlotIfMatches()` проверяет identity map, но не физический destination. Если caller:
- передал неверный destination slot;
- заранее очистил запись, которая относилась к ещё существующему предмету;
- не проверил itemId после физического add;
то метод может корректно перенести `ItemRecord` с точки зрения своей внутренней модели, но связать его с неверным физическим слотом.

В текущих bridge большинство маршрутов выполняют физическую проверку явно. Для `GroundLootBridge.mergeSlot()` destination itemId после add не перечитывается отдельной инструкцией; ожидаемый slot берётся из `Items.b()` до add. Это согласуется с текущей реализацией `Items.a(II)` для non-stackable предмета (см. §70), но остаётся предположением об отсутствии конкурентной мутации между захватом слота и вставкой. Отдельного runtime-дефекта на этом основании не заявляется.

### 69.9. Итог по пункту §65.5

- **STATIC-CONFIRMED:** permissive `ItemStatusManager.transferSlot()` имеет один активный игровой callsite — Grimoire Exchange. Второй вызов находится в неиспользуемом фасаде `ItemTransferEngine`.
- **STATIC-CONFIRMED:** 12 guarded callsites найдены и классифицированы.
- **STATIC-CONFIRMED:** guarded API проверяет source identity и свободную destination identity map, но физическую проверку оставляет вызывающему коду.
- **STATIC-CONFIRMED:** container/TakeAll/recovery routes используют rollback до физического удаления source; Ground Loot pickup, Companion TAKE и Hero→Companion завершают identity transfer после физического удаления source.
- **UNRESOLVED / runtime:** этот статический census не доказывает, что все ветви post-removal отказа реально достижимы в обычной игре.
- **UNRESOLVED:** не проверено, встречаются ли в runtime stale destination records в каждом из этих маршрутов.

Пункт §65.5 закрыт на уровне поиска и статической классификации callsites. Runtime-часть остаётся открытой.

---

## 70. Физические примитивы Items: add, first-free slot, set и remove

**Цель:** проверить фактическую семантику `Items.a(II)Z`, `Items.b()I`, `Items.c(II)V` и `Items.j(I)V`, на которые опираются transfer bridges и rollback.

### 70.1. `Items.a(II)Z` — добавление предмета

Файл: `smali/net/fdgames/GameEntities/Helpers/Items.smali`, строки 92–217.

Порядок:

1. Вызывает внутренний `i()` до изменения.
2. Получает stackable-флаг через `Rules.f(itemId)`.
3. Для stackable сначала ищет существующий стек через `f(itemId)`.
4. Если стек найден, увеличивает `stackUnits[slot]` на переданное количество и возвращает true. Новый слот не создаётся.
5. Если стек не найден, ищет первый свободный слот через `b()`. При отсутствии свободного слота возвращает false.
6. Для non-stackable пропускает merge-ветку и также ищет первый свободный слот через `b()`.
7. Для нового слота записывает `itemId` в `d()[slot]`, записывает количество в `stackUnits[slot]` и возвращает true.
8. После записи нового слота вызывает callbacks:
   - `GroundLootPickupBridge.onBackpackNewSlot(...)`;
   - `CompanionBagTransferBridge.onBackpackNewSlot(...)`;
   - `HeroToCompanionTransferBridge.onCompanionNewSlot(...)`;
   - `TakeAllIdentityTransfer.onBackpackNewSlot(...)`.

**STATIC-CONFIRMED:** для non-stackable предмета успешный `Items.a(II)` создаёт новый слот в первом свободном слоте, а не объединяет его с другим предметом. Для stackable предмета успешный вызов может не создавать новый слот вообще.

Следствие: предварительный `Items.b()` допустимо использовать как ожидаемый слот только для non-stackable add при условии, что между `b()` и `a(II)` не произошло другой мутации этого же инвентаря. Для stackable item destination нельзя выводить из предварительного `b()`, поскольку add может увеличить уже существующий стек.

### 70.2. `Items.b()I` — первый свободный слот

Файл `Items.smali`, строки 327–357.

Метод:
- перебирает индексы от 0 до 19;
- читает `d()[index]`;
- возвращает первый индекс, где `itemId == 0`;
- если все 20 слотов заняты, возвращает `-1`.
Метод не резервирует слот и не создаёт блокировку. Это только снимок первого свободного слота на момент вызова.

**STATIC-CONFIRMED:** между `b()` и последующим add другой код теоретически может занять этот слот. Поэтому bridge должен либо контролировать последовательность вызовов, либо перепроверять физический destination после add. В текущих single-threaded call paths отсутствие параллельной мутации предполагается, но отдельным runtime-доказательством не установлено.

### 70.3. `Items.c(II)V` — прямая запись itemId в слот

Файл `Items.smali`, строки 492–507.

Метод выполняет только:
- получение массива `d()`;
- `aput itemId` в указанный слот;
- возврат.

Он не вызывает `ItemStatusManager.clearSlot()`, `transferSlotIfMatches()` или transfer callbacks.

**STATIC-CONFIRMED:** `Items.c(II)` — низкоуровневая физическая мутация, не синхронизирующая ItemRecord самостоятельно. Любой callsite, который очищает или заменяет предмет через этот метод, должен отдельно обеспечить очистку/перемещение записи ItemManager. Это согласуется с существующими точечными hooks, но требует полного callsite audit для окончательного вывода по всем применениям `c(II)`.

### 70.4. `Items.j(I)V` — remove одного предмета/слота

Файл `Items.smali`, строки 1102–1168.

- Для stackable item с `stackUnits > 1` уменьшает количество на единицу.
- В остальных случаях очищает `itemId` и `stackUnits` указанного слота.
- Внутренний `i()` вызывается перед изменением.
- Сам метод не вызывает `ItemStatusManager.clearSlot()`.

Следствие:
- `j(slot)` при non-stackable удаляет физический предмет из слота целиком;
- `j(slot)` при stackable может только уменьшить количество, не освобождая слот;
- использование `j(slot)` как rollback для non-stackable insertion согласуется с текущей логикой;
- использовать его как универсальный rollback для stackable add нельзя без знания того, добавлялся ли предмет в существующий стек или в новый слот.

### 70.5. Сопоставление с transfer bridges

| Маршрут | Тип предмета | Предсказание destination через `b()` | Физическая проверка после add | Rollback |
|---|---|---|---|---|
| Grimoire Exchange | non-stackable | ожидаемый первый свободный слот | В `transferSlot()` отсутствует | Отсутствует для identity failure |
| GroundLootBridge merge | non-stackable | ожидаемый первый свободный слот | Отдельного post-add чтения нет | `j(destinationSlot)` |
| GroundLoot pickup | non-stackable | callback фиксирует созданный слот | Проверяет destination itemId в `finish()` | Identity transfer не откатывает физический pickup |
| Companion single TAKE | non-stackable | callback фиксирует созданный слот | Проверяет destination itemId в `finish()` | Identity transfer не откатывает физический TAKE |
| Hero→Companion | non-stackable | callback фиксирует созданный слот | Проверяет destination itemId в `finish()` | Identity transfer не откатывает физический deposit |
| Container transfer | non-stackable | слот резервируется до add | Проверяет destination itemId | Удаляет точный destination slot |
| Take All | non-stackable | destination slot фиксирует callback | Проверяет destination itemId в `finishItem()` | Удаляет точный destination slot; source очищается только при success |
| LostInventory recoverAdd | non-stackable | первый свободный слот | Проверяет destination itemId | `j(destinationSlot)` |
| LostInventory recoverOverflow | non-stackable | новый Loot slot 0 | Проверяет itemId и owner binding | Уничтожает точный Loot |

### 70.6. Новые выводы и границы

1. **STATIC-CONFIRMED:** `Items.a(II)` подтверждает ожидаемую модель для non-stackable add: первый свободный слот, один новый предмет, callback после физической записи.
2. **STATIC-CONFIRMED:** `Items.b()` не резервирует слот; корректность предварительно захваченного индекса зависит от отсутствия другой мутации до add.
3. **STATIC-CONFIRMED:** `Items.c(II)` и `Items.j(I)` не очищают ItemRecord автоматически. Удаление/замена физического содержимого не равнозначно очистке ItemManager.
4. **STATIC-CONFIRMED:** `j(slot)` подходит для отката добавленного non-stackable предмета в зарезервированный слот. Для stackables его семантика зависит от `stackUnits`.
5. **INFERENCE:** в последовательном UI-вызове без конкурентной мутации предварительный `b()` для non-stackable add указывает на тот же слот, который заполнит `a(II)`. Отдельный runtime-тест на конкурентное изменение слотов отсутствует.
6. **UNRESOLVED:** полный аудит всех callsites `Items.c(II)` и `Items.j(I)` ещё не завершён; этот раздел описывает только семантику примитивов и их использование в рассмотренных transfer paths.

### 70.7. Статус следующего этапа

Пункты §65.4 и часть §65.2 остаются открытыми. Следующий статический проход должен:
- разобрать все callsites `Items.c(II)` и `Items.j(I)`, классифицировав их как add/remove/swap/rollback/normalization;
- сопоставить их с ItemManager hooks и проверить, где прямые физические изменения не имеют identity counterpart;
- затем закрыть оставшиеся `CharacterSheet.a(I)` grants из §65.1 и call graph `Lootable.addItem/removeItem()` из §65.2.

Код не менялся. APK не собирался. Runtime-тесты не выполнялись.
