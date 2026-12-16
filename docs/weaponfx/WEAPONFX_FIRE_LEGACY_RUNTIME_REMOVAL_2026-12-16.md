# WeaponFX Fire legacy procedural runtime removal v1

Date: 2026-12-16

## Baseline
- Archive: `EK ENB 3.0_src.zip`
- SHA-256: `ccd72aa8e3b0faaf9856eb0458a250253be444317d12301a4e846692725d07b8`
- 5102 entries; ZIP CRC passed.

## Confirmed references
The source contained two external calls to `ProceduralFireRuntime.draw(Batch,FFF)V`:
1. `WeaponFXFireParticlePoolRuntime.draw()`, in the stale `Fire Unified v1` block.
2. `WeaponEnchantmentFXSmaliRuntime.draw()`, in the direct Fire hook.

Both active call sites are removed/disabled by this patch.

## Patch
`WeaponFX_Fire_Legacy_Runtime_Removal_v1.zip` (3 Smali files + README).

- `WeaponFXFireParticlePoolRuntime.smali`: removed only the legacy cloud setup, lighting multiplier, Batch tint and ProceduralFireRuntime.draw call. Modern ParticlePool loop and WFXM Surface Sheath remain.
- `WeaponEnchantmentFXSmaliRuntime.smali`: replaced the direct legacy draw call with the existing early return, so this compatibility hook no longer draws the obsolete cloud or falls through into a second visual path.
- `ProceduralFireRuntime.smali`: replaced the implementation with a no-op compatibility stub. `draw(Batch,FFF)V` and `dispose()V` remain to protect against stale references and the previously distributed lifecycle candidate. No Pixmap/Texture allocation or rendering remains.

## Why not delete the class immediately?
The source had two active external references. This patch removes both known call sites, but keeping a tiny no-op class is safer for incremental patching and compatibility with already-installed variants. A later full source/build reference audit can remove the class entirely if no reflective/generated references remain.

## Static validation
- Patch ZIP CRC passed.
- Full source reference scan after applying replacements: zero active `ProceduralFireRuntime.draw` call sites.
- Register bounds against .locals: passed.
- Branch targets and exception-handler label references: passed.
- Stub signatures verified.
- Smali assembler/Apktool build, APK install and device test: not performed.

## Scope
No changes to Fire PointLight, shared lighting profile, ParticlePool particle behavior, WFXM Surface Sheath, or other elemental effects. This patch only retires the obsolete procedural cloud renderer from active Fire paths.
