# Cold start: Forge + ItemManager

**Updated:** 2026-12-16  
**Repository:** `lamrofen89-netizen/exiled-kingdoms-mod`  
**Branch:** `main`

This file supplements the main project cold start. It is the recovery entry point for Forge and ItemManager decisions.

## Start with these documents

1. [Forge consolidated decisions](../Кузница/README_DECISIONS_2026-12-16.md)
2. [ItemManager consolidated decisions](ITEMMANAGER_DECISIONS_2026-12-16.md)
3. [Forge roadmap](audits/FORGE_ROADMAP_2026-11-26.md)
4. [ForgeUpgradeData Java Port v3 audit](audits/FORGE_UPGRADE_DATA_JAVA_PORT_V3_2026-11-27.md)
5. [ItemManager architecture](ITEM_MANAGER.md)
6. [ItemManager audit archive](itemmanager-audit/README.md)
7. [ItemManager change ledger](itemmanager-audit/PATCH_CHANGE_LEDGER.md)

## Accepted Forge state

- Forge Core closed and user-confirmed.
- Forge Badge System v1.2 closed and user-confirmed.
- ForgeUpgradeData Java Port v3 Production Clean user-runtime-confirmed stable.
- Per-instance Forge level read/write confirmed; level cap 6.
- Accepted UI stat scope: Armor and Damage only.
- Forge state is per InstanceId, not per itemId.
- No InstanceId creation from UI/render/diagnostic paths.
- Do not reopen accepted core absent regression.
- Next planned research: elemental damage/resistance source audit. No formula/balance decision has been approved.

## Accepted ItemManager state

- ItemManager is the canonical physical-item identity/ownership foundation.
- Preserve InstanceId across transfer, owner binding, save/load and restore.
- Physical stackability is distinct from InstanceId eligibility.
- Accepted test set: MoveSlot, SwapSlot Type B, Hero Equip, Transfer Core, ClearSlot, Lifecycle save/load, Forge status read/write.
- Log 21 accepted 60/60 record restore consistency.
- Cooldowns accepted: shared per-character consumable cooldown, separate Hero/Companion clocks; WAND excluded, SCROLL included.
- Do not repeat accepted tests or alter cooldowns absent regression.

## Current task boundary

The most recent task before this handoff was Owner Migration outcome diagnostics. Log 3's 78 balanced cycles showed hooks/snapshots, not the actual number of migrated records. The candidate `OwnerMigration_OutcomeDiagnostics_v1.zip` adds outcome metrics but is not assembled or runtime-tested. Do not label it production-integrated.

## Treluz reference boundary

The user requested a full audit of `treluz.mod.TreluzUpgrade` from `Exiled-Kingdoms-Multiplayer-3.2_src.zip`, to be documented in Forge for selective future adoption. Preserve the architectural lesson: use InstanceId/ItemManager for independent physical items; do not copy itemId-keyed storage. The exact method-level audit should be reopened from the supplied archive before implementing any Treluz-derived behavior. Historical notes about `EkFeat`, `EkUpgradeButton`, `DoUpgradeClick`, `item_upg_<itemId>`, +6 cap and resource-check duplication are recorded in the Forge decision README with an explicit evidence limitation.

## Hard rules

- Current supplied Smali archive is authoritative. Record its exact SHA-256 before changes.
- Python for Smali inspection and patching.
- Prefer new helper classes/minimal hooks; preserve original logic.
- No D8.
- Check register limits, literals, labels, method structure, invoke words, wide pairs and ZIP integrity.
- Patch ZIPs only changed/new files plus README.
- Separate static checks, assembly, APK build and runtime testing.
- User performs game/device tests; provide focused steps and analyze supplied logs.
- Do not claim GitHub writes or runtime validation unless the tool result confirms them.
