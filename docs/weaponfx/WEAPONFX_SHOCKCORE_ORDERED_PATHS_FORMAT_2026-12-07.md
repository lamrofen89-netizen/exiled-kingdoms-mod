# WeaponFX ShockCore Ordered Paths format v1 — 2026-12-07

## Candidate

- ZIP: `WeaponFX_ShockCore_OrderedPaths_v1_candidate.zip`
- SHA-256: `0cc985a3d51a7b2c1c2e86f345478a04ab5552094d7c84b5a11d7500c225a0fa`
- 57 files under `weaponfx_shockcore_paths/` plus README.
- Source: `WeaponFX_ShockCore_SkeletonMasks_v1_candidate.zip`, SHA-256 `fece250aae8eecb0453f9f228f4328f8678c1f4d665674e49fc2515734fc9d1a`.

## WFXP v1 binary format

All multi-byte integers are big-endian.

Header, exactly 13 bytes:
- bytes 0..3: ASCII `WFXP`
- byte 4: version 1
- byte 5: frame rows
- byte 6: frame columns
- byte 7: width 140
- byte 8: height 140
- bytes 9..10: frame count (uint16)
- bytes 11..12: reserved zero bytes

Per frame, beginning at offset 13:
- path count: uint16
- each path: node count uint8, then repeated x,y uint8 pairs.

Coordinates are local to the 140x140 mask plane. Paths are maximal 8-neighbour graph paths traced from skeleton pixels. Vertices of degree !=2 are path endpoints/junction starts; remaining unvisited edges are emitted as cycles. Component/path iteration order is deterministic. Disconnected components are never connected.

## Validation

- 57 WFXP files generated.
- Python reopened the generated archive and verified ZIP CRC.
- The generator preserves source frame count and coordinate range.
- **A full independent WFXP parser/round-trip audit has not yet been run.** Treat this as a format prototype, not a runtime-ready asset.
- No Smali decoder/runtime integration has been written.
- No Smali assembly, Apktool/DEX build, APK installation, or device test was performed.

## Next

Run a strict Python parser/round-trip audit for every WFXP file, including header offsets, frame counts, path node counts, coordinate bounds, and edge/component preservation. Only then implement a dedicated Smali decoder. Do not modify the existing WFXM cache or Fire/Cold paths.
