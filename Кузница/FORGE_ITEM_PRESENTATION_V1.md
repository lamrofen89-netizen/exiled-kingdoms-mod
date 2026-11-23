# ForgeItemPresentation v1 — 2026-11-23

## Статус

Подготовлен первый изолированный helper-класс:

`smali/net/fdgames/mod/ForgeItemPresentation.smali`

Патч: `Forge_Item_Presentation_v1.zip`.

Контрольная база: пользовательский `smali.zip`, SHA-256:
`a8ebb945ee843e5f9bd3326cb942c2f11c7bc6c4b7b7dccd0f2630e7a8806b72`.

## Методы helper

### `getLevelFromItems(Items, slot, itemId)`

1. Проверяет owner не null и положительный itemId.
2. Сверяет фактический предмет через `Items.d(slot)`.
3. Только при совпадении вызывает `ForgeUpgradeData.getLevel(owner, slot, itemId)`.

Подходит для Hero backpack, Companion bag и Items-backed Loot/container при условии, что соответствующий owner уже зарегистрирован.

### `getLevelFromInventory(CharacterInventory, canonicalSlot, itemId)`

Проверяет физическое поле экипировки по canonical slot 100..111:
- 100 mainhand
- 101 offhand
- 102 head
- 103 body
- 104 hands
- 105 legs
- 106 feet
- 107 cloak
- 108 belt
- 109 necklace
- 110 ring
- 111 ring2

Только после совпадения фактического itemId вызывает существующий `ForgeUpgradeData.getLevel`.

### `getDisplayName(String, level)`

Добавляет суффикс ` +N` только при положительном уровне.

### `addLevel(value, level)`

Возвращает presentation-only сумму. Решение о том, к какому именно параметру применять прибавку, остаётся у UI caller.

## Границы v1

Это инфраструктурный helper, а не завершённое UI-подключение.

В v1 намеренно не изменены:
- `GrimoireGearV5`;
- `GrimoireCompanionGearV5`;
- `Le/a/d/e/t` / `s`;
- ItemManager / ItemStatusManager;
- Rules.Item / WeaponStats;
- игровые расчёты характеристик.

Причина: сначала зафиксирован общий безопасный API с проверкой фактического содержимого слота. Следующий этап — подключать его к карточкам точечно, не ломая уже работающие Hero name/damage hooks и Lootable stat path.

## Статические проверки

Выполнено Python:
- наличие `Items.d(I)I`;
- наличие `ForgeUpgradeData.getLevel(Object,int,int)`;
- наличие всех 12 полей CharacterInventory;
- проверка локальных v-регистров относительно `.locals`;
- проверка уникальности labels внутри методов;
- ZIP CRC.

ZIP содержит только новый Smali-класс и README.

Не выполнялись:
- Smali assembler;
- Apktool / DEX build;
- APK build;
- runtime тест на устройстве.

Следующий шаг: подключить helper к Companion Grimoire selection/card path, затем добавить Forge Level в общий bonus renderer через совместимый overload, не меняя legacy вызовы.
