# Кузница

Рабочая документация исследования кузницы и построения окон интерактивных объектов карты в Exiled Kingdoms.

## Состав

- [BASELINE_2026-11-22.md](BASELINE_2026-11-22.md) — зафиксированная актуальная база Smali и версия интерфейса кузницы.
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
