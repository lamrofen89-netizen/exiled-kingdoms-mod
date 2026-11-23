# Forge Grimoire Action Buttons Register Fix v1

Дата: 2026-11-23

## Контрольная база

Пользовательская объединённая база Smali:
- ZIP SHA-256: `fe1d9d5deecf36d62c85c80ea442edc94816315133479587d91d264a0a714b29`
- 4,966 ZIP entries; CRC passed.

## Симптом

При выборе предмета в режиме кузницы в карточке Hero Grimoire исчезали действия «Выбрать» и «Выбросить». Дефект воспроизводился независимо от типа выбранного предмета.

## Проверенная цепочка Forge

1. `ForgeWindow$Select.changed()` вызывает `ForgeSelectionBridge.beginSelection()`.
2. `beginSelection()` устанавливает `selecting=true`, скрывает ForgeWindow и открывает Hero Grimoire.
3. `GrimoireGearV5.showCard()` проверяет `ForgeSelectionBridge.isSelecting()` и при активном выборе создаёт кнопку `gear_forge_select`.
4. Общий helper `GrimoireGearV5.action()` добавляет сформированные кнопки в `cardActions`.

В этой цепочке ForgeWindow и ForgeSelectionBridge корректно запускали режим выбора. Проблема находилась в регистровом состоянии метода построения карточки.

## Точная причина

В `GrimoireGearV5.showCard()`:
- регистр `v1` сначала получает константу `1`;
- затем результат `selectedForgeLevel()` записывается в тот же `v1`;
- позже код сравнивает `selArea` с `v1`, предполагая, что там всё ещё находится константа `1`.

Фактически сравнение становилось `selArea == ForgeLevel`, а не `selArea == 1`.

Для обычного предмета с Forge Level `0` область рюкзака `1` не проходила проверку. Выполнение пропускало весь блок формирования действий рюкзака, поэтому исчезали сразу и «Выбрать», и «Выбросить». Это объясняет, почему симптом затрагивал разные типы предметов.

Изменение было внесено при подключении Forge Level к отображению характеристик в том же методе. Сами методы создания кнопок и обработчик входа в режим выбора не были причиной.

## Исправление

Перед чтением `selArea` восстановлена константа:

```smali
const/4 v1, 0x1
iget v5, p0, Lnet/fdgames/UI/Windows/GrimoireGearV5;->selArea:I
if-ne v5, v1, :cond_11
```

Изменён только файл:
- `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali`

Не изменялись:
- `ForgeWindow.smali` и его listeners;
- `ForgeSelectionBridge.smali`;
- ItemManager / ItemStatusManager;
- формулы и данные Forge Upgrade;
- отображение Armor/Damage.

## Патч

`Forge_Grimoire_ActionButtons_RegisterFix_v1.zip`

SHA-256:
`42c100f0ac5cc0117cd34430be1b2420358e3b6a078dbe3cbe95872b40ced201`

Архив содержит только изменённый Smali-файл и README.

## Проверки и ограничения

- Python static inspection: подтверждена перезапись `v1` результатом `selectedForgeLevel()` перед последующим сравнением `selArea`.
- В патче восстановлена константа непосредственно перед сравнением.
- `.locals 15` сохранено; новые регистры не добавлялись.
- ZIP CRC прошёл.
- Smali assembly, Apktool build, APK build и runtime/device test не выполнялись.

Проверка в игре обязательна: кнопки «Выбрать» и «Выбросить» должны вернуться для предмета с Forge Level 0 при выборе через кузницу, а обычный режим гримуара не должен измениться.
