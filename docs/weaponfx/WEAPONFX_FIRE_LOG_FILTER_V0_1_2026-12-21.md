# WeaponFX Fire Log Filter v0.1 — 2026-12-21

## Исходный архив
Пользователь загрузил EK ENB 3.0_src.zip.
- SHA-256: 869eb2142b97ea6eab1a4e46e793f80e410b9a4ccf40bee8a7d3e24505f1f95f
- 5,107 ZIP entries; ZIP CRC passed.
- Это не архив с ранее использованным Fire baseline 5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4. Патч собран строго под новый загруженный архив.

## Цель
Оставить диагностические события Fire, отключив логи, не относящиеся к текущей проблеме большого оранжевого свечения. Игровая логика и параметры Fire не менялись.

## Патч
WeaponFX_Fire_Log_Filter_v0.1.zip
SHA-256: 40db24e2a643dd6f99bf848330ea31a24765d32e3b0db3109c552d7a5e8c289e

Состав:
- smali/net/fdgames/mod/ItemStatusDebugLog.smali
- smali_classes2/net/fdgames/mod/ItemManagerLifecycleDebugLog.smali
- smali/net/fdgames/mod/weaponfx/runtime/ArbenosMightDiag.smali
- smali/net/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXLog.smali
- README в архиве.

## Что изменено
1. ItemStatusDebugLog.setEnabled(Z) теперь принудительно держит общий ItemManager logger выключенным. Специальный logDiagnostic(String) и независимый diagnosticEnabled сохранены. Fire FIRE_TRACE продолжает идти через этот отдельный канал в item_manager_debug_N.txt.
2. ItemManagerLifecycleDebugLog.append/flushIfSafe стали no-op. Записи восстановления/сохранения ItemManager больше не засоряют отдельный lifecycle log.
3. ArbenosMightDiag.log стал no-op. Поток EFFECT_STATE отключён.
4. WeaponEnchantmentFXLog.log пропускает только сообщения с префиксом FIRE. События resolver, Spirit, Poison и общая диагностика WeaponFX отфильтрованы.

## Ожидаемый результат
- item_manager_debug_N.txt: Fire FIRE_TRACE и только данные, поступающие через отдельный диагностический канал.
- WeaponEnchantmentFX_log.txt: только Fire-сообщения.
- ItemManagerLifecycle_log_N.txt: новых записей нет.
- ArbenosDiag.txt: новых записей нет.

## Проверки и ограничения
- Python: проверены баланс методов, .locals, отсутствие регистров v16+, разрешение меток/переходов, сохранение отдельного Fire diagnostic gate.
- ZIP CRC: PASS; в архиве только четыре изменённых Smali-файла и README.
- Smali assembler / Apktool build / APK install / runtime test: NOT RUN.
- Патч не исправляет визуальное свечение Fire. Это только фильтр диагностики.
- Перед применением проверить, что установлен именно исходник с SHA выше. Не накладывать на baseline 5c1e... или другие сборки без повторного аудита.