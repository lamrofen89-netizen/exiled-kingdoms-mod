# Forge / кузница — холодный старт после отката на резервную базу

**Дата фиксации:** 2026-11-24
**Рабочая база:** пользовательский smali.zip, загруженный после решения откатиться на резервную копию.

## 1. Контрольная база

- SHA-256: 1195a4018312efb90a7ffc88fff019944768f33914fba2dda7f57fc91eb81758
- ZIP entries: 4 971
- Smali files: 4 754
- ZIP CRC: passed (testzip() == None).

Пользователь обозначил архив как восстановленную стабильную резервную копию. В этой фиксации проверена целостность ZIP и состав Smali; Apktool build и runtime запуск не выполнялись. Все новые патчи строить поверх этого архива либо более нового явно предоставленного пользователем архива.

## 2. Состояние после отката

### Экспериментальная Lootable grid ветка удалена

В архиве отсутствуют ForgeLootableDiagnostic.smali и все ссылки на него; ForgeLootableBadge.smali и все ссылки на него. В Le/a/d/e/r.smali нет Forge badge полей/вызовов. Отдельный +N на иконках Lootable grid сейчас не реализован. Экспериментальные диагностические патчи v1, v1.1 и v1.2 не накладывать.

### Существующий Forge путь сохранён

В архиве присутствуют ForgeTooltipBridge, ForgeUpgradeData, ForgeItemPresentation, ForgeBadgeResolver, ForgeBadgeRenderer, ForgeCompanionBadge, ForgeSelectionBridge, ForgeParameterBridge, ForgeStatRefreshBridge, ForgeCombatBridge, ForgeDebugLog и ForgeTooltipDiagnostic.

В Le/a/d/e/h.smali сохранён вызов ForgeTooltipBridge.getLevel(Character, Lootable, mode, physicalIndex, itemId). Это read-only путь подробной карточки Lootable. Его не следует путать с отсутствующим grid badge. Точный runtime результат после отката должен подтвердить пользователь.

### Не путать два диагностических класса

В backup есть более ранний ForgeTooltipDiagnostic.smali. Это отдельный класс прежней системы. Не удалять его вместе с неудачным ForgeLootableDiagnostic. Перед дальнейшим использованием проверить его call sites и назначение. В текущем архиве прямых вызовов ForgeTooltipDiagnostic из e/a/d/e/h.smali нет.

## 3. Почему откатились

Цель предыдущего этапа — добавить +N на иконках Lootable grid и расширить диагностику потери Forge Level.

Пользователь наблюдал нестабильность: чрезмерно большие значения +N в отдельных ячейках; случаи пропажи или отображения базовых улучшенных параметров после перемещения; нестабильное положение бейджа; forge_debag не содержал нужных записей для локализации проблемы.

Диагностическая ветка затем сама стала причиной ошибок:

1. v1: Apktool Invalid register: v16. Must be between v0 and v15.
2. v1.1: Android verifier отклонил ForgeLootableDiagnostic.logSlot() с VerifyError и сообщением 'this' arg must be initialized.
3. v1.2: последовали новые проблемы/краши; пользователь сообщил о крашах в разных окнах и решил восстановить backup.

Предыдущие проверки регистров были недостаточны: они не гарантировали корректную типизацию регистров и валидное состояние ссылок на всех путях выполнения. Поэтому экспериментальная ветка удалена целиком, а не продолжена очередным исправлением.

Откат не доказывает неисправность ItemManager как системы. Он сделан из-за регрессий вокруг Lootable grid badge и неудачного диагностического кода.

## 4. Цель Forge и источник истины

- Индивидуальный статус: FORGE_UPGRADE_LEVEL.
- Источник истины: статус в ItemManager record конкретного экземпляра (InstanceId).
- Диапазон уровня: 0..6.
- Не хранить уровень только по itemId: одинаковые типы предметов могут иметь разные InstanceId и Forge Level.
- UI/tooltip/diagnostic не должны создавать InstanceId или изменять ItemManager record при чтении.

Текущий согласованный stat scope: Armor и Damage / weapon min-max damage. Не добавлять HP, Mana, Resistances, Traits без отдельного решения.

Для корректного чтения уровня нужна проверенная связка owner + physical/canonical slot + actual itemId. UI index нельзя автоматически трактовать как физический индекс, особенно для quickbar, equipment и Lootable grid.

## 5. Незакрытые задачи

### A. Локализовать потерю улучшенных параметров

Пока не доказано, где сбой: уровень не записывается; ItemRecord теряется при переносе; owner binding не соответствует реальному объекту; уровень читается по неправильному слоту; либо статус сохранён, но UI показывает базовые параметры. Нужно отличать реальную потерю статуса от неправильного чтения/отображения.

### B. Проверить существующее логирование

В backup уже есть ForgeDebugLog.smali и ForgeTooltipDiagnostic.smali. Сначала проверить все call sites, путь создания Download/Log_ek/forge_debag_N.txt, обработку исключений и фактический вызов логгера. Установить, почему прежний лог оставался пустым. Не создавать новый logger/helper, пока не выяснено, почему существующий не работает.

Нужная последовательность событий: Forge write; immediate read; transfer source/destination; read after transfer; read after save/load; UI presentation read. Логирование должно быть read-only и не создавать owner binding/InstanceId.

### C. Отдельно вернуть Lootable grid +N

Задача отложена до стабилизации чтения уровня. Для каждой ячейки доказать связь Lootable owner + physical index + current itemId. Одного itemId недостаточно. Не менять штатные quantity/cooldown overlays.

### D. Подтвердить backup runtime

ZIP целостен, но APK build/runtime после загрузки backup в этой сессии не выполнялись. Сначала проверить запуск, загрузку сохранения, кузницу, Hero/Companion Grimoire и Lootable.

## 6. Порядок продолжения

### Этап 0 — закрепить откат
1. Сохранить этот архив как baseline и сверять SHA-256 перед изменениями.
2. Не накладывать Lootable Badge/Diagnostics v1-v1.2.
3. Собрать APK без изменений и подтвердить smoke test.
4. Записать, какие окна и операции реально проверены.

### Этап 1 — аудит существующего логирования
1. Прочитать ForgeDebugLog и все его call sites.
2. Прочитать ForgeTooltipDiagnostic и найти все call sites по всему Smali.
3. Проверить создание файла и обработку ошибок.
4. Сверить методы записи/чтения ForgeUpgradeData и ItemStatusManager.
5. Только после этого выбрать минимальные точки логирования.

### Этап 2 — изолировать потерю уровня
1. Улучшить один предмет до известного уровня.
2. Считать уровень сразу после записи.
3. Переместить внутри одного owner и считать снова.
4. Передать герой → спутник и считать снова.
5. Передать спутник → герой и считать снова.
6. Проверить ground/container path.
7. Сохранить/загрузить игру и проверить уровень.
8. На каждом шаге сравнивать InstanceId, owner, physical slot, itemId и Forge Level.
9. Отдельно проверить два предмета с одинаковым itemId, но разными InstanceId.

### Этап 3 — вернуть Lootable grid badge
Только после доказательства корректного чтения/переноса: изучить Le/a/d/e/h и Le/a/d/e/r на текущем baseline; доказать связь Actor ячейки с Lootable owner и physical index; проверить actual itemId; добавить overlay точечно; проверить регистры, типы регистров, invoke formats, labels, try/catch и ветви; выполнить Apktool build до передачи патча; провести device test.

## 7. Матрица тестирования

| Сценарий | Фиксировать | Ожидаемый результат |
|---|---|---|
| Обычный предмет в bag | itemId, InstanceId, level | level 0, без +N |
| Улучшенный предмет в bag | InstanceId, level | исходный +N |
| Перестановка bag slots | source/destination, InstanceId | уровень следует за экземпляром |
| Два одинаковых itemId | два InstanceId и два уровня | статусы не смешиваются |
| Герой → спутник | owner до/после, InstanceId | уровень сохраняется |
| Спутник → герой | owner до/после, InstanceId | уровень сохраняется |
| Перенос в Lootable/ground | container identity, physical slot | уровень сохраняется |
| Повторное открытие окна | itemId, level | актуальное значение |
| Save/load | InstanceId, level до/после | уровень сохраняется |
| Equipment | canonical slot | читается правильный record |
| Quickbar | binding/source slot | UI index не подменяет physical slot |

## 8. Правила работы

1. Перед правками проверять актуальный пользовательский smali.zip.
2. Smali — источник истины; GitHub deobf/decompiled — только справочник.
3. Использовать Python для анализа и редактирования Smali.
4. Предпочитать helper-классы и точечные hooks, но не плодить классы без необходимости.
5. Не выдумывать методы, поля и сигнатуры.
6. Не менять ItemManager lifecycle ради UI.
7. Не создавать InstanceId при рендеринге/диагностике.
8. ZIP содержит только изменённые/новые файлы и README.
9. Не заявлять build/runtime test, если он не выполнялся.
10. Проверять не только диапазоны регистров, но и типы регистров, invoke format, labels, try/catch и control-flow ветви.
11. При VerifyError разбирать точный verifier message.
12. При потере уровня сначала локализовать границу write/transfer/read/display.

## 9. Стартовое сообщение для нового диалога

> Продолжаем Forge после отката на backup. Текущая база: smali.zip, SHA-256 1195a4018312efb90a7ffc88fff019944768f33914fba2dda7f57fc91eb81758. В backup отсутствуют ForgeLootableDiagnostic и ForgeLootableBadge; не накладывать патчи Diagnostics v1-v1.2 и Lootable Badge. Существующий ForgeTooltipBridge и карточный Lootable path сохранены. Сначала подтвердить стабильность backup, затем проверить существующие ForgeDebugLog/ForgeTooltipDiagnostic и локализовать потерю Forge Level по InstanceId/owner/physical slot/itemId. Lootable grid +N возвращать только после этого.