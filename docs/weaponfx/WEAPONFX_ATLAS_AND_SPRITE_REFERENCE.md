# WeaponFX — справочник атласов, спрайтов и кадров

Дата обновления: 2026-12-04  
Проект: Exiled Kingdoms Android mod  
Назначение: единая точка входа по подтверждённым игровым текстурам, composite-атласам, эффектам, Projectile-спрайтам, UV и маскам WeaponFX.

> В документе разделены **подтверждённые данные**, **результаты генерации** и **непроверенные/открытые вопросы**. Размеры или имена не выводятся из визуального сходства. Если источник не подтверждает связь, она прямо отмечена как неизвестная.

## 1. Источники и базовые архивы

| Источник | Подтверждённые сведения |
|---|---|
| `composite.zip` | SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`; 406 ZIP entries; CRC PASS; 402 PNG |
| `effects.zip` | SHA-256 `67b681a134abf35a6bb44158bece4617111ce906c700936371b69867a5721df9`; 58 entries; CRC PASS |
| Accepted source `EK ENB 3.0_src(20261203-153045).zip` | SHA-256 `b25908cd278a13ad922c7a39c8735baaa45f89ae613cb53c0a08e0725b303c00`; 5,046 entries; CRC verified |
| Rules data | `weapons.txt`, `offhand_weapons.txt`, `items.txt`, `map_effects.txt` |
| Eww mask source | `WeaponFX_by_Eww.zip`, `masks.py`; exact archive hash is not recorded in this reference |

## 2. Composite weapon sprites

### 2.1 Общая структура

- В `items.txt` обнаружено 1,179 строк WEAPON и 62 уникальных weapon sprite ID.
- Все 62 ID имеют мужской mainhand composite PNG.
- 60 из 62 имеют женский вариант. Исключения: `dualas`, `zweihanderdual`.
- Стандартный мужской mainhand composite: **1260×1540 RGBA**.
- Сетка: **9 колонок × 11 строк = 99 кадров**.
- Ячейка/TextureRegion: **140×140 px**.
- Нормализованный размер UV одной ячейки: 1/9 по U и 1/11 по V.
- Ranged composite sheets встречаются в формате **560×700**, сетка **4×5 = 20 кадров**, также по 140×140 px на кадр.

### 2.2 Проверенные representative mainhand assets

Пути ниже относятся к composite-ресурсам:

| Форма | PNG |
|---|---|
| Прямой длинный меч | `composite/male_mainhand_longsword.png` |
| Двуручный меч | `composite/male_mainhand_zweihander.png` |
| Топор | `composite/male_mainhand_axe.png` |
| Посох | `composite/male_mainhand_staff.png` |
| Молот | `composite/male_mainhand_hammer.png` |
| Кинжал | `composite/male_mainhand_dagger.png` |

Для этих шести форм были построены Python alpha-mask/contact-sheet прототипы на 99 кадров. В раннем инвентаризационном проходе raw masks использовали alpha threshold >=16; отдельная экспериментальная core-версия исключала некоторые отсоединённые очень тёмные компоненты, похожие на тени. Этот shadow filter был предварительным и не является универсальным правилом.

### 2.3 Flamberge / wavy blade: результат поиска

- Буквальный идентификатор `flamberge` отсутствует в проверенной таблице предметов.
- `longswordfr` используется у Winter Wail, Lament и Ancestral Blade of the Deer, но геометрически это прямой меч, а не волнистый клинок.
- Среди 62 проверенных weapon sprite IDs из текущего `composite.zip` подтверждённого flamberge/wavy-blade силуэта не найдено.
- Не помечать `longswordfr` как фламберг. Для такой формы нужен отдельный реально существующий sprite asset.

## 3. Zweihander: Eww geometry и runtime WFXM

### 3.1 Геометрия Eww

На 2026-12-04 выполнена повторная генерация из актуального `composite.zip` с оригинальным Eww `masks.py`.

- GEO-054 Zweihander: **6 variants**, **65 frames**, категория/геометрия blade; ошибок генерации: **0**.
- Representative source: `male_mainhand_zweihander`.
- Результаты генерации:
  - `~/WeaponFX/output/weaponfx/composite_male_mainhand_zweihander.png`
  - `~/WeaponFX/output/weaponfx/composite_male_mainhand_zweihander.txt`
- Шесть PNG вариантов имеют размеры файлов примерно 57,098–57,623 B; TXT около 38,222–38,228 B; общий объём около 608 KB.
- Текущий результат воспроизводит геометрию оригинального Eww `masks.py` на актуальном `composite.zip`.
- Старый PNG Eww отличается не из-за ошибки текущего генератора, а потому что был построен на другом исходнике: старый атлас около 505×127, новый около 500×145. Не сравнивать геометрию без фиксации source archive/hash.

### 3.2 Runtime WFXM

- Runtime asset: `assets/weaponfx/male_mainhand_zweihander.wfxm`.
- Формат: WFXM v1.
- Размер: **242,562 bytes**.
- Активные кадры: **65 из 99**.
- Surface/working pixels: **3,450**.
- Кадр 9 в ранее проведённом Shadow Isolation анализе содержал 122 точки.
- Маска zweihander — курированная разреженная emission mask, а не полный бинарный силуэт. Поэтому её плотность нельзя механически переносить на raw alpha masks других видов оружия.
- Геометрия Eww (65 областей/кадров) и runtime WFXM (99 слотов сетки, 65 активных) — связанные, но не тождественные представления. Не путать число рабочих областей с числом ячеек исходного composite.

## 4. Shortbow: два живых composite-атласа и маски

Диагностика Stage17 показала, что базовый AnimationSet key может загружать отдельную ranged-текстуру с суффиксом `_ranged`. Поэтому имя AnimationSet само по себе не определяет фактически используемый atlas. Ориентироваться нужно на размеры live Texture.

| Live texture / asset | Размер | Сетка | Кадров | Cell |
|---|---:|---:|---:|---:|
| `male_mainhand_shortbow` | 1260×1540 | 9×11 | 99 | 140×140 |
| `male_mainhand_shortbow_ranged` | 560×700 | 4×5 | 20 | 140×140 |

### 4.1 Generated masks (Stage18A)

Созданы Python/Pillow из RGBA composite atlas, alpha threshold >=32:

| WFXM | Активные кадры | Точек маски | Размер файла | SHA-256 |
|---|---:|---:|---:|---|
| `male_mainhand_shortbow.wfxm` | 69/99 | 3,578 | 242,562 B | `9b7c5f4aa955eca0d2ce0571553c19ddaad6a4c31992baea271b9953a205fd3d` |
| `male_mainhand_shortbow_ranged.wfxm` | 20/20 | 1,254 | 49,012 B | `b854a8b5aec3e6150078cdc2067c761f23b808f1d7903b81c5b37f2f55c7fda5` |

- WFXM v1 layout: 12-byte header, 2,450 bytes per frame, MSB-first bit packing.
- Main WFXM header: `5746584d01090b8c008c0992`.
- Ranged WFXM header: `5746584d0104058c008c0992`.
- Эти маски являются alpha-derived candidates, а не окончательно отредактированными emission masks. Они могут содержать слишком плотную область свечения/частиц по сравнению с вручную разреженной zweihander mask.
- Наличие WFXM и успешный вызов рендерера ещё не доказывают стабильный визуальный эффект на всех кадрах. Для короткого лука отдельно ведётся диагностика индекса кадра, количества точек, live texture dimensions и UV.

## 5. Effect sprite strips

Источник: `effects.zip`.

- 48 PNG в `effects/`.
- Каждый strip: **1680×140 RGBA**.
- 12 горизонтальных кадров по 140×140 px.
- Всего: **576 indexed frames**.
- В архиве нет файлов с расширением `.atlas`.
- Следующие имена напрямую встречаются в `rules/map_effects.txt`; это подтверждает связь с world/map effects, но само по себе не доказывает пригодность для weapon-mounted overlay.

| Группа | Имена из map_effects |
|---|---|
| Fire | `fire_1`, `fire_2`, `fire_3`, `fire_small`, `fire_small_2`, `fire_medium` |
| Toxic | `gas_2`, `gas_weak`, `gas`, `effect1`–`effect4` в toxic-damage rows |
| Death | `gas_death` |
| Cold | `blizzard` |
| Shock | `beam` (row `beam_red`, damage type `s`); `beam_blue` row не указывает damage type |
| Spirit-tagged | `fire_medium_purple` используется с `flames_faith_weak1..3`, damage type `sp` |
| Utility/other | `smoke`, `glowing_ashes`, `gate`, `effect5`–`effect14`, `resist`, `shield` |

Другие strips, найденные в effects archive, но не имеющие прямого совпадения имени в `map_effects.txt`: `1shock`, `2shock`, `bloodlust`, `damage`, `effect15`, `evasion`, `fire_medium_blue`, `fog_death`, `gas_3`, `halo`, `ripple-water`, `sacred_fire`, `shock`, `slowed`, `stunned`. Отсутствие прямой строки в map_effects не доказывает, что ресурс не используется.

### 5.1 WeaponFX candidate notes

- Для малых локальных тестов рассматривались: `fire_small`, `fire_small_2`, `fire_medium`, `fire_medium_blue`, `fire_medium_purple`, `glowing_ashes`, `shock`, `1shock`, `2shock`.
- `blizzard`, `gas_*`, `gas_death`, `gate`, `smoke` и `effect*` могут быть area/world effects; не переносить их на оружие автоматически.
- Ранее проведённый Stage4/5 preview счёл Fire, Shock и Spirit наиболее читаемыми текущими кандидатами; Toxic требует редких wisps; Blizzard слишком diffuse/large; Death candidate слишком тёмный без отдельного контрастного дизайна. Это результаты offline prototype, не утверждённые runtime profiles.

## 6. Projectile sprites and atlas

### 6.1 Pack structure

- Файлы: `projectiles.png`, `projectiles1.png`, `projectiles2.png`, `projectiles3.png`, `projectiles4.png`.
- Каждый PNG: **1024×128 RGBA**.
- `projectiles.pack`: **73 region entries**, пять page sections: 18 + 18 + 18 + 18 + 1.
- Первые четыре page declarations указывают `projectiles.png` … `projectiles3.png`.
- Пятая секция повторно указывает `projectiles.png` и содержит только `arrow5` с `xy=1,1`, `size=48,48`. Crop этих координат на base page показывает arrow-like sprite; повтор page name сам по себе не доказывает ошибку.
- `projectiles4.png` существует и визуально содержит ещё одну projectile-like row, но не объявлен page в `projectiles.pack`; в проверенном Smali нет прямой ссылки на этот filename. Считать его possibly legacy/unreferenced до нахождения другого call site. Не переименовывать pack pages по догадке.
- `Assets.smali` загружает `data/sprites/projectiles/projectiles.pack` как LibGDX TextureAtlas; runtime regions извлекаются по имени через `projectiles.findRegion(name)`.

### 6.2 Known projectile region IDs

В weapon rules встречаются следующие projectile sprite IDs:
`b_magic`, `arrow1`, `arrow2`, `arrow3`, `arrow4`, `arrow5`, `fire1`, `death1`, `w_magic`, `ice1`, `ion`, `ion_single`, `lightning`, `acid1`, `black_magic`, `g_magic`, `r_magic`, `dagger1`.

В Stage17/18 диагностике непосредственно наблюдались:
- `arrow1` и `arrow3`;
- TextureRegion 48×48;
- пример `arrow3`: angle 270°, velocity (0,-450).
Не распространять этот размер/угол на все region IDs без отдельной проверки.

Пользователь подтвердил, что оранжевая стрела на видеозаписи — штатный вручную раскрашенный projectile sprite. Отдельный WeaponFX trail/arrow fire для неё не реализован и не должен ошибочно учитываться как готовый эффект. Текущий предпочтительный дизайн: не добавлять постоянный огненный шлейф; рассматривать краткую вспышку и малый источник света только при подтверждённом попадании.

## 7. Runtime sprite/UV contract

### 7.1 Composite sprite selection

- Player формирует `Character.spriteIndex` из equipment sprite key `composite/{gender}_mainhand_{spriteId}` через `GameAssets.b(String)`.
- `Character.a(Batch)` перебирает TextureRegions, вычисляет draw rectangle и рисует region; после native draw вызывается существующий `WeaponFXLayerProbe.inspect(Character, Batch, TextureRegion, spriteIndex, x, y, width, height)`.
- В базовом исходнике hook вызывается из двух draw paths, включая normal и negative-width ветви.
- Текущий helper historically ограничивал runtime renderer мужским `mainhand_zweihander`; shortbow branch был добавлен отдельной интеграцией Stage18B. Двуручный меч должен оставаться рабочим и независимым.

### 7.2 Recovering atlas cell from live UV

Для TextureRegion в LibGDX:
- `u = x / textureWidth`
- `v = y / textureHeight`
- `u2 = (x + width) / textureWidth`
- `v2 = (y + height) / textureHeight`
- width/height региона хранятся абсолютными.

Восстановление source cell:
- `left = min(u,u2) * textureWidth`
- `top = min(v,v2) * textureHeight`
- `width = abs(u2-u) * textureWidth`
- `height = abs(v2-v) * textureHeight`

Округлить до ближайшего целого, проверить ожидаемый размер 140×140, затем вычислить column/row делением source origin на 140.

**Flip trap:** `getRegionX()` возвращает `u * textureWidth`, что при отрицательной source width может быть правым краем ячейки. Для левой границы использовать `min(u,u2)`. Горизонтальный flip определяется порядком U endpoints (`u > u2`); аналогично учитывать V при вертикальном flip.

### 7.3 AnimationSet paths

- Private `AnimationSet.b(Texture;...)` строит 8-frame directional animations из 140×140 regions. В этом пути source X фиксирован на физической ячейке x=280..420 (column 2), а mirrored variant использует negative source width; меняется row по `frameInfo.row`.
- Public static `AnimationSet.a(Texture;IIIII...)` строит horizontal frame sequences по переданным frame count/row/dimensions и может выбирать другие columns.
- Поэтому нельзя жёстко назначать одну последовательность ячеек всем actor states. Live TextureRegion UV — авторитетный источник текущей ячейки и flip state.
- Для ranged sheets выбирать decoder по live texture dimensions (560×700 / 4×5), а не только по base AnimationSet key.

## 8. Damage types and sprite/effect naming boundary

Runtime DamageType enum: **Normal, Fire, Cold, Shock, Death, Toxic, Spirit**.

Подтверждённый rules token mapping:
| Rules token | Runtime type |
|---|---|
| `f` | Fire |
| `s` | Shock |
| `c` | Cold |
| `d` | Death |
| `t` | Toxic |
| `sp` или `p` | Spirit |
| empty/other | Normal |

В UI эти enum values сопоставляются с regions `fire`, `cold`, `shock`, `death`, `poison`, `holy`. Эти UI icons не являются доказательством того, что одноимённый sprite — корректная WeaponFX animation.

Отдельно `WeaponStats` парсит proc_type: `stun` → STUN, `slow` → SLOW, `emp` → EMP, строки с `paralysis` → PARALYZE. Это не DamageType. Не смешивать proc effects с элементальными профилями.

## 9. Current WeaponFX asset status

| Asset/feature | Status |
|---|---|
| Zweihander WFXM | Runtime v1 mask, 65/99 active frames, 3,450 points; accepted sword reference |
| Shortbow main/ranged WFXM | Generated candidate masks; Stage18B dedicated cache/renderer integration candidate |
| Shortbow fire during movement/attack | Not yet reliably confirmed; current investigation is mask/frame/UV selection and null point results |
| Fire sprite animation | Existing runtime uses `fire_small` (effect index 12) and mask-bound particles; Stage17.4 log showed 108 particles on working zweihander path |
| Arrow trail | Not implemented; user prefers hit flash + small light over permanent flame trail |
| Other weapon shapes | Stage2 alpha-mask/contact-sheet prototypes; not yet all integrated into runtime |
| Elemental families beyond Fire | Offline candidate analysis only; runtime profiles not approved |

## 10. Files and linked reports

- [Stage 2 — Composite inventory](WEAPONFX_STAGE2_COMPOSITE_INVENTORY_2026-12-03.md)
- [Stage 3 — Effects and projectile audit](WEAPONFX_STAGE3_EFFECTS_PROJECTILE_AUDIT_2026-12-03.md)
- [Stage 8 — Exact UV-to-mask mapping](WEAPONFX_STAGE8_UV_MASK_MAPPING_2026-12-03.md)
- [Stage 18A — Shortbow mask candidates](WEAPONFX_STAGE18A_SHORTBOW_MASK_CANDIDATES_2026-12-03.md)
- [Stage 18B — Shortbow fire renderer](WEAPONFX_STAGE18B_SHORTBOW_FIRE_RENDERER_2026-12-03.md)
- [Stage 18C-Diag — Shortbow mask diagnostics](WEAPONFX_STAGE18C_DIAG_2026-12-03.md)
- [Universal pipeline Cold Start](WEAPONFX_UNIVERSAL_PIPELINE_COLD_START_2026-12-03.md)

## 11. Known gaps / next audit items

1. Build a verified complete sprite-ID-to-file/atlas-region index for all 62 weapon sprite IDs, including female variants and offhand assets; this README lists the six representative forms, not all 62 paths.
2. Locate and hash the exact current `WeaponFX_by_Eww.zip` and preserve source provenance for GEO-054 and other GEO entries.
3. Extend the geometry registry beyond the currently documented zweihander GEO-054 entry; do not assume all GEO variants or masks share the same frame counts.
4. Review shortbow `FXBOW_FRAME` diagnostics to correlate null/empty mask returns with exact live texture size, frame index and UV endpoints, especially during draw/attack/release.
5. Curate shortbow emission masks separately from raw alpha silhouettes. Verify fire stays attached during all attack animation frames.
6. For projectile impact FX, locate the confirmed hit callback/event; projectile disappearance alone is not proof of a hit.
7. Do not modify the projectile atlas/pack or infer new sprite aliases without tracing the exact runtime loader.

## Validation boundary

All dimensions, names and parser contracts above are based on the referenced archive audits, rules data, Smali traces or recorded generation results. Offline mask generation and source-level checks are not equivalent to APK integration. No new APK build/device test is claimed by this reference document.


## 12. Termux full EWW geometry generation — 2026-12-04

- Full generation checkpoint and archive audit: [WeaponFX Termux full mask generation](WEAPONFX_TERMUX_FULL_GENERATION_2026-12-04.md).
- Termux run processed 49 supported registry families, generated 161 sheets, excluded 11 unsupported families, and reported 0 errors.
- Full-run PNG/TXT pairs are in the root of `output/`; full contact sheets are in `output/preview_full/`. The `output/weaponfx/` subdirectory contains only the 16 earlier control outputs.
- Archive SHA-256: `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`; 545 ZIP entries; integrity PASS.
- All 161 full-run PNGs decode as RGBA and have matching TXT and JPG preview files. Human visual approval of all sheets and runtime WFXM conversion/integration remain pending.
- These EWW geometry PNG/TXT outputs are not runtime WFXM assets.
