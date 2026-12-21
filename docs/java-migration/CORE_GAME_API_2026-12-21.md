# Core Game API Surface — Target Build

Source of truth: target Smali declarations from `EK ENB 3.0_src_new.zip`, cross-checked against `classes.dex` and `classes2.dex`. Java 1.3.1210 sources are readable reference only.

| Class | Target descriptor | Fields | Methods |
|---|---|---:|---:|
| Item | `Lnet/fdgames/Rules/Item;` | 29 | 22 |
| CharacterInventory | `Lnet/fdgames/GameEntities/CharacterSheet/CharacterInventory;` | 27 | 26 |
| WeaponStats | `Lnet/fdgames/Rules/WeaponStats;` | 22 | 6 |
| CharacterSheet | `Lnet/fdgames/GameEntities/CharacterSheet/CharacterSheet;` | 11 | 88 |
| MapLight | `Lnet/fdgames/TiledMap/Objects/MapLight;` | 17 | 5 |
| Skill | `Lnet/fdgames/Rules/Skill;` | 12 | 15 |

## Important target descriptors

### Item
- `OnEquip:Lnet/fdgames/GameLogic/ActionsSet;`
- Target field `OnUse` is absent.
- `OnEquip` has 18 references across 8 target Smali files.

### CharacterInventory
- Target field `weaponVampire:Z` exists.
- It has 3 references across `CharacterInventory.smali` and `Character.smali`.

### WeaponStats
- 22 target fields; no field-name difference found against the Java reference in this audit.

### CharacterSheet
- 11 target fields; no field-name difference found in this audit.

### MapLight / RayHandler
- `MapLight.a(Lc/f;)V` is attach(RayHandler).
- `MapLight.a()V` is update().
- `MapLight.a(II)V` is setPosition(int,int).
- `Lc/f;` = RayHandler; `Lc/d;` = PointLight.
- The MapLight field names are present in both target Smali and Java reference. An earlier note claiming those fields were absent from the reference is superseded.

### Skill
- Target descriptor: `Lnet/fdgames/Rules/Skill;`.
- Its constructor and public methods must be taken from target descriptors, not guessed from readable Java method names.

## Integration rule

Obfuscated method names and exact descriptors in target DEX/Smali are the linkage contract. Readable names in the 1.3.1210 Java archive are useful for understanding intent, not for assuming binary compatibility.
