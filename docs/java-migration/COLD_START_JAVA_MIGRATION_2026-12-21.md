# COLD START — Java Migration
**Дата обновления:** 2026-12-21  
**Активная ветка:** `java-migration/java-only-foundation`  
**Репозиторий:** https://github.com/lamrofen89-netizen/exiled-kingdoms-mod

## Обязательное решение владельца
Все предыдущие функциональные потоки заморожены. Весь новый функциональный код мода пишется только на Java. Smali разрешён только как минимальный документированный bridge/hook к Java, без игровой или бизнес-логики. Обязательный контракт: [JAVA_ONLY_RULES.md](../../JAVA_ONLY_RULES.md).

## Документы
- [Обязательные Java-only правила](../../JAVA_ONLY_RULES.md)
- [Главный план миграции](README.md)
- [Migration Matrix](MIGRATION_MATRIX.md)
- [Baseline Audit 2026-12-21](BASELINE_AUDIT_2026-12-21.md)
- [MapLight / RayHandler API Map](MAPLIGHT_RAYHANDLER_API_MAP.md)
- [Java / DEX Toolchain Discovery](TOOLCHAIN_DISCOVERY.md)
- [Smali bridge documentation template](bridges/README.md)
- [Policy enforcement status](POLICY_ENFORCEMENT_STATUS.md)
- [Legacy mod-layer inventory](LEGACY_MOD_LAYER_INVENTORY.md)
- [Exact DEX / Smali API audit](DEX_SMALI_API_AUDIT_2026-12-21.md)
- [Core game API surface](CORE_GAME_API_2026-12-21.md)
- [Target API compatibility notes](API_COMPATIBILITY_NOTES_2026-12-21.md)
- [Target build metadata](TARGET_BUILD_METADATA_2026-12-21.md)
- [Direct mod call-site audit](MOD_DIRECT_CALLSITE_AUDIT_2026-12-21.md)
- [Legacy mod dependency graph](MOD_DEPENDENCY_GRAPH_2026-12-21.md)
- [Java / DEX Toolchain Discovery](TOOLCHAIN_DISCOVERY.md)
- [Исторический полный cold start](../COLD_START.md)

## Проверенные базы
1. `EK_1.3.1210_Java_sources.zip`, SHA-256 `c89a521941a5ab49bf3666a8901547994b79270188726b79a0138edb4ade7249`. 2 917 Java-файлов. ZIP CRC OK. Это исследовательский reference.
2. `EK ENB 3.0_src.zip`, SHA-256 `475107d6818a94af387f4eea5b7f166582f4754f33db1da29f070f6368d4ad2f`. 4 879 Smali-файлов. ZIP CRC OK. Это целевая база интеграции.

## Последний подтверждённый аудит
- 2 664 совпадающих имён классов по Java path / Smali descriptor.
- 253 Java-only имени; 2 215 Smali-only descriptors.
- `net.fdgames`: 186 Java-классов, 185 совпадений по имени в target.
- В target найдено 228 `net.fdgames.mod` классов (включая вложенные); в Java reference нет исходников `net.fdgames.mod`.
- В `WeaponStats` 22 поля совпали по именам/типам.
- В `Item`: Java reference содержит `OnUse`, target Smali содержит `OnEquip`.
- В `CharacterInventory`: target имеет дополнительное `weaponVampire`.
- В `MapLight`: target имеет дополнительные owner/coordinate/radius/lifecycle поля.
- `Lc/f;` = RayHandler, `Lc/d;` = PointLight; `GameLevelRenderer` вызывает attach/update и владеет основным lifecycle.
- `Item.OnEquip` имеет 18 ссылок в 8 файлах; `OnUse` в target не найден.
- Детали: [Baseline Audit](BASELINE_AUDIT_2026-12-21.md) и [MapLight/RayHandler API Map](MAPLIGHT_RAYHANDLER_API_MAP.md).

## Текущий статус
- Java-only contract: зафиксирован; CI checker и PR workflow добавлены; 5 локальных сценариев policy checker проверены. GitHub Actions ещё не запускался на PR.
- Branch: создана.
- ZIP CRC: пройден для обеих баз.
- Class-name inventory: завершён.
- Выборочная field audit: завершён для WeaponStats, Item, CharacterInventory, MapLight.
- Полный member/signature diff: не выполнен.
- Call-site analysis: частично выполнен для MapLight/RayHandler и target-only полей Item/CharacterInventory.
- Классификация 228 mod-layer классов по подсистемам: первично выполнена; полный dependency graph не выполнен.
- Java -> DEX smoke test: PASS in Termux using JDK 25.0.3, `javac --release 8` and D8 9.2.4-dev; APK integration and device class loading remain untested.
- Java Foundation: не создан.
- Functional migration: не начата.
- APK build / device runtime: не выполнялись.

## Следующий этап
Следом выполнить member-level diff и call-site карты ключевых классов; MapLight/RayHandler lifecycle уже частично картирован. Затем определить реальные версии/наличие Java compiler, D8/R8 или альтернативного DEX toolchain, используя текущие доступные проектные средства. Не добавлять Java-код до подтверждения, что его можно воспроизводимо скомпилировать и включить в целевой APK.

## Замороженные подсистемы
WeaponFX, ItemManager, Forge, School XP, Inventory, Companion Grimoire, Quick Access, cooldown UI и другие Smali-модификации. Сохранять текущие состояния и подтверждённые контрольные точки. Разрешены только аудит, извлечение требований и исправления критических проблем сохранности/воспроизводимости после согласования.

## Непреложные правила
- Новый функциональный код — только Java.
- Smali — минимальный documented bridge, не место бизнес-логики.
- Python использовать для анализа Smali/DEX и проверки патчей.
- Не удалять legacy до parity, тестов, сборки и runtime acceptance.
- Не утверждать build/test без фактического выполнения.

## CI enforcement caveat
Java-only policy workflow is committed and will run on pull requests. Policy checker tests pass for Java/docs, Kotlin rejection, Smali approval gating and new Smali rejection. GitHub Actions has not yet run on a PR. Required branch protection is not confirmed: branch protection read was unavailable to the integration, and the repository rulesets endpoint returned GitHub 403 stating private repositories require GitHub Pro or public visibility. Keep the repository private; do not claim direct pushes/merges are technically blocked. Details: [Policy enforcement status](POLICY_ENFORCEMENT_STATUS.md).


## New verified checkpoint (2026-12-21)
- DEX/Smali descriptors: 4,879 exact matches, 0 missing, 0 duplicates.
- Target decoded manifest: package `net.enb.mod`, minSdk 16, targetSdk 29, compileSdk metadata 37.
- Termux: JDK 25.0.3 compiles Java 8 bytecode; D8 9.2.4-dev generates valid DEX 035.
- Do not interpret the smoke-test `--min-api 23` as production min API. APK integration is not proven.
