# ItemManager F-016 — diagnostic patch v1.1 and current test plan

**Date:** 2026-11-21  
**Finding:** F-016 — missing reverse reconciliation between physical inventory slots and ItemManager records.  
**Status:** OPEN. Diagnostic patch v1.1 prepared; waiting for user build and runtime logs.

## Current source baseline

The latest source used for patch preparation is the user-supplied `smali.zip`:

- SHA-256: `c17d28558ca8ceef385767630e240e2d658cdd213f91947da9c612ff5b9380e9`
- 5,645,526 bytes; 4,943 ZIP entries; 4,726 Smali files; ZIP CRC passed.
- Current `ItemManagerPhysicalAudit.smali` SHA-256: `d0633885da8b05c2e33deb722d72c7868a0b99e36f3bd372f3abaf7cf7e0024e`.

The current source has the read-only bag/equipment audit implementation and existing callsites in Hero/Companion bridges, but `enabled` is false by default. The patch enables the audit and adds a check for non-positive InstanceIds. It adds no new hooks.

## Runtime evidence carried forward

### Log 14

The 2026-11-21 Log 14 audit recorded five successful load cycles and ten save writes, with no capture skips or detected fatal/exception markers. A save capture included 44 Companion ItemRecords across Amarisa, Grissenda, Adaon and Hirge. Later successful-load snapshots contained all four companion owner tokens and their physical `Items`/CharacterInventory bindings.

This is strong evidence for persistence and post-load physical binding of the four companion owners. It is not a complete one-to-one reconciliation of every physical slot and every ItemRecord, so it does not close F-016.

### Logs 16/17 historical evidence

The repository's separate Log 16/17 audit records empty Companion bag slots retaining ItemRecords through a full process stop/restart. Those logs were produced against source archive SHA `6f926d50c869bb1142afd9e6e84673ddb6dece8e10b4cd1fa4922ba326ceaba8`, not the current `c17d285...` base. Preserve them as runtime evidence for that tested build; do not silently attribute them to the current source.

The current `c17d285...` source's `auditBag()` invokes `auditSlot()` for each of the 20 bag slots, including physically empty slots. The diagnostic remains disabled by default until the v1.1 overlay is applied.

## Patch v1.1

- ZIP SHA-256: `b9edc70825546d4b9d3a4234840e352fa0cb1b42b97f19a8b0d7dd4e0b22dc33`
- Payload SHA-256: `3d93bf3f99f9fbc763774059cabcba09c0f7c0dbe4e17995255f3226c12a194f`
- One replacement: `smali/net/fdgames/mod/ItemManagerPhysicalAudit.smali`.
- The originally uploaded v1 ZIP SHA-256 `0d6a5b99c5d70deffff9af1daf19f02d78de51363a28b31fb690cc6b537207ec` is withdrawn because its InstanceId status branch was inverted. Install v1.1 only.
- Static verification: exact method/field references checked against the base; existing hook callsites confirmed; method-scoped labels and register bounds checked with Python; branch truth table checked; ZIP CRC passed.
- No Smali assembly, Apktool build, APK install or runtime test has been performed by the maintainer.

See [patch notes](../../patches/ItemManager_F016_Consistency_Diagnostics_patch_v1_1.md).

## What the diagnostic can establish

For each scanned physical slot it reports physical itemId, ItemRecord itemId, InstanceId and status. Adjacent `IM_SLOT` lines include owner token and physical object identity.

Important statuses:

- `RECORD_MATCH`: matching physical/record itemId and positive InstanceId.
- `INVALID_INSTANCE_ID`: matching itemId but zero/negative InstanceId.
- `RECORD_ITEM_MISMATCH`: physical itemId differs from the record.
- `ORPHAN_RECORD_EMPTY_SLOT`: record exists but physical slot is empty.
- `MISSING_IDENTITY_RECORD`: eligible equipment item has no record.
- `STACKABLE_NO_RECORD`: expected for stackable items.

The scan is read-only. It does not clear or create records and does not change item movement.

## Test matrix

1. Hero: open backpack and equipment; collect all 20 bag slots and 12 equipment slots.
2. Amarisa: backpack/equipment scan, at least one bag move, equip and unequip.
3. Grissenda: same abbreviated scan and one equip/unequip.
4. Hirge: same abbreviated scan and one equip/unequip.
5. Adaon: same abbreviated scan and one equip/unequip.
6. Save, fully close the game, reload, and repeat the scans.
7. Preserve the complete log, not only filtered mismatch lines.

The user has already performed the inactive-companion save/restart/recruit sequence repeatedly in earlier test sessions. Do not request that entire scenario again. The new test should focus on collecting a full physical/record snapshot for each owner and checking whether unexplained stale records remain on the current source.

## Analysis rules

- Distinguish separate physical `Items` objects even when they resolve to the same OwnerToken.
- Do not assume a slot number alone identifies a bag/equipment role; use the caller stage, object class and object identity.
- Do not classify duplicate InstanceIds as corruption until legitimate aliases and multiple physical containers are ruled out.
- `STACKABLE_NO_RECORD` is not a defect.
- No automated global enumeration of every record and no automatic duplicate counter exists in v1.1; cross-container duplicate analysis is performed against the full log.
- Do not install the withdrawn v1 ZIP.
- Do not mark F-016 closed until all logged physical slots and records have been reconciled and all unexplained mismatches are zero.

## Next step

The user is preparing the in-game tests with v1.1. The next evidence artifact is the complete `item_manager_debug.txt`; then run a Python reconciliation grouped by owner token + physical object identity + slot role, and report exact counts and any exceptions.


## Final disposition — Log 21 (2026-11-22)

The planned all-owner physical reconciliation has now been completed. Logs 19/20 establish exact equality between the 60-record save capture and restore snapshot. Log 21 follows the load and checks Hero plus Amarisa, Grissenda, Adaon and Hirge. All 60 restored InstanceIds are positive and unique; the observed physical bag/equipment slots match their ItemRecords. No invalid InstanceId, empty-slot orphan record, itemId mismatch or missing eligible record was reported.

**F-016 CLOSED for the accepted state.** The diagnostic overlay served its purpose as temporary test instrumentation. It is not a permanent runtime requirement. Do not repeat the full scan unless a new reproducible consistency defect appears. See [the compact Log 21 acceptance record](ITEMMANAGER_LOG21_FINAL_PHYSICAL_CONSISTENCY_2026-11-22.md).

