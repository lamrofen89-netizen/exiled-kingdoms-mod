# Preliminary Migration Matrix
**Дата:** 2026-12-21  
**Статус:** обновлено после повторной Python-инвентаризации архивов. Это class-name inventory, не подтверждение полной бинарной или поведенческой совместимости.

## Источники и контрольные суммы
- Java reference: `EK_1.3.1210_Java_sources.zip`
  - SHA-256: `c89a521941a5ab49bf3666a8901547994b79270188726b79a0138edb4ade7249`
  - 2 917 записей, все 2 917 — `.java`; ZIP CRC OK.
- Target integration source: `EK ENB 3.0_src.zip`
  - SHA-256: `475107d6818a94af387f4eea5b7f166582f4754f33db1da29f070f6368d4ad2f`
  - 5 107 записей, 4 879 — `.smali`; ZIP CRC OK.

## Исправленная методика подсчёта
Java class names извлечены из относительного пути `.java` без расширения. Smali class names извлечены из дескриптора в первой директиве `.class` каждого `.smali`. Это устраняет ошибку прежнего простого regex, который не учитывал строки `.class Lpackage/Class;` без access flags.

## Результат
| Метрика | Результат |
|---|---:|
| Java-файлов / path-derived class names | 2 917 |
| Smali-файлов / class descriptors | 4 879 |
| Совпадающих полных имён | 2 664 |
| Java-имён без точного Smali descriptor | 253 |
| Smali descriptors без точного Java path name | 2 215 |
| Java-файлов в пакете `net.fdgames` | 186 |
| Совпадающих имён `net.fdgames` | 185 |
| Отсутствующих в target одноимённых `net.fdgames` классов | 1 |

**Важно:** 2 664 / 2 917 — пересечение имён, а не процент совместимого кода. 2 215 Smali-only классов включают модификации, вложенные/анонимные классы, обфусцированные классы и зависимости. Java archive и target Smali нельзя считать взаимозаменяемыми.

## Проверенные игровые классы
| Класс | Совпадение имени | Первичное наблюдение |
|---|---|---|
| `net.fdgames.Rules.WeaponStats` | Да | 22 поля Java и 22 поля Smali; имена и типы полей совпали в первичной выборке. |
| `net.fdgames.Rules.Item` | Да | Обнаружено расхождение поля: Java reference содержит `OnUse`, target Smali содержит `OnEquip`. Требуется анализ usages и семантики. |
| `net.fdgames.GameEntities.CharacterSheet.CharacterInventory` | Да | Target Smali содержит дополнительное поле `weaponVampire`, которого нет в Java reference. |
| `net.fdgames.GameEntities.CharacterSheet.CharacterSheet` | Да | Совпадающее имя и одинаковое число method directives/declarations в грубом подсчёте; точные дескрипторы ещё не сверены. |
| `net.fdgames.TiledMap.Objects.MapLight` | Да | Target Smali имеет дополнительные поля `owner`, `owner_id`, `radius`, `targetradius`, `type`, `x/y`, `isoX/isoY`, `lastUpdate`, `destructionTime`. Это значимое расхождение для lifecycle света. |
| `net.fdgames.Rules.Skill` | Да | Кандидат следующей очереди для member/call-site diff. |

Единственный Java path name в `net.fdgames`, не найденный в target Smali по тому же имени: `net.fdgames.GameEntities.Final.AreaUnavailableDialog`. Не считать это автоматически удалённой функцией: проверить ссылки и возможное переименование.

## Критически важное наблюдение: target уже содержит большой mod-layer
В target Smali обнаружено 228 классов с префиксом `net.fdgames.mod` (включая вложенные классы). Среди них:
- Forge: `ForgeParameterCore`, `ForgeUpgradeData`, `ForgeUpgradeState`, `ModBootstrap`, `ModRuntime`, `ModuleRegistry`;
- ItemManager: `ItemStatusManager`, `ItemManagerPersistence`, `ItemOwnerRegistry`, `ItemTransferEngine`, многочисленные bridge/core/diagnostic классы;
- WeaponFX: `WeaponFXFire...`, `WeaponFXCold...`, `WeaponFXShock...`, `WeaponFXPoison...`, `WeaponFXSpirit...`, `WeaponFXMask...`, `WeaponFXDynamicLight` и другие.

Это инвентаризация целевого архива, а не утверждение, что эти классы уже имеют Java source. Они должны быть извлечены из legacy Smali как требования/поведение и перенесены в новые Java-модули по контракту Java-only.

## Приоритеты следующего сравнения
1. `WeaponStats` / `Item`: точные поля, методы, типы урона, proc-поля, item flags и все call sites.
2. `CharacterInventory` / `CharacterSheet`: экипировка, пересчёт параметров, сохранение, transfer semantics.
3. `MapLight` / RayHandler: сопоставить target-specific поля и lifecycle; Java reference не является достаточным описанием целевого поведения.
4. `Skill` / skill runtime: требования, уровни, пассивные эффекты.
5. Снять API-инвентарь всех 228 `net.fdgames.mod` классов и сгруппировать их по подсистемам.
6. Определить сборочный pipeline Java -> DEX -> APK по фактическим инструментам и зависимостям.

## Ограничения
- Точное совпадение имён не означает совпадение методов, полей или поведения.
- Имена методов в target Smali обфусцированы (например, `a()`, `b(...)`); сопоставлять по дескрипторам, типам, телам методов и call sites, а не по именам.
- Грубый подсчёт количества методов не является проверкой совместимости: Java-декомпиляция и Smali по-разному представляют constructors, synthetic/bridge и inner-class methods.
- RayHandler в Java reference имеет исходное имя `c.RayHandler`; в target API используется обфусцированное имя. Нужна отдельная структурная идентификация.
- До проверки DEX pipeline ни один Java-класс не считается готовым к встраиванию.
- APK build, install и device/runtime tests в этом этапе не выполнялись.

## Инструментирование
Инвентаризация выполнена Python на предоставленных архивах. Полные исходные архивы не добавлялись в GitHub; в репозитории сохраняются только агрегированные результаты и контрольные суммы.
