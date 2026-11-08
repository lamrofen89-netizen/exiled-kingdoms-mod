# Patch archive index

This directory contains patch documentation and, when uploaded, patch archives. Each archive must be checked against its stated base before installation.

## Documented patches

| Patch | Status | Documentation |
|---|---|---|
| `ItemManager_Companion_Sale_SlotMove_patch_v2.zip` | Installed by user; partial runtime confirmation | [v2 patch notes](ItemManager_Companion_Sale_SlotMove_patch_v2.md) |
| `HeroToCompanion_IdentityTransfer_patch_v1.zip` | Superseded; experimental baseline | [v1 patch notes](HeroToCompanion_IdentityTransfer_patch_v1.md) |
| `HeroToCompanion_IdentityTransfer_patch_v2.zip` | Static correction prepared; APK build/runtime test pending | [v2 patch notes](HeroToCompanion_IdentityTransfer_patch_v2.md) |

**Binary archive status:** Patch ZIPs have been inspected locally, but the binary ZIP files themselves have not yet been uploaded to this repository. The notes record their local SHA-256 values and exact file lists. Do not mistake documentation presence for an available download.

## Excluded from repository

- Full `smali.zip`: contains the complete decompiled game tree and is intentionally not mirrored.
- Raw debug logs: retained locally for targeted analysis; not uploaded by default.
- `CompanionBagTransferBridge_patch_v1.zip`: superseded by the later v2 companion/sale/slot-move patch.

## Patch naming

Use descriptive names with feature, behavior, version, and date where useful. Keep patch-specific Markdown next to the archive.
