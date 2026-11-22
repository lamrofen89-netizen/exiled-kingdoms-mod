# Forge diagnostics patch v1 — ItemManager selection/status trace

Date: 2026-11-22

## Artifact

- ZIP: `Forge_Debug_Diagnostics_patch_v1.zip`
- ZIP SHA-256: `3ac1f13df9c4e7746081693e2f1e493376577ea0e7c9c2cb7c69949da0ce675a`
- Preparation base archive SHA-256: `ed6e20a1ca6768cb1a9fed723e62e3f591811f4714f23854fb7d1caa7d601349`
- Files: 3 (two replacements, one new helper)
- Output: `Download/Log_ek/forge_debag_N.txt` (next available number)

## Instrumentation

- `ForgeSelectionBridge.beginSelection()`: selection mode begins.
- `GrimoireGearV5.confirmForgeSelection()`: tap reached the confirm handler; selected area/index/itemId and capture result.
- `ForgeSelectionBridge.capture()`: owner runtime class, slot, itemId, capture accepted/rejected, captured InstanceId.
- `ForgeSelectionBridge.getLevel()`: owner slot/itemId/InstanceId and ItemStatusManager status value read by Forge.
- `ForgeSelectionBridge.upgrade()`: upgrade request argument, guard rejection, status write and immediate readback.
- `ForgeSelectionBridge.clearSelection()`: finish/clear event.
- `ForgeSelectionBridge.onGrimoireClosed()`: return from Grimoire to Forge.
- `ForgeDebugLog`: numbered UTF-8 log writer. It logs to a separate `forge_debag_N.txt`, not ItemManager's existing diagnostic file.

## Important source finding

In the preparation source, the status key `FORGE_UPGRADE_LEVEL` is referenced only by `ForgeSelectionBridge` and the otherwise-unreferenced `ForgeUpgradeData` helper. No Grimoire code reads this key, and no Grimoire item-icon badge renderer reads it. Therefore the current source has no route to transfer/render the per-instance upgrade badge in the Grimoire. The diagnostics will establish whether the ItemManager status is written and can be read back; a separate integration patch will still be required to render the badge.

The Forge panel's current characteristic preview checks `Rules.Item.armorBonus` and `Rules.Item.damageBonus`. A selected weapon whose relevant damage is represented by other fields can therefore display “Нет параметров для улучшения”. The new log does not alter this preview or any stats.

## Safety / validation

- ZIP CRC passed.
- File scope checked: only the two hooks and new logger.
- Static method/label review performed.
- No Apktool/DEX assembly was available in this environment; no APK build or runtime test is claimed.
- This is diagnostics only. It does not alter upgrade mechanics, ItemManager records, stats, or Grimoire visuals.
