# WeaponFX Stage27 R1 diagnostics v1 — 2026-12-05

## Source baseline

Inspected user-uploaded `EK ENB 3.0_src.zip`.

- SHA-256: `facced6cc8bbbf1bc0c1d30e60fb934c39fe29dccc032fcdcec36bdda6c53375`
- 5,062 ZIP entries.
- ZIP CRC: PASS.
- This is a new inspected source snapshot and is not assumed byte-identical to earlier Stage27 R1 baselines.

## Findings

1. `WeaponFXLayerProbe.inspect()` dispatches Shortbow through its dedicated male-only branch, Zweihander through its dedicated male-only branch, and other `mainhand_*` keys through the generic resolver.
2. Generic dispatch is dependent on exact `CharacterSheet.A()`, gender-derived expected AnimationSet key, and the actual AnimationSet name at the current `spriteIndex` slot.
3. `WeaponFXAssetResolver.matchesSlot()` logs only the first mismatch globally. Existing generic probe logging is also global, so a first weapon can consume the diagnostic marker and hide later weapon-specific routing evidence.
4. Both `WeaponFXGenericLayerRenderer` and `ShortbowFireRenderer` caught `Throwable` but discarded the exception, logging only a generic message.
5. `WeaponFXTemplateResolver.resolve()` returns an alias when present and otherwise falls back to the original path. Its mapping table alone does not prove that the renderer route reaches the resolver.

## Diagnostic-only patch

Archive: `WeaponFX_Stage27_R1_Diagnostics_v1.zip`

SHA-256: `81560702b3c4ee7df4fb1563933f251e8f42a285bced27e6112a355de3a25b22`

Files:
- New `WeaponFXDiagnostic.smali`: deduplicated per-key diagnostics and full Throwable stack trace logging through the existing WeaponFX logger.
- `WeaponFXLayerProbe.smali`: logs candidate weapon key, gender, sprite slot, and resolver result for generic mainhand candidates.
- `WeaponFXGenericLayerRenderer.smali`: full exception details in the catch path.
- `ShortbowFireRenderer.smali`: full exception details in the catch path.
- README.

No mask geometry, WFXM data, template aliases, frame mapping, particle behavior, or renderer routing is changed.

## Static validation and limits

- Patch ZIP CRC: PASS.
- Duplicate labels: none in changed Smali files.
- Branch targets: all resolved in changed Smali files.
- Method/end-method counts: balanced.
- No Smali assembler or Apktool executable was available in this environment, so assembler validation was not performed.
- No APK build, install, launch, or device test was performed.
- Treat this as a diagnostic candidate only, not a confirmed installable APK patch.

## Next runtime capture

After applying the patch and rebuilding, capture a fresh `Download/Log_ek/WeaponEnchantmentFX_log.txt` while visibly equipping/using Longbow and Wand separately. The required markers are:

- `STAGE27_R1_DIAG probe weapon=... gender=... spriteSlot=...`
- `STAGE27_R1_DIAG resolver weapon=... result=...`
- Full stack trace after any `FXGENERIC ERROR` or `FXBOW ERROR`.

Do not change mask geometry or aliases until the new log identifies whether the failure is dispatch, AnimationSet slot matching, template resolution, mask decode, or particle rendering.
