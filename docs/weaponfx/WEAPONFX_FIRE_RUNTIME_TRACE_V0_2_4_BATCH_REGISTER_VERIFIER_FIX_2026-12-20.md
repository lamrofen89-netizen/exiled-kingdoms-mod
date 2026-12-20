# WeaponFX Fire Runtime Trace v0.2.4 — Batch Register Verifier Fix

Date: 2026-12-20

## Runtime evidence reviewed

The user supplied both `WeaponEnchantmentFX_log.txt` and `item_manager_debug_1.txt`. The latter contains six `FIRE_TRACE event=DISPATCH` records. The weapon mask reaches the Fire dispatcher (40–76 points), and the WeaponFX-owned warm PointLight is created and updated in RayHandler. However, every captured pool snapshot remains `active=0`, `spawn=0/0`, `surface=0/0`, `poolFrame=0`.

The companion FX log reports ART rejecting `WeaponFXFireParticlePoolRuntime.draw()` with:

```
[0x84] copy-reference v8<-v0 type=Conflict
```

This means the visual ParticlePool class is rejected before its draw logic can run. The zero spawn counters are therefore not evidence that the spawn algorithm itself failed.

## Exact source and patch lineage

- Baseline: `EK ENB 3.0_src.zip`
- Baseline SHA-256: `5c1e5974c386c644e5801243a3ee5f975faa85c49f4e4e35e1df15c98e671ab4`
- Baseline ZIP: 5,105 entries; CRC passed.
- v0.2.3 candidate SHA-256: `b4873016ad646e191a26be2f12c215045679859a7a5b091589b2fd92789f7b25`

## Root cause

A full control-flow inspection of `WeaponFXFireParticlePoolRuntime.draw()` found that:

1. The method begins with `move-object/from16 v0, p0`, making `v0` the live Batch reference.
2. The `:template_changed` branch then executes `const/4 v0, 0x1` to prepare the integer reason passed to `recordPoolReset(I)`.
3. Later code copies `v0` as an object into `v8` and uses it as the Batch receiver.

At the branch merge, ART sees incompatible primitive/reference states for `v0`. This directly explains the reported verifier conflict. The v0.2.3 wide-register isolation of `nanoTime()` to `v23/v24` did not address this separate register-type clobber.

## v0.2.4 correction

Only the reset-reason temporary changes: `const/4 v0, 0x1` / `invoke-static {v0}` becomes `const/4 v2, 0x1` / `invoke-static {v2}`. At this point the earlier array length in `v2` is dead and is reinitialized later. The Batch reference in `v0` remains intact on both template branches.

The `.locals 25` frame and `v23/v24` timestamp pair from v0.2.3 are retained.

## Patch payload

`WeaponFX_Fire_Runtime_Trace_v0.2_4_Batch_Register_Verifier_Fix.zip`

SHA-256: `d9dccb4efcaca857224d3f2611bbb7236db95dac8baac8ccaf816b3b332a96a3`

Contains only:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXFireParticlePoolRuntime.smali`
- `README_WEAPONFX_FIRE_TRACE_V0_2_4.md`

## Validation

- Python inspection of the exact source and v0.2.3 patch.
- Confirmed the Batch register `v0` is not overwritten by a primitive value anywhere in `draw()`.
- Confirmed `v2` is reused safely as the reset-reason temporary and reinitialized later.
- Retained wide timestamp pair `v23/v24`.
- Checked ordinary move register limits and compact invoke register operands.
- ZIP CRC passed.

Not performed: Smali assembly, Apktool/DEX/APK build, install or device runtime test. v0.2.4 is a static candidate pending user-side build and runtime confirmation.

## Next runtime acceptance criteria

On the exact baseline SHA above, apply v0.2.4 and rebuild. Confirm:
1. No ART VerifyError for `WeaponFXFireParticlePoolRuntime`.
2. `FIRE_TRACE` reports a nonzero pool frame and `spawn` counter.
3. `active` becomes nonzero and remains animated across successive snapshots.
4. `surface` sample/draw counters become nonzero.
5. Fire PointLight remains independent and continues to update.

Do not change Fire visual parameters, WFXM masks, Surface Sheath geometry or PointLight tuning in the same test. Do not reconnect legacy `ProceduralFireRuntime`.
