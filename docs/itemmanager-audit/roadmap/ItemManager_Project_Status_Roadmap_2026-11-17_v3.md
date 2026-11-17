# Exiled Kingdoms ItemManager — текущий статус и план работ

**Дата среза:** 2026-11-17  
**Назначение:** актуальная точка входа в ItemManager после установки GainItem + Companion Grimoire patch.  
**Связанные документы:** `ItemManager_Full_Technical_Audit_WORKING_v1_5_3.md`, `ItemManager_Full_Technical_Audit_CONTINUATION_v1_30.md`, `README_ItemManager_Audit_2026-11-13_v61.md`.

> Этот документ обновляет статус и порядок следующих работ. Он не заменяет подробный технический аудит §§71–229 и не объявляет все его findings закрытыми.

---

## 1. Контрольная Smali-база

Проверен загруженный пользователем `/mnt/data/smali.zip`.

| Параметр | Значение |
|---|---|
| SHA-256 | `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103` |
| Размер | 5,626,074 bytes |
| ZIP entries | 4,936 |
| Smali files | 4,719 |
| ZIP integrity | `testzip() == None` |

Это новая контрольная база после патчей. Старый контрольный архив из аудита v1.30 (`smali(20261115-004450).zip`, SHA-256 `1281c5f1...`) больше не следует указывать как текущую рабочую базу.

### Проверенные файлы текущего архива

| Файл | SHA-256 |
|---|---|
| `smali/net/fdgames/GameLogic/ScriptedAction.smali` | `ee413197658d66ce922533f54568aa4865c0f74a8a13d07e4a9a4eaed44c30ee` |
| `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali` | `7d070d2b492794ec4648bac8dc7002639ab7e64304a566db35874774aa92e432` |
| `smali/net/fdgames/mod/RewardItemIdentityBridge.smali` | `b34a353ad000d6177c0321f662fb92b47d7b89da3cf05907e905f4bef824cf9f` |

Статическая проверка подтверждает, что в `ScriptedAction.smali` присутствует post-add вызов `RewardItemIdentityBridge.onRewardAdded(...)` в ветке `GainItem`. В `GrimoireCompanionGearV5.smali` присутствуют два обращения к `slot_lit`, соответствующие выделению выбранной ячейки экипировки и сумки.

**Граница проверки:** выполнена проверка целостности ZIP и целевых файлов/участков. Полная повторная ревизия всех 4 719 Smali-файлов и APK assembly в этом проходе не выполнялась.

---

## 2. Последний закрытый этап: GainItem и интерфейс гримуара спутника

### 2.1. GainItem

Патч изменяет только одиночную операцию `GainItem` в `ScriptedAction`.

Порядок:
1. До добавления запоминается первый свободный слот Hero backpack через существующий `Items.b()`.
2. Вызывается оригинальный `CharacterSheet.a(itemId)`.
3. Проверяется boolean-результат.
4. Только при успешном добавлении вызывается `RewardItemIdentityBridge.onRewardAdded(backpack, itemId, slot)`.
5. Bridge пропускает stackable, проверяет фактический itemId в целевом слоте, связывает backpack с `HERO:PLAYER` и получает/создаёт InstanceId для eligible non-stackable.

**RUNTIME-CONFIRMED:** `item_manager_debug_7.txt` содержит четыре успешных операции GainItem:
- itemId 7119 → InstanceId 196;
- itemId 7316 → InstanceId 197;
- itemId 7119 → InstanceId 198;
- itemId 7316 → InstanceId 199.

Все четыре операции прошли через успешное добавление, identity registration и owner binding. Разные физические экземпляры получили разные InstanceId.

**Статус:** одиночный GainItem закрыт для успешного добавления eligible non-stackable предмета.

**Overflow/full backpack:** отдельного runtime-теста именно этой ветки в Log 7 нет. Однако статический call graph из аудита §77 показывает, что неудачный `CharacterSheet.a(I)` направляет предмет в Ground Loot lifecycle, где после owner binding выполняется `GroundLootIdentitySeed`. Поэтому отсутствие вызова `RewardItemIdentityBridge` при `result=false` намеренно: это не успешная запись в Hero backpack. Полный runtime сценарий можно оставить в регрессионном наборе, но он не блокирует закрытие основного GainItem пути.

`GainItems` не менялся. По принятому правилу проекта операции выдачи количества относятся к stackable-предметам; индивидуальный InstanceId для них не нужен. Их достаточно учитывать в статическом аудите, не добавляя отдельный per-item bridge. `LoseItem`/`LoseItems` также не изменялись.

### 2.2. Companion Grimoire

Изменён только `GrimoireCompanionGearV5.smali`.

Подтверждённое поведение:
- выбранная занятая ячейка получает рамку `slot_lit`;
- выделение различает одинаковые itemId в разных слотах по позиции;
- при перестановке bag slots выделение следует за выбранным предметом;
- после экипировки/снятия и исчезновения предмета устаревшее выделение очищается;
- исправлено использование регистра в `unequipSlot`, которое ранее приводило к VerifyError (NPC reference больше не перезаписывается диагностической строкой).

**RUNTIME-CONFIRMED пользователем:** рамка отображается, вылетов нет, интерфейс гримуара спутника работает корректно.

**Статус:** этот UI-этап закрыт. Повторно проверять его без появления нового регрессионного симптома не нужно.

---

## 3. Уточнение F-019: общий grant path

Ранее F-019 описывал отсутствие немедленной identity-регистрации для всех прямых вызовов `CharacterSheet.a(I)`.

После патча вывод нужно сузить:

| Подпуть | Текущий статус |
|---|---|
| ScriptedAction `GainItem` | Закрыт патчем и runtime-проверкой успешных добавлений |
| ScriptedAction `GainItems` | Не патчить: выдача количества, согласно принятому правилу, относится к stackable; статического аудита достаточно |
| `Patching` grant (`itemId 0xa3d`) | Остаётся открытым до проверки stackability по актуальному Items data и lifecycle sync |
| Overflow из `CharacterSheet.a(I)` | Статически проходит через Ground Loot identity lifecycle; отдельный runtime regression test не выполнен |

F-019 как общий finding нельзя просто удалить из истории. Его статус следует считать **частично закрытым**: GainItem закрыт; Patching eligibility/path остаётся отдельным остаточным вопросом. GainItems исключён из per-instance scope по правилу stackable.

---

## 4. Что остаётся в аудите

Ниже — приоритетный рабочий список, а не утверждение, что каждый пункт повторно проверен по новому архиву. Перед исправлением конкретного finding нужно ещё раз проверить его точные callsites в контрольном Smali из §1.

### P1 — F-025: повторный seed во время Map/World Container TAKE

**Статус в аудите v1.30:** runtime-confirmed для MapContainer в проверенной тестовой сессии; механизм текущего исходного кода статически подтверждён. Для WorldContainer механизм аналогичен, но отдельный runtime log не был зафиксирован.

Суть: `ContainerWindowDebugLog` получает `Items` через `Lootable.h()`. Для MapContainer/WorldContainer getter запускает owner binding и `ContainerIdentitySeed`. После успешного переноса исходного ItemRecord в Hero, но до физического удаления source slot, диагностический вызов может повторно создать InstanceId на исходном слоте. После удаления физического предмета запись остаётся на пустом слоте.

**Следующий шаг:** исправить диагностический путь так, чтобы логирование не вызывало side-effecting getter/seed. Не добавлять безусловный `clearSlot()` в `Items.j()` и не менять общую семантику удаления. После точечного исправления проверить один MapContainer TAKE и один WorldContainer TAKE по последовательности transfer success → source removal → final snapshot.

### P1 — F-022: дублирующийся WorldContainer `alchemy_chest`

**Статус:** статический механизм подтверждён; runtime cross-talk не воспроизведён.

`GameData.d("alchemy_chest")` при первом создании оставляет два отдельных физических WorldContainer с одинаковым owner key. Первый вызов возвращает заполненный второй объект, последующие вызовы могут вернуть первый, пустой объект. Оба используют `WORLD_CONTAINER:alchemy_chest`.

**Следующий шаг:** установить реальный script/resource trigger и достижимость повторного открытия. Затем целевой runtime-тест двух физических объектов и их ItemRecord. Не менять owner key до выяснения того, как игра ожидает сохранять содержимое этого особого сундука.

### P1 — F-019 остаток: `Patching` grant

**Статус:** itemId `0xa3d` статически обнаружен как отдельный grant без локального identity bridge; его eligibility по актуальному Items data не подтверждена.

**Следующий шаг:** проверить itemId `0xa3d` в data-файлах той же версии игры. Если это stackable или исключённый предмет, закрыть этот подпункт без кода. Если eligible non-stackable — проверить первый Hero sync и момент, когда предмет может быть перемещён/сохранён.

### P2 — F-024: destination record при rollback STORE

**Статус:** статически подтверждённая неполнота rollback, runtime impact не подтверждён.

В одном failure branch `ContainerItemIdentityTransfer.finish()` физический destination item удаляется, но предварительная destination ItemRecord не очищается.

**Следующий шаг:** сначала выяснить, может ли stale record существовать в зарезервированном пустом destination slot в штатном игровом состоянии. Затем провести точечный failure-path test. Не делать общий cleanup без проверки physical slot и owner.

### P2 — F-012 / F-017: Hero binding и Ground Loot restore order

Оба вопроса связаны с lifecycle загрузки:
- F-012 — Hero backpack может быть не rebound/sync до первой операции вне Grimoire;
- F-017 — Ground Loot seed выполняется до восстановления ItemManager persistence.

**Следующий шаг:** отдельный save/load regression сценарий с non-stackable предметом в Ground Loot и предметом в Hero backpack. Снять состояние до первой UI-операции, затем выполнить одну операцию и проверить InstanceId/owner. Не смешивать этот тест с F-025.

### P2 — F-023: уникальность MapContainer owner key

**Статус:** условный. В аудите проверена выборка 30 ENB TMX / 218 контейнеров без дублирующихся целочисленных координат, но выборка не является полным census точного asset pack текущего APK.

**Следующий шаг:** полный census соответствующих карт или runtime dump всех MapContainer owner keys. До этого не объявлять коллизию доказанной и не менять ключ с координатного на `unique_tag`.

### P3 — F-026: Companion TAKE ALL

**Статус:** статически подтверждённый риск для eligible non-stackable при bulk TAKE из `NPCBagLootable`; runtime reproduction отсутствует.

**Ограничение:** не планировать тест через несуществующую кнопку TAKE ALL в Companion Grimoire. Сначала нужно подтвердить, что описанный в аудите `GrimoireV5$ExchangeOpener` путь действительно доступен в текущем интерфейсе/сборке. Только после этого решать, нужен ли runtime-тест или finding следует пометить как недостижимый в текущем UI.

---

## 5. Уже подтверждено — не повторять без причины

- Hero Grimoire reorder и снятие в произвольный слот.
- Companion Grimoire selection/перемещение выделения — подтверждено в текущем тесте.
- Hero Grimoire DROP и Companion Grimoire DROP.
- Ground Loot capacity guard: лимит 20 слотов, предупреждение Grimoire, блокировка нового выбрасывания с сохранением предмета в инвентаре.
- GainItem successful non-stackable grants: четыре операции, четыре отдельных InstanceId.
- Companion exchange сценарии 1–5; сценарий 6 с привязкой одного предмета ко всем Quickbar cells остаётся отдельной проблемой Quickbar, не частью текущего GainItem закрытия.

Не повторять перечисленные проверки только ради повторного заполнения журнала. Повтор нужен при изменении соответствующего кода или появлении регрессии.

---

## 6. Рекомендуемый порядок дальнейшей работы

1. **Проверить `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip`**: собрать APK и выполнить короткий acceptance suite для equipment / GENERAL / stackable / persistence. Патч подготовлен, но не установлен.
2. **F-025 — проверить позднее добавление предмета в уже seeded MapContainer/WorldContainer.** Старый runtime finding относился к предыдущему поведению; текущий `ContainerSeedRegistry` защищает от повторного seed того же Items object, но lifecycle новых предметов нужно подтвердить.
3. **F-022 — установить достижимость и проверить `alchemy_chest`.** Не менять архитектуру owner key до воспроизведения.
4. **F-024 — проверить rollback при наличии stale destination record.**
5. **F-012/F-017 — провести отдельный save/load lifecycle test.** Не смешивать его с eligibility patch.
6. **Остаток F-019 — классифицировать прочие `Patching` grants по `Item.k()` и stackability.** Green Card 2621 больше не требует InstanceId.
7. **F-023 — завершить полный MapContainer key census.**
8. **F-026 — сначала проверить доступность описанного Companion bulk TAKE пути; не использовать отсутствующий UI control.**

Не делать широкие изменения в `Items.i/j`, не добавлять per-item классы для stackable операций и не смешивать ItemManager с будущей системой улучшения экипировки через кузницу.

---

## 7. Технические ограничения текущего среза

- ZIP целостен; это не эквивалентно успешной сборке APK.
- APK assembly и запуск текущего `smali.zip` ассистентом не выполнялись.
- Runtime-подтверждения GainItem и Companion Grimoire относятся к сборке, которую пользователь собрал и проверил.
- GitHub `deobf`/`decompiled` остаются справочником; все сигнатуры и совместимость проверять по контрольному Smali.
- Подготовленный `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip` содержит только два изменённых Smali-файла; он не установлен и не собран в APK.


---

## 8. Новое архитектурное решение: InstanceId только для экипировки

**Решение принято пользователем 2026-11-17.** Подробное ADR: `ItemManager_ADR_InstanceId_Eligibility_2026-11-17.md`.

Нестакаяемость больше не считается достаточным основанием для InstanceId. Учитываются только предметы, которые одновременно известны Rules, нестакаемы и относятся к экипируемому снаряжению персонажа.

В текущем контрольном Smali уже есть `Item.k()Z` (`Item.smali:902+`), возвращающий `true` для:
`WEAPON`, `SHIELD`, `ARMOR_HEAD`, `ARMOR_CHEST`, `ARMOR_FEET`, `ARMOR_LEGS`, `ARMOR_ARMS`, `RING`, `BELT`, `CLOAK`, `NECKLACE`.

Он возвращает `false` для `GENERAL`, `POTION`, `WAND`, `KEY`, `SCROLL`. Найдено 12 call sites `Item.k()Z`, в том числе в окнах Hero/Companion Grimoire и Exchange, что подтверждает использование этого метода как уже существующего признака экипируемой категории.

### Следствия

- Green Card (2621), Black Shard (2600/2601) и Ankh of Life (2613) имеют `GENERAL` и не должны получать InstanceId.
- Нестакаяемое оружие, броня, щиты, кольца, пояса, плащи и ожерелья получают InstanceId.
- Стакуемые предметы не получают InstanceId независимо от категории.
- Исключения по отдельным itemId больше не являются целевой моделью. Существующий `isIdentityExcluded()` пока не удалять до реализации и проверки persistence.
- Критерий должен быть единым для создания/чтения ItemRecord, persistence, reward bridges, контейнеров и Ground Loot.

### Пересмотр F-019

Конкретная выдача Green Card через `Patching.a(I)V` (`itemId=0xa3d`, 2621) больше не требует регистрации InstanceId: предмет относится к `GENERAL`. Соответствующую часть ранее подготовленного lifecycle patch нельзя считать нужной. F-005/F-012 оцениваются отдельно; сам lifecycle patch пользователь пока не устанавливает.

### Приоритеты и статус

Старый список P1/P2/P3 выше сохраняется как исторический срез. Перед следующим патчем сначала реализовать и проверить централизованный eligibility predicate на основе существующего `Item.k()Z`, включая фильтрацию persistence. Затем повторно оценить остаточные findings с учётом нового домена InstanceId.

**Код не менялся. Патч по новому правилу не создавался и не устанавливался.**


---

## 9. Реализация нового InstanceId eligibility predicate

**Статус:** patch prepared, not installed.

Патч `ItemManager_InstanceId_EquipmentEligibility_patch_v1.zip` изменяет только:

- `smali/net/fdgames/mod/ItemStatusManager.smali`;
- `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali`.

В `ItemStatusManager` добавлен `isEquipmentItem(I)Z`, который получает `Rules.Item` через `Rules.c(I)` и вызывает существующий `Item.k()Z`. Центральный `shouldSkipInstanceId(I)` теперь пропускает только известные нестакаемые предметы, для которых `Item.k()Z == true`.

`ItemManagerPersistence.capture()` и `restore()` уже используют `shouldSkipInstanceId()`, поэтому не потребовались отдельные изменения persistence или transfer bridges.

`ItemManagerPhysicalAudit` получил отдельный статус `NON_EQUIPMENT_NO_RECORD`, чтобы GENERAL и другие неэкипируемые категории не диагностировались как потерянная identity.

Существующий `isIdentityExcluded()` оставлен как legacy helper, но больше не вызывается eligibility predicate или Physical Audit. Его можно удалить отдельной уборкой после runtime acceptance, если повторный поиск callsites в актуальном Smali подтвердит отсутствие внешних ссылок.

### Static validation

- Baseline SHA-256 совпадает с ADR: `da4a554b6e2118458ae5909d8a5727f9bbef09c82790f61d2ee995baf87df103`.
- Подтверждены `Rules.c(I)`, `Rules.f(I)` и `Item.k()Z`.
- Проверены register declarations и branch labels новых методов.
- ZIP integrity прошла; в архиве ровно два файла.
- APK assembly/runtime test не выполнялись.

**Patch SHA-256:** `9f7e52bfaa65f8e2fa796655aa920f0b0cd63a2609f3e47ada925f5482423c55`.

### Перед установкой

Не объединять этот патч с `ItemManager_LoadLifecycle_F005_F012_F019_patch_v1.zip`: последний содержит Green Card registration, которая противоречит новому eligibility rule. F-005/F-012 нужно проверять отдельно от Green Card.

---

## 10. Приёмочные проверки после сборки

1. Non-stackable WEAPON / SHIELD / ARMOR_* / RING / BELT / CLOAK / NECKLACE получают InstanceId.
2. Non-stackable GENERAL / POTION / SCROLL / KEY и прочие неэкипируемые предметы не получают InstanceId.
3. Stackable предметы не получают InstanceId независимо от категории.
4. Green Card, Ankh и Black Shard не создают InstanceId.
5. Legacy ItemRecord для GENERAL фильтруется из capture/restore; физический предмет не удаляется.
6. InstanceId экипировки сохраняется при переносах и save/load.
7. Physical Audit пишет `NON_EQUIPMENT_NO_RECORD` для неэкипируемых предметов.