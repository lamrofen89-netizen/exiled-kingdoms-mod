# WeaponFX ShockCore v0.1.2 register and reference audit — 2026-12-07

## Trigger

User-side Apktool M 2.4.0-261120 build of v0.1.1 failed in
`WeaponFXShockCoreRuntime.smali` with:

```
Invalid register: v16. Must be between v0 and v15, inclusive.
```

## Findings

1. Three `move-object` 12x instructions copied the Batch reference from v16.
   The 12x form only supports v0-v15. Replaced these copies with
   `move-object/from16`.
2. The v0.1.1 flicker block reused v2-v5, which are live path index, path count,
   WFXP byte offset and node count. This was a runtime iteration corruption risk
   even after the assembler error was fixed. v0.1.2 keeps loop counters v2-v6
   intact and uses temporary registers v7-v15 for flicker/color and coordinate
   calculations.
3. Rechecked the complete six-file Smali payload, not just the reported line.

## Static validation

Against `EK ENB 3.0_src.zip`, SHA-256
`37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`:

- 6 Smali files checked.
- Local/parameter register bounds: PASS (0 violations).
- 12x register operands: PASS (0 high-register violations).
- 22t conditional branch operands: PASS (0 high-register violations).
- 35c invoke operands: PASS (0 high-register violations).
- Duplicate labels: PASS (0).
- Unresolved branch labels: PASS (0).
- App-owned invoke method descriptors: PASS, except the expected inherited
  libGDX call `Texture.setFilter`, whose declaring implementation is
  `GLTexture.setFilter`; the new ShockCore calls the declaring owner.
- GenericLayerRenderer dispatch signature matches the new ShockCore method.
- PixelParticleAssets disposal hook is reachable from the existing
  `ExiledKingdoms.dispose()` lifecycle.
- ZIP CRC: PASS.
- WFXP payload: 57 files retained.

## Candidate

- `WeaponFX_ShockCore_Integration_v0_1_2_candidate.zip`
- SHA-256: `ae497a2c2e065c4b3d49a759a87ecf224fea90af64481e2cd043cf4bdf520fd4`
- Contains the complete v0.1.1 integration payload with only the corrected
  ShockCore runtime and README updated.

## Not performed

No Smali assembler or Apktool M execution was available in this environment.
No DEX/APK build, install or device test is claimed. This remains a candidate
until the user's Apktool M build passes.

## Next

1. Apply v0.1.2 over the decoded source tree.
2. Run Apktool M build.
3. If assembly passes, test pixel core rendering, frame alignment and the
   independent v3.11 detached micro-arcs.
4. Only after basic runtime validation, continue with procedural secondary
   branches and elongated cyan gradient underlay. Keep Fire, Cold and v3.11
   detached bursts unchanged.
