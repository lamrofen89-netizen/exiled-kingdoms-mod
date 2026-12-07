# WeaponFX ShockCore ordered-path topology audit — 2026-12-07

## Baselines

- Smali source archive: `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`, ZIP CRC PASS.
- WFXM asset archive: `weaponfx.zip`, SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e`, ZIP CRC PASS.
- Skeleton candidate: `WeaponFX_ShockCore_SkeletonMasks_v1_candidate.zip`, SHA-256 `fece250aae8eecb0453f9f228f4328f8678c1f4d665674e49fc2515734fc9d1a`, ZIP CRC PASS.

## Ordered-path prototype

Python prototype builds an 8-neighbour graph from each skeleton frame and traces maximal paths:
- Begin at vertices whose degree is not 2 (endpoints and junctions).
- Trace each unvisited edge until the next endpoint/junction.
- Trace residual unvisited edges separately for closed cycles.
- Preserve connected components; never connect points from different components.
- Row-major WFXM point order is not used as a path order.

Frame-0 preview: `shock_ordered_paths_frame0.png`, SHA-256 `7ed0dea65521526e5bba0de81537c20c13ef5e6111d22b8f7910008fbfbfc336`. It shows dagger, staff, longbow and ranged-longbow skeletons with traced path edges.

## Six-mask all-frame topology scan

| Mask | Frames | Average nodes/frame | Average components/frame | Frames with degree >=3 |
|---|---:|---:|---:|---:|
| male dagger | 99 | 2.9 | 0.53 | 0 |
| male staff | 99 | 4.5 | 0.68 | 2 |
| male longbow | 99 | 16.3 | 1.44 | 3 |
| male ranged longbow | 20 | 29.2 | 2.10 | 2 |
| male zweihander | 99 | 14.7 | 0.96 | 30 |
| male shortsword | 99 | 6.9 | 0.68 | 3 |

## Design consequence

The skeleton is a path backbone, not a fully branched lightning network. Most dagger/staff/bow frames have no junction vertices. The runtime should:
1. Use traced skeleton paths as the stable primary backbone.
2. Add a small number of deterministic secondary branches from selected path points, using weapon-local direction and bounded length.
3. Derive branch phase from stable item identity + component/path/node index; do not use a per-frame random seed.
4. Keep each disconnected component independent.
5. For empty valid frames, advance/fade prior branch state. Keep null decode distinct from an empty mask.

Short weapons require a restrained local extension rule because their skeletons contain few nodes. Do not extrapolate long branches from a short dagger backbone.

## Integration correction from exact source

- `WeaponFXLayerProbe.inspect(Character,...)` is restricted by `instance-of Player` and sets shared static request flags before calling GenericLayerRenderer.
- GenericLayerRenderer currently receives no Character or InstanceId argument.
- The current request flags are static fields, so a future identity handoff must be explicitly scoped/restored. Do not casually add another unscoped global "current item" field.
- GenericLayerRenderer's valid empty-points branch jumps to `:render_return` without dispatching Shock. Add a Shock-only fade/update call on that path; do not classify null decode as empty.

## Validation boundary

Python graph/path prototype and six-mask topology scan completed. This is a geometry audit/preview, not a runtime patch. No Smali assembler, DEX/Apktool build, APK installation, or device test was performed.
