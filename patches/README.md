# Patch archive index

This directory contains patch documentation and, when uploaded, patch archives. Each archive must be checked against its stated base before installation.

## Documented patches

| Patch | Status | Documentation |
|---|---|---|
| `ItemManager_NoStackableInstanceId_guard_patch_v1.zip` | Installed by user; runtime-confirmed for blocking new stackable InstanceId creation in tested session | [v1 audit](../docs/audits/ITEMMANAGER_NO_STACKABLE_INSTANCEID_GUARD_v1.md) |
| `ItemManager_Companion_Sale_SlotMove_patch_v2.zip` | Installed by user; partial runtime confirmation | [v2 patch notes](ItemManager_Companion_Sale_SlotMove_patch_v2.md) |
| `HeroToCompanion_IdentityTransfer_patch_v1.zip` | Superseded; experimental baseline | [v1 patch notes](HeroToCompanion_IdentityTransfer_patch_v1.md) |
| `HeroToCompanion_IdentityTransfer_patch_v2.zip` | Static correction prepared; APK build/runtime test pending | [v2 patch notes](HeroToCompanion_IdentityTransfer_patch_v2.md) |

**Binary archive status:** Patch ZIPs have been inspected locally, but the binary ZIP files themselves have not yet been uploaded to this repository. The notes record their local SHA-256 values and exact file lists. Do not mistake documentation presence for an available download.

## Current source baseline

The owner explicitly authorized publication of the complete current Smali source tree to this private repository on 2026-11-09.

- Unpatched input archive: `smali.zip`, SHA-256 `d40da604bc23327ce596fc4bf7c19bcf9272d59902697baf6b4c55975929fb66`.
- Effective current archive: `smali-current-2026-11-09.zip`, SHA-256 `aa9e5dfe0270ee2bb88dee6e45ac6325f6661ef0155054ce2c32206ed0a8196f`.
- Effective archive contains 4,686 Smali files and overlays the v1 guard in exactly one file: `smali/net/fdgames/mod/ItemStatusManager.smali`.
- Effective archive is prepared and verified locally, but is not yet uploaded to GitHub.

## Excluded from repository

- Raw debug logs: retained locally for targeted analysis; not uploaded by default.
- APKs, proprietary game assets, saves, credentials, and signing keys.
- Superseded patch archives unless needed for historical reproducibility.

## Patch naming

Use descriptive names with feature, behavior, version, and date where useful. Keep patch-specific Markdown next to the archive.
