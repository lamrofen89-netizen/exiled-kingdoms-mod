# WeaponFX Shock identity bridge candidate — 2026-12-07

## Source baseline

- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`
- 5,076 ZIP entries; Python ZIP CRC check passed.
- The archive supplied earlier in this conversation was reopened directly. No replacement upload was needed.

## Verified source contracts

- `Character.sheet` is a `CharacterSheet`.
- `CharacterSheet.inventory` is a `CharacterInventory`.
- `CharacterInventory.slot_mainhand:I` contains the current mainhand item ID.
- `HeroItemManagerBridge.sheetIndexToSlotCode(6)` maps sheet index 6 to ItemManager slot code 0.
- `HeroItemManagerBridge.sync(...)` adds `0x64` to equipment slot codes; mainhand ItemManager key is therefore 100.
- `ItemStatusManager.shouldSkipInstanceId(I)Z` is the identity-eligibility guard.
- `ItemStatusManager.getInstanceIdIfExists(Ljava/lang/Object;II)J` is present and calls `getRecord(..., false)`, returning 0 if no record exists. It does not create an InstanceId.

## Candidate artifact

- `WeaponFX_Shock_ItemIdentityBridge_v1_candidate.zip`
- SHA-256: `2c5437e3e7eca4b5c9b0afb9084a177fe45d172de826cb692eb6cb4966d90d60`
- Adds only `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXItemIdentityBridge.smali` and `README.txt`.
- New method: `getMainhandInstanceId(Character)J`.
- It reads `Character.sheet.inventory.slot_mainhand`, checks `shouldSkipInstanceId`, then performs the read-only lookup using slot key 100.
- Returns 0 for null/missing/ineligible/unregistered state. It never calls the creating `getInstanceId` method.
- This candidate is not yet wired into the WeaponFX renderer. It is an isolated bridge for review/integration.

## Important corrections from exact source inspection

- `WeaponFXLayerProbe.inspect(Character,...)` receives a Character, but the inspected implementation does not itself fetch or pass an InstanceId.
- `WeaponFXGenericLayerRenderer.draw(...)` has no InstanceId parameter.
- In the exact current `WeaponFXGenericLayerRenderer`, `:diag_empty_points` logs the empty mask and jumps to `:render_return`. Shock is not called on empty frames. A persistent Shock core therefore needs an explicit fade/update path for empty frames; a failed mask decode (`null`) must remain distinguishable from a valid empty frame.
- The bridge relies on the ItemManager owner binding already being established for the current CharacterInventory. If it is not bound or the record is absent, the method safely returns 0. No lazy binding or ID creation is performed during rendering.

## Static validation

- Python verified the archive SHA-256 and ZIP CRC.
- Python verified all referenced fields and method declarations against the archive.
- Python verified the mainhand slot mapping and equipment offset against `HeroItemManagerBridge.smali`.
- Candidate ZIP CRC passed.
- No Smali assembler was available in the environment. No Apktool/DEX build, APK installation, or device test was performed.
- Treat this as a source-verified candidate, not an integrated or runtime-accepted patch.

## Next steps

1. Decide and implement a safe per-render identity handoff from `WeaponFXLayerProbe` to Shock only. Avoid a mutable global current-item field unless the render-thread and reentrancy assumptions are explicitly verified.
2. Keep legacy Fire and Cold paths and the accepted v3.11 detached Shock bursts unchanged.
3. Add a Shock update/fade call on valid empty-mask frames; do not treat null decode as an empty frame.
4. Implement deterministic connected core geometry on real WFXM samples, keeping disconnected components separate.
5. Draw the cyan gradient underlay and persistent branch core before the existing detached burst layer.
6. Re-run Python descriptor/register/label/ZIP audits. User performs Smali assembly, APK build and device validation.
