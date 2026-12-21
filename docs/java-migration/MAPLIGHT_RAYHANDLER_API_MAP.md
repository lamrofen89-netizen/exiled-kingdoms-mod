# Target RayHandler / MapLight API Map
**Дата:** 2026-12-21  
**Статус:** структурное сопоставление по target Smali. Не является разрешением на изменение оригинальных классов.

## 1. Однозначная идентификация обфусцированных классов
В target archive source annotations дают прямое соответствие:
| Target descriptor | `.source` | Роль |
|---|---|---|
| `Lc/f;` | `RayHandler.java` | RayHandler |
| `Lc/d;` | `PointLight.java` | PointLight |
| `Lc/b;` | `Light.java` | базовый Light |
| `Lc/e;` | `PositionalLight.java` | базовый позиционный свет |
| `Lc/c;` | `LightMap.java` | LightMap |
| `Lc/a;` | `BlendFunc.java` | BlendFunc |

Следовательно, параметр `MapLight.a(Lc/f;)V` — это attach(RayHandler), а поле `MapLight.light:Lc/d;` — PointLight. Это не эвристика по именам: соответствие подтверждается `.source` в Smali.

## 2. MapLight target API
Target class: `net.fdgames.TiledMap.Objects.MapLight`.

| Target method | Java reference name | Descriptor |
|---|---|---|
| `<init>` | constructors | `(ILjava/lang/String;IFZ)V` |
| `<init>` | constructors | `(IILjava/lang/String;IFZ)V` |
| `a` | update | `()V` |
| `a` | setPosition | `(II)V` |
| `a` | attach | `(Lc/f;)V` |

Target-specific state includes:
- `owner:MapObject`, `owner_id:int`;
- `x/y:int`, `isoX/isoY:float`;
- `radius/targetradius:int`;
- `type:MapLight.lightType`;
- `lastUpdate/destructionTime:float`;
- `light:PointLight`, `destroy/nocturnal:boolean`.

The expanded comparison confirms that these MapLight field names are also present in the Java 1.3.1210 reference source. An earlier statement that the reference omitted this state was incorrect and is superseded. Target Smali descriptors and call sites remain authoritative for binary integration.

## 3. Lifecycle call sites
Python scan of the target Smali archive found:
- MapLight constructors: 7 references across `GameLevelRenderer` and `GameMap` plus class-local constructor chaining.
- `attach(RayHandler)`: 5 references, all in obfuscated `GameLevelRenderer` (`Le/a/a/a;`, source annotation `GameLevelRenderer.java`).
- `update()`: 1 reference, in `GameLevelRenderer`.
- `setPosition(int,int)`: 3 references inside MapLight itself.
- `destroy` field: read/write references in MapLight and GameLevelRenderer; the mod diagnostic bridge also reads it.

The renderer is therefore the principal lifecycle owner for attach/update. A future Java WeaponFX lighting adapter must respect this lifecycle and must not assume that a MapLight-owned PointLight is a permanent global resource.

## 4. Target-specific field reference counts
Counts below are textual field-reference occurrences in the complete target Smali archive, including the diagnostic bridge:
| Field | References | Files |
|---|---:|---:|
| owner | 6 | 2 |
| owner_id | 3 | 2 |
| radius | 7 | 2 |
| targetradius | 1 | 1 |
| type | 4 | 2 |
| x | 7 | 2 |
| y | 7 | 2 |
| isoX | 3 | 2 |
| isoY | 3 | 2 |
| lastUpdate | 4 | 2 |
| destructionTime | 6 | 2 |

These low file counts reflect that most state is managed inside MapLight itself; they do not mean the fields are unimportant.

## 5. Item / Inventory target-only differences
- `Item.OnEquip`: 18 references across 8 Smali files.
- `Item.OnUse`: no field references found in target archive.
- `CharacterInventory.weaponVampire`: 3 references across CharacterInventory and Character.

This supports treating `OnEquip` and `weaponVampire` as real target API/state, not noise from the Java reference. Before Java adapters are designed, trace their semantics and call sites.

## 6. Consequences for Java migration
1. Do not copy Java 1.3.1210 MapLight into target APK.
2. Build a Java-side WeaponFX light adapter around verified target RayHandler/PointLight access.
3. Keep ownership and disposal semantics explicit; account for renderer lifecycle, location transitions and main-menu teardown.
4. Avoid direct dependence on private MapLight fields where a stable hook/adapter can expose the necessary state.
5. The Smali bridge, if unavoidable, should only forward the minimum lifecycle event to Java. All state machines, effect logic and cleanup policy remain Java.

## 7. Verification status
- `.source` mappings: inspected.
- MapLight method descriptors: inspected.
- MapLight lifecycle call sites: scanned.
- Field reference counts: scanned.
- Java compilation / DEX build / APK build / device runtime: not performed.
