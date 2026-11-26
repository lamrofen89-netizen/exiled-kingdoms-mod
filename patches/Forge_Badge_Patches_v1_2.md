# Forge Badge patches — v1.2 milestone

## Accepted runtime result
The project owner confirmed on 2026-11-26 that all tested UI contexts work and the badge overlays are red. Forge Badge System v1.2 is **PASS / CLOSED**.

## Artifacts
| Archive | Description | SHA-256 |
|---|---|---|
| `Forge_Badge_Central_Equipment_Fix_v1.zip` | Initial central-equipment badge integration | `9777c4cba532ce2a77854f645f13cfdd2993b98a38192814ef742e2c7b0b3b80` |
| `Forge_Badge_Central_Equipment_Fix_v1_1_literal_fix.zip` | Corrects Smali literal encoding for indices 8–11 (`const/16`) | `7254a4d0b4c769becfadf4d525f002a6634be9a2177212ba883529747dd9929` |
| `Forge_Badge_Red_Overlay_v1_2_patch.zip` | Red badge foreground standard, using libGDX `Color.RED` | `0c5291542fe39a7981f2c4f6b244f8b6b3c278f736e11764ababc831f717a737` |

## Patch details
Central equipment covers 12 equipment actors/slots. Resolver reads `CharacterSheet.inventory` and maps sheet index to canonical physical slot. The literal fix addresses Apktool error: `Invalid literal value: 10. Must be between -8 and 7, inclusive.`

Red-overlay patch changes only `ForgeBadgeRenderer.smali`; black shadow, font/layout restoration and badge positioning are retained.

Current user-provided `smali.zip` baseline (2026-11-26) SHA-256 `7f9e38cfa258b126e79f647909fc8658dec0508ee501f9054fe3c050d3df5641`; ZIP CRC passed, 4,971 entries. Static inspection confirms red-color call is present. Owner confirms it works in game.

The assistant did not independently assemble/build an APK. Runtime acceptance is based on owner confirmation.
