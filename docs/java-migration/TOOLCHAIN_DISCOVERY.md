# Java / DEX Toolchain Discovery
**Дата обновления:** 2026-12-21  
**Статус:** Java-to-DEX smoke test подтверждён в Termux; APK integration и class loading ещё не проверены.

## 1. Подтверждённое окружение пользователя
Устройство HONOR MTN-NX1, Android 17 / API 37, Termux Google Play 2026.10.09, ARM64.

- OpenJDK 21.0.11: `java -version` работает, но `javac` аварийно завершается с `Native registration unable to find class 'com/android/internal/protolog/ProtoLogNative'`.
- OpenJDK 25.0.3: `javac` и `java` работают.
- `javac --release 8` создаёт class-file major version 52.
- Android SDK: платформы API 35 и API 36; соответствующие `android.jar` присутствуют.
- Build Tools 37.0.0: `$ANDROID_HOME/build-tools/37.0.0/d8`, версия сообщает `D8 9.2.4-dev`.
- Также обнаружены `aapt`, `aapt2`, `zipalign`, `apksigner`; Gradle 9.6.0 установлен.
- `smali`, `baksmali`, `apktool`, `dx` не обнаружены как команды в PATH.

## 2. Выполненные smoke tests
1. Java source -> javac 25 -> class file: PASS.
2. Java 8 bytecode: PASS, major version 52.
3. D8 9.2.4-dev -> DEX 035: PASS (тестовый DEX 764 байта, заголовок проверен Python).
4. APK integration / multidex insertion / device class loading: NOT TESTED.

Важно: использованный аргумент D8 `--min-api 23` был только smoke-test параметром. Он не утверждён для production. Целевой decoded manifest указывает minSdk 16, targetSdk 29, compileSdk metadata 37.

## 3. Что содержат исходники
- Java reference: 2,917 Java-файлов; не полноценный Gradle/Android проект.
- Расширенный target archive `EK ENB 3.0_src_new.zip`: Smali, decoded manifest, `apktool.json`, decoded `res/` и `unknown/`; отсутствуют `resources.arsc`, `assets/` и полный APK-контейнер.
- Точные DEX `classes.dex` и `classes2.dex` совпадают со Smali по всем 4,879 class descriptors.

## 4. Следующий технический шаг
Получить compile-time classpath для target API. Перед генерацией Java stubs необходимо корректно обработать вложенные классы, enum, access flags, overloads, Android API и внешние библиотеки. Нельзя считать простое преобразование каждого descriptor в отдельный Java-файл достаточным: nested/enum semantics и classfile linkage должны быть проверены.

После этого:
1. Скомпилировать небольшой Java-класс с обращением к реальному target game class.
2. Преобразовать его D8.
3. Проверить class descriptors и method/field references в итоговом DEX.
4. Определить безопасную интеграцию в APK и multidex.
5. Проверить загрузку класса на устройстве через минимальный документированный Smali bridge.

## 5. Запрет до подтверждения pipeline
Не создавать Gradle/AGP конфигурацию с произвольными версиями. Не заявлять готовность Java integration, пока не выполнено:
`Java source -> javac -> D8 -> classes.dex -> APK integration -> class loading on device`.
