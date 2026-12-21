# Preliminary Migration Matrix
**Дата:** 2026-12-21
**Статус:** предварительная инвентаризация имён классов; не аудит совместимости методов/полей.

## Источники
- Java reference: EK_1.3.1210_Java_sources.zip — 2 917 Java-файлов; ZIP CRC OK.
- Target integration source: EK ENB 3.0_src.zip — 4 879 Smali-файлов; ZIP CRC OK.

## Результат Python-инвентаризации
Сопоставление выполнено по полным именам классов (Java package + top-level class против Smali .class descriptor):

| Метрика | Результат |
|---|---:|
| Java-файлов в архиве | 2 917 |
| Распознанных top-level Java-классов | 2 901 |
| Smali class descriptors | 4 879 |
| Совпадающих полных имён классов | 2 648 |
| Java-классов без точного имени в Smali | 253 |
| Smali-классов без точного имени в Java | 2 231 |

16 Java-файлов не дали top-level declaration по использованному простому парсеру. Внутренние/анонимные классы не являются полностью сопоставимыми единицами в этой первой метрике. Поэтому цифры показывают только пересечение имён, а не процент совместимого кода.

## Важное наблюдение
Несколько ключевых игровых классов имеют совпадающие полные имена в обоих архивах:

| Класс | Java reference | Smali target |
|---|---|---|
| net.fdgames.Rules.WeaponStats | есть | есть |
| net.fdgames.Rules.Item | есть | есть |
| net.fdgames.GameEntities.CharacterSheet.CharacterInventory | есть | есть |
| net.fdgames.GameEntities.CharacterSheet.CharacterSheet | есть | есть |
| net.fdgames.TiledMap.Objects.MapLight | есть | есть |
| net.fdgames.Rules.Skill | есть | есть |

Это хорошие кандидаты для следующего этапа: сравнить поля, методы, конструкторы и invoke/call sites. Само совпадение имён не означает одинаковые сигнатуры или поведение.

## Особый случай RayHandler
В Java reference обнаружен c.RayHandler.java. Прямого класса с таким полным именем среди Smali descriptors не найдено. Следует отдельно определить obfuscated/relocated target class и сопоставить API по структуре и call sites. Нельзя считать, что класс можно просто заменить.

## Приоритеты следующего сравнения
1. WeaponStats / Item — структура оружия, элементальный урон, proc-поля, item flags.
2. CharacterInventory / CharacterSheet — инвентарь, экипировка, пересчёт характеристик, transfer semantics.
3. Skill / skill runtime — требования, уровни, пассивные эффекты.
4. MapLight / RayHandler — создание, регистрация, обновление, disposal PointLight и переходы локаций.
5. Существующие mod-пакеты в Smali — определить Java-эквиваленты из уже имеющихся Forge/ItemManager/WeaponFX модулей и их зависимости.

## Ограничения
- Это инвентаризация имён классов, а не semantic diff.
- Декомпилированный Java source 1.3.1210 нельзя считать источником истины для целевого APK 3.0.
- Для каждого кандидата нужно отдельно извлечь Java members и Smali fields/methods, сравнить дескрипторы, доступность, static/instance, constructors и call sites.
- До проверки DEX pipeline ни один Java-класс не считается готовым к встраиванию.

## Инструментирование
Инвентаризация выполнена Python на предоставленных архивах. Полные исходные архивы не добавлялись в GitHub; в репозитории сохранены только агрегированные результаты.