# WeaponFX Spirit v0.3 regression audit and rollback — 2026-12-11

## User-provided backup baseline

- Archive: `EK ENB 3.0_src_back.zip`
- SHA-256: `026db624ea7879ee07b347b772e00aeb80025fd3d051139210343db85afa8e94`
- ZIP entries: 5,095

## Exact comparison with the later uploaded source

Comparing every ZIP entry:
- Added in later source: `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXSpiritScale.smali`.
- Changed files: exactly three:
  - `WeaponFXSpiritRuntime.smali`
  - `WeaponFXSpiritSacredCoreRuntime.smali`
  - `WeaponFXSpiritSacredBurstRuntime.smali`
- No other files differed between the two archives.

## Confirmed v0.3 defects

1. `WeaponFXSpiritSacredCoreRuntime.draw()`: v2 receives the computed contour stride, then is overwritten with the X coordinate before the atlas primitive draw. The next loop iteration uses v2 as the divisor in `rem-int`. This is a confirmed register-lifetime/logic defect. v0.3.1 moved the stride to v13 and fixed this one issue only.
2. `WeaponFXSpiritRuntime.spawn()`: the wrapper calls `spawnOne()` 1–3 times per renderer pass, and the outer draw method can call spawn a second time on attack cadence. This materially changes emission volume and particle-pool churn.
3. `WeaponFXSpiritSacredBurstRuntime`: burst count and primitive scale were increased; these changes were not part of the backup baseline.

The supplied backup screenshot shows the character rendered normally. This is visual evidence for the backup state, but it does not prove that the three v0.3 code changes alone caused every visual symptom.

## Rollback patch

- `WeaponFX_Spirit_v0_3_Rollback_to_User_Backup_2026-12-11.zip`
- SHA-256: `0abc35c68ff0392a05cd8b5e1523165062410cb6809c7993c0c1a4591fd76b69`
- Restores the three changed Smali classes byte-for-byte from the user backup.
- Instructs deletion of the v0.3-only `WeaponFXSpiritScale.smali`.
- Patch contains only the three replacements, deletion note and README.

## Recommended state

Use the supplied backup baseline for the next controlled test. Do not layer v0.3 or v0.3.1 again. Once the baseline is confirmed stable, reintroduce one Spirit visual change at a time, beginning with a safe particle-size adjustment only; do not change spawn multiplicity, core sampling cadence, or burst count in the same patch.

## Not performed

No Apktool build, DEX assembly, installation or device test was performed during this audit.


## User verification outcome

The user applied the rollback patch and explicitly confirmed: "Откат вернул работоспособность". This establishes the supplied backup state as the currently user-confirmed working baseline. It does not establish that the isolated v0.3.1 core fix is safe to reuse; v0.3/v0.3.1 remain excluded from the working branch.

## Next controlled patch: v0.2.1 primitive size only

- Patch: `WeaponFX_Spirit_Sacred_Primitive_Size_v0_2_1_2026-12-11.zip`
- SHA-256: `5ff73bf59d4fb11554f8698a8f9e0fc4d8746f637bb0649cb46f54f9d978d640`
- One-file replacement: `WeaponFXSpiritSacredPrimitiveAssets.smali`.
- Increases the existing primitive draw width and height by 30% through the existing local size value.
- Does not change particle count, pool, cadence, motion, WFXM sampling, Core stride, Burst count/scheduling, lighting, or any non-Spirit effect.
- Static checks passed: unchanged method descriptor, .locals count, existing range-form Batch.draw, no new registers or labels.
- No Smali assembly, Apktool build, APK build, or device test has been performed. This patch is a controlled visual experiment, not yet user-confirmed.
