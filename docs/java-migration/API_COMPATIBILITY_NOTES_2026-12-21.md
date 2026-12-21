# Target API Compatibility Notes — 2026-12-21

## Six-class field audit

| Class | Target fields | Difference from Java 1.3.1210 reference |
|---|---:|---|
| `Rules.Item` | 29 | Target has `OnEquip`; reference has `OnUse`. Target has no `OnUse` field reference. |
| `CharacterSheet.CharacterInventory` | 27 | Target adds `weaponVampire:boolean`. |
| `Rules.WeaponStats` | 22 | No field-name difference found. |
| `CharacterSheet.CharacterSheet` | 11 | No field-name difference found. |
| `TiledMap.Objects.MapLight` | 17 | Field names are present in both target Smali and Java reference. Earlier contrary note is withdrawn. |
| `Rules.Skill` | 12 | No field-name difference found. |

## Item.OnEquip call sites

The target field descriptor `OnEquip:Lnet/fdgames/GameLogic/ActionsSet;` has 18 textual references across 8 files:

- `smali/e/a/d/e/h.smali`
- `smali/net/fdgames/GameEntities/Final/Player.smali`
- `smali/net/fdgames/Rules/Rules.smali`
- `smali/net/fdgames/UI/Windows/CompanionConsumableBridge.smali`
- `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`
- `smali/net/fdgames/UI/Windows/GrimoireExchangeV5.smali`
- `smali/net/fdgames/UI/Windows/GrimoireGearV5.smali`
- `smali/net/fdgames/mod/CompanionQuickbarHooks.smali`

No target references to `OnUse:Lnet/fdgames/GameLogic/ActionsSet;` were found.

## CharacterInventory.weaponVampire call sites

Three textual references across two files:

- `CharacterInventory.smali`: 2
- `Character.smali`: 1

## MapLight correction

The Java reference `MapLight.java` contains the target field names `owner`, `owner_id`, `x/y`, `isoX/isoY`, `radius`, `targetradius`, `type`, `lastUpdate`, and `destructionTime`. The target Smali exposes these fields too. The earlier claim that the Java reference lacked this state was incorrect.

## Engineering conclusion

Use target DEX/Smali as the exact compile/link contract. Use Java 1.3.1210 sources only as readable algorithmic reference. Audit every target-specific field and method before designing adapters; do not copy reference declarations automatically.
