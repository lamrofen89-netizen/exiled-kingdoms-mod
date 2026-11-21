# ItemManager audit source-baseline matrix

**Updated:** 2026-11-19

## Current Smali source supplied in this conversation — 2026-11-21 20:35

- File: `smali.zip`
- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`
- Size: 5,645,526 bytes
- ZIP entries: 4,943
- Smali files: 4,726
- ZIP CRC test: passed.
- `HeroEquipmentItemBridge.smali` matches the VerifyError patch payload byte-for-byte.
- Five other ItemManager classes changed and `ItemManagerPhysicalResolver.smali` was added. See [the main source baseline matrix](../SOURCE_BASELINE_MATRIX.md) and [physical consistency audit](../audits/ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md).

## Previous Smali source supplied — 2026-11-21 15:58

- File: `smali.zip`
- SHA-256: `70024e0e8a51a588c2ea01697df5a5f81d8f67862d6f30094c0829f961f8824f`
- Size: 5,642,710 bytes
- ZIP entries: 4,942
- Smali files: 4,725
- ZIP CRC test: passed.
- This archive contains the pre-patch HeroEquipmentItemBridge and is the comparison base for the 20:35 source delta.

## Previous 2026-11-19 source archive

- File: `smali.zip`
- SHA-256: `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`
- Size: 5,629,305 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC test: passed.

The latest archive contains `Helpers/Serializer.smali` with SHA-256 `c01dabb31e059a5f4003ebe2854c8703d51afc8c7c91a062860d5559aaea36bb`, an exact match for the one-file payload recorded for `ItemManager_PostRestoreSync_F012_F017_patch_v1.zip`. The post-restore Hero sync and Ground Loot bind calls are therefore integrated in this archive. This confirms source integration only, not APK build provenance or runtime behavior for an APK built from this exact archive.

## Previous 2026-11-17 20:15 source archive

- Archive: `smali(20261117-201522).zip`
- SHA-256: `e4fc577c81c6161daa8ecd81893231d0d96601066654deaacbfa89af3c60cbfd`
- Size: 5,626,348 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC test: passed.

## Previous 2026-11-17 source archive

- SHA-256: `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`
- Size: 5,626,181 bytes
- ZIP entries: 4,936
- Smali files: 4,719
- ZIP CRC test: passed.

Log 4 remains runtime evidence for the APK used in that test. Do not automatically attribute runtime behavior to the latest archive without confirming the APK was built from it.

## Historical source described by the original Library audit set

The original passport and CORE audit document identify the audit source as:

- `smali(20261114-172043).zip` (the passport also associates the same source hash with `smali(20261115-004450).zip`)
- SHA-256: `1281c5f10079c48761756456b9c1bab6e669bb26e41c5b593502ab74e28720f0`
- Size: 5,618,137 bytes
- ZIP entries: 4,934
- Smali files: 4,717
- ZIP CRC test: passed.

The Library archive documents are historical snapshots tied to this earlier source baseline unless a document explicitly states otherwise. They were imported unchanged to preserve the audit trail. Do not cite their old Smali observations as current facts without checking the 2026-11-17 archive.

## Dated updates and attachments

The separately attached files dated 2026-11-17 have been retained in `adr/`, `updates/`, `roadmap/` and `chronology/`. Their contents and claims remain attributed to those source documents. This matrix does not assert that every statement in them was independently revalidated against the current archive.

The most recent explicit decision record is [InstanceId eligibility ADR v2](adr/ItemManager_ADR_InstanceId_Eligibility_2026-11-17_v2.md). The most recent roadmap snapshot is [v3](roadmap/ItemManager_Project_Status_Roadmap_2026-11-17_v3.md).

## Critical compatibility rule

The two source archives are different. A class/method/field observation, register layout, call path or patch compatibility claim from the historical audit must be rechecked against the current archive before implementation. The current uploaded Smali takes precedence over deobfuscation/decompiled references and older audit notes.

## Confirmed current principle

Physical stackability and InstanceId eligibility are distinct. Deepfrost Cognac (itemId 5037) is a confirmed non-stackable potion that must not be assigned an equipment InstanceId. The eligibility gate and physical merge checks must not be conflated. See the current cold-start handoff and the dated Cognac audit in `docs/audits/`.


## Owner confirmation — current cumulative ItemManager source (2026-11-21)

The project owner confirms that the ItemManager patches represented by the current source delta were discussed and tested in the preceding project conversations. The current `smali.zip` SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9` is the accepted cumulative source baseline. Do not reopen those completed patch checks absent new regression evidence. The one-file VerifyError patch matches byte-for-byte; the remaining changed files are later cumulative patch results, not payloads of that one-file patch.


## Owner confirmation — current cumulative ItemManager source (2026-11-21)

The project owner confirms that the ItemManager patches represented by the current source delta were discussed and tested in the preceding project conversations. The current `smali.zip` SHA-256 `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9` is the accepted cumulative source baseline. Do not reopen those completed patch checks absent new regression evidence. The one-file VerifyError patch matches byte-for-byte; the remaining changed files are later cumulative patch results, not payloads of that one-file patch.


## Pending F-005 patch overlay — not part of current baseline (2026-11-21)

`ItemManager_RestoreNull_Unknown_ClearRecords_patch_v1.zip` is a separate one-file candidate, not integrated into the current `smali.zip`. Current baseline `ItemManagerPersistence.smali` SHA-256: `849471d0aba10c12b9a48c4394022d7676c5eeb06a2cdb5d94312525f2aa119d`. Candidate payload SHA-256: `59400ea63bb8995f6b987b9e5aabeb94a283fc8784845f018a43a0ed650e6`. Patch ZIP SHA-256: `5302159f96edcd1b785e3a0aa1a7be4ea2d152b8a4660762a4e7656b745660e6`. Static validation only; do not treat the candidate as installed or runtime-tested. Current baseline hash remains `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`.


## F-016 diagnostics overlay — candidate only (2026-11-21)

- Base archive remains the current `c17d285...` source above; no new source archive was introduced.
- Current `ItemManagerPhysicalAudit.smali` SHA-256: `d0633885da8b05c2e33deb722d72c7868a0b99e36f3bd372f3abaf7cf7e0024e`.
- Candidate overlay: `ItemManager_F016_Consistency_Diagnostics_patch_v1_1.zip`, SHA-256 `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`; one replacement file. Payload SHA-256: `3d93bf3f99f9fbc763774059cabcba09c0f7c0dbe4e17995255f3226c12a194f`.
- v1.1 is not integrated into the current baseline. The original v1 ZIP (`0d6a5b99c5d70deffff9af1daf19f02d78de51363a28b31fb690cc6b537207ec`) is withdrawn due to inverted InstanceId classification.
- Static checks passed; no Apktool assembly or runtime confirmation. See [F-016 diagnostics audit](../audits/ITEMMANAGER_F016_DIAGNOSTICS_PATCH_V1_1_2026-11-21.md).


## 2026-11-22 — latest supplied source archive

- Archive: `smali.zip`
- SHA-256: `d36ea6a35033669396bff99f53dec82f48ff2c3edb93b916d34b6601c145abf9`
- Size: 5,649,474 bytes
- ZIP entries: 4,946
- Smali files: 4,729
- ZIP CRC: passed
- This is the latest user-supplied source baseline for preparing [ItemManager lightweight logging patch v1](../../patches/ItemManager_Logging_Lightweight_patch_v1.md). The logging patch is a separate, not-yet-integrated delta; do not treat its payload as already present in this archive.
