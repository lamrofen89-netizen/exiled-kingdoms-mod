# Аудит отображения кузнечных улучшений в карточках предметов — 2026-11-23

## Назначение и область

Этот документ фиксирует продолжение аудита Forge UI: как уровень кузницы из ItemManager попадает в карточки предметов Hero Grimoire, Companion Grimoire и Lootable/container details.

Цель — не менять игровую модель предмета и не дублировать хранилище улучшений, а обеспечить единое отображение уже существующего индивидуального статуса `FORGE_UPGRADE_LEVEL`.

Визуальные примеры, приложенные пользователем 2026-11-23, показывают:
- у предмета в карточке должно отображаться название с суффиксом `+N`;
- у оружия должен отображаться улучшенный диапазон урона;
- у брони должна отображаться улучшенная броня;
- бонусы HP/сопротивлений в текущем дизайне остаются исходными, пока контракт кузницы не расширен;
- карточки героя и спутника должны показывать одинаковые значения для одного и того же улучшенного экземпляра.

## Контрольная база Smali

Проверен загруженный в беседу архив `smali.zip`:

- SHA-256: `a8ebb945ee843e5f9bd3326cb942c2f11c7bc6c4b7b7dccd0f2630e7a8806b72`
- 4,965 ZIP entries
- 4,748 Smali files
- ZIP CRC: passed

Эта контрольная сумма относится к архиву, загруженному пользователем в текущую рабочую сессию 2026-11-23. Она отличается от более ранних baseline, записанных в предыдущих аудитах. Все выводы ниже привязаны именно к указанному архиву, а не автоматически к GitHub baseline.

Проверка выполнена статическим чтением Smali через Python. Исходники не изменялись. Smali assembly, APK build и runtime test не выполнялись.

## Краткий вывод

Обнаружены три самостоятельных пути построения карточек:

1. Hero Grimoire: `GrimoireGearV5`.
2. Companion Grimoire: `GrimoireCompanionGearV5`.
3. Общая подробная карточка Lootable/container: `Le/a/d/e/t` + `Le/a/d/e/s`, вызываемая из `Le/a/d/e/h`.

Интеграция Forge Level в них неодинакова. Hero Grimoire уже частично показывает Forge Level для названия и weapon min/max damage, но не применяет его к Armor и имеет ограничение выбора backpack-only. Companion Grimoire использует отдельный рендерер и пока не применяет Forge Level к названию, Armor и weapon min/max. Общая Lootable/container карточка уже получает Forge Level и применяет его к отображаемым Armor/Damage, но её заголовок пока не получает суффикс `+N`.

Поэтому нельзя считать `Le/a/d/e/t` единственной общей карточкой для всех окон. Hero и Companion Grimoire имеют собственные пути.

## 1. Hero Grimoire

Файл: `GrimoireGearV5.smali`.

### 1.1. Карточка предмета

Основная точка построения карточки — `showCard()V`.

В текущем архиве уже присутствуют:
- вызов `selectedForgeLevel()`;
- добавление `+N` к названию предмета;
- прибавление Forge Level к `WeaponStats.minDamage`;
- прибавление Forge Level к `WeaponStats.maxDamage`.

Следовательно, для Hero Grimoire отображение названия и диапазона урона оружия уже частично реализовано. Не переписывать эту часть без необходимости.

### 1.2. Armor и остальные строки бонусов

Общий метод:
`bonusLinesFor(Table, GrimoireArtV5, float, Rules.Item)`.

Он формирует строки бонусов предмета, включая:
- damage bonus;
- traits;
- armor;
- HP;
- Mana;
- resistances.

Метод получает `Rules.Item`, но не получает Forge Level, owner или canonical slot. Строка Armor поэтому формируется из базового `Rules.Item.armorBonus` без кузнечной прибавки.

Это соответствует пользовательскому примеру: нагрудник имеет Forge Level +3, но карточка показывает исходные +4 брони.

Не следует добавлять Forge Level ко всем строкам бонусов автоматически. Текущий согласованный контракт Forge — Armor и Damage. HP/Mana/resistance/traits не расширять без отдельного решения по дизайну.

### 1.3. Ограничение selectedForgeLevel()

Текущая проверка `selectedForgeLevel()` ограничена:
- `selArea == 1`;
- `selIndex` в диапазоне 0..19;
- предметом в backpack.

Из этого следует, что выбранный предмет из equipment slot не покрывается данным методом. Для экипированных предметов нужно использовать фактический owner и canonical equipment slot, а не UI index и не предполагать, что backpack index равен canonical slot.

## 2. Companion Grimoire

Файл: `GrimoireCompanionGearV5.smali`.

Companion Grimoire использует отдельную реализацию карточки и не вызывает Hero `GrimoireGearV5.showCard()` как общий рендерер.

### 2.1. Найденные методы отображения

- `weaponLine(Rules.Item)` формирует строку оружия.
- `GrimoireGearV5.bonusLinesFor(...)` используется для общих бонусных строк.

В текущем архиве:
- название предмета не получает суффикс `+N`;
- `weaponLine(Rules.Item)` читает базовые `WeaponStats.minDamage/maxDamage`;
- общая строка Armor использует `bonusLinesFor`, не имеющий параметра Forge Level.

Таким образом, Companion Grimoire пока не отображает Forge Level в названии, Armor и диапазоне урона оружия.

### 2.2. Owner binding и canonical equipment slots

В `GrimoireCompanionGearV5.buildSlots()` экипировка спутника связывается через:

`ItemOwnerRegistry.bindItems(inventory, "COMPANION", spawn_id)`.

В `buildBag()` рюкзак спутника связывается аналогичным образом.

Наличие этих owner bindings означает, что для карточки можно читать уровень через существующий ItemManager, используя реальный объект `Items`, физический слот и проверенный itemId. Новая система владельцев для Companion Grimoire не нужна.

Проверенное соответствие equipment UI index → canonical slot:

| UI index | Equipment slot | Canonical slot |
|---:|---|---:|
| 0 | Main hand | 100 |
| 1 | Off hand | 101 |
| 2 | Head | 102 |
| 3 | Body | 103 |
| 4 | Hands | 104 |
| 5 | Legs | 105 |
| 6 | Feet | 106 |
| 7 | Cloak | 107 |
| 8 | Belt | 108 |
| 9 | Necklace | 109 |
| 10 | Ring | 110 |
| 11 | Ring 2 | 111 |

Метод `readSlot(CharacterInventory, index)` реализует это соответствие. При интеграции нужно пользоваться этим подтверждённым mapping и перепроверять фактический itemId в physical slot перед чтением статуса.

## 3. Общая карточка Lootable / containers

Файлы:
- `Le/a/d/e/h.smali`
- `Le/a/d/e/t.smali`
- `Le/a/d/e/s.smali`

### 3.1. Caller и передача Forge Level

В `Le/a/d/e/h.l()V` выбранный itemId получается через `v()I`. Карточка обновляется через поле `m: Le/a/d/e/t;`.

Путь вызывает:
- `ForgeTooltipBridge.getLevel(character, lootable, mode, index, itemId)`;
- затем `t.a(itemId, level)`.

Метод `t.a(II)V` передаёт уровень в `s.setForgeLevel(level)`, после чего обновляет заголовок и таблицу характеристик.

### 3.2. Отображение характеристик

`s.a(I)V` уже применяет Forge Level к отображаемым:
- Armor;
- DamageBonus;
- WeaponStats.minDamage;
- WeaponStats.maxDamage.

Для этой карточки передача Forge Level в таблицу характеристик уже реализована.

### 3.3. Отсутствующий суффикс в названии

`t.a(II)V` устанавливает название через `Rules.d(itemId)`. Forge Level при этом не добавляется к заголовку. Это отдельный недостающий элемент отображения.

### 3.4. Старый overload

`t.a(I)V` делегирует в overload с уровнем 0. Проверка вызовов показала, что из `h.l()` он напрямую не вызывается; обнаруженные вызовы идут из трёх listeners дополнительных информационных окон.

Поэтому пока нет подтверждения, что этот overload сбрасывает Forge Level при обычном обновлении карточки. Не считать это установленной причиной UI-дефекта. При последующих изменениях сохранять различие между вызовом с подтверждённым уровнем и legacy-вызовом с уровнем 0.

## 4. Что не следует смешивать

- `Le/a/d/e/t` не является единственным renderer для Hero и Companion Grimoire.
- Hero Grimoire уже имеет частичную Forge-интеграцию; не дублировать её.
- Companion Grimoire имеет отдельный путь; исправление только Hero renderer не исправит спутника.
- ItemManager owner binding уже существует для Companion bag/equipment и известных Loot/container путей. Не создавать новые owner types ради отображения.
- UI не должен создавать InstanceId или менять ItemRecord при открытии/обновлении карточки.
- Не изменять общие `Rules.Item` и `WeaponStats` ради визуального отображения.
- Не добавлять HP/Mana/Resistance/Traits к Forge Level без явного расширения согласованного Forge stat contract.

## 5. Рекомендуемая архитектура

Рекомендуется создать единый read-only адаптер, например:

`net/fdgames/mod/ForgeItemPresentation.smali`.

Это проектное предложение, не существующий класс текущей базы.

Назначение:
- получить Forge Level для проверенного owner + physical slot + itemId;
- вернуть отображаемое название;
- вернуть отображаемую Armor;
- вернуть отображаемые min/max Damage;
- вернуть отображаемый DamageBonus, если применим.

Предлагаемый контракт на уровне дизайна:
- `getLevel(owner, slot, itemId)`;
- `getDisplayName(itemId, level)`;
- `getArmor(itemId, level)`;
- `getMinDamage(itemId, level)`;
- `getMaxDamage(itemId, level)`;
- `getDamageBonus(itemId, level)`.

Сигнатуры, типы owner и точные descriptor'ы должны быть определены только после повторной проверки существующих API в текущем Smali. Не считать приведённые имена готовыми сигнатурами.

Адаптер не хранит уровни и не создаёт InstanceId. Источник истины — существующие `ForgeUpgradeData` / ItemManager. При несовпадении `Items.d(slot)` с ожидаемым itemId или отсутствии зарегистрированного owner безопасно возвращать level 0 и показывать базовые значения.

UI-классы остаются ответственными за layout:
- Hero: `GrimoireGearV5`;
- Companion: `GrimoireCompanionGearV5`;
- Lootable/container: `Le/a/d/e/t` и `Le/a/d/e/s`.

## 6. Матрица состояния

| UI surface | Name +N | Armor + level | Weapon min/max + level | Состояние |
|---|---|---|---|---|
| Hero Grimoire backpack | Да, в текущем пути | Нет | Да | Частично подключено |
| Hero Grimoire equipped item | Не подтверждено текущим `selectedForgeLevel()` | Нет | Не гарантировано | Нужна поддержка canonical slots |
| Companion Grimoire backpack | Нет | Нет | Нет | Не подключено |
| Companion Grimoire equipment | Нет | Нет | Нет | Не подключено |
| Lootable/container details | Нет | Да | Да | Характеристики подключены, заголовок нет |

Эта таблица отражает статический анализ текущего архива. Она не является runtime-матрицей тестирования.

## 7. План реализации

1. Повторно сверить точные методы и сигнатуры owner/slot/itemId в текущем Smali перед написанием кода.
2. Создать read-only `ForgeItemPresentation`, переиспользующий существующий `ForgeUpgradeData`.
3. Исправить Armor в Hero Grimoire, не ломая существующие name/damage hooks.
4. Подключить name, Armor и weapon min/max в Companion Grimoire.
5. Расширить Hero selection resolver на реальные canonical equipment slots.
6. Добавить `+N` в заголовок `Le/a/d/e/t`, сохранив уже работающую передачу уровня в `s`.
7. Проверить обычные предметы с level 0, улучшенные предметы, одинаковые itemId с разными InstanceId, backpack/equipment, Companion, Ground Loot и containers.
8. После статической проверки подготовить patch ZIP только с новыми/изменёнными Smali-файлами и README.

## 8. Проверки и ограничения

Выполнено:
- проверка SHA-256 и CRC загруженного архива;
- статическая проверка трёх независимых UI paths;
- проверка существующей Hero name/damage интеграции;
- проверка Companion owner binding и equipment slot mapping;
- проверка передачи Forge Level в Lootable/container details.

Не выполнено:
- Smali assembly;
- Apktool build;
- установка APK;
- runtime тесты на устройстве;
- проверка всех UI режимов на живой игре.

Никаких source Smali изменений в рамках этого аудита не сделано.

## 9. Ключевое правило продолжения

Следующую работу начинать с этого документа и актуального пользовательского `smali.zip`. Не повторять аудит ItemManager, ground-loot ownership или уже работающих combat hooks без нового конкретного дефекта. Сначала реализовать единый read-only presentation adapter и закрыть перечисленные пробелы трёх UI paths.


## Актуализация 2026-11-24

Статическая матрица из этого аудита больше не отражает текущий runtime status для слотов Hero/Companion Grimoire. Пользователь подтвердил в игре красные `+N` в backpack, equipment и quickbar обоих гримуаров. Companion карточный путь и отрисовка слотов были обновлены после baseline 2026-11-23.

Актуальное состояние окон, подтверждённые и незавершённые пути, а также точная контрольная сумма нового Smali зафиксированы в [FORGE_BADGE_UI_STATUS_2026-11-24.md](FORGE_BADGE_UI_STATUS_2026-11-24.md). Не использовать таблицу раздела 6 как текущий статус без этой поправки.
