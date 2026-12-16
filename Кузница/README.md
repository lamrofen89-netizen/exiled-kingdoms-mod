# Кузница

Рабочая документация исследования кузницы и построения окон интерактивных объектов карты в Exiled Kingdoms.

## Состав

- [BASELINE_2026-11-22_0936.md](BASELINE_2026-11-22_0936.md) — актуальная база Smali на 2026-11-22 09:36 и принятая версия панели кузницы.\n- [BASELINE_2026-11-22.md](BASELINE_2026-11-22.md) — предыдущий исторический снимок базы.
- [UPGRADE_ITEMMANAGER_DESIGN.md](UPGRADE_ITEMMANAGER_DESIGN.md) — актуальное проектирование индивидуальных улучшений через InstanceId и ItemManager.
- [ANALYSIS_EQUIPMENT_UPGRADE_AND_REST_WINDOW.md](ANALYSIS_EQUIPMENT_UPGRADE_AND_REST_WINDOW.md) — исторический аудит старой реализации апгрейда и окна Lannegar Inn на другом Smali-архиве.

## Текущий статус на 2026-11-22

- [x] Подтверждён правильный репозиторий: `lamrofen89-netizen/exiled-kingdoms-mod`, ветка `main`.
- [x] Зафиксирована база `smali.zip` SHA-256: `36fe5b204ce033c5e8d32f7aa5843239ffc34a09df74403d8efce15084f03416`.
- [x] Отдельный `ForgeWindow.smali` побайтно совпадает с файлом в архиве; SHA-256: `240766e96cd0ec96be0937174ea9e98785066f5e3eb74027989fe8efde18f7a3`.
- [x] Текущий вид окна кузницы зафиксирован и временно не меняется.
- [x] Исследованы API ItemStatusManager для InstanceId, статусов, перемещений и сохранения.
- [ ] Следующий этап: сервис индивидуального апгрейда, затем hooks расчёта характеристик и бейджей.
- [ ] До внедрения проверить путь owner/slot/itemId из Grimoire и полный жизненный цикл предмета.

## Архитектурный вывод

Текущая база уже содержит ItemManager, который хранит InstanceId и HashMap статусов внутри ItemRecord. ItemManagerPersistence сохраняет и восстанавливает эти статусы, а операции перемещения переносят сам ItemRecord. Поэтому уровень улучшения предлагается хранить как статус `FORGE_UPGRADE_LEVEL` со значением 0..6 и expiresAt=0 внутри записи конкретного экземпляра, а не как отдельный глобальный Map по itemId.

В текущем актуальном Smali не найдены старые `EkFeat`, `EkUpgradeButton`, ключ `item_upg_` и методы `upgArmor/upgDamage`. Старый аудит остаётся справочным материалом для правил, но его сигнатуры и реализацию нельзя считать присутствующими в текущей сборке.

Подробности — в [UPGRADE_ITEMMANAGER_DESIGN.md](UPGRADE_ITEMMANAGER_DESIGN.md).

## Обновление 2026-11-22 — выбор предмета и цикл улучшения

- Пользователь подтвердил только открытие Hero Grimoire кнопкой «Выбрать предмет»; дальнейший выбор и возврат в кузницу ещё не работают/не подтверждены.
- Зафиксирован целевой цикл: кнопка «Выбрать» в карточке предмета → закрытие гримуара → предмет в левой верхней панели → описание улучшений и нулевых тестовых затрат → «Отмена» возвращает предмет в рюкзак → «Улучшить» применяет +1 и жёлтый бейдж → «Завершить» возвращает предмет в рюкзак.
- Уровень должен быть индивидуальным свойством InstanceId в ItemManager. Старый `item_upg_<itemId>` использовать нельзя.
- Полная спецификация и очередность реализации: [UPGRADE_ITEMMANAGER_DESIGN.md](UPGRADE_ITEMMANAGER_DESIGN.md).


## Принятая панель кузницы — 2026-11-22

Пользователь подтвердил внешний вид информационной панели кузницы скриншотом. Этот вариант становится эталоном для будущих панелей. Зафиксированы правила компоновки: общий scale, top-left virtual bounds, явные координаты акторов, отдельная карточка на `windowbg`, семантические стили и явные цвета текста, тёмная подложка под иконкой, отдельные колонки изменений/стоимости и нижний ряд кнопок.

- [Описание принятого патча и UI-правил](../patches/Forge_Panel_Reference_v1.md)
- [Актуальная база Smali](BASELINE_2026-11-22_0936.md)

Три файла из `forge_panel_patch.zip` уже присутствуют в актуальном `smali.zip` побайтно. Патч не нужно накладывать повторно.


## Обновление 2026-11-22 — аудит характеристик и refresh

- Новая контрольная база: `smali.zip`, SHA-256 `f0ac104013881fba2e639316c7181da305d83e7e47b614a1ab45683c70b94270` (4,962 ZIP entries; 4,745 Smali files; CRC passed). Она заменяет предыдущие хеши как основу текущего аудита кузницы.
- [FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md](FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md) — аудит Armor/Damage, HP/Mana, сопротивлений, traits, двухручного оружия и пересчёта характеристик.
- [Forge_Stat_Refresh_patch_v1.md](Forge_Stat_Refresh_patch_v1.md) — кандидат патча немедленного пересчёта характеристик после улучшения надетого предмета.
- ZIP SHA-256: `a0e4820b006ab44662f4603d1379c104fa582322992ae0bac34ddd4eb80d941b`.
- Патч содержит новый `ForgeStatRefreshBridge.smali` и изменённый `ForgeSelectionBridge.smali`. Проверены сигнатуры, локальные регистры, метки ветвлений и CRC архива. Smali assembly, APK build и runtime тест не выполнялись.
- Текущий UI-контракт кузницы пока рекламирует только Armor и Damage. HP/Mana/Resistance/Traits не добавлять до явного расширения дизайна.


## Обновление 2026-11-22 — аудит отображения Ground Loot

- Повторно проверена актуальная пользовательская база: `smali.zip`, SHA-256 `123481802b6785bb90f4f85cb3bfb62dcb730df90e03dea8920a9db77ea0fa50` (4,963 ZIP entries; 4,746 Smali files; CRC passed).
- Исправлено прежнее заключение: Ground Loot уже имеет owner type `GROUND_LOOT`. `GroundLootBridge.bindLevel()` регистрирует загруженные Loot, а `GroundLootPickupBridge` переносит ItemRecord на точный слот рюкзака героя.
- Для чтения уровня из земли нужно использовать уже связанный `Items` из `Loot.h()` + физический слот + проверенный itemId. Не передавать сам `Lootable` в ItemManager и не создавать InstanceId из UI.
- `Loot.h()` сам по себе не выполняет binding; для свежесозданного Loot требуется явный lifecycle bind.
- Подробное продолжение и lifecycle caveat: [FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md](FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md).
- ItemManager baseline и тот же ground-loot finding синхронизированы в [docs/ITEM_MANAGER.md](../docs/ITEM_MANAGER.md).
- Smali не менялся; точка построения карточки предмета ещё не доказана. Следующий этап — найти общий обработчик item details и проверить все его источники owner/slot.


## Обновление 2026-11-22 — найдена общая карточка предмета

- Точный UI-компонент подробного описания: `Le/a/d/e/t.smali`, метод `a(I)V`.
- Таблица параметров строится через `Le/a/d/e/s.a(I)V` и читает базовые значения напрямую из `Rules.Item` / `WeaponStats`.
- В метод не передаются InstanceId, owner или slot; поэтому UI показывает базовые Armor/Damage даже при корректном Forge status.
- Caller в окне инвентаря/контейнера: `Le/a/d/e/h.l()V`, поле `m: Le/a/d/e/t;`; selected item id берётся из `v()I`.
- Для Lootable известны источник и индекс: `M0.h()` и `Y0`. Перед read-only чтением Forge level нужно сверить `Items.d(Y0)` с выбранным itemId.
- Следующий этап: проверить все режимы `X0` и путь выбора слота в hero bag/equipment, затем добавить overload карточки, не меняя Rules.Item.
- Детали: [FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md](FORGE_STAT_INTEGRATION_AUDIT_2026-11-22.md).
- Текущая база анализа: SHA-256 `123481802b6785bb90f4f85cb3bfb62dcb730df90e03dea8920a9db77ea0fa50`. Smali пока не изменялся.



## Обновление 2026-11-23 — аудит отображения Forge Level в карточках

- Создан отдельный [FORGE_ITEM_CARD_PRESENTATION_AUDIT_2026-11-23.md](FORGE_ITEM_CARD_PRESENTATION_AUDIT_2026-11-23.md), фиксирующий три независимых пути карточек: Hero Grimoire, Companion Grimoire и Lootable/container details.
- Контрольная база загруженного пользователем `smali.zip`: SHA-256 `a8ebb945ee843e5f9bd3326cb942c2f11c7bc6c4b7b7dccd0f2630e7a8806b72`; 4,965 ZIP entries; 4,748 Smali files; CRC passed. Этот хеш относится к архиву, проверенному 2026-11-23, и отличается от старых baseline в истории.
- Hero Grimoire (`GrimoireGearV5.showCard()`) уже частично отображает Forge Level: суффикс `+N` и min/max weapon damage. Общий `bonusLinesFor(..., Rules.Item)` не получает Forge Level, поэтому Armor остаётся базовым. `selectedForgeLevel()` ограничен backpack area 1 / indices 0..19 и не покрывает equipment slots.
- Companion Grimoire (`GrimoireCompanionGearV5`) имеет отдельный renderer: `weaponLine(Rules.Item)` читает базовые min/max damage, заголовок не получает `+N`, Armor использует общий `bonusLinesFor` без Forge Level. Owner binding для Companion bag/equipment уже существует; canonical equipment mapping 0..11 → 100..111 записан в аудите.
- Lootable/container details (`Le/a/d/e/h.l()` → `ForgeTooltipBridge` → `Le/a/d/e/t.a(II)` → `Le/a/d/e/s.a(I)`) уже передаёт Forge Level в таблицу характеристик. Armor и Damage отображаются с уровнем; заголовок `t.a(II)` всё ещё использует `Rules.d(itemId)` без суффикса `+N`.
- `t.a(I)` вызывает overload с level 0, но прямого вызова из `h.l()` не обнаружено; считать сброс уровня доказанным дефектом нельзя.
- Предложен единый read-only адаптер `ForgeItemPresentation` поверх существующего `ForgeUpgradeData`. Это проектное предложение, не существующий класс. Не создавать InstanceId из UI, не менять `Rules.Item` / `WeaponStats`, не дублировать хранилище уровней.
- Согласованный Forge stat scope остаётся Armor и Damage. HP/Mana/Resistance/Traits не подключать без отдельного изменения дизайна.
- Smali не менялся; assembly, APK build и runtime tests не выполнялись.
- Следующий шаг: реализовать адаптер и закрыть пробелы Hero Armor/equipment, Companion name/Armor/Damage и Lootable title, сохранив уже работающие пути.


## Обновление 2026-11-23 — ForgeItemPresentation v1

- Подготовлен новый read-only helper `smali/net/fdgames/mod/ForgeItemPresentation.smali`.
- `getLevelFromItems(Items, slot, itemId)` проверяет фактический itemId в физическом слоте перед чтением ForgeUpgradeData.
- `getLevelFromInventory(CharacterInventory, canonicalSlot, itemId)` проверяет соответствующее equipment поле для canonical slots 100..111 перед чтением ForgeUpgradeData.
- `getDisplayName(String, level)` добавляет суффикс ` +N`; `addLevel(value, level)` предоставляет простое presentation-only сложение.
- Патч `Forge_Item_Presentation_v1.zip` содержит только новый helper и README. SHA-256 ZIP: `9286c88d59332448cabd2d9fa0fef236521b92f8b7b66b3862a05954665837ef`.
- Python static checks: подтверждены сигнатуры Items.d(I)I и ForgeUpgradeData.getLevel(Object,int,int), все 12 полей CharacterInventory, v-register bounds, уникальность labels и ZIP CRC.
- Это инфраструктурный этап: helper пока не подключён к UI. Ни один существующий Smali-файл не изменён.
- Smali assembly, DEX/APK build и runtime тест не выполнялись.
- Спецификация и точный scope: [FORGE_ITEM_PRESENTATION_V1.md](FORGE_ITEM_PRESENTATION_V1.md).


## Обновление 2026-11-23 — Companion Grimoire card integration v1

- Подготовлен кандидат `Forge_Companion_Card_Presentation_v1.zip`, SHA-256 `0b92674bbcb9459b7012f2ca650cb466e35dc97d856b90269084c3002ca7ab5d`.
- В `GrimoireCompanionGearV5.buildSelectedCard()` подключён read-only resolver: для bag используется companion Items + physical index; для equipment — CharacterInventory + canonical slot 100..111.
- Карточка спутника теперь получает Forge Level для заголовка `+N`, min/max weapon damage, Armor и существующего положительного DamageBonus.
- `GrimoireGearV5.bonusLinesFor` получил дополнительный параметр Forge Level. В актуальном архиве найден один call site этого метода, в Companion Grimoire; он обновлён на новый descriptor. Аналогично единственный call site `weaponLine` обновлён.
- ItemManager records не создаются/не изменяются; Rules.Item и WeaponStats не мутируются. HP/Mana/Resistance/Traits остаются без изменений.
- Статические Python checks: сигнатуры и owner bindings, bag/equipment route, canonical slots, v-register bounds, обычные labels, ZIP CRC.
- Smali assembly, DEX/APK build и runtime tests не выполнялись. Статус — кандидат, не runtime-verified.
- Подробности: [FORGE_COMPANION_CARD_PRESENTATION_V1.md](FORGE_COMPANION_CARD_PRESENTATION_V1.md).


## Обновление 2026-11-23 — исправление пропавших действий карточки при выборе в кузнице

- Найдена регрессия в `GrimoireGearV5.showCard()`: Forge Level записывался в регистр `v1`, который ниже повторно использовался как константа `1` для проверки `selArea == 1`.
- В результате проверка фактически сравнивала область карточки с уровнем улучшения. Для уровня `0` ветка построения действий рюкзака пропускалась целиком, из-за чего исчезали обе кнопки «Выбрать» и «Выбросить».
- Вход в режим Forge Selection исправен: `ForgeWindow$Select` вызывает `ForgeSelectionBridge.beginSelection()`, который устанавливает флаг выбора и открывает Hero Grimoire. В `GrimoireGearV5.action()` кнопки корректно добавляются в `cardActions`; проблема была в условии до их создания.
- Подготовлен минимальный патч [документация исправления](FORGE_GRIMOIRE_ACTION_BUTTONS_REGISTER_FIX_2026-11-23.md) — изменён только `GrimoireGearV5.smali`, константа `1` восстановлена непосредственно перед сравнением `selArea`.
- База для патча: SHA-256 `fe1d9d5deecf36d62c85c80ea442edc94816315133479587d91d264a0a714b29`. ZIP патча SHA-256 `42c100f0ac5cc0117cd34430be1b2420358e3b6a078dbe3cbe95872b40ced201`.
- Проверены Python static inspection, неизменность `.locals 15`, диапазон регистров и CRC архива. Smali assembly, APK build и runtime test не выполнялись. После применения требуется проверить выбор предмета с Forge Level 0.
- Защитный InstanceGuard patch не требуется для этого дефекта и не является частью исправления.


## Обновление 2026-11-23 — Forge Badge UI: согласована архитектура

- Проверена новая пользовательская база `smali.zip`: SHA-256 `0889618d2715e7fa02a12610b7cfb22760829907e02d9abd40ec761b86059fe4`; 4,966 ZIP entries; 4,749 Smali files; CRC passed.
- Пользователь утвердил архитектуру из двух новых классов и точечных хуков: `ForgeBadgeResolver` (read-only определение уровня по фактическому owner/physical slot/itemId) и `ForgeBadgeRenderer` (единая жёлтая метка `+N`).
- Важно: `ForgeItemPresentation.smali` уже существует и содержит проверенные bag/equipment read-only методы. Его не дублировать; новый Resolver должен переиспользовать этот API.
- В Hero Grimoire `GearSlot` использует area 1=backpack, 2=equipment, 3=quickbar. Текущий `drawForgeBadge` и `forgeLevelAt` ограничены backpack area 1.
- Companion quickbar хранит ссылки на физический источник: 0..19 — bag, 100..111 — equipment; `CompanionQuickbarHooks.getItemId` уже разрешает itemId по этой ссылке.
- Для Loot/container card `Le/a/d/e/t.a(II)` уже получает Forge Level, передаёт его характеристикам, но заголовок строится через `Rules.d(itemId)` без `+N`.
- Добавлен [FORGE_BADGE_IMPLEMENTATION_PLAN_2026-11-23.md](FORGE_BADGE_IMPLEMENTATION_PLAN_2026-11-23.md) с проверенными точками, границами и порядком реализации.
- На этом этапе Smali ещё не изменялся и патч не выпущен. Это не следует трактовать как завершённую реализацию. Следующий шаг — создать Resolver/Renderer и подключить их поэтапно, сохранив существующие ItemManager и UI listeners.


## Реализация 2026-11-23 — Forge Badge UI v1 (Hero + Loot)

- Подготовлен локальный ZIP `Forge_Badge_UI_v1_Hero_Loot.zip`, SHA-256 `e0337cd0667cfa2d0dba7a862ec528c9980ea564380e8a7535a6fc48e744d0e3`.
- Добавлены `ForgeBadgeResolver.smali` и `ForgeBadgeRenderer.smali`.
- Hero Grimoire badge resolver теперь поддерживает backpack, equipment и quickbar с проверкой фактического источника и itemId.
- Loot/container card title получает суффикс `+N` через уже переданный Forge Level.
- Companion Grimoire/Quickbar badges остаются следующим этапом и не входят в v1.
- Python static checks новых/изменённых методов и ZIP CRC пройдены. Smali assembly, APK build и runtime/device test не выполнялись.
- Подробности и границы: [FORGE_BADGE_IMPLEMENTATION_PLAN_2026-11-23.md](FORGE_BADGE_IMPLEMENTATION_PLAN_2026-11-23.md).

## Откат Forge на резервную базу — 2026-11-24

- [README_FORGE_COLD_START_2026-11-24.md](README_FORGE_COLD_START_2026-11-24.md) — подробный старт нового диалога: контрольная сумма backup, удалённые экспериментальные компоненты, причина отката, сохранённые Forge paths, задачи по логированию и потере Forge Level, план и матрица тестов.
- [FORGE_BADGE_UI_STATUS_2026-11-24.md](FORGE_BADGE_UI_STATUS_2026-11-24.md) дополнен фактом отката. Новый backup SHA-256: 1195a4018312efb90a7ffc88fff019944768f33914fba2dda7f57fc91eb81758.

## Исследование внешней системы улучшений Treluz — 2026-12-16

- Добавлен [TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md) — статический аудит подсистемы `treluz.mod.TreluzUpgrade` из `Exiled-Kingdoms-Multiplayer-3.2_src.zip`.
- Контрольный SHA-256 исходного архива: `77f6dea85ec13932837fa88578c36fd4c0b3beb1a4daf3eed0e8c0e2dea9564e`; 7,830 ZIP entries, 7,534 Smali files, 239 Treluz-классов.
- Прослежены виртуальные Rules.Item, кодирование item_ID, формулы характеристик, таблицы материалов/золота, UI подтверждения, повторная проверка слота, списание ресурсов, Rules.f fallback, иконки, TreluzLoot и multiplayer/social consumers.
- Главный вывод: Virtual Item Resolver / Stat Builder / Cost Table / Slot Validation являются перспективными архитектурными reference.
- Кодирование уровня в `item_ID` не подходит Forge: оно не различает индивидуальные экземпляры и конфликтует с принятой моделью `ItemManager + InstanceId + FORGE_UPGRADE_LEVEL`.
- Отдельно отмечены риски неатомарного списания, Reflection-зависимости от обфускации, поверхностного копирования Rules.Item, ограниченного формата ID и неподтверждённой save/load цепочки.
- Дополнительный проход проследил Serializer.z()/Serializer.G(): SaveGameData сериализует GameData целиком через JSON; equipment item_ID сохраняется как обычное числовое поле. Runtime round-trip не запускался.
- Проверен Rules.l(I): возвращает Boolean.TRUE/FALSE; прежняя гипотеза о nullable Boolean снята.
- Уточнено назначение TreluzLoot.tradable(): это multiplayer ground-loot/drop gate в EkmpGroundLoot, а не общий магазинный фильтр. TreluzLoot.shared() используется через EkmpLootNative.supported().
- В архиве найдено 209 вызовов Rules.f(I) в 24 Smali-файлах, включая 113 в CharacterInventory. Это подтверждает широкий радиус воздействия виртуального resolver.
- Подготовлена карта потребителей Rules.f(I): CharacterInventory пересчитывает экипировку; a1/j отображает полную карточку предмета; Shop/Items проверяют type, stackable и value; CharacterSheet/SheetBonus используют виртуальные WeaponStats и proc-поля; Player/NPC/UI используют определения для визуальных и экипировочных путей.
- **Ничего из Treluz не интегрировано.** Стабильная ForgeUpgradeData v3 не менялась. Сборка APK и runtime-тесты не выполнялись.
- Уточнён portable multiplayer snapshot: EkmpServerCombat сериализует CharacterSheet с базовыми item IDs, но переносит исходные upgraded IDs отдельно в metadata ekup по слотам. Reader ekup в клиентском Smali не найден, поэтому серверную обработку ещё нельзя считать подтверждённой.
- Следующий исследовательский этап: отдельно проверить save/load backpack и контейнеров, изучить серверную обработку ekup и составить матрицу всех 209 Rules.f(I) consumers по подсистемам. Не создавать Forge-патч до отдельного утверждения дизайна.


## Дополнение 2026-12-16 — клиентская сохранность Treluz items

- Завершён клиентский проход по backpack/equipment, lostBackpack/lostEquipment, recover, ground Loot, MapContainer, WorldContainer и JSON save/load.
- Подтверждено по Smali: encoded Treluz ID переносится как обычный integer; в просмотренных клиентских transfer/save/load путях нет преобразования к base ID.
- GDX Json сериализует private non-static/non-transient поля, поэтому private массивы `Items.itemList/stackUnits`, private `Loot.items` и private `GameData.worldContainers` входят в объектный граф сохранения.
- `Serializer.z()` сохраняет одновременно GameData и GameLevelData; `Serializer.G()` восстанавливает GameData и вызывает `GameLevelData.E(leveldata)`.
- Подтверждён отдельный lifecycle-риск игры: повторная `Player.N1()` заменяет прежние lost containers, потенциально теряя не восстановленный инвентарь.
- Серверный кооперативный код, `ekup` и серверные snapshots исключены из дальнейшего аудита по решению пользователя.
- Runtime APK round-trip не запускался. Патч не создавался; Forge core не менялся.
- Полный разбор: [TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md).


## Дополнение 2026-12-16 — клиентские transfer/trade paths Treluz

- Проверены выброс из рюкзака (`a1/f.L()`), перенос в Lootable (`a1/f.M()`), перестановка слотов (`Items.r()`) и торговая оценка (`a1/f.P()`).
- Drop и Lootable transfer используют исходный encoded ID; swap переносит itemList + stackUnits; base-ID conversion в этих путях не найден.
- Торговая оценка и категория stock используют `Rules.f(itemId)`, поэтому видят виртуальный Treluz Item и его повышенный value/type.
- Детали внесены в [TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md).


## Дополнение 2026-12-16 — Treluz NPC shops, rewards и scripted item paths

- NPC не имеет отдельного общего item inventory API в просмотренном классе; торговый запас вынесен в `Shop`, создаваемый из map-object/MonsterSpawn data.
- `Shop.i()` использует общий `Items.a()`, а категории и type проверяет через `Rules.f()`. Валидный encoded Treluz ID технически поддерживается; фактические shop data отсутствуют в исходном ZIP.
- DynamicQuest reward chain: `DynamicQuest.d()` → `Rules.k()` → `RewardTable.b()`. Последний игнорирует boolean `Items.a()`; при заполненном backpack item reward может быть потерян, а quest completion продолжается.
- Scripted item grants через `CharacterSheet.b(I)` безопаснее: при полном рюкзаке предмет выбрасывается в Loot, с warning. Plant harvest также проверяет результат добавления до расходования spawn.
- `MapContainer.F/G()` наполняют контейнеры quest target/loot table без проверки add result.
- Ground Loot merge имеет опасный порядок: перенос через `Items.a()` без проверки, затем безусловный destroy source pile. При суммарном overflow 20 слотов лишние предметы могут потеряться; Treluz non-stackable IDs увеличивают вероятность.
- Removal использует exact itemId; base ID не удаляет encoded Treluz variant.
- Полный разбор и ограничения источника: [TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md](TRELUZ_UPGRADE_FULL_AUDIT_2026-12-16.md).
- Co-op server scope исключён; патчей и runtime tests нет.


### Treluz scripted item actions (2026-12-16)

Client-only audit confirms `Player.A1(I)` resolves the picked item through `Rules.f()` before evaluating and executing `OnTake`. `GainItem/GainItems` use the safe `CharacterSheet.b(I)` grant helper; `LoseItem/LoseItems` use exact-ID `CharacterSheet.b0(I)`. Thus a script removing a base ID does not remove a Treluz encoded upgrade ID. `GainItems/LoseItems` use `itemId,count` data and loop count times. The inspected `OnUse` field is populated during Rules parsing, including an auto-generated `LoseItem` action for consumable item types; no direct client `OnUse.a()` callsite was found in the inspected Smali. Do not infer more without tracing a concrete item-use path. Forge guidance: target an individual `InstanceId`/ItemRecord for removal and use an owner-aware grant API; never auto-map a script base ID to an arbitrary upgraded instance. No Forge code changed; no APK runtime test.
