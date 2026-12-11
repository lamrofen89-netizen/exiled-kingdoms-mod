# WeaponFX Spirit Sacred Primitive Size v0.2.1 — 2026-12-11

## Baseline and status

The user confirmed that rolling back v0.3 restored functionality. The working baseline is the user-provided `EK ENB 3.0_src_back.zip`:

- SHA-256: `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94`
- 5,095 ZIP entries.
- Spirit classes match the backup baseline.
- v0.3 and v0.3.1 are excluded from the working state.

## v0.2.1 controlled visual experiment

Patch: `WeaponFX_Spirit_Sacred_Primitive_Size_v0_2_1_2026-12-11.zip`

SHA-256: `5ff73bf59d4fb11554f8698a8f9e0fc4d8746f637bb0649cb46f54f9d978d640`

Only one file is replaced:

`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritSacredPrimitiveAssets.smali`

The primitive draw method scales its existing size parameter by 1.3 before calculating width and height. Existing aspect ratios remain unchanged.

### Explicitly unchanged

- Particle count and pool capacity.
- Spawn cadence and attack cadence.
- Particle motion and lifetime.
- WFXM transformed-point selection.
- Sacred Core contour sampling stride.
- Burst count, scheduling and light lifecycle.
- Spirit ambient/local lighting.
- Fire, Cold, Poison and Shock.

No new helper class or asset is introduced.

## Validation and limitations

Static checks passed:
- One-file diff against the supplied backup.
- Existing method descriptor and `.locals 10` retained.
- Existing range-form `Batch.draw` call unchanged.
- No new register operands, labels or invoke calls.
- 1.3f constant encoded as `const v1, 0x3fa66666`, not `const/high16`.

Not performed:
- Smali assembly, Apktool/DEX/APK build.
- Installation or device test.

This is an isolated visual test. Keep the backup and rollback patch. First compare the same weapon/scene with the 30% primitive size increase. Do not combine with changes to emission density, Core stride or Burst until this test is confirmed.
