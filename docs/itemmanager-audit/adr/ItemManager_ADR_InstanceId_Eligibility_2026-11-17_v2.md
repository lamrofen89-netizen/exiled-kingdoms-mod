# ItemManager ADR — критерий необходимости InstanceId

**Дата решения:** 2026-11-17  
**Статус:** решение принято; реализация подготовлена в patch v1, установка и runtime-проверка ожидаются  
**Контрольный Smali:** `/mnt/data/smali.zip`  
**SHA-256:** `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`

## 1. Принятое правило

`InstanceId` требуется только предметам, которые одновременно:

1. известны текущему `Rules`;
2. не являются стакуемыми (`stackable == false`);
3. относятся к экипируемому снаряжению персонажа.

Само по себе `stackable == false` **не является достаточным основанием** для создания InstanceId.

`GENERAL`, `POTION`, `KEY`, `SCROLL` и прочие неэкипируемые категории не получают InstanceId, даже если игра не разрешает складывать такие предметы в стопку.

## 2. Подтверждение по текущему Smali

В `Item.smali` уже существует метод `public k()Z` (`Item.k()`), проверяющий тип предмета по enum `Item$ItemType`. Он возвращает `true` для следующих типов:

- `WEAPON`
- `SHIELD`
- `ARMOR_HEAD`
- `ARMOR_CHEST`
- `ARMOR_FEET`
- `ARMOR_LEGS`
- `ARMOR_ARMS`
- `RING`
- `BELT`
- `CLOAK`
- `NECKLACE`

Метод возвращает `false` для остальных типов, включая `GENERAL`, `POTION`, `WAND`, `KEY` и `SCROLL`.

`Item.k()` используется не только как изолированная проверка: в контрольном архиве найдены 12 invoke-call sites, в том числе в `GrimoireGearV5`, `GrimoireCompanionGearV5`, `GrimoireExchangeV5`, `CompanionItemDialog` и `CharacterWindow`. Это сильное подтверждение, что метод уже служит игровой проверкой экипируемой категории. При реализации всё равно сохранить проверку конкретных call sites и не подменять её догадкой по имени метода.

`ItemStatusManager` уже получает `Item` через `Rules.c(I) -> Item` в `isKnownItem(I)`. Текущий `shouldSkipInstanceId(I)` проверяет известность предмета, stackability и отдельный список исключений. Новое правило должно добавить/перенести проверку категории через `Item.k()Z`.

## 3. Новая формула допуска

Концептуально:

```text
shouldTrackInstanceId(itemId):
    item = Rules.getItem(itemId)

    if item == null:
        return false

    if item.stackable:
        return false

    if !item.isEquipment():
        return false

    return true
```

Для текущего Smali `item.isEquipment()` соответствует существующему `Item.k()Z`. Это схема правила, не готовый Smali-код и не утверждение о точной реализации будущего патча.

## 4. Следствия для известных предметов

| Предмет | Тип | Stackable | InstanceId по новому правилу |
|---|---|---:|---:|
| Green Card (2621) | `GENERAL` | нет | Нет |
| Black Shard (2600) | `GENERAL` | нет | Нет |
| Black Shard (2601) | `GENERAL` | нет | Нет |
| Ankh of Life (2613) | `GENERAL` | нет | Нет |
| Обычное нестакаемое оружие | `WEAPON` | нет | Да |
| Нестакаяемая броня | `ARMOR_*` | нет | Да |
| Нестакаяемое кольцо/пояс/амулет/плащ | соответствующий equipment type | нет | Да |
| Любой стакуемый предмет | любая категория | да | Нет |

Для Green Card, Black Shard и Ankh индивидуальная идентичность не нужна. Это не специальные исключения по itemId: они автоматически исключаются по категории `GENERAL`.

## 5. Влияние на ItemManager

Проверка должна быть централизована в `ItemStatusManager.shouldSkipInstanceId()` либо в едином вызываемом им helper. Нельзя реализовывать разные критерии в `GainItem`, Ground Loot, контейнерах, companion transfer или persistence.

Все границы должны использовать один критерий:
- создание и чтение ItemRecord;
- capture persistence;
- restore persistence;
- reward/grant bridges;
- контейнерные и ground-loot seed/transfer bridges.

Существующий `isIdentityExcluded()` со списком Black Shard/Ankh становится функционально избыточным после внедрения категории `Item.k()`. Не удалять его до проверки всех call sites и миграционного поведения; удаление специальных ID — отдельная часть реализации/cleanup, а не обязательное условие первого безопасного патча.

`ItemRecord` и `InstanceId` остаются предназначенными для индивидуального состояния экипировки. Не превращать ItemManager в учётчик всех нестакаемых предметов.

## 6. Persistence и старые записи

Нужно сохранить единый фильтр при capture и restore. Старые или некорректные сохранения могут содержать ItemRecord для предмета, который по новой модели не имеет права на InstanceId. Такие записи не должны импортироваться и не должны повторно экспортироваться.

Нужно отдельно проверить, что `getRecord()` очищает устаревшую запись неэкипируемого предмета в соответствующем owner/slot, не затрагивая физический предмет. Никаких физических удалений предметов из рюкзака или контейнера делать нельзя.

## 7. Тест-план перед включением

1. Non-stackable `WEAPON`: InstanceId создаётся.
2. Non-stackable `SHIELD` и каждый используемый `ARMOR_*`: InstanceId создаётся.
3. Non-stackable `RING`, `BELT`, `CLOAK`, `NECKLACE`: InstanceId создаётся.
4. Non-stackable `GENERAL`: InstanceId не создаётся.
5. Non-stackable `WAND`, `KEY`, `POTION`, `SCROLL`: InstanceId не создаётся.
6. Stackable item: InstanceId не создаётся независимо от типа.
7. Повторные перемещения экипировки сохраняют тот же InstanceId.
8. Persistence capture/restore не сохраняет и не восстанавливает записи для неэкипируемых категорий.
9. Старые сохранения с ошибочными GENERAL ItemRecords очищаются из metadata без потери физического предмета.
10. GainItem и контейнерные/ground-loot сценарии не обходят центральный критерий.

## 8. Статус реализации

- Решение принято пользователем 2026-11-17.
- Реализация подготовлена в `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip`.
- Патч не установлен; APK assembly и runtime tests не выполнялись.
- Патч меняет только `ItemStatusManager.smali` и `ItemManagerPhysicalAudit.smali`.
- Отдельный ранее подготовленный `ItemManager_LoadLifecycle_F005_F012_F019_patch_v1.zip` пользователь пока не устанавливает. Его Green Card registration portion противоречит этому ADR и не должна применяться. F-005/F-012 оцениваются независимо.
- Следующий шаг: собрать APK с новым eligibility patch и выполнить acceptance suite из §10.


---

## 9. Реализованная Smali-форма правила (patch prepared)

В контрольном Smali добавлен `ItemStatusManager.isEquipmentItem(I)Z`:

```smali
invoke-static {p0}, Lnet/fdgames/Rules/Rules;->c(I)Lnet/fdgames/Rules/Item;
move-result-object v0
if-eqz v0, :not_equipment_item
invoke-virtual {v0}, Lnet/fdgames/Rules/Item;->k()Z
move-result v0
return v0
```

`shouldSkipInstanceId(I)` теперь:

1. вызывает `isEquipmentItem(I)`;
2. если item неизвестен или неэкипируем, возвращает skip;
3. проверяет `isStackableItem(I)`;
4. если stackable, возвращает skip;
5. только non-stackable equipment допускается к InstanceId.

Проверка категории выполняется первой, поэтому для неизвестного itemId не вызывается stackability lookup.

`ItemManagerPersistence.capture()` и `restore()` уже используют `shouldSkipInstanceId()`. Отдельные persistence edits не потребовались.

`ItemManagerPhysicalAudit` обновлён: вместо старого `IDENTITY_EXCLUDED_NO_RECORD` для неэкипируемых предметов выводится `NON_EQUIPMENT_NO_RECORD`.

### Patch details

- File: `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip`
- SHA-256: `9f7e52bfaa65f8e2fa796655aa920f0b0cd63a2609f3e47ada925f5482423c55`
- ZIP entries: 2 Smali files
- ZIP integrity: passed
- Baseline Smali SHA-256: `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`

`isIdentityExcluded(I)Z` оставлен как legacy helper, но больше не используется новым predicate или Physical Audit. Не удалять его до повторной проверки callsites на фактическом контрольном архиве и runtime acceptance.

**Boundary:** это статически проверенный patch. Успешная сборка APK и работа в игре не подтверждены.