# Baseline Audit — Java / Smali Compatibility
**Дата:** 2026-12-21  
**Ветка:** `java-migration/java-only-foundation`  
**Статус:** первичный структурный аудит завершён; member/call-site diff и build pipeline впереди.

## 1. Входные архивы
- Java reference `EK_1.3.1210_Java_sources.zip`, SHA-256 `c89a521941a5ab49bf3666a8901547994b79270188726b79a0138edb4ade7249`.
- Target `EK ENB 3.0_src.zip`, SHA-256 `475107d6818a94af387f4eea5b7f166582f4754f33db1da29f070f6368d4ad2f`.
- Оба ZIP прошли `ZipFile.testzip()`; ошибок CRC не обнаружено.

## 2. Инвентаризация
- Java archive: 2 917 entries, 2 917 Java files.
- Target archive: 5 107 entries, 4 879 Smali files.
- Пересечение имён Java path-derived classes и Smali .class descriptors: 2 664.
- Java-only names: 253; Smali-only descriptors: 2 215.
- Пакет `net.fdgames`: 186 Java classes; 185 одноимённых классов найдены в target.
- В target обнаружено 228 классов `net.fdgames.mod` (включая inner classes).

## 3. Значимые расхождения
### WeaponStats
22 Java-поля и 22 Smali-поля совпали по именам и типам в первичной выборке. Это хороший первый кандидат для более глубокого сравнения и создания Java data adapter, но не основание заменять оригинальный класс.

### Item
В Java reference присутствует поле `OnUse`; в target Smali присутствует `OnEquip`. Требуется определить, является ли это изменением версии, изменением игрового поведения или дополнительным событием target. Не копировать поля из reference автоматически.

### CharacterInventory
В target Smali обнаружено дополнительное поле `weaponVampire`. Нужно проследить записи/чтения и влияние на расчёт боя, прежде чем проектировать adapter.

### MapLight
Target Smali содержит дополнительные поля владения, координат, радиуса и времени жизни: `owner`, `owner_id`, `x/y`, `isoX/isoY`, `radius`, `targetradius`, `type`, `lastUpdate`, `destructionTime`. Java reference показывает только часть структуры. Для WeaponFX и RayHandler lifecycle целевой Smali/runtime является источником истины.

## 4. Архитектурное следствие
Java reference полезен как читаемая карта оригинальных алгоритмов. Но для целевого APK нельзя просто восстановить все классы из reference и положить их в DEX: target содержит модифицированные/дополнительные поля, другие события и обфусцированные API. Реализация должна быть новой Java-кодовой базой мода, которая адаптируется к реально существующим target API через минимальные hooks.

## 5. Следующие действия
1. Выполнить member-level diff для `WeaponStats`, `Item`, `CharacterInventory`, `CharacterSheet`, `MapLight`, `Skill`.
2. Для каждого target-specific поля/метода построить read/write/call-site карту.
3. Инвентаризировать 228 классов `net.fdgames.mod`, выделить функциональные группы и зависимости.
4. Изучить проектные файлы и доступные инструменты для воспроизводимой Java -> DEX сборки.
5. Создать минимальный Java module skeleton только после подтверждения compiler/DEX toolchain и target API.

## 6. Проверки, выполненные и не выполненные
**Выполнено:** Python ZIP CRC; подсчёт файлов; извлечение Java path names; извлечение Smali .class descriptors; сравнение имён; выборочная проверка полей четырёх игровых классов.

**Не выполнено:** полный member/signature diff; call-site analysis; Java compilation; DEX conversion; APK assembly; installation; device/runtime tests.

## 7. Дополнительный аудит RayHandler / MapLight
- Target `Lc/f;` однозначно идентифицирован как `RayHandler` по `.source "RayHandler.java"`.
- Target `Lc/d;` — `PointLight`; `Lc/b;` — `Light`; `Lc/e;` — `PositionalLight`; `Lc/c;` — `LightMap`; `Lc/a;` — `BlendFunc`.
- `MapLight.a(Lc/f;)V` — attach(RayHandler); `MapLight.a()V` — update(); `MapLight.a(II)V` — setPosition(int,int).
- `GameLevelRenderer` (`Le/a/a/a;`) содержит 5 вызовов attach и 1 вызов update; он является главным lifecycle caller. `GameMap` создаёт MapLight.
- `Item.OnEquip` имеет 18 ссылок в 8 Smali-файлах; `OnUse` в target не найден.
- `CharacterInventory.weaponVampire` имеет 3 ссылки в двух файлах.
- Подробная карта: [MAPLIGHT_RAYHANDLER_API_MAP.md](MAPLIGHT_RAYHANDLER_API_MAP.md).

## 8. Решение
Не начинать перенос игрового кода до завершения member/call-site карты и определения DEX toolchain. Java-only контракт остаётся обязательным. Smali допустим только как минимальный documented bridge.


## 9. Exact DEX / Smali parity checkpoint (2026-12-21)

The expanded decoded project `EK ENB 3.0_src_new.zip` (SHA-256 `8368f49ffb03d38ba121ca8d27edd3a3b043ccf98793e89f4a5dc062c85bb0bb`) was compared against the uploaded `classes.dex` and `classes2.dex`:
- DEX class definitions: 4,879 (4,840 + 39).
- Smali class declarations: 4,879.
- Exact descriptor intersection: 4,879; DEX-only 0; Smali-only 0; duplicate descriptors across DEX 0.
- Target mod namespace: 228 classes.
- Decoded manifest and apktool.json are present; package `net.enb.mod`, version 3.0/code 3, minSdk 16, targetSdk 29, compileSdk metadata 37.

See [DEX/Smali API Audit](DEX_SMALI_API_AUDIT_2026-12-21.md), [Core Game API](CORE_GAME_API_2026-12-21.md), [API compatibility notes](API_COMPATIBILITY_NOTES_2026-12-21.md), and [target metadata](TARGET_BUILD_METADATA_2026-12-21.md).
