# Legacy Mod Layer Inventory
**Дата:** 2026-12-21  
**Источник:** `EK ENB 3.0_src.zip`  
**Статус:** предварительная классификация по полным именам target Smali-классов; не semantic dependency audit.

## Ключевой результат
В target Smali найдено **228 классов** с префиксом `net.fdgames.mod` (включая nested classes). В Java reference archive нет ни одного исходного файла в namespace `net.fdgames.mod`.

Следствие: Java 1.3.1210 помогает восстановить оригинальные игровые API и алгоритмы, но **не содержит Java-переноса нашего мода**. Собственные mod-классы придётся переносить из target Smali в новые Java-классы, используя Smali как точный источник текущего поведения и Java reference как описание оригинальных игровых классов.

## Группировка по подсистемам
| Группа | Классов | Комментарий |
|---|---:|---|
| WeaponFX | 70 | Runtime, эффекты, маски, свет, частицы, диагностика |
| ItemManager / inventory identity | 65 | Identity, ownership, persistence, transfer, slot adapters |
| Forge framework | 21 | Bootstrap, lifecycle, module registry, context |
| Forge feature | 13 | Upgrade data/state, parameter core, UI/combat bridges |
| Dungeon / AI | 14 | Генерация, карта, spawn, AI |
| Diagnostics | 13 | Debug, traces, logs, audit helpers |
| Companion UI / quick access | 9 | Companion quickbar, cooldowns, grimoire support |
| School XP / talents | 9 | Passive School XP, descriptions, talents |
| Other / bootstrap | 8 | MyMod, shared bridges, book UI, registries |
| Camera | 6 | Zoom controller/settings/UI |
| **Итого** | **228** | Включая nested/anonymous classes |

Классификация по имени класса и package, поэтому отдельные классы могут быть переклассифицированы после анализа зависимостей.

## Предлагаемое отображение на Java-модули
| Целевая Java-зона | Legacy группы |
|---|---|
| `mod.core.lifecycle` | Forge framework / bootstrap |
| `mod.items.identity` | ItemManager / inventory identity |
| `mod.forge` | Forge feature |
| `mod.weaponfx` | WeaponFX |
| `mod.skills` | School XP / talents |
| `mod.companions` | Companion UI / quick access |
| `mod.camera` | Camera |
| `mod.dungeon` | Dungeon / AI |
| `mod.diagnostics` | Diagnostics |

Это целевые package boundaries, не созданные каталоги.

## Миграционные приоритеты
1. Сначала снять dependency graph: кто вызывает каждый мод-класс, какие поля/методы используются извне, какие hooks вводят его в lifecycle.
2. Переносить pure logic/core отдельно от Android/LibGDX adapters.
3. Сохранить публичные bridge signatures только там, где их реально вызывают из target.
4. Diagnostics не переносить все подряд: определить минимальную поддержку миграции и удалить/заменить диагностические legacy классы после parity.
5. Не считать каждый из 228 классов обязательным отдельным Java-классом: объединение допустимо только при сохранении границ ответственности и проверяемого поведения.

## Ограничения
- Количество 228 — число Smali class descriptors с namespace `net.fdgames.mod`, а не 228 независимых функциональных возможностей.
- Вложенные классы учитываются отдельно.
- Пока не построен полный dependency graph и не определено, какие классы мёртвые/неиспользуемые.
- Ни один класс ещё не перенесён.
