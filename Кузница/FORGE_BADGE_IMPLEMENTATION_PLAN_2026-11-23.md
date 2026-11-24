# Forge Badge UI — план реализации 2026-11-23

## Статус

Архитектура согласована пользователем. Реализация ещё не внесена в Smali; этот документ фиксирует границы и проверенные исходные точки перед патчем.

## Контрольная база

Проверен текущий пользовательский `smali.zip`:

- SHA-256: `0889618d2715e7fa02a12610b7cfb22760829907e02d9abd40ec761b86059fe4`
- 4,966 ZIP entries
- 4,749 Smali files
- ZIP CRC: passed

Все последующие изменения должны быть построены именно поверх этой базы, если пользователь не загрузит более новый архив.

## Принятая архитектура

Использовать два новых класса и точечные вызовы из UI:

1. `net/fdgames/mod/ForgeBadgeResolver.smali`
   - read-only разрешение источника предмета;
   - проверка фактического itemId в физическом слоте;
   - получение Forge Level через существующие API;
   - никаких новых хранилищ, InstanceId creation или owner binding.

2. `net/fdgames/mod/ForgeBadgeRenderer.smali`
   - единый визуальный контракт жёлтого `+N`;
   - только UI-отрисовка;
   - без чтения/записи ItemManager и без изменения характеристик.

Важно: `ForgeItemPresentation.smali` уже существует в контрольной базе. Не создавать его копию и не дублировать его методы. Resolver должен переиспользовать его проверенные операции `getLevelFromItems` и `getLevelFromInventory`, где это соответствует фактическому источнику.

## Проверенные точки

### Hero Grimoire

Файл: `GrimoireGearV5$GearSlot.smali`.

- Конструктор `<init>(GrimoireGearV5, area, index)` сохраняет area и index.
- Значения area: 1 — backpack, 2 — worn/equipment, 3 — quickbar.
- Текущий `drawForgeBadge(Batch)` пропускает всё, кроме area=1.
- Текущий `GrimoireGearV5.forgeLevelAt(area,index)` также обслуживает только area=1 и индексы 0..19.

Следовательно, текущий значок рюкзака нужно сохранить, а экипировку и quickbar подключать через resolver с фактическим owner/physical slot. Нельзя трактовать UI index quickbar как индекс предмета в рюкзаке.

### Companion Grimoire

Файл: `GrimoireCompanionGearV5.smali`, источник quickbar — `CompanionQuickbarHooks.smali`.

- Companion quickbar имеет пять ячеек.
- Привязка хранит физический источник: 0..19 — bag slot; 100..111 — equipment canonical slot; -1 — пусто.
- `CompanionQuickbarHooks.getItemId(index)` уже разрешает предмет по этой привязке и проверяет допустимость предмета.
- Для bag использовать существующий `ForgeItemPresentation.getLevelFromItems`.
- Для equipment использовать существующий `ForgeItemPresentation.getLevelFromInventory` с canonical slot и совпадающим itemId.

В `makeSlot`, `buildBag` и `buildQuickbar` есть отдельные Table/Image пути. Значок добавлять как overlay, не ломая текущие listeners, drag/drop, cooldown и count actors.

### Loot/container card

Файл: `Le/a/d/e/t.smali`, метод `a(II)V`.

- p1 — itemId, p2 — уже разрешённый Forge Level.
- Характеристики получают p2 через `s.setForgeLevel(I)`.
- Заголовок пока формируется через `Rules.d(itemId)` без суффикса.

Для заголовка использовать существующий `ForgeItemPresentation.getDisplayName(String, level)`. Не менять передачу уровня в таблицу характеристик.

## Границы патча

- Не менять ItemManager, ItemStatusManager, ForgeUpgradeData и формулы апгрейда.
- Не создавать InstanceId при рендеринге.
- Не использовать UI index вместо физического слота.
- При несовпадении itemId возвращать level 0 и не рисовать badge.
- Не трогать уже работающую отрисовку рюкзака героя без необходимости.
- Не менять HP/Mana/Resistance/Traits: scope кузницы остаётся Armor и Damage.
- ZIP должен содержать только новые и изменённые Smali-файлы плюс README.

## Порядок реализации

1. Реализовать Resolver и Renderer с проверенными дескрипторами.
2. Подключить Hero equipment и Hero quickbar.
3. Подключить Companion bag/equipment/quickbar.
4. Добавить `+N` в заголовок Loot/container card.
5. Python static validation: локальные регистры, метки, сигнатуры вызовов, контроль дублей, ZIP CRC.
6. Отдельно зафиксировать, что assembler, APK build и runtime test не выполнялись, если они фактически не выполнены.

## Проверки на устройстве после установки

- улучшенный предмет +N и обычный предмет без значка;
- экипировка героя: все canonical slots;
- quickbar героя: предмет из bag и предмет из equipment;
- Companion bag, equipment и quickbar с обоими типами источников;
- перестановка предметов и обновление UI;
- одинаковые itemId у разных экземпляров с разными Forge Level;
- Loot/container заголовок и характеристики;
- отсутствие дублирования count/cooldown overlays и регрессий drag/drop.


## Реализация v1 — 2026-11-23

Подготовлен локальный patch ZIP `Forge_Badge_UI_v1_Hero_Loot.zip`.

Включено:
- новый `ForgeBadgeResolver.smali`;
- новый `ForgeBadgeRenderer.smali`;
- точечный вызов в `GrimoireGearV5$GearSlot.drawForgeBadge()`;
- read-only accessor в `GrimoireGearV5` для уже существующего backpack resolver;
- суффикс `+N` в заголовке `Le/a/d/e/t.a(II)`.

Hero resolver различает backpack, equipment и quickbar, использует реальные Player origin/source index/itemId и проверяет фактический itemId через `ForgeItemPresentation`. Loot title использует уже переданный Forge Level, таблица характеристик не меняется.

**Ограничение v1:** Companion Grimoire и Companion Quickbar badges ещё не включены. Для них требуется отдельная интеграция в Table/Image overlay. Не считать весь согласованный UI scope завершённым.

Python static checks пройдены для новых и изменённых методов: local register bounds, новые labels, сигнатуры вызовов и ZIP CRC. Smali assembler, Apktool/DEX build, APK build и runtime/device test не выполнялись.


## Актуализация 2026-11-24

Этот документ является историческим планом реализации v1. Текущий фактический статус см. в [FORGE_BADGE_UI_STATUS_2026-11-24.md](FORGE_BADGE_UI_STATUS_2026-11-24.md).

Пользователь подтвердил в игре красные `+N` на ячейках Hero Grimoire и Companion Grimoire во всех трёх зонах: backpack, equipment, quickbar. Companion Grimoire теперь использует `CompanionSlotText` с формулами текстовой отрисовки героя; старое утверждение, что Companion badges не подключены, устарело.

В актуальном Smali `ForgeWindow.showSelected()` всё ещё использует жёлтый `[YELLOW]+N`. Подготовлен отдельный candidate patch для замены только цвета на красный; runtime-подтверждения пока нет.

Lootable/container details card уже получает Forge Level и показывает суффикс в заголовке/характеристиках. Отдельного `+N` на иконках grid renderer `Le/a/d/e/r.draw()` пока нет. Для реализации требуется owner + physical index + itemId, а не поиск по itemId.


## Lootable grid badge update — 2026-11-24

Статический аудит и кандидат патча для `+N` на ячейках Lootable grid добавлены в [FORGE_LOOTABLE_BADGE_ITEMMANAGER_AUDIT_2026-11-24.md](FORGE_LOOTABLE_BADGE_ITEMMANAGER_AUDIT_2026-11-24.md). Использована актуальная пользовательская Smali-база SHA-256 `ae471486af9348f15b370b38bc35374cf666322e6e726406c9ea29f215a3fc47`. Патч статически проверен, но ещё не собран и не проверен в игре. Старый статус «badge на Lootable grid отсутствует» заменён статусом «кандидат реализации подготовлен, runtime verification ожидает».
