# Source baseline matrix

This file is the authoritative index of user-supplied Smali source archives. Historical subsystem notes may retain older hashes; use this matrix to identify the current working base.

## Latest supplied source archive — 2026-11-21 20:35

| Field | Value |
|---|---|
| Archive | `smali.zip` |
| Status | **CURRENT WORKING SOURCE BASELINE** |
| Size | 5,645,526 bytes |
| ZIP entries | 4,943 |
| Smali files | 4,726 |
| ZIP CRC | Passed |
| SHA-256 | `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9` |
| Provenance | User upload, 2026-11-21 20:35 local time |
| ItemManager VerifyError patch | Integrated; exact payload match verified |
| APK build | Not independently claimed by the maintainer |

### Delta from previous supplied archive

Compared with `smali.zip` SHA `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f` (5,642,710 bytes; 4,942 entries; 4,725 Smali files), the new archive has one added class and five modified classes:

| Change | Source path | SHA-256 in current archive |
|---|---|---|
| Modified | `smali/net/fdgames/mod/HeroEquipmentItemBridge.smali` | `6a9edfe6ce872a92c2c19874db3a82bec9806f0910112ad31234f05e1ca0ec3f` |
| Modified | `smali/net/fdgames/mod/ItemManagerPersistence.smali` | `849471d0aba10c12b9a48c4394022d7676c5eeb06a2cdb5d94312525f2aa119d` |
| Modified | `smali/net/fdgames/mod/ItemManagerTraceDiagnostic.smali` | `4af9248578f7d0e02c0d0375c5f942b8eaf66456701ad26ede6adb0538f800a4` |
| Modified | `smali/net/fdgames/mod/ItemOwnerRegistry.smali` | `852df78d7bd1669981d3c0c016f3a6b7e6eae096d39a5da39e68c286de96e31c` |
| Modified | `smali/net/fdgames/mod/ItemStatusManager.smali` | `8f2514b58f5836e9ce48448c0d98d01e9e4f995882898a5462ce7ec9996e339e` |
| Added | `smali/net/fdgames/mod/ItemManagerPhysicalResolver.smali` | `e91049b6a66e296c5d4caa4814546c0bd33b9558493a24984a6ba0e1a7291142` |

The `HeroEquipmentItemBridge.smali` payload matches `ItemManager_Physical_Consistency_Fix_v1_verify_crash_fix.zip` byte-for-byte. The remaining four modified files and the added resolver are the cumulative results of earlier ItemManager patches, not payloads of that one-file VerifyError patch. The project owner confirms these changes and their effects were already reviewed and tested in the preceding project conversations. They are accepted current-source changes; do not reopen their acceptance tests or treat them as unexplained additions without new contradictory evidence.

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


## Project owner clarification — cumulative patch verification and current baseline (2026-11-21)

The project owner confirms that the patches represented by the changes in this archive were discussed and validated in the current and preceding project conversations. The changed files must therefore **not** be treated as unexplained/unreviewed additions, and their already-confirmed behavior must not be sent back through the same acceptance tests without a new regression or contrary evidence.

The current archive is the cumulative source state after those patch integrations. Historical patch ZIPs remain useful for provenance and rollback, but must not be reapplied when their changes are already present. The exact current source hash and the file-level delta are recorded in this matrix.

This owner confirmation records prior validation; it does not claim that the maintainer independently assembled an APK from this archive. Static archive integrity and byte-for-byte patch matching remain separately recorded.


## Project owner clarification — cumulative patch verification and current baseline (2026-11-21)

The project owner confirms that the patches represented by the changes in this archive were discussed and validated in the current and preceding project conversations. The changed files must therefore **not** be treated as unexplained/unreviewed additions, and their already-confirmed behavior must not be sent back through the same acceptance tests without a new regression or contrary evidence.

The current archive is the cumulative source state after those patch integrations. Historical patch ZIPs remain useful for provenance and rollback, but must not be reapplied when their changes are already present. The exact current source hash and the file-level delta are recorded in this matrix.

This owner confirmation records prior validation; it does not claim that the maintainer independently assembled an APK from this archive. Static archive integrity and byte-for-byte patch matching remain separately recorded.


## Additional patch lineage verification — 2026-11-21

The current archive also contains the exact three-file payload from `ItemManager_Diagnostics_Audit_patch_v2.zip` (ZIP SHA-256 `2bf3fae42bb9fa79bbdd30416859770e166b9430dd9afb7f193e33660ab34b46`): `ItemManagerPhysicalAudit.smali`, `CompanionQuickbarHooks.smali` and `CompanionQuickbarDebugLog.smali`. Diagnostics v1 is superseded. Compared with the 15:18 baseline (`5c4056f60f7d1d8ce55433750c789c7d6fe55924bfe5e36406f524b3f649b876`), the current source has one added class and eight modified classes; compared with the 15:58 baseline (`70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`), it has one added class and five modified classes. These are cumulative patch-stage differences, not unexplained edits. See the [patch change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md) for artifact-level matching and supersession details.


## Pending F-005 patch overlay — not part of current baseline (2026-11-21)

`ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip` is a separate one-file candidate, not integrated into the current `smali.zip`. Current baseline `ItemManagerPersistence.smali` SHA-256: `849471d0aba10c12b9a48c4394022d7676c5eeb06a2cdb5d94312525f2aa119d`. Candidate payload SHA-256: `59400ea63bb8995f6b987b9e5aabeb94a283fc8784845f018a43a0ed650e6`. Patch ZIP SHA-256: `5302159f96edcd1b785e3a0aa1a7be4ea2d152b8a4660762a4e7656b745660e6`. Static validation only; do not treat the candidate as installed or runtime-tested. Current baseline hash remains `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.
