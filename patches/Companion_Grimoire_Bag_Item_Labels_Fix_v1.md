# Companion Grimoire backpack caption suppression patch v1 — 2026-11-21

## Purpose

The Companion Grimoire uses the same `GearSlotHaloDrawable` wrapper for equipment slots and backpack cells. The wrapper's empty-slot caption routine therefore also ran for backpack slot codes and drew equipment names over item icons.

This patch scopes caption rendering to equipment cells only.

## Change

- Equipment slot codes `200–211`: retain empty-slot captions, using the white font color already present in the accepted source.
- Backpack slot codes `300–319`: return before caption lookup/layout/draw, so no equipment labels are painted over backpack item icons.
- Halo rendering, item rendering, quantity labels, Quickbar behavior, inventory movement and ItemManager logic are unchanged.

## Exact source baseline

User-supplied `smali.zip` (2026-11-21, latest upload in the runtime-confirmation session):

- Size: 5,642,114 bytes
- ZIP entries: 4,941
- Smali files: 4,724
- ZIP CRC: passed
- SHA-256: `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`

## Artifact

- ZIP: `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip`
- ZIP SHA-256: `cc7ced894dad3ee71c02eab8eea4485f9e34af2f145fdfeb38a9cc3d12ff9af0`
- Exactly one replacement file:
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$GearSlotHaloDrawable.smali`
- Extracted file SHA-256: `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b`

## Validation and runtime status

- ZIP CRC passed.
- The extracted patch file matches the latest user-supplied Smali archive byte-for-byte.
- Static inspection confirms the equipment-only range guard (`200 <= slotCode < 212`) executes before caption drawing.
- **User runtime-confirmed:** the user reported that all behavior works. Equipment-slot captions remain visible and legible; the unwanted backpack captions are gone.
- Related previously confirmed behavior remains working: Hero and Companion halo; Hero and Companion occupied-cell Quickbar swap.
- No APK build is claimed.

## Patch lineage

- `Companion_Hero_Quickbar_Swap_and_Slot_Labels_patch_v3.zip` (SHA-256 `1aaa751af35732cdd0019a377ef0f0346dd52964acef221067af040ba5413426`) supplied the Quickbar swap and initial Companion slot-label/halo changes. Its three non-Drawable files still match the current source; its Drawable was subsequently revised.
- `Companion_Grimoire_White_Slot_Labels_patch_v2.zip` (SHA-256 `ca57af381006ad359c5e0290959135af9216a373727a1027bd0802e2833d5273`) was an intermediate attempt; the user reported no visible change. It is superseded by this patch.
- This patch is a replacement for the Drawable file only. Apply it after the v3 patch payload, or use the already integrated current source archive. Do not overwrite it with the older v3/v2 Drawable.
