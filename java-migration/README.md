# Java migration checkpoint: ForgeUpgradeData

**Date:** 2026-11-26  
**Source Smali SHA-256:** `667667ee2147d11895c771d87472844435d4bf0f0ea0216c164738796c4f77ad`  
**Archive:** 4,979 entries / 4,761 Smali files; ZIP integrity verified.

## Ported component

`net.fdgames.mod.ForgeUpgradeData` was ported to pure Java in package `net.fdgames.mod.forge`.

The port preserves the verified Smali contract:

- Status key `FORGE_UPGRADE_LEVEL`; valid levels 0..6.
- Read-only `getLevel`: checks owner/item eligibility and an existing InstanceId; does not create an identity.
- `setLevel`: validates owner, equipment item, InstanceId eligibility, level bounds; obtains an InstanceId and writes permanent status (`expiresAt=0`).
- `clearLevel`: removes only the upgrade status and does not create identity.
- `getArmorLevel`: returns 0 when the armor bonus is non-positive; otherwise delegates to read-only level lookup.
- Values below zero read as 0; values above 6 are clamped to 6, matching the source helper.

## Architecture

The Java core is Android/libGDX-free and receives an `ItemManagerAccess` adapter. The adapter contract must be implemented by the DEX integration layer; this port does not yet bind directly to Smali ItemStatusManager APIs.

## Tests

`ForgeUpgradeDataTest` covers read-without-identity-creation, existing identity/status reads, lower/upper value behavior, write validation, eligibility rejection, clear behavior, and armor gating.

The full Java smoke suite was compiled with `javac -source 8 -target 8` and run locally:

- ForgeParameterCoreTest — PASS
- ForgeUpgradeStateTest — PASS
- ForgeUpgradeDataTest — PASS
- ModuleRegistryTest — PASS
- ModuleRegistryLifecycleTest — PASS

Only Java compilation/unit-smoke tests were run. No DEX conversion, Apktool build, APK packaging, install or game runtime test.

## Next migration step

Implement the ItemManager adapter/bridge for this core using the exact current Smali API. Keep reads non-creating, use canonical ItemManager slot codes (backpack 0..19, equipment 100..111), and verify the owner/slot/itemId triple before any mutating operation. Do not duplicate status storage or create identities from presentation paths.


## First runtime integration candidate — 2026-11-26

A concrete adapter was added at `ForgeItemManagerAdapter.java` and statically checked against the exact current Smali API. Integration candidate v1 retains the original public Smali `ForgeUpgradeData` API and delegates its four operations to the Java core. The replacement Smali payload and D8 packaging script are recorded under `java-migration/integration/ForgeUpgradeData_JavaIntegration_v1/`.

**Status:** Java compile/link tests PASS. Exact ItemStatusManager signatures verified. D8 unavailable in the current environment, so classes4.dex has not been produced; no APK build, injection, installation, or game runtime test. Do not install the Smali delegate alone, because it references Java classes that must be packaged into classes4.dex first.

Next: produce classes4.dex using Android SDK D8, inject without overwriting existing dex files, build/install, then perform the staged runtime checklist in the integration README. First runtime test is read-only Forge UI display; mutation/save-transfer tests follow only if that passes.


### Final candidate package details

Final patch ZIP SHA-256: `fc7f9ea1c328731b570066526f5ea613ca1e42e65323581f8e134a698afe4ef0`. ZIP contains the Smali delegate at the correct project-root path and the corrected D8 batch script. Java compile/link tests passed. D8/APK/runtime remain pending. Do not install Smali delegate alone.


## Migration sequencing update — 2026-11-27

The Java migration is now the active infrastructure work. **ItemManager first**, then remaining Forge Java components, then the elemental damage/resistance feature. The existing ForgeUpgradeData Java port and integration candidate are accepted as prior work, but D8/classes4.dex and APK/runtime integration remain pending as documented above. ItemManager source audit: [dated audit](../docs/audits/ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md).

## IM-J1 ItemManager state-core prototype

New isolated Java prototype: `src/net/fdgames/mod/itemmanager/ItemManagerStateCore.java`, test `test/net/fdgames/mod/itemmanager/ItemManagerStateCoreTest.java`. Compilation and 30 smoke checks passed. It is not integrated, DEX-converted or APK/runtime-tested. Read the [dated source audit](../docs/audits/ITEMMANAGER_JAVA_MIGRATION_AUDIT_2026-11-27.md) before extending it.

**Updated IM-J1 tests:** 30 smoke checks PASS. The prototype preserves the current distinction: itemId <= 0 returns null without clearing, while positive identity-ineligible itemIds clear the slot record even on read.

### IM-J1 validated transfer update

Added `transferSlotIfMatches` with the physical destination itemId supplied by the adapter. 44 smoke checks PASS. It rejects mismatched/missing source records and occupied destination records; stale destination replacement requires physical confirmation. It moves the source record unchanged. This method is not integrated into game code.

### IM-J1 validated swap update

Added `swapSlotsAcrossOwnersValidated` mirroring current Smali: physical itemIds validate each record independently; stale mismatches clear; matching records move; same-owner exchanges are supported. **51 smoke checks PASS**. Owner resolution and physical item lookup remain adapters.

## IM-JA3 MoveSlot integration candidate — 2026-11-27

Prepared a candidate delegate for the existing synchronized Smali `ItemStatusManager.moveSlot(Object,int,int)` operation. It retains the Smali facade's owner resolution and diagnostics and moves the exact existing record reference through the shared `owners` map. It does not introduce a parallel state store.

- Candidate ZIP SHA-256: `8e496c0dc64c4b90268d42104b6f589ca408bb1ca3edaf8c764c3867f18673e4`
- Standalone compile/test: **9 checks PASS**; static source checks PASS; ZIP CRC PASS.
- D8 unavailable here; classes4.dex, APK integration/build, install and runtime testing are not done.
- This is the first operation-specific integration candidate, not a production patch. See the archive README for build steps and limitations.


## ItemManager Java migration: IM-JA3 MoveSlot candidate (2026-11-27)

A narrow candidate delegates only `ItemStatusManager.moveSlot(Object,int,int)` to a Java adapter while retaining the synchronized Smali façade, diagnostics, owner resolution and existing shared map.

- Current source archive has only `smali/` and `smali_classes2/`; the next DEX slot is **classes3.dex**. Verify that the target APK has no existing classes3.dex before injection because the APK itself was not part of the source archive.
- Corrected candidate ZIP: `ItemManager_IMJA3_MoveSlot_IntegrationCandidate_classes3.zip`.
- SHA-256: `70e9d730716de918fde409895fe1a3f1fc5cf060d0ac83a21f9d1e5668b3a468`.
- Java standalone test: 9 checks PASS; static checks and ZIP integrity PASS.
- D8/DEX generation, APK build, installation and runtime testing are not performed.
- Full checkpoint: [IM-JA3 DEX slot correction audit](../docs/audits/ITEMMANAGER_IMJA3_MOVESLOT_DEX_SLOT_CORRECTION_2026-11-27.md).
