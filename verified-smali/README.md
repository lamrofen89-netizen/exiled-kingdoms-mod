# Verified Smali components

This directory stores selected Smali source components with documented static checks and runtime evidence. It is not a complete mirror of the game source and none of these files is a standalone patch.

## Source baseline used for this update

- Archive: `smali(20261113-044839).zip`
- SHA-256: `6d4e0a1a1a747f42862a5954ade8a037d3785825f7e78d909dff7fbe6fee6700`
- ZIP entries: 4,918
- ZIP CRC: passed

The newly published class bodies were transcribed from this archive. Their executable Smali instructions were checked against the archive; comments/blank-line formatting may differ from the archive's raw bytes. The SHA-256 values below identify the source classes extracted from the archive, not the GitHub text blobs.

## Components

| File | Current-baseline source SHA-256 | Evidence and limits |
|---|---|---|
| `CompanionBagTransferBridge.smali` | `014065af747db027b33e81e0406ca990d3ef23cc8eeddfb8ceadbdc7f4becf96` | Two Companion → Hero non-stackable transfers preserved InstanceId in runtime tests. |
| `HeroToCompanionTransferBridge.smali` | `fe3da98d9c5149ac42075d2d50ace6c2f9c7643c508fa7fe07f2da4345c997b1` | Runtime-confirmed in the earlier HookRestore test: 4/4 Hero → Companion transfers, including cases that required creating the source identity. This is not a blanket test of every companion, equipment slot, or save/load lifecycle. |
| `ShopSaleItemRecordBridge.smali` | `e2e10e3ec4bbbcb155cdb9966b14ec4656aea9a286b768c5f396bddd5ee858a1` | Log 6 confirms sale cleanup for a sold item with an existing non-zero InstanceId; other same-item records remained. Three purchases also received distinct IDs. |
| `ContainerToHeroTransferBridge.smali` | `2ec3aaf253033e407394c45055b83fd2e1b3c5bd07d3e90f2b56bba2510d03f6` | Log 23 confirms one tracked WorldContainer → Hero TAKE: itemId 107, InstanceId 531 remained 531 in Hero slot 9 before source removal. MapContainer tracked TAKE and broad edge-case coverage are not established by that log. |
| `GroundLootCapacityGuard.smali` | `c2c29b42e82bf2c009247d5a1c4915a84bf0c21c1d20b49a766d119d686678b8` | Log 66 and the user's in-game confirmation establish the manual drop guard: at 20 occupied nearby Ground Loot slots, the grimoire warns and refuses the drop. This does not restrict automatic TAKE ALL overflow. |
| `ContainerOwnerBindingBridge.smali` | `90f296c7ae95584a256ccfeb3bd3139761dfddae74380adddc9cd8c24189d29b` | Log 18 confirms canonical OwnerToken resolution for the tested MapContainer and WorldContainer objects (22 MapContainer and 50 WorldContainer owner-token observations; no RAW window owner and no mismatch). It does **not** prove successful ItemRecord transfer or save/load identity continuity. |

## Existing companion bridge

### CompanionBagTransferBridge.smali

- Path in game source: `smali/net/fdgames/mod/CompanionBagTransferBridge.smali`
- Runtime evidence: two observed Companion → Hero non-stackable transfers preserved the same InstanceId.
- The helper is a source component; its caller hooks and dependencies must also be present.

## Deliberately excluded

### GroundLootBridge.smali

- Current-baseline SHA-256: `3c9f800e1db57e08cc1ed62222cc1bfbe995f21f57624ad8072105f2a8f23bf1`.
- `bindLoot(Loot)` binds the Loot Items object to its canonical Ground Loot owner but does not initialize missing ItemRecords for occupied non-stackable slots.
- Log 73 exposed the fresh-drop gap: Dagger of Poison (itemId 575) entered Ground Loot and then Hero inventory through TAKE ALL without an InstanceId.
- Do not list this class as fully verified until lazy identity initialization is integrated and runtime-tested.

### Other exclusions

- `TakeAllIdentityTransfer.smali`: the current TAKE ALL behavior has multiple confirmed scenarios, but the Log 73 audit exposed a fresh Ground Loot creation gap. Keep its status in the audit journal, not as a blanket verified component.
- `ContainerItemIdentityTransfer.smali`: static checks only; runtime test not confirmed.
- `GroundLootPickupBridge.smali`: a narrow monster-drop pickup case succeeded, but later diagnostics exposed a separate failure with a stale destination record. Do not label the complete bridge fully verified.
- `ItemStatusManager.smali` and `ItemOwnerRegistry.smali`: core shared classes with several confirmed paths and open lifecycle/cleanup questions. Their full current source is not mirrored here; use the exact current Smali archive as authoritative.
- `HeroItemManagerBridge.smali`, `HeroBackpackRemovalBridge.smali`, equipment hooks, and other diagnostic helpers are excluded unless their exact current behavior has a specific completed runtime confirmation.

## Verification rules

1. Extract each candidate from the exact current Smali archive.
2. Record archive filename, archive SHA-256, and extracted class SHA-256.
3. Distinguish static inspection, runtime-confirmed behavior, and untested edge cases.
4. Do not call a component fully verified when only one narrow behavior has runtime evidence; state the scope explicitly.
5. Never imply a helper is a standalone patch. Its integration hooks and dependencies matter.
6. When byte-for-byte fidelity is required, publish the raw extracted class without editing comments or formatting and verify the GitHub copy against the extracted bytes.

GitHub deobfuscation and decompiled repositories remain reference material only. Current target Smali is authoritative for signatures and compatibility.
