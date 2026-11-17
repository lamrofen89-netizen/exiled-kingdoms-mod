# ItemManager Audit — единый реестр findings (по состоянию на v1.43)

**Авторитетный источник статусов.** Старые таблицы в v1.5.3 (§§34, 42, 47, 49, 55, 61, 67) и v1.17 (§§74.6, 79.6, 100, 112, 125, 128, 130, 134, 138, 146) — история. IDs не переиспользовать. Нумерация F-004…F-008 из §34 v1.5.3 **устарела** (§34 использует другой порядок); действует нумерация §42/§47 и далее.
Контрольная база: `smali.zip`, SHA-256 `1281c5f1…8720f0`. Runtime-тесты на этой базе не выполнялись, если не указано иное.

| ID | Finding | Severity | Status | Доказательства / где определён | История и примечания |
|---|---|---|---|---|---|
| F-001 | Startup VerifyError: inline-хук в `GameData.a(PlayerCreation,I)V` перезаписывает `v2` (Boolean → CharacterSheet) | Critical | **Closed for tested build** | RUNTIME_CONFIRMED: crash log + запуск после helper v2 (v1.5.3 §3, §25, §26) | Закрытие относится к собранному оверлею; контрольный архив helper не содержит (см. F-007) |
| F-002 | `GroundLootBridge.mergeSlot()` откатывает слияние для excluded non-stackable (2600/2601/2613) | Medium | Open; достижимость не установлена | STATIC_CONFIRMED: `mergeSlot` + Loot merge caller (v1.5.3 §6.2, §31.1) | В §34 был High, с §42 Medium без пояснения; считать Medium |
| F-003 | `GroundLootPickupBridge.begin/finish`: ложный `GLP_TRANSFER_FAILED` для excluded предметов | Medium | Open | STATIC_CONFIRMED (§6.2, §31.2) | Нужен статус `NO_IDENTITY_REQUIRED` |
| F-004 | `DropIdentityDiagnostic.onGroundLootCreated`: ложный отказ для excluded | Medium | Open | STATIC_CONFIRMED (v1.5.3 §42/§47) | — |
| F-005 | `ItemManagerPersistence.restore()` при null/unknown version не очищает прежние ItemRecords | High | Open, conditional | STATIC_CONFIRMED: Serializer безусловный вызов + ранние выходы + `GameData.N` без reset (§19, §32; v1.17 §101) | Не воспроизведено runtime; риск при загрузке двух сохранений в одном процессе |
| F-006 | `ItemManagerPhysicalAudit`: нет ownerType/ownerId в заголовке, строки слотов склеены | Medium | Open | STATIC_CONFIRMED (§33, §41.1) | — |
| F-007 | Загруженный Smali-архив не содержит helper-оверлей (`syncCurrentHero`) | High (provenance) | Open | **STATIC_CONFIRMED в этом диалоге:** 0 файлов с `syncCurrentHero` из 4 717 | Нужен точный Smali запущенной сборки |
| F-008 | `GroundLootCapacityGuard` существует, но не вызывается drop-путями | Medium, intent-dependent | Open | STATIC_CONFIRMED census (§7.1, §59, §64) | Решить, нужен ли 20-slot лимит |
| F-009 | Per-mutation stack traces (`ItemMutationTraceDebug`) включены | Performance/diag | Open | STATIC_CONFIRMED (§16.1) | — |
| F-010 | Migration conflict: legacy-запись отбрасывается при занятом canonical slot | Low, conditional | Open | `ItemOwnerMigration.migrate` | Runtime-конфликтов не найдено |
| F-011 | `getRecordIfExists` оставляет mismatched записи до следующего create/clear | Low, conditional | Open | `ItemStatusManager.getRecord` | Нужен path-специфичный разбор |
| F-012 | Hero backpack после обычной загрузки не rebound/sync до первой non-Grimoire операции | High | Open, scope strengthened | STATIC_CONFIRMED (v1.5.3 §45; v1.17 §100, §101, §104, §108) | Нужен runtime: fresh load → companion page → STORE non-stackable |
| F-013 | Ground Loot single TAKE не очищает stale Hero destination record | Medium | Open, conditional | v1.5.3 §48.1 | — |
| F-014 | Companion single TAKE: при провале post-removal transfer source record очищается, destination остаётся без записи | Medium | Open, conditional | v1.5.3 §48.2; уточнён v1.17 §100, §128.1 | Теряется identity, не orphan source |
| F-015 | Hero→Companion STORE: при провале post-removal transfer source record сохраняется на пустом слоте | Medium | Open, conditional | v1.5.3 §48.3; v1.17 §100, §104, §128 | destination без ItemRecord |
| F-016 | Нет reverse-pass: orphan records на физически пустых слотах не обнаруживаются | Medium | Open | v1.5.3 §49/§61; расширен v1.17 §128/§130 (источники: failed transfers, drop failure, F-024, повторный seed F-025); v1.42 §414 (reuse stale record при совпадении itemId в Reward bridge) | **Источник «Companion TAKE ALL» (v1.17 §139) отозван** (v1.43) |
| F-017 | Ground Loot seeded до `restore()` и не re-seeded после валидного restore | High | Open, conditional | v1.5.3 §50; уточнение v1.17 §83.4 (не безусловный дефект) | Остаётся для записей, не попавших в snapshot |
| F-018 | CharacterWindow: депозит ценного предмета в существующий Ground Loot минует identity transfer | High | Open, reachability pending | v1.5.3 §54 | В v1.17 обновлений не найдено |
| F-019 | `CharacterSheet.a(I)Z` / `Player.q(I)`: Hero-гранты non-stackable не регистрируют InstanceId | Medium | Open | STATIC_CONFIRMED для ScriptedAction/Patching (v1.17 §75.11); DynamicQuest reward, обычная и bulk-покупка (v1.42 §415) | Eligibility конкретных itemId зависит от `items.txt` (в архиве нет) |
| F-020 | `GrimoireExchangeV5` переносит предмет физически без seed/move InstanceId | High → **dormant** | **SUPERSEDED (reachability)** | v1.5.3 §66, §68; v1.17 §100 | Класс не создаётся обычной навигацией EXCHANGE; хранить как dormant-code note |
| F-021 | By-ID purge (`Items.i(I)`) не очищает ItemRecords | Medium (provisional) | **Практически снят** | v1.17 §88, §157 | Все три ID (2600/2601/2613 = 0xa28/0xa29/0xa35) входят в identity-exclusion → записей нет. Формального закрытия в документах нет — оформить |
| F-022 | Дубликат `alchemy_chest`: два WorldContainer под одним owner key | Medium, conditional | Open | STATIC_CONFIRMED структура (v1.17 §92, §93) | Нужны assets/quest-данные и runtime |
| F-023 | **ID не использован** (кандидат: дубли `(level,x,y)` у MapContainer, v1.17 §95) | — | Not opened | v1.17: «No F-023 is opened» | Не переиспользовать |
| F-024 | Rollback `ContainerItemIdentityTransfer.finish_fail` не очищает destination ItemRecord | Medium, conditional | Open | STATIC_CONFIRMED (v1.17 §124, §146.1) | Механизм: seed от logger создаёт временную destination запись |
| F-025 | `ContainerWindowDebugLog.log()` → `Lootable.h()` → повторный seed создаёт новый source InstanceId между transfer и удалением source | Medium–High | **RUNTIME_CONFIRMED (MapContainer, 1 сессия)**; WorldContainer — static, runtime pending | v1.17 §129, §146.2; лог `item_manager_debug_3(2).txt` стр. 2186–2247 (сборка раньше контрольной базы) | Триггер: `TAKE_SOURCE_REMOVE_BEGIN` |
| F-026 | TAKE ALL из `NPCBagLootable` не переносит InstanceId | — | **CLOSED — false positive (UI unreachable)** | Отозван v1.43 §§419–423 (USER_CONFIRMED: TAKE ALL у сумки компаньона нет) | Разделы v1.17 §§136–141, 150, 151 и v1.42 §417 помечены CORRECTED. Метод `NPCBagLootable.b()V` — dormant adapter branch |
| F-027 | Определение **отсутствует в приложенных документах** (по v1.42/v1.43: Open, Medium/conditional, без изменений) | Medium/conditional | Open (неподтверждённое определение) | Вероятно в v1.18–v1.41 (не приложены) | Нужно найти определение до использования |

## Историческая справка: расхождения severity/ID
- F-002: High (§34) → Medium (§42+).
- §34 использует иной порядок для F-004…F-008; авторитетна нумерация выше.
- F-017: формулировка «High, Open, conditional» уточнена v1.17 §83.4.