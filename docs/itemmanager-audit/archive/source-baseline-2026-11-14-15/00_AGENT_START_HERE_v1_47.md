# ItemManager Audit — AGENT START HERE

**protocol_version:** README_ItemManager_Audit_Protocol_AI_Agents.md (SHA-256 `f245b333f062c78b…`) — читать целиком первым.
**Этот файл:** точка входа и паспорт набора. Заменяет устаревшие паспорта в v1.5.3 («Рабочая версия 1.5», §17 «v0.2») и v1.17 («CONTINUATION v1.0, §§71–72»). Последняя проверка карты: v1.47.

## 1. Контрольная Smali-база (проверено в этом диалоге)

| Поле | Значение |
|---|---|
| Файл | `smali.zip` (в документах фигурирует как `smali(20261114-172043).zip` и `smali(20261115-004450).zip` — **один и тот же архив по хешу**) |
| SHA-256 | `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0` |
| Размер / entries / Smali | 5 618 137 байт / 4 934 / 4 717 (классов `net/fdgames/mod/*.smali`: 80) |
| ZIP integrity | `testzip()` = None (ошибок нет) |
| Helper-патч VerifyError (F-007) | **Отсутствует в архиве:** строка `syncCurrentHero` не найдена ни в одном из 4 717 .smali; `GameData` вызывает `HeroItemManagerBridge.sync(` inline. Все статические выводы привязаны к архиву без helper-оверлея; реально запущенная сборка (§26 v1.5.3) отличалась. |
| Изменения Smali / APK build / runtime-тесты | нет / не выполнялись / не выполнялись (включая v1.44–v1.47) |

## 2. Набор документов и порядок чтения

| Приоритет | Файл | Что это | Читать |
|---|---|---|---|
| 1 | `README_…Protocol_AI_Agents.md` | нормативный протокол | целиком |
| 2 | `00_AGENT_START_HERE.md` (этот файл) | паспорт, карта разделов | целиком |
| 3 | `01_FINDINGS_REGISTER.md` | **единственный актуальный реестр findings** F-001…F-027 | целиком |
| 4 | `02_CORRECTIONS_LOG.md` | что отозвано/устарело и где | целиком |
| 5 | `03_AUDIT_HANDOFF.md` | состояние этапа и следующие шаги | целиком |
| 6 | `ItemManager_Full_Technical_Audit_CONTINUATION_v1_47.md` | §§446–455: stale-slot cleanup/reuse census | целиком |
| 7 | `ItemManager_Full_Technical_Audit_CONTINUATION_v1_46.md` | §§438–445: Reward chain / F-016 | адресно |
| 8 | `ItemManager_Full_Technical_Audit_CONTINUATION_v1_45.md` | §§430–437: Shop sale / duplicate itemId | адресно |
| 9 | `ItemManager_Full_Technical_Audit_CONTINUATION_v1_44.md` | §§424–429: Lootable ownerType / transfer lifecycle | адресно |
| 10 | `ItemManager_Full_Technical_Audit_CONTINUATION_v1_43.md` | §§419–423: отзыв F-026, терминология §422 | целиком |
| 11 | `…_CONTINUATION_v1_42_ANNOTATED.md` | §§412–418 (Reward, Shop; §417 отозван) | адресно |
| 12 | `…_CONTINUATION_v1_17_ANNOTATED.md` | §§71–158 с баннерами CORRECTED | адресно по карте |
| 13 | `ItemManager_Full_Technical_Audit_CONTINUATION_v1_30.md` | фактически §§71–229; header range ошибочен | адресно |
| 14 | `ItemManager_Full_Technical_Audit_CONTINUATION_v1_31.md`–`v1_41.md` | continuations в Library root; ranges §§230–411 по исторической карте | адресно; содержимое нужно проверить |
| 15 | `…_v1_5_3_CORE.md` | основной аудит §§0–70 без реестров и дублей | адресно по карте |
| справочник | `…_v1_5_3_APPENDIX_registries.md` | автогенерируемые каталоги классов/методов/callsites (233 КБ) | **только поиском** по имени класса/метода |

Оригиналы (`WORKING_v1_5_3`, `CONTINUATION_v1_17/42/43`) не изменялись и остаются архивом истории (протокол §12.1.5). v1.30 добавлен в папку `Аудит`; его фактическое содержимое идёт от §71 до §229, несмотря на ошибочный паспортный диапазон §§71–72. Файлы v1.31–v1.41 найдены в Library root, но не находятся в папке `Аудит`; Files API не разрешил переместить Project files, поэтому их перенос выполняется через Project UI. Отдельные v1.18–v1.29 файлы не нужны для непрерывности уже представленного диапазона §§71–229.

## 3. Контрольные суммы оригиналов
- `ItemManager_Full_Technical_Audit_WORKING_v1_5_3.md` — `6fd0a838053a381e2ca352990bbf78e2ebd2b105ba3f9a5a1d3c354031f1d64d`
- `ItemManager_Full_Technical_Audit_CONTINUATION_v1_17.md` — `4c1f2cb8f3103ccebc2d953157221f73658879a2f653de46b2f7766df4d584ca`
- `ItemManager_Full_Technical_Audit_CONTINUATION_v1_42.md` — `93e69388760123bb173c018e6772774daefec22b41df362aed7a651377670abe`
- `ItemManager_Full_Technical_Audit_CONTINUATION_v1_43.md` — `e8e792bb261b384f899058a63565a0adf7db40b039371f066f32f9b89cc590bb`
- `README_ItemManager_Audit_Protocol_AI_Agents.md` — `f245b333f062c78b4f321f2edcebecb70f0134c10e7d0661022fd624e5edbd9f`

## 4. Правила чтения для ИИ-агента (экономия контекста)
1. Не читать CORE/v1.17 целиком. Найти нужный § по карте ниже → читать диапазон строк.
2. Каталоги классов/методов/callsites — только `grep` по APPENDIX или свежий Python-проход по Smali.
3. Любой UI-зависимый сценарий подтверждать: вызывающий код + активный контрол + тесты (протокол §10.2, §14.7).
4. Разделы с флагом CORRECTED / SUPERSEDED / DUP не использовать как доказательство.
5. Статусы: STATIC_CONFIRMED, RUNTIME_CONFIRMED, USER_CONFIRMED, INFERENCE, UNRESOLVED, NOT_CHECKED, SUPERSEDED, CORRECTED (протокол §7). Старые документы пишут через дефис (STATIC-CONFIRMED) — это те же статусы.

## 5. Терминология (из v1.43 §422 и README §10)
- **Hero backpack** = `GameData.backpack` (внутренний объект; оригинальный UI рюкзака героя недоступен).
- **Companion bag** = `NPC.bag()`; доступ только через Grimoire и окно обмена; **кнопки TAKE ALL нет**.
- Только герой подбирает предметы с земли; `GroundLootPickupBridge` — только GROUND_LOOT, non-stackable, Hero backpack.
- InstanceId — только у non-stackable; исключения 2600/2601/2613 (0xa28/0xa29/0xa35).

## 6. Карта разделов

Колонки: документ | § | строки в файле | тема | флаг. `v1.43*` = оригинальный файл без изменений. Номера строк относятся к файлам из этого набора.

| Док. | § | Строки | Тема | Флаг |
|---|---|---|---|---|
| core | 0 | 10–22 | Назначение и правила доказательности |  |
| core | 1 | 23–42 | Контрольная Smali-база |  |
| core | 2 | 43–56 | Источники проекта и их ограничения |  |
| core | 3 | 57–74 | Известный краш текущей сборки | PARTIAL |
| core | 4 | 75–88 | Создание нового героя: подтверждённый статический call-flow |  |
| core | 5 | 89–96 | Player.y0(): реальные статические пути вызова |  |
| core | 6 | 97–120 | Архитектура данных ItemManager |  |
| core | 7 | 121–141 | Первые несоответствия текущего Smali и исторических runtime-тестов |  |
| core | 8 | 142–158 | Диагностика: уже существующее покрытие и пробелы |  |
| core | 9 | 159–162 | Предварительный каталог ItemManager-классов | MOVED→APPENDIX |
| core | 10 | 163–166 | Hook/call-site registry: every direct ItemManager invocation | MOVED→APPENDIX |
| core | 11 | 167–170 | Прямые игровые и UI callsites (вне namespace mod) | MOVED→APPENDIX |
| core | 12 | 171–176 | Границы текущего аудита |  |
| core | 13 | 177–193 | Следующие этапы аудита | SUPERSEDED |
| core | 14 | 194–241 | Расширенная сверка runtime-логов и provenance сборок |  |
| core | 15 | 242–261 | Дополнительные классы вне namespace `mod` |  |
| core | 16 | 262–286 | Дополнительные findings по текущему исходнику |  |
| core | 17 | 287–297 | Статус документа | SUPERSEDED |
| core | 18 | 298–325 | OwnerToken matrix и slot namespace |  |
| core | 19 | 326–360 | Persistence: найденный риск при restore без данных |  |
| core | 20 | 361–386 | Low-level Items mutation census |  |
| core | 21 | 387–418 | Диагностика: дополнительные технические детали |  |
| core | 22 | 419–447 | New Game: точка вызова и причина её положения |  |
| core | 23 | 448–461 | Player.y0(): уточнённая семантика вызовов |  |
| core | 24 | 462–478 | Текущие приоритеты до тестирования | SUPERSEDED |
| core | 25 | 479–505 | Подготовлен отдельный кандидат исправления startup VerifyError |  |
| core | 26 | 506–529 | Runtime acceptance: startup after VerifyError helper fix |  |
| core | 27 | 530–567 | Reconciliation with the successful startup build |  |
| core | 28 | 568–571 | Полный каталог методов ItemManager | MOVED→APPENDIX |
| core | 29 | 572–575 | Группированный реестр вызовов из игрового кода | MOVED→APPENDIX |
| core | 30 | 576–627 | Detailed lifecycle of the core identity registry |  |
| core | 31 | 628–690 | Identity-exclusion audit across all transfer bridges |  |
| core | 32 | 691–711 | Persistence restore: null/unknown-version branch |  |
| core | 33 | 712–735 | Physical audit context deficiency |  |
| core | 34 | 736–747 | Updated findings and priorities | DUP+OBSOLETE IDs |
| core | 37 | 748–773 | Inventory of historical patch archives and source reconciliation |  |
| core | 38 | 774–814 | Obfuscated game/UI code touched by ItemManager |  |
| core | 39 | 815–840 | Companion Grimoire vs legacy exchange adapter |  |
| core | 40 | 841–853 | Shop sale vs container deposit: exact separation |  |
| core | 41 | 854–881 | Additional diagnostic findings |  |
| core | 42 | 882–892 | Updated audit findings | DUP |
| core | 43 | 893–904 | Seed scan call frequency and diagnostic performance |  |
| core | 44 | 905–917 | Scope note: physical inventory objects vs user-facing UI |  |
| core | 45 | 918–1008 | High-priority finding: Hero owner is not rebound on ordinary save load |  |
| core | 46 | 1009–1023 | Transfer bridge state-machine comparison |  |
| core | 47 | 1024–1034 | Updated finding register | DUP |
| core | 48 | 1035–1110 | Additional transfer failure semantics found in branch-by-branch review |  |
| core | 49 | 1111–1121 | Updated finding register | DUP |
| core | 50 | 1122–1158 | Serializer load order: Ground Loot seeding currently precedes ItemManager rest |  |
| core | 51 | 1159–1178 | Confirmed quest-item removal paths and why they remain unhooked |  |
| core | 52 | 1179–1194 | Companion quick-consumable path outside the visible Grimoire |  |
| core | 53 | 1195–1213 | Final audit priorities refined by load-order analysis |  |
| core | 54 | 1214–1286 | Additional high-priority gap: CharacterWindow can deposit a valuable item into |  |
| core | 55 | 1287–1297 | Updated finding register | DUP |
| core | 56 | 1298–1371 | General Hero item-grant path: `CharacterSheet.a(I)Z` |  |
| core | 57 | 1372–1393 | ItemTransferEngine and dormant helper inventory |  |
| core | 58 | 1394–1411 | ItemManagerVerifyDiagnostic: actual verification coverage |  |
| core | 59 | 1412–1445 | GroundLootCapacityGuard: implementation and reachability |  |
| core | 60 | 1446–1467 | Direct `Items.i(itemId)` removal callsites: final reconciliation |  |
| core | 61 | 1468–1478 | Updated finding register | DUP |
| core | 62 | 1479–1564 | Transfer bridge review: source/destination invariants |  |
| core | 63 | 1565–1578 | Item-add hooks: three distinct insertion patterns |  |
| core | 64 | 1579–1592 | Drop paths and GroundLootCapacityGuard: final current-source map |  |
| core | 65 | 1593–1609 | Remaining static-audit work before the correction phase |  |
| core | 66 | 1610–1686 | Grimoire Exchange page: transfer does not seed source identity before moving | F-020 dormant |
| core | 67 | 1687–1718 | Updated finding register | →01_REGISTER |
| core | 68 | 1719–1842 | F-020 — Grimoire Exchange: точная проверка transferSlot и границ потери Instan | F-020 dormant |
| core | 69 | 1843–1963 | Полный census вызовов transferSlot / transferSlotIfMatches |  |
| core | 70 | 1964–2065 | Физические примитивы Items: add, first-free slot, set и remove |  |
| v1.17 | 71 | 59–153 | Полный census `Items.c(II)V` |  |
| v1.17 | 72 | 154–358 | Полный census `Items.j(I)V` |  |
| v1.17 | 73 | 359–453 | `Lootable.removeItem(I)V` — интерфейсная цепочка TAKE |  |
| v1.17 | 74 | 454–597 | Остальные mutation/predicate методы `Lootable` |  |
| v1.17 | 75 | 598–830 | `CharacterSheet.a(I)Z` — общий путь добавления предмета в Hero backpack |  |
| v1.17 | 76 | 831–846 | `CharacterSheet.a(I)Z` — сводная карта покрытия |  |
| v1.17 | 77 | 847–919 | Overflow path `CharacterSheet.a(I)Z` → Ground Loot |  |
| v1.17 | 78 | 920–979 | ScriptedAction: exact `GainItems` / `GainItem` opcodes |  |
| v1.17 | 79 | 980–1105 | LostInventory: complete identity lifecycle for Lose / Recover |  |
| v1.17 | 80 | 1106–1201 | ItemManagerPersistence: save snapshot, restore semantics, and owner resolution |  |
| v1.17 | 81 | 1202–1311 | ItemOwnerRegistry: canonical token factory and complete bindItems callsite cen |  |
| v1.17 | 82 | 1312–1373 | Ground Loot owner lifecycle: level binding, reset, and key stability |  |
| v1.17 | 83 | 1374–1443 | Serializer load order: Ground Loot binding versus ItemManager restore (F-017 r |  |
| v1.17 | 84 | 1444–1514 | ItemOwnerRegistry teardown semantics: clearOwner vs unbindItems vs clearOwnerT |  |
| v1.17 | 85 | 1515–1599 | MapContainer: parser population, lazy owner binding, and identity key |  |
| v1.17 | 86 | 1600–1647 | WorldContainer: creation, ID stability, default contents, and lazy binding |  |
| v1.17 | 87 | 1648–1744 | Exact `Items.i(I)V` mutation semantics and complete caller census |  |
| v1.17 | 88 | 1745–1772 | New conditional finding candidate F-021: by-ID purge paths do not clear ItemRe |  |
| v1.17 | 89 | 1773–1786 | Rules.f(I) is the stackability predicate used by Items.i(I) |  |
| v1.17 | 90 | 1787–1855 | Saved container OwnerTokens can be attached lazily when Map/World containers a |  |
| v1.17 | 91 | 1856–1910 | F-021 superseded: the three purge IDs are explicitly excluded from InstanceId  |  |
| v1.17 | 92 | 1911–2039 | `alchemy_chest`: duplicate WorldContainer creation and shared owner key |  |
| v1.17 | 93 | 2040–2062 | New conditional finding F-022: duplicate `alchemy_chest` objects share one Ite |  |
| v1.17 | 94 | 2063–2097 | MapContainer owner key during a normal level transition |  |
| v1.17 | 95 | 2098–2122 | MapContainer coordinate uniqueness: exact parser behavior and unresolved data  |  |
| v1.17 | 96 | 2123–2173 | F-020 re-evaluation: `GrimoireExchangeV5.transferSlot()` is outside the normal |  |
| v1.17 | 97 | 2174–2205 | Actual exchange-window construction: `ExchangeOpener` and `NPCBagLootable` |  |
| v1.17 | 98 | 2206–2240 | Actual TAKE path: Companion bag → Hero backpack |  |
| v1.17 | 99 | 2241–2278 | Actual STORE path: Hero backpack → Companion bag |  |
| v1.17 | 100 | 2279–2293 | Updated status of the exchange-related findings | KEY(F-020) |
| v1.17 | 101 | 2294–2373 | `Serializer.LoadGame(II)V`: exact ItemManager persistence order |  |
| v1.17 | 102 | 2374–2411 | Persistence restore rebuilds canonical owner records, not live `Items` binding |  |
| v1.17 | 103 | 2412–2448 | Load-time binding coverage: Ground Loot is rebound, Hero backpack is not |  |
| v1.17 | 104 | 2449–2555 | Combined load → direct Companion Grimoire → STORE path: concrete F-012/F-015 r |  |
| v1.17 | 105 | 2556–2636 | Orphaned slot records survive save/load and can be reused by a later same-ID i |  |
| v1.17 | 106 | 2637–2712 | `ItemStatusManager.clearSlot()` semantics and complete direct-call census |  |
| v1.17 | 107 | 2713–2780 | Exact physical-removal and slot-movement census |  |
| v1.17 | 108 | 2781–2860 | Legacy CharacterWindow Hero drop can clear the wrong owner map after save load |  |
| v1.17 | 109 | 2861–2889 | Shop sale: canonical Hero binding and record removal order |  |
| v1.17 | 110 | 2890–2941 | Inventory mutators beyond `Items.i()` and `Items.j()` |  |
| v1.17 | 111 | 2942–2967 | Full reset through `Player.y0()`: why `Items.a()` does not leave old Hero reco |  |
| v1.17 | 112 | 2968–2988 | Updated findings and remaining scope after mutator census |  |
| v1.17 | 113 | 2989–3009 | Cross-class direct writes to `Items.itemList` and `Items.stackUnits` |  |
| v1.17 | 114 | 3010–3061 | Reward item grants and immediate InstanceId registration |  |
| v1.17 | 115 | 3062–3089 | Updated audit boundary |  |
| v1.17 | 116 | 3090–3138 | `ScriptedAction` item grants: exact action dispatch and callsites |  |
| v1.17 | 117 | 3139–3152 | What `CharacterSheet.a(I)Z` does with a scripted grant |  |
| v1.17 | 118 | 3153–3194 | GitHub reference data: concrete `GainItem` examples that are non-stackable |  |
| v1.17 | 119 | 3195–3236 | `Helpers/Patching.a(I)V`: version-migration grant of item 2621 |  |
| v1.17 | 120 | 3237–3254 | Revised direct-call coverage for `CharacterSheet.a(I)Z` |  |
| v1.17 | 121 | 3255–3282 | Finding updates and runtime verification requirements |  |
| v1.17 | 122 | 3283–3329 | Полный census `ItemStatusManager.clearSlot(Object,int)` — 15 ноября |  |
| v1.17 | 123 | 3330–3378 | Физические удаления `Items.i(itemId)` и `Items.j(slot)`: сверка с очисткой зап |  |
| v1.17 | 124 | 3379–3456 | Новое условное Finding F-024: rollback `ContainerItemIdentityTransfer.finish_f |  |
| v1.17 | 125 | 3457–3492 | Обновление статусов и следующий этап |  |
| v1.17 | 126 | 3493–3535 | Полный census transfer API ItemStatusManager |  |
| v1.17 | 127 | 3536–3620 | Ошибочные transfer-ветки: физический предмет уже перемещён, а InstanceId не пе |  |
| v1.17 | 128 | 3621–3644 | Обновление finding register и приоритетов |  |
| v1.17 | 129 | 3645–3720 | Runtime-confirmed F-025: `ContainerWindowDebugLog` повторно создаёт source Ins |  |
| v1.17 | 130 | 3721–3746 | Обновление finding register после F-025 |  |
| v1.17 | 131 | 3747–3803 | Полный census вызовов `ContainerWindowDebugLog.log()` и связанных seed hooks |  |
| v1.17 | 132 | 3804–3895 | Stage-by-stage анализ диагностических вызовов |  |
| v1.17 | 133 | 3896–3929 | Дополнительная проверка повторного seed и границ F-025 |  |
| v1.17 | 134 | 3930–3978 | Finding register: уточнение F-024/F-025 и проверка новых кандидатов | NOTE(F-026) |
| v1.17 | 135 | 3979–4034 | Рекомендации для следующего этапа аудита и runtime-проверки |  |
| v1.17 | 136 | 4035–4138 | F-026: TAKE ALL из NPCBagLootable не переносит InstanceId из COMPANION в HERO | CORRECTED(F-026) |
| v1.17 | 137 | 4139–4155 | F-026: отличие от других TAKE ALL owner types | CORRECTED(F-026) |
| v1.17 | 138 | 4156–4192 | Finding register: добавление F-026 и уточнение TAKE ALL | CORRECTED(F-026) |
| v1.17 | 139 | 4193–4252 | Проверка PhysicalAudit в контексте F-026 | CORRECTED(F-026) |
| v1.17 | 140 | 4253–4274 | Полный census физических вызовов `Items.h()V`: проверка полноты F-026 | CORRECTED(F-026) |
| v1.17 | 141 | 4275–4332 | F-026: проверка destination capture и отсутствие скрытого companion bulk fallb | CORRECTED(F-026) |
| v1.17 | 142 | 4333–4373 | Повторный census `ContainerWindowDebugLog.log()`: фактический охват и безуслов |  |
| v1.17 | 143 | 4374–4425 | STORE: точное временное окно, в котором logger создаёт destination record до з |  |
| v1.17 | 144 | 4426–4467 | TAKE: временные окна logger seed и границы F-025 |  |
| v1.17 | 145 | 4468–4503 | Открытие, закрытие, refresh, TAKE ALL и Ground Loot: проверка прочих logger st | NOTE(F-026) |
| v1.17 | 146 | 4504–4556 | Finding register: уточнения F-024, F-025 и границы F-026 | NOTE(F-026) |
| v1.17 | 147 | 4557–4599 | Полный census вызовов `ContainerIdentitySeed.seed()`: Companion seed не вызыва | NOTE(F-026) |
| v1.17 | 148 | 4600–4649 | Ground Loot: отдельный seed helper и его lifecycle callers |  |
| v1.17 | 149 | 4650–4673 | Итог аудита seed call graph после §§142–148 | NOTE(F-026) |
| v1.17 | 150 | 4674–4775 | F-026: проверка overflow при TAKE ALL из Companion через Player.q() и Ground L | CORRECTED(F-026) |
| v1.17 | 151 | 4776–4820 | F-026: исключение влияния stale static context в TakeAllIdentityTransfer | CORRECTED(F-026) |
| v1.17 | 152 | 4821–4842 | Расширенный аудит bulk mutation API класса Items |  |
| v1.17 | 153 | 4843–4879 | Массовое добавление Items.a(ArrayList<Integer>) в Loot |  |
| v1.17 | 154 | 4880–4902 | Items.ekPurge(): очистка неизвестных item definitions |  |
| v1.17 | 155 | 4903–4920 | Прямые вызовы Items.c(slot,itemId) |  |
| v1.17 | 156 | 4921–4953 | Ground Loot multi-object merge: Loot.<init>(IILjava/util/ArrayList;) |  |
| v1.17 | 157 | 4954–4971 | Массовое удаление quest items в GameData.E() |  |
| v1.17 | 158 | 4972–4998 | Итог этапа bulk mutation audit |  |
| v1.42 | 412 | 12–48 | RewardTable: фактический путь выдачи награды |  |
| v1.42 | 413 | 49–87 | `Reward.b()` — физическое добавление награды и вызов identity bridge |  |
| v1.42 | 414 | 88–112 | Reward bridge и stale destination metadata: уточнение F-016 |  |
| v1.42 | 415 | 113–149 | Магазин: покупка предмета и связь с F-019 |  |
| v1.42 | 416 | 150–174 | Магазин: продажа предмета из Hero backpack |  |
| v1.42 | 417 | 175–229 | Повторная проверка F-026: Companion TAKE ALL | CORRECTED |
| v1.42 | 418 | 230–273 | Findings register и итог этапа | PARTIAL CORR. |
| v1.43* | 419 | 12–26 | Корректировка пользовательского контекста: TAKE ALL не является доступной опер | CURRENT |
| v1.43* | 420 | 27–38 | Что действительно подтверждает Smali | CURRENT |
| v1.43* | 421 | 39–52 | Статус F-026 после корректировки | CURRENT |
| v1.43* | 422 | 53–64 | Терминология для дальнейшего аудита | CURRENT |
| v1.43* | 423 | 65–81 | Обновлённый реестр findings | CURRENT |
| v1.30 | 71–229 | 1–6541 | Cumulative continuation; фактический конец §229, header passport ошибочен | PASSPORT CORRECTION |
| v1.31 | 230–241 | не проверены | Continuation; файл найден в Library root | |
| v1.32 | 242–267 | не проверены | Continuation; файл найден в Library root | |
| v1.33 | 268–297 | не проверены | Continuation; файл найден в Library root | |
| v1.34 | 298–320 | не проверены | Continuation; файл найден в Library root | |
| v1.35 | 321–336 | не проверены | Continuation; файл найден в Library root | |
| v1.36 | 337–357 | не проверены | Continuation; файл найден в Library root | |
| v1.37 | 358–370 | не проверены | Continuation; файл найден в Library root | |
| v1.38 | 371–385 | не проверены | Continuation; файл найден в Library root | |
| v1.39 | 386–394 | не проверены | Continuation; файл найден в Library root | |
| v1.40 | 395–404 | не проверены | Continuation; файл найден в Library root | |
| v1.41 | 405–411 | не проверены | Continuation; файл найден в Library root | |
| v1.44 | 424–429 | не проверены | Lootable ownerType / transfer lifecycle | CURRENT |
| v1.45 | 430–437 | не проверены | Shop sale / duplicate itemId | CURRENT |
| v1.46 | 438–445 | не проверены | DynamicQuest reward / Reward bridge | CURRENT |
| v1.47 | 446–455 | см. документ | stale-slot cleanup, move/swap/reuse, reverse audit | CURRENT |


**Размещение новых документов:** v1.46, v1.47 и обновлённые `00/01/02/03` создаются как отдельные файлы текущего диалога. Их нужно вручную поместить/заменить в `/Exiled kingdoms mod/Аудит/`; автоматическое изменение Project folder через Files API недоступно.