# Ground Loot / ItemManager audit v4 (historical)

> **Historical reference only.** This audit used an older Smali base and older runtime evidence. It is not the current project status. For current findings, read [PROJECT_STATUS.md](../PROJECT_STATUS.md) and [ITEM_MANAGER.md](../ITEM_MANAGER.md). Recheck all signatures and behavior against the current Smali archive before using any implementation detail.

Original source document: `README_GroundLoot_ItemManager_Audit_v4_clean.md`, dated 2026-11-08.

## Historical base used by that audit

- File: `smali.zip`
- Size: 5,562,317 bytes
- SHA-256: `d94adcd0f6d23d27b539f7a1924e033955b24cb49aab0b821f953ec6e938dbd0`
- 4,679 Smali files / 4,896 ZIP entries.

This is **not** the current baseline. Current baseline recorded in PROJECT_STATUS.md is SHA-256 `a5254b6e57e6d17835d97257415938d803ebb28c37f6abd8227dbc339d6328b6`.

## Historical scope and conclusions

The v4 document focused on preserving ItemRecord / InstanceId for non-stackable items during hero/companion drop and Ground Loot pickup. It documented a narrow `GroundLootPickupBridge` design for `GROUND_LOOT` → hero backpack and explicitly rejected turning that bridge into a universal transfer mechanism.

The v4 document reported Drop from hero and Grissenda and single-item Ground Loot Pickup as confirmed in its then-current logs. It listed full-backpack pickup safety, MapContainer/WorldContainer owner binding, persistence/rebind, and companion Exchange as unresolved at that time.

## Use restrictions

- Treat line numbers and method locations as historical.
- Do not carry forward old unresolved/confirmed labels without checking newer logs.
- Current Smali is authoritative over this historical note.
