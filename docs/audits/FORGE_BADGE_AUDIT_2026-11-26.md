# Forge Badge Audit — 2026-11-26

## Version / milestone
**Forge Badge System v1.2 — Central Equipment Fix + Red Badge Standard + test milestone closed**

- Date: 2026-11-26
- Status: **PASS in-game; all badge tests closed**
- Current Smali baseline: user-uploaded `smali.zip`, SHA-256 `7f9e38cfa258b126e79f647909fc8658dec0508ee501f9054fe3c050d3df5641`
- ZIP: 4,971 entries; CRC passed; ForgeBadgeResolver, ForgeBadgeRenderer and central-equipment target file present.
- Central-equipment correction patch: `Forge_Badge_Central_Equipment_Fix_v1_1_literal_fix.zip`
- Red overlay patch: `Forge_Badge_Red_Overlay_v1_2_patch.zip`

## Behavior
Forge upgrade badge displays an item's upgrade level as compact `+N`. Badge rendering is presentation-only and does not mutate ItemManager identity, ownership, or inventory state.

## Shared architecture
- `ForgeBadgeResolver`: resolves owner/equipment-sheet context to physical slot and actual item ID, and reads upgrade level from Items/Lootable.
- `ForgeBadgeRenderer`: shared badge formatting and drawing, including grid/table overlays, font state and layout.
- Hooks use shared resolution/rendering rather than duplicating badge logic.
- Level 0 clears/hides stale badge state.
- Existing contexts retained: Hero Grimoire/Quickbar, Companion Grimoire/Quickbar, Forge selection/card, and item inside Forge.

## UI contexts covered
- Hero and Companion Grimoire
- Hero and Companion Quickbar
- Forge selection/item card and Forge item view
- Grimoire Exchange
- Sale
- Monster loot
- Ground pickup
- Vault/world storage
- Map/location containers
- Central equipment grid: all 12 slots

## Central equipment grid
- Badge resolution for all **12 central equipment slots/actors**.
- Resolver reads `CharacterSheet.inventory` and maps sheet index to physical slot code.
- Indices 8–11 use `const/16`, correcting the Apktool error `Invalid literal value: 10. Must be between -8 and 7, inclusive.`
- Read-only presentation hooks.

## Red badge standard
All newly introduced badge overlays are red. Grid overlay uses libGDX `Color.RED`; companion/table badge actor also uses red. User confirms red badges work in game.

## Test result
User-confirmed: **all tested windows work; badge overlays are red; test stage closed successfully.** The assistant did not independently assemble/build an APK. Runtime acceptance is based on owner confirmation.

## Patch archives and SHA-256
| Archive | SHA-256 |
|---|---|
| `Forge_Badge_Central_Equipment_Fix_v1.zip` | `9777c4cba532ce2a77854f645f13cfdd2993b98a38192814ef742e2c7b0b3b80` |
| `Forge_Badge_Central_Equipment_Fix_v1_1_literal_fix.zip` | `7254a4d0b4c769becfadf4d525f002a6634be9a2177212ba883529747dd9929` |
| `Forge_Badge_Red_Overlay_v1_2_patch.zip` | `0c5291542fe39a7981f2c4f6b244f8b6b3c278f736e11764ababc831f717a737` |

Patch documentation: [Forge Badge patches v1.2](../../patches/Forge_Badge_Patches_v1_2.md).

## Change log
- **v1.0** — badge display audit and initial context mapping.
- **v1.1** — shared resolver/renderer expansion to additional UI contexts; central equipment integration.
- **v1.1.1** — Smali literal correction for indices 8–11.
- **v1.2** — all windows user-confirmed working; red badge standard user-confirmed; test milestone closed.
