# Forge Lootable Badge / ItemManager — аудит и патч 2026-11-24

## Статус

Подготовлен локальный кандидат патча `Forge_Lootable_Badge_ItemManager_patch_v1.zip`. Изменения выполнены на основании актуального пользовательского `smali.zip`, а не по старым GitHub baseline.

## Контрольная база

- `smali.zip` SHA-256: `ae471486af9348f15b370b38bc35374cf666322e6e726406c9ea29f215a3fc47`
- Patch ZIP SHA-256: `160b7c0662380063b48793d90237c04848f68a470ccfc89812c538c3afbbeb4d`

## Проверенный маршрут данных

В `Le/a/d/e/h.l()V` окно Lootable обновляет 20 физических ячеек. В момент обновления известны:
- сам `Lootable`;
- физический индекс ячейки 0..19;
- фактический `itemId`.

Для каждой ячейки вызывается существующий `ForgeTooltipBridge.getLevel(null, lootable, 4, index, itemId)`.

Ветка Lootable в `ForgeTooltipBridge`:
1. сверяет `Lootable.getItem(index)` с переданным `itemId`;
2. получает backing `Items` через `Lootable.h()`;
3. проверяет `Items.ItemsSlot.itemID`;
4. читает уровень через `ForgeUpgradeData.getLevel(items, index, itemId)`.

Затем `ItemStatusManager.getRecord()` вызывает `ItemOwnerRegistry.resolveOwner()`. Для зарегистрированной сумки спутника это разрешает уже существующий OwnerToken. Новый owner resolver, повторная привязка или отдельное хранилище не создаются. UI не создаёт InstanceId.

## Изменённые файлы патча

- `smali/e/a/d/e/h.smali` — точечный вызов получения уровня в цикле обновления Lootable slots.
- `smali/e/a/d/e/r.smali` — отдельное поле уровня, setter и вызов отрисовки после штатного рендера ячейки и quick-slot counter.
- `smali/net/fdgames/mod/ForgeLootableBadge.smali` — новый renderer жёлтого `+N`.

Уровень устанавливается при каждом обновлении, включая 0. Это предотвращает сохранение старого значка после замены или очистки ячейки.

## Важные ограничения

- Forge level отображается только если существующий ItemManager record уже доступен.
- Предметы, для которых `ForgeUpgradeData` возвращает 0, не получают badge.
- Штатные quantity/cooldown overlays не переписываются.
- Изменение не меняет формулы апгрейда, характеристики предмета или правила InstanceId.

## Проверки

Выполнены статические проверки Python: наличие используемых методов в исходной базе, баланс `.method/.end method`, проверка регистра вызова с `invoke-static/range`, сверка ZIP-пакета.

Не выполнялись Smali assembly, Apktool/DEX build, APK build и runtime/device test. Следовательно, это статически проверенный кандидат, а не подтверждённый в игре патч.

## Следующий шаг

Собрать APK с патчем и проверить:
1. улучшенный предмет в обычном ground loot;
2. улучшенный предмет в сумке спутника;
3. пустую ячейку и замену предмета на обычный;
4. предмет с тем же itemId, но другим InstanceId;
5. отсутствие наложения на количество и cooldown.
