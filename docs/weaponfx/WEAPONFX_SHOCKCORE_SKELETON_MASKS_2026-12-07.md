# WeaponFX Shock Core skeleton-mask preprocessing — 2026-12-07

## Inputs

- Smali baseline: `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`.
- External mask archive: `weaponfx.zip`, SHA-256 `e5cb6a8e2818e20e6ed5fb4a946c31d6ff74e0bd007b4b114e5488d2984d715e`; 57 WFXM files, ZIP CRC PASS.
- WFXM decoder semantics verified from `WeaponFXGenericMaskCache.getOpaquePoints`: 140x140 bit plane, MSB-first, row-major, payload 2,450 bytes per frame, 12-byte header.

## Candidate output

- ZIP: `WeaponFX_ShockCore_SkeletonMasks_v1_candidate.zip`
- SHA-256: `fece250aae8eecb0453f9f228f4328f8678c1f4d665674e49fc2515734fc9d1a`
- 57 new files under `weaponfx_shockcore/`, plus README.
- Each original frame was decoded; original 8-neighbour connected components were isolated; each component was independently dilated by one pixel and skeletonized; output was encoded in the same WFXM header/bit-plane format.
- No two originally disconnected components are merged by preprocessing.
- Output retains each source header and byte length. Python validated every frame and confirmed every output skeleton pixel lies within the one-pixel dilation of the corresponding original mask.
- ZIP CRC PASS; 58 entries including README.

## Representative frame-0 results

| Mask | Input pixels | Skeleton pixels | Original components |
|---|---:|---:|---:|
| Male dagger | 6 | 5 | 1 |
| Male staff | 15 | 7 | 1 |
| Male longbow | 33 | 23 | 3 |
| Male ranged longbow | 53 | 35 | 2 |
| Male zweihander | 46 | 28 | 1 |
| Male shortsword | 20 | 8 | 1 |

The skeleton masks provide a compact topology layer for ordered path extraction. The renderer must still walk the skeleton graph to derive ordered edges/branches; the point array itself remains unordered row-major data.

## Important limits

- This is preprocessing only. No Smali runtime integration is included.
- Short weapons produce short skeletons (e.g. dagger 5 nodes, staff 7 nodes in frame 0). A later runtime stage may extend branches locally, but must not connect unrelated components or create long artificial arcs.
- Some frames are genuinely empty. The runtime must still update/fade prior branch state on a valid empty frame. A null decode remains a load failure and must not be treated as an empty frame.
- The current GenericLayerRenderer empty-frame branch logs and jumps to `:render_return`; it does not dispatch Shock. This needs a narrow Shock-only fade/update path.
- Preserve the accepted v3.11 detached burst renderer, Fire and Cold.

## Not performed

No Smali assembler, DEX/Apktool build, APK installation, or device test was performed. The asset archive is a geometry candidate, not an accepted visual patch.
