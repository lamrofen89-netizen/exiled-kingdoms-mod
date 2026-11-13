# Verified Smali components

This directory contains individual Smali components whose source has been checked against a specific project baseline and whose documented behavior has supporting static or runtime evidence. It is not a mirror of the complete Smali tree.

## Current baseline

- Archive: `smali(20261113-044839).zip`
- SHA-256: `6d4e0a1a1a747f42862a5954ade8a037d3785825f7e78d909dff7fbe6fee6700`
- ZIP entries: 4,918
- ZIP CRC: passed

## Published component

### CompanionBagTransferBridge.smali

- Path in game source: `smali/net/fdgames/mod/CompanionBagTransferBridge.smali`
- SHA-256 in current baseline: `014065af747db027b33e81e0406ca990d3ef23cc8eeddfb8ceadbdc7f4becf96`
- GitHub copy was compared using the Git blob hash and is byte-for-byte identical to the class in the current archive.
- Scope: tracked non-stackable Companion → Hero backpack transfer, preserving the existing InstanceId when the bridge's source/destination conditions are met.
- Important limitation: this class is a source component, not a standalone installable patch. Its hooks and dependencies must also be present in the target Smali tree.

## Components deliberately not added as verified in this update

### GroundLootBridge.smali

- Current baseline SHA-256: `3c9f800e1db57e08cc1ed62222cc1bfbe995f21f57624ad8072105f2a8f23bf1`.
- Static inspection confirms `bindLoot(Loot)` binds the Loot Items object to its canonical Ground Loot owner.
- It does **not** initialize missing ItemRecords for occupied non-stackable slots.
- Log 73 exposed the resulting fresh-drop identity gap (Dagger of Poison, itemId 575).
- Do not treat the proposed lazy identity initialization as implemented or verified until a patch is integrated and its runtime test passes.

### Other helper classes

Ground Loot capacity, TAKE ALL, and pickup helpers should be added here only with their exact current-baseline source and a concise evidence note identifying the runtime scenarios actually confirmed. Do not copy a historical patch version over a newer class or imply that a source snapshot proves every caller path.

## Verification rules

For every future addition:

1. Extract the class from the exact current Smali archive.
2. Record the archive filename and SHA-256.
3. Record the class SHA-256.
4. Compare the published copy byte-for-byte with the extracted class.
5. State whether evidence is static-only, runtime-confirmed, or both, and list the limits of that evidence.
6. Never describe the component as a standalone patch unless all required hooks and dependencies are included.

The GitHub deobfuscation and decompiled repositories remain reference material only. Current target Smali is authoritative for signatures and compatibility.
