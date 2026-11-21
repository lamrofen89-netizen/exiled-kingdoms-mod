# Companion Grimoire runtime confirmation and frozen Smali baseline — 2026-11-21

## User acceptance

The user installed the final backpack caption-suppression patch and confirmed: **“Супер. Все работает.”**

Accepted behavior:
1. Hero halo works.
2. Companion halo works.
3. Companion equipment-slot captions are visible and legible in white.
4. Backpack cells no longer show equipment-slot captions over item icons.
5. Hero Quickbar: tapping an occupied cell, then another occupied cell, swaps the bindings instead of unbinding one.
6. Companion Quickbar occupied-cell swap also works.

This closes the current reported Grimoire UI issues in this test scope. It does not imply every possible inventory/Quickbar edge case has been tested.

## Frozen source archive

Latest user-provided `smali.zip` in this session:

- Size: 5,642,114 bytes
- ZIP entries: 4,941
- Smali files: 4,724
- ZIP CRC: passed
- SHA-256: `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`

This archive supersedes the earlier 2026-11-21 source SHA `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8` for the current Grimoire source baseline.

## Exact source payload checks

The following source classes were hashed from the uploaded archive:

| File | SHA-256 |
|---|---|
| `GrimoireGearV5.smali` | `708312a85cd45441bd05f81bebafc5445a1ff6d7452132824d7814a1148c41c0` |
| `GrimoireCompanionGearV5.smali` | `080322e280d99de8c2c44e03bbac61e1fc6c2f75ba3865073a35b07e4d250af6` |
| `GrimoireCompanionGearV5$GearSlotHaloDrawable.smali` | `83406e6f2a809e321144cf53bf49bb1fccdfa79814090683af7ae8a5f131550b` |
| `CompanionQuickbarHooks.smali` | `616c56a93ec59576823cb977c8a5871180260a035126080566eb921a498fcf00` |

Patch comparisons:
- `Companion_Hero_Quickbar_Swap_and_Slot_Labels_patch_v3.zip` (SHA-256 `1aaa751af35732cdd0019a377ef0f0346dd52964acef221067af040ba5413426`): three files match current source exactly; the nested Drawable differs because it was revised by subsequent patches.
- `Companion_Grimoire_Bag_Item_Labels_Fix_v1.zip` (SHA-256 `cc7ced894dad3ee71c02eab8eea4485f9e34af2f145fdfeb38a9cc3d12ff9af0`): its single Drawable file matches current source exactly.
- `Companion_Grimoire_White_Slot_Labels_patch_v2.zip` (SHA-256 `ca57af381006ad359c5e0290959135af9216a373727a1027bd0802e2833d5273`): intermediate attempt; user reported no visible effect. Superseded.

## Final caption-scope logic

The current Drawable checks the slot code before doing any caption work:
- `200 <= slotCode < 212`: equipment slots; empty-slot caption is drawn.
- `300 <= slotCode < 320`: backpack cells; caption drawing returns immediately.

The current source also uses `Color.WHITE` for the equipment caption font. This does not change the halo or backpack item rendering.

## Validation boundary

- ZIP integrity passed.
- Patch payload/current-source byte comparison passed.
- Source archive hash and key class hashes recorded.
- User runtime confirmation recorded for the behaviors listed above.
- No Apktool build or APK build is claimed by this audit.

## Next step

Treat this Smali archive as the frozen control baseline for the next Grimoire task. Before any new Smali edit, inspect any newer user-uploaded archive and recompute its hash; do not edit against the superseded `6f926d50...` baseline.
