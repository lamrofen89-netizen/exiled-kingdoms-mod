# Java Migration — Exiled Kingdoms Mod
## Главная точка входа новой разработки

Дата старта: 2026-12-21  
Ветка: `java-migration/java-only-foundation`  
Статус: **Точный DEX/Smali class-descriptor parity подтверждён; Java-to-DEX smoke test в Termux пройден; APK integration ещё впереди.**

## Решение владельца проекта
Все прежние функциональные потоки заморожены. Весь новый функциональный код пишется исключительно на Java. Smali разрешён только как минимальный документированный bridge/hook. Обязательный контракт: [JAVA_ONLY_RULES.md](../../JAVA_ONLY_RULES.md).

## Подтверждённые входные базы
- `EK_1.3.1210_Java_sources.zip`: 2 917 Java-файлов; SHA-256 `c89a521941a5ab49bf3666a8901547994b79270188726b79a0138edb4ade7249`; ZIP CRC OK.
- `EK ENB 3.0_src.zip`: историческая базовая Smali-выгрузка; SHA-256 `475107d6818a94af387f4eea5b7f166582f4754f33db1da29f070f6368d4ad2f`.
- `EK ENB 3.0_src_new.zip`: расширенный Apktool project; SHA-256 `8368f49ffb03d38ba121ca8d27edd3a3b043ccf98793e89f4a5dc062c85bb0bb`; includes decoded manifest, apktool.json, res/ and unknown/.
- Target `classes.dex` + `classes2.dex`: 4,879 class definitions, exact 100% descriptor match against 4,879 Smali declarations; no duplicates.

Подробные результаты: [MIGRATION_MATRIX.md](MIGRATION_MATRIX.md), [BASELINE_AUDIT_2026-12-21.md](BASELINE_AUDIT_2026-12-21.md).

## Baseline audit: подтверждённые результаты
- 2 664 совпадающих полных имён классов (Java source path vs Smali .class descriptor).
- 253 Java-only имени; 2 215 Smali-only descriptors.
- В `net.fdgames` совпадают 185 из 186 Java-классов.
- В target обнаружено 228 классов `net.fdgames.mod`, включая вложенные; Java reference не содержит исходников этого namespace.
- `WeaponStats`: 22 поля Java и Smali совпали по именам и типам в выборке.
- `Item`: Java `OnUse` против target Smali `OnEquip`.
- `CharacterInventory`: target-only `weaponVampire`.
- `MapLight`: target and Java reference contain the same audited field names; earlier contrary note is corrected in `API_COMPATIBILITY_NOTES_2026-12-21.md`.

Совпадение имён не является доказательством API или behavioral parity. Java 1.3.1210 — исследовательский reference, а не совместимая замена целевого кода.

## Цель
Создать поддерживаемую Java-архитектуру мода: новая игровая логика только в Java, Smali только минимальный bridge, подсистемы изолированы и тестируются, поведение принятых функций сохраняется.

## Замороженные потоки
WeaponFX, ItemManager, Forge, School XP, Inventory, Companion Grimoire, Quick Access, cooldown UI и остальные прежние функциональные Smali-потоки не развивать до отдельного решения. Не удалять и не откатывать; использовать как legacy reference.

## Порядок работ
### Этап 0 — Baseline & compatibility audit
1. Class inventory — выполнен.
2. Выборочная field audit — выполнена для WeaponStats, Item, CharacterInventory, MapLight.
3. Member/signature diff ключевых классов — следующий шаг.
4. Read/write/call-site mapping target-specific API.
5. Классификация 228 `net.fdgames.mod` классов по подсистемам — выполнена первично; dependency graph впереди.
6. Определение воспроизводимого Java -> DEX -> APK pipeline — исходные архивы и GitHub project build files пока его не содержат.
7. Составление функциональной карты legacy -> Java module -> bridge -> tests.

### Этап 1 — Java Foundation
После подтверждения toolchain: language level, компилятор, DEX conversion, packaging, module lifecycle, logging, test harness. Версии Gradle/AGP/SDK не назначать наугад. Сначала обязательный end-to-end probe Java -> DEX -> APK -> device class loading.

### Этап 2 — Core gameplay systems
Предварительно: Forge Core; ItemManager identity/ownership/persistence; Inventory transfer; School XP/passives; UI adapters. Очерёдность уточнить по зависимостям и сохранённым рабочим контрольным точкам.

### Этап 3 — WeaponFX
Runtime/resource lifecycle; target RayHandler integration; перенос принятых эффектов; Fire refinement; Poison/Spirit/Decay по фактическому статусу; diagnostics/performance.

### Этап 4 — Legacy removal
Только после Java parity, тестов, DEX/APK build и device acceptance. Удалять только конкретные заменённые legacy-фрагменты.

## Критерии готовности подсистемы
- functional map закрыта;
- Java реализация и unit tests добавлены;
- bridge/API documented;
- DEX inclusion проверен;
- APK build проверен, если доступен в контуре;
- runtime acceptance подтверждён пользователем;
- cold-start и журнал обновлены.

## Текущие ограничения
- Java reference 1.3.1210 и target EK ENB 3.0 имеют структурные расхождения.
- Method-level compatibility и call sites ещё не проверены полностью.
- Java -> DEX smoke test is confirmed in Termux. A complete repeatable APK integration pipeline is not yet proven.
- Ни одна функциональная подсистема не считается мигрированной.
- APK build/device test не выполнялись.

## Следующие задачи
Продолжить member-level diff `WeaponStats`, `Item`, `CharacterInventory`, `CharacterSheet`, `MapLight`, `Skill`; построить dependency graph 228 mod-классов; подтвердить локальный Android SDK/D8, android.jar, target APK и DEX classpath. Затем выполнить минимальный end-to-end Java-to-DEX probe и только после успеха спроектировать Java Foundation.


The repeatable descriptor audit helper is [tools/verify_dex_smali.py](../../tools/verify_dex_smali.py). It reads DEX headers/class tables and Smali ZIP declarations using Python standard library only; it does not modify inputs.

## Latest checkpoint — exact DEX / Smali and Termux (2026-12-21)
- Exact class-descriptor parity: 4,879 / 4,879; no missing or duplicate classes across the two DEX files.
- Decoded target metadata: package `net.enb.mod`, minSdk 16, targetSdk 29, compileSdk metadata 37.
- JDK 25.0.3 compiles Java 8 bytecode; D8 9.2.4-dev generates valid DEX 035 on the user's Termux.
- This is not yet APK integration or runtime proof.
- Read [DEX/Smali API Audit](DEX_SMALI_API_AUDIT_2026-12-21.md), [Core Game API](CORE_GAME_API_2026-12-21.md), [API compatibility notes](API_COMPATIBILITY_NOTES_2026-12-21.md), and [Toolchain Discovery](TOOLCHAIN_DISCOVERY.md).
