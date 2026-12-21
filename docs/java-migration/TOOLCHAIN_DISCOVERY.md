# Java / DEX Toolchain Discovery
**Дата:** 2026-12-21  
**Статус:** сборочный контур пока не подтверждён.

## 1. Что содержат входные архивы
### Java reference archive
- 2 917 записей, все являются `.java`.
- Не содержит `.jar`, `.aar`, `.gradle`, `.xml`, `.dex`, `.class` или Android manifest.
- Это набор декомпилированных исходников, а не Android Studio/Gradle project.

### Target Smali archive
- 5 107 записей: 4 879 `.smali` и 228 directory entries.
- Не содержит Android manifest, resources, APK, DEX, `.jar` или build scripts.
- Это Smali source tree, а не полный Apktool project.

## 2. Что есть в GitHub repository
Проверено дерево `main`: 352 tracked files. Не обнаружены:
- `gradlew` / Gradle wrapper;
- `build.gradle` / `build.gradle.kts`;
- `settings.gradle`;
- `pom.xml`;
- `AndroidManifest.xml`;
- локальные `libs/*.jar` / `.aar`;
- сохранённые `d8`, `r8`, `smali.jar` или `apktool.jar`.

Это не означает, что у владельца нет Android SDK или локального Apktool. Это означает, что репозиторий пока не содержит воспроизводимого Java-to-DEX build configuration.

## 3. Доступный локальный анализирующий runtime
В текущей исследовательской среде доступны OpenJDK/Javac 21. Команды `d8`, `dx`, `smali`, `baksmali`, `apktool`, `gradle` не обнаружены. Это характеристика текущего контейнера, не устройства или Termux владельца.

## 4. Возможные пути к воспроизводимой сборке
### Preferred: Java compile -> D8 -> classes.dex
1. Зафиксировать точный Android API level / `android.jar` и целевой Java language level по целевому APK и существующим инструментам.
2. Получить compile-time API для оригинальных игровых классов. Варианты: извлечь target APK DEX и преобразовать в classpath JAR подходящим инструментом либо автоматически сгенерировать минимальные Java stubs из target Smali signatures.
3. Компилировать только новые mod Java sources, не весь декомпилированный Java reference.
4. Преобразовывать результат Javac в DEX через D8, выбранный из совместимого Android Build Tools.
5. Объединять/включать DEX в APK в контролируемом Apktool/build pipeline.
6. Проверять дубликаты классов, min API, method references, DEX method count и загрузку на устройстве.

### Alternative: standalone Java modules with minimal dependencies
Для независимой бизнес-логики сначала создавать pure Java модуль, который не импортирует Android/game classes. Game-facing слой держать в адаптерах. Это позволяет тестировать Forge/ItemManager core до готовности полного Android toolchain, но не заменяет финальную интеграционную сборку.

## 5. Почему не компилируем весь Java archive
Декомпилированный reference содержит 2 917 source files, включая Android, LibGDX и Google libraries, но не содержит их исходной build-конфигурации и binary dependencies. Полная компиляция всего набора без точного Android SDK, библиотек и согласованной версии API будет хрупкой и не нужна для мода. Использовать его как reference, а не как исходный build project.

## 6. Что нужно установить до Java Foundation
- точный target APK / исходный classes.dex для той же версии EK ENB 3.0;
- подтверждённый Android API / android.jar;
- доступный D8 (Android Build Tools) и его версия;
- доступный способ преобразования target DEX в compile-time classpath либо генератор API stubs;
- воспроизводимая процедура включения нового DEX в APK;
- smoke test для минимального Java class, вызванного через единственный минимальный bridge.

## 7. Запрет до подтверждения pipeline
Не создавать «пустой» Gradle проект с произвольными версиями AGP/Gradle/SDK и не заявлять, что Java integration готова, пока не выполнен минимальный end-to-end proof:
`Java source -> javac -> D8 -> classes.dex -> APK integration -> class loading on device`.

## 8. Следующее действие
Получить/подтвердить точный APK и локальный toolchain владельца (Android SDK Build Tools/D8, android.jar, Apktool). Затем сделать минимальный Java-only probe module без игровой логики и доказать весь pipeline. Только после этого создавать постоянную структуру Java Foundation.
