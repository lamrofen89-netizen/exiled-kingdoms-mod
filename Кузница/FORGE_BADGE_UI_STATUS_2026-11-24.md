# Forge Upgrade UI — актуальный статус 2026-11-24

## Контрольная база

Пользовательский архив `smali.zip` от 2026-11-24:
- SHA-256: `ae471486af9348f15b370b38bc35374cf666322e6e726406c9ea29f215a3fc47`
- 4,971 ZIP entries
- ZIP CRC: passed

Проверка выполнена статическим анализом Smali через Python. Текущая база пользователя авторитетнее исторических baseline, указанных в документах от 23 ноября.

## Runtime-confirmed: badge на слотах

Пользователь подтвердил работу в игре:
- Hero Grimoire: backpack, equipment, quickbar — `+N` отображается красным.
- Companion Grimoire: backpack, equipment, quickbar — `+N` отображается красным.
- Companion Grimoire принят как рабочая реализация.

Companion UI использует новый `net/fdgames/UI/Windows/CompanionSlotText.smali`, который переносит формулы текстовой отрисовки из `GrimoireGearV5$GearSlot.draw` героя. Размер иконок/ячеек был выровнен отдельным патчем. Последний пользовательский вариант `smali_patched_files.zip` был собран и проверен в игре. Не возвращаться к старым патчам Companion Scale / Badge: они заменены принятой реализацией.

Hero slot badges используют:
- `GrimoireGearV5$GearSlot.drawForgeBadge()`;
- `ForgeBadgeResolver.getHeroLevel(Items, area, index, itemId)`;
- `ForgeBadgeRenderer.format(level)`.

Resolver проверяет фактический itemId и физический источник для bag, equipment и quickbar. UI index quickbar не используется как физический bag index.

## ForgeWindow

В текущей базе:
- файл: `smali/e/a/d/ForgeWindow.smali`;
- метод: `showSelected()V`;
- уровень читается через `ForgeSelectionBridge.getLevel()`;
- badgeLabel получает markup `[YELLOW]+N`.

Подготовлен локальный патч `Forge_Window_Red_Badge_v1_patch.zip`: меняется только markup `[YELLOW]+` на `[RED]+` в badgeLabel. Не меняются источник уровня, имя предмета, current/next upgrade labels или upgrade logic.

Статус: candidate patch, ожидает сборки и проверки пользователем. Не считать runtime-confirmed.

## Lootable / container

### Карточка предмета

Подтверждённый путь:
- `Le/a/d/e/h.l()V` получает уровень через `ForgeTooltipBridge.getLevel(character, lootable, mode, physicalIndex, itemId)`;
- `Le/a/d/e/t.a(II)V` передаёт уровень в `Le/a/d/e/s.setForgeLevel(level)`;
- заголовок использует `ForgeItemPresentation.getDisplayName(name, level)`;
- renderer `Le/a/d/e/s` применяет Forge Level к отображаемым Armor и Damage.

Это путь карточки/деталей, а не отдельный badge поверх иконки ячейки списка.

### Сетка ячеек Lootable

Renderer: `Le/a/d/e/r.smali`, наследник `Image`.
Его `draw(Batch, float)` рисует рамку, фон, иконку, штатный красный крест и счётчики количества/заряда. Отрисовки Forge `+N` в текущем draw нет.

Окно `Le/a/d/e/h` хранит текущий Lootable в статическом поле `M0`; массив `u0` содержит Actors `r` для содержимого Lootable. При refresh `h.l()` заполняет ячейки по индексу через `Lootable.getItem(index)`, а карточку выбранного предмета обновляет отдельным путём через ForgeTooltipBridge.

Для badge в grid необходимо сохранить пару `(Lootable owner, physical index)` для каждого Actor и перепроверять itemId перед чтением уровня. Одного itemId недостаточно: одинаковые itemId могут иметь разные InstanceId/Forge Level. Не добавлять badge по одному itemId и не менять общие массивы ItemManager без отдельного аудита.

Статус: отсутствие badge в grid подтверждено статически; реализация ещё не сделана.

## Следующие шаги

1. Собрать и проверить `Forge_Window_Red_Badge_v1_patch.zip`.
2. Отдельно спроектировать owner-aware привязку `Lootable + physical index + itemId` для `Le/a/d/e/r`, затем добавить overlay в grid.
3. Проверить карточку экипированного предмета героя отдельно от badge на ячейке: это разные UI пути.
4. Провести матрицу тестов: обычный предмет, улучшенный предмет, одинаковый itemId с разными InstanceId, refresh, перемещение, save/load.
5. После runtime подтверждения обновить этот статус и закрыть этап.

## Ограничения

- Не менять ItemManager, InstanceId lifecycle, ForgeUpgradeData или combat formulas ради UI.
- Не создавать InstanceId во время рендеринга.
- Не расширять Forge stat contract на HP/Mana/Resistances/Traits без отдельного решения.
- Все патчи — только изменённые/новые файлы плюс README.
- Не заявлять APK build/runtime test без фактической проверки.


## ForgeWindow color patch artifact

Prepared local candidate ZIP: `Forge_Window_Red_Badge_v1_patch.zip`.

- ZIP SHA-256: `9041e0dda3009f250f817662963cf488e23ccd80c24e7d7f486c2125f357000e`
- Contains only `smali/e/a/d/ForgeWindow.smali` and README.
- Exact code change: `[YELLOW]+` → `[RED]+` in `showSelected()V`.
- No register, `.locals`, method signature, source-level selection, or upgrade logic changes.
- ZIP CRC passed. Apktool build and runtime test not performed.
