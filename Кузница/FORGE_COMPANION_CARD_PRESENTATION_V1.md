# Forge Companion Card Presentation v1 — 2026-11-23

## Статус

Подготовлен кандидат патча `Forge_Companion_Card_Presentation_v1.zip`.

Контрольная база: пользовательский `smali.zip`, SHA-256:
`a8ebb945ee843e5f9bd3326cb942c2f11c7bc6c4b7b7dccd0f2630e7a8806b72`.

Патч содержит:
- новый/повторно включённый `ForgeItemPresentation.smali`;
- изменённый `GrimoireCompanionGearV5.smali`;
- изменённый `GrimoireGearV5.smali`;
- README.

## Подключение Companion Grimoire

В `GrimoireCompanionGearV5.buildSelectedCard()V` добавлено read-only получение Forge Level после проверки актуальности выбранного itemId:

- selected bag item: companion `Items` + физический bag index + itemId → `ForgeItemPresentation.getLevelFromItems`;
- selected equipment item: companion `CharacterInventory` + canonical slot (UI index + 100) + itemId → `ForgeItemPresentation.getLevelFromInventory`.

Полученный level сохраняется в локальном регистре карточки и используется при построении отображения.

### Изменения карточки

- Заголовок предмета получает суффикс ` +N` через `ForgeItemPresentation.getDisplayName`.
- `weaponLine` принимает Forge Level и прибавляет его к отображаемым `WeaponStats.minDamage` и `maxDamage`.
- В `GrimoireGearV5.bonusLinesFor` добавлен параметр Forge Level. Для Companion call path он применяется к Armor и существующему положительному DamageBonus.
- HP, Mana, resistances и traits не изменяются.
- `Rules.Item` и `WeaponStats` не мутируются.
- UI не создаёт и не изменяет ItemManager records.

## Совместимость вызовов

В исследованном архиве единственный call site `GrimoireGearV5.bonusLinesFor(..., Rules.Item)` находился в Companion Grimoire. Он заменён вызовом нового descriptor с дополнительным int Forge Level. Старый descriptor после изменения не используется в этом архиве.

`weaponLine(Rules.Item)` имел единственный call site в `buildSelectedCard()`; он заменён новым вариантом `weaponLine(Rules.Item, int)`.

## Статические проверки

Выполнено Python:
- контрольная сумма исходного архива;
- проверка методов и owner binding;
- проверка маршрута bag/equipment → adapter;
- проверка canonical equipment slot mapping;
- проверка v-register bounds в изменённых методах;
- проверка обычных labels в изменённых методах;
- ZIP CRC.

Patch ZIP SHA-256:
`0b92674bbcb9459b7012f2ca650cb466e35dc97d856b90269084c3002ca7ab5d`.

## Не выполнено

- Smali assembly / DEX build;
- Apktool / APK build;
- runtime тест на устройстве;
- визуальная проверка карточек;
- подтверждение формул на живом игровом экземпляре.

Статус: статически проверенный кандидат, не runtime-verified.

## Следующий этап

После сборки и проверки Companion Grimoire:
1. подключить Forge Level к Hero Armor display;
2. расширить Hero resolver на equipment slots;
3. добавить `+N` в заголовок Lootable/container details, сохранив существующий Forge stat path.


## Runtime acceptance update — 2026-11-24

Пользователь подтвердил в игре работу Companion Grimoire. Финальный принятый вариант использует новый `net/fdgames/UI/Windows/CompanionSlotText.smali`, повторяющий формулы `GrimoireGearV5$GearSlot.draw` героя для количества и `+N`. Пользователь также подтвердил красные `+N` в Hero Grimoire и Companion Grimoire: backpack, equipment и quickbar.

Этот документ описывал статически проверенный кандидат от 23 ноября и его ограничения. Runtime status обновлён; см. [FORGE_BADGE_UI_STATUS_2026-11-24.md](FORGE_BADGE_UI_STATUS_2026-11-24.md). Не накладывать старый Companion patch поверх принятого варианта.
