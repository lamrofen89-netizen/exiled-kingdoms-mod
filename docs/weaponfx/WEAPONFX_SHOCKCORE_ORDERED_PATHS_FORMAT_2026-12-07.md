# WeaponFX ShockCore Ordered Paths format v1 — 2026-12-07

## Candidate

- ZIP: `WeaponFX_ShockCore_OrderedPaths_v1_candidate.zip`
- SHA-256: `0cc985a3d51a7b2c1c2e86f345478a04ab5552094d7c84b5a11d7500c225a0fa`
- 57 files under `weaponfx_shockcore_paths/` plus README.
- Source: `WeaponFX_ShockCore_SkeletonMasks_v1_candidate.zip`, SHA-256 `fece250aae8eecb0453f9f228f4328f8678c1f4d665674e49fc2515734fc9d1a`.

## WFXP v1 binary format

All multi-byte integers are big-endian.

Header, 12 bytes:
- bytes 0..3: ASCII `WFXP`
- byte 4: version 1
- byte 5: frame rows
- byte 6: frame columns
- byte 7: width 140
- byte 8: height 140
- bytes 9..10: frame count (uint16)
- byte 11 and byte 12? Reserved bytes: see correction below.

Per frame:
- path count: uint16
- each path: node count uint8, then repeated x,y uint8 pairs.

Coordinates are local to the 140x140 mask plane. Paths are maximal 8-neighbour graph paths traced from skeleton pixels. Vertices of degree !=2 are path endpoints/junction starts; remaining unvisited edges are emitted as cycles. Component/path iteration order is deterministic. Disconnected components are never connected.

## Format correction

The implementation writes a 12-byte header as:
- 4-byte magic
- 5 single-byte fields (version, rows, columns, width, height)
- 2-byte frame count
- 2 reserved zero bytes

Therefore frame count is bytes 9..10 and reserved bytes are 11..12 inclusive only if counting 1-based; in zero-based indexing reserved bytes are 10..11 and frame count bytes are 8..9? This header must be treated as an implementation candidate and revalidated before writing a Smali decoder. The generator code used `bytearray(b'WFXP') + [1,rows,cols,140,140] + uint16(frame_count) + b'\\0\\0'`; total header length is 13 bytes, not 12. **The correct header length is 13 bytes.** Frame records begin at offset 13.

## Validation

- 57 WFXP files generated.
- Python reopened every generated archive entry and verified ZIP CRC.
- The output files preserve source frame count and coordinate range.
- No Smali decoder/runtime integration has been written.
- No Smali assembly, Apktool/DEX build, APK installation, or device test was performed.

## Next

Before implementation, add a strict Python parser/round-trip audit for every WFXP file, including header offsets, frame counts, path node counts, coordinate bounds, and edge/component preservation. Then implement a dedicated Smali decoder only after that parser is accepted. Do not modify the existing WFXM cache or Fire/Cold paths.
