# Java-only Policy Enforcement Status
**Дата:** 2026-12-21  
**Ветка:** `java-migration/java-only-foundation`

## Что добавлено
- `.github/workflows/java-only-policy.yml`: PR workflow.
- `tools/check_java_only_policy.py`: dependency-free policy checker.
- `docs/java-migration/bridges/README.md`: обязательный формат документации редких Smali bridge.
- `JAVA_ONLY_RULES.md`: дополнен описанием CI enforcement.

## Локальные проверки policy checker
Скрипт запускался в изолированном временном Git-репозитории:
| Сценарий | Результат |
|---|---|
| Java + Markdown changes | PASS |
| Kotlin source change | BLOCKED |
| Existing Smali change without approval marker | BLOCKED |
| Existing Smali change with marker + bridge note | PASS |
| New Smali class even with approval marker | BLOCKED |

Это тесты самого Python checker. GitHub Actions workflow ещё не запускался на PR, поскольку PR не создавался.

## Ограничение GitHub branch protection
- Workflow проверяет pull requests, но сам по себе не запрещает обход CI через прямой push или merge без required check.
- Попытка чтения branch protection через текущую GitHub integration вернула 403 (нет доступа к endpoint).
- Запрос repository rulesets вернул 403 с сообщением GitHub: для private repository эта функция требует GitHub Pro либо публичной видимости.
- Не изменять видимость приватного репозитория ради этого. Не утверждать, что branch protection включена.

## Что нужно для настоящего hard gate
Владелец репозитория должен в GitHub Settings настроить доступный для текущего тарифа branch protection / ruleset и сделать статус `enforce-java-only` обязательным для merge в целевую ветку. Если текущий тариф не поддерживает required checks для private repository, оставить репозиторий private и решить вопрос через подходящий план GitHub.

До включения required check считать CI policy автоматизированным PR-предохранителем, но не абсолютным запретом обхода.
