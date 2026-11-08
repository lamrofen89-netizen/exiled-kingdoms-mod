# Patch archive index

This directory contains patch artifacts only. Each archive must be checked against its stated base before installation.

| Archive | Status | Notes |
|---|---|---|
| `ItemManager_Companion_Sale_SlotMove_patch_v2.zip` | Installed by user; partial runtime confirmation | Companion → Hero non-stackable transfers preserved InstanceId in two observed cases. Sale and internal move paths remain unverified by that log. |
| `HeroToCompanion_IdentityTransfer_patch_v1.zip` | Experimental / not confirmed | Prepared as additive to v2. Later runtime evidence still showed a Hero → Companion transfer losing identity; do not treat this patch as validated. |

## Excluded from initial repository upload

- Full `smali.zip`: contains the complete decompiled game tree and is intentionally not mirrored.
- Raw debug logs: retained locally for targeted analysis; not uploaded by default.
- `CompanionBagTransferBridge_patch_v1.zip`: superseded by the later v2 companion/sale/slot-move patch and not listed as a current release.

## Patch naming

Use descriptive names with feature, behavior, version, and date where useful. Keep patch-specific Markdown next to the archive.
