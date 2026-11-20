# Companion Grimoire drag feedback patch v1

## Base

- User-supplied `smali.zip`.
- SHA-256: `ad57b3770d7b3c7839e0bfa9f47e1e4dc77fbae949832e5f2effed24c6426145`.
- 4,940 ZIP entries; 4,723 Smali files; ZIP CRC passed.

## Artifact

- Local patch archive: `Companion_Grimoire_Drag_Feedback_patch_v1.zip`.
- SHA-256: `7cc0f2d78152ccd1a665a8f5568704bf16981133e1404e34f5208b358169d05a`.
- Contains only:
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5.smali`
  - `smali/net/fdgames/UI/Windows/GrimoireCompanionGearV5$BagDrag.smali`
- No new class dependencies.

## Changes

1. Replaces the retained pooled `InputEvent` with a stable `Stage` reference and scalar stage coordinates for equipment long-press Ghost creation.
2. Adds parent-owned drag feedback state (item ID + source slot code), separate from ordinary item selection.
3. Re-renders the existing equipment slots at drag start/end so `makeSlot()` can apply the existing `Rules.a()`, slot-type, ring, and two-handed offhand compatibility checks to the dragged item.
4. Adds cleanup for touch-focus cancellation.
5. Leaves the actual equip/unequip/move transaction methods and ItemManager calls unchanged.

## Static validation

- ZIP CRC passed.
- Exactly two replacement files.
- Method begin/end counts balanced.
- Branch labels resolved.
- Local register bounds checked; no out-of-range local registers found.
- Existing method signatures used for Stage, InputEvent, render and item compatibility were checked against the base archive.
- No Apktool assembly was run.
- No APK build, install, launch or runtime validation was performed.

## Runtime acceptance still required

- Drag a bag item toward equipment: only compatible empty equipment slots should light.
- Long-press an equipped item: Ghost appears at the finger and follows movement.
- Drop equipped item into an empty backpack slot: existing working unequip behavior and InstanceId must remain intact.
- Cancel a drag: Ghost and highlights disappear.
- Short tap/double-tap, Quickbar and ordinary bag movement remain unchanged.

This is a candidate patch. Do not label it runtime-confirmed until the above scenarios are tested.
