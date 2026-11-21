# Source baseline matrix

This file is the authoritative index of user-supplied Smali source archives. Historical subsystem notes may retain older hashes; use this matrix to identify the current working base.

## Latest supplied source archive — 2026-11-21 15:58

| Field | Value |
|---|---|
| Archive | `smali(20261121-155808).zip` |
| Status | **LATEST USER-SUPPLIED SOURCE BASELINE** |
| Size | 5,642,710 bytes |
| ZIP entries | 4,942 |
| Smali files | 4,725 |
| ZIP CRC | Passed |
| SHA-256 | `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f` |
| Provenance | User upload in the current ItemManager physical-consistency work |
| Runtime note | The user-tested ItemManager VerifyError correction is a separate one-file overlay; it is not present byte-for-byte in this raw archive |

This archive supersedes the earlier same-day `smali.zip` baseline SHA `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876` (5,642,730 bytes). The two archives have the same 4,942 entry names; three Smali files differ. `HeroEquipmentItemBridge.smali` remains at SHA-256 `aeec913b23e9eee4703572837390db9c7964005bed10d9cff3451bee9b386677` in the new archive.

## User-tested ItemManager overlay (not yet integrated into the raw archive)

- Patch: `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip`
- ZIP SHA-256: `abff3a7b9e45c79747169039217ff3c7057c22425ab18c176f537522bc1a07b5`
- Payload: `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali`
- Payload SHA-256: `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f`
- User reports successful build/install and in-game validation. The corresponding post-patch archive has not yet been uploaded, so the raw source baseline and tested overlay must remain distinct.

## Previous frozen baseline — 2026-11-21

| Field | Value |
|---|---|
| Archive | `smali.zip` |
| Status | **PREVIOUS FROZEN BASELINE** |
| Size | 5,642,730 bytes |
| ZIP entries | 4,942 |
| Smali files | 4,725 |
| ZIP CRC | Passed |
| SHA-256 | `5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876` |
| Provenance | User upload in the 2026-11-21 radial cooldown confirmation session |
| Runtime note | User confirms radial consumable cooldown and preceding Grimoire behavior work |
| APK build | Not independently claimed by the maintainer |

This archive superseded the earlier same-day Grimoire baseline `8bf9ce46b097d79e734ec64f1c4e934856bc7ccabb3e2f67d16fe4d72796c5a3`.

## Immediate predecessor used to prepare the radial cooldown patch

| Field | Value |
|---|---|
| Archive | `smali(20261121-132513).zip` |
| Role | Patch preparation base |
| Size | 5,642,041 bytes |
| ZIP entries | 4,941 |
| Smali files | 4,724 |
| ZIP CRC | Passed |
| SHA-256 | `2c987ccee0a5768fd604d28e33da7802f3ac0c40777305bd096f8850a0f6d3bf` |

## Patch integration verification

`Consumable_Radial_Cooldown_patch_v1_1_register_fix.zip` (SHA-256 `d6234866dbef2c3cf7e5bddcd92e7acb9814ec7a90d6c0e2b84f25f39c242293`) contains four Smali payloads. All four were compared against the current frozen archive and match byte-for-byte:

| Source path | SHA-256 |
|---|---|
| `smali/e/a/a/CooldownRadialRenderer.smali` | `04378e585e57133d25b803a5b136bd8ea0093f1a84909fd4fb927c5f836faa3a` |
| `smali/net/fdgames/mod/CooldownCounterHooks.smali` | `3227d1e79b8211f4c91f952af6e485c3ea90208314528c53310762f1fedbc394` |
| `smali/net/fdgames/mod/CompanionCooldownCounterActor.smali` | `ad2a22f1e81e0f06151b3a699a591d7d27e8d6dd577dca6cb7b4969bef662668` |
| `smali/net/fdgames/UI/Windows/GrimoireGearV5$GearSlot.smali` | `f57998e6816d7effa4cca53d8fd613d34173ddce20f2bccb3fd149d835d5ddbb` |

## Baseline rules

1. A newly uploaded user archive supersedes the prior working baseline only after its hash and ZIP integrity are checked.
2. Preserve historical hashes and label their role; do not silently rewrite them as if they referred to the new archive.
3. Patch preparation base, frozen working baseline, and APK build identity are separate facts.
4. Exact patch-payload matches prove source integration, not APK build or runtime by themselves.
5. Keep raw APKs, proprietary assets, saves, credentials, signing keys and raw debug logs out of this repository.
